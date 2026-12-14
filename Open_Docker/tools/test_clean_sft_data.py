# -*- coding: utf-8 -*-
"""clean_sft_data.py 单测：合成数据验证三种过滤逻辑（不读真实 13GB / 不连工作站）。

覆盖：
  1. 整 case 速度都 <0.5 → 剔除整个 case；
  2. 超长连续静止段 → 只留段首/段尾各 3 帧；
  3. 孤立 warmup 帧（speed=0 且前后帧 >1）→ 保留且不算静止；
  4. --dry-run 不写盘，统计口径正确。

运行：python3 -m pytest Open_Docker/tools/test_clean_sft_data.py -q
"""
from __future__ import annotations

import json
import os
import sys
import tempfile
import unittest

_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)

import clean_sft_data as cleaner  # noqa: E402


PROMPT = ("Your current and next target point is (10.000000, 0.000000), "
          "(20.000000, 0.000000), and your current velocity is {speed:.2f} m/s. "
          "Predict the driving actions ( now, +1s, +2s) and plan the trajectory "
          "for the next 3 seconds.")
STOP = "stop+straight, stop+straight, stop+straight"
GO = "accelerate+straight, constant+straight, constant+straight"


def row(case: str, frame: int, speed: float, decision: str = STOP) -> dict:
    """合成一条与 r6 batch1 同 schema 的 SFT 样本。"""
    return {
        "prompt": PROMPT.format(speed=speed),
        "decision_token": decision,
        "traj": [[0.5 * i, 0.0] for i in range(1, 7)],
        "bev_feature": "/tmp/does_not_exist.pt",
        "source_frame": frame,
        "case_id": case,
    }


class SpeedExtractionTest(unittest.TestCase):
    def test_prompt_and_explicit_field(self):
        self.assertAlmostEqual(cleaner.extract_speed(row("a", 1, 3.45)), 3.45)
        explicit = row("a", 1, 0.0)
        explicit["speed"] = 2.75
        self.assertAlmostEqual(cleaner.extract_speed(explicit), 2.75)
        nested = row("a", 1, 0.0)
        nested["ego"] = {"speed": 1.5}
        self.assertAlmostEqual(cleaner.extract_speed(nested), 1.5)

    def test_unknown_speed_is_none(self):
        broken = row("a", 1, 1.0)
        broken["prompt"] = "no speed here"
        self.assertIsNone(cleaner.extract_speed(broken))

    def test_stop_decision_matching(self):
        self.assertTrue(cleaner.decision_has_stop(STOP))
        self.assertTrue(cleaner.decision_has_stop(["left", "stop+straight"]))
        self.assertFalse(cleaner.decision_has_stop(GO))
        self.assertFalse(cleaner.decision_has_stop("stopping+straight"))

    def test_warmup_frame_needs_both_neighbors_fast(self):
        self.assertTrue(cleaner.is_warmup_frame([2.0, 0.0, 3.0], 1))
        self.assertFalse(cleaner.is_warmup_frame([2.0, 0.0, 0.1], 1))
        self.assertFalse(cleaner.is_warmup_frame([0.0, 0.0, 3.0], 1))
        self.assertFalse(cleaner.is_warmup_frame([2.0, 0.0, 3.0], 0))


