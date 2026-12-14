"""IVFC GRPO 轻量单测：只验证数值逻辑，不加载模型、不连 CARLA。"""

from __future__ import annotations

import math
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import ivfc_grpo as grpo  # noqa: E402
from ivfc_rewards import RewardConfig, reward, reward_breakdown  # noqa: E402


class TestGroupAdvantages(unittest.TestCase):
    def test_known_values_zero_mean_unit_std(self):
        advantages = grpo.compute_group_advantages([1.0, 0.0, -1.0])
        self.assertEqual(len(advantages), 3)
        self.assertAlmostEqual(sum(advantages), 0.0, places=9)
        expected = math.sqrt(3.0 / 2.0)
        self.assertAlmostEqual(advantages[0], expected, places=6)
        self.assertAlmostEqual(advantages[1], 0.0, places=9)
        self.assertAlmostEqual(advantages[2], -expected, places=6)

    def test_equal_rewards_do_not_divide_by_zero(self):
        self.assertEqual(grpo.compute_group_advantages([1.0, 1.0, 1.0]), [0.0, 0.0, 0.0])

    def test_std_floor_and_clip(self):
        # std_floor 很大时优势接近 0；clip 限制极端值
        tiny = grpo.compute_group_advantages([1.0, 0.999], std_floor=100.0)
        self.assertTrue(all(abs(a) < 1e-4 for a in tiny))
        clipped = grpo.compute_group_advantages([10.0, 0.0, -10.0], clip=0.5)
        self.assertTrue(all(-0.5 <= a <= 0.5 for a in clipped))

    def test_empty_and_invalid(self):
        self.assertEqual(grpo.compute_group_advantages([]), [])
        with self.assertRaises(ValueError):
            grpo.compute_group_advantages([1.0, 0.0], std_floor=0.0)


class TestPolicyGradientLoss(unittest.TestCase):
    REWARDS = [1.0, 0.0, -1.0]

    def test_ce_reinforce_form(self):
        # logprob 与奖励越一致，loss 越低（正优势抬高 logp，负优势压低 logp）
        advantages = grpo.compute_group_advantages(self.REWARDS)
        aligned = grpo.grpo_policy_gradient_loss([-0.1, -1.0, -2.0], advantages)
        misaligned = grpo.grpo_policy_gradient_loss([-2.0, -1.0, -0.1], advantages)
        self.assertLess(aligned.loss, misaligned.loss)
        self.assertAlmostEqual(aligned.metrics["mean_advantage"], 0.0, places=9)
        self.assertTrue(all(math.isfinite(x) for x in aligned.per_trajectory))

    def test_l1_form(self):
        advantages = grpo.compute_group_advantages(self.REWARDS)
        aligned = grpo.grpo_policy_gradient_loss(
            [-0.1, -1.0, -2.0], advantages, loss_type="l1"
        )
        misaligned = grpo.grpo_policy_gradient_loss(
            [-2.0, -1.0, -0.1], advantages, loss_type="l1"
        )
        self.assertLess(aligned.loss, misaligned.loss)
        self.assertTrue(all(x >= 0.0 for x in aligned.per_trajectory))

    def test_clipped_ratio_and_kl(self):
        rewards = self.REWARDS
        logprobs = [-0.5, -1.0, -1.5]
        old = [-2.0, -1.0, 0.5]  # ratio 远离 1，触发 clip
        out = grpo.grpo_loss(
            rewards, logprobs, old_logprobs=old, loss_type="ce", clip_ratio=0.2
        )
        self.assertTrue(math.isfinite(out.loss))
        self.assertGreater(out.metrics["clip_fraction"], 0.0)

        no_kl = grpo.grpo_loss(rewards, logprobs, ref_logprobs=logprobs, kl_coeff=1.0)
        with_kl = grpo.grpo_loss(rewards, logprobs, ref_logprobs=[0.0, 0.0, 0.0], kl_coeff=1.0)
        self.assertAlmostEqual(no_kl.metrics["mean_kl"], 0.0, places=9)
        self.assertGreater(with_kl.loss, no_kl.loss)

    def test_entropy_proxy(self):
        self.assertAlmostEqual(grpo.policy_entropy_proxy([-1.0, -2.0]), 1.5)
        out = grpo.grpo_loss(self.REWARDS, [-0.5, -1.0, -1.5])
        self.assertAlmostEqual(out.metrics["entropy_proxy"], 1.0)

    def test_bad_inputs(self):
        with self.assertRaises(ValueError):
            grpo.grpo_policy_gradient_loss([-1.0], [1.0, 2.0])
        with self.assertRaises(ValueError):
            grpo.grpo_policy_gradient_loss([-1.0], [1.0], loss_type="mse")


