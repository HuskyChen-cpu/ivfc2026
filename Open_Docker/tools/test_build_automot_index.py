# -*- coding: utf-8 -*-
"""build_automot_index / precompute 的单元测试（纯合成数据，不跑仿真、不需要 torch）。"""
from __future__ import annotations

import contextlib
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path

TOOLS_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(TOOLS_DIR))

import build_automot_index as bi  # noqa: E402
import precompute_automot_features as pf  # noqa: E402
from convert_collect_sft import build_prompt, decision_token  # noqa: E402

SFT_KEYS = {'prompt', 'decision_token', 'traj', 'bev_feature'}
OFFICIAL_KEYS = {'bev_encoder_feature', 'bev_encoder_feature_frame',
                 'front', 'image', 'conversations', 'trajectory', 'id'}
USER_KEYS = {'transfuser_feature', 'transfuser_feature_frame'}
META_KEYS = {'case_id', 'scene', 'weather', 'traffic_light', 'pedestrian',
             'route_sha256', 'source'}


def make_control(sampled_index: int) -> dict:
    """让不同采样点覆盖 stop / right / left / accelerate / constant。"""
    if sampled_index == 0:
        return {'throttle': 0.9, 'brake': 0.0, 'steer': 0.0,
                'reverse': False, 'hand_brake': False}
    if sampled_index == 1:
        return {'throttle': 0.0, 'brake': 0.9, 'steer': 0.0,
                'reverse': False, 'hand_brake': False}
    if sampled_index == 2:
        return {'throttle': 0.0, 'brake': 0.0, 'steer': 0.5,
                'reverse': False, 'hand_brake': False}
    if sampled_index == 3:
        return {'throttle': 0.0, 'brake': 0.0, 'steer': -0.5,
                'reverse': False, 'hand_brake': False}
    return {'throttle': 0.0, 'brake': 0.0, 'steer': 0.0,
            'reverse': False, 'hand_brake': False}


def write_case(root: Path, case_id: str, scene: str, path: str,
               count: int = 100) -> Path:
    """造一个完整的 autopilot 采集目录结构。"""
    short_id = case_id.split('-', 1)[1]
    autopilot = (root / case_id / 'evaluation' / 'case' / 'autopilot')
    autopilot.mkdir(parents=True, exist_ok=True)
    (autopilot.parent / 'case.json').write_text(json.dumps({
        'case_id': short_id, 'scene': scene, 'route_sha256': 'hash-' + short_id,
        'path': path,
        'traffic_light': 'tl_red' if scene == 'S2' else 'none',
        'pedestrian': 'ped_2' if scene == 'S2' else 'none',
    }, ensure_ascii=False), encoding='utf-8')

    rows = []
    for frame in range(count):
        sampled_index = frame // 10
        rows.append({
            'frame_id': frame,
            'simulation_time': frame * 0.05,
            'control': make_control(sampled_index),
            'ego': {'x': 1.0, 'y': 2.0, 'yaw': 0.0, 'speed': 5.0},
            'traj': [[float(frame + step), float(step)] for step in range(1, 7)],
            'target_point': [10.0, 0.0],
            'next_target_point': [20.0, 1.0],
            'source': 'carla_autopilot',
        })
    (autopilot / 'expert.jsonl').write_text(
        '\n'.join(json.dumps(row, ensure_ascii=False) for row in rows) + '\n',
        encoding='utf-8')
    cameras = autopilot / 'cameras' / 'front'
    cameras.mkdir(parents=True, exist_ok=True)
    for frame in range(0, count, 10):
        (cameras / ('%09d.jpg' % frame)).write_bytes(b'fake-jpg')
    (autopilot / 'raw').mkdir(exist_ok=True)
    return autopilot / 'expert.jsonl'


def read_jsonl(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text(encoding='utf-8').splitlines()
            if line.strip()]


