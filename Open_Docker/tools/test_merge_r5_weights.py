#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""``merge_r5_weights.py`` 的小模型单测。

不加载任何真实 checkpoint：全部用几十个元素的随机张量构造 base / LoRA /
BEV adapter，验证合并数学、键映射、分片写出、配置补丁和 dry-run 不写盘。

运行::

    /home/husky/anaconda3/envs/vla-adapter/bin/python \
        tools/test_merge_r5_weights.py -v
"""
from __future__ import annotations

import contextlib
import io
import json
import os
import sys
import tempfile
import unittest

import torch
from safetensors import safe_open
from safetensors.torch import save_file

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import merge_r5_weights as merger  # noqa: E402

BASE_KEYS = (
    "language_model.model.layers.0.self_attn.q_proj_mot_gen.weight",
    "language_model.model.layers.0.self_attn.k_proj_mot_gen.weight",
    "language_model.model.layers.0.self_attn.v_proj_mot_gen.weight",
    "vision_model.blocks.0.conv.weight",
    "bev_encoder.backbone.conv1.weight",
    "bev_encoder.backbone.layer1.weight",
    "language_model.lm_head.weight",
)


class MergeR5WeightsTest(unittest.TestCase):
    """用最小可运行样例覆盖离线 merge 的关键路径。"""

    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.root = self.tmp.name
        self.base_dir = os.path.join(self.root, "checkpoints")
        self.lora_dir = os.path.join(self.root, "final")
        self.out_dir = os.path.join(self.root, "merged")
        os.makedirs(self.base_dir)
        os.makedirs(self.lora_dir)

        torch.manual_seed(20261130)
        self.base: dict = {
            # q 用 bf16：验证 fp32 累加后转回原 dtype
            "language_model.model.layers.0.self_attn.q_proj_mot_gen.weight":
                torch.randn(4, 3, dtype=torch.bfloat16),
            "language_model.model.layers.0.self_attn.k_proj_mot_gen.weight":
                torch.randn(4, 3),
            "language_model.model.layers.0.self_attn.v_proj_mot_gen.weight":
                torch.randn(4, 3),
            "vision_model.blocks.0.conv.weight": torch.randn(2, 3, 3, 3),
            # base 首层 1ch；BEV adapter 是 6ch，应整张覆盖
            "bev_encoder.backbone.conv1.weight": torch.randn(8, 1, 3, 3),
            "bev_encoder.backbone.layer1.weight": torch.randn(8, 8),
            "language_model.lm_head.weight": torch.randn(5, 3),
        }
        self.lora: dict = {}
        for leaf in ("q_proj_mot_gen", "k_proj_mot_gen", "v_proj_mot_gen"):
            prefix = "language_model.model.layers.0.self_attn." + leaf
            a = torch.randn(2, 3)
            b = torch.randn(4, 2)
            self.lora[prefix] = (a, b)
            if leaf == "v_proj_mot_gen":
                # 兼容 PEFT adapter 名 + base_model.model. 前缀的写法
                key_a = "base_model.model.model." + prefix + ".lora_A.default.weight"
                key_b = "base_model.model.model." + prefix + ".lora_B.default.weight"
            else:
                # 训练侧实际写法：model. 前缀 + 无 adapter 名
                key_a = "model." + prefix + ".lora_A.weight"
                key_b = "model." + prefix + ".lora_B.weight"
            self.lora[key_a] = a
            self.lora[key_b] = b

        self.bev: dict = {
            "backbone.conv1.weight": torch.randn(8, 6, 3, 3),
            "backbone.layer1.weight": torch.randn(8, 8),
            # base 无对应键：应作为新增张量写出，不丢训练权重
            "stem.conv.weight": torch.randn(4, 6, 3, 3),
        }
        self.rank = 2
        self.alpha = 4

        self._write_base()
        self._write_lora()
        self._write_bev()

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def _write_base(self) -> None:
        save_file({k: v.contiguous() for k, v in self.base.items()},
                  os.path.join(self.base_dir, "model.safetensors"))
        with open(os.path.join(self.base_dir, "config.json"), "w") as fh:
            json.dump({"model_type": "test", "text_config": {}}, fh)
        with open(os.path.join(self.base_dir, "bev_config.json"), "w") as fh:
            json.dump({"py/object": "GlobalConfig",
                       "py/state": {"lidar_seq_len": 1,
                                    "use_ground_plane": False,
                                    "lidar_architecture": "regnety_032"}}, fh)
        with open(os.path.join(self.base_dir, "tokenizer.json"), "w") as fh:
            json.dump({"tokenizer": "stub"}, fh)

    def _write_lora(self) -> None:
        config = {
            "r": self.rank,
            "lora_alpha": self.alpha,
            "target_modules": ["q_proj_mot_gen", "k_proj_mot_gen",
                               "v_proj_mot_gen", "o_proj_mot_gen"],
            "peft_version": "test",
        }
        with open(os.path.join(self.lora_dir, "adapter_config.json"), "w") as fh:
            json.dump(config, fh)
        tensors = {k: v for k, v in self.lora.items()
                   if not isinstance(v, tuple)}
        save_file({k: v.contiguous() for k, v in tensors.items()},
                  os.path.join(self.lora_dir, "adapter_model.safetensors"))

    def _write_bev(self) -> None:
        path = os.path.join(self.root, "bev_adapter.safetensors")
        save_file({k: v.contiguous() for k, v in self.bev.items()}, path)
        self.bev_path = path

    def _args(self, **overrides):
        values = dict(
            base_checkpoint=self.base_dir,
            lora_dir=self.lora_dir,
            bev_adapter=self.bev_path,
            out=self.out_dir,
            dry_run=False,
            max_shard_gb=4.0,
            bev_channels=6,
            patch_bev_config=True,
        )
        values.update(overrides)
        return merger.build_parser().parse_args(
            ["--base-checkpoint", values["base_checkpoint"],
             "--lora-dir", values["lora_dir"],
             "--bev-adapter", values["bev_adapter"],
             "--out", values["out"],
             "--max-shard-gb", str(values["max_shard_gb"]),
             "--bev-channels", str(values["bev_channels"])]
            + (["--dry-run"] if values["dry_run"] else [])
            + ([] if values["patch_bev_config"] else ["--no-patch-bev-config"]))

    def _run(self, **overrides):
        return merger.run_merge(self._args(**overrides))

    def _load_out(self) -> dict:
        """按 index.json 逐分片读取输出权重。"""
        with open(os.path.join(self.out_dir,
                               "model.safetensors.index.json")) as fh:
            index = json.load(fh)
        state = {}
        for name in sorted(set(index["weight_map"].values())):
            with safe_open(os.path.join(self.out_dir, name),
                           framework="pt", device="cpu") as handle:
                for key in handle.keys():
                    state[key] = handle.get_tensor(key)
        return state, index

    def _expected_lora(self, key: str) -> torch.Tensor:
        prefix = key.rsplit(".weight", 1)[0]
        a, b = self.lora[prefix]
        w = self.base[key]
        delta = torch.matmul(b.to(torch.float32), a.to(torch.float32))
        return (w.to(torch.float32) + delta * (self.alpha / self.rank)).to(w.dtype)

    # ------------------------------------------------------------------
    # 测试
    # ------------------------------------------------------------------
    def test_lora_math_key_mapping_and_bev_override(self) -> None:
        """W' == W + (alpha/r)*B@A；键映射；BEV 6ch 覆盖；元数据复制。"""
        self._run()

        state, index = self._load_out()
        self.assertEqual(set(BASE_KEYS), set(state) - {"bev_encoder.stem.conv.weight"})
        self.assertIn("bev_encoder.stem.conv.weight", state)

        for leaf in ("q_proj_mot_gen", "k_proj_mot_gen", "v_proj_mot_gen"):
            key = ("language_model.model.layers.0.self_attn.%s.weight" % leaf)
            torch.testing.assert_close(state[key], self._expected_lora(key))
            self.assertEqual(state[key].dtype, self.base[key].dtype)

        # 未命中 LoRA 的权重必须原样保留
        torch.testing.assert_close(state["vision_model.blocks.0.conv.weight"],
                                   self.base["vision_model.blocks.0.conv.weight"])
        torch.testing.assert_close(state["language_model.lm_head.weight"],
                                   self.base["language_model.lm_head.weight"])

        # BEV：backbone.X -> bev_encoder.X；6ch 首层整张覆盖；stem 新增
        torch.testing.assert_close(state["bev_encoder.backbone.conv1.weight"],
                                   self.bev["backbone.conv1.weight"])
        self.assertEqual(tuple(state["bev_encoder.backbone.conv1.weight"].shape),
                         (8, 6, 3, 3))
        torch.testing.assert_close(state["bev_encoder.backbone.layer1.weight"],
                                   self.bev["backbone.layer1.weight"])
        torch.testing.assert_close(state["bev_encoder.stem.conv.weight"],
                                   self.bev["stem.conv.weight"])

        # index.json 结构
        self.assertEqual(len(index["weight_map"]), len(state))
        self.assertTrue(all(name.startswith("model-") and name.endswith(".safetensors")
                            for name in set(index["weight_map"].values())))
        self.assertGreater(index["metadata"]["total_size"], 0)

        # 元数据文件复制 + 6ch 配置补丁（py/state 内层也要命中）
        for name in ("config.json", "tokenizer.json", "bev_config.json"):
            self.assertTrue(os.path.isfile(os.path.join(self.out_dir, name)), name)
        with open(os.path.join(self.out_dir, "bev_config.json")) as fh:
            patched = json.load(fh)
        self.assertEqual(patched["py/state"]["lidar_seq_len"], 6)
        self.assertEqual(patched["py/state"]["use_ground_plane"], False)

    def test_dry_run_does_not_write(self) -> None:
        """dry-run 打印命中数量与键样例，且不创建输出目录。"""
        args = self._args(dry_run=True)
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            rc = merger.dry_run(args)
        text = out.getvalue()
        self.assertEqual(rc, 0)
        self.assertIn("LoRA", text)
        self.assertIn("BEV", text)
        self.assertIn("base 命中 3 个", text)
        self.assertIn("q_proj_mot_gen", text)
        self.assertIn("不写盘", text)
        self.assertFalse(os.path.exists(self.out_dir))

    def test_sharded_output(self) -> None:
        """小阈值强制多分片；index 覆盖全部键且可逐片读回。"""
        # 约 0.5KB/片：小模型总权重数 KB，必然切成多片
        self._run(max_shard_gb=0.0000005)
        state, index = self._load_out()
        files = set(index["weight_map"].values())
        self.assertGreater(len(files), 1)
        for name in files:
            self.assertTrue(os.path.isfile(os.path.join(self.out_dir, name)))
            self.assertIn("-of-%05d.safetensors" % len(files), name)
        for key in BASE_KEYS:
            self.assertIn(key, state)
        key = "language_model.model.layers.0.self_attn.q_proj_mot_gen.weight"
        torch.testing.assert_close(state[key], self._expected_lora(key))

    def test_bev_key_variants(self) -> None:
        """backbone/stem/裸键的候选映射与 base 实际键自动选择。"""
        self.assertEqual(
            merger.bev_key_candidates("backbone.conv1.weight"),
            ["bev_encoder.backbone.conv1.weight", "bev_encoder.conv1.weight"])
        self.assertEqual(
            merger.bev_key_candidates("stem.conv.weight"),
            ["bev_encoder.stem.conv.weight", "bev_encoder.stem.conv.weight",
             "bev_encoder.backbone.stem.conv.weight", "bev_encoder.conv.weight"])
        # 某些 base 版本没有 backbone 段：应回退到 bev_encoder.X
        mapping, unmatched = merger.map_bev_keys(
            ["backbone.conv1.weight", "stem.conv.weight", "backbone.missing"],
            ["bev_encoder.conv1.weight", "bev_encoder.stem.conv.weight"])
        self.assertEqual(mapping["bev_encoder.conv1.weight"],
                         "backbone.conv1.weight")
        self.assertEqual(mapping["bev_encoder.stem.conv.weight"],
                         "stem.conv.weight")
        self.assertEqual(unmatched, ["backbone.missing"])

    def test_lora_key_variants(self) -> None:
        """训练键 / PEFT 键 / 非 LoRA 键的解析。"""
        self.assertEqual(
            merger.normalize_lora_base_key(
                "model.language_model.model.layers.0.self_attn."
                "k_proj_mot_gen.lora_A.weight"),
            ("language_model.model.layers.0.self_attn.k_proj_mot_gen.weight", "A"))
        self.assertEqual(
            merger.normalize_lora_base_key(
                "base_model.model.model.language_model.model.layers.0."
                "self_attn.v_proj_mot_gen.lora_B.default.weight"),
            ("language_model.model.layers.0.self_attn.v_proj_mot_gen.weight", "B"))
        self.assertIsNone(
            merger.normalize_lora_base_key(
                "model.language_model.model.layers.0.self_attn.q_proj.weight"))

    def test_out_dir_guard(self) -> None:
        """已有非空 out 目录时拒绝覆盖，保护他人数据。"""
        self._run()  # 第一次正常写出
        with self.assertRaises(FileExistsError):
            self._run()  # 第二次必须拒绝


if __name__ == "__main__":
    unittest.main(verbosity=2)