class TestRewards(unittest.TestCase):
    def test_sparse_events(self):
        self.assertAlmostEqual(reward({"collision": True}, progress=1.0), -1.0 + 0.05)
        self.assertAlmostEqual(reward(["red_light"], progress=0.0), -1.0)
        self.assertAlmostEqual(reward({"arrival": True}, progress=1.0), 1.0 + 0.05)
        self.assertAlmostEqual(reward({"arrival": False}, progress=0.0), 0.0)

    def test_sparse_dominates_shaping(self):
        # 即使 progress=1 且 shaping 很大，碰撞仍为负；shaping 被截断
        total = reward({"collision": True}, progress=1.0, shaping_weight=100.0)
        self.assertLess(total, 0.0)
        breakdown = reward_breakdown(
            {"collision": True}, progress=1.0, shaping_weight=100.0, shaping_cap=0.25
        )
        self.assertAlmostEqual(breakdown["shaping"], 0.25)
        self.assertAlmostEqual(breakdown["sparse"], -1.0)

    def test_progress_delta_and_action_penalties(self):
        self.assertAlmostEqual(reward({}, progress=0.6, prev_progress=0.1), 0.05 * 0.5)
        smooth = reward({}, progress=0.0, actions=[0.0, 1.0])
        self.assertLess(smooth, 0.0)
        jerk = reward({}, progress=0.0, actions=[0.0, 1.0, 0.0])
        self.assertLess(jerk, smooth)

    def test_dense_mode_no_cap(self):
        cfg = RewardConfig(
            sparse_reward=False, shaping_cap=0.25, shaping_weight=1.0, progress_clip=2.0
        )
        self.assertAlmostEqual(reward({}, progress=2.0, config=cfg), 2.0)

    def test_mixed_event_formats(self):
        events = ["collision", {"type": "arrival", "value": 1}, ("red_light", 1)]
        breakdown = reward_breakdown(events)
        self.assertEqual(breakdown["events"]["collision"], 1.0)
        self.assertEqual(breakdown["events"]["red_light"], 1.0)
        self.assertEqual(breakdown["events"]["arrival"], 1.0)
        self.assertAlmostEqual(breakdown["sparse"], -1.0)  # -1-1+1


class TestGroupSamplingAndCLI(unittest.TestCase):
    def test_sample_group_mock(self):
        request = grpo.RolloutRequest("dryrun", group_size=6, horizon=8, seed=3)
        results = grpo.sample_group(grpo.MockRolloutEnv(), request)
        self.assertEqual(len(results), 6)
        self.assertTrue(all(isinstance(r, grpo.RolloutResult) for r in results))
        self.assertTrue(all(r.done for r in results))
        self.assertTrue(all(math.isfinite(r.reward) for r in results))
        with self.assertRaises(ValueError):
            grpo.sample_group(grpo.MockRolloutEnv(), grpo.RolloutRequest("x", group_size=9))

    def test_dry_run_end_to_end(self):
        cfg = grpo.parse_config([])
        grpo.validate_config(cfg)
        report = grpo.run_dry_run(cfg)
        self.assertTrue(report["dry_run"])
        self.assertEqual(report["group_size"], 4)
        self.assertTrue(math.isfinite(report["loss"]))
        self.assertAlmostEqual(sum(report["advantages"]), 0.0, places=9)

    def test_invalid_config(self):
        with self.assertRaises(ValueError):
            grpo.validate_config({"group_size": 9, "rollout_horizon": 4, "lr": 1e-5,
                                  "std_floor": 1e-4, "shaping_weight": 0.05,
                                  "shaping_cap": 0.25, "dry_run": True})
        with self.assertRaises(NotImplementedError):
            grpo.validate_config({"group_size": 4, "rollout_horizon": 4, "lr": 1e-5,
                                  "std_floor": 1e-4, "shaping_weight": 0.05,
                                  "shaping_cap": 0.25, "dry_run": False})


if __name__ == "__main__":
    unittest.main()
