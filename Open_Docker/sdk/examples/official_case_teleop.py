# -*- coding: utf-8 -*-
"""官方 case 游戏式手动驾驶（本地实验，不进提交镜像）。

挂在官方 env 容器的网络命名空间里，连 127.0.0.1:2000，找到 evaluator 的 hero 车，
挂一个前置相机（只挂一次，不销毁，避免 CARLA 流崩溃），键盘实时控制。

W/↑ 油门，S/↓ 刹车，A/← 左转，D/→ 右转，Space 手刹，R 清空控制，ESC 退出。
"""
import json
import math
import os
import time

import carla
import cv2
import numpy as np

HOST = os.environ.get("CARLA_HOST", "127.0.0.1")
PORT = int(os.environ.get("CARLA_PORT", "2000"))
W = int(os.environ.get("TELEOP_W", "640"))
H = int(os.environ.get("TELEOP_H", "360"))
TICK = os.environ.get("TELEOP_TICK", "0.03")

client = carla.Client(HOST, PORT)
client.set_timeout(10)

hero = None
for _ in range(300):
    try:
        world = client.get_world()
        for v in world.get_actors():
            if v.type_id.startswith("vehicle") and v.attributes.get("role_name") == "hero":
                hero = v
                break
        if hero is not None:
            break
    except Exception:
        pass
    time.sleep(0.2)
if hero is None:
    print("[teleop] no hero", flush=True)
    raise SystemExit(1)
print("[teleop] hero=%s map=%s" % (hero.id, world.get_map().name), flush=True)

bp = world.get_blueprint_library().find("sensor.camera.rgb")
bp.set_attribute("image_size_x", str(W))
bp.set_attribute("image_size_y", str(H))
bp.set_attribute("sensor_tick", TICK)
cam = world.spawn_actor(bp, carla.Transform(carla.Location(x=1.5, z=1.6)), attach_to=hero)
print("[teleop] camera=%s" % cam.id, flush=True)

latest = {"img": None}


def on_image(data):
    arr = np.frombuffer(data.raw_data, dtype=np.uint8)
    latest["img"] = arr.reshape((data.height, data.width, 4))[:, :, :3].copy()


cam.listen(on_image)
print("[teleop] WASD/arrows, Space handbrake, R neutral, ESC quit", flush=True)

KEY_MAP = {
    ord('w'): 'fwd', 82: 'fwd', ord('s'): 'brk', 84: 'brk',
    ord('a'): 'left', 81: 'left', ord('d'): 'right', 83: 'right',
    ord(' '): 'hand',
}
REVERSE = False
CASE_OUT = os.environ.get('CASE_OUT', '')
start_tf = carla.Transform(hero.get_transform().location, hero.get_transform().rotation)

# 目标点：从 env 写出的 published_task.json 里读官方 task.destination（不伪造）。
GOAL = None
if CASE_OUT:
    import glob as _glob
    for _p in (_glob.glob(CASE_OUT + '/published_task.json') +
               _glob.glob(CASE_OUT + '/*/evaluation/case/published_task.json')):
        try:
            _d = json.load(open(_p))
            _dst = (_d.get('task') or {}).get('destination') or _d.get('destination') or {}
            if 'x' in _dst and 'y' in _dst:
                GOAL = (float(_dst['x']), float(_dst['y']))
                break
        except Exception:
            pass
# fallback：官方 runtime_route.xml 的最后一个 waypoint 即终点（与 task.destination 一致）。
if GOAL is None and CASE_OUT:
    import glob as _glob
    import xml.etree.ElementTree as _ET
    for _p in (_glob.glob(CASE_OUT + '/evaluation/case/runtime_route.xml') +
               _glob.glob(CASE_OUT + '/*/evaluation/case/runtime_route.xml')):
        try:
            _ps = _ET.parse(_p).getroot().findall('.//position')
            if _ps:
                _a = _ps[-1].attrib
                GOAL = (float(_a['x']), float(_a['y']))
                break
        except Exception:
            pass
print("[teleop] goal=%s" % (GOAL,), flush=True)


