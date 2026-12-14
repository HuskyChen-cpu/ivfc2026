# -*- coding: utf-8 -*-
"""远端模型后端：本机只做解码/控制，工作站只跑 AutoMoT 模型推理。

本机 ``DrivingAgent`` 完整运行（传感器 -> ego -> route -> BEV -> policy ->
controller -> safety），只有 :meth:`DrivingBackend.infer` 通过 HTTP/JSON 把紧凑
的 ``ModelInput`` 送到工作站的 ``remote_model_service``，再把
``TrajectoryPrediction`` 原样取回。因此 policy / controller 完全不需要知道
后端是本地还是远端。

协议（请求 POST /infer）
------------------------
::

    {
      "rgb_sequence": [{"format": "PNG", "shape": [256,512,3],
                        "dtype": "uint8", "data": "<base64-png>"}, ...],  # 4 帧
      "bev_rgb":       {"format": "PNG", "shape": [384,1024,3], ...},
                          # front 图已由客户端裁到模型输入尺寸（顶部 384 行 + 水平居中 1024 列）
      "bev_pre_cropped": true,  # 新版客户端标记：服务端不要再裁剪/缩放 bev_rgb
      "lidar_bev":     {"format": "raw", "shape": [1,256,256],
                        "dtype": "float32", "data": "<base64-bytes>"},
      "ivfc_bev_grid": {"format": "raw", "shape": [6,256,256],
                        "dtype": "float32", "data": "<base64-bytes>"},  # 6ch 预计算 BEV
      "bev_channel_names": ["camera_occupancy", ...],  # 可选，通道顺序说明
      "target_point": [x, y], "next_target_point": [x, y],
      "speed": float, "frame_idx": int, "timestamp": float,
      "ego_pose": [x, y, yaw], "remaining_distance": float,
      "route_ego": {...} | null, "ego_features": {...} | null,
      "command": str, "task": dict
    }

协议（响应 200）
----------------
::

    {"traj": [[f,l], ...6], "route": [[f,l], ...20], "decision": str,
     "source": "automot", "frame_idx": int, "timestamp": float,
     "ego_pose": [x,y,yaw], "latency_s": float, "meta": dict}

出错时返回非 200 且 JSON 里带 ``error`` 字符串。所有数组都用 base64+JSON，
**不使用 pickle**，也不新增 pip 依赖（Pillow 已在 requirements-agent.txt）。

``bev_pre_cropped`` 是向后兼容的可选字段：旧客户端不发送时，服务端按旧行为
（允许 900x1600 全图并由 ``AutomotBackend`` 裁剪）；旧服务端忽略该字段时，
收到的 384x1024 图在其内部裁剪里 ``side=(1024-1024)//2=0``，等价于不裁剪，
因此结果仍然正确。详见 ``docs/BEV_PRE_CROP_PROTOCOL.md``。

``ivfc_bev_grid`` / ``bev_channel_names`` 是另一组可选字段（6ch 预计算 BEV，
``(6,256,256) float32``）：旧客户端不发送、或旧服务端忽略时，整条链路保持原有
``lidar_bev`` 行为；工作站只有部署了对应的 BEV adapter 权重才会消费它。

本模块同时导出编解码函数，供工作站的 ``remote_model_service.py`` 复用：
服务与客户端必须共用同一份协议实现，避免两端格式漂移。
"""
from __future__ import annotations

import base64
import io
import json
import os
import urllib.error
import urllib.request
from typing import Any

import numpy as np

from ..contracts import BackendUnavailable, ModelInput, TrajectoryPrediction

DEFAULT_ENDPOINT = 'http://127.0.0.1:50052/infer'
DEFAULT_TIMEOUT = 60.0
# AutoMoT BEV encoder 官方图像输入：front 顶部 384 行、水平居中 1024 列。
BEV_CROP_HEIGHT = 384
BEV_CROP_WIDTH = 1024
# IVFC 6ch 预计算 BEV（训练侧 precompute_automot_features.py 的 bev_grid）。
IVFC_BEV_CHANNELS = 6
IVFC_BEV_HEIGHT = 256
IVFC_BEV_WIDTH = 256
IVFC_BEV_SHAPE = (IVFC_BEV_CHANNELS, IVFC_BEV_HEIGHT, IVFC_BEV_WIDTH)
_N_TRAJ = 6
_N_ROUTE = 20
_MAX_META_STR = 2048
_MAX_META_ITEMS = 32


