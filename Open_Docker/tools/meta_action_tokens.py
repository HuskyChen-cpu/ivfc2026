# -*- coding: utf-8 -*-
"""AutoMoT meta-action（now / +1s / +2s）三段式决策 token 生成。

词表证据（均来自仓库内源码，不虚构词元）
----------------------------------------
1. ``third_party/AutoMoT-release/leaderboard/team_code/automot_utils.py:1193-1228``
   ``parse_decision_sequence()`` 按逗号切出 3 个槽位；同文件 :1185 的 prompt
   明确写 ``Predict the driving actions ( now, +1s, +2s )``。
2. ``third_party/AutoMoT-release/Automot/mot/modeling/automot/automot.py:289``
   ``ce_from_dict(..., order=("accelerate", "constant", "slow"))``：纵向词元。
3. ``third_party/AutoMoT-release/Automot/mot/data/automot/
   pdm_lite_bev_encoder_dataset.py:396-400``：``stop`` / ``accelerate`` /
   ``decelerate``(别名 ``slow``) / ``keep``(别名 ``constant``) 四类纵向概率。
4. 本仓库 ``tools/convert_collect_sft.py:31-39``：``left`` / ``right`` /
   ``constant`` / ``stop`` / ``accelerate`` 的现有字符串词元。
5. 官方论文 arXiv:2603.14851v3 §3.2 / 附录 A.2：NuSync 的 3 秒窗口最多
   20 种纵横向组合（5 类横向 × 4 类纵向）；PDM-Meta（CARLA）因横向边界
   模糊只标注纵向。本模块按任务约定取 3 类横向（left/straight/right）×
   4 类纵向，即 12 种单槽位组合，是官方空间的一个子集；不生造
   ``slight left`` 等仓库内无源码证据的词元。

轨迹口径
--------
``traj`` 是 ego 系 ``[forward, lateral]`` 的 6×2 航点，间隔 0.5s：
索引 0..5 分别对应 0.5s, 1.0s, ..., 3.0s（与任务约定 +1s/+2s/+3s →
索引 1/3/5 一致）。lateral 正号 = CARLA +y = 车辆右侧（见
``sdk/examples/ivfc_agent/geometry.py:4-16``），正增量 → ``right``。

本模块只依赖 numpy，不跑仿真、不读权重、不改训练代码。
"""
from __future__ import annotations

import argparse
import json
import math
import os
from dataclasses import dataclass

import numpy as np

# 官方纵向 4 类（automot.py:289 + pdm_lite_bev_encoder_dataset.py:396-400）
LONGITUDINAL_ACTIONS = ('accelerate', 'constant', 'slow', 'stop')
# 横向 3 类（convert_collect_sft.py:34-36 的 left/right + 直行）
LATERAL_ACTIONS = ('left', 'straight', 'right')
# 3 个 1s 槽位，与 parse_decision_sequence 的逗号三段格式一致
NUM_SLOTS = 3
TRAJ_DT = 0.5
SLOT_SEPARATOR = ', '
ACTION_SEPARATOR = '+'


@dataclass(frozen=True)
class MetaActionConfig:
    """可调阈值（全部为 SI 单位：米 / 米每秒）。"""

    dt: float = TRAJ_DT             # 相邻航点间隔（秒）
    stop_speed: float = 0.5         # <= 该速度判为 stop
    accel_abs: float = 0.4          # 速度变化绝对阈值 (m/s)
    accel_rel: float = 0.12         # 速度变化相对阈值（当前/上一槽位速度的比例）
    lateral_min_m: float = 0.15     # 1s 窗口横向位移下限（米）
    lateral_ratio: float = 0.10     # |横向位移| / 前向位移 下限
    steer_min: float = 0.08         # 轨迹无效时按 control.steer 回退的阈值
    brake_stop: float = 0.5         # 回退时 brake > 该值判 stop
    throttle_min: float = 0.2       # 回退时 throttle > 该值判 accelerate


DEFAULT_CONFIG = MetaActionConfig()


def parse_traj(traj) -> np.ndarray | None:
    """把任意输入整理成 (6, 2) float64；非法/非有限返回 None。"""
    try:
        arr = np.asarray(traj, dtype=np.float64)
    except (TypeError, ValueError):
        return None
    if arr.shape != (6, 2) or not np.all(np.isfinite(arr)):
        return None
    return arr


def _steps(points: np.ndarray, dt: float) -> tuple[np.ndarray, np.ndarray]:
    """补上 t=0 原点 (0,0)，返回 6 个 0.5s 步的 (速度 m/s, 横向位移 m)。"""
    full = np.vstack((np.zeros((1, 2), dtype=np.float64), points))
    diff = np.diff(full, axis=0)
    return diff[:, 0] / dt, diff[:, 1]


def _slot_speed(fwd_speed: np.ndarray, slot: int) -> float:
    """第 slot 个 1s 窗口的平均前向速度（两步取平均）。"""
    return float(np.mean(fwd_speed[2 * slot:2 * slot + 2]))


def _slot_lateral(lateral: np.ndarray, slot: int) -> float:
    """第 slot 个 1s 窗口的净横向位移（两步相加）。"""
    return float(np.sum(lateral[2 * slot:2 * slot + 2]))


