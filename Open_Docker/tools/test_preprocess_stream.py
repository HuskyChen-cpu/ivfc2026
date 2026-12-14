# -*- coding: utf-8 -*-
"""Phase 1 Task 1.3 单测：合成小数据验证参数拼接 / 统计逻辑 / dry-run。

不跑真实预处理、不需要 torch、不连工作站：只造假 npz / 假 jpg 路径，
并直接调用 preprocess_stream.sh 的 DRY_RUN 模式确认它不写盘。
"""
from __future__ import annotations

import contextlib
import io
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np

TOOLS_DIR = Path(__file__).resolve().parent
OPEN_DOCKER = TOOLS_DIR.parent
SCRIPT = OPEN_DOCKER / 'autopilot_collect' / 'preprocess_stream.sh'
sys.path.insert(0, str(TOOLS_DIR))

import precompute_automot_features as pf  # noqa: E402
import preprocess_stream_utils as utils  # noqa: E402


def make_synthetic_case(root: Path, frames: int = 45) -> tuple[Path, Path]:
    """造一个迷你的 autopilot 采集目录（帧号 0,10,...,440）。"""
    case_dir = root / 'runs' / 'case001' / 'evaluation' / 'case'
    autopilot = case_dir / 'autopilot'
    (autopilot / 'raw').mkdir(parents=True)
    (autopilot / 'cameras' / 'front').mkdir(parents=True)
    (case_dir / 'case.json').write_text(json.dumps({
        'case_id': 'S1-0001', 'scene': 'S1',
        'path': 'cases/S1/Town01/junction/L1/clear_day/none/seed_0000',
    }), encoding='utf-8')
    (autopilot / 'manifest.json').write_text(
        json.dumps({'source': 'carla_autopilot', 'frames': frames}),
        encoding='utf-8')

    rows = []
    for index in range(frames):
        frame = index * 10
        rows.append({
            'frame_id': frame,
            'simulation_time': frame * 0.05,
            'control': {'throttle': 0.5, 'brake': 0.0, 'steer': 0.0,
                        'reverse': False, 'hand_brake': False},
            'ego': {'x': 1.0, 'y': 2.0, 'yaw': 0.0, 'speed': 5.0},
            'traj': [[float(frame + step), float(step)] for step in range(1, 7)],
            'target_point': [10.0, 0.0],
            'next_target_point': [20.0, 0.0],
            'source': 'carla_autopilot',
        })
        # 假 npz：只放极小数组，验证路径而不做真实 BEV 计算
        np.savez(autopilot / 'raw' / ('%09d.npz' % frame),
                 lidar=np.zeros((2, 3), dtype=np.float32))
        (autopilot / 'cameras' / 'front' / ('%09d.jpg' % frame)).write_bytes(
            b'fake-jpg')
    expert = autopilot / 'expert.jsonl'
    expert.write_text('\n'.join(json.dumps(row) for row in rows) + '\n'
                      + 'not-json\n'
                      + json.dumps({'frame_id': None}) + '\n',
                      encoding='utf-8')
    return expert, autopilot


def make_full_index(path: Path) -> None:
    """造 build_automot_index.py 风格的完整索引（含可跳过行）。"""
    rows = [
        {'bev_feature': 'S1-0001_frame_000000030.pt',
         'decision_token': 'stop, stop, stop',
         'history_frames': [0, 10, 20, 30], 'prompt': 'x' * 200},
        {'bev_feature': 'S1-0001_frame_000000040.pt',
         'decision_token': 'accelerate, accelerate, accelerate',
         'history_frames': [10, 20, 30, 40], 'prompt': 'y' * 200},
        {'bev_feature': None, 'decision_token': 'stop, stop, stop',
         'history_frames': [0, 10, 20, 30]},
        {'bev_feature': 'missing-label.pt',
         'decision_token': 'unknown, unknown, unknown',
         'history_frames': [0, 10, 20, 30]},
        {'bev_feature': 'bad-window.pt', 'decision_token': 'stop, stop, stop',
         'history_frames': 'oops'},
    ]
    path.write_text('\n'.join(json.dumps(row) for row in rows) + '\n\n',
                    encoding='utf-8')


def snapshot(root: Path) -> dict[str, tuple[int, int]]:
    """记录目录下所有文件的大小 / mtime，用于证明 dry-run 没写盘。"""
    return {
        str(path.relative_to(root)): (path.stat().st_size, path.stat().st_mtime_ns)
        for path in root.rglob('*') if path.is_file()
    }


