#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""离线把 r5 的 LoRA + BEV adapter 权重合并进 checkpoint 副本。

背景：服务端运行时加载 adapter 会因为 PEFT key 名 / dtype / BEV 首层通道数
不匹配反复失败。本脚本一次性生成一个"普通 base checkpoint"副本：

1. LoRA：对每个目标权重 W 计算 W' = W + (alpha / r) * B @ A；
   训练键 ``model.language_model.model.layers.N.self_attn.X.lora_A.weight``
   映射到 base 键 ``language_model.model.layers.N.self_attn.X.weight``。
2. BEV：``bev_adapter.safetensors`` 的 ``backbone.*`` / ``stem.*`` 覆盖到
   base 的 ``bev_encoder.*``（自动探测是否含 ``backbone`` 段）；首层 6ch
   权重直接整张覆盖，不要求 shape 与 base 首层一致。
3. 分片写出 ``model-0000X-of-0000Y.safetensors`` + index.json，并复制
   config / tokenizer / bev_config 等元数据文件。

关键约束：13GB base checkpoint 不整份读入内存——用 safetensors safe_open
逐张量读取、逐分片写出；内存峰值约为一个分片 + 单张最大权重。
不修改原 checkpoint / adapter，只在 --out 新目录写文件。

用法示例（在权重所在机器执行）::

    python tools/merge_r5_weights.py \
        --base-checkpoint /path/Automot/checkpoints \
        --lora-dir /path/sft_out_r5/final \
        --bev-adapter /path/sft_out_r5/final/bev_adapter.safetensors \
        --out /path/checkpoints_r5_merged \
        --dry-run

