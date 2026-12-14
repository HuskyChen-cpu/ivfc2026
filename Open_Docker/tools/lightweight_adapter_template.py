# -*- coding: utf-8 -*-
"""1.36M 紧凑控制策略 -> IVFC 2026 的接口模板（只依赖 numpy，不加载真实模型）。

本文件是**新增文件**，不修改任何现有框架代码。用途：

1. 把 ``ivfc_agent.contracts.ModelInput`` 转成公开 ONNX 策略的四个输入张量：
   ``vision/lidar/telemetry/waypoints``，每个都是 5 帧堆叠；
2. 把策略输出 ``controls (3,) = throttle, brake, steer`` 转成 IVFC 控制字典；
3. 提供 numpy ``MockLowParamBackend``，可在下载模型前跑通接口/数据流；
4. 展示两种接法：``DrivingBackend``（返回 TrajectoryPrediction）与独立 Agent
   （绕过轨迹控制器，直接下发控制字典）。

公开模型信息（**不下载**）：
  GitHub  https://github.com/JordyKieto/carla-imitation-learning
  ONNX    https://huggingface.co/jordykieto/carla-imitation-learning (policy.onnx)
  样本    https://github.com/JordyKieto/carla-imitation-learning/tree/main/samples

用法（在 Open_Docker 目录下）：
  python tools/lightweight_adapter_template.py --self-test
  python tools/lightweight_adapter_template.py --self-test --frames 20 --print-feeds
"""
from __future__ import annotations

import argparse
import os
import sys
import time
from collections import deque
from types import SimpleNamespace
from typing import Any

import numpy as np

# 允许在 Open_Docker 目录下直接运行；框架不可用时退化为 duck typing。
_EXAMPLES = os.path.normpath(
    os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'sdk', 'examples'))
if _EXAMPLES not in sys.path:
    sys.path.insert(0, _EXAMPLES)

_HAS_FRAMEWORK = True
try:
    from ivfc_agent.contracts import (  # noqa: F401
        BackendUnavailable,
        DrivingBackend,
        ModelInput,
        TrajectoryPrediction,
    )
    from ivfc_agent.controller import sanitize_control as _framework_sanitize_control
except Exception:  # pragma: no cover - 仅在框架未装到 PYTHONPATH 时触发
    _HAS_FRAMEWORK = False
    BackendUnavailable = RuntimeError  # type: ignore[misc,assignment]
    DrivingBackend = Any  # type: ignore[misc,assignment]
    ModelInput = Any  # type: ignore[misc,assignment]
    TrajectoryPrediction = Any  # type: ignore[misc,assignment]
    _framework_sanitize_control = None

try:
    from ivfc_agent.runtime import DrivingAgent as _BaseAgent  # noqa: F401
except Exception:  # pragma: no cover
    _BaseAgent = object


# ---------------------------------------------------------------------------
# 公开 ONNX 策略的张量约定（来自论文/仓库 README，勿随意改）
# ---------------------------------------------------------------------------
K_FRAMES = 5                 # 5 帧历史，0.05 s 间隔 = 0.25 s
IMG_HW = (96, 96)            # 模型输入 96x96x3，RGB/255
LIDAR_HW = (64, 64)          # BEV：x∈[0,30] m，y∈[-10,10] m，max 归一化
TELEM_DIM = 5
WAYPOINTS_N = 25             # 25 个车道点，间距 2 m
WAYPOINTS_DIM = 3

CONTROL_KEYS = ('throttle', 'brake', 'steer', 'reverse', 'hand_brake')

# IVFC 默认 BEV：±32 m，4 px/m，输出 (C, H=y, W=x)
_IVFC_BEV_MIN = -32.0
_IVFC_BEV_PPM = 4.0


def _finite(value: Any, default: float = 0.0) -> float:
    try:
        out = float(value)
    except (TypeError, ValueError):
        return default
    return out if np.isfinite(out) else default


def _clip(value: float, low: float, high: float) -> float:
    return float(min(max(value, low), high))


