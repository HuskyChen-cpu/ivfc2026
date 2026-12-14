#!/usr/bin/env python3
"""Minimal PCLA -> IVFC/CARLA 0.9.16 S5 pilot adapter.

This is deliberately a *pilot* harness, not the official evaluator:
  * loads a native PCLA sensor agent (default tfv4_lav_0, TransfuserV4-LAV)
  * spawns the IVFC hero vehicle (vehicle.ivfc.mkz_final)
  * rebuilds the S5-0001 construction zone from the official manifest geometry
  * feeds PCLA its own native sensor rig (front RGB + LiDAR + IMU/GPS/speed)
  * records expert.jsonl + front JPEGs + summary.json/video frames

It does NOT claim bit-exact IVFC fixed-rig replay.  The PCLA sensor rig differs
from the competition rig; provenance is written into adapter_manifest.json.

Usage:
  python pcla_s5_pilot.py --agent tfv4_lav_0 --case-dir .../cases/S5-0001 \
      --out .../runs/S5-0001_pcla_... --host 127.0.0.1 --port 2000
"""
from __future__ import annotations

import argparse
import json
import math
import os
import shutil
import sys
import time
import traceback
from pathlib import Path

import numpy as np

# CARLA Python API is supplied by the pilot host (remote: /home/root1/carla_py).
import carla

PCLA_ROOT = Path(__file__).resolve().parent
if str(PCLA_ROOT) not in sys.path:
    sys.path.insert(0, str(PCLA_ROOT))
from PCLA import PCLA  # noqa: E402


def load_route(case_dir: Path):
    variants = json.loads((case_dir / "route_variants.json").read_text())
    dense = variants["routes"]["dense"]["world"]
    manifest = json.loads((case_dir / "manifest.json").read_text())
    return manifest, dense


def cumulative_arc(points):
    xs = np.array([p["x"] for p in points], dtype=np.float64)
    ys = np.array([p["y"] for p in points], dtype=np.float64)
    d = np.hypot(np.diff(xs), np.diff(ys))
    arc = np.concatenate([[0.0], np.cumsum(d)])
    return arc


def write_pcla_route(points, path: Path, town: str, route_id: str):
    """Convert competition route-variants world points to PCLA/leaderboard XML."""
    lines = ['<?xml version="1.0" encoding="UTF-8"?>',
             f'<route id="{route_id}" town="{town}">']
    for p in points:
        lines.append('  <waypoint pitch="0.0" roll="0.0" x="%.6f" y="%.6f" z="%.6f" yaw="%.6f"/>'
                     % (float(p["x"]), float(p["y"]), float(p["z"]), float(p.get("yaw", 0.0))))
    lines.append('</route>')
    path.write_text("\n".join(lines) + "\n")


def right_vector(yaw_deg):
    yaw = math.radians(yaw_deg)
    return np.array([math.sin(yaw), -math.cos(yaw)], dtype=np.float64)


