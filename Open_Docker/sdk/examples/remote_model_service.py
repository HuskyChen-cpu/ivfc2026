# -*- coding: utf-8 -*-
"""工作站侧模型推理服务：只跑 AutoMoT，不跑 Agent / SDK / 传感器解码。

启动前设置模型环境变量（由调用方负责，本脚本只读取）：

    source ~/anaconda3/etc/profile.d/conda.sh
    conda activate ivfc-model
    export AUTOMOT_SRC=/path/to/AutoMoT-release
    export AUTOMOT_MODEL_PATH=$AUTOMOT_SRC/Automot/checkpoints
    export QWEN3VL_PATH=$AUTOMOT_MODEL_PATH
    export IVFC_DEVICE=cuda:0
    export HF_HOME=~/.cache/huggingface
    # 可选：训练产出的增量权重（不设则跑 base 模型，行为与旧版一致）
    # export IVFC_LORA_ADAPTER_DIR=/path/to/sft/final   # 含 adapter_config.json + adapter_model.safetensors
    # export IVFC_BEV_ADAPTER_PATH=/path/to/sft/final/bev_adapter.safetensors
    # export IVFC_HEAD_PARAMS_PATH=/path/to/sft/final/head_params.safetensors  # r15 heads
    # 可选：export IVFC_MODEL_PORT=50052
    python sdk/examples/remote_model_service.py

服务在启动时 ``backend.load()`` 一次，之后所有请求复用同一份 13 GB 权重；
若设置了上面的权重 env，则在 base 之上按训练侧等价方式叠加 LoRA
（``peft.tuners.lora.LoraModel``，避免 task-specific forward 注入 ``input_ids``）
和 6ch BEV adapter。权重路径已设置但加载失败时**直接退出**，绝不静默跑 base。
协议实现复用 ``ivfc_agent.models.remote_backend`` 的编解码函数，保证两端一致。

端点
----
* ``POST /infer``  — 请求/响应格式见 ``models/remote_backend.py`` 模块文档；
* ``GET  /health`` — 返回后端是否就绪（供 ``curl`` / probe 手动探活）。

``bev_pre_cropped`` 协议（向后兼容）
----------------------------------
新版客户端在发图前就把 ``bev_rgb`` 裁成 384x1024 并置 ``bev_pre_cropped=true``：

* ``true``：本服务校验 shape 恰为 ``[384,1024,3]``，不再做额外裁剪；因为图像
  已是模型输入尺寸，``AutomotBackend`` 内部裁剪的 ``side=(1024-1024)//2=0``，
  等价于跳过裁剪（不改 ``automot_backend.py`` 的裁剪逻辑）。shape 不符返回 400。
* ``false`` / 缺失：保持旧行为，允许 900x1600 全图，由 ``AutomotBackend`` 裁剪。

响应 ``meta.bev_pre_cropped`` 回显本次走的是哪条路径，便于联调。
详见 ``docs/BEV_PRE_CROP_PROTOCOL.md``。

6ch BEV（新增，向后兼容）
------------------------
请求可带 ``ivfc_bev_grid``（``(6,256,256) float32``，训练侧预计算的
camera×3 + lidar + radar×2）与 ``bev_channel_names``。服务端严格校验形状；
字段缺失时后端退回旧 ``lidar_bev`` 分支。响应 ``meta`` 回显
``bev_shape / bev_source / weights_source``，启动日志也打印权重来源，便于确认
闭环真的在用训练权重而不是 base 模型。
"""
from __future__ import annotations

import json
import os
import sys
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)

from ivfc_agent.config import AgentConfig  # noqa: E402
from ivfc_agent.models.automot_backend import AutomotBackend  # noqa: E402
from ivfc_agent.models.remote_backend import (  # noqa: E402
    decode_model_input, encode_prediction, validate_pre_cropped_bev,
)

# 单进程全局后端：模型只加载一次。infer 串行执行——AutoMoT 的 call_index
# 与 UE KV cache 有状态，不能并发调用同一个实例。
_BACKEND = None
_INFER_LOCK = threading.Lock()
_MAX_BODY_BYTES = 128 * 1024 * 1024


def install_backend(backend) -> None:
    """注入后端（供本地合成测试用，不需要真实加载 13 GB 权重）。"""
    global _BACKEND
    _BACKEND = backend


def get_backend():
    return _BACKEND


