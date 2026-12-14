# -*- coding: utf-8 -*-
"""规则专家采集入口（官方 Agent 协议的薄入口）。

本文件不修改官方 SDK / ivfc_agent 框架，只做两件事：

1. 强制使用 ``ivfc_agent`` 的 :class:`~ivfc_agent.runtime.DrivingAgent` +
   ``rule_backend`` 作为临时专家（可用 ``IVFC_SFT_EXPERT_BACKEND`` 覆盖）；
2. 可选把**框架没有落盘的专家监督信号**额外写到 ``IVFC_SFT_DUMP_DIR``：
   ``sft_labels.jsonl``（frame_id / route_ego 20 点 / future_3s_waypoints 6 点 /
   target_point / 原始数组索引）与 ``raw/<episode>/frame_*.npz``（原始传感器）。

**不要重复采集的东西**：frame_id、simulation_time、ego、control、传感器摘要、
prediction 摘要（source / latency / route_points）、telemetry.source 已经由
``ivfc_agent.telemetry.EventLogger`` 写进 ``agent_events.jsonl``。本入口只写专家
轨迹标签，切数据时由 ``collect_sft.py`` 按 frame_id 与事件日志 join。

坐标约定：route_ego / target_point / future_3s_waypoints 都是 ego 系
``[forward, lateral]``，与 AutoMoT ``traj``(6×0.5s=3s) / ``route``(20 点) 一致。

环境变量（全部可选）：

===============================  ==========================================
``IVFC_SFT_DUMP_DIR``             非空才开启 dump（默认空 = 完全不写）
``IVFC_SFT_EXPERT_BACKEND``       专家后端，默认 ``rule``
``IVFC_SFT_MAX_FRAMES``           每个 episode 最多打帧数，默认 50
``IVFC_SFT_DUMP_EVERY_N``         每 N 个 Step 打一次，默认 1
``IVFC_SFT_DUMP_ARRAYS``          ``1`` 才写原始数组 npz，默认 ``0``
``IVFC_SFT_CAMERA_IDS``           ``front``（省磁盘）/ ``all`` / 逗号分隔 ID
``IVFC_SFT_MAX_FRAME_BYTES``      单帧数组总字节上限，默认 64 MiB，超限跳过
===============================  ==========================================

磁盘估算：6 路 BGRA 900x1600x4 约 34.6 MB/帧 + LiDAR 约 0.2 MB/帧；
默认只存 front 且限 50 帧，全 6V+5R+1L 请显式设置 ``IVFC_SFT_CAMERA_IDS=all``
并确认配额。npz 用 ``savez_compressed``，但图像本身压缩率有限。

TODO（未实现，不是 bug）：
- 真正的 AutoMoT 专家 dump 需要权重 + GPU；本入口只保证接口兼容，尚未实采。
- 原始图像未做 JPEG / 视频编码与去重，只有 npz；如需训练时随机读，先在离线
  阶段转成 WebP/JPEG 并建立 frame_id -> 文件索引。
- 场景语义标签（交叉口 / 行人 / 换道）未自动打标，见 docs/SFT_DATA_PIPELINE.md。
"""
from __future__ import annotations

import json
import os
import sys
import traceback
from typing import Any

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)

from ivfc_agent.runtime import DrivingAgent, _sample_summary  # noqa: E402

_TRUE = {'1', 'true', 'yes', 'on'}


def _env_bool(env: dict, name: str, default: bool) -> bool:
    raw = env.get(name)
    if raw is None or not str(raw).strip():
        return default
    return str(raw).strip().lower() in _TRUE


def _env_int(env: dict, name: str, default: int, minimum: int = 0) -> int:
    raw = env.get(name)
    if raw is None or not str(raw).strip():
        return default
    try:
        return max(minimum, int(str(raw).strip()))
    except ValueError:
        return default


