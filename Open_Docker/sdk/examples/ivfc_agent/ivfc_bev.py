# -*- coding: utf-8 -*-
"""本地 6ch IVFC BEV 构造与预计算 ``.pt`` 回读（仅依赖 NumPy）。

本模块补齐 Agent 侧的缺口：把当前 Step 的 6V 相机图 + 5R 雷达 + 1L 点云
送给训练侧的 :func:`ivfc_bev_adapter.build_ivfc_encoder_bev`，生成与
``ModelInput.ivfc_bev_grid`` 一致的 ``(6, 256, 256) float32`` 张量。
相机内外参来自 Reset 的 ``request['sensors']`` spec；不读取 rig JSON 文件，
也不加载 13 GB 模型权重。

任何一步失败（缺模态、标定缺失、AutoMoT 源码不可 import、形状不对）都只
发出 ``RuntimeWarning`` 并返回 ``None``，调用方继续走旧的 ``lidar_bev``
分支，绝不伪造 BEV 特征。

``load_pt_bev`` 提供离线闭环用的预计算回退：按 ``frame_id`` 在目录中找
``<case>_frame_<frame>.pt``，用纯 NumPy 读取 torch zip 格式的 ``.pt``，
同样严格校验形状。
"""
from __future__ import annotations

import collections
import importlib
import importlib.util
import io
import math
import os
import pickle
import re
import sys
import types
import warnings
import zipfile
from dataclasses import replace
from pathlib import Path
from typing import Any

import numpy as np

from .contracts import BEVConfig, Observation


IVFC_BEV_SHAPE = (6, 256, 256)
IVFC_BEV_CHANNEL_NAMES = (
    'camera_occupancy', 'camera_depth', 'camera_valid',
    'lidar_occupancy', 'radar_occupancy', 'radar_velocity',
)

# Reset spec 可能用逻辑名（front）或 CARLA 通道名（CAM_FRONT）。
_CAMERA_IDS = {
    'front': ('front', 'CAM_FRONT'),
    'front_right': ('front_right', 'CAM_FRONT_RIGHT'),
    'rear_right': ('rear_right', 'CAM_BACK_RIGHT'),
    'rear': ('rear', 'CAM_BACK'),
    'rear_left': ('rear_left', 'CAM_BACK_LEFT'),
    'front_left': ('front_left', 'CAM_FRONT_LEFT'),
}
_RADAR_IDS = {
    'radar_front': ('radar_front', 'RADAR_FRONT'),
    'radar_front_left': ('radar_front_left', 'RADAR_FRONT_LEFT'),
    'radar_front_right': ('radar_front_right', 'RADAR_FRONT_RIGHT'),
    'radar_rear_left': ('radar_rear_left', 'RADAR_BACK_LEFT'),
    'radar_rear_right': ('radar_rear_right', 'RADAR_BACK_RIGHT'),
}
# ivfc_fusion.FixedRigCalibration 使用的 CARLA 通道名。
_RADAR_CHANNEL = {
    'radar_front': 'RADAR_FRONT',
    'radar_front_left': 'RADAR_FRONT_LEFT',
    'radar_front_right': 'RADAR_FRONT_RIGHT',
    'radar_rear_left': 'RADAR_BACK_LEFT',
    'radar_rear_right': 'RADAR_BACK_RIGHT',
}

_ADAPTER_RELATIVE = (
    Path('third_party') / 'AutoMoT-release' / 'Automot' / 'mot'
    / 'modeling' / 'bev_encoder' / 'ivfc_bev_adapter.py'
)
_ADAPTER_CACHE: Any = None
_ADAPTER_CACHE_DONE = False


