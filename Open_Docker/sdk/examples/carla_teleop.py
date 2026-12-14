# -*- coding: utf-8 -*-
"""游戏式手动驾驶：OpenCV 窗口显示前置相机，WASD/方向键控制车辆。

只在本地实验用，不进提交镜像。连接独立 CARLA server（默认端口 2100），
spawn 一辆车 + 前置相机，键盘实时 apply_control。

按键：
  W / ↑  油门
  S / ↓  刹车（按住可倒车）
  A / ←  左转
  D / →  右转
  Space  手刹
  R      重置到起点
  ESC    退出
"""
import os
import time

import carla
import cv2
import numpy as np

HOST = os.environ.get("CARLA_HOST", "127.0.0.1")
PORT = int(os.environ.get("CARLA_PORT", "2100"))
W, H = 960, 540

client = carla.Client(HOST, PORT)
client.set_timeout(15)
# 不主动切地图：独立 CARLA 默认地图最稳，load_world 有概率触发 server crash。
world = client.get_world()
map_ = world.get_map()

spawn_x = os.environ.get("SPAWN_X", "")
if spawn_x:
    spawn_loc = carla.Location(
        float(spawn_x),
        float(os.environ.get("SPAWN_Y", "98.4")),
        float(os.environ.get("SPAWN_Z", "1.0")))
    wp = map_.get_waypoint(spawn_loc)
    spawn_tf = carla.Transform(carla.Location(wp.transform.location.x,
                                              wp.transform.location.y,
                                              wp.transform.location.z + 1.0),
                               wp.transform.rotation)
else:
    # 用官方给出的合法 spawn point，避免落在墙里。
    spawn_tf = map_.get_spawn_points()[0]
    spawn_tf.location.z += 1.0
print("[teleop] map=%s spawn=%s" % (map_.name, spawn_tf.location), flush=True)

bp_lib = world.get_blueprint_library()
veh_bp = bp_lib.filter("vehicle.ivfc.mkz_final")[0] if bp_lib.filter(
    "vehicle.ivfc.mkz_final") else bp_lib.filter("vehicle.*")[0]
veh_bp.set_attribute("color", "255,255,255")

actor = None
cam = None


def reset():
    global actor, cam
    if cam is not None:
        cam.destroy()
    if actor is not None:
        actor.destroy()
    actor = world.spawn_actor(veh_bp, spawn_tf)
    cam_bp = bp_lib.find("sensor.camera.rgb")
    cam_bp.set_attribute("image_size_x", str(W))
    cam_bp.set_attribute("image_size_y", str(H))
    cam_bp.set_attribute("sensor_tick", "0.05")
    cam = world.spawn_actor(cam_bp,
                            carla.Transform(carla.Location(x=1.5, z=1.6)),
                            attach_to=actor)
    print("[teleop] vehicle=%s camera=%s" % (actor.id, cam.id), flush=True)


reset()
img = {"frame": None}


def on_image(data):
    arr = np.frombuffer(data.raw_data, dtype=np.uint8)
    img["frame"] = arr.reshape((data.height, data.width, 4))[:, :, :3].copy()


cam.listen(on_image)

throttle = 0.0
brake = 0.0
steer = 0.0
hand = False
print("[teleop] WASD/arrows drive, Space handbrake, R reset, ESC quit", flush=True)

while True:
    key = cv2.waitKey(30) & 0xFF
    if key == 27:
        break
    elif key == ord('r'):
        reset()
        cam.listen(on_image)
    throttle = 1.0 if key in (ord('w'), 82) else 0.0   # 82 = up
    brake = 1.0 if key in (ord('s'), 84) else 0.0      # 84 = down
    steer = -0.5 if key in (ord('a'), 81) else (0.5 if key in (ord('d'), 83) else 0.0)
    hand = (key == 32)
    try:
        actor.apply_control(carla.VehicleControl(
            throttle=throttle, brake=brake, steer=steer,
            hand_brake=hand, reverse=False))
    except Exception as exc:
        print("[teleop] control error %s" % exc, flush=True)
        break
    frame = img["frame"]
    if frame is not None:
        vel = actor.get_velocity().length()
        cv2.putText(frame, "TELEOP  speed=%.2f m/s  thr=%.1f brk=%.1f steer=%.1f" %
                    (vel, throttle, brake, steer), (12, 28),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (40, 255, 40), 2, cv2.LINE_AA)
        cv2.putText(frame, "W/S throttle-brake  A/D steer  Space handbrake  R reset  ESC quit",
                    (12, H - 14), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1, cv2.LINE_AA)
        cv2.imshow("IVFC Teleop", frame)

cam.stop()
if actor is not None:
    actor.destroy()
cv2.destroyAllWindows()