def _dump_settings(env: dict | None = None) -> dict[str, Any]:
    """解析 dump 配置；纯函数，便于本地单测，不依赖仿真。"""
    env = os.environ if env is None else env
    dirname = str(env.get('IVFC_SFT_DUMP_DIR', '') or '').strip()
    cameras = str(env.get('IVFC_SFT_CAMERA_IDS', 'front') or 'front').strip()
    camera_ids: str | tuple[str, ...] = (
        'all' if cameras.lower() in ('all', '*')
        else tuple(c.strip() for c in cameras.split(',') if c.strip())
    )
    backend = str(env.get('IVFC_SFT_EXPERT_BACKEND', 'rule') or 'rule').strip().lower()
    return {
        'dir': dirname or None,
        'expert_backend': backend or 'rule',
        'max_frames': _env_int(env, 'IVFC_SFT_MAX_FRAMES', 50, 1),
        'every_n': _env_int(env, 'IVFC_SFT_DUMP_EVERY_N', 1, 1),
        'dump_arrays': _env_bool(env, 'IVFC_SFT_DUMP_ARRAYS', False),
        'camera_ids': camera_ids,
        'max_frame_bytes': _env_int(
            env, 'IVFC_SFT_MAX_FRAME_BYTES', 64 * 1024 * 1024, 1024),
    }


def _safe_episode(episode_id: str) -> str:
    keep = ''.join(ch if (ch.isalnum() or ch in '-_') else '_'
                   for ch in str(episode_id or 'episode'))
    return keep[:80] or 'episode'