Python 3.10；依赖 torch + safetensors。
"""
from __future__ import annotations

import argparse
import glob
import json
import os
import shutil
import sys
from typing import Any, Dict, Iterable, Iterator, List, Optional, Tuple

try:
    import torch
    from safetensors import safe_open
    from safetensors.torch import save_file
except ImportError as exc:  # pragma: no cover - 取决于运行环境
    raise SystemExit(
        "本脚本需要 torch 和 safetensors：%s\n"
        "可先用工作站 conda 环境（例如 ivfc-model）执行。" % exc
    )

DEFAULT_SHARD_GB = 4.0
VIDEO_ARCHITECTURES = ("video_resnet18", "video_swin_tiny")
META_SUFFIXES = (".json", ".txt", ".model", ".vocab")


def log(msg: str) -> None:
    """统一输出，便于 dry-run 日志留档。"""
    print(msg, flush=True)


# ---------------------------------------------------------------------------
# 文件解析 / 工具
# ---------------------------------------------------------------------------
def resolve_base_files(checkpoint_dir: str) -> List[str]:
    """解析 base checkpoint 的 safetensors 文件（单文件或分片）。"""
    if not os.path.isdir(checkpoint_dir):
        raise FileNotFoundError("base checkpoint 目录不存在: %s" % checkpoint_dir)
    single = os.path.join(checkpoint_dir, "model.safetensors")
    if os.path.isfile(single):
        return [single]
    files = sorted(glob.glob(os.path.join(checkpoint_dir, "model-*.safetensors")))
    if not files:
        raise FileNotFoundError(
            "%s 下既无 model.safetensors 也无 model-*.safetensors" % checkpoint_dir)
    return files


def normalize_lora_base_key(key: str) -> Optional[Tuple[str, str]]:
    """把训练侧 LoRA 键解析为 ``(base 权重键, 'A'|'B')``。

    兼容 PEFT ``base_model.model.`` / ``model.`` 前缀以及
    ``lora_A.default.weight`` 的 adapter 名写法。返回 None 表示非 LoRA 张量。
    """
    k = str(key)
    for prefix in ("base_model.model.", "model."):
        while k.startswith(prefix):
            k = k[len(prefix):]
    kind = ""
    if ".lora_A." in k:
        kind, marker = "A", ".lora_A."
    elif ".lora_B." in k:
        kind, marker = "B", ".lora_B."
    else:
        return None
    stem = k.split(marker, 1)[0]
    if not stem:
        return None
    return stem + ".weight", kind


def normalize_base_key(key: str) -> str:
    """base 权重键归一化：去掉可选的 ``model.`` 前缀便于匹配。"""
    return key[len("model."):] if key.startswith("model.") else key


def load_lora_config(lora_dir: str) -> Dict[str, Any]:
    """读 adapter_config.json，取 r / alpha / target_modules。"""
    path = os.path.join(lora_dir, "adapter_config.json")
    if not os.path.isfile(path):
        raise FileNotFoundError("缺少 adapter_config.json: %s" % path)
    with open(path, "r", encoding="utf-8") as fh:
        cfg = json.load(fh)
    if not isinstance(cfg, dict):
        raise ValueError("adapter_config.json 顶层必须是对象: %s" % path)
    return cfg


def read_lora_state(lora_dir: str) -> Dict[str, "torch.Tensor"]:
    """加载 LoRA 增量（几十 MB，可整份读入）。"""
    path = os.path.join(lora_dir, "adapter_model.safetensors")
    if not os.path.isfile(path):
        raise FileNotFoundError("缺少 adapter_model.safetensors: %s" % path)
    state: Dict[str, Any] = {}
    with safe_open(path, framework="pt", device="cpu") as handle:
        for key in handle.keys():
            state[key] = handle.get_tensor(key)
    return state


def read_tensor_keys(path: str) -> List[str]:
    """只读 safetensors 的键名列表，不加载任何张量数据。"""
    with safe_open(path, framework="pt", device="cpu") as handle:
        return list(handle.keys())


def build_lora_plan(state: Dict[str, "torch.Tensor"]
                    ) -> Dict[str, Dict[str, str]]:
    """构建 ``base 归一化键 -> {'A': key, 'B': key}`` 合并计划。"""
    plan: Dict[str, Dict[str, str]] = {}
    skipped: List[str] = []
    for key in state:
        parsed = normalize_lora_base_key(key)
        if parsed is None:
            skipped.append(key)
            continue
        base_key, kind = parsed
        plan.setdefault(base_key, {})[kind] = key
    for base_key, pair in plan.items():
        if "A" not in pair or "B" not in pair:
            raise ValueError(
                "LoRA 目标 %s 缺少 %s 张量" %
                (base_key, "lora_A" if "A" not in pair else "lora_B"))
    if not plan:
        raise ValueError("adapter_model.safetensors 中没有任何 lora_A/lora_B 张量")
    if skipped:
        log("[merge] 忽略 %d 个非 LoRA 张量，样例: %s" %
            (len(skipped), skipped[:3]))
    return plan


def lora_scale(cfg: Dict[str, Any], plan: Dict[str, Dict[str, str]],
               state: Dict[str, "torch.Tensor"]) -> float:
    """计算 alpha / r；配置缺失时从 A 的形状推断 r，alpha 默认等于 r。"""
    raw_r = cfg.get("r", cfg.get("lora_r"))
    raw_alpha = cfg.get("lora_alpha", cfg.get("alpha"))
    try:
        r = int(raw_r) if raw_r is not None else 0
    except (TypeError, ValueError):
        r = 0
    if r <= 0:
        first_a = next(iter(plan.values()))["A"]
        r = int(tuple(state[first_a].shape)[0])
        log("[merge] WARN adapter_config 未给出有效 r，从 %s 推断 r=%d" %
            (first_a, r))
    try:
        alpha = float(raw_alpha) if raw_alpha is not None else 0.0
    except (TypeError, ValueError):
        alpha = 0.0
    if alpha <= 0:
        alpha = float(r)
        log("[merge] WARN adapter_config 未给出有效 alpha，采用 alpha=r")
    if r <= 0:
        raise ValueError("LoRA rank 必须为正整数")
    return alpha / float(r)


def target_leaves(cfg: Dict[str, Any]) -> List[str]:
    """从配置解析 target_modules（list / dict / 逗号串）。"""
    raw = cfg.get("target_modules") or []
    if isinstance(raw, dict):
        raw = list(raw)
    if isinstance(raw, str):
        return [x.strip() for x in raw.split(",") if x.strip()]
    return [str(x).strip() for x in raw if str(x).strip()]


def merge_lora_weight(weight: "torch.Tensor", a: "torch.Tensor",
                      b: "torch.Tensor", scale: float,
                      key: str) -> "torch.Tensor":
    """W' = W + scale * B @ A；在 fp32 累加后转回原 dtype，避免 bf16 精度损失。"""
    if a.ndim != 2 or b.ndim != 2:
        raise ValueError("%s 的 LoRA A/B 必须是二维张量" % key)
    out_dim, rank = tuple(b.shape)
    rank_a, in_dim = tuple(a.shape)
    if rank != rank_a or tuple(weight.shape) != (out_dim, in_dim):
        raise ValueError(
            "%s LoRA shape 不匹配: W=%s B=%s A=%s" %
            (key, tuple(weight.shape), tuple(b.shape), tuple(a.shape)))
    delta = torch.matmul(
        b.detach().to(torch.float32), a.detach().to(torch.float32))
    merged = weight.detach().to(torch.float32) + delta * float(scale)
    return merged.to(dtype=weight.dtype)


