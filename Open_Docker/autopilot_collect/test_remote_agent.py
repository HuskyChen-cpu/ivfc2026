# -*- coding: utf-8 -*-
"""Mock-only unit tests for the environment-side autopilot collection patch.

No CARLA, no gRPC, no ScenarioRunner: every external module is stubbed before
remote_agent is imported, and the ego vehicle / sensors are plain fakes.
"""
import importlib.util
import json
import os
from pathlib import Path
import sys
import tempfile
import types
import unittest
from types import SimpleNamespace

import numpy as np

MODULE_PATH = Path(__file__).with_name('remote_agent.py')
SERVICE = 'ivfc.Agent'


class _XYZ:
    def __init__(self, x=0.0, y=0.0, z=0.0):
        self.x, self.y, self.z = float(x), float(y), float(z)


class _Location(_XYZ):
    pass


class _Rotation:
    def __init__(self, pitch=0.0, yaw=0.0, roll=0.0):
        self.pitch, self.yaw, self.roll = float(pitch), float(yaw), float(roll)


class _Transform:
    def __init__(self, location=None, rotation=None):
        self.location = location or _Location()
        self.rotation = rotation or _Rotation()


class _VehicleControl:
    def __init__(self, **kwargs):
        self.__dict__.update(kwargs)


class _FakeTM:
    def __init__(self, port):
        self.port = port
        self.sync = None
        self.destination = None

    def set_synchronous_mode(self, value):
        self.sync = value

    def set_destination(self, destination, actor):
        self.destination = (destination, actor)


class _FakeClient:
    instances = []

    def __init__(self, host, port):
        self.host, self.port, self.timeout, self.tms = host, port, None, {}
        _FakeClient.instances.append(self)

    def set_timeout(self, value):
        self.timeout = value

    def get_trafficmanager(self, port):
        return self.tms.setdefault(port, _FakeTM(port))


class _FakeChannel:
    def __init__(self):
        self.calls = []
        self.closed = False

    def unary_unary(self, name, request_serializer=None, response_deserializer=None):
        def call(request, timeout=None):
            self.calls.append((name, request))
            if name.endswith('/Reset'):
                return dict(episode_id=request.get('episode_id'), ready=True,
                            sensor_profile='fixed-rig-v1', sensor_configuration_id='cfg')
            return dict(episode_id=request.get('episode_id'),
                        frame_id=request.get('frame_id'),
                        control=dict(throttle=0.3, brake=0.0, steer=0.0,
                                     reverse=False, hand_brake=False))
        return call

    def close(self):
        self.closed = True


