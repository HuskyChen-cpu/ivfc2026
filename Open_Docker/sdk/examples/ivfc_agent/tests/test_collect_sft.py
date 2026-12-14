# -*- coding: utf-8 -*-
"""SFT 切数据管线的合成单测（临时假 run 目录，无仿真 / 无网络 / 无 Docker）。"""
import json
import os
import sys
import tempfile
import unittest

_EXAMPLES = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if _EXAMPLES not in sys.path:
    sys.path.insert(0, _EXAMPLES)

from ivfc_agent.tools import collect_sft  # noqa: E402


CAMERAS = ('front', 'rear', 'front_left', 'front_right', 'rear_left', 'rear_right')
RADARS = ('radar_front', 'radar_front_left', 'radar_front_right',
          'radar_rear_left', 'radar_rear_right')


def _navigation() -> dict:
    world = [{'x': 270.0 + 5.0 * i, 'y': 0.0, 'z': 0.35,
              'yaw': 0.0, 'command': 'LANEFOLLOW'} for i in range(9)]
    gps = [{'lat': 0.0, 'lon': 0.0002 * i, 'z': 0.35,
            'command': 'LANEFOLLOW'} for i in range(9)]
    return {'routes': {'dense': {'kind': 'dense', 'point_count': len(world),
                                  'world': world, 'gps': gps}},
            'default_route': 'dense'}


def _sensor_summary(frame_id: int) -> dict:
    stamp = frame_id * 0.05
    out = {}
    for sid in CAMERAS:
        out[sid] = {'valid': True, 'frame_id': frame_id, 'timestamp': stamp,
                    'dtype': 'uint8', 'shape': [900, 1600, 4]}
    out['lidar'] = {'valid': True, 'frame_id': frame_id, 'timestamp': stamp,
                    'dtype': 'float32', 'shape': [1200, 4], 'points': 1200}
    for sid in RADARS:
        out[sid] = {'valid': True, 'frame_id': frame_id, 'timestamp': stamp,
                    'dtype': 'float32', 'shape': [40, 4], 'points': 40}
    out['gps'] = {'valid': True, 'frame_id': frame_id, 'timestamp': stamp,
                  'dtype': 'float64', 'shape': [3]}
    return out


def _control(frame_id: int) -> dict:
    return {'throttle': 0.3, 'brake': 0.0, 'steer': 0.02,
            'reverse': False, 'hand_brake': False}


def _step(frame_id: int, *, warmup: bool = False, keep_control: bool = True) -> dict:
    sim_time = frame_id * 0.05
    row = {
        'type': 'step', 'frame_id': frame_id, 'simulation_time': sim_time,
        'episode_id': 'ep-test', 'sensors': _sensor_summary(frame_id),
        'ego': {'x': 270.0 + float(frame_id), 'y': 0.0, 'z': 0.35,
                'yaw': 0.0, 'speed': 5.0, 'accel': 0.0, 'yaw_rate': 0.0,
                'valid': True, 'route_index': 0, 'route_s': float(frame_id)},
        'bev': {'shape': [1, 256, 256], 'dtype': 'float32', 'nonzero': 0.01},
        'prediction': {'source': 'warmup' if warmup else 'rule',
                       'route_points': 20, 'latency_s': 0.001},
        'telemetry': {'source': 'warmup' if warmup else 'rule',
                      'latency_s': 0.001, 'route_points': 20,
                      'target_speed': 0.0 if warmup else 5.0,
                      'degraded': warmup},
        'control': _control(frame_id),
    }
    if not keep_control:
        row.pop('control')
    return row