class Agent(DrivingAgent):
    """官方入口要求的无参 ``Agent``；行为全部继承 + 一层可选 dump。"""

    def __init__(self):
        settings = _dump_settings()
        # config.AgentConfig.from_env() 在 reset() 里再次读取，因此这里改环境
        # 变量即可让整条 run 都用规则专家，不需要改框架代码。
        os.environ['IVFC_BACKEND'] = settings['expert_backend']
        super().__init__()
        self._sft = settings
        self._sft_episode = 'episode'
        self._sft_dumped = 0
        self._sft_skipped = 0
        self._sft_label_fh = None
        self._sft_label_path = ''
        self._sft_dump_dir = ''

    # ------------------------------------------------------------------
    # 官方生命周期
    # ------------------------------------------------------------------
    def reset(self, request: dict) -> None:
        super().reset(request)
        self._sft = _dump_settings()
        self._sft_episode = str(request.get('episode_id', '') or 'episode')
        self._sft_dumped = 0
        self._sft_skipped = 0
        self._sft_label_fh = None
        self._sft_label_path = ''
        self._sft_dump_dir = ''
        if not self._sft['dir']:
            return
        try:
            self._sft_dump_dir = os.path.abspath(self._sft['dir'])
            os.makedirs(self._sft_dump_dir, exist_ok=True)
            os.makedirs(os.path.join(self._sft_dump_dir, 'raw'), exist_ok=True)
            self._sft_label_path = os.path.join(
                self._sft_dump_dir, 'sft_labels.jsonl')
            self._sft_label_fh = open(
                self._sft_label_path, 'a', encoding='utf-8', buffering=1)
            self._write_manifest(request)
        except OSError as exc:
            self._disable_dump('cannot open dump dir: %s' % exc)

    def run_step(self, request: dict) -> dict:
        control = super().run_step(request)
        if self._sft_label_fh is not None:
            try:
                self._dump_step(request, control)
            except Exception:  # dump 失败绝不能影响官方 Step 控制返回
                traceback.print_exc()
                self._sft_skipped += 1
        return control

    def close(self) -> None:
        try:
            super().close()
        finally:
            if self._sft_label_fh is not None:
                try:
                    self._sft_label_fh.close()
                    self._update_manifest()
                except OSError:
                    traceback.print_exc()
                self._sft_label_fh = None

    # ------------------------------------------------------------------
    # dump：只写框架日志里 missing 的专家轨迹标签
    # ------------------------------------------------------------------
    def _dump_step(self, request: dict, control: dict) -> None:
        """把当前帧的专家 route / traj 写成一行 JSONL（控制不重复写）。"""
        if self._sft_dumped >= self._sft['max_frames']:
            return
        if self.step_index % self._sft['every_n'] != 0:
            return
        prediction = getattr(self.policy, '_prediction', None)
        if prediction is None:  # warmup 帧没有专家预测，由 collect_sft 过滤
            self._sft_skipped += 1
            return
        route = np.asarray(prediction.route, dtype=np.float32)
        traj = np.asarray(prediction.traj, dtype=np.float32)
        if route.shape != (20, 2) or traj.shape != (6, 2):
            # AutoMoT 官方 head 是 20/6；形状不符时宁可不写错误标签。
            # TODO: 若换成输出维度不同的专家，在这里加适配层。
            self._sft_skipped += 1
            return

        ego = self.last_ego
        if ego is None:
            target = np.zeros(2, dtype=np.float32)
            next_target = np.zeros(2, dtype=np.float32)
        else:
            # 复用框架现有的 target point 逻辑，不重新实现路线投影。
            target, next_target = self.route.target_points(
                ego, near_m=10.0, far_m=20.0)

        frame_id = int(request.get('frame_id', self.frame_idx))
        raw_npz, raw_arrays = self._dump_raw_arrays(request, frame_id)
        row = {
            'schema_version': 1,
            'episode_id': self._sft_episode,
            'frame_id': frame_id,
            'simulation_time': float(request.get('simulation_time', 0.0)),
            'expert_source': str(getattr(prediction, 'source', 'unknown')),
            'label_source': 'in_process_expert_prediction',
            # policy 已把预测从推理时 ego 位姿变换到当前 ego 位姿。
            'route_ego': route.tolist(),
            'future_3s_waypoints': traj.tolist(),
            'future_dt_s': 0.5,
            'target_point': np.asarray(target, dtype=np.float32).tolist(),
            'next_target_point': np.asarray(next_target, dtype=np.float32).tolist(),
            'sensor_meta': self._sensor_meta(request),
            'raw_npz': raw_npz,
            'raw_npz_arrays': raw_arrays,
            # TODO: 场景语义（intersection / pedestrian / lane_change）未打标。
            'scenario_tag': None,
        }
        self._sft_label_fh.write(json.dumps(row, ensure_ascii=False) + '\n')
        self._sft_dumped += 1

    def _sensor_meta(self, request: dict) -> dict[str, dict]:
        """复用 runtime._sample_summary，不重新解析传感器数组。"""
        out: dict[str, dict] = {}
        obs = self.last_obs
        if obs is not None and getattr(obs, 'sensor_samples', None):
            for sid, sample in obs.sensor_samples.items():
                out[sid] = _sample_summary(sample)
        # 框架默认只解码 front，未解码的相机不会出现在 sensor_samples 里；
        # 为了满足 6V+5R+1L 的元数据口径，再从原始 request 补齐缺失的 ID。
        for sid, sample in (request.get('sensors') or {}).items():
            if sid in out or not isinstance(sample, dict):
                continue
            data = sample.get('data')
            out[sid] = {
                'valid': bool(sample.get('valid', False)),
                'frame_id': int(sample.get('frame_id', 0) or 0),
                'timestamp': float(sample.get('timestamp', 0.0) or 0.0),
                'dtype': str(data.dtype) if isinstance(data, np.ndarray) else None,
                'shape': list(data.shape) if isinstance(data, np.ndarray) else None,
            }
            if isinstance(data, np.ndarray) and data.ndim == 2 and data.shape[-1] == 4:
                out[sid]['points'] = int(data.shape[0])
        return out

    def _dump_raw_arrays(self, request: dict, frame_id: int):
        """原始 6V+5R+1L 大数组另存 npz；JSONL 只保留相对路径。"""
        if not self._sft['dump_arrays']:
            return None, []
        raw_sensors = request.get('sensors') or {}
        if not isinstance(raw_sensors, dict):
            return None, []

        wanted_cameras = self._sft['camera_ids']
        if wanted_cameras == 'all':
            wanted_cameras = tuple(self.registry.camera_ids)
        picked: list[tuple[str, np.ndarray]] = []
        for sid in wanted_cameras:
            sample = raw_sensors.get(sid) or {}
            data = sample.get('data') if isinstance(sample, dict) else None
            if sample.get('valid') and isinstance(data, np.ndarray):
                picked.append(('cam_%s' % sid, data))
        for sid in self.registry.radar_ids:
            sample = raw_sensors.get(sid) or {}
            data = sample.get('data') if isinstance(sample, dict) else None
            if sample.get('valid') and isinstance(data, np.ndarray):
                # 官方 ID 本身已是 radar_front / radar_rear_left，避免重复前缀。
                key = sid if sid.startswith('radar_') else 'radar_%s' % sid
                picked.append((key, data))
        lidar_id = self.registry.lidar_id
        if lidar_id:
            sample = raw_sensors.get(lidar_id) or {}
            data = sample.get('data') if isinstance(sample, dict) else None
            if sample.get('valid') and isinstance(data, np.ndarray):
                picked.append(('lidar', data))
        if not picked:
            return None, []
        if sum(arr.nbytes for _, arr in picked) > self._sft['max_frame_bytes']:
            # 体积超限：宁可丢这一帧，也不要把共享磁盘写满。
            self._sft_skipped += 1
            return None, []

        rel_dir = os.path.join('raw', _safe_episode(self._sft_episode)).replace(os.sep, '/')
        abs_dir = os.path.join(self._sft_dump_dir, rel_dir.replace('/', os.sep))
        try:
            os.makedirs(abs_dir, exist_ok=True)
            relpath = '%s/frame_%06d.npz' % (rel_dir, frame_id)
            abspath = os.path.join(abs_dir, os.path.basename(relpath))
            arrays = {name: np.asarray(value) for name, value in picked}
            meta = {name: {'shape': list(arr.shape), 'dtype': str(arr.dtype)}
                    for name, arr in arrays.items()}
            np.savez_compressed(
                abspath, **arrays,
                meta=np.frombuffer(json.dumps(meta).encode('utf-8'), dtype=np.uint8))
        except (OSError, ValueError) as exc:
            print('[sft] npz dump failed: %s' % exc, flush=True)
            self._sft_skipped += 1
            return None, []
        return relpath, [name for name, _ in picked]

    # ------------------------------------------------------------------
    # manifest / 容错
    # ------------------------------------------------------------------
    def _manifest_path(self) -> str:
        return os.path.join(self._sft_dump_dir, 'dump_manifest.json')

    def _write_manifest(self, request: dict) -> None:
        path = self._manifest_path()
        info = {'schema_version': 1, 'settings': dict(self._sft),
                'sensor_ids': list(getattr(self.registry, 'specs', {})),
                'episodes': [], 'events_note':
                'ego/control/sensor summaries live in /output/agent_events.jsonl'}
        if os.path.isfile(path):
            try:
                with open(path, encoding='utf-8') as fh:
                    old = json.load(fh)
                info['episodes'] = old.get('episodes', [])
            except (OSError, ValueError):
                pass
        info['episodes'].append({'episode_id': self._sft_episode,
                                 'dumped': 0, 'skipped': 0})
        with open(path, 'w', encoding='utf-8') as fh:
            json.dump(info, fh, ensure_ascii=False, indent=2)

    def _update_manifest(self) -> None:
        path = self._manifest_path()
        if not os.path.isfile(path):
            return
        try:
            with open(path, encoding='utf-8') as fh:
                info = json.load(fh)
            for entry in info.get('episodes', []):
                if entry.get('episode_id') == self._sft_episode:
                    entry['dumped'] = self._sft_dumped
                    entry['skipped'] = self._sft_skipped
            with open(path, 'w', encoding='utf-8') as fh:
                json.dump(info, fh, ensure_ascii=False, indent=2)
        except (OSError, ValueError):
            pass

    def _disable_dump(self, reason: str) -> None:
        print('[sft] dump disabled: %s' % reason, flush=True)
        if self._sft_label_fh is not None:
            try:
                self._sft_label_fh.close()
            except OSError:
                pass
        self._sft_label_fh = None
        self._sft_label_path = ''
        self._sft_dump_dir = ''


__all__ = ['Agent', '_dump_settings']