def resize_rgb(rgb: np.ndarray, size: tuple[int, int] = IMG_HW) -> np.ndarray:
    """RGB uint8 -> 指定尺寸 RGB uint8；PIL 不可用时退回 numpy 最近邻。"""
    arr = np.asarray(rgb)
    if arr.ndim != 3 or arr.shape[2] < 3:
        return np.zeros((size[1], size[0], 3), dtype=np.uint8)
    arr = np.ascontiguousarray(arr[..., :3], dtype=np.uint8)
    try:
        from PIL import Image
        return np.asarray(Image.fromarray(arr).resize(size, Image.Resampling.BILINEAR),
                          dtype=np.uint8)
    except Exception:
        src_h, src_w = arr.shape[:2]
        rows = np.linspace(0, src_h - 1, size[1]).astype(np.int64)
        cols = np.linspace(0, src_w - 1, size[0]).astype(np.int64)
        return arr[rows[:, None], cols[None, :], :3]


def ivfc_bev_to_policy_bev(lidar_bev: np.ndarray | None) -> np.ndarray:
    """IVFC (C,256,256) BEV -> 策略 (64,64,1) BEV。

    IVFC 网格：x,y ∈ [-32,32]，4 px/m，行索引 = y，列索引 = x（见 bev.py）。
    策略网格：x ∈ [0,30]，y ∈ [-10,10]，64x64，逐 bin 计数后除以最大值。
    多通道时取通道最大值；内容来自 IVFC 已有的 ego 系 LiDAR BEV，不重算点云。
    """
    out = np.zeros((LIDAR_HW[0], LIDAR_HW[1], 1), dtype=np.float32)
    if lidar_bev is None:
        return out
    grid = np.asarray(lidar_bev, dtype=np.float32)
    if grid.ndim == 2:
        grid = grid[None, ...]
    if grid.ndim != 3 or grid.shape[-1] < 2 or grid.shape[-2] < 2 or grid.size == 0:
        return out
    plane = np.max(grid, axis=0)               # (H=y, W=x)
    h, w = plane.shape
    src_edges_x = _IVFC_BEV_MIN + np.arange(w + 1) / _IVFC_BEV_PPM
    src_edges_y = _IVFC_BEV_MIN + np.arange(h + 1) / _IVFC_BEV_PPM
    tx = np.linspace(0.0, 30.0, LIDAR_HW[1] + 1)[:-1] + 30.0 / (2 * LIDAR_HW[1])
    ty = np.linspace(-10.0, 10.0, LIDAR_HW[0] + 1)[:-1] + 20.0 / (2 * LIDAR_HW[0])
    col = np.clip(np.searchsorted(src_edges_x, tx, side='right') - 1, 0, w - 1)
    row = np.clip(np.searchsorted(src_edges_y, ty, side='right') - 1, 0, h - 1)
    crop = plane[np.ix_(row, col)]
    peak = float(np.max(crop))
    if np.isfinite(peak) and peak > 1e-6:
        crop = crop / peak
    out[..., 0] = np.nan_to_num(crop, nan=0.0, posinf=0.0, neginf=0.0)
    return out.astype(np.float32, copy=False)


def _resample_xy(points: Any, count: int, spacing: float) -> np.ndarray:
    """按弧长把 (N,2) 点列重采样到 count 点，间距 spacing；不足时沿末端外推。"""
    pts = np.asarray(points, dtype=np.float64).reshape(-1, 2)
    pts = pts[np.isfinite(pts).all(axis=1)]
    if len(pts) == 0:
        return np.zeros((count, 2), dtype=np.float64)
    keep = [0]
    for i in range(1, len(pts)):
        if np.linalg.norm(pts[i] - pts[keep[-1]]) > 1e-6:
            keep.append(i)
    pts = pts[keep]
    if len(pts) == 1:
        direction = np.array([1.0, 0.0], dtype=np.float64)
    else:
        direction = pts[-1] - pts[-2]
        norm = np.linalg.norm(direction)
        direction = direction / norm if norm > 1e-9 else np.array([1.0, 0.0])
    s = np.concatenate(([0.0], np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))))
    needed = spacing * (count - 1)
    if s[-1] < needed:
        extra = np.array([pts[-1] + direction * (needed - s[-1])])
        pts = np.vstack((pts, extra))
        s = np.concatenate((s, [needed]))
    queries = np.arange(count, dtype=np.float64) * spacing
    return np.column_stack((np.interp(queries, s, pts[:, 0]),
                            np.interp(queries, s, pts[:, 1])))


