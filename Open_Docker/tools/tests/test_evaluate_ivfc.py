# -*- coding: utf-8 -*-
"""evaluate_ivfc 的单元测试：解析、缺失字段、jerk、批量/session 输入。"""
from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

TOOLS_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(TOOLS_DIR))

import evaluate_ivfc as ev  # noqa: E402


def write_json(path: Path, obj: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, ensure_ascii=False), encoding='utf-8')


def write_jsonl(path: Path, rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text('\n'.join(json.dumps(r) for r in rows) + '\n', encoding='utf-8')


def control_row(index: int, throttle: float = 0.0, brake: float = 0.0,
                steer: float = 0.0, dt: float = 0.05) -> dict:
    return {
        'frame_id': index,
        'simulation_time': round(index * dt, 6),
        'requested_control': {'throttle': throttle, 'brake': brake,
                              'steer': steer, 'reverse': False,
                              'hand_brake': False},
    }


class EvaluateIvfcTest(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def make_run(self, name: str = 'run-a', driving_status: str = 'passed',
                 status: str = 'completed', with_controls: bool = True,
                 summary: dict | None = None, report_extra: dict | None = None,
                 session: dict | None = None,
                 no_summary: bool = False) -> tuple[Path, Path]:
        run = self.root / name
        case = run / '0001-S1-0001'
        case.mkdir(parents=True)
        write_json(run / 'session.json', session or {
            'status': status,
            'cases': [{'index': 1, 'case': 'S1-0001', 'output': str(case),
                       'status': status}],
        })
        report = {
            'status': status,
            'case': 'S1-0001',
            'interface': {'simulation_dt': 0.05},
            'driving': {'case_id': 'S1-0001', 'status': driving_status,
                        'runner_return': False},
        }
        report.update(report_extra or {})
        write_json(case / 'report.json', report)
        if not no_summary:
            write_json(case / 'evaluation' / 'case' / 'summary.json',
                       summary if summary is not None
                       else {'case_id': 'S1-0001', 'status': driving_status})
        if with_controls:
            # 二阶差分恒为 40 (s^-2)：throttle 增量 0.1/0.2/0.3/0.4，dt=0.05
            values = (0.0, 0.1, 0.3, 0.6, 1.0)
            write_jsonl(case / 'evaluation' / 'case' / 'controls.jsonl',
                        [control_row(i, throttle=v) for i, v in enumerate(values)])
        return run, case

    # ------------------------------------------------------------------ #
    def test_parses_passed_run_and_derives_internal_metrics(self) -> None:
        _, case = self.make_run()
        item = ev.evaluate_case(case)

        self.assertEqual(item['case_id'], 'S1-0001')
        self.assertEqual(item['status'], 'completed')
        self.assertEqual(item['driving_status'], 'passed')
        self.assertIs(item['success'], True)
        self.assertIsNone(item['failure_category'])
        self.assertEqual(item['steps'], 5)
        self.assertAlmostEqual(item['fps'], 20.0, places=4)
        self.assertAlmostEqual(item['jerk_mean'], 40.0, places=4)
        self.assertAlmostEqual(item['jerk_p95'], 40.0, places=4)
        self.assertEqual(item['jerk_n'], 3)
        self.assertIn('controls.jsonl', item['sources']['jerk_mean'])
        self.assertIn('requested_control', item['sources']['jerk_mean'])
        self.assertIn('report.json', item['source'])

    def test_official_metrics_are_null_with_explicit_warning(self) -> None:
        _, case = self.make_run()
        item = ev.evaluate_case(case)
        for field in ('ds', 'rc', 'is', 'sr', 'route_completion',
                      'collisions', 'lane_departures'):
            self.assertIsNone(item[field], field)
        joined = ' '.join(item['warnings'])
        self.assertIn('需要主办方/评测器提供', joined)
        for field in ('DS', 'RC', 'IS', 'SR', 'route_completion',
                      'collisions', 'lane_departures'):
            self.assertIn(field, joined)

    def test_official_metrics_are_passed_through_when_present(self) -> None:
        _, case = self.make_run(summary={
            'case_id': 'S1-0001', 'status': 'passed',
            'ds': 87.5, 'rc': 95.0, 'is': 0.8, 'sr': 1.0,
            'collisions': 0, 'lane_departures': 1,
        })
        item = ev.evaluate_case(case)
        self.assertEqual(item['ds'], 87.5)
        self.assertEqual(item['rc'], 95.0)
        self.assertEqual(item['is'], 0.8)
        self.assertEqual(item['sr'], 1.0)
        self.assertEqual(item['route_completion'], 95.0)
        self.assertEqual(item['collisions'], 0)
        self.assertEqual(item['lane_departures'], 1)
        self.assertFalse(any('需要主办方/评测器提供' in w for w in item['warnings']))

    def test_model_failure_vs_infrastructure(self) -> None:
        _, case = self.make_run(name='run-model', driving_status='task_failed')
        item = ev.evaluate_case(case)
        self.assertIs(item['success'], False)
        self.assertEqual(item['failure_category'], 'model')

        _, case = self.make_run(name='run-infra', driving_status='infrastructure_error',
                                summary={'status': 'infrastructure_error',
                                         'source': 'environment_supervisor',
                                         'error': 'CARLA readiness timeout (180 seconds)'})
        item = ev.evaluate_case(case)
        self.assertIs(item['success'], False)
        self.assertEqual(item['failure_category'], 'timeout')
        joined = ' '.join(item['warnings'])
        self.assertIn('不是模型失败', joined)
        self.assertIn('environment_supervisor', joined)

    def test_missing_driving_status_timeout_is_not_model_failure(self) -> None:
        run, case = self.make_run(
            name='run-timeout', driving_status=None, status='cancelled',
            with_controls=False, no_summary=True,
            report_extra={'error': 'timeout waiting for agent'},
        )
        write_json(run / 'session.json', {
            'status': 'cancelled',
            'cases': [{'index': 1, 'case': 'S1-0001', 'output': str(case),
                       'status': 'cancelled', 'error': 'timeout'}],
        })
        # report.driving.status 为 None，summary 缺失 -> driving_status=null
        item = ev.evaluate_case(case, run, session_case=None)
        self.assertIsNone(item['driving_status'])
        self.assertIsNone(item['success'])
        self.assertEqual(item['failure_category'], 'timeout')
        self.assertIsNone(item['steps'])
        self.assertIsNone(item['fps'])
        self.assertIsNone(item['jerk_mean'])
        joined = ' '.join(item['warnings'])
        self.assertIn('不能判定为模型失败', joined)
        self.assertIn('不应判定为模型失败', joined)
        self.assertIn('jerk 缺失', joined)

    def test_missing_controls_still_reports_status_and_null_metrics(self) -> None:
        run, case = self.make_run(driving_status='agent_error',
                                  with_controls=False, status='completed')
        item = ev.evaluate_case(case, run)
        self.assertEqual(item['driving_status'], 'agent_error')
        self.assertIs(item['success'], False)
        self.assertEqual(item['failure_category'], 'model')
        self.assertIsNone(item['steps'])
        self.assertIsNone(item['fps'])
        self.assertIsNone(item['jerk_p95'])
        self.assertTrue(any('steps 缺失' in w for w in item['warnings']))

    def test_jerk_helper_uses_simulation_time_and_falls_back(self) -> None:
        series = [(i * 0.05, i, (v, 0.0, 0.0))
                  for i, v in enumerate((0.0, 0.1, 0.3, 0.6, 1.0))]
        out = ev.compute_control_jerk(series)
        self.assertEqual(out['n'], 3)
        self.assertAlmostEqual(out['mean'], 40.0, places=4)
        self.assertFalse(out['used_dt_fallback'])

        # 时间缺失时按 dt=0.05 回退，数值不变但会标记
        no_time = [(None, i, row[2]) for i, row in enumerate(series)]
        out2 = ev.compute_control_jerk(no_time, fallback_dt=0.05)
        self.assertTrue(out2['used_dt_fallback'])
        self.assertAlmostEqual(out2['mean'], 40.0, places=4)
        self.assertIsNone(ev.compute_control_jerk(series[:2])['mean'])

    def test_fps_helper(self) -> None:
        series = [(i * 0.05, i, (0.0, 0.0, 0.0)) for i in range(6)]
        fps, fallback = ev.compute_fps(series, 0.05)
        self.assertAlmostEqual(fps, 20.0, places=4)
        self.assertFalse(fallback)

    def test_delivery_fallback_for_jerk(self) -> None:
        _, case = self.make_run(with_controls=False)
        rows = [control_row(i, throttle=v) for i, v in
                enumerate((0.0, 0.1, 0.3, 0.6, 1.0))]
        delivery = [{'frame_id': r['frame_id'],
                     'simulation_time': r['simulation_time'],
                     'applied_control': r['requested_control']} for r in rows]
        write_jsonl(case / 'evaluation' / 'case' / 'delivery.jsonl', delivery)
        item = ev.evaluate_case(case)
        self.assertAlmostEqual(item['jerk_mean'], 40.0, places=4)
        self.assertTrue(any('回退到' in w for w in item['warnings']))
        self.assertIn('applied_control', item['sources']['jerk_mean'])

    def test_session_input_and_batch_dedup(self) -> None:
        run1, _ = self.make_run('run-1')
        run2, _ = self.make_run(name='run-2')
        report = ev.build_report([run1 / 'session.json', run2, run1 / 'session.json'])
        self.assertEqual(report['summary']['cases_total'], 2)
        self.assertEqual(report['summary']['outcomes']['passed'], 2)
        self.assertEqual(len(report['cases']), 2)
        self.assertEqual({c['case_id'] for c in report['cases']}, {'S1-0001'})

        parent = ev.build_report([self.root])
        self.assertEqual(parent['summary']['cases_total'], 2)

    def test_output_formats(self) -> None:
        _, case = self.make_run()
        report = ev.build_report([case])
        table = ev.format_table(report)
        self.assertIn('case_id', table)
        self.assertIn('S1-0001', table)
        self.assertIn('null', table)
        csv_text = ev.format_csv(report)
        self.assertIn('case_id,status,driving_status', csv_text)
        json_text = ev.format_json(report)
        self.assertEqual(json.loads(json_text)['cases'][0]['case_id'], 'S1-0001')
        self.assertIsInstance(json.loads(json_text)['cases'][0]['warnings'], list)


if __name__ == '__main__':
    unittest.main()
