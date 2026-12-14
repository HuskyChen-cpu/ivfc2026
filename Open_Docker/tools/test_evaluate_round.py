# -*- coding: utf-8 -*-
"""evaluate_round / autopilot_validation_set 的单元测试。

全部使用合成的 evaluate 结果与 baseline，不依赖真实仿真，也不修改现有文件。
覆盖：官方指标缺失 null+warning、违规计数与闯红灯来源、回归判定与阈值、
多轮趋势/历史、验证集分层与 catalog 校验。
"""
from __future__ import annotations

import contextlib
import io
import json
import shutil
import sys
import tempfile
import unittest
from collections import Counter
from pathlib import Path

TOOLS_DIR = Path(__file__).resolve().parent
if str(TOOLS_DIR) not in sys.path:
    sys.path.insert(0, str(TOOLS_DIR))

import autopilot_validation_set as vs  # noqa: E402
import evaluate_round as er  # noqa: E402


def write_json(path: Path, obj: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, ensure_ascii=False), encoding='utf-8')


def fake_case(case_id: str = 'S1-0001', **overrides) -> dict:
    """合成一份 evaluate_ivfc 风格的 case 结果；官方字段默认缺失。"""
    item = {
        'case_id': case_id,
        'status': 'completed',
        'driving_status': 'passed',
        'success': True,
        'ds': None, 'sr': None, 'rc': None, 'is': None,
        'collisions': None, 'red_light': None, 'lane_departures': None,
        'fps': 20.0, 'steps': 100, 'jerk_mean': 1.0,
        'warnings': [], 'sources': {},
    }
    item.update(overrides)
    return item


def make_baseline(cases: list[dict]) -> dict[str, dict]:
    return {str(c['case_id']): er.normalize_case(c) for c in cases}