# ---------------------------------------------------------------------------
# 通用数组编解码
# ---------------------------------------------------------------------------
def _as_uint8_rgb(arr: Any) -> np.ndarray:
    """把任意 (H,W,C) / (H,W) uint8 图像规范成连续的 HWC uint8 三通道。"""
    a = np.asarray(arr)
    if a.ndim == 2:
        a = a[..., None]
    if a.ndim != 3:
        raise ValueError('expected HWC image, got shape %s' % (a.shape,))
    if a.shape[2] == 4:       # SDK 是 BGRA；调用方一般已转 RGB，这里兜底去 alpha
        a = a[..., :3]
    elif a.shape[2] == 1:
        a = np.repeat(a, 3, axis=2)
    if a.shape[2] != 3:
        raise ValueError('expected 1/3/4 channels, got %d' % a.shape[2])
    return np.ascontiguousarray(a, dtype=np.uint8)


def encode_array(arr: Any, *, image: bool = False) -> dict | None:
    """编码一个数组。

    ``image=True`` 用 PNG（uint8 RGB，对自然图像远比 raw bytes 紧凑）；
    否则用 ``tobytes()`` + base64，并记录 shape/dtype 以便无损还原。
    """
    if arr is None:
        return None
    if image:
        rgb = _as_uint8_rgb(arr)
        try:
            from PIL import Image  # 延迟导入：无 Pillow 时退回 raw 编码
        except ImportError:
            Image = None
        if Image is not None:
            buf = io.BytesIO()
            Image.fromarray(rgb).save(buf, format='PNG')
            return {
                'format': 'PNG',
                'shape': list(rgb.shape),
                'dtype': 'uint8',
                'data': base64.b64encode(buf.getvalue()).decode('ascii'),
            }
        # 无 Pillow 的轻量测试环境用无损 raw；真实传输仍走 PNG。
        return {
            'format': 'raw',
            'shape': list(rgb.shape),
            'dtype': 'uint8',
            'data': base64.b64encode(rgb.tobytes()).decode('ascii'),
        }
    a = np.ascontiguousarray(np.asarray(arr))
    return {
        'format': 'raw',
        'shape': list(a.shape),
        'dtype': str(a.dtype),
        'data': base64.b64encode(a.tobytes()).decode('ascii'),
    }


def decode_array(obj: Any, *, dtype: Any = None) -> np.ndarray | None:
    """:func:`encode_array` 的逆操作；也接受普通的嵌套 list。"""
    if obj is None:
        return None
    if isinstance(obj, dict):
        fmt = str(obj.get('format', 'raw')).upper()
        raw = base64.b64decode(obj['data'])
        if fmt in ('PNG', 'JPEG', 'JPG'):
            try:
                from PIL import Image
            except ImportError as exc:
                raise ValueError('PNG/JPEG decoding requires Pillow') from exc
            with Image.open(io.BytesIO(raw)) as im:
                # copy() 确保拿到可写、连续的数组，不依赖 PIL 的内部缓冲。
                return np.array(im.convert('RGB'), dtype=np.uint8, copy=True)
        dt = np.dtype(obj.get('dtype') or dtype or 'float32')
        arr = np.frombuffer(raw, dtype=dt).copy()
        shape = tuple(int(v) for v in obj.get('shape', []))
        return arr.reshape(shape) if shape else arr
    arr = np.asarray(obj)
    return arr.astype(dtype, copy=False) if dtype is not None else arr


def _encode_point(value: Any) -> list[float]:
    a = np.asarray(value, dtype=np.float64).reshape(-1)
    a = np.nan_to_num(a, nan=0.0, posinf=0.0, neginf=0.0)
    if a.size < 2:
        a = np.concatenate((a, np.zeros(2 - a.size)))
    return [float(a[0]), float(a[1])]


def _pose3(value: Any) -> tuple[float, float, float]:
    try:
        vals = [float(v) for v in value]
    except (TypeError, ValueError):
        return (0.0, 0.0, 0.0)
    if len(vals) < 3:
        vals = vals + [0.0] * (3 - len(vals))
    return (vals[0], vals[1], vals[2])


