# -*- coding: utf-8 -*-
"""官方 MOTAgent 停车脱困 / force_move 的无依赖实现（opt-in，默认关闭）。

参数逐值照抄官方 team_code/mot_b2d_agent.py：死锁窗口 1500 帧、快照间隔
200 帧、最大位移 5 m；阶段 1 持续 40 帧，steer=-0.65、throttle=0.45；
位移 >6 m 或朝向变化 >25° 提前结束；冷却 2400 帧。
只覆盖 steer/throttle/brake，reverse/hand_brake 由 SDK 安全契约继续约束。
"""
from __future__ import annotations

import math
from collections import deque
from dataclasses import dataclass, field
from typing import Any

import numpy as np

from .ukf import normalize_angle


@dataclass
class ParkingEscape:
    snapshot_interval: int = 200
    deadlock_window: int = 1500
    deadlock_max_disp: float = 5.0
    phase1_frames: int = 40
    escape_disp: float = 6.0
    heading_change_deg: float = 25.0
    cooldown_frames: int = 2400
    start_check_frame: int = 200
    start_disp_thresh: float = 6.0
    stuck_threshold: int = 300
    creep_duration: int = 14
    creep_throttle: float = 0.4

    snapshots: deque = field(default_factory=lambda: deque(maxlen=16))
    active: bool = False
    phase: int = 0
    timer: int = 0
    anchor: np.ndarray | None = None
    start_compass: float | None = None
    attempt: int = 0
    direction: float = 1.0
    cooldown: int = 0
    start_anchor: np.ndarray | None = None
    start_checked: bool = False
    start_detected: bool = False
    stuck_detector: int = 0
    force_move: int = 0
    last_reason: str = ''
    # 结构化判定事件，由 runtime 消费后写 agent_events.jsonl（type=decision）。
    events: list = field(default_factory=list)
    _creep_pending: bool = False
    _creep_active: bool = False
    _stuck_reported: bool = False
    _suppression_logged: bool = False
    _deadlock_reported: bool = False
    _start_guard_reported: bool = False

    # ------------------------------------------------------------------
    # 检测
    # ------------------------------------------------------------------
    def check_start(self, ego_pos: Any, step: int, buffer_phase: int = 31,
                    start_parked_guard: bool = False) -> bool:
        """开局一次性停车起步检测；位移 <6 m 则后续禁用 force_move。

        ``start_parked_guard`` 只对“从停车位起步/驶出车位”的任务为 True。
        ``park_at_destination`` 这类“从道路开到车位”的任务必须为 False，
        否则开局被 1m 障碍卡住 11.5s 就会被误判成 parking start，
        force_move 永久禁用，车辆刹死到 300s 上限。
        """
        if not start_parked_guard:
            if not self._start_guard_reported:
                self._start_guard_reported = True
                self.events.append({
                    'decision': 'start_guard_skipped',
                    'reason': 'not_start_parked_task',
                    'step': int(step),
                })
            self.start_checked = True
            self.start_detected = False
            return False
        pos = np.asarray(ego_pos, dtype=float).reshape(2)
        if self.start_anchor is None:
            self.start_anchor = pos.copy()
        if not self.start_checked and step >= buffer_phase + self.start_check_frame:
            disp = float(np.linalg.norm(pos - self.start_anchor))
            self.start_detected = disp < self.start_disp_thresh
            self.start_checked = True
            self.events.append({
                'decision': ('start_parked_detected'
                             if self.start_detected else 'start_parked_check'),
                'reason': ('guard_force_move_disabled'
                           if self.start_detected else 'not_start_parked'),
                'step': int(step),
                'displacement_m': round(disp, 3),
                'threshold_m': float(self.start_disp_thresh),
            })
        return self.start_detected

    def update(self, ego_pos: Any, compass: float, step: int) -> bool:
        """定期记录位置快照；窗口内最大位移不足则判定死锁。"""
        if self.cooldown > 0:
            self.cooldown -= 1
        if self.active:
            return False
        pos = np.asarray(ego_pos, dtype=float).reshape(2)
        if step % self.snapshot_interval == 0:
            self.snapshots.append((step, pos.copy()))
        cutoff = step - self.deadlock_window
        while self.snapshots and self.snapshots[0][0] < cutoff:
            self.snapshots.popleft()
        if len(self.snapshots) < 2:
            return False
        oldest_step, oldest_pos = self.snapshots[0]
        if step - oldest_step < self.deadlock_window or self.cooldown > 0:
            return False
        max_disp = max(float(np.linalg.norm(p - oldest_pos)) for _, p in self.snapshots)
        deadlocked = max_disp < self.deadlock_max_disp
        if deadlocked and not self._deadlock_reported:
            self._deadlock_reported = True
            self.events.append({
                'decision': 'deadlock_detected',
                'step': int(step),
                'window_frames': int(self.deadlock_window),
                'max_displacement_m': round(max_disp, 3),
                'threshold_m': float(self.deadlock_max_disp),
            })
        if not deadlocked:
            self._deadlock_reported = False
        return deadlocked

    # ------------------------------------------------------------------
    # 状态转移
    # ------------------------------------------------------------------
    def activate(self, ego_pos: Any, compass: float) -> None:
        if self.active:
            return
        self.active = True
        self.phase = 1
        self.timer = self.phase1_frames
        self.anchor = np.asarray(ego_pos, dtype=float).reshape(2).copy()
        self.start_compass = float(compass)
        self.attempt += 1
        self.direction = 1.0  # 固定向左：CARLA 靠右行驶，车位在右侧
        self.stuck_detector = 0
        self.force_move = 0
        self.cooldown = 0
        self.last_reason = 'activated'
        self.events.append({
            'decision': 'parking_escape_start',
            'attempt': int(self.attempt),
            'phase': int(self.phase),
            'phase1_frames': int(self.phase1_frames),
            'steer': -float(self.direction) * 0.65,
            'throttle': 0.45,
        })

    def end(self, reason: str = '') -> None:
        self.active = False
        self.phase = 0
        self.timer = 0
        self.cooldown = self.cooldown_frames
        self.last_reason = reason
        self._deadlock_reported = False
        self.events.append({
            'decision': 'parking_escape_end',
            'reason': reason,
            'attempt': int(self.attempt),
            'cooldown_frames': int(self.cooldown_frames),
        })

    # ------------------------------------------------------------------
    # 控制覆盖
    # ------------------------------------------------------------------
    def override(self, control: dict, ego_pos: Any, compass: float) -> dict:
        """阶段 1 强制左转+油门；达成位移/转角或超时即结束。"""
        out = dict(control)
        if not self.active:
            return out
        pos = np.asarray(ego_pos, dtype=float).reshape(2)
        disp = float(np.linalg.norm(pos - self.anchor)) if self.anchor is not None else 0.0
        heading = 0.0
        if self.start_compass is not None:
            heading = abs(math.degrees(normalize_angle(float(compass) - self.start_compass)))
        self.timer -= 1
        if disp > self.escape_disp or heading > self.heading_change_deg or self.timer <= 0:
            self.end('disp=%.1fm heading=%.1fdeg timer=%d'
                     % (disp, heading, self.timer))
            return out
        out['steer'] = -self.direction * 0.65   # CARLA 正 steer 向右，-0.65 为左转
        out['throttle'] = 0.45
        out['brake'] = False
        return out

    def update_stuck(self, speed: float, control: dict, *,
                     allow_creep: bool = True,
                     block_info: dict | None = None) -> dict:
        """通用卡住蠕行：停车起步回合禁用，避免误触发。

        判定帧只记录 ``stuck_detected``（下一帧才真正开始蠕动），蠕动
        首帧记录 ``creep_start``、最后一帧后的恢复帧记录 ``creep_end``。
        ``allow_creep=False`` 用于红绿灯/停车让行等“有明确停车意图且无
        障碍/无油门请求”的场景，避免把正常等灯误判成卡死。
        """
        out = dict(control)
        info = dict(block_info or {})
        speed_f = float(speed) if math.isfinite(float(speed)) else 0.0
        if self.active:
            self.stuck_detector = 0
            self.force_move = 0
            if self._creep_active or self._creep_pending:
                self._creep_pending = False
                self._creep_active = False
                self.events.append({
                    'decision': 'creep_end',
                    'reason': 'parking_escape_active',
                    'speed': round(speed_f, 3),
                })
            return out

        if speed_f < 0.1:
            self.stuck_detector += 1
        elif speed_f > 0.2:
            if self._stuck_reported or self.stuck_detector > self.stuck_threshold:
                self.events.append({
                    'decision': 'stuck_cleared',
                    'speed': round(speed_f, 3),
                    'stuck_frames': int(self.stuck_detector),
                })
            self.stuck_detector = 0
            self._stuck_reported = False
            self._suppression_logged = False

        # 阈值首次越过：无论最终是否允许蠕动都记录一条判定日志。
        if (self.stuck_detector > self.stuck_threshold
                and not self._stuck_reported):
            self._stuck_reported = True
            if self.start_detected:
                reason = 'start_parked_guard'
            elif not allow_creep:
                reason = str(info.get('reason') or 'intentional_stop')
            else:
                reason = 'standstill_threshold'
            event = {
                'decision': 'stuck_detected',
                'reason': reason,
                'stuck_frames': int(self.stuck_detector),
                'threshold': int(self.stuck_threshold),
                'speed': round(speed_f, 3),
                'allow_creep': bool(allow_creep and not self.start_detected),
                'creep_frames': int(self.creep_duration),
                'creep_throttle': float(self.creep_throttle),
            }
            event.update(info)
            self.events.append(event)

        scheduled = False
        if (self.stuck_detector > self.stuck_threshold
                and self.force_move <= 0
                and not self._creep_pending and not self._creep_active):
            if self.start_detected:
                if not self._suppression_logged:
                    self._suppression_logged = True
                    self.events.append({
                        'decision': 'creep_suppressed',
                        'reason': 'start_parked_guard',
                        'stuck_frames': int(self.stuck_detector),
                        'threshold': int(self.stuck_threshold),
                    })
            elif not allow_creep:
                if not self._suppression_logged:
                    self._suppression_logged = True
                    event = {
                        'decision': 'creep_suppressed',
                        'reason': str(info.get('reason') or 'intentional_stop'),
                        'stuck_frames': int(self.stuck_detector),
                        'threshold': int(self.stuck_threshold),
                        'speed': round(speed_f, 3),
                    }
                    event.update(info)
                    self.events.append(event)
            else:
                # 判定帧不立刻给油：下一帧开始蠕动，便于逐帧对齐日志。
                self.force_move = int(self.creep_duration)
                self._creep_pending = True
                scheduled = True

        if not scheduled and self._creep_pending and self.force_move > 0:
            self._creep_pending = False
            self._creep_active = True
            self.events.append({
                'decision': 'creep_start',
                'reason': 'stuck_recovery',
                'frames': int(self.force_move),
                'throttle': float(self.creep_throttle),
                'speed': round(speed_f, 3),
            })
        if self._creep_active and self.force_move > 0:
            # 蠕动油门固定为 creep_throttle；旧实现取 max(0.4, 模型油门)，
            # 实测模型输出 0.75 时会以 0.75 顶向前方障碍，放大碰撞风险。
            out['throttle'] = float(self.creep_throttle)
            out['brake'] = False
            self.force_move -= 1
        elif self._creep_active and self.force_move <= 0:
            self._creep_active = False
            # 一次蠕动结束后清空计数，避免仍被静态障碍顶住时每 2 帧
            # 重复触发蠕动；下一次判定至少重新累计 stuck_threshold 帧。
            self.stuck_detector = 0
            self._stuck_reported = False
            self._suppression_logged = False
            self.events.append({
                'decision': 'creep_end',
                'reason': 'creep_finished',
                'speed': round(speed_f, 3),
            })
        return out


__all__ = ['ParkingEscape']
