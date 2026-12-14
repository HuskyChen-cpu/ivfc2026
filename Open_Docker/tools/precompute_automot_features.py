# -*- coding: utf-8 -*-
"""为 AutoMoT 索引预计算每帧 .pt 特征。

两种 BEV 模式：

* ``official1ch``（默认，官方 AutoMoT 格式）：只用 ``lidar`` 生成 1 通道
  ``lidar_occupancy`` BEV（±32m、4px/m、256×256），不依赖 radar / 多相机。
* ``ivfc6ch``（旧实验）：6V camera BEV + LiDAR + 5R radar 的 6 通道布局。

输入是 Autopilot 的 ``raw/<frame>.npz``（各 sensor id 的解码数组，相机为
BGRA）与 ``cameras/<id>/<frame>.jpg``（RGB）。``history_rgb`` 始终取前视
相机 4 帧（官方 AutoMoT 的视频历史输入）。

顶层不 import torch：``--dry-run`` 只规划文件名，不需要 PyTorch。真实写盘时
单帧失败只打 warning 并跳过，不影响其余帧。
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import os
import sys
from pathlib import Path
from typing import Any, Iterable

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)

from convert_autopilot_sft import resolve_inputs, validate_row  # noqa: E402
from build_automot_index import (  # noqa: E402
    _as_int, load_metadata, _safe_name,
)

_WORKSPACE = Path(__file__).resolve().parents[1]
_ADAPTER_PATH = (  # 允许 IVFC_AUTOMOT_ROOT 覆盖
    _WORKSPACE / 'third_party' / 'AutoMoT-release' / 'Automot' / 'mot'
    / 'modeling' / 'bev_encoder' / 'ivfc_bev_adapter.py'
)
_CAMERA_IDS = ('front', 'front_right', 'front_left', 'rear', 'rear_right', 'rear_left')
_ADAPTER_MODULE: Any = None


def load_adapter_module() -> Any:
    """按文件路径加载 ivfc_bev_adapter，兼容仓库未加入 PYTHONPATH 的场景。"""
    global _ADAPTER_MODULE
    if _ADAPTER_MODULE is not None:
        return _ADAPTER_MODULE
    path = Path(os.environ.get('IVFC_BEV_ADAPTER', str(_ADAPTER_PATH))).resolve()
    if not path.is_file():
        raise FileNotFoundError('找不到 ivfc_bev_adapter.py: %s' % path)
    spec = importlib.util.spec_from_file_location('ivfc_bev_adapter', str(path))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    _ADAPTER_MODULE = module
    return module


def output_name(case_id: str | None, frame: int) -> str:
    """文件名含 case 与帧号，可被 index 工具的 frame-glob 匹配。"""
    return '%s_frame_%09d.pt' % (_safe_name(case_id or 'case'), frame)


def collect_windows(files: Iterable[str], *, stride: int,
                    history_frames: int) -> list[dict]:
    """按与 index 工具完全相同的抽帧/窗口规则规划样本。

    参数:
        files: expert.jsonl 路径列表。
        stride: 每 N 帧取 1 帧；默认 10，对应 20Hz 仿真的 2Hz 采样。
        history_frames: 每个锚点往前取多少帧（含锚点）作为历史。
    返回:
        list[{autopilot_dir, case_id, frame, history_frames}]；
        history_frames 是窗口内逐帧 frame_id，最后一个即输出文件帧号。
    边界:
        * 先按 stride 抽样再滑窗，抽不满 history_frames 的文件整段跳过；
          否则窗口不足会生成 [4,3,H,W] 里带填充的假历史。
        * 与 build_automot_index 保持一致是硬约束：这里多/少一帧，
          index 与 .pt 就对不齐。
    """
    windows: list[dict] = []
    for path in files:
        ctx = load_metadata(path)
        autopilot_dir = os.path.dirname(os.path.abspath(path))
        rows: list[dict] = []
        with open(path, encoding='utf-8') as fin:
            for line in fin:
                line = line.strip()
                if not line:
                    continue
                try:
                    row = json.loads(line)
                except ValueError:
                    continue
                if not isinstance(row, dict) or validate_row(row):
                    continue
                frame = _as_int(row.get('frame_id'))
                if frame is None:
                    continue
                rows.append(row)
        sampled = rows[::stride]
        if len(sampled) < history_frames:
            continue
        # 锚点从 history_frames-1 开始：保证窗口左侧始终有足量历史帧。
        for anchor_pos in range(history_frames - 1, len(sampled)):
            window = sampled[anchor_pos - history_frames + 1:anchor_pos + 1]
            windows.append({
                'autopilot_dir': autopilot_dir,
                'case_id': ctx.get('case_id'),
                'frame': _as_int(window[-1]['frame_id']),
                'history_frames': [_as_int(row['frame_id']) for row in window],
            })
    return windows


def _to_rgb(image: np.ndarray) -> np.ndarray:
    """BGRA/BGR -> RGB（npz 相机数组是 BGRA）。"""
    arr = np.asarray(image)
    if arr.ndim == 2:
        return np.repeat(arr[..., None], 3, axis=-1)
    if arr.shape[-1] >= 4:
        arr = arr[..., :4]
        return np.ascontiguousarray(arr[..., [2, 1, 0]])
    if arr.shape[-1] == 3:
        return np.ascontiguousarray(arr[..., [2, 1, 0]])
    raise ValueError('不支持的相机数组形状: %s' % (arr.shape,))


def _read_jpg(path: str) -> np.ndarray | None:
    if not os.path.isfile(path):
        return None
    try:
        from PIL import Image  # lazy
        with Image.open(path) as image:
            return np.asarray(image.convert('RGB'))
    except Exception:
        return None


def _resize_rgb(image: np.ndarray, size: tuple[int, int]) -> np.ndarray:
    """resize 到 (H, W)，优先 PIL，缺失时最近邻。"""
    target_h, target_w = int(size[0]), int(size[1])
    try:
        from PIL import Image  # lazy
        result = Image.fromarray(np.ascontiguousarray(image, dtype=np.uint8)) \
            .resize((target_w, target_h), Image.Resampling.BILINEAR)
        return np.asarray(result, dtype=np.uint8)
    except Exception:
        rows = np.linspace(0, image.shape[0] - 1, target_h).astype(np.int64)
        cols = np.linspace(0, image.shape[1] - 1, target_w).astype(np.int64)
        return image[rows[:, None], cols[None, :]]


def _load_sensors(npz_path: str) -> dict[str, np.ndarray]:
    if not os.path.isfile(npz_path):
        return {}
    with np.load(npz_path, allow_pickle=False) as data:
        return {key: np.asarray(data[key]) for key in data.files}


def _history_rgb(window: dict, *, camera_id: str,
                 size: tuple[int, int]) -> np.ndarray:
    """4 帧历史前视 RGB，CHW uint8，形状 [4, 3, H, W]。"""
    autopilot_dir = window['autopilot_dir']
    frames: list[np.ndarray] = []
    for frame in window['history_frames']:
        if frame is None:
            raise ValueError('历史帧号无效')
        image = _read_jpg(os.path.join(autopilot_dir, 'cameras', camera_id,
                                       '%09d.jpg' % frame))
        if image is None:
            npz_path = os.path.join(autopilot_dir, 'raw', '%09d.npz' % frame)
            sensors = _load_sensors(npz_path)
            raw = sensors.get(camera_id)
            if raw is None:
                raise ValueError('缺少相机 %s 的 jpg/npz: frame=%s'
                                 % (camera_id, frame))
            image = _to_rgb(raw)
        resized = _resize_rgb(image, size)
        frames.append(np.transpose(resized, (2, 0, 1)))
    return np.ascontiguousarray(np.stack(frames), dtype=np.uint8)


def build_feature(window: dict, adapter: Any, *, camera_id: str,
                  history_size: tuple[int, int], bev_size: int,
                  ppm: float, extent: float, cameras: str,
                  rig_path: str | None,
                  bev_mode: str = 'official1ch') -> tuple[np.ndarray, np.ndarray]:
    """返回 ``(bev_grid [C,H,W] float32, history [4,3,h,w] uint8)``。"""
    autopilot_dir = window['autopilot_dir']
    frame = int(window['frame'])
    sensors = _load_sensors(os.path.join(autopilot_dir, 'raw', '%09d.npz' % frame))

    camera_images: dict[str, np.ndarray] = {}
    for sensor_id in _CAMERA_IDS:
        raw = sensors.get(sensor_id)
        if raw is not None:
            camera_images[sensor_id] = np.asarray(raw)
            continue
        jpg = _read_jpg(os.path.join(autopilot_dir, 'cameras', sensor_id,
                                     '%09d.jpg' % frame))
        if jpg is not None:
            camera_images[sensor_id] = jpg
    if not camera_images:
        raise ValueError('帧 %s 没有任何相机数据，无法生成 history RGB' % frame)

    if bev_mode == 'official1ch':
        # 官方 AutoMoT：只取 LiDAR 直方图首通道；不构造 camera/radar BEV。
        raw_bev = np.asarray(adapter.build_ivfc_encoder_bev(
            lidar_sensor=sensors.get('lidar'),
            radars_sensor=None,
            camera_images=None,
            rig_path=rig_path,
            grid=(bev_size, bev_size), ppm=ppm, extent=extent,
            cameras=cameras,
            include_camera=False,
        ), dtype=np.float32)
        bev = np.ascontiguousarray(raw_bev[0:1])
        expected = 1
    else:
        radars = {key: value for key, value in sensors.items()
                  if key.startswith('radar_')}
        bev = np.asarray(adapter.build_ivfc_encoder_bev(
            lidar_sensor=sensors.get('lidar'),
            radars_sensor=radars or None,
            camera_images=camera_images,
            rig_path=rig_path,
            grid=(bev_size, bev_size), ppm=ppm, extent=extent,
            cameras=cameras,
        ), dtype=np.float32)
        expected = int(adapter.IVFC_ENCODER_BEV_CHANNELS)
    # 通道顺序/数量由模式定义；这里只校验数量，顺序错了训练时很难排查。
    if bev.ndim != 3 or bev.shape[0] != expected:
        raise ValueError('BEV 通道数应为 %d，实际 shape=%s' % (expected, bev.shape))

    history = _history_rgb(window, camera_id=camera_id, size=history_size)
    return np.ascontiguousarray(bev), history


def convert(inputs: list[str], out_dir: str, *, stride: int = 10,
            history_frames: int = 4, camera_id: str = 'front',
            history_size: tuple[int, int] = (256, 512), bev_size: int = 256,
            ppm: float = 4.0, extent: float = 32.0, cameras: str = 'all',
            rig_path: str | None = None, bev_mode: str = 'official1ch',
            dry_run: bool = False) -> dict:
    """规划或实际写出每帧 .pt，返回统计信息。

    参数:
        stride        : 抽帧步长，10 对应 20Hz 仿真的 2Hz（与 index 工具一致）。
        history_frames: 历史帧数，默认 4（含锚点） -> history_rgb [4,3,H,W]。
        history_size  : 历史 RGB resize 尺寸 (H, W)。
        bev_size      : BEV 网格边长，默认 256（256x256）。
        ppm           : 每米像素数；默认 4.0 => 256px ≈ 64m 视场。
        extent        : 传给 adapter 的 BEV 物理范围（米）。
        cameras       : 'all' / 单相机 / 列表，控制哪些相机参与 BEV 构建。
        bev_mode      : 'official1ch'（默认）或旧 'ivfc6ch'。
        dry_run       : 只打印计划文件名，不 import torch、不写盘。
    返回:
        dict：inputs/windows/written/skipped/dry_run/outputs 等。
    边界:
        stride/history_frames < 1 直接 ValueError；
        真实写盘时单帧缺相机/解码失败只记 skip，不中断整批。
    """
    if stride < 1 or history_frames < 1:
        raise ValueError('stride / history_frames 必须 >= 1')
    files = resolve_inputs(list(inputs))
    if not files:
        raise FileNotFoundError('没有找到任何 expert.jsonl')
    windows = collect_windows(files, stride=stride, history_frames=history_frames)

    planned = [os.path.join(out_dir, output_name(w['case_id'], w['frame']))
               for w in windows]
    stats: dict = {
        'inputs': files, 'windows': len(windows), 'written': 0,
        'skipped': 0, 'dry_run': bool(dry_run), 'outputs': planned if dry_run else [],
    }
    print('planned %d feature file(s) in %s%s'
          % (len(windows), out_dir, ' (dry-run)' if dry_run else ''))
    for path in planned[:20]:
        print('  %s' % path)
    if len(planned) > 20:
        print('  ... %d more' % (len(planned) - 20))
    if dry_run:
        return stats

    try:
        import torch  # noqa: F401  仅在真实写盘时需要
    except ImportError as exc:
        raise RuntimeError('预计算特征需要 PyTorch；可用 --dry-run 只做规划') from exc
    adapter = load_adapter_module()
    os.makedirs(out_dir, exist_ok=True)
    channel_names = (['lidar_occupancy'] if bev_mode == 'official1ch'
                     else list(adapter.IVFC_ENCODER_BEV_CHANNEL_NAMES))
    for window, path in zip(windows, planned):
        try:
            bev, history = build_feature(
                window, adapter, camera_id=camera_id, history_size=history_size,
                bev_size=bev_size, ppm=ppm, extent=extent,
                cameras=cameras, rig_path=rig_path, bev_mode=bev_mode,
            )
            payload = {
                'frame_id': int(window['frame']),
                # 索引工具用 4 位 frame_nums + 9 位文件名 glob 匹配，两者口径不同，别合并。
                'frame_nums': ['%04d' % int(window['frame'])],
                # 刻意只写 bev_grid + 通道名，不写 bev_features：这是未编码栅格，
                # 伪装成官方 encoder 输出会让 AutoMoT loader 误用。
                'bev_grid': torch.from_numpy(bev).float(),
                'bev_channel_names': channel_names,
                'history_rgb': torch.from_numpy(history),
                'history_frames': [int(f) for f in window['history_frames']],
                'case_id': window['case_id'],
                'source': 'carla_autopilot',
            }
            torch.save(payload, path)
            stats['written'] += 1
        except Exception as exc:  # 单帧失败只警告并跳过
            print('[WARN] skip frame %s (%s): %s'
                  % (window['frame'], window['case_id'], exc), file=sys.stderr)
            stats['skipped'] += 1
    print('written=%d skipped=%d' % (stats['written'], stats['skipped']))
    return stats


def main() -> None:
    parser = argparse.ArgumentParser(
        description='Precompute AutoMoT BEV grid + 4-frame RGB history .pt caches.')
    parser.add_argument('input', nargs='+',
                        help='expert.jsonl / glob / runs 根目录（可多个）')
    parser.add_argument('-o', '--out', required=True, help='.pt 输出目录')
    # 10 步 = 20Hz 仿真的 2Hz；与 build_automot_index 的 stride 必须一致。
    parser.add_argument('--stride', type=int, default=10, help='默认 10 = 2Hz')
    parser.add_argument('--history-frames', type=int, default=4)
    parser.add_argument('--camera-id', default='front', help='历史 RGB 的相机 id')
    parser.add_argument('--history-size', type=int, nargs=2, default=(256, 512),
                        metavar=('H', 'W'), help='历史 RGB resize 尺寸（默认 256 512）')
    parser.add_argument('--bev-size', type=int, default=256, help='BEV 网格 H=W')
    parser.add_argument('--ppm', type=float, default=4.0)
    parser.add_argument('--extent', type=float, default=32.0)
    parser.add_argument('--cameras', default='all', help='相机选择：all/front/列表')
    parser.add_argument('--rig', default=None, help='fixed-rig 标定 json（可选）')
    parser.add_argument('--bev-mode', choices=('official1ch', 'ivfc6ch'),
                        default='official1ch',
                        help='official1ch=官方 1ch LiDAR；ivfc6ch=旧 6ch 融合')
    parser.add_argument('--dry-run', action='store_true',
                        help='只规划文件名，不写盘、不需要 torch')
    args = parser.parse_args()
    convert(args.input, args.out, stride=args.stride,
            history_frames=args.history_frames, camera_id=args.camera_id,
            history_size=(args.history_size[0], args.history_size[1]),
            bev_size=args.bev_size, ppm=args.ppm, extent=args.extent,
            cameras=args.cameras, rig_path=args.rig, bev_mode=args.bev_mode,
            dry_run=args.dry_run)


if __name__ == '__main__':
    main()
