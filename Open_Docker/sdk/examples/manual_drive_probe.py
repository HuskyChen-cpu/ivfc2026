# -*- coding: utf-8 -*-
"""采集诊断：从 env 网络命名空间手动控制 hero 车，验证车辆能否加速。

只在本地实验用，不进提交镜像。通过 --network container:<env> 挂进 env，
直接 127.0.0.1:2000 连 CARLA，对 hero apply_control(throttle=1.0)，
逐秒打印速度。与 evaluator 的控制会竞争，因此以高频写入。
"""
import os
import time

import carla

HOST = os.environ.get("CARLA_HOST", "127.0.0.1")
PORT = int(os.environ.get("CARLA_PORT", "2000"))
DURATION = float(os.environ.get("PROBE_DURATION", "12"))
RATE = float(os.environ.get("PROBE_RATE", "50"))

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
    print("[probe] no hero found", flush=True)
    raise SystemExit(1)

print("[probe] hero=%s start speed=%.3f" % (hero.id, hero.get_velocity().length()), flush=True)
t0 = time.monotonic()
last_log = 0
while time.monotonic() - t0 < DURATION:
    try:
        hero.apply_control(carla.VehicleControl(throttle=1.0, steer=0.0, brake=0.0,
                                                hand_brake=False, reverse=False))
    except Exception as exc:
        print("[probe] apply error %s" % exc, flush=True)
        break
    elapsed = time.monotonic() - t0
    if elapsed - last_log >= 1.0:
        last_log = elapsed
        print("[probe] t=%.1f speed=%.3f m/s" %
              (elapsed, hero.get_velocity().length()), flush=True)
    time.sleep(1.0 / RATE)

try:
    hero.apply_control(carla.VehicleControl(throttle=0.0, brake=1.0))
except Exception:
    pass
print("[probe] done final speed=%.3f" % hero.get_velocity().length(), flush=True)