# ---------------------------------------------------------------------------
# 权重（LoRA / BEV adapter）加载
#
# 训练侧 r5 产物：adapter_model.safetensors + adapter_config.json（LoRA），
# 以及 --export-bev-adapter 导出的 bev_adapter.safetensors（BEV 前端）。
# 本段代码只在 main() 中、base 模型加载完成后调用；torch/peft/官方模块全部
# 惰性导入，因此轻量镜像 import 本文件不会触发重型依赖。
# ---------------------------------------------------------------------------
_WEIGHTS_SOURCE = 'base'     # base | lora | bev_adapter | lora+bev_adapter
_INFER_LOG_PATH = str(os.environ.get('IVFC_INFER_LOG', '') or '').strip()


def append_infer_log(record: dict) -> None:
    """Optional JSONL dump for r17 input/target/model-output diagnostics."""
    if not _INFER_LOG_PATH:
        return
    try:
        os.makedirs(os.path.dirname(_INFER_LOG_PATH) or '.', exist_ok=True)
        with open(_INFER_LOG_PATH, 'a', encoding='utf-8') as fh:
            fh.write(json.dumps(record, ensure_ascii=False) + '\n')
    except Exception:  # diagnostics must never break inference
        pass
_ADAPTER_INFO: dict = {}


def set_weights_source(source: str, info: dict | None = None) -> None:
    """设置全局权重来源（供单测注入 / main 启动时调用）。"""
    global _WEIGHTS_SOURCE, _ADAPTER_INFO
    _WEIGHTS_SOURCE = str(source or 'base')
    _ADAPTER_INFO = dict(info or {})


def get_weights_source() -> str:
    return _WEIGHTS_SOURCE


def resolve_adapter_paths() -> tuple[str, str, str]:
    """读取 ``IVFC_LORA_ADAPTER_DIR`` / ``IVFC_BEV_ADAPTER_PATH`` / ``IVFC_HEAD_PARAMS_PATH``。

    未设置（含空白串）时返回空串，保持旧版 base 行为；路径按 ~ 展开并转绝对路径。
    ``IVFC_HEAD_PARAMS_PATH`` 是 r15 新增：训练时解冻的 route/waypoints/velocity
    heads 单独导出为 ``head_params.safetensors``，在 LoRA 之前叠加到 base 上。
    """
    def one(name: str) -> str:
        raw = str(os.environ.get(name, '') or '').strip()
        return os.path.abspath(os.path.expanduser(raw)) if raw else ''

    return (one('IVFC_LORA_ADAPTER_DIR'), one('IVFC_BEV_ADAPTER_PATH'),
            one('IVFC_HEAD_PARAMS_PATH'))


def _load_head_params(runtime, head_path: str) -> dict:
    """把 r15 训练导出的 ``head_params.safetensors`` 装回 runtime base 模型。

    训练侧保存时已去掉 PEFT 的 ``base_model.model.`` 前缀；这里在套 LoRA 之前
    调用，``runtime.model`` 还是原始 AutoMoT，key 直接是
    ``route_head.* / waypoints_head.* / velocity_head.*``。
    """
    try:
        from safetensors.torch import load_file
    except ImportError as exc:  # pragma: no cover
        raise RuntimeError('加载 head params 需要 safetensors: %s' % exc) from exc

    state = load_file(head_path)
    if not state:
        raise RuntimeError('head_params.safetensors 为空: %s' % head_path)
    model = getattr(runtime, 'model', None)
    if model is None or not hasattr(model, 'load_state_dict'):
        raise RuntimeError('runtime.model 不可用，无法加载 head params')
    target = model.state_dict()
    mapped = {k: v for k, v in state.items() if k in target}
    missing = sorted(k for k in state if k not in target)
    if not mapped:
        raise RuntimeError(
            'head_params 没有匹配到 runtime.model（示例 key=%s）'
            % sorted(state)[:4])
    model.load_state_dict(mapped, strict=False)
    if missing:
        print('[service] WARN head_params 有 %d 个 key 不在 runtime.model: %s'
              % (len(missing), missing[:4]), file=sys.stderr, flush=True)
    return {'head_tensors': len(mapped), 'head_missing': len(missing)}


def read_sft_args(lora_dir: str = '', bev_path: str = '') -> dict:
    """从训练产物 ``sft_args.json`` 读 BEV 通道配置（6 或含地平面的 7）。"""
    candidates = []
    if lora_dir:
        candidates.append(os.path.join(lora_dir, 'sft_args.json'))
    if bev_path:
        candidates.append(os.path.join(
            os.path.dirname(os.path.abspath(bev_path)), 'sft_args.json'))
    for path in candidates:
        if not os.path.isfile(path):
            continue
        try:
            with open(path, 'r', encoding='utf-8') as fh:
                data = json.load(fh)
            return data if isinstance(data, dict) else {}
        except (OSError, ValueError) as exc:
            print('[service] WARN 无法解析 %s: %s' % (path, exc),
                  file=sys.stderr, flush=True)
    return {}


