# -*- coding: utf-8 -*-
"""AutoMoT 权重加载器（从官方 ``automot_utils.py`` 移植，剔除 CARLA 依赖）。

本文件是唯一允许 ``import torch`` 的地方，而且只在 :func:`load_automot`
被调用时才执行。模块顶层只依赖标准库与 :mod:`contracts`，因此轻量镜像
即使没有 torch 也能安全导入 ``ivfc_agent``。

加载顺序（与官方 ``mot_b2d_agent.setup`` 一致）：

1. 安装 ``carla`` / ``shapely`` 最小 stub（算法镜像没有 CARLA Python API）；
2. 设置 ``QWEN3VL_*`` 环境变量并把源码目录加入 ``sys.path``；
3. 构造 AutoMoT 模型并在 CPU 上以 bfloat16 初始化，流式加载 safetensors；
4. tokenizer + 4 个特殊 token，构造 ``InterleaveInferencer``；
5. 从同一个 checkpoint 里取 ``bev_encoder.*`` 权重，构造并冻结 BEV encoder。
"""
from __future__ import annotations

import glob
import json
import os
import random
import sys
import types
from dataclasses import dataclass
from typing import Any

from ..contracts import BackendUnavailable


@dataclass
class AutomotRuntime:
    model: Any
    tokenizer: Any
    inferencer: Any
    bev_encoder: Any
    new_token_ids: dict[str, int]
    device: Any
    config: dict[str, Any]


# ---------------------------------------------------------------------------
# 依赖 stub
# ---------------------------------------------------------------------------
def _install_carla_stub() -> None:
    """没有真实 CARLA Python API 时提供 BEV encoder 需要的最小类型。"""
    try:
        import carla  # noqa: F401
        return
    except ImportError:
        pass
    module = types.ModuleType('carla')

    class Color:
        def __init__(self, r=0, g=0, b=0, a=255):
            self.r, self.g, self.b, self.a = r, g, b, a

    class Vector3D:
        def __init__(self, x=0.0, y=0.0, z=0.0):
            self.x, self.y, self.z = x, y, z

    class Location(Vector3D):
        pass

    class Transform:
        def __init__(self, location=None, rotation=None):
            self.location = location or Location()
            self.rotation = rotation or Vector3D()

    class Rotation(Vector3D):
        pass

    module.Color = Color
    module.Vector3D = Vector3D
    module.Location = Location
    module.Transform = Transform
    module.Rotation = Rotation
    sys.modules['carla'] = module


def _install_shapely_stub() -> None:
    """BEV 预处理只在未使用的辅助函数里需要 Polygon；提供惰性 stub。"""
    try:
        from shapely.geometry import Polygon  # noqa: F401
        return
    except ImportError:
        pass
    shapely = types.ModuleType('shapely')
    geometry = types.ModuleType('shapely.geometry')

    class Polygon:  # pragma: no cover - 只在调用未使用辅助函数时才会实例化
        def __init__(self, *args, **kwargs):
            raise NotImplementedError('shapely stub: Polygon is unavailable')

    geometry.Polygon = Polygon
    shapely.geometry = geometry
    sys.modules.setdefault('shapely', shapely)
    sys.modules.setdefault('shapely.geometry', geometry)


def add_special_tokens(tokenizer):
    """复制自 ``Automot/mot/data/automot/data_utils.py``（保留出处）。"""
    all_special_tokens = []
    for value in tokenizer.special_tokens_map.values():
        if isinstance(value, str):
            all_special_tokens.append(value)
        elif isinstance(value, list):
            all_special_tokens += value
    new_tokens = []
    for token in ('<|im_start|>', '<|im_end|>', '<|vision_start|>', '<|vision_end|>'):
        if token not in all_special_tokens:
            new_tokens.append(token)
    tokenizer.add_tokens(new_tokens)
    return tokenizer, {
        'bos_token_id': tokenizer.convert_tokens_to_ids('<|im_start|>'),
        'eos_token_id': tokenizer.convert_tokens_to_ids('<|im_end|>'),
        'start_of_image': tokenizer.convert_tokens_to_ids('<|vision_start|>'),
        'end_of_image': tokenizer.convert_tokens_to_ids('<|vision_end|>'),
    }


def _resolve_safetensor_files(model_path: str) -> list[str]:
    """复制自官方 ``automot_utils.py``。"""
    if os.environ.get('USE_EMA_WEIGHTS', '0') == '1':
        ema = os.path.join(model_path, 'ema.safetensors')
        if os.path.isfile(ema):
            return [ema]
    single = os.path.join(model_path, 'model.safetensors')
    if os.path.isfile(single):
        return [single]
    files = sorted(glob.glob(os.path.join(model_path, 'model-*.safetensors')))
    if not files:
        raise FileNotFoundError('No safetensors files found in %s' % model_path)
    return files