class TestEstimate(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.tmp = tempfile.TemporaryDirectory(prefix='preprocess-stream-test-')
        cls.root = Path(cls.tmp.name)
        cls.expert, cls.autopilot = make_synthetic_case(cls.root)

    @classmethod
    def tearDownClass(cls) -> None:
        cls.tmp.cleanup()

    def test_count_expert_rows_ignores_bad_lines(self) -> None:
        counts = utils.count_expert_rows(str(self.expert), stride=10,
                                        history_frames=4)
        self.assertEqual(counts, {'rows': 45, 'sampled': 5, 'windows': 2})
        with self.assertRaises(ValueError):
            utils.count_expert_rows(str(self.expert), stride=0)

    def test_estimate_formula(self) -> None:
        result = utils.estimate(str(self.expert), stride=5, history_frames=4,
                                bev_size=128, history_h=128, history_w=256)
        self.assertEqual((result['rows'], result['sampled'], result['windows']),
                         (45, 9, 6))
        expected_per = 6 * 128 * 128 * 4 + 4 * 3 * 128 * 256 \
            + utils.TORCH_SAVE_OVERHEAD_BYTES
        self.assertEqual(result['bytes_per_feature'], expected_per)
        self.assertEqual(result['feature_bytes'], 6 * expected_per)
        self.assertEqual(result['jsonl_lines'], 6)

    def test_precompute_window_rule_matches_estimate(self) -> None:
        # 用假 npz / jpg 路径验证两个现有工具共用的抽帧/窗口口径（不读大文件）
        windows = pf.collect_windows([str(self.expert)], stride=10,
                                     history_frames=4)
        self.assertEqual(len(windows), 2)
        # stride=10 抽帧后锚点是第 4/5 个样本：原始帧号 300、400
        self.assertEqual([w['frame'] for w in windows], [300, 400])
        self.assertEqual(windows[0]['history_frames'], [0, 100, 200, 300])
        self.assertTrue((self.autopilot / 'raw' / '000000300.npz').is_file())
        self.assertTrue((self.autopilot / 'cameras' / 'front'
                         / '000000300.jpg').is_file())

    def test_estimate_cli_field(self) -> None:
        output = subprocess.run(
            [sys.executable, str(TOOLS_DIR / 'preprocess_stream_utils.py'),
             'estimate', '--expert', str(self.expert), '--stride', '5',
             '--bev-size', '128', '--history-h', '128', '--history-w', '256',
             '--field', 'feature_bytes'],
            capture_output=True, text=True, check=True).stdout.strip()
        expected = utils.estimate(str(self.expert), stride=5, bev_size=128,
                                  history_h=128, history_w=256)['feature_bytes']
        self.assertEqual(int(output), expected)


class TestSlim(unittest.TestCase):
    def test_slim_keeps_only_three_fields(self) -> None:
        with tempfile.TemporaryDirectory(prefix='preprocess-slim-') as name:
            root = Path(name)
            source = root / 'index.full.jsonl'
            target = root / 'index.jsonl'
            make_full_index(source)
            stats = utils.slim_rows(str(source), str(target))
            self.assertEqual(stats, {'kept': 2, 'bad_json': 0,
                                     'missing_feature': 1, 'unknown_label': 1,
                                     'bad_frame_window': 1})
            lines = [json.loads(line) for line in
                     target.read_text(encoding='utf-8').splitlines() if line]
            self.assertEqual(len(lines), 2)
            self.assertTrue(all(set(row) == {'feature', 'label_id',
                                             'frame_window'} for row in lines))
            vocab = utils.build_decision_vocab()
            self.assertEqual(lines[0]['label_id'],
                             vocab['stop, stop, stop'])
            self.assertEqual(lines[1]['label_id'],
                             vocab['accelerate, accelerate, accelerate'])
            self.assertEqual(lines[1]['frame_window'], [10, 20, 30, 40])
            self.assertNotIn('prompt', target.read_text(encoding='utf-8'))


class TestReport(unittest.TestCase):
    def test_human_bytes_units(self) -> None:
        self.assertEqual(utils.human_bytes(1024 ** 3), '1.00 GiB')
        self.assertEqual(utils.human_bytes(1024 ** 2), '1.00 MiB')
        self.assertEqual(utils.human_bytes(1024), '1.00 KiB')
        self.assertEqual(utils.human_bytes(12), '12 B')

    def test_ratio_and_gate(self) -> None:
        passed = utils.ratio_stats(6_756_000_000, 135_000_000, 43)
        self.assertTrue(passed['pass'])
        self.assertAlmostEqual(passed['percent'], 2.0, places=2)
        self.assertAlmostEqual(passed['ratio'], 50.044, places=2)
        failed = utils.ratio_stats(1_000_000, 100_000, 10)
        self.assertFalse(failed['pass'])  # 恰好 10% 不算达标
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            utils.report(1_000_000, 50_000, 10, estimated=True)
        self.assertIn('[PASS]', buf.getvalue())
        self.assertIn('compression:', buf.getvalue())
        buf.seek(0)
        buf.truncate(0)
        with contextlib.redirect_stdout(buf):
            utils.report(1_000_000, 150_000, 10)
        self.assertIn('[WARN]', buf.getvalue())
        with self.assertRaises(ValueError):
            utils.ratio_stats(0, 1, 0)


class TestShellDryRun(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.tmp = tempfile.TemporaryDirectory(prefix='preprocess-shell-test-')
        cls.root = Path(cls.tmp.name)
        cls.expert, cls.autopilot = make_synthetic_case(cls.root)
        cls.out_dir = cls.root / 'precomputed'

    @classmethod
    def tearDownClass(cls) -> None:
        cls.tmp.cleanup()

    def run_script(self, **overrides: str) -> subprocess.CompletedProcess:
        env = os.environ.copy()
        env.update({
            'EXPERT_JSONL': str(self.expert),
            'OUT_DIR': str(self.out_dir),
            'STRIDE': '5',
            'DRY_RUN': '1',
            'BEV_SIZE': '128',
            'HISTORY_H': '128',
            'HISTORY_W': '256',
            'PYTHONDONTWRITEBYTECODE': '1',
        })
        env.update(overrides)
        return subprocess.run(['bash', str(SCRIPT)], env=env,
                              capture_output=True, text=True)

    def test_dry_run_prints_commands_and_does_not_write(self) -> None:
        before = snapshot(self.root)
        proc = self.run_script()
        self.assertEqual(proc.returncode, 0, proc.stderr)
        out = proc.stdout
        # 参数拼接：stride / 输出目录 / bev / history-size / dry-run 标志
        self.assertIn('--stride 5', out)
        self.assertIn('--history-frames 4', out)
        self.assertIn('--bev-size 128', out)
        self.assertIn('128 256', out)
        self.assertIn('--dry-run', out)
        self.assertIn('precompute_automot_features.py', out)
        self.assertIn('build_automot_index.py', out)
        self.assertIn('--train-ratio 1', out)
        self.assertIn('--feature-dir', out)
        self.assertIn('preprocess_stream_utils.py slim', out)
        # 预估与验收
        self.assertIn('[estimate]', out)
        self.assertIn('[stats:estimated]', out)
        self.assertTrue('[PASS]' in out or '[WARN]' in out)
        self.assertIn('[DRY-RUN] 未创建/修改任何目录或文件', out)
        self.assertFalse(self.out_dir.exists())
        self.assertEqual(snapshot(self.root), before)

    def test_default_out_dir_uses_case_id(self) -> None:
        env = os.environ.copy()
        env.update({'EXPERT_JSONL': str(self.expert), 'DRY_RUN': '1',
                    'PYTHONDONTWRITEBYTECODE': '1'})
        env.pop('OUT_DIR', None)
        proc = subprocess.run(['bash', str(SCRIPT)], env=env,
                              capture_output=True, text=True)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn('data/precomputed/S1-0001', proc.stdout)
        self.assertFalse((OPEN_DOCKER / 'autopilot_collect' / 'data'
                          / 'precomputed' / 'S1-0001').exists())

    def test_invalid_inputs_fail(self) -> None:
        proc = self.run_script(STRIDE='0')
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn('STRIDE', proc.stderr)
        proc = self.run_script(EXPERT_JSONL=str(self.root / 'missing.jsonl'))
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn('expert.jsonl', proc.stderr)
        proc = self.run_script(DRY_RUN='2')
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn('DRY_RUN', proc.stderr)


if __name__ == '__main__':
    unittest.main()
