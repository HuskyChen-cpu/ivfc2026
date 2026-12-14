# -*- coding: utf-8 -*-
"""
可让车辆"动起来"的路线跟踪基线 Agent（只改这个文件，不动 SDK/环境/场景）。

设计目标
--------
官方示例 examples/agent.py 只会返回 brake=1.0，车辆永远不动。
本文件用赛事提供的公开信息让车沿路线行驶：

    request['navigation']['routes']['dense']   # 密集路线点（世界坐标 + GPS 坐标）
    request['sensors']['gps']                   # 当前车辆位置（纬度/经度/高程）
    request['sensors']['imu']                   # 航向（compass）
    request['sensors']['speed']                 # 车速 m/s

输出仍是五个控制量：throttle / brake / steer / reverse / hand_brake。

注意：这是"能让画面动"的最小基线，不是比赛可用的完整算法。
      它没有感知、避障、交互预测、退化处理、能力边界判断。
"""
import math


def _clip(value, lo, hi):
    """把数值限制在 [lo, hi]。控制量越界会在 SDK 的 public_contract 里被拒绝。"""
    return max(lo, min(hi, value))


def _wrap(angle):
    """把角度差归一化到 [-pi, pi]，避免 359° 与 1° 之间算出巨大转向。"""
    while angle > math.pi:
        angle -= 2.0 * math.pi
    while angle < -math.pi:
        angle += 2.0 * math.pi
    return angle


class Agent:
    # ------------------------------------------------------------------
    # reset：每个回合调用一次。SDK 会在这里传入地图、路线、传感器标定、任务。
    # ------------------------------------------------------------------
    def reset(self, request):
        self.dt = float(request['simulation_dt'])          # 0.05 s，即 20 Hz

        # 取"密集路线"而不是 start_end（只有两个端点，没法做精细跟踪）。
        # dense 里每个点都有两套坐标：
        #   world = {x, y, z, yaw}     CARLA 世界坐标，单位米，yaw 单位度(这里读到的是弧度)
        #   gps   = {lat, lon, z}      CARLA 地理坐标，用于和 GNSS 观测对齐
        dense = request['navigation']['routes']['dense']
        self.world = [(float(p['x']), float(p['y'])) for p in dense['world']]
        self.gps = [(float(p['lat']), float(p['lon'])) for p in dense['gps']]

        # --- 可调参数（改这几个数就能改变开车的"风格"）---
        self.target_speed = 7.0     # 目标车速 m/s，约 25 km/h；太小看起来像不动
        self.lookahead = 12         # 前视点个数；密集点间距约 0.6~0.7 m，12 点≈8 m
        self.steer_gain = 1.6       # 转向比例增益；越大转得越急，过大容易画龙

        self.nearest = 0            # 最近路线点索引，调试时可看日志
        self.last_pos = None        # 上一帧 GPS，用于 compass 无效时估算航向

    # ------------------------------------------------------------------
    # 找当前 GPS 最近的路线点索引。
    # 经纬度数值很小，这里直接算平方距离；cos(lat)≈1 可忽略。
    # ------------------------------------------------------------------
    def _nearest_index(self, lat, lon):
        best_i, best_d = 0, float('inf')
        for idx, (la, lo) in enumerate(self.gps):
            d = (lon - lo) ** 2 + (lat - la) ** 2
            if d < best_d:
                best_d, best_i = d, idx
        return best_i

    # ------------------------------------------------------------------
    # 用最近点 i 与 i+1 之间的线段做线性插值，得到更平滑的当前位置估计。
    # 直接用 world[i] 会让位置每 0.7 m 跳一格，转向会抖。
    # ------------------------------------------------------------------
    def _current_world(self, i, lat, lon):
        if i + 1 >= len(self.gps):
            return self.world[i]                      # 终点附近，没有下一点可用
        la0, lo0 = self.gps[i]
        la1, lo1 = self.gps[i + 1]
        sx, sy = lo1 - lo0, la1 - la0                 # 线段在 GPS 空间的增量
        px, py = lon - lo0, lat - la0                 # 当前点相对线段起点
        denom = sx * sx + sy * sy
        if denom < 1e-15:
            return self.world[i]                      # 重合点，退化为最近点
        t = _clip((px * sx + py * sy) / denom, 0.0, 1.0)
        x0, y0 = self.world[i]
        x1, y1 = self.world[i + 1]
        return (x0 + t * (x1 - x0), y0 + t * (y1 - y0))

    # ------------------------------------------------------------------
    # 当前航向。CARLA 坐标系：x 向前、y 向右、z 向上；yaw=0 表示朝 +x。
    # IMU 的 compass 是"相对正北的弧度"，所以世界 yaw ≈ compass - 90°。
    # 如果实测方向相反，试试把这里的减号改成加号。
    # ------------------------------------------------------------------
    def _current_yaw(self, imu, lat, lon):
        data = imu.get('data')
        if imu.get('valid', False) and data is not None and len(data) > 6:
            return float(data[6]) - math.pi / 2.0
        # compass 失效时的兜底：用相邻两帧 GPS 位移估算方向
        if self.last_pos is not None:
            dx = lon - self.last_pos[1]
            dy = lat - self.last_pos[0]
            if dx * dx + dy * dy > 1e-14:
                return math.atan2(dy, dx)
        return 0.0

    # ------------------------------------------------------------------
    # run_step：每 0.05 秒调用一次。必须快速返回，不能阻塞。
    # ------------------------------------------------------------------
    def run_step(self, request):
        gps = request['sensors']['gps']
        imu = request['sensors']['imu']
        speed_sensor = request['sensors']['speed']

        # 车速来自 speed 传感器，单位是 m/s
        speed = 0.0
        if speed_sensor.get('valid', False) and speed_sensor.get('data') is not None:
            speed = float(speed_sensor['data'][0])

        # 定位暂时不可用时（例如 S7 故障注入），保守停车
        if not gps.get('valid', False) or gps.get('data') is None:
            return dict(throttle=0.0, brake=1.0, steer=0.0,
                        reverse=False, hand_brake=False)

        lat, lon = float(gps['data'][0]), float(gps['data'][1])
        self.last_pos = (lat, lon)

        # 1) 找到当前所在路线点
        i = self._nearest_index(lat, lon)
        self.nearest = max(self.nearest, i)

        # 2) 估算当前位置（世界坐标）
        cx, cy = self._current_world(i, lat, lon)

        # 3) 取前视点，计算期望航向
        j = min(i + self.lookahead, len(self.world) - 1)
        tx, ty = self.world[j]
        desired_yaw = math.atan2(ty - cy, tx - cx)

        # 4) 航向误差 → 转向
        current_yaw = self._current_yaw(imu, lat, lon)
        error = _wrap(desired_yaw - current_yaw)
        # 若车辆总是往反方向打方向，把下一行的系数改成 -self.steer_gain
        steer = _clip(self.steer_gain * error, -1.0, 1.0)

        # 5) 简单速度控制：低于目标就给油，高于目标就制动
        if speed < self.target_speed - 0.5:
            throttle, brake = 0.65, 0.0
        elif speed > self.target_speed + 0.5:
            throttle, brake = 0.0, 0.4
        else:
            throttle, brake = 0.2, 0.0

        return dict(throttle=throttle, brake=brake, steer=steer,
                    reverse=False, hand_brake=False)

    # ------------------------------------------------------------------
    # close：回合结束清理状态。这里没有模型资源，只清缓存。
    # ------------------------------------------------------------------
    def close(self):
        self.last_pos = None
