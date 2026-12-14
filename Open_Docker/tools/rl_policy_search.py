#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""闭环策略参数搜索（轻量贝叶斯/随机搜索 + 失败诊断）。

不训练模型权重，只搜索控制/安全层参数。每轮：
  1. 从当前分布采样一组参数
  2. 跑一个 case（通过 controller.py + 派生镜像 ENV）
  3. 读 summary.json + RouteScenario criteria 判定 reward
  4. 归因失败原因，更新最优参数与采样分布（精英 + 扰动）

用文件做状态持久化，自动唤醒每次调用 `--once` 跑一轮。
"""
from __future__ import annotations

import argparse
import json
import math
import os
import random
import shutil
import subprocess
import time
from dataclasses import dataclass
from pathlib import Path

WS = Path('/home/root1/桌面/autocar/Open_Docker')
D = Path('/media/root1/3b683efe-17ed-4ba0-86a6-7e4e1bbe8e71/tmp/datasets/closed_loop_results')
BASE = Path('/media/root1/3b683efe-17ed-4ba0-86a6-7e4e1bbe8e71/tmp/datasets/rl_policy_search')
STATE = BASE / 'state.json'
LOG = BASE / 'search.log'
CASES = BASE / 'cases.json'

# 可调参数空间：env_name -> ParamSpec(下限, 上限, 默认值, 类型)。
# 关键修复：config.py 的 _env_int() 用 int(raw) 解析，写 "1.86" 会抛 ValueError
# 并静默回退默认值，导致整数维度从未真正被搜索。这里显式区分 INT/FLOAT：
# INT 维度采样后取整，写 Dockerfile ENV 时也只写整数字符串。
INT, FLOAT = 'int', 'float'


@dataclass(frozen=True)
class ParamSpec:
    lo: float
    hi: float
    default: float
    kind: str = FLOAT

    def cast(self, value: float):
        """先裁剪到 [lo, hi]，再按类型取整/保留浮点。"""
        v = min(self.hi, max(self.lo, value))
        return int(round(v)) if self.kind == INT else float(v)


SPACE = {
    # --- 既有维度 ---
    'IVFC_MAX_SPEED': ParamSpec(3.0, 12.0, 8.0),
    # 下界 2.0 会让车几乎不动（刹停/推进不足占失败大头）；参考 PDM-Lite
    # 最低目标速度策略，抬到 3.0 m/s 起步。
    'IVFC_TARGET_SPEED': ParamSpec(3.0, 8.0, 4.5),
    'IVFC_MAX_THROTTLE': ParamSpec(0.4, 1.0, 0.75),
    'IVFC_FRONT_OBSTACLE_DISTANCE': ParamSpec(2.0, 8.0, 5.0),
    'IVFC_EMERGENCY_BRAKE_DISTANCE': ParamSpec(0.8, 3.0, 2.5),
    'IVFC_FRONT_CORRIDOR_HALF_WIDTH': ParamSpec(1.0, 2.5, 1.6),
    # 整数维度：AE 推理周期（step）与历史帧采样步长（step）。
    # 固定每 2 帧推理一次（10Hz）：这是“决策新鲜度 vs wall time”的折中——
    # period=1 时推理帧端到端 433ms、case 耗时翻倍，而车每帧只移动几厘米，
    # 新预测与缓存预测差异极小。period=2 时缓存帧 174ms、age≈50~100ms。
    'IVFC_MODEL_PERIOD_STEPS': ParamSpec(2, 2, 2, INT),
    'IVFC_HISTORY_STRIDE': ParamSpec(5, 15, 10, INT),
    # --- 新增控制维度（config.py 已支持同名 env 覆盖）---
    # 预瞄 = gain * speed，再被 min/max 夹住；中心为当前默认值 0.8 / 6 / 18 m。
    'IVFC_LOOKAHEAD_MIN': ParamSpec(3.0, 10.0, 6.0),
    'IVFC_LOOKAHEAD_MAX': ParamSpec(10.0, 24.0, 18.0),
    'IVFC_LOOKAHEAD_GAIN': ParamSpec(0.4, 1.5, 0.8),
    # 横向 PID：默认 0.65/0.02/0.15；上限覆盖 TF++ 公开值 1.25/0.75/0.3。
    'IVFC_STEER_KP': ParamSpec(0.3, 1.6, 0.65),
    'IVFC_STEER_KI': ParamSpec(0.0, 0.8, 0.02),
    'IVFC_STEER_KD': ParamSpec(0.0, 0.5, 0.15),
    # 超速时的刹车 P 增益；默认 0.80，范围兼顾温和与激进刹停。
    'IVFC_BRAKE_KP': ParamSpec(0.3, 1.5, 0.80),
    # 速度误差死区：过小会频繁切换油门/刹车，过大会跟不准目标车速。
    'IVFC_SPEED_DEADBAND': ParamSpec(0.05, 0.8, 0.35),
    # --- AutoMoT control_pid 判据（TF++ 公开值 0.4 / 1.1）---
    'IVFC_AUTOMOT_BRAKE_SPEED': ParamSpec(0.1, 1.0, 0.4),
    'IVFC_AUTOMOT_BRAKE_RATIO': ParamSpec(1.0, 1.6, 1.1),
    # --- 开关：TF++ 动态预瞄 / SafetyMonitor 静止蠕行（默认=旧行为 / 修复开启）---
    # TF++ 动态预瞄（低速看近点/高速看远点）默认打开；前 40 轮该维度
    # 基本被采成 0，等于没验证过横向控制收益。
    'IVFC_DYNAMIC_LOOKAHEAD': ParamSpec(0, 1, 1, INT),
    'IVFC_SAFETY_CREEP_RELEASE': ParamSpec(0, 1, 1, INT),
}


def log(msg: str) -> None:
    LOG.parent.mkdir(parents=True, exist_ok=True)
    with LOG.open('a') as f:
        f.write('[%s] %s\n' % (time.strftime('%F %T'), msg))


def normalize_params(params: dict) -> dict:
    """兼容旧 state：补齐新增维度、丢弃已删除维度，并强制 INT 维度为整数。

    旧 state.json 里两个整数维度存的是浮点（如 3.5465），必须在这里纠正；
    新增的控制维度在旧 state 中不存在，用 SPACE 默认值补齐，避免 KeyError。
    """
    out = {}
    for k, spec in SPACE.items():
        try:
            out[k] = spec.cast(float(params.get(k, spec.default)))
        except (TypeError, ValueError):
            out[k] = spec.default
    return out


def load_state() -> dict:
    if STATE.exists():
        s = json.loads(STATE.read_text())
        s['params'] = normalize_params(s.get('params', {}))
        s['best_params'] = normalize_params(s.get('best_params', {}))
        return s
    defaults = normalize_params({})
    return {
        'stage': 'L1',
        'params': dict(defaults),
        'best_params': dict(defaults),
        'best_reward': -1e9,
        'history': [],
        'passed': {'L1': [], 'L3': [], 'L5': []},
        'trial': 0,
    }


def save_state(s: dict) -> None:
    STATE.parent.mkdir(parents=True, exist_ok=True)
    STATE.write_text(json.dumps(s, indent=2))


def sample_params(s: dict) -> dict:
    """精英附近高斯扰动 + 小概率全局随机（ε-greedy）；INT 维度取整采样。"""
    best = normalize_params(s.get('best_params', {}))
    if s['trial'] < 3 or random.random() < 0.25:
        out = {}
        for k, spec in SPACE.items():
            if spec.kind == INT:
                # 整数维度用闭区间均匀整数采样，不再写出 1.86 这类非法值。
                out[k] = random.randint(int(spec.lo), int(spec.hi))
            else:
                out[k] = spec.cast(random.uniform(spec.lo, spec.hi))
        return out
    out = {}
    for k, spec in SPACE.items():
        sigma = (spec.hi - spec.lo) * 0.15
        out[k] = spec.cast(random.gauss(float(best[k]), sigma))
    # 强制体验：第 41~50 轮把动态预瞄固定打开，专门验证 TF++ 公式的收益。
    # 之后恢复自由搜索，由 reward 决定是否保留。
    if 40 < int(s['trial']) <= 50:
        out['IVFC_DYNAMIC_LOOKAHEAD'] = 1
    return out


def env_literal(v) -> str:
    """Dockerfile ENV 值：INT 写整数，FLOAT 用 %g，避免 int('1.86') 解析失败。"""
    return str(int(v)) if isinstance(v, int) else ('%g' % float(v))


def select_case(s: dict) -> str:
    """选当前等级下尚未 passed 的 case；该级通过数 >=6 就进入下一级。

    任务口径是每级 6 个通过即可进阶，而不是把该级全部 case 跑完
    （L1/L3/L5 各有 232 个 case，池子永远不会空）。
    """
    order = ['L1', 'L3', 'L5']
    level = s['stage']
    data = json.loads(CASES.read_text())
    # 达标即进阶：当前级已通过 >=6 个，切到下一级。
    while level in order and len(s['passed'].get(level, [])) >= 6:
        i = order.index(level)
        if i >= len(order) - 1:
            return ''  # L5 也达标，全部完成
        level = order[i + 1]
        s['stage'] = level
        log('stage advanced to %s (previous level passed >=6)' % level)
        save_state(s)
    pool = [c for c in data.get(level, []) if c not in s['passed'].get(level, [])]
    if not pool:
        return ''
    return random.choice(pool)


def diagnose(run_dir: Path) -> dict:
    """从 summary / criteria / agent.log 判断失败原因。"""
    info = {'status': None, 'route': None, 'collision': None,
            'cause': 'unknown', 'source': None, 'evidence': []}
    summary = next(run_dir.rglob('summary.json'), None)
    if summary:
        info['status'] = json.loads(summary.read_text()).get('status')
    crit = next(run_dir.rglob('RouteScenario_*.json'), None)
    if crit:
        failed = []
        for c in json.loads(crit.read_text()).get('criteria', []):
            n = c.get('name', '')
            if n == 'RouteCompletionTest':
                info['route'] = c.get('actual')
            if n == 'CollisionTest':
                info['collision'] = c.get('actual')
            if c.get('success') is False:
                failed.append(n)
                info['evidence'].append('%s=%s' % (n, c.get('actual')))
        if failed and info['status'] == 'task_failed':
            # 路线/碰撞都过，但场景专属判据没过（如 S7 车道保持、Duration）。
            info['cause'] = 'scene_criteria_failed'
    agent_log = next(run_dir.rglob('agent.log'), None)
    if agent_log:
        txt = agent_log.read_text(errors='replace')
        if 'CUDA out of memory' in txt:
            info['cause'] = 'cuda_oom_fallback'
        elif 'reason=front_obstacle' in txt:
            info['cause'] = 'front_obstacle_brake'
        elif 'prediction_stale' in txt:
            info['cause'] = 'prediction_stale'
        elif 'source=rule' in txt:
            info['cause'] = 'rule_fallback'
        elif info['collision']:
            info['cause'] = 'collision'
        elif info['route'] is not None and info['route'] < 100:
            info['cause'] = 'route_incomplete'
        else:
            # 环境被 SIGTERM 强杀时 evaluator 来不及写 RouteScenario criteria，
            # 此时 route/collision 为 null，但 agent 日志能证明是否持续刹停。
            summary_txt = summary.read_text(errors='replace') if summary else ''
            if 'signal 15' in summary_txt and 'brake=1.00' in txt:
                info['cause'] = 'timeout_vehicle_braked'
                info['evidence'].append('environment signal 15 with sustained brake=1.00')
        if 'source=automot_agent' in txt:
            info['source'] = 'automot_agent'
    return info


def reward_of(info: dict) -> float:
    r = 0.0
    if info['status'] == 'passed':
        r += 100.0
    if info['route'] is not None:
        r += float(info['route']) * 0.5
    if info['collision']:
        r -= 50.0 * float(info['collision'])
    if info['cause'] in ('cuda_oom_fallback', 'rule_fallback'):
        r -= 30.0
    return r


def run_trial(s: dict, params: dict, case: str, safety_on: bool = False,
              record_lidar: bool = False) -> dict:
    """用派生镜像注入 env 参数跑一个 case。

    safety_on=True 时覆盖 base 镜像里写死的 IVFC_SAFETY_LAYER=0，
    用于采集雷达障碍遥测（仅手动测试用，自动唤醒不传）。
    """
    tag = 'myteam/model:rl-search-%d' % s['trial']
    build = Path('/tmp/ivfc_rl_build')
    if build.exists():
        shutil.rmtree(build)
    build.mkdir()
    lines = ['FROM myteam/model:automot-agent-port']
    # 把本地修好的 agent 代码覆盖进派生镜像：新增的 env 覆盖与 control_pid /
    # SafetyMonitor 架构修复都在这些文件里。这样无需重建 base 镜像（当前可能
    # 有搜索轮次正在用它），下一步搜索就能用上新代码；EntryPoint / 权重 / 官方
    # SDK 协议文件一律不动。文件不存在时静默跳过，保持旧行为。
    agent_src = WS / 'sdk' / 'examples' / 'ivfc_agent'
    # contracts.py 必须一起覆盖：runtime.py 会传 route_world，旧版 ModelInput
    # 没有该字段时会直接 TypeError，整局没有有效 step。
    for rel in ('contracts.py', 'config.py', 'controller.py', 'policy.py', 'safety.py',
                'safety_layer.py', 'runtime.py', 'ego_state.py', 'route.py', 'sensors.py',
                'telemetry.py', 'ivfc_bev.py', 'ukf.py', 'bev.py', 'geometry.py',
                'ego_encoder.py', 'expert_avoidance.py',
                'lidar_fusion.py', 'parking_escape.py',
                'models/automot_backend.py', 'models/automot_agent_backend.py',
                'models/automot_loader.py', 'models/factory.py', 'models/rule_backend.py',
                'models/remote_backend.py'):
        source = agent_src / rel
        if not source.is_file():
            continue
        target = build / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source, target)
        lines.append('COPY --chown=1000:1000 %s /app/ivfc_agent/%s' % (rel, rel))
    for k, v in params.items():
        lines.append('ENV %s=%s' % (k, env_literal(v)))
    # base 镜像写死 IVFC_SAFETY_LAYER=0（雷达安全层关闭，日志里 obstacle_points 恒为 0）。
    # 手动测试需要雷达障碍遥测时打开它；自动唤醒默认关闭，不改变搜索行为。
    if safety_on:
        lines.append('ENV IVFC_SAFETY_LAYER=1')
    if record_lidar:
        lines.append('ENV IVFC_RECORD_LIDAR_SAMPLE=1')
    (build / 'Dockerfile').write_text('\n'.join(lines) + '\n')
    subprocess.run(['docker', 'build', '-f', 'Dockerfile', '-t', tag, '.'],
                   cwd=build, capture_output=True, text=True, timeout=600)
    stamp = time.strftime('%Y%m%d-%H%M%S')
    root = D / ('rl_search_%s_%s_%s' % (stamp, case, s['trial']))
    out = root / case
    cmd = ['python3', 'controller.py',
           '--environment-image', 'competition-environment:public-v1',
           '--agent-image', tag, '--case', case, '--view', 'none', '--skip-check',
           '--sim-gpu', '0', '--agent-gpu', '0', '--agent-cpus', '4',
           '--agent-memory', '20g', '--timeout', '600',
           '--startup-timeout', '600', '--step-timeout', '60',
           '--output', str(out)]
    log('trial=%d case=%s params=%s' % (s['trial'], case, params))
    subprocess.run(cmd, cwd=WS, capture_output=True, text=True, timeout=1200)
    info = diagnose(root)
    info['params'] = params
    info['case'] = case
    info['root'] = str(root)
    return info


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument('--once', action='store_true', help='只跑一轮（自动唤醒用）')
    ap.add_argument('--init-cases', action='store_true', help='初始化 case 列表')
    ap.add_argument('--case', default=None,
                    help='直接指定单个 case（如 S4-0131）测试，跳过自动选 case；'
                         '不传则保持自动唤醒原行为')
    ap.add_argument('--safety-on', action='store_true',
                    help='手动测试时打开雷达安全层(IVFC_SAFETY_LAYER=1)，'
                         '用于采集 obstacle_points/ttc 遥测；自动唤醒不传')
    ap.add_argument('--record-lidar', action='store_true',
                    help='手动测试时把 ego 系 LiDAR 采样点云写进 telemetry，'
                         '用于可视化激光雷达探测内容；自动唤醒不传')
    args = ap.parse_args()

    if args.init_cases:
        rows = (Path('/tmp/opencode/all_cases.tsv').read_text().splitlines())
        data = {lv: [] for lv in ('L1', 'L3', 'L5')}
        for r in rows:
            p = r.split()
            # 任务口径是 S1-S9，排除 news8（另一个独立场景）。
            if len(p) >= 3 and p[2] in data and p[1].startswith('S') and p[1] != 'news8':
                data[p[2]].append(p[0])
        CASES.parent.mkdir(parents=True, exist_ok=True)
        CASES.write_text(json.dumps(data, indent=2))
        log('cases initialized: %s' % {k: len(v) for k, v in data.items()})
        return

    s = load_state()
    # 指定 case 时跳过自动选择（用于直接测试某个场景），其余流程与 --once 一致。
    case = args.case or select_case(s)
    if not case:
        log('ALL STAGES COMPLETE')
        return
    params = sample_params(s)
    info = run_trial(s, params, case, safety_on=bool(args.safety_on),
                     record_lidar=bool(args.record_lidar))
    r = reward_of(info)
    s['trial'] += 1
    s['history'].append(info)
    if info['status'] == 'passed':
        s['passed'][s['stage']].append(case)
    if r > s['best_reward']:
        s['best_reward'] = r
        s['best_params'] = dict(params)
    save_state(s)
    log('result trial=%d case=%s status=%s cause=%s reward=%.1f best=%.1f' %
        (s['trial'], case, info['status'], info['cause'], r, s['best_reward']))


if __name__ == '__main__':
    main()
