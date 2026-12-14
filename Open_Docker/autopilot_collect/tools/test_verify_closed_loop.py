# -*- coding: utf-8 -*-
"""单测：合成 run-dir 验证闭环验收的 PASS / FAIL / null 处理。

不跑仿真、不连工作站：全部用临时目录里的假产物；health 用 mock 的 urlopen。
"""
from __future__ import annotations

import contextlib
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

TOOLS_DIR = Path(__file__).resolve().parent
COLLECT_DIR = TOOLS_DIR.parent
sys.path.insert(0, str(COLLECT_DIR))

import verify_closed_loop as vcl  # noqa: E402

TEMP_ROOT = Path('/tmp/opencode')
if not TEMP_ROOT.is_dir():
    TEMP_ROOT = None


def _write_json(path: Path, payload) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2),
                    encoding='utf-8')


def _write_jsonl(path: Path, rows) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text('\n'.join(json.dumps(r, ensure_ascii=False) for r in rows) + '\n',
                    encoding='utf-8')


def _make_control(kind: str = 'valid') -> dict:
    control = {'throttle': 0.4, 'brake': 0.0, 'steer': 0.1,
               'reverse': False, 'hand_brake': False}
    if kind == 'six_keys':
        control['horn'] = True
    elif kind == 'bad_range':
        control['throttle'] = 1.5
    elif kind == 'bad_type':
        control['reverse'] = 'false'
    return control


def make_run_dir(root: Path, *, status='passed', runner_return=True,
                 bev_source='ivfc_bev_live', control_kind='valid',
                 with_report=True, with_controls=True, with_events=True,
                 with_safety=True, with_agent_log=True,
                 frames=5, summary_weights=None) -> Path:
    """造一个迷你闭环输出目录，返回 run-dir 路径。"""
    run_dir = root / 'closed_loop_run'
    case_dir = run_dir / '0001-S1-0001'
    (case_dir / 'algorithm_output').mkdir(parents=True, exist_ok=True)
    (case_dir / 'evaluation' / 'case').mkdir(parents=True, exist_ok=True)

    if with_report:
        _write_json(case_dir / 'report.json', {
            'status': 'completed',
            'case': 'S1-0001',
            'driving': {
                'case_id': 'S1-0001',
                'status': status,
                'runner_return': runner_return,
            },
        })
    if with_controls:
        _write_jsonl(case_dir / 'evaluation' / 'case' / 'controls.jsonl', [
            {
                'frame_id': 100 + i,
                'simulation_time': round(i * 0.05, 4),
                'requested_control': _make_control(control_kind),
            }
            for i in range(frames)
        ])
    if with_events:
        rows = [
            {'type': 'reset', 'frame_id': 0, 'bev_shape': [6, 256, 256]},
        ]
        for i in range(frames):
            rows.append({
                'type': 'step',
                'frame_id': 100 + i,
                'simulation_time': round(i * 0.05, 4),
                'bev_source': bev_source,
                'ivfc_bev': {'shape': [6, 256, 256]},
                'telemetry': {'source': 'remote', 'bev_source': bev_source},
            })
        if with_safety:
            rows.extend([
                {'type': 'safety_layer', 'source': 'safety_layer',
                 'frame_id': 101, 'applied': True, 'reason': 'ttc'},
                {'type': 'safety_layer', 'source': 'safety_layer',
                 'frame_id': 103, 'applied': False, 'reason': ''},
            ])
        _write_jsonl(case_dir / 'algorithm_output' / 'agent_events.jsonl', rows)
    if with_agent_log:
        (case_dir / 'agent.log').write_text(
            '\n'.join('step=%d source=remote bev=%s throttle=0.4'
                      % (i, bev_source) for i in range(frames)) + '\n',
            encoding='utf-8')
    if summary_weights is not None:
        _write_json(run_dir / 'closed_loop_summary.json',
                    {'weights_source': summary_weights})
    return run_dir


class FakeResponse:
    """模拟 urllib 的响应上下文管理器。"""

    def __init__(self, payload: dict) -> None:
        self._data = json.dumps(payload).encode('utf-8')

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False

    def read(self) -> bytes:
        return self._data