# ---------------------------------------------------------------------------
# BEV 键映射
# ---------------------------------------------------------------------------
def bev_key_candidates(key: str) -> List[str]:
    """给出 adapter 键在 base checkpoint 中可能的键名（按优先级）。

    官方 exporter 写的是 ``backbone.*`` / ``stem.*``；base checkpoint 统一用
    ``bev_encoder.*`` 前缀，但内部是否还有 ``backbone.`` 段在不同版本里不一
    致，因此两类候选都生成，运行时按 base 实际键集选择。
    """
    k = str(key)
    if k.startswith("base_model.model."):
        k = k[len("base_model.model."):]
    if k.startswith("bev_encoder."):
        k = k[len("bev_encoder."):]
    if k.startswith("backbone."):
        inner = k[len("backbone."):]
        return ["bev_encoder." + k, "bev_encoder." + inner]
    if k.startswith("stem."):
        inner = k[len("stem."):]
        return [
            "bev_encoder.stem." + inner,
            "bev_encoder." + k,
            "bev_encoder.backbone.stem." + inner,
            "bev_encoder." + inner,
        ]
    return ["bev_encoder." + k, "bev_encoder.backbone." + k]


def map_bev_keys(adapter_keys: Iterable[str],
                 base_keys: Iterable[str]) -> Tuple[Dict[str, str], List[str]]:
    """建立 ``base 键 -> adapter 键`` 映射；未匹配上的键单独返回。"""
    available = set(base_keys)
    mapping: Dict[str, str] = {}
    unmatched: List[str] = []
    for key in adapter_keys:
        candidates = bev_key_candidates(key)
        hit = next((c for c in candidates if c in available), None)
        if hit is None:
            unmatched.append(key)
        elif hit in mapping:
            log("[merge] WARN 多个 BEV 键映射到 %s，后者忽略: %s" %
                (hit, key))
        else:
            mapping[hit] = key
    return mapping, unmatched


def load_bev_state(path: str) -> Dict[str, "torch.Tensor"]:
    """加载 BEV adapter（约 213MB，远小于 base checkpoint）。"""
    if not os.path.isfile(path):
        raise FileNotFoundError("BEV adapter 不存在: %s" % path)
    state: Dict[str, Any] = {}
    with safe_open(path, framework="pt", device="cpu") as handle:
        for key in handle.keys():
            state[key] = handle.get_tensor(key)
    return state


# ---------------------------------------------------------------------------
# 分片写出
# ---------------------------------------------------------------------------
class ShardWriter:
    """逐张量累积、按字节阈值切片的 safetensors 写出器。

    先用临时文件名写，finalize 时才知道总分片数，再统一改成 HF 约定的
    ``model-00001-of-000NN.safetensors`` 并生成 index.json。
    """

    def __init__(self, out_dir: str, max_bytes: int):
        self.out_dir = out_dir
        self.max_bytes = int(max_bytes)
        self.parts: List[Dict[str, Any]] = []
        self.buf: Dict[str, "torch.Tensor"] = {}
        self.buf_bytes = 0
        self.weight_map: Dict[str, str] = {}
        self.total_size = 0
        os.makedirs(out_dir, exist_ok=True)

    def add(self, key: str, tensor: "torch.Tensor") -> None:
        if key in self.weight_map:
            raise ValueError("输出出现重复键: %s" % key)
        tensor = tensor.detach().contiguous()
        nbytes = tensor.numel() * tensor.element_size()
        if self.buf and self.buf_bytes + nbytes > self.max_bytes:
            self.flush()
        name = "model-%05d.part" % (len(self.parts) + 1)
        self.buf[key] = tensor
        self.buf_bytes += nbytes
        self.total_size += nbytes

    def flush(self) -> None:
        if not self.buf:
            return
        name = "model-%05d.part" % (len(self.parts) + 1)
        save_file(self.buf, os.path.join(self.out_dir, name))
        self.parts.append({"name": name, "keys": list(self.buf)})
        for key in self.buf:
            self.weight_map[key] = name
        self.buf = {}
        self.buf_bytes = 0

    def finalize(self) -> str:
        """改名分片并写 index.json，返回 index 路径。"""
        self.flush()
        total = len(self.parts)
        if total == 0:
            raise RuntimeError("没有任何张量可写出")
        width = max(5, len(str(total)))
        final_names: List[str] = []
        rename_map: Dict[str, str] = {}
        for idx, part in enumerate(self.parts, 1):
            final = "model-%0*d-of-%0*d.safetensors" % (
                width, idx, width, total)
            os.replace(os.path.join(self.out_dir, part["name"]),
                       os.path.join(self.out_dir, final))
            rename_map[part["name"]] = final
            final_names.append(final)
        for key, name in self.weight_map.items():
            self.weight_map[key] = rename_map[name]
        index = {
            "metadata": {"total_size": int(self.total_size)},
            "weight_map": dict(sorted(self.weight_map.items())),
        }
        index_path = os.path.join(self.out_dir, "model.safetensors.index.json")
        with open(index_path, "w", encoding="utf-8") as fh:
            json.dump(index, fh, ensure_ascii=False, indent=2)
            fh.write("\n")
        log("[merge] 写出 %d 个分片，共 %d 个张量，%.2f GiB -> %s" %
            (total, len(self.weight_map), self.total_size / 1024 ** 3,
             self.out_dir))
        log("[merge] 分片样例: %s" % final_names[:2])
        return index_path