# ---------------------------------------------------------------------------
# AutoMoT 训练侧 adapter 定位（numpy-only，不 import torch）
# ---------------------------------------------------------------------------
def _workspace_root() -> Path:
    """``.../ivfc2026``：本文件位于 ``Open_Docker/sdk/examples/ivfc_agent``。

    容器内 ``/app/ivfc_agent/ivfc_bev.py`` 只有 2 层父目录，parents[4] 会抛
    IndexError，导致整个候选列表构建失败（即使 env 已给出正确 adapter 路径）。
    这里做边界保护，越界时返回当前文件所在目录即可。
    """
    path = Path(__file__).resolve()
    parents = path.parents
    return parents[4] if len(parents) > 4 else path.parent


def _adapter_candidates() -> list[Path]:
    """按 ``IVFC_BEV_ENCODER_DIR`` / AutoMoT 源码目录 / 工作区布局排序。"""
    out: list[Path] = []
    env_dir = os.environ.get('IVFC_BEV_ENCODER_DIR', '').strip()
    if env_dir:
        out.append(Path(env_dir) / 'ivfc_bev_adapter.py')
    for key in ('IVFC_AUTOMOT_SRC', 'AUTOMOT_SRC'):
        src = os.environ.get(key, '').strip()
        if src:
            out.append(Path(src) / 'Automot' / 'mot' / 'modeling'
                       / 'bev_encoder' / 'ivfc_bev_adapter.py')
    out.append(_workspace_root() / _ADAPTER_RELATIVE)
    seen: set[str] = set()
    unique = []
    for path in out:
        key = str(path)
        if key not in seen:
            seen.add(key)
            unique.append(path)
    return unique


def reset_adapter_cache() -> None:
    """清空 adapter 缓存；供 Reset 与测试切换环境后重新定位。"""
    global _ADAPTER_CACHE, _ADAPTER_CACHE_DONE
    _ADAPTER_CACHE = None
    _ADAPTER_CACHE_DONE = False


def load_adapter() -> Any:
    """加载训练侧 ``ivfc_bev_adapter`` 模块，找不到时抛 :class:`ImportError`。

    优先用常规的 ``mot.modeling.bev_encoder`` 包导入（部署镜像已把
    AutoMoT 源码加入 ``sys.path`` 时）；否则按文件路径加载。按文件加载时
    adapter 内部的 ``ivfc_fusion`` / ``ivfc_camera_bev`` 会自行回退到
    同目录按文件加载，不需要 torch。
    """
    global _ADAPTER_CACHE, _ADAPTER_CACHE_DONE
    if _ADAPTER_CACHE_DONE:
        if _ADAPTER_CACHE is None:
            raise ImportError('未找到 ivfc_bev_adapter.py（检查 IVFC_BEV_ENCODER_DIR）')
        return _ADAPTER_CACHE
    _ADAPTER_CACHE_DONE = True

    for module_name in ('mot.modeling.bev_encoder.ivfc_bev_adapter',
                        'ivfc_bev_adapter'):
        try:
            module = importlib.import_module(module_name)
        except Exception:
            continue
        if callable(getattr(module, 'build_ivfc_encoder_bev', None)):
            _ADAPTER_CACHE = module
            return module

    for path in _adapter_candidates():
        if not path.is_file():
            continue
        try:
            spec = importlib.util.spec_from_file_location(
                '_ivfc_bev_adapter_local', path)
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
        except Exception as exc:
            raise ImportError('加载 %s 失败: %s' % (path, exc)) from exc
        if callable(getattr(module, 'build_ivfc_encoder_bev', None)):
            _ADAPTER_CACHE = module
            return module
    raise ImportError('未找到 ivfc_bev_adapter.py（检查 IVFC_BEV_ENCODER_DIR）')


# ---------------------------------------------------------------------------
# 相机标定：从 Reset spec 构造 ``camera_images_to_bev`` 需要的字典
# ---------------------------------------------------------------------------
def _has_calibration(spec: dict) -> bool:
    """spec 至少要给出内参或 FOV+分辨率，否则拒绝构造（不伪造标定）。"""
    if spec.get('intrinsic') is not None or spec.get('K') is not None:
        return True
    try:
        if float(spec.get('fx', 0.0)) > 0 and float(spec.get('fy', 0.0)) > 0:
            return True
    except (TypeError, ValueError):
        pass
    try:
        return (float(spec.get('fov', 0.0)) > 0
                and float(spec.get('width', 0.0)) > 0
                and float(spec.get('height', 0.0)) > 0)
    except (TypeError, ValueError):
        return False