class CleaningLogicTest(unittest.TestCase):
    def test_case_all_stationary_dropped_entirely(self):
        stuck = [row("stuck", i, 0.1) for i in range(6)]
        moving = [row("moving", i, 2.0, GO) for i in range(6)]
        kept, stats = cleaner.clean_records(stuck + moving)
        self.assertEqual(len(kept), 6)
        self.assertTrue(all(r["case_id"] == "moving" for r in kept))
        self.assertEqual(stats["removed_by_reason"]["case_all_stationary"], 6)
        self.assertEqual(stats["cases_dropped"], 1)
        self.assertEqual(stats["cases_total"], 2)

    def test_single_frame_case_not_dropped(self):
        kept, stats = cleaner.clean_records([row("single", 1, 0.0)])
        self.assertEqual(len(kept), 1)
        self.assertEqual(stats["removed_rows"], 0)

    def test_long_stationary_segment_keeps_only_edges(self):
        # 21 帧静止段（> 默认 20）夹在两段正常行驶之间。
        records = ([row("c", i, 2.0, GO) for i in range(5)]
                   + [row("c", 5 + i, 0.1) for i in range(21)]
                   + [row("c", 26 + i, 2.0, GO) for i in range(4)])
        kept, stats = cleaner.clean_records(records)
        self.assertEqual(len(kept), 15)  # 5 + 3 + 3 + 4
        kept_frames = [r["source_frame"] for r in kept]
        self.assertEqual(kept_frames, list(range(5)) + list(range(5, 8))
                         + list(range(23, 26)) + list(range(26, 30)))
        self.assertEqual(stats["removed_by_reason"]["stationary_segment_middle"], 15)
        self.assertEqual(stats["trimmed_segments"], 1)

    def test_stationary_segment_at_threshold_is_untouched(self):
        # 恰好 20 帧（不超过 N）不裁剪；混一帧正常行驶避免触发整 case 过滤。
        records = [row("c", 0, 2.0, GO)] + [row("c", 1 + i, 0.1) for i in range(20)]
        kept, stats = cleaner.clean_records(records)
        self.assertEqual(len(kept), 21)
        self.assertEqual(stats["removed_rows"], 0)

    def test_warmup_zero_frame_survives_and_breaks_segment(self):
        records = ([row("c", i, 0.1) for i in range(10)]
                   + [row("c", 10, 2.5, GO), row("c", 11, 0.0),
                      row("c", 12, 3.0, GO)]
                   + [row("c", 13 + i, 0.1) for i in range(10)])
        kept, stats = cleaner.clean_records(records, max_stationary=8, keep_edges=2)
        kept_frames = [r["source_frame"] for r in kept]
        self.assertIn(11, kept_frames)  # warmup 帧绝不被删
        self.assertEqual(stats["warmup_frames_kept"], 1)
        self.assertEqual(stats["trimmed_segments"], 2)
        # 两段各 10 帧裁剪中间 6 帧 = 12，warmup 帧保留。
        self.assertEqual(stats["removed_by_reason"]["stationary_segment_middle"], 12)

    def test_warmup_exception_does_not_apply_to_non_stop_decision(self):
        records = [row("c", 0, 2.0, GO)] + [row("c", 1 + i, 0.1) for i in range(6)]
        records[4] = row("c", 4, 0.0, GO)  # 不是 stop，本来就不算静止
        kept, stats = cleaner.clean_records(records, max_stationary=3)
        self.assertEqual(len(kept), 7)
        self.assertEqual(stats["removed_rows"], 0)

    def test_unknown_speed_and_missing_case_are_kept(self):
        records = []
        for i in range(4):
            item = row("c", i, 1.0)
            item["prompt"] = "no speed here"
            records.append(item)
        kept, stats = cleaner.clean_records(records)
        self.assertEqual(len(kept), 4)
        self.assertEqual(stats["rows_unknown_speed"], 4)
        self.assertEqual(stats["speed_before"]["buckets"]["unknown"], 4)

    def test_case_order_uses_source_frame_not_file_order(self):
        # 文件顺序打乱，case 内按 source_frame 重排后才是真正的连续静止段。
        records = [row("c", 0, 2.0, GO)] + [row("c", 1 + i, 0.1) for i in range(25)]
        records[8], records[21] = records[21], records[8]
        kept, stats = cleaner.clean_records(records)
        self.assertEqual(stats["trimmed_segments"], 1)
        self.assertEqual(stats["removed_by_reason"]["stationary_segment_middle"], 19)

    def test_speed_distribution_before_after(self):
        records = ([row("c", i, 0.1) for i in range(5)]
                   + [row("c", 5 + i, 4.0, GO) for i in range(5)])
        # 首 case 全静止会被整 case 剔除，故拆成两个 case 看分布对比。
        for item in records[:5]:
            item["case_id"] = "stuck"
        kept, stats = cleaner.clean_records(records)
        self.assertEqual(stats["speed_before"]["buckets"]["<0.5"], 5)
        self.assertEqual(stats["speed_after"]["buckets"]["<0.5"], 0)
        self.assertGreaterEqual(stats["speed_after"]["p50"], 3.0)


class CliTest(unittest.TestCase):
    def test_dry_run_does_not_write_output_but_can_write_stats(self):
        with tempfile.TemporaryDirectory() as tmp:
            source = os.path.join(tmp, "in.jsonl")
            with open(source, "w", encoding="utf-8") as stream:
                for item in ([row("stuck", i, 0.1) for i in range(4)]
                             + [row("ok", i, 3.0, GO) for i in range(4)]):
                    stream.write(json.dumps(item) + "\n")
            stats_path = os.path.join(tmp, "stats.json")
            cleaner.main(["--input", source, "--dry-run", "--quiet",
                          "--stats-json", stats_path])
            self.assertFalse(os.path.exists(os.path.splitext(source)[0] + ".cleaned.jsonl"))
            with open(stats_path, encoding="utf-8") as stream:
                stats = json.load(stream)
            self.assertEqual(stats["removed_rows"], 4)

    def test_normal_run_writes_cleaned_jsonl(self):
        with tempfile.TemporaryDirectory() as tmp:
            source = os.path.join(tmp, "in.jsonl")
            target = os.path.join(tmp, "out.jsonl")
            with open(source, "w", encoding="utf-8") as stream:
                for item in ([row("stuck", i, 0.1) for i in range(3)]
                             + [row("ok", i, 3.0, GO) for i in range(3)]):
                    stream.write(json.dumps(item) + "\n")
            cleaner.main(["--input", source, "--output", target, "--quiet"])
            with open(target, encoding="utf-8") as stream:
                rows = [json.loads(line) for line in stream]
            self.assertEqual(len(rows), 3)
            self.assertTrue(all(r["case_id"] == "ok" for r in rows))


if __name__ == "__main__":
    unittest.main()