def _json_safe(value: Any) -> Any:
    """把 task 等自由字段转成 JSON 可序列化结构。"""
    if value is None or isinstance(value, (bool, int, float, str)):
        return value
    if isinstance(value, np.ndarray):
        return value.tolist()
    if isinstance(value, (np.integer,)):
        return int(value)
    if isinstance(value, (np.floating,)):
        return float(value)
    if isinstance(value, dict):
        return {str(k): _json_safe(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [_json_safe(v) for v in value]
    return str(value)


def sanitize_meta(meta: Any) -> dict:
    """截断 prompt 之类的长文本，限制响应体积。"""
    out: dict[str, Any] = {}
    if not isinstance(meta, dict):
        return out
    for i, (key, value) in enumerate(meta.items()):
        if i >= _MAX_META_ITEMS:
            out['__truncated__'] = True
            break
        if isinstance(value, str) and len(value) > _MAX_META_STR:
            out[str(key)] = value[:_MAX_META_STR] + '...<truncated>'
        else:
            out[str(key)] = _json_safe(value)
    return out


# ---------------------------------------------------------------------------
# BEV 图像预裁剪（客户端/服务端共用的协议约定）
# ---------------------------------------------------------------------------
def crop_bev_rgb(arr: Any) -> Any:
    """把 front RGB 裁到模型输入尺寸 ``(384, 1024, ...)``。

    只裁空间维度，不碰通道（通道规范化由 :func:`_as_uint8_rgb` 完成）。
    ``arr`` 已经是 384x1024 时原样返回，避免重复裁剪；尺寸不足时原样返回，
    由服务端按旧行为处理（``AutomotBackend`` 会 resize）。
    """
    if arr is None:
        return None
    a = np.asarray(arr)
    if a.ndim != 3:
        return arr
    h, w = a.shape[:2]
    if h == BEV_CROP_HEIGHT and w == BEV_CROP_WIDTH:
        return a
    if h >= BEV_CROP_HEIGHT and w >= BEV_CROP_WIDTH:
        side = (w - BEV_CROP_WIDTH) // 2
        return np.ascontiguousarray(
            a[:BEV_CROP_HEIGHT, side:side + BEV_CROP_WIDTH])
    return arr


def is_bev_pre_cropped(arr: Any) -> bool:
    """``bev_pre_cropped`` 字段取值：只有恰好 384x1024 才标记为已裁剪。"""
    if arr is None:
        return False
    a = np.asarray(arr)
    return a.ndim == 3 and a.shape[:2] == (BEV_CROP_HEIGHT, BEV_CROP_WIDTH)


def validate_pre_cropped_bev(bev_rgb: Any, bev_pre_cropped: bool) -> None:
    """服务端校验：``bev_pre_cropped=true`` 时图像必须恰为 384x1024x3。

    校验通过后 ``automot_backend`` 内部裁剪的 ``side`` 为 0，等同于跳过裁剪；
    校验失败则拒绝请求（400），避免对已裁剪图二次裁剪/resize 造成形状错误。
    """
    if not bev_pre_cropped:
        return
    shape = tuple(int(v) for v in np.asarray(bev_rgb).shape) \
        if bev_rgb is not None else None
    if shape != (BEV_CROP_HEIGHT, BEV_CROP_WIDTH, 3):
        raise ValueError(
            'bev_pre_cropped=true requires bev_rgb shape [384,1024,3], got %s'
            % (list(shape) if shape is not None else None,))


def validate_ivfc_bev_grid(arr: Any) -> np.ndarray:
    """校验并规范化 6ch 预计算 BEV：必须是 ``(6,256,256)``，统一为 float32。

    形状不符直接抛 :class:`ValueError`（服务端据此回 400），避免错误形状的
    张量悄悄喂进 BEV adapter。dtype 不强制，调用方给 float64 等会自动转 float32。
    """
    grid = np.ascontiguousarray(np.asarray(arr), dtype=np.float32)
    if grid.shape != IVFC_BEV_SHAPE:
        raise ValueError('ivfc_bev_grid requires shape [6,256,256], got %s'
                         % (list(grid.shape),))
    return grid


# ---------------------------------------------------------------------------
# ModelInput <-> JSON
# ---------------------------------------------------------------------------
def encode_model_input(model_input: ModelInput) -> dict:
    """把 :class:`ModelInput` 编码为 POST /infer 的 JSON 可序列化 dict。

    ``bev_rgb`` 在编码前先裁成模型输入尺寸（384x1024），并用
    ``bev_pre_cropped=true`` 告知服务端不要再裁剪；缺失/False 时服务端按旧行为。
    ``ivfc_bev_grid`` 走现有 :func:`encode_array` 的 raw base64（无新增依赖）；
    没有预计算特征时编码为 ``None``，老服务端忽略该键即可。
    """
    frames = getattr(model_input, 'rgb_sequence', None) or []
    raw_bev = getattr(model_input, 'bev_rgb', None)
    bev_rgb = crop_bev_rgb(raw_bev)
    return {
        'frame_idx': int(getattr(model_input, 'frame_idx', 0) or 0),
        'timestamp': float(getattr(model_input, 'timestamp', 0.0) or 0.0),
        'rgb_sequence': [encode_array(f, image=True) for f in frames],
        # 客户端已裁到 384x1024；旧服务端忽略该标记也不会重复裁剪（side=0）。
        'bev_rgb': encode_array(bev_rgb, image=True),
        'bev_pre_cropped': bool(is_bev_pre_cropped(bev_rgb)),
        'lidar_bev': encode_array(getattr(model_input, 'lidar_bev', None)),
        'ivfc_bev_grid': encode_array(
            getattr(model_input, 'ivfc_bev_grid', None)),
        'bev_channel_names': _json_safe(
            getattr(model_input, 'bev_channel_names', None)),
        'ego_features': encode_array(getattr(model_input, 'ego_features', None)),
        'target_point': _encode_point(getattr(model_input, 'target_point', None)),
        'next_target_point': _encode_point(
            getattr(model_input, 'next_target_point', None)),
        'speed': float(getattr(model_input, 'speed', 0.0) or 0.0),
        'route_ego': encode_array(getattr(model_input, 'route_ego', None)),
        'route_world': encode_array(getattr(model_input, 'route_world', None)),
        'command': str(getattr(model_input, 'command', '') or ''),
        'task': _json_safe(getattr(model_input, 'task', None)),
        'ego_pose': list(_pose3(getattr(model_input, 'ego_pose', None))),
        'remaining_distance': float(
            getattr(model_input, 'remaining_distance', 1e9)),
    }


def decode_model_input(payload: dict) -> ModelInput:
    """:func:`encode_model_input` 的逆操作（服务端使用）。

    ``bev_pre_cropped`` 是新增的可选字段：只记录到返回实例的
    ``bev_pre_cropped`` 属性上供服务端/回环测试读取，**不改变其他字段的解码**。
    字段缺失时按 ``False`` 处理（旧客户端 -> 旧行为）。
    ``ivfc_bev_grid`` 同样可选：缺失时为 ``None``（后端走 lidar_bev fallback），
    存在时用 :func:`validate_ivfc_bev_grid` 严格校验 ``(6,256,256)``。
    """
    if not isinstance(payload, dict):
        raise ValueError('ModelInput payload must be a JSON object')
    lidar_bev = decode_array(payload.get('lidar_bev'), dtype=np.float32)
    if lidar_bev is not None:
        lidar_bev = np.ascontiguousarray(lidar_bev, dtype=np.float32)
        if lidar_bev.ndim == 2:
            lidar_bev = lidar_bev[None, ...]
    ivfc_bev_grid = decode_array(payload.get('ivfc_bev_grid'), dtype=np.float32)
    if ivfc_bev_grid is not None:
        ivfc_bev_grid = validate_ivfc_bev_grid(ivfc_bev_grid)
    raw_names = payload.get('bev_channel_names')
    if raw_names is None:
        bev_channel_names = None
    elif isinstance(raw_names, (list, tuple)):
        bev_channel_names = [str(name) for name in raw_names]
    else:
        raise ValueError('bev_channel_names must be a list of strings')
    out = ModelInput(
        frame_idx=int(payload.get('frame_idx', 0) or 0),
        timestamp=float(payload.get('timestamp', 0.0) or 0.0),
        rgb_sequence=[decode_array(f, dtype=np.uint8)
                      for f in (payload.get('rgb_sequence') or [])],
        bev_rgb=decode_array(payload.get('bev_rgb'), dtype=np.uint8),
        lidar_bev=lidar_bev,
        ivfc_bev_grid=ivfc_bev_grid,
        bev_channel_names=bev_channel_names,
        ego_features=decode_array(payload.get('ego_features'), dtype=np.float32),
        target_point=_encode_point(payload.get('target_point')),
        next_target_point=_encode_point(payload.get('next_target_point')),
        speed=float(payload.get('speed', 0.0) or 0.0),
        route_ego=decode_array(payload.get('route_ego'), dtype=np.float32),
        route_world=decode_array(payload.get('route_world'), dtype=np.float32),
        command=str(payload.get('command', '') or ''),
        task=payload.get('task') or {},
        ego_pose=_pose3(payload.get('ego_pose')),
        remaining_distance=float(payload.get('remaining_distance', 1e9)),
    )
    out.bev_pre_cropped = bool(payload.get('bev_pre_cropped', False))
    return out


# ---------------------------------------------------------------------------
# TrajectoryPrediction <-> JSON
# ---------------------------------------------------------------------------
def _points_to_list(arr: Any, n: int) -> list[list[float]]:
    """规整为恰好 n 个 [forward, right] 点，不足时用最后一点补齐。"""
    a = np.asarray(arr, dtype=np.float32)
    if a.size == 0:
        return np.zeros((n, 2), dtype=np.float32).tolist()
    a = np.nan_to_num(a, nan=0.0, posinf=0.0, neginf=0.0).reshape(-1, 2)[:n]
    if len(a) < n:
        pad = np.repeat(a[-1:], n - len(a), axis=0)
        a = np.concatenate((a, pad), axis=0)
    return np.ascontiguousarray(a, dtype=np.float32).tolist()


def encode_prediction(pred: TrajectoryPrediction) -> dict:
    """:class:`TrajectoryPrediction` -> 响应 JSON dict。"""
    return {
        'traj': _points_to_list(pred.traj, _N_TRAJ),
        'route': _points_to_list(pred.route, _N_ROUTE),
        'decision': str(getattr(pred, 'decision', '') or ''),
        'source': str(getattr(pred, 'source', '') or 'automot'),
        'frame_idx': int(getattr(pred, 'frame_idx', 0) or 0),
        'timestamp': float(getattr(pred, 'timestamp', 0.0) or 0.0),
        'ego_pose': list(_pose3(getattr(pred, 'ego_pose', None))),
        'latency_s': float(getattr(pred, 'latency_s', 0.0) or 0.0),
        'meta': sanitize_meta(getattr(pred, 'meta', None)),
    }


def _decode_points(value: Any, n: int, label: str) -> np.ndarray:
    if value is None:
        raise BackendUnavailable('remote response missing %s' % label)
    try:
        a = np.asarray(value, dtype=np.float32)
    except (TypeError, ValueError) as exc:
        raise BackendUnavailable('invalid %s in remote response: %s'
                                 % (label, exc)) from exc
    if a.size == 0:
        raise BackendUnavailable('empty %s in remote response' % label)
    a = np.nan_to_num(a, nan=0.0, posinf=0.0, neginf=0.0).reshape(-1, 2)[:n]
    if len(a) < n:  # 与 encode_prediction 对称：保证协议形状稳定
        a = np.concatenate((a, np.repeat(a[-1:], n - len(a), axis=0)), axis=0)
    return np.ascontiguousarray(a, dtype=np.float32)


def decode_prediction(payload: dict) -> TrajectoryPrediction:
    """响应 JSON dict -> :class:`TrajectoryPrediction`；错误负载直接抛异常。"""
    if not isinstance(payload, dict):
        raise BackendUnavailable('remote response is not a JSON object')
    error = payload.get('error')
    if error:
        raise BackendUnavailable('remote model service error: %s' % error)
    return TrajectoryPrediction(
        traj=_decode_points(payload.get('traj'), _N_TRAJ, 'traj'),
        route=_decode_points(payload.get('route'), _N_ROUTE, 'route'),
        decision=str(payload.get('decision', '') or ''),
        source=str(payload.get('source', '') or 'automot'),
        frame_idx=int(payload.get('frame_idx', 0) or 0),
        timestamp=float(payload.get('timestamp', 0.0) or 0.0),
        ego_pose=_pose3(payload.get('ego_pose')),
        latency_s=float(payload.get('latency_s', 0.0) or 0.0),
        meta=payload.get('meta') or {},
    )


# ---------------------------------------------------------------------------
# DrivingBackend 实现
# ---------------------------------------------------------------------------
class RemoteBackend:
    """把 infer 代理给工作站上的 AutoMoT HTTP 服务。

    接口与 ``RuleBackend`` / ``AutomotBackend`` 完全一致，返回同一
    :class:`TrajectoryPrediction`。网络/服务异常一律抛
    :class:`BackendUnavailable`，由 ``policy.py`` 现有的 fallback 处理。
    """

    name = 'remote'

    def __init__(self, settings=None):
        self.settings = settings
        self.endpoint = str(
            getattr(settings, 'remote_endpoint', None)
            or os.environ.get('IVFC_MODEL_ENDPOINT')
            or DEFAULT_ENDPOINT
        ).strip()
        raw_timeout = getattr(settings, 'remote_timeout', None)
        if raw_timeout is None:
            raw_timeout = os.environ.get('IVFC_MODEL_TIMEOUT', DEFAULT_TIMEOUT)
        try:
            self.timeout = float(raw_timeout)
        except (TypeError, ValueError):
            self.timeout = DEFAULT_TIMEOUT
        self._loaded = False
        self._closed = False
        self.calls = 0

    def load(self) -> None:
        """无需加载 13 GB 权重：模型常驻工作站服务进程。

        这里刻意不做网络健康检查——服务暂时不可达时仍应创建后端，让
        ``infer`` 抛错并走 policy 的逐次/永久 fallback。主动探活请用
        ``remote_model_probe.py`` 或服务的 ``/health``。
        """
        self._loaded = True

    def infer(self, model_input: ModelInput) -> TrajectoryPrediction:
        if self._closed:
            raise BackendUnavailable('RemoteBackend is closed')
        payload = encode_model_input(model_input)
        body = json.dumps(payload, ensure_ascii=False).encode('utf-8')
        request = urllib.request.Request(
            self.endpoint,
            data=body,
            headers={'Content-Type': 'application/json; charset=utf-8',
                     'Accept': 'application/json'},
            method='POST',
        )
        try:
            with urllib.request.urlopen(request, timeout=self.timeout) as response:
                status = int(getattr(response, 'status', 200) or 200)
                raw = response.read()
        except urllib.error.HTTPError as exc:
            try:
                detail = _error_detail(exc.read())
            except Exception:  # noqa: BLE001 - 读错误响应失败也要给出可用信息
                detail = str(exc)
            finally:
                try:
                    exc.close()
                except Exception:
                    pass
            raise BackendUnavailable('model service HTTP %s: %s'
                                     % (exc.code, detail)) from exc
        except (urllib.error.URLError, OSError) as exc:
            raise BackendUnavailable('model service unreachable at %s: %s'
                                     % (self.endpoint, exc)) from exc

        if not 200 <= status < 300:
            raise BackendUnavailable('model service HTTP %s: %s'
                                     % (status, _error_detail(raw)))
        try:
            data = json.loads(raw.decode('utf-8'))
        except (UnicodeDecodeError, json.JSONDecodeError) as exc:
            raise BackendUnavailable('invalid JSON from model service: %s' % exc) from exc

        self.calls += 1
        return decode_prediction(data)

    def close(self) -> None:
        """幂等；urllib 每次请求独立连接，没有常驻资源需要释放。"""
        self._closed = True
        self._loaded = False


def _error_detail(raw: bytes) -> str:
    try:
        obj = json.loads(raw.decode('utf-8'))
        if isinstance(obj, dict) and obj.get('error'):
            return str(obj['error'])
    except (UnicodeDecodeError, json.JSONDecodeError, AttributeError):
        pass
    try:
        return raw.decode('utf-8', errors='replace')[:300]
    except Exception:  # noqa: BLE001
        return 'unknown error'


__all__ = [
    'DEFAULT_ENDPOINT', 'DEFAULT_TIMEOUT', 'RemoteBackend',
    'BEV_CROP_HEIGHT', 'BEV_CROP_WIDTH',
    'IVFC_BEV_CHANNELS', 'IVFC_BEV_HEIGHT', 'IVFC_BEV_WIDTH', 'IVFC_BEV_SHAPE',
    'crop_bev_rgb', 'is_bev_pre_cropped', 'validate_pre_cropped_bev',
    'validate_ivfc_bev_grid',
    'encode_array', 'decode_array', 'encode_model_input', 'decode_model_input',
    'encode_prediction', 'decode_prediction', 'sanitize_meta',
]