class _StubbedCase(unittest.TestCase):
    def setUp(self):
        self._env_before = dict(os.environ)
        self._mods_before = {}
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.tmpdir = Path(self.tmp.name)
        for name in ('contract.py', 'wire.py', 'map.xodr', 'route_variants.json'):
            (self.tmpdir / name).write_text('{}', encoding='utf-8')
        _FakeClient.instances.clear()
        self._install_stubs()
        self.mod = self._load_module()
        self.addCleanup(self._restore)

    def _restore(self):
        os.environ.clear()
        os.environ.update(self._env_before)
        for name, (existed, old) in self._mods_before.items():
            if existed:
                sys.modules[name] = old
            else:
                sys.modules.pop(name, None)

    def _install(self, name, module):
        self._mods_before[name] = (name in sys.modules, sys.modules.get(name))
        sys.modules[name] = module
        return module

    def _package(self, name):
        module = types.ModuleType(name)
        module.__path__ = []
        return self._install(name, module)

    def _install_stubs(self):
        self._package('sdk')
        wire = self._install('sdk.wire', types.ModuleType('sdk.wire'))
        wire.SERVICE, wire.OPTIONS = SERVICE, []
        wire.encode = wire.decode = lambda value: value
        wire.__file__ = str(self.tmpdir / 'wire.py')

        contract = self._install('sdk.sensor_contract', types.ModuleType('sdk.sensor_contract'))
        contract.PROFILE = 'fixed-rig-v1'
        contract.blueprint_attributes = lambda spec: {}
        contract.decode_measurement = lambda kind, data, spec=None: np.zeros((8, 8, 4), np.uint8)
        contract.validate_packet_budget = lambda specs, count: 0
        contract.configuration_id = lambda specs: 'cfg'
        contract.__file__ = str(self.tmpdir / 'contract.py')

        fixed = self._install('sdk.fixed_sensors', types.ModuleType('sdk.fixed_sensors'))
        fixed.HISTORY_FRAMES = 2
        fixed.VEHICLE_BLUEPRINT = 'vehicle.ivfc.mkz_final'
        fixed.standard_sensors = lambda: [
            dict(id='front', type='sensor.camera.rgb', x=1.5, y=0.0, z=1.2,
                 pitch=0.0, yaw=0.0, roll=0.0),
            dict(id='front_left', type='sensor.camera.rgb', x=1.5, y=0.6, z=1.2,
                 pitch=0.0, yaw=60.0, roll=0.0),
            dict(id='speed', type='sensor.speedometer', reading_frequency=20),
        ]
        nav = self._install('sdk.navigation', types.ModuleType('sdk.navigation'))
        nav.apply_route_variants = lambda navigation, variants: None

        self._package('evaluator')
        observations = self._install('evaluator.observations', types.ModuleType('evaluator.observations'))
        class History:
            count, frames = 2, []
            def __init__(self, count): pass
            def packet(self, frame, timestamp, samples, public):
                return dict(history_available=0)
        class FaultBridge:
            def __init__(self, *args): pass
            def apply(self, samples, frame, timestamp):
                return samples, {}
        class LocalizationUnavailable(Exception):
            pass
        observations.History = History
        observations.FaultBridge = FaultBridge
        observations.static_map = lambda path: {}
        observations.LocalizationUnavailable = LocalizationUnavailable

        policy = self._install('evaluator.policy', types.ModuleType('evaluator.policy'))
        policy.validate_control = lambda reply, episode, frame: reply['control']
        policy.validate_sensors = lambda specs: specs

        adapters = self._install('evaluator.adapters', types.ModuleType('evaluator.adapters'))
        class Registry:
            def control(self, timestamp, produce):
                return produce()
        adapters.registry_for_scene = lambda scene: Registry()

        self._package('srunner')
        self._package('srunner.autoagents')
        base = self._install('srunner.autoagents.autonomous_agent',
                             types.ModuleType('srunner.autoagents.autonomous_agent'))
        base.AutonomousAgent = type('AutonomousAgent', (), {})
        self._package('srunner.scenariomanager')
        provider = self._install('srunner.scenariomanager.carla_data_provider',
                                 types.ModuleType('srunner.scenariomanager.carla_data_provider'))
        provider.CarlaDataProvider = type('CarlaDataProvider', (), {})

        py_trees = self._install('py_trees', types.ModuleType('py_trees'))
        class Blackboard:
            def get(self, key):
                raise KeyError(key)
        py_trees.blackboard = SimpleNamespace(Blackboard=Blackboard)

        agents = self._package('agents')
        self._package('agents.navigation')
        basic_mod = self._install('agents.navigation.basic_agent',
                                  types.ModuleType('agents.navigation.basic_agent'))
        class BasicAgent:
            def __init__(self, vehicle, target_speed=20.0):
                self.vehicle, self.target_speed, self.plan, self.speed_set = vehicle, target_speed, None, None
            def set_global_plan(self, plan):
                self.plan = plan
            def set_target_speed(self, speed):
                self.speed_set = speed
            def run_step(self):
                return SimpleNamespace(throttle=0.7, brake=0.0, steer=-0.2,
                                       reverse=False, hand_brake=False)
        basic_mod.BasicAgent = BasicAgent

        carla = self._install('carla', types.ModuleType('carla'))
        carla.Location, carla.Rotation, carla.Transform = _Location, _Rotation, _Transform
        carla.Vector3D = _XYZ
        carla.VehicleControl = _VehicleControl
        carla.Client = _FakeClient

        grpc = self._install('grpc', types.ModuleType('grpc'))
        grpc.insecure_channel = lambda target, options=None: _FakeChannel()
        grpc.channel_ready_future = lambda channel: SimpleNamespace(result=lambda timeout=None: None)

    def _load_module(self):
        name = 'remote_agent_under_test'
        spec = importlib.util.spec_from_file_location(name, MODULE_PATH)
        module = importlib.util.module_from_spec(spec)
        sys.modules[name] = module
        spec.loader.exec_module(module)
        return module

    def _new_agent(self, env, frame=123, timestamp=6.15):
        base = dict(RESULT_DIR=str(self.tmpdir), CASE_SCENE='S1',
                    PUBLIC_MAP_FILE=str(self.tmpdir/'map.xodr'),
                    ROUTE_VARIANTS_FILE=str(self.tmpdir/'route_variants.json'))
        base.update(env)
        os.environ.update(base)
        agent = self.mod.RemoteAgent()
        agent.setup('unused.json')
        self.addCleanup(agent.destroy)
        world = _FakeWorld(frame, timestamp)
        vehicle = _FakeVehicle(world)
        agent.vehicle = vehicle
        agent._global_plan_world_coord = self._plan()
        data = np.zeros((8, 8, 4), np.uint8)
        data[:] = (10, 20, 30, 255)
        agent.frames = {frame: {
            'front': dict(frame_id=frame, timestamp=timestamp, valid=True, data=data),
            'front_left': dict(frame_id=frame, timestamp=timestamp, valid=True, data=data),
        }}
        return agent, vehicle

    def _plan(self):
        return [(_Transform(_Location(x=float(i) * 10.0)),
                 SimpleNamespace(name='LANEFOLLOW')) for i in range(6)]

    def _read_jsonl(self, path):
        return [json.loads(line) for line in Path(path).read_text(encoding='utf-8').splitlines() if line.strip()]