def load_safetensors_weights_streaming(model, model_path: str):
    """复制自官方 ``automot_utils.py``，逐张量加载以避免内存峰值。"""
    import gc
    import torch
    from safetensors import safe_open

    files = _resolve_safetensor_files(model_path)
    model_state = model.state_dict()
    missing = set(model_state.keys())
    unexpected = []
    with torch.no_grad():
        for path in files:
            with safe_open(path, framework='pt', device='cpu') as handle:
                for key in handle.keys():
                    if key.startswith('bev_encoder.'):
                        continue
                    target = model_state.get(key)
                    if target is None:
                        unexpected.append(key)
                        continue
                    tensor = handle.get_tensor(key)
                    if tuple(tensor.shape) != tuple(target.shape):
                        unexpected.append(key)
                        del tensor
                        continue
                    if tensor.dtype != target.dtype:
                        tensor = tensor.to(dtype=target.dtype)
                    target.copy_(tensor)
                    missing.discard(key)
                    del tensor
            gc.collect()
    return list(missing), unexpected


def convert_model_dtype_with_exceptions(model, target_dtype, exclude_buffer_patterns=None):
    """复制自官方 ``automot_utils.py``，对 ``inv_freq`` 等 buffer 保持原精度。"""
    exclude_buffer_patterns = exclude_buffer_patterns or []
    for _, param in model.named_parameters():
        param.data = param.data.to(target_dtype)
    for name, buffer in model.named_buffers():
        if any(pattern in name for pattern in exclude_buffer_patterns):
            continue
        buffer.data = buffer.data.to(target_dtype)
    return model