def camera_specs_from_reset(specs: list[dict] | None,
                            camera_ids: list[str]) -> dict[str, dict]:
    """把 Reset 的传感器规格列表整理成 ``{逻辑相机名: spec}``。

    保留原始 ``intrinsic``（若存在）；兼容 ``intrinsic_k`` 别名；只有
    FOV 时按针孔模型 ``fx = width / (2 tan(fov/2))`` 推导，不引入外部
    标定文件。缺标定/缺 spec 的相机留空字典，由调用方判定降级。
    """
    by_id = {s.get('id'): s for s in (specs or []) if isinstance(s, dict)}
    out: dict[str, dict] = {}
    for logical, candidates in _CAMERA_IDS.items():
        raw = None
        for sid in candidates:
            if sid in by_id:
                raw = by_id[sid]
                break
        if raw is None:
            out[logical] = {}
            continue
        spec = dict(raw)
        spec.setdefault('id', candidates[0])
        if spec.get('intrinsic') is None and spec.get('K') is None:
            for alt in ('intrinsic_k', 'intrinsicK', 'camera_intrinsic'):
                if spec.get(alt) is not None:
                    spec['intrinsic'] = spec[alt]
                    break
        if not _has_calibration(spec):
            out[logical] = spec
            continue
        if spec.get('intrinsic') is None and spec.get('K') is None \
                and float(spec.get('fx', 0.0) or 0.0) <= 0:
            width = float(spec['width'])
            height = float(spec['height'])
            fx = width / (2.0 * math.tan(math.radians(float(spec['fov'])) / 2.0))
            spec['fx'] = fx
            spec['fy'] = fx
            spec['cx'] = width / 2.0
            spec['cy'] = height / 2.0
        out[logical] = spec
    return out