def route_to_waypoints(route_ego: Any) -> np.ndarray:
    """ModelInput.route_ego -> 策略 (25,3) = (x/d, y/d, min(d,50)/50)。

    IVFC route_ego 是 ego 系 [forward, lateral]（CARLA 左手系，+y=右），与
    原策略的 CARLA ego 系约定一致；若换成 ISO 8855 需先翻转 y。
    """
    xy = _resample_xy(route_ego, WAYPOINTS_N, 2.0)
    dist = np.linalg.norm(xy, axis=1)
    safe = np.where(dist < 1e-4, 1.0, dist)
    out = np.zeros((WAYPOINTS_N, WAYPOINTS_DIM), dtype=np.float32)
    out[:, 0] = xy[:, 0] / safe
    out[:, 1] = xy[:, 1] / safe
    out[dist < 1e-4, 1] = 0.0
    out[:, 2] = np.clip(dist, 0.0, 50.0) / 50.0
    return out


def telemetry_from_model_input(model_input: Any) -> np.ndarray:
    """构造策略的 5 维遥测；前两项按原实现故意相同。

    IVFC 的 ego_features(17,) 里 [5]=speed/20，[13]=accel/10，[12]=yaw_rate/2。
    IVFC 没有直接的 v_lateral，先用 0（首轮数据流验证足够；追求精度需改 ego_state）。
    """
    feat = np.asarray(getattr(model_input, 'ego_features', None), dtype=np.float32).reshape(-1)
    speed = _finite(getattr(model_input, 'speed', 0.0), 0.0)
    if feat.size >= 17:
        speed_mps = _finite(feat[5], 0.0) * 20.0
        accel = abs(_finite(feat[13], 0.0)) * 10.0
    else:
        speed_mps, accel = speed, 0.0
    vf = speed_mps
    vl = 0.0
    return np.array([
        np.tanh(speed_mps / 20.0),
        np.tanh(3.6 * speed_mps / 72.0),
        np.tanh(accel / 5.0),
        np.tanh(vf / 20.0),
        np.tanh(vl / 20.0),
    ], dtype=np.float32)


class TemporalStack:
    """自己维护 5 帧连续历史，避免改动 config.py 的 history_frames=4/stride=5。

    配合 ``IVFC_MODEL_PERIOD_STEPS=1``，每个 20 Hz Step 推一帧；缺帧时在最旧侧
    重复补齐（与原训练/部署的 reset padding 行为一致）。
    """

    def __init__(self, k: int = K_FRAMES) -> None:
        self.k = max(1, int(k))
        self.vision: deque[np.ndarray] = deque(maxlen=self.k)
        self.lidar: deque[np.ndarray] = deque(maxlen=self.k)
        self.telemetry: deque[np.ndarray] = deque(maxlen=self.k)
        self.waypoints: deque[np.ndarray] = deque(maxlen=self.k)

    def push(self, model_input: Any) -> None:
        seq = list(getattr(model_input, 'rgb_sequence', None) or [])
        if seq:
            rgb = resize_rgb(seq[-1], IMG_HW).astype(np.float32) / 255.0
        else:
            rgb = np.zeros((IMG_HW[1], IMG_HW[0], 3), dtype=np.float32)
        self.vision.append(rgb)
        self.lidar.append(ivfc_bev_to_policy_bev(getattr(model_input, 'lidar_bev', None)))
        self.telemetry.append(telemetry_from_model_input(model_input))
        self.waypoints.append(route_to_waypoints(getattr(model_input, 'route_ego', None)))

    def feeds(self) -> dict[str, np.ndarray]:
        def _stack(buf: deque[np.ndarray], shape: tuple[int, ...]) -> np.ndarray:
            frames = list(buf)
            if not frames:
                frames = [np.zeros(shape, dtype=np.float32)]
            while len(frames) < self.k:
                frames.insert(0, frames[0])
            return np.stack(frames, axis=0)[None, ...].astype(np.float32, copy=False)

        return {
            'vision': _stack(self.vision, (IMG_HW[1], IMG_HW[0], 3)),
            'lidar': _stack(self.lidar, (LIDAR_HW[0], LIDAR_HW[1], 1)),
            'telemetry': _stack(self.telemetry, (TELEM_DIM,)),
            'waypoints': _stack(self.waypoints, (WAYPOINTS_N, WAYPOINTS_DIM)),
        }