class _FakeWorld:
    def __init__(self, frame, timestamp):
        self.frame, self.timestamp = frame, timestamp

    def get_snapshot(self):
        return SimpleNamespace(frame=self.frame,
                               timestamp=SimpleNamespace(elapsed_seconds=self.timestamp))

    def get_map(self):
        return SimpleNamespace(
            transform_to_geolocation=lambda location:
                SimpleNamespace(latitude=31.0, longitude=121.0, altitude=5.0),
            get_waypoint=lambda location: SimpleNamespace(
                transform=SimpleNamespace(location=location)))


class _FakeVehicle:
    def __init__(self, world):
        self.world = world
        self.type_id = 'vehicle.ivfc.mkz_final'
        self.get_control_calls = 0
        self.autopilot_calls = []
        self.applied = []

    def get_world(self):
        return self.world

    def get_location(self):
        return _Location(x=0.0, y=0.0, z=0.0)

    def get_transform(self):
        return _Transform(rotation=_Rotation(yaw=0.0))

    def get_velocity(self):
        return _XYZ(x=5.0, y=0.0, z=0.0)

    def get_control(self):
        self.get_control_calls += 1
        return SimpleNamespace(throttle=0.5, brake=0.1, steer=0.25,
                               reverse=False, hand_brake=False)

    def set_autopilot(self, enabled, tm_port=None):
        self.autopilot_calls.append((enabled, tm_port))

    def apply_control(self, control):
        self.applied.append(control)