def _write_fake_run(root: str, *, drop_control_frame: int | None = None) -> dict:
    case = os.path.join(root, 'evaluation', 'case')
    output = os.path.join(root, 'algorithm_output')
    os.makedirs(case, exist_ok=True)
    os.makedirs(output, exist_ok=True)
    paths = {
        'nav': os.path.join(case, 'published_navigation.json'),
        'controls': os.path.join(case, 'controls.jsonl'),
        'events': os.path.join(output, 'agent_events.jsonl'),
        'case': os.path.join(case, 'case.json'),
    }
    with open(paths['nav'], 'w', encoding='utf-8') as fh:
        json.dump(_navigation(), fh)
    with open(paths['case'], 'w', encoding='utf-8') as fh:
        json.dump({'case_id': 'S3-0001', 'scene': 'S3',
                   'route_sha256': 'abc123'}, fh)
    with open(paths['controls'], 'w', encoding='utf-8') as fh:
        for fid in range(1, 6):
            fh.write(json.dumps({'frame_id': fid, 'simulation_time': fid * 0.05,
                                 'requested_control': _control(fid)}) + '\n')
    with open(paths['events'], 'w', encoding='utf-8') as fh:
        # 先塞一个"上一次 reset"的事件，验证只切最后一个 episode。
        fh.write(json.dumps({'type': 'reset', 'frame_id': 0,
                             'episode_id': 'old-episode'}) + '\n')
        fh.write(json.dumps(_step(101)) + '\n')
        fh.write(json.dumps({'type': 'reset', 'frame_id': 0,
                             'episode_id': 'ep-test',
                             'sensor_ids': list(CAMERAS) + list(RADARS) + ['lidar']})
                 + '\n')
        for fid in range(1, 6):
            fh.write(json.dumps(_step(
                fid, warmup=(fid == 1),
                keep_control=(fid != drop_control_frame))) + '\n')
    return paths