def reset_collection():
    """C：重置本条 case 采集并请求编排器重启本条 case。"""
    global REVERSE
    REVERSE = False
    if CASE_OUT:
        import glob
        for d in (glob.glob(CASE_OUT + '/evaluation/case/autopilot') +
                  glob.glob(CASE_OUT + '/*/evaluation/case/autopilot')):
            n = 0
            for f in glob.glob(d + '/raw/*.npz'):
                try:
                    os.remove(f); n += 1
                except Exception:
                    pass
            for name in ('expert.jsonl', 'manifest.json', 'collection_error.txt'):
                p = os.path.join(d, name)
                if os.path.exists(p):
                    try:
                        open(p, 'w').close()
                    except Exception:
                        pass
            print("[teleop] reset removed %d raw frames in %s" % (n, d), flush=True)
        # 写重启标记，编排脚本检测到后重启本条 case（不进入下一条）。
        marker = os.path.join(CASE_OUT, 'RESTART_REQUESTED')
        try:
            open(marker, 'w').write(time.strftime('%Y-%m-%d %H:%M:%S'))
            print("[teleop] RESTART_REQUESTED written", flush=True)
        except Exception as exc:
            print("[teleop] marker failed %s" % exc, flush=True)
    else:
        print("[teleop] reset (no CASE_OUT mount)", flush=True)
    try:
        hero.set_transform(start_tf, True)
    except Exception:
        pass
last_seen = {k: 0.0 for k in ('fwd', 'brk', 'left', 'right', 'hand')}

while True:
    key = cv2.waitKey(1) & 0xFF
    if key in (ord('w'), ord('s'), ord('a'), ord('d'), 82, 84, 81, 83):
        print("[teleop] drive key=%d" % key, flush=True)
    if key == 27:
        break
    if key == ord('t'):
        REVERSE = not REVERSE
        print("[teleop] reverse toggled -> %s" % REVERSE, flush=True)
    if key == ord('c'):
        reset_collection()
    if key == ord('n'):
        if CASE_OUT:
            try:
                open(os.path.join(CASE_OUT, 'SKIP_REQUESTED'), 'w').write(
                    time.strftime('%Y-%m-%d %H:%M:%S'))
                print("[teleop] SKIP_REQUESTED written", flush=True)
            except Exception as exc:
                print("[teleop] skip marker failed %s" % exc, flush=True)
        else:
            print("[teleop] skip (no CASE_OUT mount)", flush=True)
    now = time.monotonic()
    action = KEY_MAP.get(key)
    if action:
        last_seen[action] = now
    # 按键状态保持：按住时 OS 会持续发 key repeat，超过 0.3s 没新事件才松开。
    # 这样油门/转向不会在 1/0 之间逐帧闪烁。
    held = {k: (now - last_seen[k] < 0.30) for k in last_seen}
    if key == ord('r'):
        for k in last_seen:
            last_seen[k] = 0.0
        held = {k: False for k in last_seen}
    throttle = 1.0 if held['fwd'] else 0.0
    brake = 1.0 if held['brk'] else 0.0
    steer = -0.6 if held['left'] else (0.6 if held['right'] else 0.0)
    hand = held['hand']
    # 控制交给 env 侧 remote_agent 经官方链路返回，避免与 evaluator 写竞争。
    if CASE_OUT:
        try:
            _ctrl = dict(throttle=throttle, brake=brake, steer=steer,
                         reverse=REVERSE, hand_brake=hand)
            _tmp = os.path.join(CASE_OUT, 'control.json.tmp')
            with open(_tmp, 'w') as _f:
                json.dump(_ctrl, _f)
            os.replace(_tmp, os.path.join(CASE_OUT, 'control.json'))
        except Exception as exc:
            print("[teleop] control write error %s" % exc, flush=True)
    frame = latest["img"]
    if frame is not None:
        vel = hero.get_velocity().length()
        cv2.putText(frame, "TELEOP %.2f m/s thr=%.1f brk=%.1f steer=%.1f REV=%s [T]rev [C]reset [N]next" %
                    (vel, throttle, brake, steer, REVERSE), (8, 20),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.4, (40, 255, 40), 1, cv2.LINE_AA)
        if GOAL is not None:
            loc = hero.get_location()
            dx, dy = GOAL[0] - loc.x, GOAL[1] - loc.y
            dist = math.hypot(dx, dy)
            heading = math.radians(float(hero.get_transform().rotation.yaw))
            bearing = math.degrees(math.atan2(dy, dx)) - math.degrees(heading)
            bearing = (bearing + 180.0) % 360.0 - 180.0
            side = 'LEFT' if bearing < -10 else ('RIGHT' if bearing > 10 else 'AHEAD')
            cv2.putText(frame, "GOAL %.1f m  bearing %+.0f deg %s" % (dist, bearing, side),
                        (8, 42), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (255, 220, 60), 1, cv2.LINE_AA)
        cv2.imshow("IVFC Teleop", frame)
    time.sleep(0.005)

try:
    hero.apply_control(carla.VehicleControl(throttle=0.0, brake=0.5))
except Exception:
    pass
cam.stop()
cv2.destroyAllWindows()