class RemoteAgentCollectionTest(_StubbedCase):
    def test_disabled_path_is_unchanged(self):
        agent, vehicle = self._new_agent({})
        self.assertFalse(agent.collect)
        self.assertTrue(hasattr(agent, 'channel'))
        control = agent()
        self.assertEqual(control.throttle, 0.3)
        self.assertEqual(vehicle.get_control_calls, 0)
        self.assertEqual(vehicle.autopilot_calls, [])
        names = [name for name, _ in agent.channel.calls]
        self.assertIn('/' + SERVICE + '/Reset', names)
        self.assertIn('/' + SERVICE + '/Step', names)
        self.assertTrue(agent.ready)
        rows = self._read_jsonl(self.tmpdir/'controls.jsonl')
        self.assertEqual(rows[0]['requested_control']['throttle'], 0.3)
        self.assertEqual(self._read_jsonl(self.tmpdir/'delivery.jsonl')[0]['applied_control'],
                         rows[0]['requested_control'])
        self.assertFalse((self.tmpdir/'autopilot').exists())
        self.assertEqual(_FakeClient.instances, [])

    def test_disabled_by_zero(self):
        agent, vehicle = self._new_agent({'IVFC_AUTOPILOT_COLLECT': '0'})
        self.assertFalse(agent.collect)
        self.assertTrue(hasattr(agent, 'channel'))
        agent()
        self.assertGreaterEqual(len(agent.channel.calls), 2)

    def test_env_bool_gating(self):
        check = self.mod._env_bool
        for value in ('0', 'false', 'no', '', 'junk'):
            os.environ['IVFC_AUTOPILOT_GATE'] = value
            self.assertFalse(check('IVFC_AUTOPILOT_GATE'))
        for value in ('1', 'true', 'YES', 'on'):
            os.environ['IVFC_AUTOPILOT_GATE'] = value
            self.assertTrue(check('IVFC_AUTOPILOT_GATE'))
        os.environ.pop('IVFC_AUTOPILOT_GATE')
        self.assertFalse(check('IVFC_AUTOPILOT_GATE', False))
        self.assertTrue(check('IVFC_AUTOPILOT_GATE', True))

    def test_enabled_skips_step_and_uses_get_control(self):
        env = dict(IVFC_AUTOPILOT_COLLECT='1', IVFC_AUTOPILOT_BACKEND='tm',
                   IVFC_AUTOPILOT_DUMP_RAW='1',
                   IVFC_AUTOPILOT_DUMP_CAMERAS='1', IVFC_AUTOPILOT_CAMERAS='front')
        agent, vehicle = self._new_agent(env)
        self.assertTrue(agent.collect)
        self.assertFalse(hasattr(agent, 'channel'))
        control = agent()
        self.assertEqual((control.throttle, control.brake, control.steer), (0.5, 0.1, 0.25))
        self.assertEqual(vehicle.get_control_calls, 1)
        self.assertEqual(vehicle.autopilot_calls, [(True, 8002)])
        self.assertEqual(_FakeClient.instances[0].tms[8002].sync, True)
        # CARLA TrafficManager 没有 set_destination，TM 分支只能随机漫游。
        self.assertIsNone(_FakeClient.instances[0].tms[8002].destination)
        self.assertFalse(agent.ready)

        rows = self._read_jsonl(self.tmpdir/'autopilot'/'expert.jsonl')
        self.assertEqual(len(rows), 1)
        row = rows[0]
        for key in ('frame_id', 'simulation_time', 'control', 'ego', 'traj',
                    'target_point', 'next_target_point', 'source'):
            self.assertIn(key, row)
        self.assertEqual(row['frame_id'], 123)
        self.assertAlmostEqual(row['simulation_time'], 6.15)
        self.assertEqual(row['source'], 'carla_autopilot')
        self.assertEqual(row['control'], dict(throttle=0.5, brake=0.1, steer=0.25,
                                              reverse=False, hand_brake=False))
        self.assertAlmostEqual(row['ego']['speed'], 5.0)
        self.assertEqual(len(row['traj']), 6)
        self.assertTrue(all(len(point) == 2 for point in row['traj']))
        self.assertAlmostEqual(row['traj'][0][0], 2.5, places=4)
        self.assertAlmostEqual(row['traj'][5][0], 15.0, places=4)
        self.assertAlmostEqual(row['traj'][0][1], 0.0, places=4)
        self.assertEqual(row['target_point'], [10.0, 0.0])
        self.assertEqual(row['next_target_point'], [20.0, 0.0])

        npz_path = self.tmpdir/'autopilot'/'raw'/'000000123.npz'
        self.assertTrue(npz_path.is_file())
        with np.load(str(npz_path)) as data:
            self.assertIn('front', data.files)
            self.assertIn('speed', data.files)
            self.assertEqual(data['front'].shape, (8, 8, 4))
        self.assertTrue((self.tmpdir/'autopilot'/'cameras'/'front'/'000000123.jpg').is_file())
        self.assertFalse((self.tmpdir/'autopilot'/'cameras'/'front_left'/'000000123.jpg').exists())

        manifest = json.loads((self.tmpdir/'autopilot'/'manifest.json').read_text())
        self.assertEqual(manifest['frames'], 1)
        self.assertEqual(manifest['settings']['backend'], 'tm')
        self.assertIn('speed', manifest['sensor_ids'])
        controls = self._read_jsonl(self.tmpdir/'controls.jsonl')
        self.assertEqual(controls[0]['requested_control']['steer'], 0.25)
        delivery = self._read_jsonl(self.tmpdir/'delivery.jsonl')
        self.assertEqual(delivery[0]['applied_control']['steer'], 0.25)
        self.assertEqual(delivery[0]['history_available'], 0)
        agent.destroy()
        manifest = json.loads((self.tmpdir/'autopilot'/'manifest.json').read_text())
        self.assertEqual(manifest['frames'], 1)
        self.assertEqual(vehicle.autopilot_calls[-1], (False, 8002))

    def test_dumps_are_gated(self):
        agent, vehicle = self._new_agent({'IVFC_AUTOPILOT_COLLECT': '1'})
        agent()
        base = self.tmpdir/'autopilot'
        self.assertTrue((base/'expert.jsonl').is_file())
        self.assertEqual(list((base/'raw').iterdir()), [])
        self.assertEqual(list((base/'cameras').iterdir()), [])
        self.assertFalse((base/'collection_error.txt').exists())

    def test_camera_ids_all_and_tm_port(self):
        env = dict(IVFC_AUTOPILOT_COLLECT='1', IVFC_AUTOPILOT_BACKEND='tm',
                   IVFC_AUTOPILOT_DUMP_CAMERAS='1',
                   IVFC_AUTOPILOT_CAMERAS='all', IVFC_AUTOPILOT_TM_PORT='8010')
        agent, vehicle = self._new_agent(env)
        agent()
        base = self.tmpdir/'autopilot'
        self.assertTrue((base/'cameras'/'front'/'000000123.jpg').is_file())
        self.assertTrue((base/'cameras'/'front_left'/'000000123.jpg').is_file())
        self.assertEqual(vehicle.autopilot_calls, [(True, 8010)])
        self.assertEqual(list(_FakeClient.instances[0].tms), [8010])

    def test_basic_agent_branch(self):
        env = dict(IVFC_AUTOPILOT_COLLECT='1', IVFC_AUTOPILOT_BACKEND='basic_agent',
                   IVFC_AUTOPILOT_TARGET_SPEED='12')
        agent, vehicle = self._new_agent(env)
        control = agent()
        self.assertEqual(control.throttle, 0.7)
        self.assertEqual(control.steer, -0.2)
        self.assertEqual(vehicle.get_control_calls, 0)
        self.assertEqual(vehicle.autopilot_calls, [])
        self.assertEqual(_FakeClient.instances, [])
        self.assertEqual(len(agent._basic_agent.plan), 6)
        self.assertEqual(agent._basic_agent.speed_set, 12.0)
        row = self._read_jsonl(self.tmpdir/'autopilot'/'expert.jsonl')[0]
        self.assertEqual(row['control']['throttle'], 0.7)
        self.assertEqual(row['source'], 'carla_autopilot')

    def test_manifest_and_logs_do_not_require_agent_container(self):
        agent, _ = self._new_agent({'IVFC_AUTOPILOT_COLLECT': '1'})
        for frame in range(123, 126):
            agent.vehicle.world.frame = frame
            agent.frames.setdefault(frame, {})
            agent.frames[frame]['front'] = dict(frame_id=frame, timestamp=frame * 0.05,
                                                valid=True, data=np.zeros((8, 8, 4), np.uint8))
            agent.frames[frame]['front_left'] = dict(frame_id=frame, timestamp=frame * 0.05,
                                                     valid=True, data=np.zeros((8, 8, 4), np.uint8))
            agent()
        rows = self._read_jsonl(self.tmpdir/'autopilot'/'expert.jsonl')
        self.assertEqual([row['frame_id'] for row in rows], [123, 124, 125])
        self.assertEqual(len(self._read_jsonl(self.tmpdir/'controls.jsonl')), 3)
        self.assertEqual(len(self._read_jsonl(self.tmpdir/'delivery.jsonl')), 3)
        agent.destroy()
        self.assertEqual(json.loads((self.tmpdir/'autopilot'/'manifest.json').read_text())['frames'], 3)
        self.assertEqual(json.loads((self.tmpdir/'agent_cleanup.json').read_text())['status'], 'passed')


if __name__ == '__main__':
    unittest.main()