def write_dummy_pt(path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(b'fake-pt')


class BuildAutomotIndexTest(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.expert = write_case(
            self.root, '0001-S1-0001', 'S1',
            'cases/S1/Town01/junction_0026/L1/clear_day/none/seed_0000')
        self.out = self.root / 'index.jsonl'
        self.features = self.root / 'automot_features'
        self.features.mkdir(exist_ok=True)

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def convert(self, **kwargs) -> dict:
        defaults = dict(stride=10, history_frames=4, feature_dir=str(self.features))
        defaults.update(kwargs)
        return bi.convert([str(self.expert)], str(self.out), **defaults)

    def test_index_fields_and_history_window(self) -> None:
        for frame in (0, 10, 20, 30, 40, 50, 60, 70, 80, 90):
            write_dummy_pt(self.features / pf.output_name('S1-0001', frame))
        stats = self.convert()
        rows = read_jsonl(self.out)
        self.assertEqual(stats['kept'], 7)  # anchor 30..90，共 10 个采样点
        self.assertEqual(len(rows), 7)
        first = rows[0]
        self.assertTrue(SFT_KEYS <= set(first))
        self.assertTrue(OFFICIAL_KEYS <= set(first))
        self.assertTrue(USER_KEYS <= set(first))
        self.assertTrue(META_KEYS <= set(first))

        self.assertEqual(first['history_frames'], [0, 10, 20, 30])
        self.assertEqual(first['transfuser_feature_frame'], 30)
        self.assertEqual(first['source_frame'], 30)
        self.assertEqual(first['bev_encoder_feature_frame'], '0030')
        self.assertTrue(first['transfuser_feature'].endswith('_frame_000000030.pt'))
        self.assertEqual(first['bev_feature'], first['transfuser_feature'])
        self.assertEqual(first['bev_encoder_feature'], first['transfuser_feature'])
        self.assertEqual(len(first['image']), 4)
        self.assertEqual(len(first['front']), 1)
        self.assertEqual(first['traj'], [[float(30 + s), float(s)] for s in range(1, 7)])
        self.assertEqual(first['trajectory'], [v for p in first['traj'] for v in p])
        self.assertEqual(first['prompt'], build_prompt(
            5.0, [10.0, 0.0], [20.0, 1.0]))
        self.assertEqual(first['case_id'], 'S1-0001')
        self.assertEqual(first['scene'], 'S1')
        self.assertEqual(first['weather'], 'clear_day')
        self.assertEqual(first['route_sha256'], 'hash-S1-0001')
        self.assertEqual(first['source'], 'carla_autopilot')
        self.assertEqual(first['id'], 'S1-0001/30')
        self.assertEqual(stats['matched_features'], 7)
        self.assertEqual(stats['missing_features'], 0)

    def test_token_mapping_and_future_meta_actions(self) -> None:
        rows = self.convert() and read_jsonl(self.out)
        # 采样点 0/1/2/3 → accelerate/stop/right/left；anchor 30 是采样点 3
        self.assertEqual(rows[0]['decision_token'], 'left, left, left')
        self.assertEqual(rows[1]['decision_token'], 'constant, constant, constant')
        self.assertEqual(rows[0]['meta_action_tokens'],
                         ['constant', 'constant', 'constant'])
        controls = {i: make_control(i) for i in range(4)}
        self.assertEqual(decision_token(controls[0]), 'accelerate, accelerate, accelerate')
        self.assertEqual(decision_token(controls[1]), 'stop, stop, stop')
        self.assertEqual(decision_token(controls[2]), 'right, right, right')
        self.assertEqual(decision_token(controls[3]), 'left, left, left')
        self.assertEqual(rows[0]['conversations'][0]['from'], 'human')
        self.assertEqual(rows[0]['conversations'][0]['value'].count('<image>'), 4)
        self.assertIn('<bev>', rows[0]['conversations'][0]['value'])
        self.assertEqual(rows[0]['conversations'][1]['value'],
                         rows[0]['decision_token'])

    def test_stride_and_short_history(self) -> None:
        stats = self.convert(stride=5)
        rows = read_jsonl(self.out)
        self.assertEqual(rows[0]['history_frames'], [0, 5, 10, 15])
        self.assertEqual(rows[0]['transfuser_feature_frame'], 15)
        self.assertEqual(rows[1]['history_frames'], [5, 10, 15, 20])
        self.assertEqual(stats['sampled'], 20)
        self.assertEqual(stats['kept'], 17)

        stats = self.convert(stride=100)
        self.assertEqual(stats['kept'], 0)
        self.assertEqual(stats['skipped']['short_history'], 1)

    def test_missing_feature_is_null_and_warns(self) -> None:
        buffer = io.StringIO()
        with contextlib.redirect_stdout(buffer):
            stats = self.convert()
        rows = read_jsonl(self.out)
        self.assertTrue(all(row['transfuser_feature'] is None for row in rows))
        self.assertTrue(all(row['bev_encoder_feature'] is None for row in rows))
        self.assertEqual(stats['missing_features'], 7)
        self.assertIn('[WARN]', buffer.getvalue())
        self.assertIn('frame=30', buffer.getvalue())
        # 绝不写占位 .pt
        self.assertEqual(list(self.features.glob('*.pt')), [])

    def test_splits_and_scene_groups(self) -> None:
        other = write_case(
            self.root, '0002-S2-0002', 'S2',
            'cases/S2/Town02/junction_0027/L1/wet_night/tl_red/ped_2/seed_0001')
        for case in ('S1-0001', 'S2-0002'):
            for frame in range(0, 100, 10):
                write_dummy_pt(self.features / pf.output_name(case, frame))

        stats = bi.convert([str(self.expert), str(other)], str(self.out),
                           stride=10, history_frames=4,
                           feature_dir=str(self.features),
                           train_ratio=0.7, val_ratio=0.3, test_ratio=0.0,
                           group_by_scene=True, seed=7)
        self.assertEqual(stats['kept'], 14)
        names = {Path(path).name for path in stats['outputs']}
        self.assertIn('index.jsonl', names)
        self.assertIn('index.train.jsonl', names)
        self.assertIn('index.val.jsonl', names)
        self.assertIn('index.S1.jsonl', names)
        self.assertIn('index.S2.jsonl', names)
        self.assertIn('index.S1.train.jsonl', names)
        self.assertIn('index.S2.val.jsonl', names)
        self.assertNotIn('index.test.jsonl', names)

        all_rows = read_jsonl(self.out)
        train = read_jsonl(self.out.with_name('index.train.jsonl'))
        val = read_jsonl(self.out.with_name('index.val.jsonl'))
        self.assertEqual(len(all_rows), len(train) + len(val))
        self.assertEqual({r['id'] for r in train} & {r['id'] for r in val}, set())
        s1 = read_jsonl(self.out.with_name('index.S1.jsonl'))
        s2 = read_jsonl(self.out.with_name('index.S2.jsonl'))
        self.assertEqual(len(s1), 7)
        self.assertEqual(len(s2), 7)
        self.assertEqual(s2[0]['weather'], 'wet_night')
        self.assertEqual(s2[0]['traffic_light'], 'tl_red')
        self.assertEqual(s2[0]['pedestrian'], 'ped_2')

    def test_feature_matcher_by_frame_and_case(self) -> None:
        write_dummy_pt(self.features / pf.output_name('S1-0001', 30))
        matcher = bi.FeatureMatcher([], str(self.features))
        path, ambiguous = matcher.match('S1-0001', 30)
        self.assertIsNotNone(path)
        self.assertFalse(ambiguous)
        self.assertEqual(bi._frame_from_name(path), 30)
        self.assertIsNone(matcher.match('S1-0001', 40)[0])

    def test_precompute_dry_run_plans_without_torch(self) -> None:
        out = self.root / 'features'
        stats = pf.convert([str(self.expert)], str(out), stride=10,
                           history_frames=4, dry_run=True)
        self.assertEqual(stats['windows'], 7)
        self.assertTrue(stats['dry_run'])
        self.assertEqual(len(stats['outputs']), 7)
        self.assertFalse(out.exists())
        self.assertEqual(pf.output_name('S1-0001', 30),
                         'S1-0001_frame_000000030.pt')


if __name__ == '__main__':
    unittest.main()
