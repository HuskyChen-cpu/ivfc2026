# -*- coding: utf-8 -*-
"""采集专用 sidecar：在 env 容器网络命名空间里读取 CARLA 锥桶 actor，
原子写入 /output/pdm_cones.json 供 agent 内的 PDM-Lite 后端读取。

不修改官方 env 镜像/评分代码；只在本地 wrapper 以 IVFC_PDM_BRIDGE=1 打开。
最终提交镜像不含本文件。
"""
import json
import os
import time

import carla

OUT = os.environ.get("PDM_CONE_OUT", "/output/pdm_cones.json")
HOST = os.environ.get("CARLA_HOST", "127.0.0.1")
PORT = int(os.environ.get("CARLA_PORT", "2000"))

last_cones = []
last_ego = None


def cone_like(actor):
    tid = str(actor.type_id)
    return ("cone" in tid or "barrier" in tid or
            tid.startswith("static.prop.construction"))


def write_atomic(payload):
    tmp = OUT + ".tmp"
    with open(tmp, "w") as f:
        json.dump(payload, f)
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp, OUT)


# 延迟启动：CARLA + evaluator 启动期间不额外占用 server 连接。
time.sleep(float(os.environ.get("PDM_BRIDGE_START_DELAY", "30")))
print("[bridge] started host=%s port=%d out=%s" % (HOST, PORT, OUT), flush=True)
client = None
err_count = 0
while True:
    try:
        # 复用 client；只有失败时才重建。每 0.1s 新建客户端会打爆 CARLA server。
        if client is None:
            client = carla.Client(HOST, PORT)
            client.set_timeout(8)
        world = client.get_world()
        actors = list(world.get_actors())
        cones = []
        for a in actors:
            if not cone_like(a):
                continue
            loc = a.get_location()
            cones.append([round(float(loc.x), 4), round(float(loc.y), 4)])
        if cones:
            last_cones = cones
        ego = None
        for v in actors:
            if v.type_id.startswith("vehicle") and v.attributes.get("role_name") == "hero":
                loc = v.get_location()
                ego = [round(float(loc.x), 4), round(float(loc.y), 4)]
                break
        if ego is not None:
            last_ego = ego
        write_atomic({
            "ts": time.time(),
            "cones": last_cones,
            "ego": last_ego,
            "actors": len(actors),
            # 缓存里有锥桶就不算 stale（actor 列表在 episode 切换瞬间可能为空）
            "stale": not bool(last_cones),
        })
    except Exception as exc:
        client = None  # 连接坏了，下一轮重建
        try:
            write_atomic({"ts": time.time(), "cones": last_cones,
                          "ego": last_ego, "actors": 0, "stale": True,
                          "error": str(exc)[:200]})
        except Exception:
            pass
        err_count += 1
        if err_count % 20 == 1:
            print("[bridge] error x%d: %s" % (err_count, exc), flush=True)
    time.sleep(1.0)