class TestCollectSft(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory(prefix='ivfc_sft_test_')
        self.root = self._tmp.name
        _write_fake_run(self.root)

    def tearDown(self):
        self._tmp.cleanup()

    def test_sample_schema_and_shapes(self):
        samples = collect_sft.collect(self.root)
        self.assertEqual(len(samples), 4)  # frame 1 是 warmup，默认丢弃
        self.assertEqual([s['frame_id'] for s in samples], [2, 3, 4, 5])
        sample = samples[0]
        required = {'frame_id', 'simulation_time', 'ego', 'control', 'route_ego',
                    'target_point', 'future_3s_waypoints', 'sensor_meta'}
        self.assertTrue(required.issubset(sample), required - set(sample))
        self.assertEqual(len(sample['route_ego']), 20)
        self.assertTrue(all(len(p) == 2 for p in sample['route_ego']))
        self.assertEqual(len(sample['future_3s_waypoints']), 6)
        self.assertEqual(sample['future_dt_s'], 0.5)
        self.assertEqual(len(sample['target_point']), 2)
        self.assertEqual(len(sample['next_target_point']), 2)
        self.assertAlmostEqual(sample['simulation_time'], 2 * 0.05)
        self.assertAlmostEqual(sample['ego']['speed'], 5.0)
        self.assertEqual(sample['control']['steer'], 0.02)
        self.assertEqual(sample['control_source'], 'agent_events')
        self.assertEqual(sample['case_id'], 'S3-0001')
        self.assertEqual(sample['route_sha256'], 'abc123')
        self.assertEqual(sample['label_source'], 'rule_reconstructed_from_run_logs')
        self.assertEqual(sample['expert_source'], 'rule')
        self.assertFalse(sample['degraded'])
        # 事件日志里的传感器摘要直接搬过来，不内联任何大数组。
        meta = sample['sensor_meta']
        for sid in CAMERAS:
            self.assertEqual(meta[sid]['shape'], [900, 1600, 4])
            self.assertEqual(meta[sid]['dtype'], 'uint8')
            self.assertTrue(meta[sid]['valid'])
            self.assertAlmostEqual(meta[sid]['timestamp'], 2 * 0.05)
        self.assertEqual(meta['lidar']['points'], 1200)
        self.assertEqual(len(RADARS) + len(CAMERAS) + 1 + 1, len(meta))
        self.assertIsNone(sample['raw_npz'])

    def test_future_waypoints_sampled_every_half_second(self):
        sample = collect_sft.collect(self.root, max_samples=1)[0]
        waypoints = sample['future_3s_waypoints']
        # target_speed=5m/s -> 每 0.5s 前进约 2.5m；直线路线，横向近似 0。
        for prev, cur in zip(waypoints, waypoints[1:]):
            self.assertAlmostEqual(cur[0] - prev[0], 2.5, delta=0.05)
            self.assertAlmostEqual(cur[1], 0.0, delta=0.05)
        self.assertAlmostEqual(waypoints[0][0], 2.5, delta=0.05)
        self.assertAlmostEqual(waypoints[-1][0], 15.0, delta=0.05)
        self.assertGreater(sample['route_ego'][-1][0], waypoints[-1][0])

    def test_stride_max_samples_and_keep_degraded(self):
        self.assertEqual([s['frame_id'] for s in
                          collect_sft.collect(self.root, stride=2)],
                         [2, 4])
        self.assertEqual(len(collect_sft.collect(self.root, max_samples=2)), 2)
        all_samples = collect_sft.collect(self.root, keep_degraded=True)
        self.assertEqual([s['frame_id'] for s in all_samples], [1, 2, 3, 4, 5])
        self.assertTrue(all_samples[0]['degraded'])

    def test_control_falls_back_to_controls_jsonl(self):
        root = os.path.join(self._tmp.name, 'fallback')
        _write_fake_run(root, drop_control_frame=2)
        sample = collect_sft.collect(root, max_samples=1)[0]
        self.assertEqual(sample['frame_id'], 2)
        self.assertEqual(sample['control_source'], 'controls_jsonl')
        self.assertEqual(sample['control']['throttle'], 0.3)
        self.assertIs(sample['control']['reverse'], False)

    def test_expert_dump_labels_are_preferred(self):
        dump_dir = os.path.join(self._tmp.name, 'dump')
        raw_dir = os.path.join(dump_dir, 'raw', 'ep-test')
        os.makedirs(raw_dir, exist_ok=True)
        npz = os.path.join(raw_dir, 'frame_000002.npz')
        with open(npz, 'wb') as fh:
            fh.write(b'\x00')  # 单测只检查索引路径，不做真实 np.load
        route = [[float(i), 0.0] for i in range(20)]
        traj = [[1.0 * i, 0.25 * i] for i in range(1, 7)]
        labels = os.path.join(dump_dir, 'sft_labels.jsonl')
        with open(labels, 'w', encoding='utf-8') as fh:
            fh.write(json.dumps({'frame_id': 2, 'route_ego': route,
                                 'future_3s_waypoints': traj,
                                 'target_point': [9.0, 1.0],
                                 'next_target_point': [19.0, 2.0],
                                 'expert_source': 'rule',
                                 'sensor_meta': {'front': {
                                     'shape': [900, 1600, 4], 'dtype': 'uint8',
                                     'valid': True, 'timestamp': 0.1}},
                                 'raw_npz': 'raw/ep-test/frame_000002.npz',
                                 'raw_npz_arrays': ['cam_front', 'lidar']}) + '\n')
        samples = collect_sft.collect(self.root, dump_labels=labels, max_samples=1)
        sample = samples[0]
        self.assertEqual(sample['label_source'], 'expert_agent_dump')
        self.assertEqual(sample['route_ego'], route)
        self.assertEqual(sample['future_3s_waypoints'], traj)
        self.assertEqual(sample['target_point'], [9.0, 1.0])
        self.assertEqual(sample['raw_npz'], npz)
        self.assertEqual(sample['raw_npz_arrays'], ['cam_front', 'lidar'])
        self.assertEqual(sample['sensor_meta']['front']['shape'], [900, 1600, 4])

    def test_cli_writes_jsonl(self):
        out = os.path.join(self._tmp.name, 'out', 'train.jsonl')
        code = collect_sft.main([self.root, '--out', out, '--stride', '2',
                                 '--max-samples', '1'])
        self.assertEqual(code, 0)
        with open(out, encoding='utf-8') as fh:
            rows = [json.loads(line) for line in fh if line.strip()]
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]['frame_id'], 2)
        self.assertEqual(len(rows[0]['future_3s_waypoints']), 6)