class IVFC6BEVBuilder:
    """从当前 Step 原始传感器数组构造 6ch BEV；失败一律返回 ``None``。"""

    def __init__(self, config: BEVConfig, reset_specs: list[dict] | None = None):
        self.config = config
        self.reset_specs = list(reset_specs or [])
        self._static_bev_cache = None

    def _warn(self, message: str) -> None:
        warnings.warn('IVFC 6ch BEV 构造失败，回退 lidar_bev: ' + message,
                      RuntimeWarning, stacklevel=3)

    def _rig_from_reset(self, registry: Any) -> dict:
        """把 Reset 的 LiDAR/雷达位姿整理成 ``FixedRigCalibration`` 可吃的 rig。

        训练侧 ``build_ivfc_encoder_bev`` 只接受原始传感器数组 + rig，这里用
        Reset spec 现造一份最小 rig，避免依赖镜像里的 rig JSON 文件。
        """
        by_id = {s.get('id'): s for s in self.reset_specs if isinstance(s, dict)}

        def row(spec: dict) -> dict:
            out = {
                'type': spec.get('type'),
                'actor_location_m': [float(spec.get('x', 0.0)),
                                     float(spec.get('y', 0.0)),
                                     float(spec.get('z', 0.0))],
                'carla_rotation_deg': {
                    'roll': float(spec.get('roll', 0.0)),
                    'pitch': float(spec.get('pitch', 0.0)),
                    'yaw': float(spec.get('yaw', 0.0)),
                },
            }
            if spec.get('T_actor_from_sensor_carla') is not None:
                out['T_actor_from_sensor_carla'] = spec['T_actor_from_sensor_carla']
            return out

        sensors: dict[str, dict] = {}
        lidar = by_id.get(registry.lidar_id) if registry.lidar_id else None
        if isinstance(lidar, dict):
            sensors['LIDAR_TOP'] = row(lidar)
        for logical, candidates in _RADAR_IDS.items():
            raw = next((by_id[sid] for sid in candidates if sid in by_id), None)
            if isinstance(raw, dict):
                sensors[_RADAR_CHANNEL[logical]] = row(raw)
        return {'sensors': sensors}

    def build(self, obs: Observation, registry: Any, *,
              lidar_ego: np.ndarray | None = None
              ) -> tuple[np.ndarray | None, list[str] | None, str]:
        """返回 ``(ivfc_bev_grid, bev_channel_names, bev_source)``。

        成功时 ``bev_source='ivfc_bev_live'``；任何失败都返回
        ``(None, None, 'lidar_bev')``，由 Agent 继续用旧的 1ch 输入。
        """
        if not bool(getattr(self.config, 'use_ivfc_bev', False)):
            return None, None, 'lidar_bev'

        # 1. 模态完整性：6V + 5R + 1L 缺一不可。
        images: dict[str, np.ndarray] = {}
        for logical, candidates in _CAMERA_IDS.items():
            found = next((obs.cameras[cid] for cid in candidates
                          if cid in obs.cameras and obs.cameras[cid] is not None), None)
            if found is None:
                self._warn('缺少相机 %s' % logical)
                return None, None, 'lidar_bev'
            images[logical] = found
        for logical, candidates in _RADAR_IDS.items():
            if not any(cid in obs.radars and obs.radars[cid] is not None
                       for cid in candidates):
                self._warn('缺少雷达 %s' % logical)
                return None, None, 'lidar_bev'
        if obs.lidar is None or not obs.lidar_valid or lidar_ego is None \
                or len(lidar_ego) == 0:
            self._warn('缺少有效 LiDAR 点云')
            return None, None, 'lidar_bev'

        # 2/3. 相机标定与 rig 只依赖 Reset，不随 Step 变化；按 episode 缓存，
        #      避免每步重复解析标定和外参（BEV 构建是大头）。
        cache_key = (id(self.reset_specs), tuple(registry.camera_ids))
        cached = getattr(self, '_static_bev_cache', None)
        if cached is None or cached[0] != cache_key:
            raw_specs = camera_specs_from_reset(self.reset_specs, registry.camera_ids)
            camera_specs = {}
            for logical in _CAMERA_IDS:
                spec = raw_specs.get(logical) or {}
                if not _has_calibration(spec):
                    self._warn('相机 %s 缺少内参标定' % logical)
                    return None, None, 'lidar_bev'
                camera_specs[logical] = spec
            rig = self._rig_from_reset(registry)
            self._static_bev_cache = (cache_key, camera_specs, rig)
        else:
            _, camera_specs, rig = cached
        rig_sensors = rig['sensors']
        if 'LIDAR_TOP' not in rig_sensors:
            self._warn('Reset spec 缺少 LiDAR 外参')
            return None, None, 'lidar_bev'
        radars_sensor: dict[str, np.ndarray] = {}
        for logical, candidates in _RADAR_IDS.items():
            channel = _RADAR_CHANNEL[logical]
            if channel not in rig_sensors:
                self._warn('Reset spec 缺少雷达 %s 外参' % logical)
                return None, None, 'lidar_bev'
            sid = next(c for c in candidates if c in obs.radars)
            radars_sensor[logical] = np.asarray(obs.radars[sid], dtype=np.float32)

        # 4. 调用训练侧构造入口。训练侧函数只接受原始传感器数组 + rig，
        #    由其内部的 fused BEV 负责传感器->ego 变换。强制
        #    use_ground_plane=False 保证 6 通道，否则 LiDAR 会占 2 通道，
        #    服务端 (6,256,256) 校验必然拒绝。
        try:
            adapter = load_adapter()
            cfg = replace(self.config, use_ground_plane=False)
            grid = adapter.build_ivfc_encoder_bev(
                lidar_sensor=np.asarray(obs.lidar, dtype=np.float32),
                radars_sensor=radars_sensor,
                camera_images=images,
                camera_specs=camera_specs,
                rig=rig,
                include_camera=True,
                config=cfg,
                grid=(int(cfg.height), int(cfg.width)),
                ppm=float(cfg.pixels_per_meter),
                extent=float(cfg.max_x - cfg.min_x) / 2.0,
            )
        except Exception as exc:
            self._warn('build_ivfc_encoder_bev 失败: %s' % exc)
            return None, None, 'lidar_bev'

        arr = np.asarray(grid)
        if arr.shape != IVFC_BEV_SHAPE:
            self._warn('输出形状 %s != %s' % (list(arr.shape), list(IVFC_BEV_SHAPE)))
            return None, None, 'lidar_bev'
        arr = np.ascontiguousarray(arr, dtype=np.float32)
        if not np.all(np.isfinite(arr)):
            self._warn('输出含非有限值')
            return None, None, 'lidar_bev'
        names = list(getattr(adapter, 'IVFC_ENCODER_BEV_CHANNEL_NAMES',
                             IVFC_BEV_CHANNEL_NAMES))
        if len(names) != arr.shape[0]:
            names = list(IVFC_BEV_CHANNEL_NAMES)
        return arr, names, 'ivfc_bev_live'


