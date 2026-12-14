# -*- coding: utf-8 -*-
"""convert_autopilot_sft / autopilot_data_stats 的单元测试（纯合成数据，不跑仿真）。"""
from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np

TOOLS_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(TOOLS_DIR))

import autopilot_data_stats as stats  # noqa: E402
import convert_autopilot_sft as ca  # noqa: E402
import meta_action_tokens as ma  # noqa: E402
from ivfc_agent.models.prompt import build_prompt  # noqa: E402

OUTPUT_KEYS = {'prompt', 'decision_token', 'traj', 'bev_feature', 'source_frame',
               'case_id', 'route_sha256', 'source'}


_MISSING = object()


def row(frame: int, throttle: float = 0.8, steer: float = 0.0, brake: float = 0.0,
        speed: float = 8.0, case: str | None = None,
        route: str | None = None, traj=_MISSING, control=_MISSING, ego=_MISSING) -> dict:
    out = {
        'frame_id': frame,
        'simulation_time': frame * 0.1,
        'control': control if control is not _MISSING else {
            'throttle': throttle, 'brake': brake, 'steer': steer,
            'reverse': False, 'hand_brake': False,
        },
        'ego': ego if ego is not _MISSING else {
            'x': 1.0, 'y': 2.0, 'yaw': 0.0, 'speed': speed,
        },
        'traj': traj if traj is not _MISSING else [[float(i), 0.0] for i in range(1, 7)],
        'target_point': [10.0, 0.0],
        'next_target_point': [20.0, 1.0],
        'source': 'carla_autopilot',
    }
    if case is not None:
        out['case_id'] = case
    if route is not None:
        out['route_sha256'] = route
    return out


def write_jsonl(path: Path, rows: list[dict]) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text('\n'.join(json.dumps(r, ensure_ascii=False) for r in rows) + '\n',
                    encoding='utf-8')
    return path


def read_jsonl(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text(encoding='utf-8').splitlines() if line]