def build_policy_feeds(model_input: Any, stack: TemporalStack) -> dict[str, np.ndarray]:
    stack.push(model_input)
    return stack.feeds()


# ---------------------------------------------------------------------------
# mock 前向：不加载任何模型，只验证形状与非零控制
# ---------------------------------------------------------------------------
def mock_policy_forward(feeds: dict[str, np.ndarray]) -> np.ndarray:
    """返回 (3,) = throttle, brake, steer；数值非零以便闭环立刻能看到车动。"""
    wp = feeds['waypoints'][0, -1]
    steer = float(np.clip(np.mean(wp[:12, 1]) * 0.8, -1.0, 1.0))
    return np.array([0.35, 0.0, steer], dtype=np.float32)


def policy_output_to_control(action: Any) -> dict[str, Any]:
    """ONNX controls(3,) -> IVFC 官方五字段控制字典。"""
    arr = np.asarray(action, dtype=np.float64).reshape(-1)
    if arr.size < 3:
        arr = np.pad(arr, (0, 3 - arr.size))
    control = {
        'throttle': _clip(_finite(arr[0]), 0.0, 1.0),
        'brake': _clip(_finite(arr[1]), 0.0, 1.0),
        'steer': _clip(_finite(arr[2]), -1.0, 1.0),
        'reverse': False,
        'hand_brake': False,
    }
    if _framework_sanitize_control is not None:
        return _framework_sanitize_control(control)
    for key in ('throttle', 'brake', 'steer'):
        if not np.isfinite(control[key]):
            control[key] = 1.0 if key == 'brake' else 0.0
    return control


def control_to_trajectory(model_input: Any, control: dict[str, Any]) -> tuple[np.ndarray, np.ndarray, float]:
    """把直接控制量转成 (6,2) traj + (20,2) route，便于复用 AsyncPolicy。

    注意：controller 会按 traj 重新算油门/刹车/转向，**这会覆盖策略的 steer**。
    真正验证“纯控制策略”请用下面的 DirectControlAgent；这里仅用于零改框架接入。
    """
    route = _resample_xy(getattr(model_input, 'route_ego', None), 20, 2.0)
    target_speed = max(0.0, _finite(control.get('throttle')) * 8.0
                       - _finite(control.get('brake')) * 8.0)
    if _finite(control.get('brake')) < 0.5:
        target_speed = max(target_speed, 1.5)
    s = np.concatenate(([0.0], np.cumsum(np.linalg.norm(np.diff(route, axis=0), axis=1))))
    dist = target_speed * 0.5 * np.arange(1, 7, dtype=np.float64)
    traj = np.column_stack((np.interp(dist, s, route[:, 0]),
                            np.interp(dist, s, route[:, 1])))
    return (traj.astype(np.float32), route.astype(np.float32), float(target_speed))


def _make_prediction(model_input: Any, control: dict[str, Any],
                     source: str, latency_s: float) -> Any:
    traj, route, target_speed = control_to_trajectory(model_input, control)
    meta = {'direct_control': dict(control), 'target_speed': target_speed}
    if _HAS_FRAMEWORK:
        return TrajectoryPrediction(
            traj=traj, route=route, decision=source, source=source,
            frame_idx=int(getattr(model_input, 'frame_idx', 0) or 0),
            timestamp=_finite(getattr(model_input, 'timestamp', 0.0), 0.0),
            ego_pose=tuple(getattr(model_input, 'ego_pose', (0.0, 0.0, 0.0))),
            latency_s=float(latency_s), meta=meta,
        )
    return SimpleNamespace(
        traj=traj, route=route, decision=source, source=source, meta=meta,
        frame_idx=0, timestamp=0.0, ego_pose=(0.0, 0.0, 0.0), latency_s=float(latency_s),
    )