def longitudinal_action(speed: float, reference: float,
                        cfg: MetaActionConfig = DEFAULT_CONFIG) -> str:
    """按未来窗口速度相对参考速度的变化给出纵向动作。"""
    if not math.isfinite(speed):
        return 'stop'
    if speed <= cfg.stop_speed:
        return 'stop'
    threshold = max(cfg.accel_abs, cfg.accel_rel * max(float(reference), 0.0))
    if speed - reference > threshold:
        return 'accelerate'
    if reference - speed > threshold:
        return 'slow'
    return 'constant'


def lateral_action(lateral: float, forward_speed: float,
                   cfg: MetaActionConfig = DEFAULT_CONFIG) -> str:
    """按 1s 窗口横向位移与前向位移给出横向动作；正 lateral = 右。"""
    if not math.isfinite(lateral):
        return 'straight'
    if abs(lateral) < cfg.lateral_min_m:
        return 'straight'
    ratio = abs(lateral) / max(abs(forward_speed) * cfg.dt * 2.0, 1e-6)
    if ratio < cfg.lateral_ratio:
        return 'straight'
    return 'right' if lateral > 0.0 else 'left'


def _fallback_from_control(control, cfg: MetaActionConfig) -> tuple[str, str, str]:
    """trajectory 不可用时，按 control 退化成单时间点动作（保守回退）。"""
    control = control if isinstance(control, dict) else {}

    def number(key: str) -> float:
        try:
            value = float(control.get(key, 0.0))
        except (TypeError, ValueError):
            return 0.0
        return value if math.isfinite(value) else 0.0

    steer, throttle, brake = number('steer'), number('throttle'), number('brake')
    if brake > cfg.brake_stop:
        lon = 'stop'
    elif throttle > cfg.throttle_min:
        lon = 'accelerate'
    else:
        lon = 'constant'
    if steer > cfg.steer_min:
        lat = 'right'
    elif steer < -cfg.steer_min:
        lat = 'left'
    else:
        lat = 'straight'
    return tuple('%s%s%s' % (lon, ACTION_SEPARATOR, lat) for _ in range(NUM_SLOTS))


def control_to_meta_actions(traj, speed, control,
                            cfg: MetaActionConfig = DEFAULT_CONFIG) -> tuple[str, str, str]:
    """从 6×2 ego 系轨迹计算 now/+1s/+2s 三个 meta-action token。

    纵向：每个 1s 窗口的前向平均速度与参考速度比较。now 槽位参考当前
    ``speed``，后两槽位参考前一个窗口速度，因此三段可以不同。
    横向：每个 1s 窗口的净横向位移（相对前向位移）判断 left/straight/right。
    ``control`` 仅在轨迹形状非法或含 NaN 时作为回退。
    """
    points = parse_traj(traj)
    if points is None:
        return _fallback_from_control(control, cfg)
    try:
        ego_speed = float(speed)
    except (TypeError, ValueError):
        ego_speed = 0.0
    if not math.isfinite(ego_speed) or ego_speed < 0.0:
        ego_speed = 0.0

    fwd_speed, lateral = _steps(points, cfg.dt)
    actions: list[str] = []
    reference = ego_speed
    for slot in range(NUM_SLOTS):
        v = _slot_speed(fwd_speed, slot)
        lon = longitudinal_action(v, reference, cfg)
        lat = lateral_action(_slot_lateral(lateral, slot), v, cfg)
        actions.append('%s%s%s' % (lon, ACTION_SEPARATOR, lat))
        reference = v
    return actions[0], actions[1], actions[2]


def decision_token(traj, speed, control,
                   cfg: MetaActionConfig = DEFAULT_CONFIG) -> str:
    """生成 ``parse_decision_sequence`` 可直接解析的三段式 token 字符串。

    例：``accelerate+right, slow+right, constant+straight``。
    """
    return SLOT_SEPARATOR.join(control_to_meta_actions(traj, speed, control, cfg))


def meta_action_vocab() -> dict[str, int]:
    """枚举全部 12^3=1728 个三段 token，生成可直接喂给 --decision-vocab 的表。"""
    words = ['%s%s%s' % (lon, ACTION_SEPARATOR, lat)
             for lon in LONGITUDINAL_ACTIONS for lat in LATERAL_ACTIONS]
    sequences = [SLOT_SEPARATOR.join((a, b, c))
                 for a in words for b in words for c in words]
    return {token: index for index, token in enumerate(sorted(sequences))}


def write_decision_vocab(path: str, vocab: dict[str, int]) -> int:
    """把词表写成 JSON object 并写入 path，返回条目数。"""
    out_dir = os.path.dirname(os.path.abspath(path))
    if out_dir:
        os.makedirs(out_dir, exist_ok=True)
    with open(path, 'w', encoding='utf-8') as fout:
        json.dump(vocab, fout, ensure_ascii=False, indent=2, sort_keys=True)
        fout.write('\n')
    return len(vocab)


def main() -> None:
    parser = argparse.ArgumentParser(
        description='生成 AutoMoT meta-action 三段式 decision_vocab.json')
    parser.add_argument('-o', '--out', required=True, help='输出 JSON 路径')
    args = parser.parse_args()
    count = write_decision_vocab(args.out, meta_action_vocab())
    print('wrote %d decision tokens -> %s' % (count, args.out))


if __name__ == '__main__':
    main()