def _load_lora_adapter(runtime, adapter_dir: str) -> dict:
    """按训练侧 ``LoraModel`` 方式恢复 LoRA，并同步 Inferencer 的模型引用。

    训练侧刻意不用 ``get_peft_model`` 返回的 task-specific ``PeftModel``：其
    forward 会注入 ``input_ids`` 等参数，而 AutoMoT 收 packed 张量会报错。
    这里用同样的 ``LoraModel(base, {'default': cfg}, 'default')`` 保证前向纯透传。
    """
    try:
        from peft import LoraConfig
        from peft.tuners.lora import LoraModel
        from safetensors.torch import load_file
    except ImportError as exc:  # pragma: no cover - 取决于工作站环境
        raise RuntimeError('加载 LoRA 需要 peft / safetensors：%s' % exc) from exc

    config_file = os.path.join(adapter_dir, 'adapter_config.json')
    weights_file = os.path.join(adapter_dir, 'adapter_model.safetensors')
    for path in (config_file, weights_file):
        if not os.path.isfile(path):
            raise FileNotFoundError('LoRA adapter 缺少 %s' % path)
    config = LoraConfig.from_pretrained(adapter_dir)
    state = load_file(weights_file)

    base_model = runtime.model
    wrapped = LoraModel(base_model, {'default': config}, 'default')
    target_names = {name for name, _ in wrapped.named_parameters()
                    if 'lora_' in name}
    if not target_names:
        raise RuntimeError('LoRA adapter 没有可加载的目标层: %s' % adapter_dir)

    mapped = {}
    for key, tensor in state.items():
        candidates = (key,)
        if key.startswith('base_model.model.'):
            candidates += (key[len('base_model.model.'):],)
        else:
            candidates += ('base_model.model.' + key,)
        # 训练侧 ivfc_sft.save() 导出的键是 lora_A.weight / lora_B.weight
        # （无 adapter 名），PEFT LoraModel 期望 lora_A.default.weight。
        if '.lora_A.' in key or '.lora_B.' in key:
            for lora_key in ('lora_A', 'lora_B'):
                old = '.' + lora_key + '.'
                new = '.' + lora_key + '.default.'
                if old in key:
                    candidates += (key.replace(old, new),
                                   'base_model.model.' + key.replace(old, new))
        for name in candidates:
            if name in target_names:
                mapped[name] = tensor
                break
    missing = sorted(target_names - set(mapped))
    if missing:
        raise RuntimeError('adapter_model.safetensors 缺少 LoRA 张量: %s'
                           % missing[:6])
    wrapped.load_state_dict(mapped, strict=False)
    wrapped.eval()
    runtime.model = wrapped
    # InterleaveInferencer 持有构造时的 model 引用，必须一并改指到包装后的模型。
    inferencer = getattr(runtime, 'inferencer', None)
    if inferencer is not None:
        inferencer.model = wrapped
    return {'lora_tensors': len(mapped), 'lora_targets': len(target_names)}