class MockLowParamBackend:
    """numpy mock：接口与真后端一致，输出非零控制；可在下载模型前跑通数据流。"""

    name = 'lightweight_mock'

    def __init__(self, settings: Any = None) -> None:
        self.settings = settings
        self.stack = TemporalStack()
        self._loaded = False
        self.last_feeds: dict[str, np.ndarray] | None = None

    def load(self) -> None:
        self._loaded = True

    def infer(self, model_input: Any) -> Any:
        t0 = time.perf_counter()
        feeds = build_policy_feeds(model_input, self.stack)
        action = mock_policy_forward(feeds)
        control = policy_output_to_control(action)
        pred = _make_prediction(model_input, control, self.name, time.perf_counter() - t0)
        if hasattr(pred, 'meta'):
            pred.meta['action'] = action.tolist()
        self.last_feeds = feeds
        return pred

    def close(self) -> None:
        self._loaded = False


class OnnxLowParamBackendStub:
    """真后端接口占位：**默认拒绝加载**，需用户批准下载/启用后才实现。

    启用时的最小实现（不要由本模板自动执行）：:

        import onnxruntime as ort
        self.session = ort.InferenceSession(self.path)
        feeds = build_policy_feeds(model_input, self.stack)
        action = self.session.run(['controls'], feeds)[0][0]
        control = policy_output_to_control(action)

    输入名 ``vision/lidar/telemetry/waypoints`` 与 build_policy_feeds 的返回一致。
    """

    name = 'lightweight_onnx'

    def __init__(self, onnx_path: str | None = None) -> None:
        self.path = str(onnx_path or os.environ.get('IVFC_LIGHTWEIGHT_ONNX', ''))

    def load(self) -> None:
        raise BackendUnavailable(
            'ONNX 后端需先批准下载 jordykieto/carla-imitation-learning 的 policy.onnx '
            '并安装 onnxruntime；模板默认只跑 numpy mock')

    def infer(self, model_input: Any) -> Any:  # pragma: no cover - 不会执行
        raise BackendUnavailable('ONNX backend is not enabled in this template')

    def close(self) -> None:
        return None


# ---------------------------------------------------------------------------
# 独立 Agent 示例：绕过 controller，直接使用策略控制量
# ---------------------------------------------------------------------------
class DirectPolicy:
    """复用 DrivingAgent 的感知/BEV/route，但用策略控制字典替代 AsyncPolicy。"""

    def __init__(self, backend: Any, warmup_steps: int = 0) -> None:
        self.backend = backend
        self.warmup_steps = max(0, int(warmup_steps))
        self.step = 0

    def reset(self) -> None:
        self.step = 0

    def step(self, model_input: Any, ego: Any, obs: Any,
             lidar_ego: np.ndarray | None, dt: float) -> tuple[dict, dict]:
        self.step += 1
        telemetry: dict[str, Any] = {
            'source': 'unknown', 'latency_s': 0.0, 'degraded': False,
            'reason': '', 'prediction': None,
        }
        if self.step <= self.warmup_steps:
            telemetry['source'] = 'warmup'
            telemetry['degraded'] = True
            return {'throttle': 0.0, 'brake': 1.0, 'steer': 0.0,
                    'reverse': False, 'hand_brake': False}, telemetry
        try:
            pred = self.backend.infer(model_input)
        except Exception as exc:  # 框架要求 Step 永不抛异常
            telemetry['source'] = 'backend_error'
            telemetry['degraded'] = True
            telemetry['reason'] = '%s: %s' % (type(exc).__name__, exc)
            return {'throttle': 0.0, 'brake': 1.0, 'steer': 0.0,
                    'reverse': False, 'hand_brake': False}, telemetry
        control = policy_output_to_control(pred.meta.get('direct_control', [0.0, 1.0, 0.0]))
        telemetry.update(source=getattr(pred, 'source', self.backend.name),
                         latency_s=float(getattr(pred, 'latency_s', 0.0)),
                         prediction={'source': getattr(pred, 'source', '?'),
                                     'latency_s': float(getattr(pred, 'latency_s', 0.0)),
                                     'route_points': len(getattr(pred, 'route', [])),
                                     'frame_idx': int(getattr(pred, 'frame_idx', 0))})
        return control, telemetry