class EvaluateRoundTest(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def build(self, cases: list[dict], baseline: dict[str, dict] | None = None,
              baseline_aggregate: dict | None = None,
              prior: list[dict] | None = None,
              thresholds: dict | None = None,
              round_id: str = 'r2') -> dict:
        report = {'cases': cases, 'inputs': [], 'from_report': None}
        return er.build_round(
            report=report,
            validation=vs.load_set(),
            baseline_by_case=baseline or {},
            baseline_aggregate=baseline_aggregate,
            prior_rounds=prior or [],
            thresholds=thresholds or dict(er.DEFAULT_THRESHOLDS),
            round_id=round_id,
        )

    # ------------------------------------------------------------------ #
    def test_missing_official_metrics_are_null_with_warnings(self) -> None:
        result = self.build([fake_case()])
        case = result['cases'][0]
        self.assertIsNone(case['ds'])
        self.assertIsNone(case['sr'])
        self.assertTrue(any('需要主办方/评测器提供' in w for w in case['warnings']))
        self.assertIsNone(result['aggregate']['ds'])
        self.assertIsNone(result['aggregate']['sr'])
        self.assertFalse(result['regression'])
        self.assertTrue(any('全部缺失' in w for w in result['warnings']))
        # 缺失的官方指标不能被内部成功率顶替。
        self.assertEqual(case['driving_status'], 'passed')
        # 内部成功率可派生，但 official SR 仍必须是 null。
        self.assertEqual(result['aggregate']['success_rate_internal'], 1.0)
        self.assertEqual(result['definitions']['success_rate_internal'],
                         '派生诊断字段，不是官方 SR')

    def test_present_official_metrics_are_passthrough(self) -> None:
        result = self.build([fake_case(ds=0.77, sr=1.0, collisions=0,
                                       lane_departures=0, red_light=0)])
        case = result['cases'][0]
        self.assertAlmostEqual(case['ds'], 0.77)
        self.assertAlmostEqual(case['sr'], 1.0)
        self.assertAlmostEqual(result['aggregate']['ds'], 0.77)
        self.assertEqual(case['violations']['collisions'], 0)
        self.assertEqual(case['violation_flag'], False)
        self.assertEqual(result['aggregate']['violation_counts']['red_light'], 0)

    def test_red_light_count_read_from_run_artifact_only(self) -> None:
        case_dir = self.root / '0001-S1-0001'
        write_json(case_dir / 'evaluation' / 'case' / 'summary.json',
                   {'red_light': 1, 'red_light_rate': 0.5})
        write_json(case_dir / 'report.json', {'red_light': 2})
        metrics = er.normalize_case(fake_case(collisions=1), case_dir)
        self.assertEqual(metrics['violations']['red_light'], 1)  # summary.json 优先
        self.assertEqual(metrics['violations']['collisions'], 1)
        self.assertEqual(metrics['red_light_source'], 'summary.json')
        self.assertTrue(metrics['violation_flag'])

        missing = er.normalize_case(fake_case(), None)
        self.assertIsNone(missing['violations']['red_light'])
        self.assertIsNone(missing['violation_flag'])
        self.assertTrue(any('red_light' in w for w in missing['warnings']))

    def test_ds_regression_flags_and_recommends_replay(self) -> None:
        baseline = make_baseline([fake_case(ds=0.8, sr=0.9, collisions=0,
                                            lane_departures=0, red_light=0)])
        result = self.build([fake_case(ds=0.70, sr=0.9, collisions=0,
                                       lane_departures=0, red_light=0)], baseline)
        self.assertTrue(result['regression'])
        case = result['cases'][0]
        self.assertAlmostEqual(case['deltas']['ds'], -0.1)
        self.assertTrue(case['regression'])
        self.assertTrue(any('DS 下降' in r for r in result['regression_reasons']))
        self.assertIn('replay', result['recommendation'])

        relaxed = self.build([fake_case(ds=0.70, sr=0.9, collisions=0,
                                        lane_departures=0, red_light=0)], baseline,
                             thresholds={'ds': 0.2, 'sr': 0.05, 'violation_rate': 0.05})
        self.assertFalse(relaxed['regression'])

    def test_violation_rate_regression(self) -> None:
        baseline = make_baseline([fake_case(collisions=0, lane_departures=0,
                                            red_light=0)])
        result = self.build([fake_case(collisions=0, lane_departures=0,
                                       red_light=1)], baseline,
                            baseline_aggregate={'ds': None, 'sr': None,
                                                'violation_rate': 0.0})
        self.assertTrue(result['regression'])
        self.assertTrue(any('违规率上升' in r for r in result['regression_reasons']))
        self.assertAlmostEqual(result['aggregate_deltas']['violation_rate'], 1.0)

    def test_null_metrics_are_not_compared(self) -> None:
        baseline = make_baseline([fake_case()])
        result = self.build([fake_case(ds=0.5)], baseline)
        case = result['cases'][0]
        self.assertIsNone(case['deltas']['ds'])
        self.assertIsNone(case['regressions'] or None)
        self.assertFalse(result['regression'])
        self.assertTrue(any('无法比较' in w for w in result['warnings']))

    def test_missing_validation_cases_do_not_count_as_pass(self) -> None:
        result = self.build([fake_case(ds=0.5)])
        agg = result['aggregate']
        self.assertEqual(agg['cases_total'], 20)
        self.assertEqual(agg['cases_evaluated'], 1)
        self.assertEqual(agg['cases_missing'], 19)
        missing = next(c for c in result['cases'] if not c['found'])
        self.assertIsNone(missing['ds'])
        self.assertTrue(any('未出现在本次 run 产物中' in w for w in result['warnings']))
        self.assertTrue(any('不参与均值' in w for w in result['warnings']))

    def test_non_validation_case_is_excluded_from_aggregate(self) -> None:
        result = self.build([fake_case('S9-0001', ds=0.99), fake_case('S1-0001', ds=0.5)])
        self.assertEqual(result['aggregate']['cases_evaluated'], 1)
        self.assertAlmostEqual(result['aggregate']['ds'], 0.5)
        extra = next(c for c in result['cases'] if c['case_id'] == 'S9-0001')
        self.assertFalse(extra['in_validation_set'])

    def test_cli_evaluates_real_run_dir_via_evaluate_ivfc(self) -> None:
        run = self.root / 'run-r1'
        case = run / '0001-S1-0001'
        write_json(run / 'session.json', {
            'status': 'completed',
            'cases': [{'index': 1, 'case': 'S1-0001', 'status': 'completed'}],
        })
        write_json(case / 'report.json', {
            'status': 'completed', 'case': 'S1-0001',
            'driving': {'case_id': 'S1-0001', 'status': 'passed'},
            'interface': {'simulation_dt': 0.05},
        })
        write_json(case / 'evaluation' / 'case' / 'summary.json',
                   {'case_id': 'S1-0001', 'status': 'passed'})
        controls = [{'frame_id': i, 'simulation_time': i * 0.05,
                     'requested_control': {'throttle': 0.1 * i, 'brake': 0.0,
                                           'steer': 0.0}}
                    for i in range(5)]
        (case / 'evaluation' / 'case').mkdir(parents=True, exist_ok=True)
        (case / 'evaluation' / 'case' / 'controls.jsonl').write_text(
            '\n'.join(json.dumps(r) for r in controls) + '\n', encoding='utf-8')

        out = self.root / 'r1.json'
        with contextlib.redirect_stdout(io.StringIO()):
            rc = er.main([str(run), '--round', 'r1', '-o', str(out)])
        self.assertEqual(rc, 0)
        result = json.loads(out.read_text(encoding='utf-8'))
        case_out = next(c for c in result['cases'] if c['case_id'] == 'S1-0001')
        self.assertEqual(case_out['driving_status'], 'passed')
        self.assertEqual(case_out['steps'], 5)
        self.assertAlmostEqual(case_out['fps'], 20.0)
        self.assertIsNone(case_out['ds'])
        self.assertTrue(any('需要主办方/评测器提供' in w for w in case_out['warnings']))

    def test_multi_round_trend_and_history(self) -> None:
        history = self.root / 'history.json'
        outputs: list[dict] = []
        values = {'r1': 0.80, 'r2': 0.78, 'r3': 0.70}
        for round_id in ('r1', 'r2', 'r3'):
            report_path = self.root / ('eval-%s.json' % round_id)
            write_json(report_path, {'cases': [fake_case(ds=values[round_id],
                                                         sr=0.9,
                                                         collisions=0,
                                                         lane_departures=0,
                                                         red_light=0)]})
            out = self.root / ('%s.json' % round_id)
            with contextlib.redirect_stdout(io.StringIO()):
                rc = er.main(['--from-report', str(report_path),
                              '--round', round_id,
                              '--history', str(history), '-o', str(out)])
            self.assertEqual(rc, 0)
            outputs.append(json.loads(out.read_text(encoding='utf-8')))

        self.assertEqual([t['round'] for t in outputs[0]['trend']], ['r1'])
        self.assertEqual([t['round'] for t in outputs[1]['trend']], ['r1', 'r2'])
        self.assertEqual([t['round'] for t in outputs[2]['trend']], ['r1', 'r2', 'r3'])
        self.assertFalse(outputs[1]['regression'])
        self.assertTrue(outputs[2]['regression'])
        self.assertTrue(any('DS 下降' in r for r in outputs[2]['regression_reasons']))
        self.assertEqual(len(json.loads(history.read_text(encoding='utf-8'))['rounds']), 3)

    def test_validation_set_is_stratified_and_checkable(self) -> None:
        config = vs.load_set()
        cases = vs.iter_cases(config)
        self.assertEqual(len(cases), 20)
        self.assertEqual(Counter(c.get('stratum') for c in cases),
                         Counter({'S1-junction': 5, 'S2-interactive': 5,
                                  'S3-lane_change': 5, 'S4-detour': 5}))
        self.assertEqual(set(c.get('scene') for c in cases), {'S1', 'S2', 'S3', 'S4'})
        for scene in ('S1', 'S2', 'S3', 'S4'):
            self.assertEqual(len({c['level'] for c in cases if c['scene'] == scene}), 5)

        catalog = vs.load_catalog(vs.resolve_catalog_path(config))
        results = vs.check_set(config, catalog)
        self.assertEqual(len(results), 20)
        self.assertTrue(all(r['ok'] for r in results), results)

        with contextlib.redirect_stdout(io.StringIO()) as buf:
            rc = vs.main(['--check', '--format', 'json'])
        self.assertEqual(rc, 0)
        self.assertEqual(len(json.loads(buf.getvalue())['results']), 20)

    def test_validation_set_add_remove_cli(self) -> None:
        set_path = self.root / 'set.json'
        shutil.copy(vs.DEFAULT_SET_PATH, set_path)
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(vs.main(['--set', str(set_path), '--add', 'S5-0001',
                                      '--tags', 'custom']), 0)
            self.assertEqual(vs.main(['--set', str(set_path), '--add', 'NOPE-0001']), 2)
        config = vs.load_set(set_path)
        added = next(c for c in config['cases'] if c['case_id'] == 'S5-0001')
        self.assertEqual(added['scene'], 'S5')
        self.assertEqual(added['expected_tags'], ['custom'])

        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(vs.main(['--set', str(set_path), '--remove', 'S5-0001']), 0)
        self.assertNotIn('S5-0001',
                         [c['case_id'] for c in vs.load_set(set_path)['cases']])


if __name__ == '__main__':
    unittest.main(verbosity=2)