class TestExpertAgentEntry(unittest.TestCase):
    def test_thin_entry_uses_driving_agent(self):
        from ivfc_agent.runtime import DrivingAgent
        sys.path.insert(0, os.path.dirname(_EXAMPLES))
        import expert_agent  # noqa: E402
        self.assertTrue(issubclass(expert_agent.Agent, DrivingAgent))
        settings = expert_agent._dump_settings({
            'IVFC_SFT_DUMP_DIR': '/tmp/sft-dump',
            'IVFC_SFT_MAX_FRAMES': '7',
            'IVFC_SFT_DUMP_ARRAYS': '1',
            'IVFC_SFT_CAMERA_IDS': 'all',
            'IVFC_SFT_EXPERT_BACKEND': 'rule',
        })
        self.assertEqual(settings['dir'], '/tmp/sft-dump')
        self.assertEqual(settings['max_frames'], 7)
        self.assertTrue(settings['dump_arrays'])
        self.assertEqual(settings['camera_ids'], 'all')
        self.assertEqual(settings['expert_backend'], 'rule')
        default = expert_agent._dump_settings({})
        self.assertIsNone(default['dir'])
        self.assertFalse(default['dump_arrays'])
        self.assertEqual(default['camera_ids'], ('front',))

    def test_dump_step_writes_labels_and_npz(self):
        import numpy as np
        from types import SimpleNamespace

        sys.path.insert(0, os.path.dirname(_EXAMPLES))
        import expert_agent  # noqa: E402

        with tempfile.TemporaryDirectory(prefix='ivfc_sft_dump_') as dump:
            agent = expert_agent.Agent.__new__(expert_agent.Agent)
            settings = expert_agent._dump_settings({
                'IVFC_SFT_DUMP_DIR': dump,
                'IVFC_SFT_DUMP_ARRAYS': '1',
                'IVFC_SFT_CAMERA_IDS': 'front',
                'IVFC_SFT_MAX_FRAMES': '2',
            })
            agent._sft = settings
            agent._sft_dump_dir = dump
            agent._sft_episode = 'ep-test'
            agent._sft_dumped = 0
            agent._sft_skipped = 0
            agent._sft_label_path = os.path.join(dump, 'sft_labels.jsonl')
            agent._sft_label_fh = open(agent._sft_label_path, 'w', encoding='utf-8')
            agent.step_index = 1
            agent.frame_idx = 1
            agent.policy = SimpleNamespace(_prediction=SimpleNamespace(
                route=np.tile([1.0, 0.0], (20, 1)).astype(np.float32),
                traj=np.tile([1.0, 0.0], (6, 1)).astype(np.float32),
                source='rule'))
            agent.last_ego = SimpleNamespace(x=0.0, y=0.0, yaw=0.0, speed=5.0)
            agent.last_obs = None
            agent.route = SimpleNamespace(target_points=lambda ego, near_m, far_m: (
                np.array([9.0, 0.0], np.float32),
                np.array([19.0, 0.0], np.float32)))
            agent.registry = SimpleNamespace(
                camera_ids=['front', 'rear'], radar_ids=['radar_front'],
                lidar_id='lidar')
            request = {'frame_id': 1, 'simulation_time': 0.05, 'sensors': {
                'front': {'valid': True, 'frame_id': 1, 'timestamp': 0.05,
                          'data': np.zeros((16, 32, 4), np.uint8)},
                'rear': {'valid': True, 'frame_id': 1, 'timestamp': 0.05,
                         'data': np.zeros((16, 32, 4), np.uint8)},
                'radar_front': {'valid': True, 'frame_id': 1, 'timestamp': 0.05,
                                'data': np.zeros((8, 4), np.float32)},
                'lidar': {'valid': True, 'frame_id': 1, 'timestamp': 0.05,
                          'data': np.zeros((32, 4), np.float32)},
            }}
            agent._dump_step(request, {})
            agent._sft_label_fh.close()

            with open(agent._sft_label_path, encoding='utf-8') as fh:
                rows = [json.loads(line) for line in fh if line.strip()]
            self.assertEqual(len(rows), 1)
            row = rows[0]
            self.assertEqual(len(row['route_ego']), 20)
            self.assertEqual(len(row['future_3s_waypoints']), 6)
            self.assertEqual(row['expert_source'], 'rule')
            self.assertEqual(row['label_source'], 'in_process_expert_prediction')
            self.assertEqual(row['target_point'], [9.0, 0.0])
            self.assertEqual(set(row['raw_npz_arrays']),
                             {'cam_front', 'radar_front', 'lidar'})
            self.assertIn('rear', row['sensor_meta'])  # 未解码相机也补齐摘要
            npz_path = os.path.join(dump, row['raw_npz'])
            self.assertTrue(os.path.isfile(npz_path))
            with np.load(npz_path) as npz:
                self.assertEqual(npz['cam_front'].shape, (16, 32, 4))
                self.assertEqual(npz['lidar'].shape, (32, 4))
                self.assertIn('cam_front', npz['meta'].tobytes().decode('utf-8'))


if __name__ == '__main__':
    unittest.main()