# ---------------------------------------------------------------------------
# 预计算 .pt 回退（纯 numpy 读取 torch zip 格式，不使用 pickle.load 全局加载）
# ---------------------------------------------------------------------------
_STORAGE_DTYPES = {
    'FloatStorage': np.dtype('<f4'),
    'DoubleStorage': np.dtype('<f8'),
    'HalfStorage': np.dtype('<f2'),
    'BFloat16Storage': np.dtype('<u2'),
    'ByteStorage': np.dtype('u1'),
    'CharStorage': np.dtype('<i1'),
    'ShortStorage': np.dtype('<i2'),
    'IntStorage': np.dtype('<i4'),
    'LongStorage': np.dtype('<i8'),
    'BoolStorage': np.dtype('?'),
}


def _rebuild_tensor_v2(storage: np.ndarray, storage_offset: int = 0,
                       size: Any = None, stride: Any = None, *args: Any) -> np.ndarray:
    """把 torch 持久化的 storage 还原成 NumPy 视图（只需张量数据）。"""
    arr = np.asarray(storage)
    shape = tuple(int(v) for v in (size or ()))
    if stride is None:
        view = arr[int(storage_offset):].reshape(shape)
    else:
        strides = tuple(int(v) * arr.dtype.itemsize for v in stride)
        base = arr[int(storage_offset):]
        view = np.lib.stride_tricks.as_strided(base, shape=shape, strides=strides)
    return np.ascontiguousarray(view)


class _TorchPtUnpickler(pickle.Unpickler):
    """受限反序列化：只认识 torch storage 张量和 OrderedDict。"""

    def __init__(self, fp: io.BytesIO, storages: dict[str, bytes],
                 byteorder: str = 'little'):
        super().__init__(fp)
        self._storages = storages
        self._byteorder = byteorder

    def find_class(self, module: str, name: str) -> Any:
        if module == 'collections' and name == 'OrderedDict':
            return collections.OrderedDict
        if module == 'torch' and name.endswith('Storage'):
            return type(name, (), {'__module__': 'torch'})
        if module == 'torch._utils' and name in ('_rebuild_tensor_v2',
                                                  '_rebuild_tensor'):
            return _rebuild_tensor_v2
        raise pickle.UnpicklingError('unsafe global %s.%s in .pt' % (module, name))

    def persistent_load(self, pid: Any) -> np.ndarray:
        if not isinstance(pid, (tuple, list)) or len(pid) < 2:
            raise pickle.UnpicklingError('unsupported persistent id: %r' % (pid,))
        # torch 官方格式是 ('storage', StorageClass, key, location, numel)；
        # 本模块的测试夹具写成 (StorageClass, key, location, numel)。
        if len(pid) >= 5 and pid[0] in ('storage', 'parameter'):
            tag, key = pid[1], pid[2]
        else:
            tag, key = pid[0], pid[1]
        name = tag if isinstance(tag, str) else getattr(tag, '__name__', '')
        dtype = _STORAGE_DTYPES.get(str(name))
        if dtype is None:
            raise pickle.UnpicklingError('unsupported storage type: %s' % name)
        key = str(key)
        raw = self._storages.get(key)
        if raw is None:
            raise pickle.UnpicklingError('missing storage %s' % key)
        if self._byteorder == 'big':
            dtype = dtype.newbyteorder('>')
        return np.frombuffer(raw, dtype=dtype)