# ---------------------------------------------------------------------------
# 元数据复制 / BEV 配置补丁
# ---------------------------------------------------------------------------
def copy_metadata(base_dir: str, out_dir: str) -> List[str]:
    """复制 config / tokenizer / bev_config 等小元数据文件（不软链，便于搬移）。"""
    copied: List[str] = []
    for name in sorted(os.listdir(base_dir)):
        src = os.path.join(base_dir, name)
        if not os.path.isfile(src):
            continue
        if name == "model.safetensors" or name == "model.safetensors.index.json":
            continue
        if name.endswith(".safetensors") or name.endswith(".pth") \
                or name.endswith(".pt") or name.endswith(".bin"):
            continue
        if not (name.endswith(META_SUFFIXES) or "tokenizer" in name.lower()):
            continue
        dst = os.path.join(out_dir, name)
        if os.path.abspath(src) == os.path.abspath(dst):
            continue
        shutil.copy2(src, dst)
        copied.append(name)
    log("[merge] 复制 %d 个元数据文件: %s" % (len(copied), copied[:6]))
    return copied


def patch_bev_config(out_dir: str, bev_channels: int) -> bool:
    """让 base loader 以 6ch 首层构造 BEV backbone（非 video 架构）。

    ``BEVEncoderBackboneExtractor`` 只按 ``bev_config.json`` 构造模型，不会
    调用运行时的 stem patch；若不把 lidar_seq_len 改到 6，合并后的 6ch 权重
    会因 shape 不匹配被 strict=False 静默跳过。video 架构无法用配置表达，
    返回 False 由调用方提示。
    """
    path = os.path.join(out_dir, "bev_config.json")
    if not os.path.isfile(path):
        log("[merge] WARN 未找到 bev_config.json，无法让 base loader 构造 6ch 首层")
        return False
    with open(path, "r", encoding="utf-8") as fh:
        payload = json.load(fh)
    if not isinstance(payload, dict):
        log("[merge] WARN bev_config.json 顶层不是对象，跳过通道补丁")
        return False
    # jsonpickle 可能把状态放在 py/state 里，也可能平铺在顶层。
    state = payload.get("py/state") if isinstance(
        payload.get("py/state"), dict) else payload
    arch = str(state.get("lidar_architecture", ""))
    if arch in VIDEO_ARCHITECTURES:
        log("[merge] WARN video 架构 %s 不能用 lidar_seq_len 表达 %dch，"
            "需在服务端 patch stem" % (arch, bev_channels))
        return False
    ground = bool(state.get("use_ground_plane", False))
    per_frame = 1 + int(ground)
    if bev_channels % per_frame != 0:
        log("[merge] WARN %dch 不能被每帧 %d 通道整除，跳过配置补丁" %
            (bev_channels, per_frame))
        return False
    seq = max(1, int(bev_channels // per_frame))
    old = state.get("lidar_seq_len")
    state["lidar_seq_len"] = seq
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(payload, fh, ensure_ascii=False, indent=2)
        fh.write("\n")
    log("[merge] bev_config.json: lidar_seq_len %s -> %d（base loader 构造 %dch 首层）" %
        (old, seq, bev_channels))
    return True


# ---------------------------------------------------------------------------
# dry-run
# ---------------------------------------------------------------------------
def dry_run(args: argparse.Namespace) -> int:
    """只扫描键名 / 配置并打印统计，完全不写盘。"""
    cfg = load_lora_config(args.lora_dir)
    lora_state = read_lora_state(args.lora_dir)
    plan = build_lora_plan(lora_state)
    scale = lora_scale(cfg, plan, lora_state)
    files = resolve_base_files(args.base_checkpoint)
    base_keys: List[str] = []
    for path in files:
        base_keys.extend(read_tensor_keys(path))
    matched = [k for k in base_keys if normalize_base_key(k) in plan]
    log("[dry-run] base 文件 %d 个，张量 %d 个" % (len(files), len(base_keys)))
    log("[dry-run] LoRA: r/alpha 配置 -> scale=%.6g，plan=%d 个目标，"
        "base 命中 %d 个" % (scale, len(plan), len(matched)))
    log("[dry-run] target_modules=%s" % target_leaves(cfg))
    log("[dry-run] LoRA 键样例: %s" % list(plan)[:3])
    log("[dry-run] base 命中样例: %s" % matched[:3])
    missing = sorted(set(plan) - {normalize_base_key(k) for k in base_keys})
    if missing:
        log("[dry-run] WARN %d 个 LoRA 目标在 base 中不存在，样例: %s" %
            (len(missing), missing[:5]))

    if args.bev_adapter:
        bev_keys = []
        with safe_open(args.bev_adapter, framework="pt", device="cpu") as handle:
            bev_keys = list(handle.keys())
        bev_map, unmatched = map_bev_keys(bev_keys, base_keys)
        log("[dry-run] BEV: adapter 张量 %d 个，命中 base %d 个，未匹配 %d 个" %
            (len(bev_keys), len(bev_map), len(unmatched)))
        log("[dry-run] BEV 映射样例: %s" %
            ["%s -> %s" % (v, k) for k, v in list(bev_map.items())[:3]])
        if unmatched:
            log("[dry-run] BEV 未匹配样例（将新增键）: %s" % unmatched[:5])

    index_path = os.path.join(args.base_checkpoint, "model.safetensors.index.json")
    total = None
    if os.path.isfile(index_path):
        with open(index_path, "r", encoding="utf-8") as fh:
            idx = json.load(fh)
        total = (idx.get("metadata") or {}).get("total_size")
    shard_bytes = int(args.max_shard_gb * 1024 ** 3)
    log("[dry-run] 预计分片数: %s（每片上限 %.2f GiB）" %
        ("%d" % max(1, -(-int(total) // shard_bytes)) if total else "未知",
         args.max_shard_gb))
    log("[dry-run] 不写盘；out=%s（未创建）" % os.path.abspath(args.out))
    return 0


# ---------------------------------------------------------------------------
# 正式合并
# ---------------------------------------------------------------------------
def run_merge(args: argparse.Namespace) -> int:
    base_dir = os.path.abspath(args.base_checkpoint)
    out_dir = os.path.abspath(args.out)
    if out_dir in (base_dir, os.path.abspath(args.lora_dir or base_dir)):
        raise ValueError("--out 不能等于 base / lora 目录")
    if os.path.exists(out_dir) and os.listdir(out_dir):
        raise FileExistsError("--out 目录必须不存在或为空: %s" % out_dir)

    cfg = load_lora_config(args.lora_dir)
    lora_state = read_lora_state(args.lora_dir)
    plan = build_lora_plan(lora_state)
    scale = lora_scale(cfg, plan, lora_state)
    leaves = target_leaves(cfg)
    log("[merge] LoRA plan=%d 个目标，scale=alpha/r=%.6g，targets=%s" %
        (len(plan), scale, leaves[:6]))

    files = resolve_base_files(base_dir)
    base_keys: List[str] = []
    for path in files:
        base_keys.extend(read_tensor_keys(path))

    bev_state: Dict[str, "torch.Tensor"] = {}
    bev_map: Dict[str, str] = {}
    unmatched_bev: List[str] = []
    if args.bev_adapter:
        bev_state = load_bev_state(args.bev_adapter)
        bev_map, unmatched_bev = map_bev_keys(bev_state.keys(), base_keys)
        log("[merge] BEV 权重 %d 个，覆盖 base 键 %d 个；未匹配 %d 个（将新增）" %
            (len(bev_state), len(bev_map), len(unmatched_bev)))
        log("[merge] BEV 映射样例: %s" %
            ["%s -> %s" % (v, k) for k, v in list(bev_map.items())[:3]])

    matched = [k for k in base_keys if normalize_base_key(k) in plan]
    if not matched:
        raise ValueError("LoRA 目标与 base 权重没有任何交集，请检查键名映射")
    absent = sorted(set(plan) - {normalize_base_key(k) for k in base_keys})
    if absent:
        log("[merge] WARN %d 个 LoRA 目标在 base 中不存在，样例: %s" %
            (len(absent), absent[:5]))
    log("[merge] base 文件 %d 个，张量 %d 个，待合并 LoRA %d 个" %
        (len(files), len(base_keys), len(matched)))

    writer = ShardWriter(out_dir, int(args.max_shard_gb * 1024 ** 3))
    merged_count = 0
    bev_count = 0
    total = len(base_keys)
    done = 0
    for path in files:
        with safe_open(path, framework="pt", device="cpu") as handle:
            for key in handle.keys():
                tensor = handle.get_tensor(key)
                norm = normalize_base_key(key)
                pair = plan.get(norm)
                if pair is not None:
                    tensor = merge_lora_weight(
                        tensor, lora_state[pair["A"]], lora_state[pair["B"]],
                        scale, key)
                    merged_count += 1
                bev_key = bev_map.get(key)
                if bev_key is not None:
                    override = bev_state[bev_key]
                    if tuple(override.shape) != tuple(tensor.shape):
                        log("[merge] BEV 首层/形状覆盖（允许）: %s %s -> %s" %
                            (key, tuple(tensor.shape), tuple(override.shape)))
                    tensor = override.to(dtype=tensor.dtype)
                    bev_count += 1
                writer.add(key, tensor)
                done += 1
                if done % 200 == 0:
                    log("[merge] 进度 %d/%d" % (done, total))
        del handle

    # BEV 中未匹配到 base 的键：保留为新增张量，避免丢失训练权重。
    for adapter_key in unmatched_bev:
        new_key = bev_key_candidates(adapter_key)[0]
        if new_key in writer.weight_map:
            continue
        writer.add(new_key, bev_state[adapter_key].contiguous())
        log("[merge] 新增 BEV 键（base 无对应项）: %s" % new_key)

    writer.finalize()
    copy_metadata(base_dir, out_dir)
    if args.bev_adapter and args.patch_bev_config:
        patch_bev_config(out_dir, int(args.bev_channels))
    log("[merge] 完成：LoRA 合并 %d 个，BEV 覆盖 %d 个，新增 BEV %d 个 -> %s" %
        (merged_count, bev_count, len(unmatched_bev), out_dir))
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--base-checkpoint", required=True,
                        help="base checkpoint 目录（含 model.safetensors 或分片）")
    parser.add_argument("--lora-dir", required=True,
                        help="r5 训练产物目录（adapter_config.json + adapter_model.safetensors）")
    parser.add_argument("--bev-adapter", default="",
                        help="bev_adapter.safetensors 路径；不传则只合并 LoRA")
    parser.add_argument("--out", required=True,
                        help="输出目录（必须不存在或为空；原权重不会被修改）")
    parser.add_argument("--dry-run", action="store_true",
                        help="只打印将合并的权重数量与键名样例，不写盘")
    parser.add_argument("--max-shard-gb", type=float, default=DEFAULT_SHARD_GB,
                        help="输出分片大小上限（GiB，默认 4）")
    parser.add_argument("--bev-channels", type=int, default=6,
                        help="BEV 输入通道数（用于配置补丁，默认 6）")
    parser.add_argument("--patch-bev-config",
                        action=argparse.BooleanOptionalAction, default=True,
                        help="合并 BEV 时把 bev_config.json 的 lidar_seq_len 改为通道数，"
                             "使 base loader 构造 6ch 首层（默认开启）")
    return parser


def main(argv: Optional[List[str]] = None) -> int:
    args = build_parser().parse_args(argv)
    if args.max_shard_gb <= 0:
        raise ValueError("--max-shard-gb 必须为正数")
    if args.bev_channels <= 0:
        raise ValueError("--bev-channels 必须为正整数")
    try:
        if args.dry_run:
            return dry_run(args)
        return run_merge(args)
    except Exception as exc:
        print("[merge] ERROR %s: %s" % (type(exc).__name__, exc),
              file=sys.stderr, flush=True)
        return 1


if __name__ == "__main__":
    sys.exit(main())