class ConvertAutopilotSftTest(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def test_output_fields_and_values(self) -> None:
        src = write_jsonl(self.root / 'expert.jsonl', [
            row(7, case='S1-0001', route='abc123'),
        ])
        out = self.root / 'sft.jsonl'
        report = ca.convert([str(src)], str(out))

        rows = read_jsonl(out)
        self.assertEqual(len(rows), 1)
        self.assertEqual(set(rows[0]), OUTPUT_KEYS)
        item = rows[0]
        self.assertEqual(item['prompt'], build_prompt(
            8.0, np.asarray([10.0, 0.0], dtype=np.float32),
            np.asarray([20.0, 1.0], dtype=np.float32)))
        self.assertEqual(item['decision_token'], 'accelerate, accelerate, accelerate')
        self.assertEqual(item['traj'], [[float(i), 0.0] for i in range(1, 7)])
        self.assertIsNone(item['bev_feature'])
        self.assertEqual(item['source_frame'], 7)
        self.assertEqual(item['case_id'], 'S1-0001')
        self.assertEqual(item['route_sha256'], 'abc123')
        self.assertEqual(item['source'], 'carla_autopilot')
        self.assertEqual(report['kept'], 1)
        self.assertEqual(report['total'], 1)

    def test_filtering_bad_rows(self) -> None:
        good = row(1, case='S1-0001')
        rows = [
            good,
            row(2, case='S1-0001', traj=[[0.0, 0.0]] * 5),              # 航点数不对
            row(3, case='S1-0001', traj=[[0.0]] * 6),                   # 点维度不对
            row(4, case='S1-0001', control={'brake': 0.0, 'steer': 0.0}),  # 控制缺字段
            row(5, case='S1-0001', control=None),                       # 控制缺失
            row(6, case='S1-0001', ego={'speed': -1.0}),                 # 负速度
            row(7, case='S1-0001', ego={'speed': 61.0}),                 # 超速
            row(8, case='S1-0001') | {'ego': None},  # ego 缺失
        ]
        path = write_jsonl(self.root / 'mixed.jsonl', rows)
        with open(path, 'a', encoding='utf-8') as f:
            f.write('{not json}\n')

        out = self.root / 'sft.jsonl'
        report = ca.convert([str(path)], str(out))
        self.assertEqual([r['source_frame'] for r in read_jsonl(out)], [1])
        skipped = report['skipped']
        self.assertEqual(skipped['bad_traj'], 2)
        self.assertEqual(skipped['missing_control'], 2)
        self.assertEqual(skipped['bad_speed'], 3)
        self.assertEqual(skipped['bad_json'], 1)
        self.assertEqual(report['kept'], 1)
        self.assertEqual(report['total'], 9)

    def test_stride_and_max_samples(self) -> None:
        src = write_jsonl(self.root / 'expert.jsonl',
                          [row(i, case='S1-0001') for i in range(10)])
        out = self.root / 'sft.jsonl'
        report = ca.convert([str(src)], str(out), stride=3)
        self.assertEqual([r['source_frame'] for r in read_jsonl(out)], [0, 3, 6, 9])
        self.assertEqual(report['skipped']['stride'], 6)

        report = ca.convert([str(src)], str(out), max_samples=2)
        self.assertEqual([r['source_frame'] for r in read_jsonl(out)], [0, 1])
        self.assertEqual(report['kept'], 2)
        self.assertEqual(report['skipped']['max_samples'], 8)

    def test_dedup_by_case_and_frame(self) -> None:
        a = write_jsonl(self.root / 'a.jsonl', [
            row(1, case='S1-0001'), row(2, case='S1-0001'),
        ])
        b = write_jsonl(self.root / 'b.jsonl', [
            row(2, case='S1-0001'), row(3, case='S1-0001'),
            row(1, case='S2-0002'),
        ])
        out = self.root / 'sft.jsonl'
        report = ca.convert([str(a), str(b)], str(out))
        kept = read_jsonl(out)
        self.assertEqual([(r['case_id'], r['source_frame']) for r in kept], [
            ('S1-0001', 1), ('S1-0001', 2), ('S1-0001', 3), ('S2-0002', 1),
        ])
        self.assertEqual(report['skipped']['duplicate'], 1)
        self.assertEqual(report['cases'], {'S1-0001': 3, 'S2-0002': 1})

    def test_multi_file_glob_and_run_root_manifest(self) -> None:
        files = []
        for name, case, route in (('runA', 'S1-0001', 'hash-a'),
                                  ('runB', 'S2-0002', 'hash-b')):
            autopilot = (self.root / name / ('0001-' + case)
                         / 'evaluation' / 'case' / 'autopilot')
            autopilot.mkdir(parents=True)
            (autopilot / 'manifest.json').write_text(json.dumps({
                'case_id': case, 'route_sha256': route, 'source': 'carla_autopilot',
            }), encoding='utf-8')
            files.append(write_jsonl(autopilot / 'expert.jsonl', [row(i) for i in range(2)]))

        out = self.root / 'sft.jsonl'
        report = ca.convert([str(self.root / 'runA'), str(self.root / 'runB')], str(out))
        rows = read_jsonl(out)
        self.assertEqual(len(rows), 4)
        self.assertEqual({r['case_id'] for r in rows}, {'S1-0001', 'S2-0002'})
        self.assertEqual({r['route_sha256'] for r in rows}, {'hash-a', 'hash-b'})
        self.assertEqual(len(report['inputs']), 2)

        # glob 与显式多文件应得到相同合并结果（行内 case_id 覆盖清单）
        glob_out = self.root / 'glob.jsonl'
        ca.convert([str(self.root / 'run*' / '*' / 'evaluation' / 'case'
                        / 'autopilot' / 'expert.jsonl')], str(glob_out))
        self.assertEqual(read_jsonl(glob_out), rows)

        explicit_out = self.root / 'explicit.jsonl'
        ca.convert([str(p) for p in files], str(explicit_out))
        self.assertEqual(read_jsonl(explicit_out), rows)

    def test_decision_distribution(self) -> None:
        src = write_jsonl(self.root / 'expert.jsonl', [
            row(1, throttle=0.9),
            row(2, throttle=0.0, brake=0.9),
            row(3, throttle=0.0, steer=0.5),
            row(4, throttle=0.0, steer=-0.5),
            row(5, throttle=0.1),
        ])
        out = self.root / 'sft.jsonl'
        report = ca.convert([str(src)], str(out))
        self.assertEqual(report['decisions'], {
            'accelerate, accelerate, accelerate': 1,
            'stop, stop, stop': 1,
            'right, right, right': 1,
            'left, left, left': 1,
            'constant, constant, constant': 1,
        })

    def test_meta_actions_switch_and_vocab_output(self) -> None:
        straight = [[2.25 * i, 0.0] for i in range(1, 7)]
        turning = [[2.25 * i, 0.0 if i < 3 else 0.3 * (i - 2)] for i in range(1, 7)]
        src = write_jsonl(self.root / 'expert.jsonl', [
            row(1, speed=4.5, traj=straight),
            row(2, speed=4.5, traj=turning),
        ])
        out = self.root / 'sft.jsonl'
        vocab_path = self.root / 'vocab' / 'decision_vocab.json'

        # 默认仍走旧的 control 三段式，保持向后兼容
        ca.convert([str(src)], str(out))
        self.assertEqual([r['decision_token'] for r in read_jsonl(out)],
                         ['accelerate, accelerate, accelerate'] * 2)

        report = ca.convert([str(src)], str(out), meta_actions=True,
                            decision_vocab_out=str(vocab_path))
        tokens = [r['decision_token'] for r in read_jsonl(out)]
        self.assertEqual(tokens[0],
                         'constant+straight, constant+straight, constant+straight')
        self.assertEqual(tokens[1],
                         'constant+straight, constant+right, constant+right')
        self.assertEqual(set(report['decisions']), set(tokens))
        vocab = json.loads(vocab_path.read_text(encoding='utf-8'))
        self.assertEqual(len(vocab), 1728)
        self.assertTrue(all(token in vocab for token in tokens))
        self.assertEqual([r['source'] for r in read_jsonl(out)],
                         ['carla_autopilot'] * 2)

    def test_meta_actions_uses_traj_not_control(self) -> None:
        # control 全踩油门，但轨迹在减速：meta 映射应忠实于轨迹
        slowing = [[2.25 * i if i <= 4 else 9.0 + (i - 4), 0.0]
                   for i in range(1, 7)]
        src = write_jsonl(self.root / 'expert.jsonl', [
            row(1, speed=2.5, throttle=1.0, traj=slowing),
        ])
        out = self.root / 'sft.jsonl'
        ca.convert([str(src)], str(out), meta_actions=True)
        self.assertEqual(read_jsonl(out)[0]['decision_token'], ma.decision_token(
            slowing, 2.5, {'throttle': 1.0, 'brake': 0.0, 'steer': 0.0}))

    def test_stats_on_converted_output(self) -> None:
        src = write_jsonl(self.root / 'expert.jsonl', [
            row(i, speed=5.0 + i, case='S1-0001') for i in range(4)
        ])
        out = self.root / 'sft.jsonl'
        ca.convert([str(src)], str(out))
        summary = stats.summarize(str(out))
        self.assertEqual(summary['rows'], 4)
        self.assertEqual(summary['decisions'], {'accelerate, accelerate, accelerate': 4})
        self.assertEqual(summary['cases'], {'S1-0001': 4})
        self.assertAlmostEqual(summary['curvature']['straight_ratio'], 100.0)
        self.assertAlmostEqual(summary['speed']['min'], 5.0)
        self.assertAlmostEqual(summary['speed']['max'], 8.0)

        turning = stats.curvature_stats([
            {'traj': [[0.0, 0.0], [2.0, 0.0], [3.0, 1.0], [3.0, 3.0],
                      [1.0, 4.0], [-1.0, 4.0]]},
        ])
        self.assertEqual(turning['valid_traj'], 1)
        self.assertGreater(turning['abs_turn_p90'], 45.0)
        self.assertLess(turning['straight_ratio'], 50.0)


if __name__ == '__main__':
    unittest.main()