class DirectControlAgent(_BaseAgent):  # type: ignore[misc,valid-type]
    """独立 Agent 模板；需在新入口文件中使用（新增文件需用户批准）。

    接入方式：把本类放进新入口（例如 ``agent_lightweight.py``），框架仍调用
    reset/run_step/close；本类只替换后端与策略层，感知、BEV、日志全部复用。
    """

    def _init_backend(self) -> None:
        self.backend = MockLowParamBackend(self.config.model)
        self.backend.load()
        self.policy = DirectPolicy(self.backend, warmup_steps=0)


# ---------------------------------------------------------------------------
# 自检：合成 ModelInput（duck typing），不需要 CARLA / Docker / 真实模型
# ---------------------------------------------------------------------------
def synthetic_model_input(frame: int = 0) -> Any:
    rgb = [np.full((256, 512, 3), 80 + 5 * i + frame, dtype=np.uint8) for i in range(4)]
    bev = np.zeros((1, 256, 256), dtype=np.float32)
    bev[0, 118:132, 160:172] = 0.2
    route = np.column_stack((np.linspace(0.0, 34.0, 35),
                             0.6 * np.sin(np.linspace(0.0, 3.0, 35))))
    feat = np.zeros(17, dtype=np.float32)
    feat[5] = 5.0 / 20.0
    return SimpleNamespace(
        frame_idx=frame, timestamp=round(0.05 * (frame + 1), 3),
        rgb_sequence=rgb, bev_rgb=rgb[-1], lidar_bev=bev,
        ego_features=feat, target_point=np.array([10.0, 0.0], np.float32),
        next_target_point=np.array([20.0, 0.0], np.float32),
        speed=5.0, route_ego=route.astype(np.float32), command='LANEFOLLOW',
        ego_pose=(0.0, 0.0, 0.0), remaining_distance=100.0,
    )


def _print_feeds(feeds: dict[str, np.ndarray]) -> None:
    for name in ('vision', 'lidar', 'telemetry', 'waypoints'):
        arr = feeds[name]
        print('  %-9s shape=%s dtype=%s min=%.4f max=%.4f'
              % (name, arr.shape, arr.dtype, float(np.min(arr)), float(np.max(arr))))


def self_test(frames: int, print_feeds: bool) -> int:
    backend = MockLowParamBackend()
    backend.load()
    t0 = time.perf_counter()
    last = None
    for i in range(max(1, frames)):
        last = backend.infer(synthetic_model_input(i))
    elapsed = max(time.perf_counter() - t0, 1e-9)
    feeds = backend.last_feeds or {}
    expected = {
        'vision': (1, K_FRAMES, IMG_HW[1], IMG_HW[0], 3),
        'lidar': (1, K_FRAMES, LIDAR_HW[0], LIDAR_HW[1], 1),
        'telemetry': (1, K_FRAMES, TELEM_DIM),
        'waypoints': (1, K_FRAMES, WAYPOINTS_N, WAYPOINTS_DIM),
    }
    for name, shape in expected.items():
        if feeds[name].shape != shape:
            print('FAIL: %s shape %s != %s' % (name, feeds[name].shape, shape))
            return 1
    if print_feeds:
        _print_feeds(feeds)
    direct = last.meta['direct_control'] if hasattr(last, 'meta') else {}
    if set(direct) != set(CONTROL_KEYS) or direct['throttle'] <= 0.0:
        print('FAIL: direct control missing or zero throttle: %s' % direct)
        return 1
    traj = np.asarray(last.traj)
    route = np.asarray(last.route)
    if traj.shape != (6, 2) or route.shape != (20, 2):
        print('FAIL: traj/route shape %s %s' % (traj.shape, route.shape))
        return 1
    print('PASS: backend=%s frames=%d wall=%.1fms (%.1f fps) '
          'throttle=%.2f brake=%.2f steer=%.3f'
          % (backend.name, max(1, frames), elapsed * 1000, max(1, frames) / elapsed,
             direct['throttle'], direct['brake'], direct['steer']))
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--self-test', action='store_true', help='用 numpy mock 跑通接口与数据流')
    parser.add_argument('--frames', type=int, default=1, help='自检合成帧数（默认 1）')
    parser.add_argument('--print-feeds', action='store_true', help='打印四个输入张量的形状/范围')
    args = parser.parse_args(argv)
    if not args.self_test:
        parser.print_help()
        return 0
    return self_test(args.frames, args.print_feeds)


if __name__ == '__main__':
    raise SystemExit(main())