def _load_bev_adapter(runtime, adapter_path: str, checkpoint_dir: str,
                      bev_channels: int = 6, use_ground_plane=None) -> dict:
    """用训练导出的 ``bev_adapter.safetensors`` 构造能吃 6ch BEV 的编码器。

    训练侧 ``IVFCBEVEncoderAdapter`` 只是包装类，导出的权重是
    ``backbone.*`` / ``stem.*``。这里把权重装进官方
    ``BEVEncoderBackboneExtractor`` 的 ``backbone``（其 forward 正好返回
    ``{'bev_feature': ...}``），与 ``AutomotBackend.infer`` 的调用方式一致。
    """
    try:
        from safetensors.torch import load_file
        from mot.modeling.bev_encoder.backbone_extractor import (
            BEVEncoderBackboneExtractor,
        )
        from mot.modeling.bev_encoder.ivfc_bev_adapter import (
            load_config, plan_ivfc_channels, _patch_lidar_stem,
        )
    except ImportError as exc:  # pragma: no cover - 取决于工作站环境
        raise RuntimeError('加载 BEV adapter 需要官方 AutoMoT 模块：%s' % exc) from exc

    state = load_file(adapter_path)
    if not state:
        raise RuntimeError('BEV adapter 权重为空: %s' % adapter_path)
    if not any(k.startswith(('backbone.', 'stem.')) for k in state):
        # 兼容通用 factory：其 state_dict 没有 backbone. 前缀。
        state = {'backbone.' + k: v for k, v in state.items()}

    base_config = load_config(checkpoint_dir)
    _, info = plan_ivfc_channels(
        base_config, input_channels=bev_channels,
        use_ground_plane=use_ground_plane)
    # 重要：不能在构造函数里 state_dict=state。Extractor 会先把 6ch 权重
    # load 进 1ch backbone，早于下面的 _patch_lidar_stem，直接 size mismatch。
    # 正确顺序：构造 1ch backbone -> patch 到 6ch -> 再 load 6ch state。
    extractor = BEVEncoderBackboneExtractor(
        config_path=checkpoint_dir, device=str(runtime.device))
    backbone_state = BEVEncoderBackboneExtractor._extract_backbone_state_dict(state)
    stem = None
    # 训练侧 IVFCBEVEncoderAdapter 要么把首层扩到 N 通道（video backbone），
    # 要么用 lidar_seq_len=N 构造 backbone（非 video）。Extractor 用的是基础
    # checkpoint 配置，首层仍是 1/2 通道，必须扩宽后才能装进训练好的首层权重。
    # regnety_032 的 extractor 用 checkpoint 原始 config 构造，首层仍是 1ch；
    # 即使 plan_ivfc_channels 算出“可用 lidar_seq_len 表达 6ch”，权重 shape
    # [32,6,3,3] 仍要求真实 conv 被扩到 6ch。无条件 patch，内部对已匹配的
    # 层会跳过；不要依赖 plan/结构检测，之前两种判断都漏过。
    stem = _patch_lidar_stem(extractor.backbone, info['input_channels'])
    extractor.backbone.load_state_dict(backbone_state, strict=False)
    stem_state = {k[len('stem.'):]: v for k, v in state.items()
                  if k.startswith('stem.')}
    if stem_state and stem is not None:
        stem.load_state_dict(stem_state, strict=False)
    # 官方 loader 把 runtime 的 BEV encoder 转成 bfloat16；这里新建的
    # extractor 默认是 float32，直接用 bf16 输入会报
    # "Input type (CUDABFloat16Type) and weight type (torch.cuda.FloatTensor)"。
    target_dtype = None
    existing = getattr(runtime, 'bev_encoder', None)
    if existing is not None:
        try:
            target_dtype = next(existing.parameters()).dtype
        except StopIteration:
            target_dtype = None
    if target_dtype is None:
        import torch
        target_dtype = torch.bfloat16
    # _patch_lidar_stem 新建的 conv 在 CPU；patch 之后必须重新搬到 runtime
    # 设备，否则会报 "weight type (CPUBFloat16Type)"。
    extractor = extractor.to(device=runtime.device, dtype=target_dtype)
    extractor.eval()
    runtime.bev_encoder = extractor
    return {
        'bev_in_channels': info['input_channels'],
        'bev_strategy': info['strategy'],
        'bev_tensors': len(state),
        'bev_dtype': str(target_dtype).replace('torch.', ''),
    }


def apply_model_adapters(backend, lora_dir: str = '', bev_path: str = '',
                         checkpoint_dir: str = '',
                         head_path: str = '') -> str:
    """在已加载的 base 模型上叠加训练权重，返回 ``weights_source``。

    顺序：head params（r15 解冻的 route/waypoints/velocity heads）-> LoRA ->
    BEV adapter。head params 必须在 LoraModel 包装前装进原始 AutoMoT，否则 key
    会带 ``base_model.model.`` 前缀。任一 env 设置但加载失败时直接抛异常
    （main 会退出），不允许静默用 base 冒充训练模型。
    """
    runtime = getattr(backend, 'runtime', None)
    if runtime is None:
        raise RuntimeError('backend.load() 必须先执行，才能叠加 adapter 权重')
    info: dict = {}
    parts = []
    if head_path:
        if not os.path.isfile(head_path):
            raise FileNotFoundError('IVFC_HEAD_PARAMS_PATH 不是文件: %s' % head_path)
        info['heads'] = _load_head_params(runtime, head_path)
        parts.append('heads')
    if lora_dir:
        if not os.path.isdir(lora_dir):
            raise FileNotFoundError('IVFC_LORA_ADAPTER_DIR 不是目录: %s' % lora_dir)
        info['lora'] = _load_lora_adapter(runtime, lora_dir)
        parts.append('lora')
    if bev_path:
        if not os.path.isfile(bev_path):
            raise FileNotFoundError('IVFC_BEV_ADAPTER_PATH 不是文件: %s' % bev_path)
        sft_args = read_sft_args(lora_dir, bev_path)
        info['bev_adapter'] = _load_bev_adapter(
            runtime, bev_path, checkpoint_dir,
            bev_channels=int(sft_args.get('bev_channels', 6) or 6),
            use_ground_plane=sft_args.get('use_ground_plane'),
        )
        parts.append('bev_adapter')
    source = '+'.join(parts) if parts else 'base'
    set_weights_source(source, info)
    return source


