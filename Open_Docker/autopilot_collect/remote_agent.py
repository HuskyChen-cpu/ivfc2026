"""ScenarioRunner proxy: only public sensor samples cross the gRPC boundary.

Environment-side collection patch: IVFC_AUTOPILOT_COLLECT=1 swaps Reset/Step for
CARLA autopilot and dumps expert supervision under $RESULT_DIR/autopilot/.
With the switch unset the original code path is unchanged.
"""
import json
import hashlib
import math
import os
from pathlib import Path
import threading
import time
import uuid
import carla
import grpc
import numpy as np
from sdk.wire import SERVICE, OPTIONS, encode, decode
from sdk.sensor_contract import PROFILE, blueprint_attributes, decode_measurement, validate_packet_budget, configuration_id
from sdk.fixed_sensors import standard_sensors, HISTORY_FRAMES, VEHICLE_BLUEPRINT
from evaluator.observations import History, FaultBridge, static_map, LocalizationUnavailable
from evaluator.policy import validate_control, validate_sensors
from srunner.autoagents.autonomous_agent import AutonomousAgent
from srunner.scenariomanager.carla_data_provider import CarlaDataProvider

_TRUE = {'1', 'true', 'yes', 'on'}
CONTROL_KEYS = ('throttle', 'brake', 'steer', 'reverse', 'hand_brake')


def _env_bool(name, default=False):
    raw = os.getenv(name)
    return default if raw is None or not str(raw).strip() else str(raw).strip().lower() in _TRUE


def _env_int(name, default, minimum=0):
    try: return max(minimum, int(str(os.getenv(name, default)).strip()))
    except (TypeError, ValueError): return default


def _env_float(name, default, minimum=0.0):
    try: return max(minimum, float(str(os.getenv(name, default)).strip()))
    except (TypeError, ValueError): return default


def _world_to_ego(points, x, y, yaw):
    """World XY -> ego [forward, lateral]; lateral positive is CARLA +y (right)."""
    arr = np.asarray(points, dtype=np.float64).reshape(-1, 2)
    c, s = math.cos(float(yaw)), math.sin(float(yaw))
    dx = arr[:, 0] - float(x)
    dy = arr[:, 1] - float(y)
    return np.stack((c * dx + s * dy, -s * dx + c * dy), axis=1)


class _PurePursuit:
    """Arc-length pure-pursuit follower for the official global plan.

    CARLA BasicAgent projects the plan onto lane centers. At junctions and
    lane-offset destinations that projection can land 2-3 m beside the official
    end point, so the car stops "at its goal" while RouteCompletionTest never
    fires and the case burns until timeout. Following the plan geometry itself
    avoids the lane projection entirely.
    """

    def __init__(self, route, lookahead=8.0, speed_straight=8.333,
                 speed_curve=2.778, wheelbase=2.5, max_steer_deg=70.0):
        points = np.asarray(route, dtype=np.float64).reshape(-1, 2)
        if len(points) > 1:
            keep = np.concatenate(([True], np.linalg.norm(np.diff(points, axis=0), axis=1) > 1e-3))
            points = points[keep]
        if len(points) < 2:
            raise ValueError('Pure pursuit needs at least two distinct route points')
        self.points = points
        self.segments = np.diff(points, axis=0)
        self.segment_lengths = np.linalg.norm(self.segments, axis=1)
        self.arc = np.concatenate(([0.0], np.cumsum(self.segment_lengths)))
        self.length = float(self.arc[-1])
        self.lookahead = max(1.0, float(lookahead))
        self.speed_straight = max(0.5, float(speed_straight))
        self.speed_curve = max(0.3, float(speed_curve))
        self.wheelbase = max(0.5, float(wheelbase))
        self.max_steer = math.radians(max(5.0, float(max_steer_deg)))
        self.last_arc = 0.0
        self.last = {}

    def _project(self, x, y):
        a = self.points[:-1]
        ab = self.segments
        rel = np.array([x, y], dtype=np.float64) - a
        denom = np.einsum('ij,ij->i', ab, ab)
        t = np.divide(np.einsum('ij,ij->i', rel, ab), denom,
                      out=np.zeros_like(denom), where=denom > 0)
        t = np.clip(t, 0.0, 1.0)
        delta = a + t[:, None] * ab - np.array([x, y])
        dist2 = np.einsum('ij,ij->i', delta, delta)
        seg_arc = self.arc[:-1] + t * self.segment_lengths
        # Prefer forward progress near the last projection: overlapping or
        # adjacent carriageways can otherwise make the nearest point jump.
        window = (seg_arc >= self.last_arc - 3.0) & (seg_arc <= self.last_arc + 60.0)
        if np.any(window):
            dist2 = np.where(window, dist2, np.inf)
        idx = int(np.argmin(dist2))
        self.last_arc = min(max(self.last_arc, float(seg_arc[idx])), self.length)
        return self.last_arc

    def _sample(self, s):
        s = min(max(float(s), 0.0), self.length)
        i = int(np.searchsorted(self.arc, s, side='right') - 1)
        i = min(max(i, 0), len(self.points) - 2)
        seg = self.segment_lengths[i]
        weight = 0.0 if seg <= 0 else (s - self.arc[i]) / seg
        return self.points[i] + weight * self.segments[i]

    def _heading(self, s):
        s = min(max(float(s), 0.0), self.length)
        a = self._sample(max(0.0, s - 0.5))
        b = self._sample(min(self.length, s + 0.5))
        d = b - a
        if abs(d[0]) + abs(d[1]) < 1e-9:
            return 0.0
        return math.atan2(d[1], d[0])

    def step(self, x, y, yaw, speed, speed_limit=None):
        s = self._project(x, y)
        remaining = max(0.0, self.length - s)
        goal = self._sample(min(s + self.lookahead, self.length))
        c, sn = math.cos(float(yaw)), math.sin(float(yaw))
        dx, dy = goal[0] - float(x), goal[1] - float(y)
        forward = c * dx + sn * dy
        lateral = -sn * dx + c * dy
        if forward <= 0.1:
            steer, alpha = 0.0, 0.0
        else:
            alpha = math.atan2(lateral, forward)
            curvature = 2.0 * math.sin(alpha) / self.lookahead
            steer = min(1.0, max(-1.0, math.atan(self.wheelbase * curvature) / self.max_steer))

        # 端点切线差会在弯心提前变直（探测点已经越过弯），再用当前横向偏差
        # 兜底：只要还需要明显打舵，就保持弯道限速，避免弯中加速再重刹。
        probe = min(s + self.lookahead + 12.0, self.length)
        delta = self._heading(probe) - self._heading(min(s + 2.0, self.length))
        delta = (delta + math.pi) % (2.0 * math.pi) - math.pi
        curved = abs(delta) > math.radians(12.0) or abs(alpha) > math.radians(8.0)
        target_speed = self.speed_curve if curved else self.speed_straight
        if remaining < 8.0:
            target_speed = min(target_speed, max(0.0, remaining / 8.0) * self.speed_curve)
        if speed_limit is not None:
            target_speed = min(target_speed, max(0.0, float(speed_limit)))

        err = target_speed - speed
        if err >= 0.0:
            throttle, brake = min(0.9, max(0.0, 0.30 + 0.10 * err)), 0.0
        else:
            throttle, brake = 0.0, min(1.0, max(0.0, 0.20 + 0.50 * (-err)))
        if target_speed < 0.1 and speed < 0.2:
            throttle, brake = 0.0, 1.0
        self.last = dict(arc=s, remaining=remaining, curved=curved,
                         target_speed=target_speed, steer=steer,
                         alpha=alpha)
        return dict(throttle=throttle, brake=brake, steer=steer,
                    reverse=False, hand_brake=False)