class VerifyClosedLoopTest(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory(prefix='verify-loop-', dir=TEMP_ROOT)
        self.root = Path(self._tmp.name)
        self.addCleanup(self._tmp.cleanup)

    def _analyze(self, run_dir: Path, **kwargs):
        return vcl.analyze(run_dir, **kwargs)

    def test_pass_synthetic(self):
        """完整合法产物 → PASS，指标齐全，null 项给出 warning。"""
        run_dir = make_run_dir(self.root)
        result = self._analyze(run_dir)

        self.assertEqual(result['verdict'], 'PASS')
        self.assertTrue(result['passed'])
        self.assertEqual(result['reasons'], [])
        m = result['metrics']
        self.assertEqual(m['driving_status'], 'passed')
        self.assertEqual(m['steps'], 5)
        self.assertEqual(m['fps'], 20.0)
        self.assertEqual(m['bev_source'], 'ivfc_bev_live')
        self.assertTrue(m['control_fields_valid'])
        self.assertEqual(m['control_invalid'], 0)
        # 2 条安全层事件中只有 1 条 applied=true，才计为一次介入。
        self.assertEqual(m['safety_layer_interventions'], 1)
        self.assertEqual(m['bev_shape'], [6, 256, 256])
        # 本地产物没有官方指标、没有 health → 必须 null 且告警。
        self.assertEqual(m['official_metrics'],
                         {'DS': None, 'RC': None, 'IS': None, 'SR': None})
        self.assertIsNone(m['weights_source'])
        joined = '\n'.join(result['warnings'])
        self.assertIn('DS/RC/IS/SR', joined)
        self.assertIn('weights_source=null', joined)

    def test_fail_on_wrong_bev_source(self):
        """BEV 来源降级 → FAIL，原因写明期望值。"""
        run_dir = make_run_dir(self.root, bev_source='lidar_bev')
        result = self._analyze(run_dir)
        self.assertEqual(result['verdict'], 'FAIL')
        self.assertTrue(any('bev_source=lidar_bev' in r for r in result['reasons']))

    def test_fail_on_invalid_controls(self):
        """多键 / 越界 / 错类型都算控制非法 → FAIL。"""
        for kind, keyword in (('six_keys', 'extra=horn'),
                              ('bad_range', 'throttle:range'),
                              ('bad_type', 'reverse:type')):
            with self.subTest(kind=kind):
                run_dir = make_run_dir(self.root / kind, control_kind=kind)
                result = self._analyze(run_dir)
                self.assertEqual(result['verdict'], 'FAIL')
                self.assertFalse(result['metrics']['control_fields_valid'])
                self.assertEqual(result['metrics']['control_invalid'], 5)
                violations = result['metrics']['control_violations']
                self.assertTrue(any(keyword in problem
                                    for v in violations for problem in v['problems']))

    def test_fail_null_handling(self):
        """report / controls / events 全缺失 → 全部 null，不伪造且判 FAIL。"""
        run_dir = make_run_dir(self.root, with_report=False,
                               with_controls=False, with_events=False,
                               with_agent_log=False)
        result = self._analyze(run_dir)
        m = result['metrics']
        self.assertEqual(result['verdict'], 'FAIL')
        self.assertEqual(len(result['reasons']), 3)
        self.assertIsNone(m['driving_status'])
        self.assertIsNone(m['steps'])
        self.assertIsNone(m['fps'])
        self.assertIsNone(m['bev_source'])
        self.assertIsNone(m['weights_source'])
        self.assertIsNone(m['control_fields_valid'])
        self.assertIsNone(m['safety_layer_interventions'])
        self.assertEqual(m['official_metrics'],
                         {'DS': None, 'RC': None, 'IS': None, 'SR': None})
        joined = '\n'.join(result['warnings'])
        for token in ('driving.status 缺失', 'bev_source 无可读取证信号',
                      '没有可解析的 5 字段控制记录', '安全层介入次数无遥测/事件来源',
                      '步数或 fps 无法', '官方 DS/RC/IS/SR'):
            self.assertIn(token, joined)

    def test_runner_return_fallback(self):
        """status 缺失但 runner_return=true 可兜底；显式失败状态不能兜底。"""
        run_dir = make_run_dir(self.root / 'fallback', status=None,
                               runner_return=True)
        result = self._analyze(run_dir)
        self.assertEqual(result['verdict'], 'PASS')
        self.assertTrue(any('runner_return=true 作为兜底' in w
                            for w in result['warnings']))

        bad = make_run_dir(self.root / 'explicit-fail', status='failed',
                           runner_return=True)
        result = self._analyze(bad)
        self.assertEqual(result['verdict'], 'FAIL')
        self.assertTrue(any('显式失败状态' in w for w in result['warnings']))

    def test_health_query_is_optional_and_readonly(self):
        """不传 health-url 不发请求；传入时 GET 结果/失败都正确处理。"""
        run_dir = make_run_dir(self.root)
        with mock.patch.object(vcl.urllib.request, 'urlopen') as urlopen:
            result = self._analyze(run_dir)
            urlopen.assert_not_called()
        self.assertIsNone(result['metrics']['weights_source'])

        with mock.patch.object(vcl.urllib.request, 'urlopen',
                               return_value=FakeResponse({
                                   'ok': True,
                                   'weights_source': 'lora+bev_adapter',
                                   'bev_shape': [6, 256, 256],
                               })) as urlopen:
            result = self._analyze(
                run_dir, health_url='http://192.168.50.2:50052/health')
            urlopen.assert_called_once()
            args, kwargs = urlopen.call_args
            self.assertEqual(args[0], 'http://192.168.50.2:50052/health')
            self.assertEqual(kwargs['timeout'], 3.0)
        self.assertEqual(result['metrics']['weights_source'], 'lora+bev_adapter')
        self.assertEqual(result['metrics']['weights_source_source'], 'health')
        self.assertEqual(result['metrics']['bev_shape'], [6, 256, 256])
        self.assertEqual(result['verdict'], 'PASS')

        with mock.patch.object(vcl.urllib.request, 'urlopen',
                               side_effect=OSError('unreachable')):
            result = self._analyze(
                run_dir, health_url='http://192.168.50.2:50052/health')
        self.assertIsNone(result['metrics']['weights_source'])
        self.assertTrue(any('health 查询失败' in w for w in result['warnings']))

    def test_bev_source_falls_back_to_agent_log(self):
        """agent_events 缺 bev_source 时从 agent.log 的 bev= 读取。"""
        run_dir = make_run_dir(self.root / 'log-fallback', with_events=False)
        result = self._analyze(run_dir)
        self.assertEqual(result['metrics']['bev_source'], 'ivfc_bev_live')
        self.assertEqual(result['metrics']['bev_source_source'], 'agent.log')
        self.assertIsNone(result['metrics']['safety_layer_interventions'])

    def test_cli_writes_only_verdict(self):
        """main() 成功/失败均写 closed_loop_verdict.json，且不动其它产物。"""
        run_dir = make_run_dir(self.root / 'cli-pass')
        before = {str(p.relative_to(run_dir)) for p in run_dir.rglob('*')}
        stdout = io.StringIO()
        with contextlib.redirect_stdout(stdout):
            rc = vcl.main(['--run-dir', str(run_dir)])
        self.assertEqual(rc, 0)
        self.assertIn('判定 : PASS', stdout.getvalue())
        verdict_path = run_dir / 'closed_loop_verdict.json'
        after = {str(p.relative_to(run_dir)) for p in run_dir.rglob('*')}
        self.assertEqual(after - before, {'closed_loop_verdict.json'})
        payload = json.loads(verdict_path.read_text(encoding='utf-8'))
        self.assertEqual(payload['verdict'], 'PASS')
        self.assertEqual(payload['metrics']['steps'], 5)

        bad = make_run_dir(self.root / 'cli-fail', bev_source='ivfc_bev_pt')
        with contextlib.redirect_stdout(io.StringIO()):
            rc = vcl.main(['--run-dir', str(bad)])
        self.assertEqual(rc, 1)
        payload = json.loads((bad / 'closed_loop_verdict.json').read_text(
            encoding='utf-8'))
        self.assertEqual(payload['verdict'], 'FAIL')
        self.assertTrue(payload['reasons'])

    def test_bad_run_dir_is_usage_error(self):
        self.assertEqual(vcl.main(['--run-dir', str(self.root / 'missing')]), 2)


if __name__ == '__main__':
    unittest.main(verbosity=2)