def read_torch_pt(path: str | os.PathLike) -> dict:
    """读取 torch zip 格式 ``.pt``，返回字典；不 import torch。"""
    with zipfile.ZipFile(path) as zf:
        names = zf.namelist()
        pkl = [n for n in names if n == 'data.pkl' or n.endswith('/data.pkl')]
        if not pkl:
            raise ValueError('不是 torch zip 格式的 .pt: %s' % path)
        prefix = pkl[0][:-len('data.pkl')]
        storages: dict[str, bytes] = {}
        data_prefix = prefix + 'data/'
        for name in names:
            if name.startswith(data_prefix):
                key = name[len(data_prefix):]
                if key and '/' not in key:
                    storages[key] = zf.read(name)
        byteorder = 'little'
        bo_name = prefix + 'byteorder'
        if bo_name in names:
            byteorder = zf.read(bo_name).decode('ascii', 'replace').strip() or 'little'
        payload = zf.read(pkl[0])
    result = _TorchPtUnpickler(io.BytesIO(payload), storages, byteorder).load()
    if not isinstance(result, dict):
        raise ValueError('.pt 顶层不是字典: %s' % path)
    return result


def write_torch_pt(path: str | os.PathLike, payload: dict) -> None:
    """写一个最小 torch zip ``.pt``（只支持 float32/uint8），供离线夹具使用。

    与 :func:`read_torch_pt` 成对，便于在没有 PyTorch 的轻量环境里生成
    ``bev_grid`` 测试样本；不用于生产数据流。
    """
    storages: dict[str, bytes] = {}
    classes: dict[str, Any] = {}

    class _StorageRef:
        """仅用于让 Pickler 写出 torch 风格的 BINPERSID。"""

        def __init__(self, tag: str, key: str, size: int):
            self.tag = tag
            self.key = key
            self.size = size

    def _tag_class(tag: str) -> Any:
        if tag not in classes:
            classes[tag] = type(tag, (), {'__module__': 'torch'})
        return classes[tag]

    def _rebuild(*args: Any) -> np.ndarray:
        return _rebuild_tensor_v2(*args)
    _rebuild.__module__ = 'torch._utils'
    _rebuild.__name__ = '_rebuild_tensor_v2'
    _rebuild.__qualname__ = '_rebuild_tensor_v2'

    class _Writer(pickle.Pickler):
        def reducer_override(self, obj: Any) -> Any:
            if isinstance(obj, np.ndarray):
                arr = np.ascontiguousarray(obj)
                if arr.dtype == np.dtype('<f4'):
                    tag = 'FloatStorage'
                elif arr.dtype == np.dtype('u1'):
                    tag = 'ByteStorage'
                else:
                    raise ValueError('write_torch_pt 只支持 float32/uint8')
                key = str(len(storages))
                storages[key] = arr.tobytes()
                elem_strides = [int(s) // arr.dtype.itemsize for s in arr.strides]
                return (_rebuild,
                        (_StorageRef(tag, key, int(arr.size)), 0,
                         list(arr.shape), elem_strides, False, None))
            return NotImplemented

        def persistent_id(self, obj: Any) -> Any:
            if isinstance(obj, _StorageRef):
                return (_tag_class(obj.tag), obj.key, 'cpu', obj.size)
            return None

    # torch 的持久化 ID 是 ``(StorageClass, key, location, numel)``。
    # 上面的 reducer 已把 class 放进参数，这里让它按 GLOBAL 正常写出。
    fake_torch = types.ModuleType('torch')
    for tag in _STORAGE_DTYPES:
        setattr(fake_torch, tag, _tag_class(tag))
    fake_utils = types.ModuleType('torch._utils')
    fake_utils._rebuild_tensor_v2 = _rebuild
    saved = (sys.modules.get('torch'), sys.modules.get('torch._utils'))
    sys.modules['torch'] = fake_torch
    sys.modules['torch._utils'] = fake_utils
    try:
        stream = io.BytesIO()
        _Writer(stream, protocol=2, fix_imports=False).dump(payload)
        raw = stream.getvalue()
    finally:
        for name, module in zip(('torch', 'torch._utils'), saved):
            if module is None:
                sys.modules.pop(name, None)
            else:
                sys.modules[name] = module

    prefix = Path(path).name + '/'
    with zipfile.ZipFile(path, 'w') as zf:
        zf.writestr(prefix + 'data.pkl', raw)
        zf.writestr(prefix + 'byteorder', 'little')
        for key, data in storages.items():
            zf.writestr(prefix + 'data/' + key, data)


def load_pt_bev(pt_dir: str, frame_id: int,
                case_id: str | None = None
                ) -> tuple[np.ndarray | None, list[str] | None, str | None]:
    """按 ``frame_id`` 从预计算目录加载 ``bev_grid``。

    ``case_id`` 给定时优先匹配 ``<case>_frame_<frame>.pt``；否则扫描目录里
    所有匹配该帧号的文件。失败时发 ``RuntimeWarning`` 并返回 ``None``。
    """
    if not pt_dir or not os.path.isdir(pt_dir):
        return None, None, None
    fid = int(frame_id)
    paths: list[str] = []
    if case_id:
        for suffix in ('%09d' % fid, str(fid)):
            paths.append(os.path.join(pt_dir, '%s_frame_%s.pt' % (case_id, suffix)))
    else:
        pattern = re.compile(r'^(?P<case>.+)_frame_0*(?P<frame>\d+)\.pt$')
        for name in os.listdir(pt_dir):
            match = pattern.match(name)
            if match and int(match.group('frame')) == fid:
                paths.append(os.path.join(pt_dir, name))

    for path in sorted(set(paths)):
        if not os.path.isfile(path):
            continue
        try:
            data = read_torch_pt(path)
            arr = np.asarray(data.get('bev_grid'))
            if arr.shape != IVFC_BEV_SHAPE:
                raise ValueError('bev_grid 形状 %s != %s'
                                 % (list(arr.shape), list(IVFC_BEV_SHAPE)))
            arr = np.ascontiguousarray(arr, dtype=np.float32)
            if not np.all(np.isfinite(arr)):
                raise ValueError('bev_grid 含非有限值')
            raw_names = data.get('bev_channel_names')
            names = ([str(v) for v in raw_names]
                     if isinstance(raw_names, (list, tuple))
                     else list(IVFC_BEV_CHANNEL_NAMES))
            if len(names) != IVFC_BEV_SHAPE[0]:
                raise ValueError('bev_channel_names 长度 %d != %d'
                                 % (len(names), IVFC_BEV_SHAPE[0]))
        except Exception as exc:
            warnings.warn('预计算 BEV 加载失败 %s: %s' % (path, exc),
                          RuntimeWarning, stacklevel=2)
            continue
        return arr, names, 'ivfc_bev_pt'
    warnings.warn('预计算 BEV 未找到 frame_id=%d（目录 %s）' % (fid, pt_dir),
                  RuntimeWarning, stacklevel=2)
    return None, None, None


__all__ = [
    'IVFC_BEV_SHAPE', 'IVFC_BEV_CHANNEL_NAMES',
    'IVFC6BEVBuilder', 'camera_specs_from_reset', 'reset_adapter_cache',
    'load_adapter', 'read_torch_pt', 'write_torch_pt', 'load_pt_bev',
]