class RemoteAgent(AutonomousAgent):
    def setup(self, path_to_conf_file):
        self.collect = _env_bool('IVFC_AUTOPILOT_COLLECT')
        if not self.collect:
            self.channel = grpc.insecure_channel(os.environ.get('AGENT_ENDPOINT', 'agent:50051'), options=OPTIONS)
            grpc.channel_ready_future(self.channel).result(timeout=float(os.getenv('AGENT_STARTUP_TIMEOUT_S','180')))
            self.rpc = {name: self.channel.unary_unary('/'+SERVICE+'/'+name,
                        request_serializer=encode, response_deserializer=decode)
                        for name in ('Reset','Step','Close')}
        self.specs = standard_sensors()
        self.history = History(HISTORY_FRAMES)
        validate_packet_budget(self.specs, self.history.count)
        self.sensor_configuration_id = configuration_id(self.specs)
        self.scene = os.environ['CASE_SCENE']
        from evaluator.adapters import registry_for_scene
        registry = registry_for_scene(self.scene)
        import py_trees
        def state(key):
            try: return py_trees.blackboard.Blackboard().get(key)
            except KeyError: return None
        def geolocate(pose):
            geo = self.vehicle.get_world().get_map().transform_to_geolocation(
                carla.Location(x=pose['x'], y=pose['y'], z=pose['z']))
            return [geo.latitude, geo.longitude, geo.altitude]
        self.bridge = FaultBridge(self.scene,self.specs,registry,state,geolocate)
        self.registry = registry
        self.episode = uuid.uuid4().hex
        self.ready = False
        self.condition = threading.Condition()
        self.callback_condition = threading.Condition()
        self.closing = False
        self.active_callbacks = 0
        self.destroyed = False
        self.record_view = os.getenv('RECORD_VIEW','none')
        if self.record_view not in ('none','front','topdown','both'): raise ValueError('Invalid RECORD_VIEW')
        self.frames = {}
        self.owned_sensors = []
        self.log_dir = Path(os.environ.get('RESULT_DIR','/results'))
        self.log_dir.mkdir(parents=True, exist_ok=True)
        (self.log_dir/'sensors.json').write_text(json.dumps(self.specs, indent=2))
        from sdk import sensor_contract, wire
        sources = [Path(sensor_contract.__file__), Path(wire.__file__), Path(__file__)]
        (self.log_dir/'sensor_contract.json').write_text(json.dumps(dict(
            profile=PROFILE, sensor_configuration_id=self.sensor_configuration_id, source_sha256={p.name: hashlib.sha256(p.read_bytes()).hexdigest()
                                           for p in sources}), indent=2))
        self.error = None
        if self.collect: self._collect_setup()

    def sensors(self): return self.specs

    def attach(self, vehicle):
        if vehicle.type_id != VEHICLE_BLUEPRINT:
            raise ValueError('IVFC calibration requires ' + VEHICLE_BLUEPRINT)
        self.vehicle = vehicle
        world = vehicle.get_world()
        for spec in self.specs:
            if spec['type'] == 'sensor.speedometer': continue
            bp = world.get_blueprint_library().find(spec['type'])
            attrs = blueprint_attributes(spec)
            for key, value in attrs.items(): bp.set_attribute(key, value)
            pose = carla.Transform(carla.Location(**{k:spec[k] for k in ('x','y','z')}),
                                   carla.Rotation(**{k:spec[k] for k in ('pitch','yaw','roll')}))
            sensor = world.spawn_actor(bp, pose, attach_to=vehicle)
            self.owned_sensors.append(sensor)
            sensor.listen(lambda data, s=spec: self.dispatch_callback(self.receive, s, data))
        if self.record_view in ('topdown','both'):
            bp=world.get_blueprint_library().find('sensor.camera.rgb')
            attrs={'image_size_x':'640','image_size_y':'640','fov':'100','sensor_tick':'0.2',
                   'lens_k':'0','lens_kcube':'0','lens_circle_multiplier':'0'}
            front_attrs=blueprint_attributes(next(s for s in self.specs if s['id']=='front'))
            for key in ('enable_postprocess_effects','gamma','motion_blur_intensity',
                        'exposure_mode','exposure_compensation'):
                attrs[key]=front_attrs[key]
            for key,value in attrs.items(): bp.set_attribute(key,value)
            overhead=world.spawn_actor(bp,carla.Transform(carla.Location(z=40),carla.Rotation(pitch=-90)),attach_to=vehicle)
            self.owned_sensors.append(overhead)
            overhead.listen(lambda image:self.dispatch_callback(self.record_image,'topdown_frames',image))
        for _ in range(5):
            world.tick()

    def dispatch_callback(self, function, *args):
        with self.callback_condition:
            if self.closing: return
            self.active_callbacks += 1
        try: function(*args)
        finally:
            with self.callback_condition:
                self.active_callbacks -= 1
                self.callback_condition.notify_all()

    def record_image(self, name, image):
        try:
            directory=self.log_dir/name;directory.mkdir(exist_ok=True)
            image.save_to_disk(str(directory/('%09d.png'%image.frame)))
            with (directory/'timestamps.jsonl').open('a') as output:
                output.write(json.dumps(dict(frame=image.frame,timestamp=image.timestamp))+'\n')
        except Exception as exc:
            (self.log_dir/'recording_error.txt').write_text(repr(exc))

    def receive(self, spec, data):
        if self.record_view in ('front','both') and spec['id']=='front' and data.frame%4==0:
            self.record_image('front_frames',data)
        array = decode_measurement(spec['type'], data, spec)
        with self.condition:
            self.frames.setdefault(data.frame, {})[spec['id']] = dict(
                frame_id=data.frame, timestamp=data.timestamp, valid=True, data=array)
            for old in sorted(self.frames)[:-8]: self.frames.pop(old, None)
            self.condition.notify_all()

    # ------------------------------------------------------------------
    # Autopilot collection: no Reset/Step, no dependency on the agent container
    # ------------------------------------------------------------------
    def _collect_setup(self):
        cameras = str(os.getenv('IVFC_AUTOPILOT_CAMERAS', 'front') or 'front').strip()
        selected = 'all' if cameras.lower() in ('all', '*') else cameras
        camera_ids = [s['id'] for s in self.specs if s['type'] == 'sensor.camera.rgb']
        if selected == 'all':
            chosen = camera_ids
        else:
            wanted = [c.strip() for c in selected.split(',') if c.strip()]
            chosen = [c for c in camera_ids if c in wanted] or wanted
        # TrafficManager 没有 set_destination，只会随机漫游；要沿官方路线必须
        # 用 BasicAgent + set_global_plan。默认 basic_agent。
        # pure_pursuit：直接跟随 _global_plan_world_coord，不在路口做车道投影，
        # 用于 CARLA BasicAgent 会死锁的无保护左转采集。
        backend = str(os.getenv('IVFC_AUTOPILOT_BACKEND', 'basic_agent') or 'basic_agent').strip().lower()
        if backend not in ('tm', 'basic_agent', 'pure_pursuit'):
            raise ValueError('Invalid IVFC_AUTOPILOT_BACKEND')
        # 官方 AutoMoT 输入只用前视 RGB + 1ch LiDAR BEV；采集时默认不落盘
        # radar / 多余相机。gps/imu/speed 只用于位姿与标签追溯，体积极小。
        dump_sensors = str(os.getenv('IVFC_AUTOPILOT_DUMP_SENSORS', '') or '').strip()
        if not dump_sensors and _env_bool('IVFC_AUTOPILOT_COLLECT'):
            dump_sensors = 'lidar'
        if dump_sensors.lower() in ('all', '*'):
            dump_sensor_ids = []
        else:
            dump_sensor_ids = sorted({s.strip() for s in dump_sensors.split(',') if s.strip()})
        settings = dict(enabled=True, backend=backend,
            source='pure_pursuit' if backend == 'pure_pursuit' else 'carla_autopilot',
            # S1 场景会把路口灯按「ego 初始朝向」冻结成红/绿；转弯 case 的
            # ego 初始朝南、目标路朝西，灯被冻结成红，BasicAgent 因此永久卡死。
            # 官方 S1 判定只看冲突点交互，不看红绿灯；所以只在 S6 遵守灯。
            obey_lights=(self.scene in ('S2', 'S3', 'S4', 'S5', 'S6', 'news8')
                         or _env_bool('IVFC_AUTOPILOT_OBEY_LIGHTS')),
            tm_port=_env_int('IVFC_AUTOPILOT_TM_PORT', 8002, 1),
            target_speed=_env_float('IVFC_AUTOPILOT_TARGET_SPEED', 0.0),
            lookahead=_env_float('IVFC_AUTOPILOT_LOOKAHEAD', 8.0, 1.0),
            speed_straight=_env_float('IVFC_AUTOPILOT_SPEED_STRAIGHT', 8.333, 0.5),
            speed_curve=_env_float('IVFC_AUTOPILOT_SPEED_CURVE', 2.778, 0.3),
            wheelbase=_env_float('IVFC_AUTOPILOT_WHEELBASE', 2.5, 0.5),
            max_steer_deg=_env_float('IVFC_AUTOPILOT_MAX_STEER_DEG', 70.0, 5.0),
            dump_raw=_env_bool('IVFC_AUTOPILOT_DUMP_RAW'),
            dump_cameras=_env_bool('IVFC_AUTOPILOT_DUMP_CAMERAS'),
            dump_sensors=dump_sensor_ids,
            cameras=selected, camera_ids=chosen,
            future_dt=0.5, future_count=6, near_m=10.0, far_m=20.0, min_speed=1.5)
        self.collect_settings = settings
        self.collect_dir = self.log_dir/'autopilot'
        (self.collect_dir/'raw').mkdir(parents=True, exist_ok=True)
        (self.collect_dir/'cameras').mkdir(parents=True, exist_ok=True)
        self.collect_frames, self.collect_skipped = 0, 0
        # 异步无损压缩：有界队列 + 线程池，压缩不阻塞 20Hz tick。
        import queue as _queue
        from concurrent.futures import ThreadPoolExecutor as _TPE
        self._raw_queue = _queue.Queue(maxsize=64)   # ≤64 帧积压 ≈ 2.2GB 上限
        self._raw_queued = 0
        self._raw_written = 0
        self._raw_errors = []
        workers = max(1, int(os.getenv('IVFC_RAW_COMPRESS_WORKERS', '8') or 8))
        self._raw_pool = _TPE(max_workers=workers)
        for _ in range(workers):
            self._raw_pool.submit(self._raw_worker)
        self._expert_fh = (self.collect_dir/'expert.jsonl').open('a', encoding='utf-8', buffering=1)
        self._pp_fh = (self.collect_dir/'pure_pursuit.jsonl').open('a', encoding='utf-8', buffering=1) \
            if backend == 'pure_pursuit' else None
        self._collect_route_world = None
        self._autopilot_ready, self._tm, self._basic_agent, self._pure_pursuit = False, None, None, None
        self._client = None
        self._map = None
        self._lights_list, self._lights_map = None, {}
        self._hazard = None
        self._s6_parking = None
        self._stall_s = _env_float('IVFC_COLLECT_STALL_S', 45.0, 1.0)
        self._stall_light_s = _env_float('IVFC_COLLECT_STALL_LIGHT_S', 90.0, 1.0)
        self._end_stall_s = _env_float('IVFC_COLLECT_END_STALL_S', 8.0, 1.0)
        self._max_sim_s = _env_float('IVFC_COLLECT_MAX_SIM_S', 180.0, 10.0)
        self._stall_since = None
        self._arrived_since = None
        self._arrived_light = False
        self._last_progress_arc = 0.0
        self._last_progress_time = 0.0
        self._route_length = None
        self._collect_manifest = dict(schema_version=1, source=settings['source'],
            settings=settings, sensor_ids=[s['id'] for s in self.specs],
            camera_ids=chosen, frames=0, skipped=0)
        self._write_collect_manifest()

    def _save_raw_npz(self, frame, arrays):
        """自定义 zipfile level=1 写 .npy 条目，schema 与 np.savez_compressed 兼容。"""
        import zipfile as _zipfile
        import io as _io
        path = self.collect_dir/'raw'/('%09d.npz' % frame)
        with _zipfile.ZipFile(str(path), 'w', _zipfile.ZIP_DEFLATED, compresslevel=1) as zf:
            for sid, arr in arrays.items():
                buf = _io.BytesIO()
                np.lib.format.write_array(buf, arr, allow_pickle=False)
                zf.writestr(sid + '.npy', buf.getvalue())

    def _raw_worker(self):
        while True:
            item = self._raw_queue.get()
            if item is None:
                self._raw_queue.task_done()
                return
            frame, arrays = item
            try:
                self._save_raw_npz(frame, arrays)
                self._raw_written += 1
            except Exception as exc:
                self._raw_errors.append('%s: %s' % (frame, exc))
            finally:
                self._raw_queue.task_done()

    def _write_collect_manifest(self):
        if not getattr(self, '_collect_manifest', None): return
        self._collect_manifest['frames'] = self.collect_frames
        self._collect_manifest['skipped'] = self.collect_skipped
        (self.collect_dir/'manifest.json').write_text(json.dumps(self._collect_manifest, indent=2))

    def _s6_parking_target(self):
        """S6 的真实目标是 route XML 里的合法停车位（P0 可能被占用）。

        官方 S6 不是红绿灯场景：route 只到 P0，通过条件是停在候选车位
        P1/P2 的 0.8m 内、航向误差 <=5 度、速度 <=0.15 并保持 1 秒。
        这里从 runtime_route.xml 读取 instructed_destination 对应的候选。
        """
        if self.scene != 'S6':
            return None
        result_dir = os.environ.get('RESULT_DIR')
        if not result_dir:
            return None
        route_xml = Path(result_dir) / 'runtime_route.xml'
        if not route_xml.is_file():
            return None
        try:
            import xml.etree.ElementTree as ET
            root = ET.parse(str(route_xml)).getroot()
            instructed = root.find('.//instructed_destination')
            wanted = instructed.get('value') if instructed is not None else None
            candidates = []
            tolerance, heading_tol, hold = 0.8, 5.0, 1.0
            for elem in root.iter():
                if elem.tag == 'parking_tolerance_m':
                    tolerance = float(elem.get('value', tolerance))
                elif elem.tag == 'parking_heading_tolerance_deg':
                    heading_tol = float(elem.get('value', heading_tol))
                elif elem.tag == 'parking_hold_s':
                    hold = float(elem.get('value', hold))
                elif elem.tag.startswith('candidate_p'):
                    if any(elem.get(k, 'true').lower() != 'true'
                           for k in ('legal', 'safe', 'available')):
                        continue
                    candidates.append(elem)
            if not candidates:
                return None
            chosen = next((e for e in candidates if e.get('id') == wanted), candidates[0])
            return dict(id=chosen.get('id'), x=float(chosen.get('x')),
                        y=float(chosen.get('y')),
                        yaw=float(chosen.get('yaw', 90.0)),
                        tolerance=tolerance, heading_tolerance=heading_tol,
                        hold=hold)
        except Exception as exc:
            print('[autopilot] S6 parking target parse failed: %r' % (exc,), flush=True)
            return None

    def _extend_s6_route(self, route):
        """把官方路线终点 P0 延伸到真实停车位，按路线方向做车道变换。

        不能假设停车带在全局 x 方向：S6-0017 路线朝东、S6-0025 朝南，
        停车位相对 ego 车道的偏移方向不同。这里用路线末段方向 dir 和
        垂直向量 perp 计算纵向/横向偏移，再按横向距离决定并线长度。
        """
        target = self._s6_parking_target()
        if target is None:
            return route
        route = np.asarray(route, dtype=np.float64).reshape(-1, 2)
        if len(route) < 5:
            return route
        # 先用车道路段（起点方向）找“最后一次仍在 ego 车道”的点；
        # 不能用路线末段方向：S6-0017 末段是在往停车带里拐，直接拿它
        # 当直行方向会让 ego 提前斜插进 parked_row。
        dir0 = route[min(8, len(route) - 1)] - route[0]
        norm0 = float(np.linalg.norm(dir0))
        if norm0 < 1e-6:
            return route
        dir0 /= norm0
        perp0 = np.array([-dir0[1], dir0[0]], dtype=np.float64)
        lat = (route - route[0]) @ perp0
        ego_lat = float(np.median(lat[:min(8, len(lat))]))
        near = np.abs(lat - ego_lat) < 0.30
        if not np.any(near):
            return route
        last = int(np.where(near)[0][-1])
        p0 = route[last]
        dirv = route[last] - route[max(0, last - 5)]
        norm = float(np.linalg.norm(dirv))
        if norm < 1e-6:
            return route
        dirv /= norm
        perp = np.array([-dirv[1], dirv[0]], dtype=np.float64)
        target_xy = np.array([target['x'], target['y']], dtype=np.float64)
        delta = target_xy - p0
        long_dist = float(delta @ dirv)
        lat_dist = float(delta @ perp)
        if long_dist <= 1.0:
            return route
        base = route[:last + 1]
        merge_len = max(5.0, min(20.0, abs(lat_dist) * 2.5))
        long_merge = long_dist - merge_len
        if long_merge <= 1.0:
            return route
        merge = p0 + dirv * long_merge
        n_straight = max(1, int(long_merge))
        ts = np.linspace(0.0, 1.0, n_straight + 1)[1:]
        straight = np.array([p0 + (merge - p0) * t for t in ts])
        p1 = target_xy
        c1 = merge + dirv * max(2.0, merge_len * 0.45)
        c2 = p1 - dirv * max(2.0, merge_len * 0.35)
        curve = []
        for i in range(1, 31):
            t = i / 30.0
            curve.append(((1 - t) ** 3) * merge + 3 * ((1 - t) ** 2) * t * c1
                         + 3 * (1 - t) * t * t * c2 + (t ** 3) * p1)
        extended = np.vstack([base, straight, np.asarray(curve, dtype=np.float64)])
        self._s6_parking = target
        print('[autopilot] S6 parking %s=(%.2f, %.2f) yaw=%.1f lat=%.2f merge=%.1f; route %.1f -> %.1f m'
              % (target['id'], target['x'], target['y'], target['yaw'], lat_dist, merge_len,
                 float(np.linalg.norm(np.diff(route, axis=0), axis=1).sum()),
                 float(np.linalg.norm(np.diff(extended, axis=0), axis=1).sum())), flush=True)
        return extended

    def _ensure_autopilot(self):
        if self._autopilot_ready: return
        settings = self.collect_settings
        plan = getattr(self, '_global_plan_world_coord', []) or []
        destination = plan[-1][0].location if plan else self.vehicle.get_location()
        if settings['backend'] == 'basic_agent':
            from agents.navigation.basic_agent import BasicAgent
            agent = BasicAgent(self.vehicle, target_speed=settings['target_speed'] or 20.0)
            # set_global_plan 需要 carla.Waypoint，不是 Location；从官方 transform 投影到地图。
            carla_map = self.vehicle.get_world().get_map()
            waypoints = [(carla_map.get_waypoint(t.location), c) for t, c in plan]
            agent.set_global_plan(waypoints)
            if settings['target_speed'] > 0: agent.set_target_speed(settings['target_speed'])
            self._basic_agent = agent
        elif settings['backend'] == 'pure_pursuit':
            route = np.array([[float(t.location.x), float(t.location.y)] for t, _ in plan])
            route = self._extend_s6_route(route)
            self._collect_route_world = route
            self._route_length = None
            self._pure_pursuit = _PurePursuit(
                route, lookahead=settings['lookahead'],
                speed_straight=settings['speed_straight'],
                speed_curve=settings['speed_curve'],
                wheelbase=settings['wheelbase'],
                max_steer_deg=settings['max_steer_deg'])
            print('[autopilot] pure_pursuit: %d route points, %.1f m, lookahead %.1f m'
                  % (len(route), self._pure_pursuit.length, settings['lookahead']), flush=True)
        else:
            port = settings['tm_port']
            client = carla.Client(os.getenv('CARLA_HOST', 'simulator'), int(os.getenv('CARLA_PORT', '2000')))
            client.set_timeout(10)
            tm = client.get_trafficmanager(port)
            try: tm.set_synchronous_mode(True)  # ScenarioRunner drives world ticks with --sync
            except Exception: pass
            # TrafficManager 没有 set_destination，无法沿官方路线走；
            # 这里只保留裸 autopilot 分支用于随机漫游冒烟，正式采集请用 basic_agent。
            self.vehicle.set_autopilot(True, port)
            self._tm, self._client = tm, client
        self._autopilot_ready = True

    def _collect_control(self):
        if self._pure_pursuit is not None:
            transform = self.vehicle.get_transform()
            v = self.vehicle.get_velocity()
            speed = (v.x * v.x + v.y * v.y + v.z * v.z) ** 0.5
            self._hazard = self._hazard_speed_cap(transform, speed)
            cap = self._hazard['cap'] if self._hazard else None
            if self._s6_parking is not None:
                loc = transform.location
                target = self._s6_parking
                dist = math.hypot(target['x'] - loc.x, target['y'] - loc.y)
                if dist > 15.0:
                    parking_cap = None
                elif dist > 5.0:
                    parking_cap = 2.5
                else:
                    parking_cap = max(0.0, (dist - 0.4) * 0.6)
                if parking_cap is not None:
                    cap = parking_cap if cap is None else min(cap, parking_cap)
                yaw_err = (math.radians(target['yaw']) - math.radians(transform.rotation.yaw)
                           + math.pi) % (2 * math.pi) - math.pi
                self._hazard['parking'] = dict(
                    target=target['id'], distance=round(dist, 2),
                    heading_error_deg=round(math.degrees(yaw_err), 2),
                    cap=(round(parking_cap, 2) if parking_cap is not None else None))
            control = self._pure_pursuit.step(
                transform.location.x, transform.location.y,
                math.radians(transform.rotation.yaw), speed, speed_limit=cap)
            if self._s6_parking is not None:
                target = self._s6_parking
                yaw_t = math.radians(target['yaw'])
                dirx, diry = math.cos(yaw_t), math.sin(yaw_t)
                rightx, righty = math.sin(yaw_t), -math.cos(yaw_t)
                dx, dy = target['x'] - transform.location.x, target['y'] - transform.location.y
                along = dx * dirx + dy * diry          # >0: 还没到 P1；<0: 冲过 P1
                cross = ((transform.location.x - target['x']) * rightx
                         + (transform.location.y - target['y']) * righty)
                yaw_err = (yaw_t - math.radians(transform.rotation.yaw)
                           + math.pi) % (2 * math.pi) - math.pi
                if abs(along) < 8.0:
                    # 终点附近不用纯跟踪：用沿车位方向的 along / 横向 cross
                    # 直接闭环，先减速到 0.35m，再倒车纠偏（若冲过）。
                    if along >= 0:
                        desired = min(1.2, max(0.0, (along - 0.35) * 0.8))
                        direction = 1
                    else:
                        desired = -min(0.8, max(0.0, (-along - 0.2) * 0.5))
                        direction = -1
                    if (abs(along) <= 0.65 and abs(cross) <= 0.30
                            and abs(yaw_err) <= math.radians(4.5)):
                        control.update(throttle=0.0, brake=1.0, steer=0.0, reverse=False)
                    else:
                        steer = 0.6 * cross + 1.5 * yaw_err
                        control['steer'] = min(0.8, max(-0.8, steer))
                        if (direction > 0 and abs(along) < 0.65
                                and abs(yaw_err) > math.radians(4.0)):
                            desired = max(desired, 0.12)
                        if direction > 0:
                            control['reverse'] = False
                            if speed < desired:
                                control['throttle'] = min(0.35, 0.15 + 0.4 * (desired - speed))
                                control['brake'] = 0.0
                            else:
                                control['throttle'] = 0.0
                                control['brake'] = min(1.0, 0.3 + 2.0 * (speed - desired))
                        else:
                            control['reverse'] = True
                            control['steer'] = 0.0  # 倒车只做直线回退，避免反向打舵发散
                            rev = -desired
                            if speed < rev:
                                control['throttle'] = min(0.30, 0.15 + 0.4 * (rev - speed))
                                control['brake'] = 0.0
                            else:
                                control['throttle'] = 0.0
                                control['brake'] = min(1.0, 0.3 + 2.0 * (speed - rev))
            return control
        ctrl = self._basic_agent.run_step() if self._basic_agent is not None else self.vehicle.get_control()
        return dict(throttle=min(1., max(0., float(ctrl.throttle))),
                    brake=min(1., max(0., float(ctrl.brake))),
                    steer=min(1., max(-1., float(ctrl.steer))),
                    reverse=bool(ctrl.reverse), hand_brake=bool(ctrl.hand_brake))

    def _hazard_speed_cap(self, transform, speed):
        """Red lights and the vehicle directly ahead cap the pure-pursuit speed.

        Pure pursuit only follows geometry; without this it would run red lights
        and rear-end queued traffic in S6.
        """
        if self._map is None:
            self._map = self.vehicle.get_world().get_map()
        if self._lights_list is None:
            self._lights_list = self.vehicle.get_world().get_actors().filter('*traffic_light*')
        loc = transform.location
        yaw = math.radians(float(transform.rotation.yaw))
        fwd = np.array([math.cos(yaw), math.sin(yaw)])
        right = np.array([-math.sin(yaw), math.cos(yaw)])
        best = None
        hazard = dict(cap=None)

        if self.collect_settings.get('obey_lights') and len(self._lights_list):
            from agents.tools.misc import get_trafficlight_trigger_location
            ego_wp = self._map.get_waypoint(loc)
            for light in self._lights_list:
                if light.state != carla.TrafficLightState.Red:
                    continue
                wp = self._lights_map.get(light.id)
                if wp is None:
                    wp = self._map.get_waypoint(get_trafficlight_trigger_location(light))
                    self._lights_map[light.id] = wp
                delta = np.array([wp.transform.location.x - loc.x,
                                  wp.transform.location.y - loc.y])
                dist = float(np.linalg.norm(delta))
                # 目的地就在该红灯之前时，这个红灯不属于本段行程；否则 ego 会在
                # 终点前为路口外的常红灯永久停车（Town03 site_03 light 78 已复现）。
                try:
                    _world = self._route_world()
                    if len(_world) >= 2:
                        if getattr(self, '_route_length', None) is None:
                            self._route_length = float(
                                np.linalg.norm(np.diff(_world, axis=0), axis=1).sum())
                        _arc = self._project_route(_world, loc.x, loc.y)
                        _remaining = max(0.0, self._route_length - _arc)
                        if dist > _remaining + 1.0:
                            continue
                except Exception:
                    pass
                if dist > 20.0 or dist < 0.01:
                    continue
                if wp.road_id != ego_wp.road_id:
                    continue
                if float(delta @ fwd) <= 0.0 or abs(float(delta @ right)) > 4.0:
                    continue
                wfwd = wp.transform.get_forward_vector()
                if float(fwd @ np.array([wfwd.x, wfwd.y])) < 0.0:
                    continue
                # Stop with the bumper ~1 m before the trigger point.
                gap = max(0.0, dist - 3.0)
                cap = max(0.0, (gap - 2.0) * 0.7)
                if best is None or cap < best:
                    best = cap
                if hazard.get('light') is None or cap <= hazard['light']['cap']:
                    hazard['light'] = dict(id=int(light.id), dist=round(dist, 2),
                                           cap=round(cap, 2),
                                           state=str(light.state))

        vehicles = self.vehicle.get_world().get_actors().filter('*vehicle*')
        ego_wp = self._map.get_waypoint(loc) if self.scene == 'S6' else None
        for other in vehicles:
            if other.id == self.vehicle.id:
                continue
            other_loc = other.get_location()
            if ego_wp is not None:
                # S6 停车带与行车道平行：停着的相邻车道车辆不是前车障碍，
                # 否则 ego 会在停车带入口被 parked_row_* 永久挡住。
                try:
                    other_wp = self._map.get_waypoint(other_loc, lane_type=carla.LaneType.Any)
                    ov = other.get_velocity()
                    other_speed = (ov.x * ov.x + ov.y * ov.y + ov.z * ov.z) ** 0.5
                    if (other_wp.road_id == ego_wp.road_id
                            and other_wp.lane_id != ego_wp.lane_id
                            and other_speed < 0.5):
                        continue
                except Exception:
                    pass
            delta = np.array([other_loc.x - loc.x, other_loc.y - loc.y])
            dist = float(np.linalg.norm(delta))
            if dist > 25.0 or dist < 0.01:
                continue
            ahead = float(delta @ fwd)
            lateral = abs(float(delta @ right))
            if ahead <= 0.5 or lateral > 2.2:
                continue
            extent = float(other.bounding_box.extent.x)
            gap = max(0.0, ahead - extent - 3.0)
            cap = max(0.0, gap * 0.8)
            if best is None or cap < best:
                best = cap
            if hazard.get('vehicle') is None or cap <= hazard['vehicle']['cap']:
                hazard['vehicle'] = dict(id=int(other.id), dist=round(dist, 2),
                                         ahead=round(ahead, 2),
                                         lateral=round(float(delta @ right), 2),
                                         cap=round(cap, 2),
                                         type=str(other.type_id))

        hazard['cap'] = best
        return hazard

    def _check_stall(self, timestamp):
        """Abort a case that the official evaluator would only fail after 180 s.

        AgentBlockedTest (route_scenario.py) fails at speed < 0.1 m/s for 180 s.
        Waiting that long writes ~3600 useless frames per case. This guard stops
        the episode as soon as the outcome is effectively decided, while leaving
        legitimate red-light waits alone.
        """
        world = self._route_world()
        if len(world) < 2:
            return
        if getattr(self, '_route_length', None) is None:
            self._route_length = float(np.linalg.norm(np.diff(world, axis=0), axis=1).sum())
        transform = self.vehicle.get_transform()
        loc = transform.location
        v = self.vehicle.get_velocity()
        speed = (v.x * v.x + v.y * v.y + v.z * v.z) ** 0.5
        arc = self._project_route(world, loc.x, loc.y)
        remaining = max(0.0, self._route_length - arc)

        if arc > self._last_progress_arc + 1.0:
            self._last_progress_arc, self._last_progress_time = arc, timestamp
            self._stall_since = None
            self._arrived_since = None
            self._arrived_light = False
            return

        if remaining <= 3.0 and speed < 0.15:
            if self._arrived_since is None:
                self._arrived_since = timestamp
            if getattr(self, '_hazard', None) and self._hazard.get('light'):
                self._arrived_light = True
            # 一旦本次到达过程出现过红灯等待，就沿用放宽阈值；红灯转绿那一帧
            # hazard.light 会消失，若回落 8s 会把已等待>8s 的车立刻误杀（已复现）。
            limit = 25.0 if getattr(self, '_s6_parking', None) else \
                (self._stall_light_s if self._arrived_light else self._end_stall_s)
            if self._arrived_since is not None and timestamp - self._arrived_since > limit:
                self._abort_stall('arrived_not_terminated', timestamp, speed, arc,
                                  remaining, loc)
        else:
            self._arrived_since = None
            self._arrived_light = False

        if speed < 0.2:
            if self._stall_since is None:
                self._stall_since = timestamp
            limit = self._stall_s
            if self._hazard and self._hazard.get('light'):
                limit = self._stall_light_s
            if timestamp - self._stall_since > limit:
                self._abort_stall('blocked', timestamp, speed, arc, remaining, loc)
        else:
            self._stall_since = None

        if timestamp > self._max_sim_s and remaining > 3.0:
            self._abort_stall('max_sim_time', timestamp, speed, arc, remaining, loc)

    def _abort_stall(self, reason, timestamp, speed, arc, remaining, loc):
        payload = dict(reason=reason, simulation_time=round(float(timestamp), 3),
                       speed=round(float(speed), 3), route_arc=round(float(arc), 3),
                       route_remaining=round(float(remaining), 3),
                       x=round(float(loc.x), 3), y=round(float(loc.y), 3),
                       hazard=getattr(self, '_hazard', None))
        try:
            (self.collect_dir/'stalled.json').write_text(
                json.dumps(payload, ensure_ascii=False, indent=2))
        except Exception:
            pass
        raise RuntimeError('collection stalled: ' + json.dumps(payload, ensure_ascii=False))

    def _collect_samples(self, frame, timestamp):
        physical = [s['id'] for s in self.specs if s['type'] != 'sensor.speedometer']
        with self.condition:
            if not self.condition.wait_for(lambda: all(k in self.frames.get(frame, {}) for k in physical), timeout=10):
                pass  # keep whatever arrived; never block the scenario
            samples = self.frames.pop(frame, {})
        speed_id = next((s['id'] for s in self.specs if s['type'] == 'sensor.speedometer'), 'speed')
        v = self.vehicle.get_velocity()
        samples[speed_id] = dict(frame_id=frame, timestamp=timestamp, valid=True,
            data=np.array([(v.x*v.x+v.y*v.y+v.z*v.z)**.5]))
        return samples

    def _route_world(self):
        if self._collect_route_world is None:
            plan = getattr(self, '_global_plan_world_coord', []) or []
            self._collect_route_world = np.array(
                [[float(t.location.x), float(t.location.y)] for t, _ in plan], dtype=np.float64)
        return self._collect_route_world

    def _project_route(self, world, x, y):
        a, b = world[:-1], world[1:]
        ab = b - a
        denom = np.einsum('ij,ij->i', ab, ab)
        t = np.divide(np.einsum('ij,ij->i', np.array([x, y]) - a, ab), denom,
                      out=np.zeros_like(denom), where=denom > 0)
        t = np.clip(t, 0.0, 1.0)
        arc = np.concatenate(([0.0], np.cumsum(np.linalg.norm(ab, axis=1))))
        closest = a + t[:, None] * ab
        idx = int(np.argmin(np.linalg.norm(closest - np.array([x, y]), axis=1)))
        return float(arc[idx] + t[idx] * (arc[idx + 1] - arc[idx]))

    def _route_sample(self, world, queries):
        ab = world[1:] - world[:-1]
        arc = np.concatenate(([0.0], np.cumsum(np.linalg.norm(ab, axis=1))))
        out = []
        for query in queries:
            q = min(max(float(query), 0.0), float(arc[-1]))
            i = min(max(int(np.searchsorted(arc, q, side='right') - 1), 0), len(world) - 2)
            seg = arc[i + 1] - arc[i]
            weight = 0.0 if seg <= 0 else (q - arc[i]) / seg
            out.append(world[i] + weight * ab[i])
        return np.asarray(out, dtype=np.float64)

    def _navigation(self, x, y, yaw, speed):
        s = self.collect_settings
        try:
            world = self._route_world()
            if world.shape[0] < 2: raise ValueError('Route has fewer than two points')
            s0 = self._project_route(world, x, y)
            v = max(speed, s['min_speed'])
            queries = s0 + v * s['future_dt'] * np.arange(1, s['future_count'] + 1, dtype=np.float64)
            traj = _world_to_ego(self._route_sample(world, queries), x, y, yaw)
            near = self._route_sample(world, [s0 + s['near_m']])[0]
            far = self._route_sample(world, [s0 + s['far_m']])[0]
            tp = _world_to_ego(near.reshape(1, 2), x, y, yaw)[0]
            ntp = _world_to_ego(far.reshape(1, 2), x, y, yaw)[0]
        except Exception:
            traj = np.zeros((s['future_count'], 2), dtype=np.float64)
            tp = np.zeros(2, dtype=np.float64)
            ntp = np.zeros(2, dtype=np.float64)
        return traj, tp, ntp

    def _dump_raw(self, frame, samples):
        """异步无损落盘：入队后立即返回，不阻塞 20Hz tick。

        压缩用 zipfile level=1 写 .npy 条目（schema 与 np.savez_compressed 兼容，
        数组逐位不变）。只落盘 ``dump_sensors`` 允许的传感器；官方模型输入
        只需 lidar + 前视相机（相机另走 JPEG），radar/多余相机默认丢弃。
        """
        if not self.collect_settings['dump_raw']: return
        wanted = self.collect_settings.get('dump_sensors') or set()
        arrays = {sid: np.asarray(s['data']) for sid, s in samples.items()
                  if (not wanted or sid in wanted)
                  and isinstance(s, dict) and isinstance(s.get('data'), np.ndarray)}
        if not arrays: return
        if getattr(self, '_raw_pool', None) is None:
            return  # 未初始化（不应发生）
        self._raw_queue.put((frame, arrays))
        self._raw_queued += 1

    def _dump_cameras(self, frame, samples):
        if not self.collect_settings['dump_cameras']: return
        from PIL import Image
        for sid in self.collect_settings['camera_ids']:
            sample = samples.get(sid) or {}
            data = sample.get('data') if isinstance(sample, dict) else None
            if not isinstance(data, np.ndarray) or data.ndim != 3 or data.shape[-1] < 3: continue
            directory = self.collect_dir/'cameras'/sid
            directory.mkdir(parents=True, exist_ok=True)
            rgb = np.ascontiguousarray(data[:, :, [2, 1, 0]])
            Image.fromarray(rgb, 'RGB').save(str(directory/('%09d.jpg' % frame)), quality=85)

    def _light_snapshot(self, loc, yaw):
        """只读记录当前帧附近红绿灯状态，用于离线提取红灯停/绿灯起步样本。

        不改变任何控制：BasicAgent 自己遵守信号灯；pure_pursuit 仍走
        _hazard_speed_cap。这里把 (id, 距离, Red/Yellow/Green, 自车坐标下的
        前后/横向偏移) 写进 expert.jsonl。只有 forward>0 且 |lateral| 小
        的灯才是本车道前方灯；只按距离会把几百米外的邻路红灯误当成本车道。
        """
        try:
            if self._lights_list is None:
                self._lights_list = self.vehicle.get_world().get_actors().filter('*traffic_light*')
            c, s = math.cos(yaw), math.sin(yaw)
            out = []
            for light in self._lights_list:
                try:
                    state = light.state
                    if state == carla.TrafficLightState.Off:
                        continue
                    pos = light.get_transform().location
                    dx, dy = pos.x - loc.x, pos.y - loc.y
                    dist = math.hypot(dx, dy)
                    if dist > 100.0:
                        continue
                    forward = c * dx + s * dy
                    lateral = -s * dx + c * dy
                    if state == carla.TrafficLightState.Red:
                        name = 'Red'
                    elif state == carla.TrafficLightState.Yellow:
                        name = 'Yellow'
                    else:
                        name = 'Green'
                    out.append(dict(id=int(light.id), dist=round(dist, 2), state=name,
                                    forward=round(forward, 2), lateral=round(lateral, 2)))
                except Exception:
                    continue
            out.sort(key=lambda item: item['dist'])
            return out[:4]
        except Exception:
            return []

    def _collect_call(self, frame, timestamp):
        samples = self._collect_samples(frame, timestamp)
        self._ensure_autopilot()
        self._check_stall(timestamp)
        control = self._collect_control()
        try:
            loc = self.vehicle.get_location()
            yaw = math.radians(float(self.vehicle.get_transform().rotation.yaw))
            v = self.vehicle.get_velocity()
            speed = max(0.0, (v.x*v.x+v.y*v.y+v.z*v.z)**.5)
            traj, tp, ntp = self._navigation(loc.x, loc.y, yaw, speed)
            row = dict(frame_id=frame, simulation_time=timestamp, control=control,
                ego=dict(x=loc.x, y=loc.y, yaw=yaw, speed=speed),
                traj=traj.tolist(), target_point=tp.tolist(), next_target_point=ntp.tolist(),
                lights=self._light_snapshot(loc, yaw),
                source=self.collect_settings['source'])
            self._expert_fh.write(json.dumps(row, ensure_ascii=False) + '\n')
            if self._pp_fh is not None:
                self._pp_fh.write(json.dumps(dict(frame_id=frame, simulation_time=timestamp,
                    hazard=self._hazard, **self._pure_pursuit.last)) + '\n')
            self._dump_raw(frame, samples)
            self._dump_cameras(frame, samples)
            self.collect_frames += 1
            self._write_collect_manifest()
        except Exception as exc:
            self.collect_skipped += 1
            (self.collect_dir/'collection_error.txt').write_text(repr(exc))
        with (self.log_dir/'controls.jsonl').open('a') as output:
            output.write(json.dumps(dict(frame_id=frame, simulation_time=timestamp,
                wall_latency_s=0.0, requested_control=control))+'\n')
        with (self.log_dir/'delivery.jsonl').open('a') as output:
            output.write(json.dumps(dict(frame_id=frame, simulation_time=timestamp,
                applied_control=control, history_available=0,
                sources={k: {n: value for n, value in s.items() if n != 'data'}
                         for k, s in samples.items()}))+'\n')
        return carla.VehicleControl(**control)

    def _collect_close(self):
        # 退出闸门：等所有入队的 raw 帧落盘，避免 manifest 虚报完成。
        if getattr(self, '_raw_pool', None) is not None:
            workers = max(1, int(os.getenv('IVFC_RAW_COMPRESS_WORKERS', '8') or 8))
            for _ in range(workers):
                self._raw_queue.put(None)
            self._raw_queue.join()
            self._raw_pool.shutdown(wait=True)
            if self._raw_errors:
                try:
                    (self.collect_dir/'raw_errors.txt').write_text('\n'.join(self._raw_errors))
                except Exception:
                    pass
                print('[autopilot] WARN raw 压缩失败 %d 帧' % len(self._raw_errors), flush=True)
            print('[autopilot] raw 落盘: queued=%d written=%d errors=%d'
                  % (self._raw_queued, self._raw_written, len(self._raw_errors)), flush=True)
            self._raw_pool = None
        try:
            if self._expert_fh is not None: self._expert_fh.close()
        except Exception: pass
        self._expert_fh = None
        try:
            if self._pp_fh is not None: self._pp_fh.close()
        except Exception: pass
        self._pp_fh = None
        try:
            if self._basic_agent is not None: self.vehicle.set_autopilot(False)
            elif self._tm is not None: self.vehicle.set_autopilot(False, self.collect_settings['tm_port'])
        except Exception: pass
        self._write_collect_manifest()

    def __call__(self):
        snapshot = self.vehicle.get_world().get_snapshot()
        frame, timestamp = snapshot.frame, snapshot.timestamp.elapsed_seconds
        if getattr(self, 'collect', False):
            return self._collect_call(frame, timestamp)
        physical = [s['id'] for s in self.specs if s['type'] != 'sensor.speedometer']
        self.agent_failure = False
        try:
            with self.condition:
                if not self.condition.wait_for(lambda: all(k in self.frames.get(frame,{}) for k in physical), timeout=10):
                    raise RuntimeError('Current-frame sensors missing: '+str(frame))
                samples = self.frames.pop(frame, {})
            for spec in self.specs:
                if spec['type'] == 'sensor.speedometer':
                    v = self.vehicle.get_velocity()
                    samples[spec['id']] = dict(frame_id=frame, timestamp=timestamp, valid=True,
                        data=np.array([(v.x*v.x+v.y*v.y+v.z*v.z)**.5]))
            samples, public = self.bridge.apply(samples, frame, timestamp)
            packet = self.history.packet(frame, timestamp, samples, public)
            if not self.ready:
                # Use the map projection, not legacy SR's potentially inverted GPS helper.
                town_map = self.vehicle.get_world().get_map()
                gps = []
                for transform, command in self._global_plan_world_coord:
                    geo = town_map.transform_to_geolocation(transform.location)
                    gps.append(dict(lat=geo.latitude,lon=geo.longitude,z=geo.altitude,command=command.name))
                task = dict(api_version='2', sensor_profile=PROFILE, sensor_configuration_id=self.sensor_configuration_id, episode_id=self.episode, sensors=self.specs,
                    simulation_dt=.05, navigation=dict(gps=gps, destination=gps[-1], kind='nominal_route'),
                    map=static_map(Path(os.environ['PUBLIC_MAP_FILE'])),
                    history=dict(max_frames=self.history.count, order='oldest_to_newest', warmup='partial'),
                    coordinates='CARLA left-handed; metres; degrees; IMU compass radians')
                from sdk.navigation import apply_route_variants
                route_file = os.environ.get('ROUTE_VARIANTS_FILE')
                if not route_file:
                    raise RuntimeError('Dual-route artifact missing: update the environment image')
                apply_route_variants(task['navigation'], json.loads(Path(route_file).read_text()))
                (self.log_dir/'published_navigation.json').write_text(json.dumps(task['navigation'], indent=2))
                if 'task' in public:
                    task['task'] = public['task']
                    (self.log_dir/'published_task.json').write_text(json.dumps(task['task'], indent=2))
                self.agent_failure = True
                response = self.rpc['Reset'](task, timeout=120)
                if response.get('episode_id') != self.episode or response.get('ready') is not True:
                    raise ValueError('Agent reset failed')
                if response.get('sensor_profile') != PROFILE or response.get('sensor_configuration_id') != self.sensor_configuration_id:
                    raise ValueError('Agent must acknowledge fixed-rig-v1; rebuild its SDK and adapt the model')
                self.ready = True
                self.agent_failure = False
            def produce(_sequence=None):
                self.agent_failure = True
                started = time.monotonic()
                reply = self.rpc['Step'](dict(episode_id=self.episode, **packet),
                    timeout=float(os.getenv('STEP_TIMEOUT_S','2')))
                control = validate_control(reply, self.episode, frame)
                with (self.log_dir/'controls.jsonl').open('a') as output:
                    output.write(json.dumps(dict(frame_id=frame, simulation_time=timestamp,
                        wall_latency_s=time.monotonic()-started, requested_control=control))+'\n')
                self.agent_failure = False
                return control
            # Reuse the original simulated-time scheduler; it alone holds/delays controls.
            control = (self.registry.control(timestamp, produce)
                       if self.scene in ('S8','news8') else produce())
            with (self.log_dir/'delivery.jsonl').open('a') as output:
                output.write(json.dumps(dict(frame_id=frame, simulation_time=timestamp,
                    applied_control=control, history_available=packet['history_available'],
                    sources={k: {n:v for n,v in sample.items() if n!='data'}
                             for k,sample in samples.items()}))+'\n')
            return carla.VehicleControl(**control)
        except LocalizationUnavailable:
            # Keep ticking the trusted scenario during initialization or loss of
            # localization. Neither Reset/Step nor history receives this frame.
            control = dict(throttle=0.0, brake=1.0, steer=0.0,
                           reverse=False, hand_brake=False)
            with (self.log_dir/'delivery.jsonl').open('a') as output:
                output.write(json.dumps(dict(frame_id=frame, simulation_time=timestamp,
                    applied_control=control, history_available=len(self.history.frames),
                    observation_withheld=True, sources={}))+'\n')
            return carla.VehicleControl(**control)
        except Exception as exc:
            self.error = str(exc)
            (self.log_dir/('agent_error.json' if self.agent_failure else 'infrastructure_error.json')).write_text(json.dumps(dict(error=self.error)))
            self.vehicle.apply_control(carla.VehicleControl(brake=1.0))
            raise

    def destroy(self):
        if getattr(self,'destroyed',False): return
        if getattr(self,'collect',False): self._collect_close()
        errors=[]
        if hasattr(self,'callback_condition'):
            with self.callback_condition: self.closing=True
        sensors=list(getattr(self,'owned_sensors',[]))
        for sensor in sensors:
            try:
                if sensor.is_alive and sensor.is_listening: sensor.stop()
            except Exception as exc: errors.append('stop: '+str(exc))
        if hasattr(self,'callback_condition'):
            with self.callback_condition:
                if not self.callback_condition.wait_for(lambda:self.active_callbacks==0,timeout=15):
                    errors.append('Sensor callbacks did not drain within 15 seconds')
        for sensor in sensors:
            try:
                if sensor.is_alive: sensor.destroy()
            except Exception as exc: errors.append('destroy: '+str(exc))
        self.owned_sensors=[]
        try:
            if getattr(self,'ready',False): self.rpc['Close']({'episode_id':self.episode},timeout=5)
        except Exception as exc: errors.append('Close: '+str(exc))
        if hasattr(self,'channel'): self.channel.close()
        self.destroyed=True
        if hasattr(self,'log_dir'):
            (self.log_dir/'agent_cleanup.json').write_text(json.dumps(dict(status='failed' if errors else 'passed',errors=errors)))
        if errors: raise RuntimeError('Agent cleanup failed: '+repr(errors))


def get_entry_point():
    return "RemoteAgent"