def spawn_construction(world, dense, arc, manifest):
    """Rebuild the official S5 construction geometry as static CARLA props.

    Uses the manifest's physical_guidance_geometry, which gives lateral offsets
    in metres from the nominal route centreline.  This is a geometry replay, not
    the official scenario_runner layout, so the summary labels it as such.
    """
    bp = world.get_blueprint_library()
    cone_bp = bp.find("static.prop.constructioncone")
    warn_bp = bp.find("static.prop.warningconstruction")
    geom = manifest["physical_guidance_geometry"]
    start, end = float(geom["work_start_s"]), float(geom["work_end_s"])
    barrier_lat = float(geom["barrier_lateral_m"])
    outer_lat = float(geom["closed_outer_lateral_m"])
    spacing = float(manifest.get("problem_parameters", {}).get("cone_spacing", 2.0))
    actors = []
    idxs = [i for i, a in enumerate(arc) if start <= a <= end]
    if not idxs:
        return actors
    # Keep every `spacing` metres along the centreline.
    chosen = []
    last = -1e9
    for i in idxs:
        if arc[i] - last >= spacing:
            chosen.append(i)
            last = arc[i]
    for i in chosen:
        p = dense[i]
        r = right_vector(float(p.get("yaw", 0.0)))
        for lat in (barrier_lat, outer_lat):
            loc = carla.Location(x=float(p["x"]) + r[0] * lat,
                                 y=float(p["y"]) + r[1] * lat,
                                 z=float(p["z"]) + 0.03)
            tf = carla.Transform(loc, carla.Rotation(yaw=float(p.get("yaw", 0.0))))
            a = world.try_spawn_actor(cone_bp, tf)
            if a is not None:
                actors.append(a)
    # Warning boards at both ends of the closed line.
    for i in (chosen[0], chosen[-1]):
        p = dense[i]
        r = right_vector(float(p.get("yaw", 0.0)))
        loc = carla.Location(x=float(p["x"]) + r[0] * barrier_lat,
                             y=float(p["y"]) + r[1] * barrier_lat,
                             z=float(p["z"]) + 0.05)
        a = world.try_spawn_actor(warn_bp, carla.Transform(loc, carla.Rotation(yaw=float(p.get("yaw", 0.0)))))
        if a is not None:
            actors.append(a)
    return actors


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--agent", default="tfv4_lav_0")
    ap.add_argument("--case-dir", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--host", default="127.0.0.1")
    ap.add_argument("--port", type=int, default=2000)
    ap.add_argument("--town", default="Town03")
    ap.add_argument("--timeout", type=float, default=180.0, help="sim seconds")
    ap.add_argument("--wall-timeout", type=float, default=600.0, help="wall seconds")
    ap.add_argument("--review-width", type=int, default=1280)
    ap.add_argument("--review-height", type=int, default=720)
    ap.add_argument("--review-fov", type=float, default=90.0)
    ap.add_argument("--save-every", type=int, default=1)
    ap.add_argument("--no-construction", action="store_true")
    ap.add_argument("--warmup-steps", type=int, default=40,
                    help="apply a gentle throttle before handing over to PCLA")
    args = ap.parse_args()

    case_dir = Path(args.case_dir).resolve()
    out = Path(args.out).resolve()
    if out.exists():
        raise SystemExit(f"output dir already exists: {out}")
    (out / "review_frames" / "S5-0001" / "cameras" / "front").mkdir(parents=True)
    (out / "logs").mkdir()

    manifest, dense = load_route(case_dir)
    arc = cumulative_arc(dense)
    case_id = manifest.get("case_id", "S5-0001")
    route_id = str(manifest.get("route_id", "75000001"))
    route_xml = out / "route_pcla.xml"
    write_pcla_route(dense, route_xml, args.town, route_id)
    shutil.copy2(case_dir / "manifest.json", out / "official_manifest.json")
    shutil.copy2(case_dir / "route_variants.json", out / "official_route_variants.json")
    shutil.copy2(case_dir / "route.xml", out / "official_route.xml")

    adapter = {
        "case_id": case_id,
        "agent": args.agent,
        "purpose": "S5 construction-zone pilot with native PCLA sensor rig",
        "carla_version": "0.9.16",
        "town": args.town,
        "host": args.host, "port": args.port,
        "vehicle": "vehicle.ivfc.mkz_final",
        "pcla_root": str(PCLA_ROOT),
        "route": str(route_xml),
        "construction_geometry": manifest.get("physical_guidance_geometry"),
        "problem_parameters": manifest.get("problem_parameters"),
        "note": "PCLA native sensors (1024x512 front + LiDAR + IMU/GPS/speed), "
                "not bit-exact IVFC fixed-rig-v1; construction props rebuilt from "
                "official S5-0001 manifest geometry.",
        "command": " ".join(sys.argv),
        "started_unix": time.time(),
    }
    (out / "adapter_manifest.json").write_text(json.dumps(adapter, indent=2, ensure_ascii=False) + "\n")

    client = carla.Client(args.host, args.port)
    client.set_timeout(60.0)
    world = client.get_world()
    if world.get_map().name.rsplit("/", 1)[-1] != args.town:
        print(f"[pilot] loading {args.town} ...", flush=True)
        world = client.load_world(args.town)
        time.sleep(2.0)
    world = client.get_world()

    weather = manifest.get("weather") or {}
    if weather:
        try:
            world.set_weather(carla.WeatherParameters(
                cloudiness=weather.get("cloudiness", 0.0),
                precipitation=weather.get("precipitation", 0.0),
                precipitation_deposits=weather.get("precipitation_deposits", 0.0),
                wind_intensity=weather.get("wind_intensity", 0.0),
                sun_azimuth_angle=weather.get("sun_azimuth_angle", 0.0),
                sun_altitude_angle=weather.get("sun_altitude_angle", 70.0),
                fog_density=weather.get("fog_density", 0.0),
                fog_distance=weather.get("fog_distance", 1000.0),
                fog_falloff=weather.get("fog_falloff", 0.2),
                wetness=weather.get("wetness", 0.0)))
        except Exception as exc:
            print(f"[pilot] set_weather failed: {exc}", flush=True)

    settings = world.get_settings()
    old_settings = dict(synchronous_mode=settings.synchronous_mode,
                        fixed_delta_seconds=settings.fixed_delta_seconds,
                        no_rendering_mode=settings.no_rendering_mode)
    tm = client.get_trafficmanager(8000)
    tm.set_synchronous_mode(True)
    settings.synchronous_mode = True
    settings.fixed_delta_seconds = 0.05
    settings.no_rendering_mode = False
    world.apply_settings(settings)

    ego_start_s = float(manifest.get("ego_start_s", 17.713589862109643))
    start_idx = int(np.argmin(np.abs(arc - ego_start_s)))
    p = dense[start_idx]
    spawn_tf = carla.Transform(
        carla.Location(x=float(p["x"]), y=float(p["y"]), z=float(p["z"]) + 0.35),
        carla.Rotation(yaw=float(p.get("yaw", 0.0))))
    bp_lib = world.get_blueprint_library()
    veh_bp = bp_lib.find("vehicle.ivfc.mkz_final")
    veh_bp.set_attribute("role_name", "hero")
    vehicle = world.try_spawn_actor(veh_bp, spawn_tf)
    if vehicle is None:
        # Occupancy fallback: try nearby route points.
        for di in range(1, 40):
            q = dense[min(len(dense) - 1, start_idx + di)]
            tf = carla.Transform(carla.Location(x=float(q["x"]), y=float(q["y"]), z=float(q["z"]) + 0.35),
                                 carla.Rotation(yaw=float(q.get("yaw", 0.0))))
            vehicle = world.try_spawn_actor(veh_bp, tf)
            if vehicle is not None:
                spawn_tf = tf
                start_idx = start_idx + di
                break
    if vehicle is None:
        raise RuntimeError("could not spawn vehicle near S5 route start")
    print(f"[pilot] vehicle={vehicle.id} spawn_idx={start_idx} arc={arc[start_idx]:.1f}m", flush=True)

    props = [] if args.no_construction else spawn_construction(world, dense, arc, manifest)
    print(f"[pilot] construction props={len(props)}", flush=True)

    # Independent review camera (not used by the PCLA agent).
    review_dir = out / "review_frames" / case_id / "cameras" / "front"
    review_bp = bp_lib.find("sensor.camera.rgb")
    review_bp.set_attribute("image_size_x", str(args.review_width))
    review_bp.set_attribute("image_size_y", str(args.review_height))
    review_bp.set_attribute("fov", str(args.review_fov))
    review_bp.set_attribute("sensor_tick", "0.05")
    review_cam = world.spawn_actor(review_bp, carla.Transform(carla.Location(x=1.5, z=1.6)), attach_to=vehicle)
    frames_written = [0]

    def on_review(image):
        if frames_written[0] % max(1, args.save_every) != 0:
            frames_written[0] += 1
            return
        try:
            import cv2
            arr = np.frombuffer(image.raw_data, np.uint8).reshape(image.height, image.width, 4)[:, :, :3]
            cv2.imwrite(str(review_dir / f"{image.frame:06d}.jpg"), arr, [cv2.IMWRITE_JPEG_QUALITY, 88])
        except Exception as exc:
            print(f"[pilot] review camera write failed: {exc}", flush=True)
        frames_written[0] += 1

    review_cam.listen(on_review)

    collision = {"hit": False, "other": None, "time": None}
    col_bp = bp_lib.find("sensor.other.collision")
    col_sensor = world.spawn_actor(col_bp, carla.Transform(), attach_to=vehicle)

    def on_collision(event):
        collision["hit"] = True
        try:
            collision["other"] = event.other_actor.type_id
        except Exception:
            collision["other"] = "unknown"
        collision["time"] = world.get_snapshot().timestamp.elapsed_seconds

    col_sensor.listen(on_collision)
    world.tick()

    expert_path = out / "expert.jsonl"
    expert = expert_path.open("w", encoding="utf-8")
    result = {"case_id": case_id, "agent": args.agent, "status": "running",
              "reason": "", "frames": 0, "sim_end": 0.0, "arc_end": 0.0,
              "work_start_s": float(manifest["physical_guidance_geometry"]["work_start_s"]),
              "work_end_s": float(manifest["physical_guidance_geometry"]["work_end_s"]),
              "goal_s": float(manifest.get("goal_s", arc[-1])),
              "collision": False, "construction_props": len(props)}
    last_arc = arc[start_idx]
    last_progress_wall = time.time()
    still_since = None
    last_sim = -1.0
    wall0 = time.time()
    sim0 = None

    pcla = None
    try:
        print(f"[pilot] loading PCLA agent {args.agent} ...", flush=True)
        pcla = PCLA(args.agent, vehicle, str(route_xml), client)
        print("[pilot] PCLA agent loaded; driving", flush=True)
        step = 0
        while True:
            if collision["hit"]:
                result.update(status="collision", reason="collision")
                break
            ai = getattr(pcla, 'agent_instance', None)
            if step == 0:
                action = pcla.get_action()
            else:
                # PCLA's SensorInterface queues pseudo-sensors (speed) at 20 Hz;
                # when model inference is slower than the sim tick the speed queue
                # can lag.  Feed the live forward speed explicitly so the policy
                # does not see a stale "stopped" state and brake forever.
                from leaderboard_codes.timer import GameTime
                _snap = world.get_snapshot()
                GameTime.on_carla_tick(_snap.timestamp)
                _data = ai.sensor_interface.get_data()
                # Inference is slower than the 20 Hz sensor stream.  PCLA's
                # SensorInterface keeps every queued message; drain the backlog
                # and keep only the newest sample per sensor, otherwise the
                # policy reacts to several-second-old camera/LiDAR frames.
                _q = ai.sensor_interface._new_data_buffers
                while not _q.empty():
                    _tag, _ts, _val = _q.get_nowait()
                    _data[_tag] = (_ts, _val)
                _v = vehicle.get_velocity()
                _tr = vehicle.get_transform()
                _yaw = math.radians(_tr.rotation.yaw)
                _fwd = _v.x * math.cos(_yaw) + _v.y * math.sin(_yaw)
                _key = _data.get('speed')
                _frame = _key[0] if isinstance(_key, tuple) else _snap.frame
                _data['speed'] = (_frame, {'speed': float(max(0.0, _fwd))})
                action = ai.run_step(_data, timestamp=float(GameTime.get_time()), vehicle=vehicle)
            if step < args.warmup_steps:
                action = carla.VehicleControl(throttle=1.0, steer=0.0, brake=0.0)
            if step == 0 and ai is not None and hasattr(ai, 'ukf') and getattr(ai, '_route_planner', None) is not None:
                # CARLA 0.9.16 GNSS includes a map georeference offset; PCLA's
                # RoutePlanner assumes mean=(0,0). Calibrate the mean from the
                # vehicle's true map geolocation so GPS and route share the same
                # metric frame. This is an adapter-level fix, not a model change.
                _loc = vehicle.get_location()
                _sc = ai._route_planner.scale
                # ai.ukf.x was initialized from the raw GNSS with PCLA's default
                # mean=(0,0).  Use that sample and the true map position to solve
                # for the CARLA 0.9.16 georeference mean, so GNSS and the route
                # XML share one metric frame.
                _gps0 = np.array(ai.ukf.x[:2], dtype=np.float64)
                _actual0 = np.array([_loc.x, _loc.y], dtype=np.float64)
                _delta = _gps0 - _actual0
                _mean = np.array([-_delta[1] / float(_sc[0]),
                                  _delta[0] / float(_sc[1])], dtype=np.float64)
                ai._route_planner.mean = _mean
                ai._gps_calibrated = True
                ai._route_planner.set_route(ai._global_plan, True)
                _tr = vehicle.get_transform()
                ai.ukf.x = np.array([_loc.x, _loc.y, math.radians(_tr.rotation.yaw),
                                     float(vehicle.get_velocity().length())])
                ai.filter_initialized = True
                ai.state_log.clear(); ai.state_log.append(ai.ukf.x)
                print("[pilot] gps mean calibrated", _mean.tolist(), "route_n",
                      len(ai._route_planner.route), flush=True)
            vehicle.apply_control(action)
            world.tick()
            snap = world.get_snapshot()
            sim = float(snap.timestamp.elapsed_seconds)
            if sim0 is None:
                sim0 = sim
            tr = vehicle.get_transform()
            vel = vehicle.get_velocity()
            speed = math.sqrt(vel.x * vel.x + vel.y * vel.y + vel.z * vel.z)
            loc = tr.location
            d = np.hypot(np.array([q["x"] for q in dense]) - loc.x,
                         np.array([q["y"] for q in dense]) - loc.y)
            ni = int(np.argmin(d))
            cur_arc = float(arc[ni])
            if cur_arc > last_arc + 0.5:
                last_arc = cur_arc
                last_progress_wall = time.time()
            throttle = float(getattr(action, "throttle", 0.0))
            brake = float(getattr(action, "brake", 0.0))
            if speed < 0.15 and throttle > 0.20 and brake < 0.10:
                if still_since is None:
                    still_since = sim
            else:
                still_since = None
            row = {
                "frame_id": step,
                "carla_frame": int(snap.frame),
                "simulation_time": round(sim, 4),
                "timestamp": round(time.time(), 4),
                "ego": {"x": round(loc.x, 4), "y": round(loc.y, 4), "z": round(loc.z, 4),
                        "yaw": round(tr.rotation.yaw, 3), "speed": round(speed, 4)},
                "control": {"steer": round(float(action.steer), 5),
                            "throttle": round(throttle, 5),
                            "brake": round(brake, 5),
                            "reverse": bool(getattr(action, "reverse", False)),
                            "hand_brake": bool(getattr(action, "hand_brake", False))},
                "route_arc": round(cur_arc, 3),
                "route_index": ni,
                "dt": 0.05,
                "agent": args.agent,
                "sensor_mode": "pcla_native",
            }
            expert.write(json.dumps(row, ensure_ascii=False) + "\n")
            expert.flush()
            result.update(frames=step + 1, sim_end=round(sim, 2), arc_end=round(cur_arc, 2), collision=collision["hit"])
            if step % 20 == 0:
                print(f"[pilot] step={step} t={sim:.1f}s arc={cur_arc:.1f}m speed={speed:.2f} "
                      f"steer={action.steer:+.2f} thr={throttle:.2f} brake={brake:.2f}", flush=True)
            if sim - (sim0 if sim0 is not None else sim) >= args.timeout:
                result.update(status="timeout", reason="sim_timeout")
                break
            if time.time() - wall0 >= args.wall_timeout:
                result.update(status="timeout", reason="wall_timeout")
                break
            if still_since is not None and sim - still_since >= 30.0:
                result.update(status="stuck", reason="stuck_speed")
                break
            if time.time() - last_progress_wall >= 60.0 and sim > 5.0:
                result.update(status="stuck", reason="no_progress")
                break
            if cur_arc >= float(manifest.get("goal_s", arc[-1])) - 5.0:
                result.update(status="passed", reason="goal_reached")
                break
            step += 1
    except Exception as exc:
        result.update(status="error", reason=f"{type(exc).__name__}: {exc}")
        traceback.print_exc()
    finally:
        expert.close()
        try:
            if pcla is not None:
                pcla.cleanup()
        except Exception:
            traceback.print_exc()
        try:
            review_cam.stop(); review_cam.destroy()
        except Exception:
            pass
        try:
            col_sensor.stop(); col_sensor.destroy()
        except Exception:
            pass
        for a in props:
            try:
                a.destroy()
            except Exception:
                pass
        try:
            settings = world.get_settings()
            settings.synchronous_mode = old_settings["synchronous_mode"]
            settings.fixed_delta_seconds = old_settings["fixed_delta_seconds"]
            settings.no_rendering_mode = old_settings["no_rendering_mode"]
            world.apply_settings(settings)
            tm.set_synchronous_mode(False)
        except Exception:
            traceback.print_exc()

    work_end = result["work_end_s"]
    if result["status"] == "passed":
        result["construction_passed"] = result["arc_end"] >= work_end + 5.0
    else:
        result["construction_passed"] = result["arc_end"] >= work_end + 5.0
    result["max_arc"] = round(max(result["arc_end"], float(arc[start_idx])), 2)
    result["review_frames"] = int(frames_written[0])
    result["elapsed_wall_s"] = round(time.time() - wall0, 1)
    result["vehicle"] = "vehicle.ivfc.mkz_final"
    result["sensor_mode"] = "pcla_native_not_bit_exact_ivfc_fixed_rig"
    (out / "summary.json").write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n")
    # Copy expert into review frame dir for the existing video compositor.
    try:
        shutil.copy2(expert_path, out / "review_frames" / case_id / "expert.jsonl")
    except Exception:
        pass
    print("[pilot] SUMMARY " + json.dumps(result, ensure_ascii=False), flush=True)
    return 0 if result["status"] in ("passed", "stuck", "timeout", "collision") else 1


if __name__ == "__main__":
    raise SystemExit(main())