# ---------------------------------------------------------------------------
# 主加载函数
# ---------------------------------------------------------------------------
def load_automot(settings) -> AutomotRuntime:
    """加载 AutoMoT 全部模型组件；失败时抛 :class:`BackendUnavailable`。"""
    src = os.path.abspath(os.path.expanduser(
        getattr(settings, 'automot_src', '/app/automot_src') or ''))
    model_path = os.path.abspath(os.path.expanduser(
        getattr(settings, 'automot_model_path', '') or ''))
    qwen_path = os.path.abspath(os.path.expanduser(
        getattr(settings, 'qwen3vl_path', '') or model_path))

    for label, path in (('AUTOMOT_SRC', src), ('AUTOMOT_MODEL_PATH', model_path),
                        ('QWEN3VL_PATH', qwen_path)):
        if not os.path.isdir(path):
            raise BackendUnavailable('%s directory not found: %s' % (label, path))
    config_file = os.path.join(model_path, 'config.json')
    if not os.path.isfile(config_file):
        raise BackendUnavailable('config.json not found in %s' % model_path)
    safetensors = os.path.join(model_path, 'model.safetensors')
    if not os.path.isfile(safetensors) and not glob.glob(os.path.join(model_path, 'model-*.safetensors')):
        raise BackendUnavailable('model.safetensors not found in %s' % model_path)

    _install_carla_stub()
    _install_shapely_stub()
    # 离线单体镜像：BEV 权重由 checkpoint 覆盖，禁止 timm 去 Hub 下载预训练权重。
    try:
        import timm as _timm
        _orig_create_model = _timm.create_model

        def _offline_create_model(*args, **kwargs):
            if kwargs.get('pretrained'):
                kwargs['pretrained'] = False
            return _orig_create_model(*args, **kwargs)

        _timm.create_model = _offline_create_model
    except Exception:
        pass

    # 环境变量必须在 import mot.modeling.automot 之前设置。
    os.environ.setdefault('QWEN3VL_PATH', qwen_path)
    os.environ.setdefault('QWEN3VL_PROCESSOR_PATH', qwen_path)
    os.environ.setdefault('QWEN3VL_TOKENIZER_PATH', qwen_path)

    for path in (src, os.path.join(src, 'Automot'),
                 os.path.join(src, 'Automot', 'mot')):
        if path not in sys.path:
            sys.path.insert(0, path)

    try:
        import gc
        import torch
        from transformers import AutoTokenizer
        from transformers.models.qwen3_vl.configuration_qwen3_vl import Qwen3VLVisionConfig
        from transformers.models.qwen3_vl.modeling_qwen3_vl import Qwen3VLVisionModel
        from safetensors import safe_open

        from mot.modeling.automot import (
            AutoMoT, AutoMoTConfig, Qwen3VLForConditionalGenerationMoT, Qwen3VLTextConfig,
        )
        import mot.modeling.automot.automot as automot_module
        from mot.modeling.bev_encoder.backbone_extractor import BEVEncoderBackboneExtractor
        from Automot.evaluation.inference import InterleaveInferencer
    except Exception as exc:
        raise BackendUnavailable('AutoMoT imports failed (install requirements-automot.txt): %s' % exc)

    automot_module.QWEN3VL_TOKENIZER_PATH = qwen_path
    automot_module.QWEN3VL_PROCESSOR_PATH = qwen_path

    if not torch.cuda.is_available():
        raise BackendUnavailable('CUDA is unavailable; AutoMoT requires a GPU')
    device_str = str(getattr(settings, 'device', 'cuda:0') or 'cuda:0')
    device = torch.device(device_str)

    random.seed(42)
    torch.manual_seed(42)
    torch.cuda.manual_seed_all(42)

    with open(config_file, 'r', encoding='utf-8') as fh:
        full_config = json.load(fh)
    text_cfg = dict(full_config['text_config'])
    vision_cfg = dict(full_config['vision_config'])
    llm_config = Qwen3VLTextConfig(**text_cfg)
    llm_config.qk_norm = True
    llm_config.tie_word_embeddings = True
    llm_config.layer_module = 'Qwen3VLMoTDecoderLayer'
    llm_config.mot_num_attention_heads = 16
    llm_config.mot_num_key_value_heads = 4
    llm_config.mot_intermediate_size = 4864
    vit_config = Qwen3VLVisionConfig(**vision_cfg)
    config = AutoMoTConfig(
        visual_und=True,
        llm_config=llm_config,
        vision_config=vit_config,
        connector_act='gelu_pytorch_tanh',
        interpolate_pos=False,
        reasoning_query_dim=588,
        reasoning_query_tokens=8,
        action_query_dim=588,
        action_query_tokens=26,
    )

    # 极速单体化：默认直接在目标 GPU 上构造模型，避免 13GB 权重在 CPU 上
    # 随机初始化后再整体搬运（官方 Reset 硬编码 120s，CPU 路径会超时）。
    fast_load = os.environ.get('IVFC_FAST_LOAD', '1') == '1'
    print('[automot] initializing model in bfloat16 on %s ...'
          % ('GPU' if fast_load else 'CPU'), flush=True)
    previous_dtype = torch.get_default_dtype()
    torch.set_default_dtype(torch.bfloat16)
    previous_device = None
    if fast_load:
        try:
            previous_device = torch.get_default_device()
        except Exception:
            previous_device = None
        torch.set_default_device(device)
    try:
        language_model = Qwen3VLForConditionalGenerationMoT(llm_config)
        vit_model = Qwen3VLVisionModel(vit_config)
        model = AutoMoT(language_model, vit_model, config)
    finally:
        torch.set_default_dtype(previous_dtype)
        if fast_load:
            try:
                torch.set_default_device(previous_device or torch.device('cpu'))
            except Exception:
                pass

    try:
        missing, unexpected = load_safetensors_weights_streaming(model, model_path)
        actual_missing = [k for k in missing if k != 'language_model.lm_head.weight']
        print('[automot] weights loaded: %d missing, %d unexpected'
              % (len(actual_missing), len(unexpected)), flush=True)
        model = convert_model_dtype_with_exceptions(
            model, torch.bfloat16, exclude_buffer_patterns=['inv_freq'])
        gc.collect()
        torch.cuda.empty_cache()
        model = model.to(device).eval()
    except Exception as exc:
        raise BackendUnavailable('Failed to load AutoMoT weights: %s' % exc)

    try:
        tokenizer = AutoTokenizer.from_pretrained(qwen_path)
        tokenizer, new_token_ids = add_special_tokens(tokenizer)
        model.language_model.tokenizer = tokenizer
        inferencer = InterleaveInferencer(
            model=model, tokenizer=tokenizer, vit_transform=None,
            new_token_ids=new_token_ids,
            max_num_tokens=int(getattr(settings, 'max_num_tokens', 16384) or 16384),
        )
    except Exception as exc:
        raise BackendUnavailable('Failed to build tokenizer / inferencer: %s' % exc)

    try:
        bev_state = {}
        # 支持分片 checkpoint（合并后的模型是 model-0000X-of-0000Y.safetensors）。
        weight_files = [safetensors] if os.path.isfile(safetensors) else \
            sorted(glob.glob(os.path.join(model_path, 'model-*.safetensors')))
        for weight_file in weight_files:
            with safe_open(weight_file, framework='pt', device='cpu') as handle:
                for key in handle.keys():
                    if key.startswith('bev_encoder.'):
                        bev_state[key[len('bev_encoder.'):]] = handle.get_tensor(key)
        if not bev_state:
            # 兼容独立 BEV 权重文件。
            for candidate in ('bev_model.safetensors', 'bev_encoder.safetensors'):
                path = os.path.join(model_path, candidate)
                if os.path.isfile(path):
                    with safe_open(path, framework='pt', device='cpu') as handle:
                        for key in handle.keys():
                            bev_state[key] = handle.get_tensor(key)
                    break
        if not bev_state:
            raise KeyError('no bev_encoder.* weights in %s' % model_path)
        bev_encoder = BEVEncoderBackboneExtractor(
            config_path=model_path, device=device_str, state_dict=bev_state)
        bev_encoder.eval()
        bev_encoder = bev_encoder.to(torch.bfloat16)
    except Exception as exc:
        raise BackendUnavailable('Failed to load BEV encoder: %s' % exc)

    gc.collect()
    torch.cuda.empty_cache()
    return AutomotRuntime(
        model=model, tokenizer=tokenizer, inferencer=inferencer,
        bev_encoder=bev_encoder, new_token_ids=new_token_ids,
        device=device, config=full_config,
    )


__all__ = ['AutomotRuntime', 'load_automot', 'add_special_tokens']
