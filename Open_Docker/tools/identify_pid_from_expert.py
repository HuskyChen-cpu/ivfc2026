#!/usr/bin/env python3
"""从 expert.jsonl 专家控制数据辨识非神经网络控制参数的可行性实验。

数据事实（实测 S1-0011）：
  - 来源 source=carla_autopilot（BasicAgent 特权专家）
  - 有 target_point=[10m, 横向偏移] / next_target_point=[20m, ...]（相对 ego）
  - traj 为空间采样（0.75m 固定间距），不是时间采样 -> 不能用 *20Hz 还原 desired_speed
  - control={throttle,brake,steer,reverse,hand_brake}, ego={x,y,yaw,speed}, simulation_time

因此分两条路线：
  A. 横向 PID：用 target_point 算 err = atan2(tp_y,tp_x)*180/pi/90，
     最小二乘拟合 steer = kp*err + kd*d(err) + ki*mean_win(err)。数据直接支持。
  B. 纵向：无 desired_speed 标签，改为统计辨识“专家刹车/油门决策边界”：
     - brake = f(speed, 减速度) 的阈值网格搜索（给出停车速度/减速度阈值参考）
     - throttle -> 加速度增益（给出速度控制器增益参考）
     注意：这是“专家风格参考值”，不是我们 control_pid 公式的精确拟合。

用法: python identify_pid_from_expert.py <case_dir> [...]
"""
import glob
import json
import math
import sys
from collections import deque

import numpy as np

ERR_WINDOW = 6


def target_err(tp):
    """用 target_point(相对 ego, x 前 / y 左) 算归一化横向误差，和我们的 PID 同定义。"""
    tp = np.asarray(tp, dtype=np.float64)
    if tp.shape[0] < 2:
        return None
    yaw = math.atan2(float(tp[1]), float(tp[0]))
    err = yaw % (2 * math.pi)
    if err >= math.pi:
        err -= 2 * math.pi
    return err * 180.0 / math.pi / 90.0


def load_case(root):
    samples = []
    for path in sorted(glob.glob(root + '/**/expert.jsonl', recursive=True)):
        seq = []
        with open(path) as f:
            for line in f:
                try:
                    o = json.loads(line)
                except Exception:
                    continue
                c = o.get('control') or {}
                ego = o.get('ego') or {}
                if not all(k in c for k in ('throttle', 'brake', 'steer')):
                    continue
                if o.get('target_point') is None:
                    continue
                err = target_err(o['target_point'])
                if err is None:
                    continue
                seq.append({
                    'err': err,
                    'speed': float(ego.get('speed', 0.0)),
                    't': float(o.get('simulation_time', 0.0)),
                    'steer': float(c['steer']),
                    'throttle': float(c['throttle']),
                    'brake': float(c['brake']),
                })
        win = deque([0.0] * ERR_WINDOW, maxlen=ERR_WINDOW)
        prev = None
        for s in seq:
            win.append(s['err'])
            s['integral'] = float(np.mean(win))
            s['derr'] = (s['err'] - prev) if prev is not None else 0.0
            prev = s['err']
            samples.append(s)
    return samples


def add_accel(samples):
    """按 simulation_time 差分算加速度（按 case 分组，避免跨 case 串帧）。"""
    # load_case 已按文件顺序串联，这里用 t 单调性切分
    prev_t, prev_v = None, None
    for s in samples:
        if prev_t is None or s['t'] <= prev_t:
            s['accel'] = 0.0
        else:
            s['accel'] = (s['speed'] - prev_v) / (s['t'] - prev_t)
        prev_t, prev_v = s['t'], s['speed']


def fit_lateral(samples):
    X = np.array([[s['err'], s['derr'], s['integral']] for s in samples])
    y = np.array([s['steer'] for s in samples])
    beta, *_ = np.linalg.lstsq(X, y, rcond=None)
    pred = X @ beta
    ss_res = float(np.sum((y - pred) ** 2))
    ss_tot = float(np.sum((y - y.mean()) ** 2))
    return {
        'kp': float(beta[0]), 'kd': float(beta[1]), 'ki': float(beta[2]),
        'r2': 1 - ss_res / ss_tot if ss_tot > 0 else float('nan'),
        'n': len(y), 'steer_std': float(y.std()),
    }


def fit_brake_boundary(samples):
    """网格搜索专家刹车判据: brake = (speed < v_stop) or (accel < -a_dec)。"""
    v = np.array([s['speed'] for s in samples])
    a = np.array([s['accel'] for s in samples])
    expert = np.array([s['brake'] > 0.5 for s in samples])
    best = None
    for vs in np.arange(0.0, 3.05, 0.1):
        for ad in np.arange(0.0, 3.05, 0.1):
            pred = (v < vs) | (a < -ad)
            acc = float(np.mean(pred == expert))
            if best is None or acc > best['acc']:
                best = dict(v_stop=float(vs), a_dec=float(ad), acc=acc)
    best['expert_brake_frac'] = float(expert.mean())
    best['n'] = len(expert)
    return best


def fit_throttle_gain(samples):
    """在专家未刹车且加速样本上拟合 throttle -> accel 增益。"""
    x, y = [], []
    for s in samples:
        if s['brake'] > 0.5 or s['accel'] <= 0.0:
            continue
        x.append(s['throttle'])
        y.append(s['accel'])
    x, y = np.array(x), np.array(y)
    if len(x) < 10:
        return dict(k=None, n=len(x))
    k = float(np.dot(x, y) / max(1e-9, np.dot(x, x)))
    pred = k * x
    ss_res = float(np.sum((y - pred) ** 2))
    ss_tot = float(np.sum((y - y.mean()) ** 2))
    return dict(k=k, r2=1 - ss_res / ss_tot if ss_tot > 0 else None, n=len(x))


def main():
    roots = sys.argv[1:]
    if not roots:
        print('usage: identify_pid_from_expert.py <case_dir> [...]')
        return
    samples = []
    for r in roots:
        samples.extend(load_case(r))
    add_accel(samples)
    print('total samples:', len(samples))
    if not samples:
        return
    lat = fit_lateral(samples)
    brk = fit_brake_boundary(samples)
    thr = fit_throttle_gain(samples)
    print('--- A. lateral PID (direct supervised fit) ---')
    print('kp=%.4f kd=%.4f ki=%.4f R2=%.4f (n=%d, steer_std=%.4f)'
          % (lat['kp'], lat['kd'], lat['ki'], lat['r2'], lat['n'], lat['steer_std']))
    print('--- B. brake decision boundary (expert-style reference) ---')
    print('v_stop=%.2f m/s a_dec=%.2f m/s^2 acc=%.4f (expert_brake_frac=%.4f, n=%d)'
          % (brk['v_stop'], brk['a_dec'], brk['acc'], brk['expert_brake_frac'], brk['n']))
    print('--- B. throttle -> accel gain (reference) ---')
    print('k=%.4f R2=%.4f (n=%d)' % (thr['k'], thr['r2'], thr['n'])
          if thr['k'] is not None else 'not enough samples: %s' % thr)


if __name__ == '__main__':
    main()