def log_weights_source() -> None:
    """启动/联调用：回显本次生效的权重来源与加载细节。"""
    print('[service] weights_source = %s' % get_weights_source(), flush=True)
    if _ADAPTER_INFO:
        print('[service] adapter_info = %s'
              % json.dumps(_ADAPTER_INFO, ensure_ascii=False), flush=True)


class ModelServiceHandler(BaseHTTPRequestHandler):
    """极简 HTTP/JSON 服务；只用标准库，不引入 Web 框架。"""

    server_version = 'IVFCModelService/1.0'

    # ------------------------------------------------------------------
    def _send_json(self, status: int, obj: dict) -> None:
        body = json.dumps(obj, ensure_ascii=False).encode('utf-8', errors='replace')
        self.send_response(status)
        self.send_header('Content-Type', 'application/json; charset=utf-8')
        self.send_header('Content-Length', str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _error(self, status: int, exc: BaseException) -> None:
        detail = '%s: %s' % (type(exc).__name__, exc)
        print('[service] %d %s' % (status, detail), file=sys.stderr, flush=True)
        self._send_json(status, {
            'error': detail,
            'source': 'automot',
            'timestamp': time.time(),
            'traj': [],
            'route': [],
        })

    def log_message(self, fmt: str, *args) -> None:
        print('[service] ' + (fmt % args), file=sys.stderr, flush=True)

    # ------------------------------------------------------------------
    def do_GET(self) -> None:  # noqa: N802 - BaseHTTPRequestHandler 约定
        path = urlparse(self.path).path
        if path == '/health':
            backend = get_backend()
            self._send_json(200 if backend is not None else 503, {
                'ok': backend is not None,
                'source': getattr(backend, 'name', 'none'),
                'calls': int(getattr(backend, 'calls', 0) or 0),
                'weights_source': get_weights_source(),
            })
        elif path == '/':
            self._send_json(200, {
                'service': 'ivfc-remote-model',
                'endpoints': ['POST /infer', 'GET /health'],
            })
        else:
            self._send_json(404, {'error': 'not found', 'path': path})

    def do_POST(self) -> None:  # noqa: N802
        path = urlparse(self.path).path
        if path != '/infer':
            self._send_json(404, {'error': 'not found', 'path': path})
            return

        backend = get_backend()
        if backend is None:
            self._send_json(503, {'error': 'model backend is not loaded',
                                  'source': 'automot'})
            return

        try:
            length = int(self.headers.get('Content-Length', '0'))
        except (TypeError, ValueError):
            self._send_json(400, {'error': 'invalid Content-Length'})
            return
        if length <= 0 or length > _MAX_BODY_BYTES:
            self._send_json(400, {'error': 'empty or oversized request body'})
            return

        raw = self.rfile.read(length)
        try:
            payload = json.loads(raw.decode('utf-8'))
        except (UnicodeDecodeError, json.JSONDecodeError) as exc:
            self._error(400, exc)
            return

        if not isinstance(payload, dict):
            self._error(400, ValueError('request JSON must be an object'))
            return

        # bev_pre_cropped 从原始 JSON 读取；缺失即旧协议（False）。
        bev_pre_cropped = bool(payload.get('bev_pre_cropped', False))

        # ModelInput 还原（客户端格式错误 -> 400）。
        try:
            model_input = decode_model_input(payload)
            if bev_pre_cropped:
                # 图像已经是模型输入尺寸：直接使用，不再调用官方 crop_array，
                # 也不做额外裁剪/缩放。AutomotBackend 内部裁剪此时 side=0，
                # 天然等价于 no-op；因此无需改动 automot_backend.py。
                validate_pre_cropped_bev(model_input.bev_rgb, bev_pre_cropped)
        except Exception as exc:  # noqa: BLE001 - 明确作为客户端错误处理
            self._error(400, exc)
            return

        if model_input.ivfc_bev_grid is not None and get_weights_source() == 'base':
            # 6ch BEV 需要配套 BEV adapter 权重；否则 base 的首层通道不匹配。
            print('[service] WARN 收到 ivfc_bev_grid 但 weights_source=base'
                  '（请设置 IVFC_BEV_ADAPTER_PATH）', file=sys.stderr, flush=True)

        # 模型推理（服务端错误 -> 500，让本机 policy 走 fallback）。
        try:
            with _INFER_LOCK:
                prediction = backend.infer(model_input)
            response = encode_prediction(prediction)
            meta = response.setdefault('meta', {})
            # 回传专家数组（很小），让 agent 遥测能算出 traj_speed，
            # 便于诊断“低速吸引子”而不是只看 decision 文本。
            try:
                meta['expert_arrays'] = {
                    'traj': np.asarray(prediction.traj).tolist(),
                    'route': np.asarray(prediction.route).tolist(),
                }
            except Exception:
                pass
            if _INFER_LOG_PATH:
                def _arr(v):
                    try:
                        return np.asarray(v).reshape(-1).tolist()
                    except Exception:
                        return None
                append_infer_log({
                    'wall_time': time.time(),
                    'frame_idx': response.get('frame_idx'),
                    'target_point': _arr(getattr(model_input, 'target_point', None)),
                    'next_target_point': _arr(getattr(model_input, 'next_target_point', None)),
                    'speed': float(getattr(model_input, 'speed', 0.0) or 0.0),
                    'traj': response.get('traj'),
                    'route': response.get('route'),
                    'decision': response.get('decision'),
                    'latency_s': response.get('latency_s'),
                    'meta': response.get('meta'),
                })
            # 回显本次协议路径，便于 probe/日志确认裁剪真的生效。
            meta['bev_pre_cropped'] = bev_pre_cropped
            # 6ch BEV / 权重闭环自检：shape、来源、是否真的用了训练权重。
            meta['weights_source'] = get_weights_source()
            print('[service] infer frame=%s bev_shape=%s bev_source=%s weights_source=%s'
                  % (response.get('frame_idx'), meta.get('bev_shape'),
                     meta.get('bev_source'), get_weights_source()), flush=True)
        except Exception as exc:  # noqa: BLE001 - 绝不让单个请求打死服务
            self._error(500, exc)
            return

        self._send_json(200, response)


def main() -> int:
    port = int(os.environ.get('IVFC_MODEL_PORT', '50052'))
    cfg = AgentConfig.from_env()
    print('[service] src       = %s' % cfg.model.automot_src, flush=True)
    print('[service] checkpoint = %s' % cfg.model.automot_model_path, flush=True)
    print('[service] qwen3vl   = %s' % cfg.model.qwen3vl_path, flush=True)
    print('[service] device    = %s' % cfg.model.device, flush=True)

    lora_dir, bev_path, head_path = resolve_adapter_paths()
    print('[service] lora_adapter = %s' % (lora_dir or 'none (base)'), flush=True)
    print('[service] bev_adapter  = %s' % (bev_path or 'none (base)'), flush=True)
    print('[service] head_params  = %s' % (head_path or 'none (base)'), flush=True)

    backend = AutomotBackend(cfg.model)
    t0 = time.perf_counter()
    backend.load()                       # 只加载一次，后续请求复用
    print('[service] model loaded in %.1f s' % (time.perf_counter() - t0),
          flush=True)

    if lora_dir or bev_path or head_path:
        try:
            apply_model_adapters(
                backend, lora_dir, bev_path,
                checkpoint_dir=cfg.model.automot_model_path,
                head_path=head_path)
        except Exception as exc:  # noqa: BLE001 - 配置错误必须显式失败
            print('[service] FATAL: 增量权重加载失败（拒绝静默降级到 base）: %s'
                  % exc, file=sys.stderr, flush=True)
            return 1
    else:
        set_weights_source('base')
    log_weights_source()
    install_backend(backend)

    server = ThreadingHTTPServer(('0.0.0.0', port), ModelServiceHandler)
    print('[service] listening on 0.0.0.0:%d  POST /infer, GET /health'
          % port, flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print('[service] stopping', flush=True)
    finally:
        server.server_close()
        try:
            backend.close()
        except Exception:  # noqa: BLE001
            pass
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
