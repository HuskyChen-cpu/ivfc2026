#!/usr/bin/env python3
"""IVFC 两阶段训练路线 —— 阶段一 SFT 脚本骨架。

目标：冻结 UE（Qwen3-VL-4B 理解专家 / 视觉塔），只训练改造后的 BEV 编码器 +
AE（动作专家，AutoMoT 中的 ``*_mot_gen`` / waypoints_head 等，约 1.6B），
用「决策 token 交叉熵 + 6x2 轨迹 L1」联合损失做监督微调。

设计原则
--------
1. **不重写模型加载**：构造 AutoMoT / Qwen3-VL 子模块与读取 checkpoint 时，直接复用
   ``Automot/train/train_automot.py`` 中的 ``load_safetensors_weights`` /
   ``convert_model_dtype_with_exceptions`` 思路与 ``mot.modeling.automot`` 的官方类。
2. **不实现 BEV 适配**：BEV 编码器由另一子代理的 ``ivfc_bev_adapter`` /
   ``ivfc_fusion`` 提供。本脚本只按约定接口调用 factory，拿到 nn.Module 后挂到
   ``model.ivfc_bev_adapter`` 上。
3. **依赖惰性导入**：顶层只有标准库，因此 ``py_compile`` 与纯 Python 单测在没有
   torch / transformers / peft 的环境里也能跑；真实模型只在 ``build_model()`` 里加载。

4. **显存/内存守卫**：``train()`` 每 N step（默认 50）或每个 epoch 结束调用
   ``torch.cuda.empty_cache()``，并打印 ``max_memory_allocated`` 峰值；显存逼近上限
   或捕获 OOM 时把（未来 DataLoader 的）``num_workers`` 自动降为 0。BEV 真实前向
   的 .pt 默认用 mmap 按需加载（``--mmap-features``），避免一次性读入几百 MB。

5. **r6 增量训练扩展**：``--class-weights`` 按决策 token id 给 CE 加权（向量长度
   等于 lm_head 词表，默认全 1.0；B 方案整串 decision 的每个 CE 位置按自身
   token id 取权重），类别名经 ``--decision-class-ids`` 用 tokenizer.encode 真实
   字符串解析；``--save-steps`` 每 N 个优化器 step 存一次 ckpt_step_N。

6. **r7 修正**：r6 的 ``brake=刹车`` 在 r6 batch1 数据上**映射落空**——真实
   decision_token 是 ``stop+straight, ...`` 这样的英文串，词表里没有「刹车」。
   ``--class-weights-by-substring`` 直接按 decision_token 文本的英文子串
   （stop / straight / left / right / slow）匹配并取真实 token id，避免映射静默
   失效；``--val-num-cases`` / ``--val-cases`` 按 case 分组留出验证集（不按帧
   随机切），每个 epoch 末只监控验证集 loss，不参与反向传播。

7. **固定黄金验证集**：``--golden-val-cases`` / YAML ``golden_val_cases`` 指定
    固定 case_id 列表（逗号分隔或 JSON/TSV 文件），所有轮次共用同一份验证集，
    使 val CE 可横比。列表与当前数据取交集：找不到的 case 只警告（新 case 可能
    尚未采集），不报错、不编造；其余 case 全部进训练集。golden 优先于
    ``--val-num-cases``，验证 loss 日志在原有格式后追加 ``golden=true`` 标记，
    并把 requested/used/missing 列表写入 ``sft_args.json`` 与 ``golden_val.json``。

本文件是*骨架*：不负责实际训练、不连接仿真器、不改动 leaderboard/evaluation。
"""

from __future__ import annotations

import argparse
import importlib
import inspect
import json
import math
import os
import random
import re
import sys
from collections import Counter, OrderedDict
from dataclasses import dataclass, field
from typing import Any, Dict, Iterable, List, Mapping, Optional, Sequence, Tuple

# --------------------------------------------------------------------------------------
# 路径与常量
# --------------------------------------------------------------------------------------

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AUTOMOT_ROOT = os.path.join(REPO_ROOT, "Automot")
MOT_ROOT = os.path.join(AUTOMOT_ROOT, "mot")

# 与官方 train_automot.py 的 ModelArguments / TrainingArguments 默认值保持一致
DEFAULT_QWEN3VL_PATH = "Qwen/Qwen3-VL-4B-Instruct"
DEFAULT_LLM_PATH = "Qwen/Qwen3-4B-Thinking-2507"

# 显存守卫默认值（CLI 可覆盖；环境变量 IVFC_NUM_WORKERS 可覆盖 num_workers）。
DEFAULT_EMPTY_CACHE_STEPS = 50
DEFAULT_NUM_WORKERS = 2
DEFAULT_BEV_CACHE_SIZE = 8         # 与 ivfc_model_adapter.DEFAULT_BEV_CACHE_SIZE 一致
MEMORY_WARN_RATIO = 0.9            # 峰值达到总显存 90% 即视为告警
NUM_WORKERS_ENV = "IVFC_NUM_WORKERS"

# Qwen3-VL / Qwen3 lm_head 词表大小（class weights 向量长度）。真实模型如果在
# config / lm_head 上报告了别的词表大小，以模型为准；这里只是离线默认值。
DEFAULT_CLASS_WEIGHTS_VOCAB_SIZE = 151936

# 固定黄金验证集审计文件（与 sft_args.json 同目录）
GOLDEN_VAL_FILENAME = "golden_val.json"

# UE（理解专家）= 语言模型主干 + 视觉塔 + 理解侧 connector/queries/position 等
UE_KEYWORDS: Tuple[str, ...] = (
    "language_model.",
    "vision_model.",
    "visual.",
    "vit.",
    "reasoning_queries",
    "reasoning_projector",
    "embed_tokens",
    "lm_head",
    "rotary_emb",
)
# AE（动作专家）= MoT 生成分支 + 轨迹/路由/速度 head + 动作 query
AE_KEYWORDS: Tuple[str, ...] = (
    "mot_gen",
    "_gen.",
    "waypoints_head",
    "route_head",
    "route_queries",
    "velocity_head",
    "action_query",
    "action_queries",
    "target_point_encoder",
)
# AE 注意力块的默认 LoRA 目标：MoT 生成分支的注意力投影层（每个 decoder layer 的
# ``self_attn`` 里都有一组）。q_proj/k_proj/v_proj/o_proj（无 _mot_gen 后缀）属于
# UE 理解侧，绝不能成为目标。
AE_ATTENTION_LINEAR_PATTERNS: Tuple[str, ...] = (
    "q_proj_mot_gen",
    "k_proj_mot_gen",
    "v_proj_mot_gen",
    "o_proj_mot_gen",
)
# 用于判断某个注意力模块是否属于 AE（而非 UE 理解侧注意力）。
AE_ATTENTION_HINTS: Tuple[str, ...] = ("mot_gen", "action_expert", "generation")
# BEV 编码器 = 官方 1512->hidden 投影 + 新挂载的 IVFC BEV 适配模块
BEV_KEYWORDS: Tuple[str, ...] = (
    "bev_encoder",
    "bev_adapter",
    "ivfc_bev",
    "bev_fusion",
    "bev_proj",
)


def append_automot_paths() -> None:
    """把 AutoMoT 的 Automot/ 与 mot/ 放进 sys.path（与官方入口一致）。"""
    # 逆序 insert(0)：最终 AUTOMOT_ROOT 在最前，使 `train.train_automot`
    # 解析到官方 Automot/train/train_automot.py，而不是本脚本所在的 train/ 目录。
    for path in (REPO_ROOT, MOT_ROOT):
        if path not in sys.path:
            sys.path.insert(0, path)
    if AUTOMOT_ROOT in sys.path:
        sys.path.remove(AUTOMOT_ROOT)
    sys.path.insert(0, AUTOMOT_ROOT)
    fork = os.environ.get("TRANSFORMERS_FORK", "")
    if fork and fork not in sys.path:
        sys.path.insert(0, fork)


# --------------------------------------------------------------------------------------
# argparse / YAML 配置
# --------------------------------------------------------------------------------------


def env_num_workers(default: int = DEFAULT_NUM_WORKERS) -> int:
    """读取 ``IVFC_NUM_WORKERS``；非法值只 warning，不阻断 dry-run / 单测。"""
    raw = os.environ.get(NUM_WORKERS_ENV, "")
    if not raw:
        return int(default)
    try:
        value = int(raw)
    except (TypeError, ValueError):
        print(f"[ivfc_sft] WARN {NUM_WORKERS_ENV}={raw!r} 不是整数，"
              f"使用默认值 {default}", file=sys.stderr, flush=True)
        return int(default)
    if value < 0:
        print(f"[ivfc_sft] WARN {NUM_WORKERS_ENV}={value} 为负数，已钳到 0",
              file=sys.stderr, flush=True)
        return 0
    return value


def resolve_num_workers(args: Optional[argparse.Namespace] = None,
                        *, memory_pressure: bool = False) -> int:
    """未来 DataLoader 的 worker 数：显存告警时强制 0，否则取 CLI/env 值。"""
    if memory_pressure:
        return 0
    value = int(getattr(args, "num_workers", DEFAULT_NUM_WORKERS)
                if args is not None else DEFAULT_NUM_WORKERS)
    return max(0, value)


def build_argparser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        description="IVFC stage-1 SFT: frozen UE + trainable BEV encoder / action expert.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )

    # --- 数据与输出 ---
    p.add_argument("--data-jsonl", default="", help="自动标注 SFT 数据（JSONL，每行一条）。")
    p.add_argument("--checkpoint", default=os.environ.get("AUTOMOT_MODEL_PATH", ""),
                   help="AutoMoT checkpoint 目录（权重与 config/tokenizer 来源）。")
    p.add_argument("--output-dir", default="sft_out", help="checkpoint / 日志输出目录。")
    p.add_argument("--config", default="", help="可选 YAML 配置文件（见 train/configs/ivfc_sft.yaml）。")

    # --- 训练超参 ---
    p.add_argument("--lr", type=float, default=1e-4, help="AdamW 学习率。")
    p.add_argument("--head-lr", type=float, default=0.0,
                   help="--unfreeze-heads 的独立学习率；<=0 表示与 --lr 相同。"
                        "官方 head 很敏感，解冻时通常需要比 LoRA 更小的 lr。")
    p.add_argument("--epochs", type=int, default=3)
    p.add_argument("--batch-size", type=int, default=4)
    p.add_argument("--grad-accum", type=int, default=1)
    p.add_argument("--traj-weight", type=float, default=1.0, help="轨迹 L1 损失权重 lambda。")
    p.add_argument("--route-weight", type=float, default=1.0, help="20 个 spatial route points L1 权重。")
    p.add_argument("--max-length", type=int, default=2048, help="prompt token 截断长度。")
    p.add_argument("--seed", type=int, default=42)
    p.add_argument("--val-steps", type=int, default=0,
                   help="每 N 个 optimizer step 做一次验证；0=仅 epoch 末（旧行为）。")
    p.add_argument("--save-steps", type=int, default=0,
                   help="每 N 个优化器 step 保存一次 LoRA + BEV adapter 到 "
                        "output_dir/ckpt_step_{N}/；0（默认）= 只在训练结束时保存 final，"
                        "保持旧行为不变。")
    # --- 按 case 分组的验证集（r7 防过拟合；默认关闭，行为与旧版一致）---
    p.add_argument("--val-num-cases", type=int, default=0,
                   help="按 case_id 留出 N 个 case 作验证集（不按帧随机切）；"
                        "0（默认）= 不划验证集。用 seed 可复现。")
    p.add_argument("--val-cases", default="",
                   help="显式指定留出 case_id（逗号分隔），优先于 --val-num-cases。")
    p.add_argument("--golden-val-cases", default="",
                   help="固定黄金验证集 case_id 列表（所有轮次共用，便于横比 val CE）："
                        "逗号分隔字符串，或指向 JSON（list / {'golden_val_cases': [...]}）/"
                        "TSV（每行一个 case，可有表头）文件的路径；也可由 YAML "
                        "golden_val_cases 提供。与当前数据取交集，缺失 case 只警告。"
                        "优先级高于 --val-cases / --val-num-cases（同时给出时忽略后者）。")
    p.add_argument("--val-field", default="case_id",
                   help="case 分组字段名（默认 case_id）。")
    p.add_argument("--sample-weight-turn", type=float, default=1.0,
                   help="WeightedRandomSampler：含 left/right 的行权重（1=不加权，r12 用 10）。")
    p.add_argument("--sample-weight-left-aux", type=float, default=1.0,
                   help="WeightedRandomSampler：source=left_aux 的辅助左转行权重（r12 用 8）。")
    p.add_argument("--sample-weight-stop", type=float, default=1.0,
                   help="WeightedRandomSampler：含 stop/slow 的行权重（r12 用 2）。")
    p.add_argument("--sample-weight-case", default="",
                   help="WeightedRandomSampler：按 case_id 加权，格式 "
                        "'S1-0032=3.0,S5-0004=2.0'（逗号分隔；与 turn/stop 权重取 max）。")
    p.add_argument("--replay-ratio", type=float, default=0.15,
                   help="仅记录到 sft_args.json 的 replay 比例；真正的 replay 抽样由 "
                        "ivfc_incremental.py 的 --replay-ratio 控制（r7 用 0.20）。")

    # --- 冻结 / LoRA ---
    p.add_argument("--freeze-ue", dest="freeze_ue", action="store_true", default=True,
                   help="冻结 Qwen3-VL 理解专家（默认开启）。")
    p.add_argument("--no-freeze-ue", dest="freeze_ue", action="store_false",
                   help="关闭 UE 冻结（仅调试用，违背阶段一设定）。")
    p.add_argument("--bev-channels", type=int, default=3, help="输入 BEV 栅格通道数 C。")
    p.add_argument("--no-lora", action="store_true",
                   help="不使用 PEFT LoRA：全量训练 BEV+AE。")
    p.add_argument("--train-bev-only", action="store_true",
                   help="配合 --no-lora：只训练 BEV 编码器，AE 保持冻结。")
    p.add_argument("--lora-rank", type=int, default=16)
    p.add_argument("--lora-alpha", type=int, default=32)
    p.add_argument("--lora-dropout", type=float, default=0.05)
    p.add_argument("--lora-target-regex", default="",
                   help="可选正则：只在匹配该正则的 AE/BEV Linear 上挂 LoRA；"
                        "增量训练可用它把更新限制在 attention 层（UE 仍强制排除）。")
    p.add_argument("--init-lora", default="",
                   help="从已有 PEFT LoRA adapter 目录加载并继续训练（增量轮次用）；"
                        "为空时行为与原来完全一致。")
    p.add_argument("--init-heads", default="",
                   help="加载上一轮导出的 head_params.safetensors（route/waypoints/"
                        "velocity heads），用于 6ch/新 BEV 特征的低成本增量适配；"
                        "为空时保持官方 base heads。")
    p.add_argument("--freeze-base", action="store_true",
                   help="LoRA 模式下冻结所有 base 权重，只更新 LoRA 参数（增量轮次用）。")
    p.add_argument(
        "--freeze-ae", dest="freeze_ae", action="store_true", default=False,
        help="冻结 AE 原始预训练权重（只留 LoRA 参数可训练）；阶段一「UE+AE 全冻结」模式开启。",
    )
    p.add_argument("--no-freeze-ae", dest="freeze_ae", action="store_false",
                   help="关闭 AE 原始权重冻结（旧行为：AE 全量可训练）。")
    p.add_argument(
        "--ae-attention-lora-only", dest="ae_attention_lora_only", action="store_true",
        default=False,
        help="LoRA 只挂在 AE 的注意力块投影层（如 *_proj_mot_gen），不挂 MLP / 输出头 / BEV。",
    )
    p.add_argument(
        "--lora-target-modules", default="",
        help="逗号分隔的 LoRA 目标名（子串匹配）；空 = 自动选择 AE 注意力投影层。"
             "仅在显式指定时覆盖自动选择，仍受 UE 冻结约束。",
    )
    p.add_argument(
        "--unfreeze-heads", default="",
        help="逗号分隔的模块名前缀，在 LoRA/freeze 之后单独解冻（只允许新 head，"
             "例如 route_head,waypoints_head,velocity_head）。空 = 不解冻；"
             "UE 与 AE/backbone 仍保持冻结。",
    )

    # --- 显存 / 训练稳定性 ---
    p.add_argument(
        "--gradient-checkpointing", dest="gradient_checkpointing", action="store_true",
        default=False, help="开启激活梯度检查点（单卡 24GB 必开，约省 30-50%% 激活显存）。",
    )
    p.add_argument("--no-gradient-checkpointing", dest="gradient_checkpointing",
                   action="store_false", help="关闭梯度检查点。")
    # --- mmap 加载 / OOM 守卫（Phase 3）---
    p.add_argument("--mmap-features", dest="mmap_features", action="store_true",
                   default=True,
                   help="BEV .pt 用 torch.load(..., mmap=True, weights_only=True) 按需加载"
                        "（默认开启；旧 torch 自动降级并 warning）。")
    p.add_argument("--no-mmap-features", dest="mmap_features", action="store_false",
                   help="关闭 mmap：退回普通 torch.load（调试用，大 .pt 可能吃满主机内存）。")
    p.add_argument("--empty-cache-steps", type=int, default=DEFAULT_EMPTY_CACHE_STEPS,
                   help="每 N 个 step 调用一次 torch.cuda.empty_cache()；"
                        "<=0 表示只在 epoch 结束时清理（默认 50）。")
    p.add_argument("--bev-cache-size", type=int, default=DEFAULT_BEV_CACHE_SIZE,
                   help="BEV payload 进程内 LRU 容量（默认 8，0 表示不缓存）。")
    p.add_argument("--num-workers", type=int, default=env_num_workers(),
                   help="未来 DataLoader 的 worker 数（默认 2，环境变量 "
                        f"{NUM_WORKERS_ENV} 可覆盖；显存告警时自动降为 0）。")

    # --- 字段映射（适配自动标注 JSONL 的 schema）---
    p.add_argument("--prompt-field", default="prompt")
    # [复核注释] 监督目标：decision_token 整串做 CE；轨迹 6×2 点做 L1。
    p.add_argument("--decision-field", default="decision_token")
    p.add_argument("--traj-field", default="traj")
    p.add_argument("--spatial-field", default="spatial_route_points")
    p.add_argument("--bev-field", default="bev_feature")
    p.add_argument("--decision-vocab", default="",
                   help="可选 JSON：{'左转': 0, ...}；不给时用 tokenizer.encode。")

    # --- 决策类别权重（增量训练：抑制直线、放大刹车/行人等稀有场景）---
    p.add_argument("--class-weights", default="",
                   # [复核注释] class weights：r12 用 straight=0.5 / turn=1.5 / stop=1.5 / slow=1.0。
                   help="决策 token 的 CE 类别权重：逗号分隔的 map，如 "
                        "'straight=0.5,turn=3.0,brake=4.0,pedestrian=5.0'；"
                        "也接受 JSON object（键可为整数 token id）。默认空 = "
                        "全 1.0，行为与旧版一致。")
    p.add_argument("--decision-class-ids", default="",
                   help="类别名 -> decision 文本（或整数 token id）的映射，如 "
                        "'straight=直行,turn=左转'；用 tokenizer.encode 真实字符串得到"
                        "token id，不伪造 id。空时类别名本身当作 decision 文本编码。")
    p.add_argument("--class-weights-vocab-size", type=int,
                   default=DEFAULT_CLASS_WEIGHTS_VOCAB_SIZE,
                   help="class weights 向量长度（默认 151936 = Qwen lm_head 词表）；"
                        "真实模型可从 lm_head.out_features 自动推断。")
    p.add_argument("--class-weights-by-substring", action="store_true", default=False,
                   help="r7 修正：按 JSONL 里真实 decision_token 文本的英文子串匹配"
                        "（stop / straight / left / right / slow），取代易落空的"
                        "『类别名 -> 中文文本』映射；默认关闭，旧行为不变。")
    p.add_argument("--class-weight-substrings", default="",
                   help="类别名 -> 子串的额外映射（仅 --class-weights-by-substring 时生效），"
                        '如 \'{"turn": ["left", "right"], "stop": "stop"}\' 或 '
                        "'turn=left|right,stop=stop'。")
    p.add_argument(
        "--decision-gen-segment", dest="decision_gen_segment", action="store_true",
        default=False,
        help="B 方案（官方对齐）：把 decision 整串 token 作为 CE 标签监督在 reasoning "
             "query 位置（== packed_reasoning_token_indexes == 推理解码位置），不再新建 "
             "gen 文本段（默认关闭，关闭时行为与旧版完全一致）。",
    )
    p.add_argument("--traj-steps", type=int, default=6, help="轨迹点数 T（默认 6x2）。")

    # --- BEV 适配模块接口（另一子代理实现）---
    p.add_argument("--bev-adapter-module", default="mot.modeling.bev_encoder.ivfc_bev_adapter")
    p.add_argument("--bev-adapter-factory", default="IVFCBEVEncoderAdapter")
    p.add_argument("--bev-config", default="",
                   help="BEV backbone 配置目录（含 bev_config.json）；空则用 checkpoint 目录。")
    p.add_argument("--bev-real-forward", action="store_true", default=False,
                   help="启用 BEV 真实前向：按 bev_ref 读取预计算 .pt 的 bev_grid(6,256,256)，"
                        "经 ivfc_bev_adapter 编码成 [B,1512,8,8]；默认关闭保持零占位。")
    p.add_argument("--export-bev-adapter", action="store_true", default=False,
                   help="保存时额外导出 bev_adapter.safetensors（BEV 前端权重）；"
                        "默认关闭，保持旧版产物不变。")

    # --- 官方 loader 所需配置（复用官方默认值）---
    p.add_argument("--qwen3vl-path", default="", help="Qwen3-VL config/tokenizer 目录；空则用 checkpoint。")
    p.add_argument("--llm-path", default=DEFAULT_LLM_PATH)
    p.add_argument("--vit-path", default="")
    p.add_argument("--layer-module", default="Qwen3VLDecoderLayer")
    p.add_argument("--llm-qk-norm", action="store_true", default=True)
    p.add_argument("--no-llm-qk-norm", dest="llm_qk_norm", action="store_false")
    p.add_argument("--tie-word-embeddings", action="store_true", default=True)
    p.add_argument("--no-tie-word-embeddings", dest="tie_word_embeddings", action="store_false")
    p.add_argument("--mot-num-attention-heads", type=int, default=16)
    p.add_argument("--mot-num-key-value-heads", type=int, default=4)
    p.add_argument("--mot-intermediate-size", type=int, default=4864)
    p.add_argument("--visual-und", action="store_true", default=True)
    p.add_argument("--no-visual-und", dest="visual_und", action="store_false")
    p.add_argument("--vit-max-num-patch-per-side", type=int, default=70)
    p.add_argument("--connector-act", default="gelu_pytorch_tanh")
    p.add_argument("--interpolate-pos", action="store_true", default=False)
    p.add_argument("--reasoning-query-dim", type=int, default=588)
    p.add_argument("--reasoning-query-tokens", type=int, default=8)
    p.add_argument("--action-query-dim", type=int, default=588)
    p.add_argument("--action-query-tokens", type=int, default=26)
    p.add_argument("--finetune-from-hf", action="store_true", default=False)
    p.add_argument("--copy-init-mot", action="store_true", default=False)

    # --- 骨架模式 ---
    p.add_argument("--dry-run", action="store_true",
                   help="只打印解析后的配置并退出，不加载模型、不训练。")
    return p


def load_yaml_config(path: str) -> Dict[str, Any]:
    try:
        import yaml  # 仅在需要读配置时导入
    except ImportError as exc:  # pragma: no cover - 环境相关
        raise RuntimeError("读取 YAML 配置需要 PyYAML：pip install pyyaml") from exc
    with open(path, "r", encoding="utf-8") as f:
        data = yaml.safe_load(f) or {}
    if not isinstance(data, dict):
        raise ValueError(f"YAML 配置顶层必须是 mapping: {path}")
    return data


def parse_lora_target_modules(value: Any) -> List[str]:
    """把 ``--lora-target-modules`` 的逗号分隔字符串解析成干净的名字列表。"""
    if not value:
        return []
    if isinstance(value, (list, tuple)):
        return [str(x).strip() for x in value if str(x).strip()]
    return [p.strip() for p in str(value).split(",") if p.strip()]


def parse_name_patterns(value: Any) -> List[str]:
    """解析逗号分隔的模块名前缀（``--unfreeze-heads``）。"""
    if not value:
        return []
    if isinstance(value, (list, tuple)):
        return [str(x).strip() for x in value if str(x).strip()]
    return [p.strip() for p in str(value).split(",") if p.strip()]


def parse_class_weights(value: Any) -> Dict[str, float]:
    """解析 ``--class-weights``：接受逗号分隔 map、JSON 对象或 Python dict。

    形如 ``straight=0.5,turn=3.0,brake=4.0,pedestrian=5.0``；键既可以是类别名
    （需配合 tokenizer / ``--decision-class-ids`` 解析成真实 token id），也可以
    直接是整数 token id。空值返回空 dict（CE 不加权，保持旧行为）。权重必须为正数。
    """
    if value is None or value == "":
        return {}
    if isinstance(value, Mapping):
        rows = list(value.items())
    elif isinstance(value, (list, tuple)):
        rows = list(value)
    elif isinstance(value, str):
        text = value.strip()
        if text.startswith("{"):
            data = json.loads(text)
            if not isinstance(data, dict):
                raise ValueError("--class-weights JSON 必须是 object")
            rows = list(data.items())
        else:
            rows = []
            for item in text.split(","):
                item = item.strip()
                if not item:
                    continue
                if "=" in item:
                    key, raw = item.split("=", 1)
                elif ":" in item:
                    key, raw = item.split(":", 1)
                else:
                    raise ValueError(
                        f"class weights 项 {item!r} 格式错误，应为 '名称=权重'"
                    )
                rows.append((key.strip(), raw.strip()))
    else:
        raise ValueError(f"不支持的 class_weights 类型: {type(value).__name__}")

    weights: Dict[str, float] = {}
    for key, raw in rows:
        name = str(key).strip()
        if not name:
            raise ValueError("class_weights 的类别名不能为空")
        try:
            weight = float(raw)
        except (TypeError, ValueError) as exc:
            raise ValueError(f"class_weights[{name!r}] 不是数字: {raw!r}") from exc
        if not math.isfinite(weight) or weight <= 0:
            raise ValueError(f"class_weights[{name!r}] 必须是有限正数，实际为 {weight}")
        weights[name] = weight
    return weights


def parse_decision_class_ids(value: Any) -> Dict[str, Any]:
    """解析 ``--decision-class-ids``：类别名 -> decision 文本 / 整数 token id。

    与 ``--class-weights`` 相同的语法（``straight=直行,turn=左转`` 或 JSON）。
    这里的值**只作为 tokenizer.encode 的输入**，不会凭空造出 token id。
    """
    if value is None or value == "":
        return {}
    if isinstance(value, Mapping):
        rows = list(value.items())
    elif isinstance(value, str):
        text = value.strip()
        if text.startswith("{"):
            data = json.loads(text)
            if not isinstance(data, dict):
                raise ValueError("--decision-class-ids JSON 必须是 object")
            rows = list(data.items())
        else:
            rows = []
            for item in text.split(","):
                item = item.strip()
                if not item:
                    continue
                if "=" not in item:
                    raise ValueError(
                        f"decision class id 项 {item!r} 格式错误，应为 '类别名=decision 文本'"
                    )
                key, raw = item.split("=", 1)
                rows.append((key.strip(), raw.strip()))
    else:
        raise ValueError(f"不支持的 decision_class_ids 类型: {type(value).__name__}")

    result: Dict[str, Any] = {}
    for key, raw in rows:
        name = str(key).strip()
        if not name:
            raise ValueError("decision_class_ids 的类别名不能为空")
        if isinstance(raw, int) or (isinstance(raw, str) and re.fullmatch(r"\d+", raw.strip())):
            result[name] = int(raw)
        else:
            result[name] = str(raw).strip()
        if result[name] == "":
            raise ValueError(f"decision_class_ids[{name!r}] 不能为空")
    return result


def resolve_class_weights(
    weights: Mapping[str, float],
    tokenizer: Any = None,
    decision_class_ids: Optional[Mapping[str, Any]] = None,
    vocab_size: int = DEFAULT_CLASS_WEIGHTS_VOCAB_SIZE,
) -> Any:
    """把类别名权重解析成 ``[vocab_size]`` 的 CE 权重向量（其余位置为 1.0）。

    * 键为整数（字符串形式的数字也行）时直接当作 token id；
    * 否则先在 ``decision_class_ids`` 里查类别名对应的 decision 文本 / id；
      查不到就把类别名本身当作 decision 文本，交给 ``tokenizer.encode`` 编码。
      **没有 tokenizer 且类别名不是整数 id 时直接报错**，绝不伪造 token id。
    * 一个 decision 文本编码出多个 token 时，权重赋给它的每一个 token id，
      B 方案多位置 CE 会按每个位置的 token id 取对应权重。

    返回 CPU 上的 float32 torch.Tensor；惰性 import torch，无 torch 环境下只要不调用
    本函数即可照常跑 dry-run / 纯 Python 单测。
    """
    try:
        import torch
    except ImportError as exc:  # pragma: no cover - 环境相关
        raise RuntimeError("解析 class weights 需要 PyTorch") from exc
    size = int(vocab_size)
    if size <= 0:
        raise ValueError(f"class_weights_vocab_size 必须为正整数，实际为 {size}")
    tensor = torch.ones(size, dtype=torch.float32)
    if not weights:
        return tensor

    ids_map = dict(decision_class_ids or {})
    applied: Dict[int, float] = {}
    for name, weight in weights.items():
        if re.fullmatch(r"\d+", str(name).strip()):
            token_ids = [int(name)]
        else:
            target = ids_map.get(str(name), str(name))
            if isinstance(target, int):
                token_ids = [target]
            elif tokenizer is not None and hasattr(tokenizer, "encode"):
                try:
                    token_ids = [int(x) for x in
                                 tokenizer.encode(str(target), add_special_tokens=False)]
                except (TypeError, ValueError, RuntimeError) as exc:
                    raise ValueError(
                        f"类别 {name!r} 的 decision 文本 {target!r} 无法被 tokenizer 编码"
                    ) from exc
                if not token_ids:
                    raise ValueError(
                        f"类别 {name!r} 的 decision 文本 {target!r} 编码为空，拒绝伪造 token id"
                    )
            else:
                raise ValueError(
                    f"类别 {name!r} 需要 tokenizer（或 --decision-class-ids 给出整数 id）"
                    "才能解析成真实 decision token id；请提供带 encode() 的 tokenizer"
                )
        for token_id in token_ids:
            if token_id < 0 or token_id >= size:
                raise ValueError(
                    f"类别 {name!r} 解析出的 token id {token_id} 越界"
                    f"（class_weights_vocab_size={size}）"
                )
            tensor[token_id] = float(weight)
            applied[token_id] = float(weight)
    print(f"[ivfc_sft] class weights: {len(applied)} 个 token id 被赋权: "
          f"{ {k: round(v, 4) for k, v in sorted(applied.items())} }", flush=True)
    return tensor


def parse_class_weight_substrings(value: Any) -> Dict[str, Tuple[str, ...]]:
    """解析 ``--class-weight-substrings``：类别名 -> 一个或多个 decision 子串。

    兼容两种写法：

    * JSON object，如 ``{"turn": ["left", "right"], "stop": "stop"}``；
    * 逗号分隔 map，如 ``turn=left|right,stop=stop``（``|`` 分隔同一类别的多个子串，
      不用 ``+`` 是因为 decision 文本本身含 ``+``）。

    仅 ``--class-weights-by-substring`` 开启时生效；默认空 dict。
    """
    if value is None or value == "":
        return {}
    if isinstance(value, Mapping):
        rows = list(value.items())
    elif isinstance(value, str):
        text = value.strip()
        if text.startswith("{"):
            data = json.loads(text)
            if not isinstance(data, dict):
                raise ValueError("--class-weight-substrings JSON 必须是 object")
            rows = list(data.items())
        else:
            rows = []
            for item in text.split(","):
                item = item.strip()
                if not item:
                    continue
                if "=" not in item and ":" not in item:
                    raise ValueError(
                        f"class weight substring 项 {item!r} 格式错误，应为 '类别名=子串'"
                    )
                key, raw = re.split(r"[=:]", item, maxsplit=1)
                rows.append((key.strip(), raw.strip()))
    else:
        raise ValueError(f"不支持的 class_weight_substrings 类型: {type(value).__name__}")

    result: Dict[str, Tuple[str, ...]] = {}
    for key, raw in rows:
        name = str(key).strip()
        if not name:
            raise ValueError("class_weight_substrings 的类别名不能为空")
        if isinstance(raw, (list, tuple)):
            parts = tuple(str(x).strip() for x in raw)
        else:
            parts = tuple(p.strip() for p in str(raw).split("|"))
        parts = tuple(p for p in parts if p)
        if not parts:
            raise ValueError(f"class_weight_substrings[{name!r}] 不能为空")
        result[name] = parts
    return result


def _read_golden_case_file(path: str) -> List[str]:
    """读取黄金验证集文件：JSON（list / 含 case 列表的 object）或 TSV/TXT（每行一个）。"""
    with open(path, "r", encoding="utf-8") as f:
        text = f.read()
    if not text.strip():
        raise ValueError(f"黄金验证集文件为空: {path}")
    ext = os.path.splitext(path)[1].lower()
    if ext == ".json" or text.lstrip().startswith(("[", "{")):
        try:
            data = json.loads(text)
        except json.JSONDecodeError as exc:
            raise ValueError(f"黄金验证集 JSON 解析失败: {path}: {exc}") from exc
        if isinstance(data, dict):
            for key in ("golden_val_cases", "cases", "case_ids", "val_cases"):
                if key in data:
                    data = data[key]
                    break
            else:
                raise ValueError(
                    f"黄金验证集 JSON object 缺少 case 列表字段 "
                    f"(golden_val_cases/cases/case_ids/val_cases): {path}"
                )
        if isinstance(data, str):
            data = [c.strip() for c in data.split(",")]
        if not isinstance(data, (list, tuple)):
            raise ValueError(f"黄金验证集 JSON 必须是 list 或含 case 列表的 object: {path}")
        return [str(c).strip() for c in data]
    # TSV / TXT：每行一个 case（TSV 取第一列），跳过空行、注释与表头。
    cases: List[str] = []
    for line in text.splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        cell = line.split("\t", 1)[0].strip()
        if cell.lower() in ("case_id", "case", "id", "case-id"):
            continue
        if cell:
            cases.append(cell)
    return cases


def parse_golden_val_cases(value: Any) -> List[str]:
    """解析黄金验证集 case 列表，支持 CLI 字符串 / YAML list / JSON/TSV 文件路径。

    * ``None`` / 空字符串 -> ``[]``（未启用，保持旧行为）；
    * list / tuple -> 逐项 ``str().strip()``；
    * 字符串：存在的文件路径按扩展名读 JSON/TSV；否则 ``[`` 开头按 JSON list 解析；
      其余按逗号分隔 case_id 解析。
    去重且保序；**只解析、不校验** case 是否在数据中（交集由 ``split_dataset_by_case`` 做）。
    """
    if value is None or value == "" or value == [] or value == ():
        return []
    if isinstance(value, (list, tuple)):
        raw = [str(c).strip() for c in value]
    elif isinstance(value, str):
        text = value.strip()
        if not text:
            return []
        if os.path.isfile(text):
            raw = _read_golden_case_file(text)
        elif os.path.splitext(text)[1].lower() in (".json", ".tsv", ".txt"):
            # 明显是文件路径却不存在：早报错，避免把它当成一个 case_id 静默落空。
            raise FileNotFoundError(f"黄金验证集文件不存在: {text}")
        elif text.startswith("["):
            data = json.loads(text)
            if not isinstance(data, list):
                raise ValueError("--golden-val-cases JSON 必须是 case_id 数组")
            raw = [str(c).strip() for c in data]
        else:
            raw = [c.strip() for c in text.split(",")]
    else:
        raise ValueError(f"不支持的 golden_val_cases 类型: {type(value).__name__}")
    return [c for c in dict.fromkeys(raw) if c]


def collect_decision_texts(path: str, decision_field: str = "decision_token") -> List[str]:
    """从 SFT JSONL 收集**真实出现过**的 decision 文本（去重、排序）。

    只读 decision 字段，不解析 prompt、不加载模型；供子串匹配与映射审计使用。
    """
    if not path or not os.path.isfile(path):
        return []
    texts = set()
    with open(path, "r", encoding="utf-8") as stream:
        for line in stream:
            line = line.strip()
            if not line:
                continue
            try:
                row = json.loads(line)
            except json.JSONDecodeError:
                continue
            if not isinstance(row, dict):
                continue
            value = row.get(decision_field)
            if value is None:
                value = row.get("decision")
            if isinstance(value, str) and value:
                texts.add(value)
            elif isinstance(value, (list, tuple)) and value:
                texts.add(", ".join(str(x) for x in value))
    return sorted(texts)


def _substrings_for_class(
    name: str,
    substrings: Optional[Mapping[str, Sequence[str]]],
    decision_class_ids: Optional[Mapping[str, Any]],
) -> Tuple[str, ...]:
    """确定类别名对应的匹配子串：显式子串 > decision_class_ids > 类别名本身。"""
    if substrings and str(name) in substrings:
        return tuple(str(x) for x in substrings[str(name)])
    if decision_class_ids and str(name) in decision_class_ids:
        target = decision_class_ids[str(name)]
        if isinstance(target, (list, tuple)):
            return tuple(str(x) for x in target)
        return tuple(str(target).split("|"))
    return (str(name),)


def audit_class_weight_mapping(
    decision_class_ids: Mapping[str, Any],
    decision_texts: Sequence[str],
    substrings: Optional[Mapping[str, Sequence[str]]] = None,
) -> List[str]:
    """审计类别映射是否真的命中数据里的 decision 文本，返回警告列表。

    r6 的 ``brake=刹车`` 就是静默落空的典型案例：r6 batch1 的真实 decision 文本
    是 ``stop+straight, ...``，tokenizer 永远不会 encode 到「刹车」。本函数只做
    离线文本检查，不伪造 token id、不修改权重。
    """
    warnings: List[str] = []
    lowered = [text.lower() for text in decision_texts]
    for name in decision_class_ids:
        needles = [s.lower() for s in _substrings_for_class(name, substrings, decision_class_ids)]
        hits = sum(1 for text in lowered if any(n in text for n in needles))
        if hits == 0:
            warnings.append(
                f"类别 {name!r} 的映射 {needles!r} 未在 {len(decision_texts)} 条真实 "
                "decision_token 中命中；权重可能完全落空，建议改用 "
                "--class-weights-by-substring（如 stop=stop,turn=left|right）"
            )
    return warnings


def resolve_class_weights_by_substring(
    weights: Mapping[str, float],
    decision_texts: Sequence[str],
    tokenizer: Any = None,
    vocab: Optional[Mapping[str, int]] = None,
    vocab_size: int = DEFAULT_CLASS_WEIGHTS_VOCAB_SIZE,
    substrings: Optional[Mapping[str, Sequence[str]]] = None,
    decision_class_ids: Optional[Mapping[str, Any]] = None,
) -> Any:
    """按 decision_token 文本的子串给 CE 权重向量赋值（r7 修正方案）。

    * 先按 ``--class-weight-substrings`` / ``--decision-class-ids`` / 类别名
      确定每个类别的匹配子串；
    * 对每条真实 decision 文本，取所有命中类别权重的**最大值**（稀有危险动作优先），
      例如 ``stop+straight`` 同时命中 stop=1.5 与 straight=0.5 时取 1.5；
    * 用 tokenizer.encode（或 decision_vocab）把该文本编码成**真实 token id**，
      对这些 id 取 ``max(旧值, 类权重)``，共享 token 不被低权重覆盖。

    返回 CPU float32 torch.Tensor；惰性 import torch，无 torch 时只要不调用本函数
    即可照常跑 dry-run / 纯 Python 单测。
    """
    try:
        import torch
    except ImportError as exc:  # pragma: no cover - 环境相关
        raise RuntimeError("解析 class weights 需要 PyTorch") from exc
    size = int(vocab_size)
    if size <= 0:
        raise ValueError(f"class_weights_vocab_size 必须为正整数，实际为 {size}")
    tensor = torch.ones(size, dtype=torch.float32)
    if not weights:
        return tensor

    needles = {name: tuple(s.lower() for s in _substrings_for_class(
        name, substrings, decision_class_ids)) for name in weights}
    matched: Counter = Counter()
    touched: Dict[int, float] = {}
    for text in decision_texts:
        lowered = text.lower()
        hits = [float(weight) for name, weight in weights.items()
                if any(needle in lowered for needle in needles[name])]
        if not hits:
            continue
        for name in weights:
            if any(needle in lowered for needle in needles[name]):
                matched[name] += 1
        text_weight = max(hits)
        if vocab is not None and text in vocab:
            token_ids = [int(vocab[text])]
        elif tokenizer is not None and hasattr(tokenizer, "encode"):
            try:
                token_ids = [int(x) for x in
                             tokenizer.encode(text, add_special_tokens=False)]
            except (TypeError, ValueError, RuntimeError) as exc:
                raise ValueError(
                    f"decision 文本 {text!r} 无法被 tokenizer 编码"
                ) from exc
        else:
            raise ValueError(
                f"无法把 decision 文本 {text!r} 解析成真实 token id："
                "请提供带 encode() 的 tokenizer（或 --decision-vocab）"
            )
        if not token_ids:
            raise ValueError(f"decision 文本 {text!r} 编码为空，拒绝伪造 token id")
        for token_id in token_ids:
            if token_id < 0 or token_id >= size:
                raise ValueError(
                    f"decision 文本 {text!r} 解析出的 token id {token_id} 越界"
                    f"（class_weights_vocab_size={size}）"
                )
            value = max(float(tensor[token_id]), text_weight)
            tensor[token_id] = value
            touched[token_id] = value
    print(f"[ivfc_sft] class weights(by substring): {len(decision_texts)} 条真实 "
          f"decision 文本，{len(touched)} 个 token id 被赋权；"
          f"命中={dict(matched)}", flush=True)
    missing = [name for name in weights if matched[name] == 0]
    if missing:
        print(f"[ivfc_sft] 警告：以下类别子串未命中任何 decision_token，权重无效: "
              f"{missing}", flush=True)
    return tensor


def infer_class_weights_vocab_size(model: Any, fallback: int) -> int:
    """从模型 lm_head 推断词表大小；取不到就用 CLI / 默认值（151936）。"""
    candidates = [model, getattr(model, "language_model", None),
                  getattr(model, "base_model", None), getattr(model, "model", None)]
    for candidate in candidates:
        if candidate is None:
            continue
        lm_head = getattr(candidate, "lm_head", None)
        out_features = getattr(lm_head, "out_features", None)
        if isinstance(out_features, int) and out_features > 0:
            return int(out_features)
    return int(fallback)


def parse_args(argv: Optional[Sequence[str]] = None) -> argparse.Namespace:
    """先解析 CLI，再用 YAML 填未被 CLI 显式覆盖的默认值。"""
    parser = build_argparser()
    args = parser.parse_args(argv)
    defaults = parser.parse_args([])
    if args.config:
        cfg = load_yaml_config(args.config)
        unknown = set(cfg) - set(vars(defaults))
        if unknown:
            raise ValueError(f"YAML 含未知字段: {sorted(unknown)}")
        for key, value in cfg.items():
            # CLI 值与默认值相同 => 认为用户没有显式指定，允许 YAML 覆盖
            if getattr(args, key, None) == getattr(defaults, key, None):
                setattr(args, key, value)
    return args


# --------------------------------------------------------------------------------------
# SFT 数据
# --------------------------------------------------------------------------------------


@dataclass
class SFTFieldSpec:
    """JSONL 字段名。默认对齐自动标注产物；可用 CLI 覆盖。"""

    prompt: str = "prompt"
    decision: str = "decision_token"
    traj: str = "traj"
    spatial: str = "spatial_route_points"
    bev: str = "bev_feature"

    @classmethod
    def from_args(cls, args: argparse.Namespace) -> "SFTFieldSpec":
        return cls(prompt=args.prompt_field, decision=args.decision_field,
                   traj=args.traj_field, spatial=args.spatial_field,
                   bev=args.bev_field)


@dataclass
class SFTExample:
    input_ids: List[int]
    decision_id: int
    traj_gt: List[List[float]]          # [T, 2]
    route_gt: List[List[float]] = None # type: ignore[assignment]  # [N=20, 2] spatial route points
    bev_ref: Any = None                  # BEV 文件路径或预计算特征的引用
    metadata: Dict[str, Any] = field(default_factory=dict)
    # B 方案（--decision-gen-segment）使用：decision 整串 token id（含 eos）。
    # 旧路径下为 [decision_id]，保证行为不变。
    decision_ids: List[int] = field(default_factory=list)
    decision_start_id: int = 151644      # <|im_start|>，gen 段的首个 query token


# 与官方 dataset_base.py 的 im_start/im_end 保持一致；tokenizer 可用时优先取其真实 id。
DEFAULT_DECISION_START_ID = 151644      # <|im_start|>
DEFAULT_DECISION_END_ID = 151645        # <|im_end|>


def _special_token_id(tokenizer: Any, text: str, fallback: int) -> int:
    """从 tokenizer 取特殊 token id；取不到时用与 Qwen 词表一致的默认值。"""
    if tokenizer is not None and hasattr(tokenizer, "encode"):
        try:
            ids = list(tokenizer.encode(text, add_special_tokens=False))
            if ids:
                return int(ids[0])
        except (TypeError, ValueError, RuntimeError):  # pragma: no cover - 兼容 mock
            pass
    return int(fallback)


def decision_start_id(tokenizer: Any = None) -> int:
    return _special_token_id(tokenizer, "<|im_start|>", DEFAULT_DECISION_START_ID)


def decision_end_id(tokenizer: Any = None) -> int:
    return _special_token_id(tokenizer, "<|im_end|>", DEFAULT_DECISION_END_ID)


def encode_decision(value: Any, tokenizer: Any = None,
                    vocab: Optional[Mapping[str, int]] = None) -> int:
    """把决策 token（字符串或整数）转成 CE 用的类别 id（旧路径：取 encode 的最后一个 id）。"""
    if isinstance(value, bool):
        raise ValueError("decision token 不能是 bool")
    if isinstance(value, int):
        return value
    if isinstance(value, str):
        if vocab is not None and value in vocab:
            return int(vocab[value])
        if tokenizer is not None and hasattr(tokenizer, "encode"):
            ids = list(tokenizer.encode(value, add_special_tokens=False))
            if ids:
                return int(ids[-1])
        raise ValueError(
            f"无法把决策 token {value!r} 转成 id；请提供 --decision-vocab 或带 encode() 的 tokenizer"
        )
    raise ValueError(f"不支持的决策 token 类型: {type(value).__name__}")


def encode_decision_ids(
    value: Any,
    tokenizer: Any = None,
    vocab: Optional[Mapping[str, int]] = None,
    *,
    multi_token: bool = False,
    eos_token_id: Optional[int] = None,
) -> List[int]:
    """把 decision 字段编码成 CE 标签序列。

    * ``multi_token=False``（默认，旧行为）：返回单元素 ``[encode_decision(...)]``；
    * ``multi_token=True``（B 方案）：返回 decision 字符串 tokenizer 编码后的**整串**
      token id，并在末尾追加 eos（官方 ``dataset_base.py`` 用 ``im_end_id``），多位置 CE。
      兼容旧格式：值本身是 int 或能在 ``vocab`` 中查到时，仍走单类别路径（返回单元素，
      不追加 eos）。
    """
    if isinstance(value, bool):
        raise ValueError("decision token 不能是 bool")
    # int（以及 decision_vocab 中的字符串）是旧格式：类别 id，保持原语义。
    if isinstance(value, int) or (vocab is not None and isinstance(value, str) and value in vocab):
        return [int(vocab[value]) if isinstance(value, str) else int(value)]
    if not multi_token:
        return [encode_decision(value, tokenizer, vocab)]
    if isinstance(value, str) and tokenizer is not None and hasattr(tokenizer, "encode"):
        ids = [int(x) for x in tokenizer.encode(value, add_special_tokens=False)]
        if not ids:
            raise ValueError(f"决策 token {value!r} 经 tokenizer 编码后为空")
        if eos_token_id is not None:
            ids.append(int(eos_token_id))
        return ids
    raise ValueError(
        f"无法把决策 token {value!r} 转成 token id 序列；请提供带 encode() 的 tokenizer"
    )


class SFTJsonlDataset:
    """读取 SFT JSONL。不依赖 torch；返回 Python list，collate 时也只做 padding。"""

    def __init__(self, path: str, tokenizer: Any = None, spec: Optional[SFTFieldSpec] = None,
                 max_length: int = 2048, traj_steps: int = 6,
                 vocab: Optional[Mapping[str, int]] = None,
                 gen_segment: bool = False):
        if not path or not os.path.isfile(path):
            raise FileNotFoundError(f"SFT JSONL 不存在: {path}")
        if traj_steps <= 0:
            raise ValueError("traj_steps 必须为正整数")
        self.path = path
        self.tokenizer = tokenizer
        self.spec = spec or SFTFieldSpec()
        self.max_length = int(max_length)
        self.traj_steps = int(traj_steps)
        self.vocab = dict(vocab) if vocab else None
        self.gen_segment = bool(gen_segment)
        self.start_id = decision_start_id(tokenizer)
        self.end_id = decision_end_id(tokenizer)
        self.examples: List[SFTExample] = []
        self.skipped: List[str] = []
        self._load()

    @staticmethod
    def _first_present(row: Mapping[str, Any], names: Sequence[str]) -> Any:
        for name in names:
            if name in row and row[name] is not None:
                return row[name]
        return None

    def _encode_prompt(self, value: Any) -> List[int]:
        if isinstance(value, (list, tuple)) and all(isinstance(x, int) for x in value):
            ids = [int(x) for x in value]
        elif isinstance(value, str):
            if self.tokenizer is not None and hasattr(self.tokenizer, "encode"):
                ids = [int(x) for x in self.tokenizer.encode(value, add_special_tokens=False)]
            else:
                raise ValueError("prompt 是字符串时必须提供带 encode() 的 tokenizer，或直接给 input_ids 数组")
        else:
            raise ValueError(f"不支持的 prompt 类型: {type(value).__name__}")
        if not ids:
            raise ValueError("prompt 编码结果为空")
        return ids[: self.max_length]

    @staticmethod
    def _parse_traj(value: Any, steps: int) -> List[List[float]]:
        if not isinstance(value, (list, tuple)):
            raise ValueError(f"轨迹必须是 list，实际为 {type(value).__name__}")
        traj = [[float(x) for x in point] for point in value]
        if len(traj) != steps or any(len(point) != 2 for point in traj):
            raise ValueError(f"轨迹形状应为 [{steps}, 2]，实际为 {[len(p) for p in traj]}")
        return traj

    def _load(self) -> None:
        with open(self.path, "r", encoding="utf-8") as f:
            for lineno, line in enumerate(f, start=1):
                line = line.strip()
                if not line:
                    continue
                try:
                    row = json.loads(line)
                    if not isinstance(row, dict):
                        raise ValueError("每行必须是 JSON object")
                    raw_prompt = self._first_present(
                        row, (self.spec.prompt, "input_ids", "input", "text", "prompt_ids")
                    )
                    raw_decision = self._first_present(
                        row, (self.spec.decision, "decision", "action_token", "route_token")
                    )
                    raw_traj = self._first_present(
                        row, (self.spec.traj, "trajectory", "waypoints", "future_waypoints")
                    )
                    raw_spatial = self._first_present(
                        row, (self.spec.spatial, "spatial_route_points", "route_future", "route")
                    )
                    if raw_prompt is None or raw_decision is None or raw_traj is None:
                        raise ValueError("缺少 prompt / decision_token / traj 字段")
                    decision_ids = encode_decision_ids(
                        raw_decision, self.tokenizer, self.vocab,
                        multi_token=self.gen_segment, eos_token_id=self.end_id,
                    )
                    route_gt = self._parse_traj(raw_spatial, 20) if raw_spatial is not None \
                        else [[0.0, 0.0] for _ in range(20)]
                    meta = {k: v for k, v in row.items()
                            if k not in (self.spec.prompt, self.spec.decision,
                                         self.spec.traj, self.spec.spatial)}
                    meta['decision_token'] = raw_decision
                    meta['source'] = row.get('source')
                    example = SFTExample(
                        input_ids=self._encode_prompt(raw_prompt),
                        decision_id=decision_ids[0] if self.gen_segment else encode_decision(
                            raw_decision, self.tokenizer, self.vocab),
                        traj_gt=self._parse_traj(raw_traj, self.traj_steps),
                        route_gt=route_gt,
                        bev_ref=row.get(self.spec.bev),
                        metadata=meta,
                        decision_ids=decision_ids,
                        decision_start_id=self.start_id,
                    )
                    self.examples.append(example)
                except (ValueError, TypeError) as exc:
                    self.skipped.append(f"line {lineno}: {exc}")

    def __len__(self) -> int:
        return len(self.examples)

    def __getitem__(self, index: int) -> SFTExample:
        return self.examples[index]

    def collate(self, batch: Sequence[SFTExample], pad_id: int = 0) -> Dict[str, Any]:
        """把若干样本拼成 batch；只做变长 padding，不引入 torch 依赖。"""
        if not batch:
            raise ValueError("collate 收到空 batch")
        width = max(len(ex.input_ids) for ex in batch)
        input_ids = [ex.input_ids + [pad_id] * (width - len(ex.input_ids)) for ex in batch]
        attention_mask = [[1] * len(ex.input_ids) + [0] * (width - len(ex.input_ids)) for ex in batch]
        return {
            "input_ids": input_ids,
            "attention_mask": attention_mask,
            "decision_id": [ex.decision_id for ex in batch],
            "traj_gt": [ex.traj_gt for ex in batch],
            "route_gt": [ex.route_gt for ex in batch],
            "bev_ref": [ex.bev_ref for ex in batch],
            "metadata": [ex.metadata for ex in batch],
            # B 方案：不定长的整串标签（每样本一个 list），旧路径下每项为 [decision_id]。
            "decision_ids": [list(getattr(ex, "decision_ids", None) or [ex.decision_id])
                             for ex in batch],
            "decision_start_id": [int(getattr(ex, "decision_start_id", DEFAULT_DECISION_START_ID))
                                  for ex in batch],
        }


# --------------------------------------------------------------------------------------
# 按 case 分组的验证集划分（r7）
# --------------------------------------------------------------------------------------


class SFTSubset:
    """按 case 切分出的子集；接口与 SFTJsonlDataset 一致（collate 复用父对象）。"""

    def __init__(self, parent: Any, indices: Sequence[int], name: str = ""):
        self.parent = parent
        self.indices = list(indices)
        self.name = name
        self.examples = [parent[i] for i in self.indices]
        self.skipped: List[str] = []
        self.collate = parent.collate

    def __len__(self) -> int:
        return len(self.examples)

    def __getitem__(self, index: int) -> SFTExample:
        return self.examples[index]


def split_dataset_by_case(
    dataset: Any,
    *,
    val_cases: Any = "",
    val_num_cases: int = 0,
    seed: int = 42,
    case_field: str = "case_id",
    golden_val_cases: Any = "",
) -> Tuple[Any, Optional[Any], Dict[str, Any]]:
    """按 case 分组留出验证集（不按帧随机切），返回 (train, val, 划分信息)。

    * ``golden_val_cases`` 固定黄金验证集：与当前数据**取交集**，找不到的 case
      只警告不报错（新 case 可能尚未采集）；优先级高于 ``val_cases`` /
      ``val_num_cases``，同时给出时忽略后两者并打印说明。
    * ``val_cases`` 显式指定 case_id 优先；找不到时只警告、不编造 case。
    * ``val_num_cases`` 用 ``random.Random(seed)`` 在**排序后的 case 列表**里抽样，
      可复现；三者都为空 / 0 时返回 ``(dataset, None, info)``，行为与旧版一致。
    * 没有 case_id 的样本永远留在训练集（保守），不参与验证集抽样。
    """
    groups: "OrderedDict[str, List[int]]" = OrderedDict()
    for index in range(len(dataset)):
        example = dataset[index]
        case_id = getattr(example, "metadata", {}).get(case_field)
        if case_id is None or str(case_id).strip() == "":
            continue
        groups.setdefault(str(case_id), []).append(index)

    if isinstance(val_cases, str):
        explicit_val = [c.strip() for c in val_cases.split(",") if c.strip()]
    elif isinstance(val_cases, (list, tuple)):
        explicit_val = [str(c).strip() for c in val_cases if str(c).strip()]
    else:
        explicit_val = []
    requested_golden = parse_golden_val_cases(golden_val_cases)
    golden_active = bool(requested_golden)

    if golden_active:
        explicit = requested_golden
        ignored_val_cases = list(explicit_val)
        ignored_val_num_cases = max(0, int(val_num_cases or 0))
        if ignored_val_cases or ignored_val_num_cases:
            print(f"[ivfc_sft] 已提供黄金验证集，忽略 --val-cases={ignored_val_cases} "
                  f"和 --val-num-cases={ignored_val_num_cases}（黄金验证集优先）", flush=True)
    else:
        explicit = explicit_val
        ignored_val_cases, ignored_val_num_cases = [], 0

    missing_cases = [c for c in explicit if c not in groups]
    if explicit:
        selected = [c for c in explicit if c in groups]
    elif int(val_num_cases) > 0 and groups:
        selected = random.Random(int(seed)).sample(
            sorted(groups), min(int(val_num_cases), len(groups))
        )
    else:
        selected = []

    selected_set = set(selected)
    train_indices = [
        i for i in range(len(dataset))
        if str(getattr(dataset[i], "metadata", {}).get(case_field) or "") not in selected_set
    ]
    val_indices = [
        i for case in groups for i in groups[case] if case in selected_set
    ]
    info: Dict[str, Any] = {
        "cases_total": len(groups),
        "val_cases": sorted(selected),          # 实际命中的 case（交集）
        "requested_cases": list(explicit),      # 原始请求（用于审计）
        "missing_cases": missing_cases,
        "train_rows": len(train_indices),
        "val_rows": len(val_indices),
        "case_field": case_field,
        "golden": golden_active,
        "ignored_val_cases": ignored_val_cases,
        "ignored_val_num_cases": ignored_val_num_cases,
    }
    if golden_active:
        print(f"[ivfc_sft] 黄金验证集: requested={explicit} used={sorted(selected)} "
              f"missing={missing_cases} train_rows={len(train_indices)} "
              f"val_rows={len(val_indices)}", flush=True)
        if missing_cases:
            print(f"[ivfc_sft] 警告：黄金验证集中以下 case_id 在当前数据中不存在"
                  f"（可能尚未采集），已跳过、不影响训练: {missing_cases}", flush=True)
    if not val_indices:
        return dataset, None, info
    return (SFTSubset(dataset, train_indices, "train"),
            SFTSubset(dataset, val_indices, "val"), info)


# --------------------------------------------------------------------------------------
# CE + L1 联合损失
# --------------------------------------------------------------------------------------


def _is_tensor(value: Any) -> bool:
    """不 import torch 就能判断一个值是否为 torch.Tensor。"""
    module = type(value).__module__
    return module == "torch" or module.startswith("torch.")


def _flatten_numbers(value: Any) -> List[float]:
    if isinstance(value, (list, tuple)):
        out: List[float] = []
        for item in value:
            out.extend(_flatten_numbers(item))
        return out
    return [float(value)]


def _class_weight_for_id(weights: Any, idx: int) -> float:
    """按 token id 取类别权重；未指定的类别 / 越界（-100 忽略位）一律 1.0。"""
    if weights is None or idx < 0:
        return 1.0
    if isinstance(weights, Mapping):
        return float(weights.get(idx, 1.0))
    try:
        if 0 <= idx < len(weights):
            return float(weights[idx])
    except (TypeError, ValueError, IndexError):  # pragma: no cover - 兼容 mock
        return 1.0
    return 1.0


def _python_cross_entropy(logits: Sequence[Sequence[float]], labels: Sequence[int],
                          class_weights: Any = None) -> float:
    """加权 CE 的纯 Python 实现；分母按 F.cross_entropy(weight=..., mean) 的语义取权重和。"""
    if len(logits) != len(labels):
        raise ValueError(f"decision_logits / decision_id batch 不一致: {len(logits)} vs {len(labels)}")
    total = 0.0
    weight_sum = 0.0
    for row, label in zip(logits, labels):
        values = [float(v) for v in row]
        if not values:
            raise ValueError("decision_logits 行了度为 0")
        idx = int(label)
        if idx < 0 or idx >= len(values):
            raise ValueError(f"decision id {idx} 越界（logits 宽度 {len(values)}）")
        m = max(values)
        exps = [math.exp(v - m) for v in values]
        denom = sum(exps)
        ce = -math.log(max(exps[idx] / denom, 1e-12))
        weight = _class_weight_for_id(class_weights, idx)
        total += weight * ce
        weight_sum += weight
    if weight_sum <= 0:
        raise ValueError("class weights 之和必须为正")
    return total / weight_sum


def _python_l1(pred: Any, gt: Any) -> float:
    p, g = _flatten_numbers(pred), _flatten_numbers(gt)
    if len(p) != len(g) or not p:
        raise ValueError(f"轨迹形状不一致或为空: pred={len(p)}, gt={len(g)}")
    return sum(abs(a - b) for a, b in zip(p, g)) / len(p)


def _validate_traj_shape(pred: Any, gt: Any, steps: int = 6) -> None:
    def dims(value: Any) -> Tuple[int, ...]:
        shape = getattr(value, "shape", None)
        if shape is not None:
            return tuple(shape)
        out: List[int] = []
        cur = value
        while isinstance(cur, (list, tuple)):
            out.append(len(cur))
            cur = cur[0] if cur else None
        return tuple(out)

    sp, sg = dims(pred), dims(gt)
    if sp != sg:
        raise ValueError(f"traj_pred / traj_gt 形状不一致: {sp} vs {sg}")
    if not sp or sp[-1] != 2:
        raise ValueError(f"轨迹最后一维必须是 2 (x, y)，实际形状 {sp}")
    if len(sp) >= 2 and sp[-2] != steps:
        raise ValueError(f"轨迹点数应为 {steps}，实际形状 {sp}")


def compute_sft_loss(decision_logits: Any, decision_id: Any,
                     traj_pred: Any, traj_gt: Any,
                     traj_weight: float = 1.0,
                     traj_steps: int = 6,
                     class_weights: Any = None) -> Tuple[Any, Dict[str, float]]:
    """联合损失：``L = CE(decision_logits, decision_id) + lambda * L1(traj_pred, traj_gt)``。

    ``class_weights`` 非空时 CE 按 token id 加权：torch 路径直接调用
    ``F.cross_entropy(..., weight=class_weights_tensor)``（长度必须等于 logits 的类别数，
    即 lm_head 词表）；纯 Python 路径用等价的加权平均公式。默认 ``None`` 与旧版完全一致。
    多位置 CE（B 方案）下，每个位置的权重由该位置的 token id 决定，见
    ``ivfc_model_adapter.build_automot_model_inputs`` 的 ``ce_loss_weights``。
    """
    _validate_traj_shape(traj_pred, traj_gt, steps=traj_steps)
    if _is_tensor(decision_logits) or _is_tensor(traj_pred):
        try:
            import torch  # 惰性导入
            import torch.nn.functional as F  # 惰性导入
        except ImportError as exc:  # pragma: no cover - 环境相关
            raise RuntimeError("torch 张量损失计算需要 PyTorch") from exc
        ce_weight: Any = None
        if class_weights is not None:
            if not _is_tensor(class_weights):
                # 允许直接传 dict / list（小模型单测）；默认权重 1.0。
                num_classes = int(decision_logits.shape[-1])
                ce_weight = torch.ones(
                    num_classes, dtype=torch.float32, device=decision_logits.device
                )
                if isinstance(class_weights, Mapping):
                    items = class_weights.items()
                else:
                    items = [(i, w) for i, w in enumerate(class_weights)]
                for idx, weight in items:
                    idx = int(idx)
                    if 0 <= idx < num_classes:
                        ce_weight[idx] = float(weight)
                    else:
                        raise ValueError(
                            f"class_weights 的 token id {idx} 越界（logits 类别数 {num_classes}）"
                        )
            else:
                ce_weight = class_weights.float()
                if int(ce_weight.numel()) != int(decision_logits.shape[-1]):
                    raise ValueError(
                        f"class_weights 长度 {ce_weight.numel()} 与 logits 类别数 "
                        f"{int(decision_logits.shape[-1])} 不一致：请按 lm_head 词表构造权重向量"
                    )
                ce_weight = ce_weight.to(device=decision_logits.device)
        ce = F.cross_entropy(decision_logits.float(), decision_id.long(),
                             weight=ce_weight, reduction="mean")
        l1 = F.l1_loss(traj_pred.float(), traj_gt.float(), reduction="mean")
        loss = ce + traj_weight * l1
        parts = {"ce": float(ce.detach()), "l1": float(l1.detach()),
                 "total": float(loss.detach()), "traj_weight": float(traj_weight)}
        return loss, parts

    ce_value = _python_cross_entropy(decision_logits, decision_id, class_weights)
    l1_value = _python_l1(traj_pred, traj_gt)
    total_value = ce_value + traj_weight * l1_value
    return total_value, {"ce": ce_value, "l1": l1_value,
                         "total": total_value, "traj_weight": float(traj_weight)}


def _mean_loss(value: Any) -> Any:
    """把 forward 输出的损失规约为标量，同时保留 torch autograd。

    真实 ``AutoMoT.forward`` 的 ``ce`` 是 ``F.cross_entropy(..., reduction="none")``
    得到的逐 token 向量（每个样本一个 decision CE），需要先 mean 再和 L1 相加。
    纯数值 / numpy 数组也走同一路径，便于无 torch 环境的单测。
    """
    if hasattr(value, "float") and hasattr(value, "mean"):
        try:
            return value.float().mean()
        except (TypeError, ValueError, RuntimeError):  # pragma: no cover - 兼容 mock
            pass
    if hasattr(value, "mean"):
        try:
            return value.mean()
        except (TypeError, ValueError, RuntimeError):  # pragma: no cover - 兼容 mock
            pass
    if isinstance(value, (list, tuple)) and value:
        return sum(float(x) for x in value) / len(value)
    return value


def _loss_to_float(value: Any) -> float:
    if hasattr(value, "detach"):
        value = value.detach()
    if hasattr(value, "item"):
        return float(value.item())
    return float(value)


def _weighted_mean_loss(value: Any, weights: Any) -> Any:
    """逐 token CE 向量按 ce_loss_weights 求加权平均，保留 autograd。

    ``ce_loss_weights`` 由 ``build_automot_model_inputs`` 按 ``packed_label_ids``
    的 token id 从 class weights 向量取值；官方 AutoMoT.forward 只回传逐 token CE，
    真正乘以权重的是本训练循环（不依赖官方 train_automot 的 ce_loss_reweighting 开关）。
    形状不匹配 / 后端不一致时退回普通 mean，保持旧行为。
    """
    if (isinstance(value, (list, tuple)) and isinstance(weights, (list, tuple))
            and len(value) == len(weights)):
        denominator_float = sum(float(w) for w in weights)
        if denominator_float > 0:
            return (sum(float(v) * float(w) for v, w in zip(value, weights))
                    / denominator_float)
        return _mean_loss(value)
    try:
        if weights is None or len(value) != len(weights):
            return _mean_loss(value)
        multiplied = value * weights
        denominator = _mean_loss(weights) * len(weights)
        denominator = _loss_to_float(denominator)
        if denominator <= 0:
            return _mean_loss(value)
        return multiplied.sum() / denominator
    except (TypeError, ValueError, RuntimeError, AttributeError):
        return _mean_loss(value)


def loss_from_model_outputs(outputs: Mapping[str, Any], batch: Mapping[str, Any],
                            traj_weight: float = 1.0,
                            route_weight: float = 1.0,
                            traj_steps: int = 6,
                            ce_loss_weights: Any = None,
                            class_weights: Any = None) -> Tuple[Any, Dict[str, float]]:
    """把适配后模型的 forward 输出映射到 ``compute_sft_loss``。

    适配模型需满足以下两种约定之一：
    a) 输出 ``decision_logits: [B, V]`` 与 ``traj_pred: [B, 6, 2]``（推荐，本脚本自算损失）；
       传 ``ce_loss_weights`` 之外的 ``class_weights`` 由 ``compute_sft_loss`` 以
       ``F.cross_entropy(weight=...)`` 应用（见 ``SFTTrainer.training_step``）。
    b) 输出官方 AutoMoT 的 ``ce`` 与 ``traj_loss``。B 方案下 ``ce`` 是形状
       ``[num_ce_positions]`` 的逐 token 向量（整串 decision 的每个位置一个 CE），
       会先按 ``ce_loss_weights``（每个 CE 位置从 class weights 向量取自身 token id
       的权重）做加权平均，再与 L1 相加；梯度经 gen 位置的隐状态回传到 AE LoRA
       （lm_head 虽冻结，但 Linear 对输入的梯度仍存在）。不传权重时退化为普通 mean。
    """
    if not isinstance(outputs, Mapping):
        raise RuntimeError("模型 forward 必须返回 mapping，实际为 "
                           f"{type(outputs).__name__}")
    if "decision_logits" in outputs and "traj_pred" in outputs:
        return compute_sft_loss(
            outputs["decision_logits"], batch["decision_id"],
            outputs["traj_pred"], batch["traj_gt"],
            traj_weight=traj_weight, traj_steps=traj_steps,
            class_weights=class_weights,
        )
    if outputs.get("ce") is not None and outputs.get("traj_loss") is not None:
        ce, l1 = _weighted_mean_loss(outputs["ce"], ce_loss_weights), _mean_loss(
            outputs["traj_loss"]
        )
        route_loss = outputs.get("route_loss")
        if route_loss is not None:
            loss = ce + traj_weight * l1 + route_weight * _mean_loss(route_loss)
        else:
            loss = ce + traj_weight * l1
        parts = {"ce": _loss_to_float(ce), "l1": _loss_to_float(l1),
                 "route_l1": _loss_to_float(route_loss) if route_loss is not None else None,
                 "total": _loss_to_float(loss), "traj_weight": float(traj_weight),
                 "route_weight": float(route_weight)}
        return loss, parts
    raise RuntimeError(
        "模型 forward 输出缺少损失所需字段；请返回 (decision_logits, traj_pred) 或 (ce, traj_loss)"
    )


# --------------------------------------------------------------------------------------
# 冻结 / LoRA / 挂载 BEV 适配器
# --------------------------------------------------------------------------------------


def _set_requires_grad(module: Any, value: bool) -> None:
    """兼容 nn.Module.requires_grad_() 与纯 Python mock 的冻结入口。"""
    if hasattr(module, "requires_grad_"):
        module.requires_grad_(value)
    for param in module.parameters():
        param.requires_grad = value


def _group_of(name: str) -> str:
    if any(key in name for key in BEV_KEYWORDS):
        return "bev"
    if any(key in name for key in AE_KEYWORDS):
        return "ae"
    if any(key in name for key in UE_KEYWORDS):
        return "ue"
    return "other"


def _strip_peft_prefix(name: str) -> str:
    """去掉 PEFT ``get_peft_model`` 加上的前缀 / ``base_layer`` 后缀。"""
    value = str(name)
    for prefix in ("base_model.model.", "base_model.", "model."):
        if value.startswith(prefix):
            value = value[len(prefix):]
            break
    if value.endswith(".base_layer"):
        value = value[:-len(".base_layer")]
    return value


def _is_ue_param_name(name: str) -> bool:
    """判断参数是否属于 UE（Qwen 语言主干 + 视觉塔）。

    AE 内嵌在 ``language_model`` 内，必须按 ``_group_of`` 先排除，否则
    ``mot_gen`` 等生成分支会被误判为 UE。PEFT 前缀会先剥掉。
    """
    stripped = _strip_peft_prefix(name)
    group = _group_of(stripped)
    if group in ("ae", "bev"):
        return False
    return group == "ue" or any(key in stripped for key in UE_KEYWORDS)


def assert_ue_frozen(model: Any, *, strict: bool = True) -> List[str]:
    """核对语言模型 + 视觉塔全程 ``requires_grad=False``。

    ``strict=True``（默认）时一旦发现泄漏立刻抛错；返回泄漏的参数名列表
    可用于日志/断言。训练入口与 LoRA 包装后都会调用，避免 PEFT 重置梯度
    或误把 UE 的 Linear 加进 LoRA target 导致理解专家被更新。
    """
    leaked = [
        name for name, param in model.named_parameters()
        if _is_ue_param_name(name) and getattr(param, "requires_grad", False)
    ]
    if leaked and strict:
        raise RuntimeError(
            "阶段一 SFT 要求 UE 完全冻结，但发现可训练参数: %s" % leaked[:8]
        )
    return leaked


def _matches_name_pattern(name: str, patterns: Sequence[str]) -> bool:
    """模块名前缀匹配：``route_head`` 命中 ``route_head.mlp.0.weight``。"""
    return any(name == p or name.startswith(p + ".") for p in patterns)


def assert_ae_frozen(model: Any, *, strict: bool = True,
                     allow_patterns: Sequence[str] = ()) -> List[str]:
    """核对 AE **原始权重**全程 ``requires_grad=False``（LoRA 参数不算原始权重）。

    ``freeze_ae`` 模式下由入口与 LoRA 包装后各调用一次；BEV 适配模块是新加的
    6 通道前端，仍保持可训练，因此这里跳过 BEV 组。UE 由 ``assert_ue_frozen``
    单独负责；``other`` 组（route/waypoint projector、各类 head）在 AutoMoT 中
    也属于 AE，一并要求冻结。

    ``allow_patterns`` 是显式白名单：只用于 ``--unfreeze-heads`` 指定的新 head，
    其余 AE/backbone 仍必须冻结。
    """
    allow = list(allow_patterns or ())
    leaked: List[str] = []
    for name, param in model.named_parameters():
        stripped = _strip_peft_prefix(name)
        if "lora_" in name.lower():
            continue
        if _group_of(stripped) == "bev" or _is_ue_param_name(name):
            continue
        if _matches_name_pattern(stripped, allow):
            continue
        if getattr(param, "requires_grad", False):
            leaked.append(name)
    if leaked and strict:
        raise RuntimeError(
            "AE 原始权重必须冻结（只允许 LoRA 参数可训练），但发现: %s" % leaked[:8]
        )
    return leaked


def unfreeze_named_params(model: Any, patterns: Sequence[str]) -> List[str]:
    """在 LoRA/整体 freeze 之后，只解冻指定模块前缀的参数并切回 train。

    仅用于 ``route_head`` / ``waypoints_head`` / ``velocity_head`` 这类小 head；
    调用方随后仍会执行 ``assert_ue_frozen`` 与带白名单的
    ``assert_ae_frozen``，避免误放开 UE/AE/backbone。
    """
    patterns = list(patterns or ())
    matched: List[str] = []
    if not patterns:
        return matched
    for name, param in model.named_parameters():
        if _matches_name_pattern(_strip_peft_prefix(name), patterns):
            param.requires_grad = True
            matched.append(name)
    for name, module in model.named_modules():
        if _matches_name_pattern(_strip_peft_prefix(name), patterns):
            if hasattr(module, "train"):
                module.train()
    return matched


def _matches_before_trainable(name: str, before: set) -> bool:
    """PEFT 参数名与冻结前白名单的**精确**匹配（避免宽松 endswith 误放开 UE）。"""
    stripped = _strip_peft_prefix(name)
    return any(stripped == n or stripped.endswith("." + n) for n in before)


def freeze_ue(model: Any, freeze: bool = True, train_ae: bool = True,
              train_bev: bool = True) -> Dict[str, List[str]]:
    """冻结 UE，保留 BEV 编码器与 AE 可训练。

    ``freeze=True`` 时：全部参数先置 ``requires_grad=False``（等价于
    ``model.language_model.requires_grad_(False)`` 与
    ``model.visual.requires_grad_(False)`` / ``model.vision_model.requires_grad_(False)``），
    再按名字白名单恢复 ``*_mot_gen`` / waypoints_head 等 AE 模块与 BEV 模块。
    同时对冻结模块切到 eval、可训练模块切回 train（对齐官方 freeze_llm_und 做法）。
    返回按组分类的参数名，便于日志核对。
    """
    _set_requires_grad(model, False)
    groups: Dict[str, List[str]] = {"ue": [], "ae": [], "bev": [], "other": []}
    for name, param in model.named_parameters():
        group = _group_of(name)
        groups[group].append(name)
        if group == "bev" and train_bev:
            param.requires_grad = True
        elif group == "ae" and train_ae:
            param.requires_grad = True
        elif not freeze and group == "ue":
            param.requires_grad = True
    # 强制冻结显式的 UE 子模块（即使命名不在 UE_KEYWORDS 里）
    if freeze:
        for attr in ("language_model", "llm", "visual", "vision_model", "vit"):
            submodule = getattr(model, attr, None)
            if submodule is not None:
                _set_requires_grad(submodule, False)
                for name, param in submodule.named_parameters():
                    # AE 内嵌在 language_model 里，这里单独恢复
                    if train_ae and _group_of(name) == "ae":
                        param.requires_grad = True
    trainable = {name for name, p in model.named_parameters() if getattr(p, "requires_grad", False)}
    for name, module in model.named_modules():
        want_train = any(n == name or n.startswith(name + ".") for n in trainable)
        if hasattr(module, "train") and hasattr(module, "eval"):
            module.train(want_train)
    if freeze:
        assert_ue_frozen(model)
    return groups


def describe_trainable(model: Any) -> Dict[str, Dict[str, int]]:
    """打印/返回分组参数量，便于确认「UE 冻结、BEV+AE 训练」。"""
    stats: Dict[str, Dict[str, int]] = {
        g: {"total": 0, "trainable": 0} for g in ("ue", "ae", "bev", "other")
    }
    for name, param in model.named_parameters():
        count = int(getattr(param, "numel", lambda: 1)())
        g = _group_of(name)
        stats[g]["total"] += count
        if getattr(param, "requires_grad", False):
            stats[g]["trainable"] += count
    return stats


def attach_bev_adapter(model: Any, args: argparse.Namespace) -> Any:
    """按另一子代理已落地的接口调用 BEV 适配器，本脚本不实现它。

    默认对接 ``mot.modeling.bev_encoder.ivfc_bev_adapter.IVFCBEVEncoderAdapter``::

        IVFCBEVEncoderAdapter(config=checkpoint_dir, input_channels=bev_channels)

    也兼容通用 factory ``build_bev_adapter(model, bev_channels=..., hidden_size=...)``。
    构造参数按被调用方签名自动筛选（签名里没有的参数不传）。返回值挂到
    ``model.ivfc_bev_adapter``；若返回对象不是 nn.Module，则其内部 ``backbone`` /
    ``stem`` 等 nn.Module 会单独注册为 ``ivfc_bev_backbone`` / ``ivfc_bev_stem``，
    否则 PyTorch 不会把它们计入 ``model.named_parameters()``。
    """
    try:
        module = importlib.import_module(args.bev_adapter_module)
    except ImportError as exc:
        raise RuntimeError(
            f"BEV 适配模块 {args.bev_adapter_module!r} 不可用；"
            "请确认 Automot/mot/modeling/bev_encoder/ivfc_bev_adapter.py 已落地并设好 PYTHONPATH。"
        ) from exc
    factory = getattr(module, args.bev_adapter_factory, None)
    if factory is None or not callable(factory):
        raise RuntimeError(
            f"{args.bev_adapter_module}.{args.bev_adapter_factory} 不存在或不可调用"
        )

    config_dir = args.bev_config or args.checkpoint
    candidates: Dict[str, Any] = {
        "config": config_dir,                     # IVFCBEVEncoderAdapter
        "input_channels": args.bev_channels,      # IVFCBEVEncoderAdapter
        "bev_channels": args.bev_channels,        # 通用 factory
        "hidden_size": getattr(model, "hidden_size", None),
    }
    params = list(inspect.signature(factory).parameters.values())
    param_names = {p.name for p in params}
    accepts_var_kw = any(p.kind == inspect.Parameter.VAR_KEYWORD for p in params)
    kwargs = {k: v for k, v in candidates.items()
              if v is not None and (accepts_var_kw or k in param_names)}
    takes_model = (
        any(p.name in ("model", "automot") for p in params)
        or accepts_var_kw
        or not params
    )
    adapter = factory(model, **kwargs) if takes_model else factory(**kwargs)
    if adapter is None:  # factory 原地修改 model
        return model
    if not hasattr(model, "ivfc_bev_adapter"):
        setattr(model, "ivfc_bev_adapter", adapter)
    # 非 nn.Module 的包装类：显式注册内部子模块，保证参数被 freeze_ue / optimizer 看到
    if not hasattr(adapter, "named_parameters"):
        for attr in ("backbone", "stem"):
            sub = getattr(adapter, attr, None)
            if sub is not None and hasattr(sub, "parameters"):
                setattr(model, "ivfc_bev_" + attr, sub)
    return model


def _is_attention_module(name: str, module: Any) -> bool:
    """判断一个模块是否为注意力块（按类名或模块名后缀，兼容 nn.Module / mock）。"""
    cls_name = type(module).__name__.lower()
    if "attention" in cls_name:
        return True
    tail = name.rsplit(".", 1)[-1].lower()
    return "attn" in tail or "attention" in tail


def _is_linear_module(module: Any) -> bool:
    return "linear" in type(module).__name__.lower()


def select_ae_attention_lora_targets(model: Any,
                                     patterns: Optional[Sequence[str]] = None) -> List[str]:
    """选出 AE 注意力块里的投影层 Linear，作为 LoRA target_modules。

    只包含 ``self_attn`` / ``*Attention*`` 模块内部的 Linear，且必须属于 AE
    生成侧（默认匹配 ``AE_ATTENTION_LINEAR_PATTERNS``，如
    ``q_proj_mot_gen`` / ``k_proj_mot_gen`` / ``v_proj_mot_gen`` /
    ``o_proj_mot_gen``）。UE 理解侧的 ``q_proj`` 等、AE 的 MLP、输出头和 BEV
    适配层一律不选。``patterns`` 显式给出时按子串匹配替换默认模式，但 UE 冻结
    与「必须位于注意力块内」两条约束不变。
    """
    wanted = tuple(p for p in (patterns or ()) if p) or AE_ATTENTION_LINEAR_PATTERNS
    targets: set = set()
    for name, module in model.named_modules():
        if not name or not _is_attention_module(name, module):
            continue
        for sub_name, sub in module.named_modules():
            full = name + ("." + sub_name if sub_name else "")
            if not _is_linear_module(sub) or full in targets:
                continue
            # UE 上的任何投影（包括同一 attention 里的 q/k/v/o_proj）绝不挂 LoRA。
            if _is_ue_param_name(full + ".weight"):
                continue
            leaf = full.rsplit(".", 1)[-1]
            if any(p in leaf for p in wanted) or any(h in full for h in AE_ATTENTION_HINTS):
                targets.add(full)
    return sorted(targets)


def enable_gradient_checkpointing(model: Any, enabled: bool = True) -> Any:
    """开启/关闭梯度检查点（惰性、幂等；纯 mock 模型也记录开关状态）。

    真实 HF 模型优先调用 ``gradient_checkpointing_enable(use_reentrant=False)``，
    同时把 ``config.use_cache=False``（否则生成缓存与检查点冲突）。若模块没有
    对应方法（例如单测用的 fake module），只写标记位供断言。
    """
    if not enabled:
        setattr(model, "gradient_checkpointing_enabled", False)
        return model
    if getattr(model, "gradient_checkpointing_enabled", False):
        return model

    for candidate in (model, getattr(model, "base_model", None),
                      getattr(model, "language_model", None)):
        if candidate is None:
            continue
        fn = getattr(candidate, "gradient_checkpointing_enable", None)
        if not callable(fn):
            continue
        try:
            fn(gradient_checkpointing_kwargs={"use_reentrant": False})
        except TypeError:  # 老版本 transformers 不接受 kwargs
            fn()
        break
    config = getattr(model, "config", None)
    if config is not None and hasattr(config, "use_cache"):
        config.use_cache = False
    setattr(model, "gradient_checkpointing_enabled", True)
    return model


def wrap_action_expert_with_lora(model: Any, rank: int, alpha: int,
                                 dropout: float = 0.05,
                                 freeze_base: bool = False,
                                 target_regex: str = "",
                                 attention_only: bool = False,
                                 target_modules: Optional[Sequence[str]] = None) -> Any:
    """用 PEFT LoRA 包住 AE，同时维持 UE 冻结。

    默认（``attention_only=False``）保持旧行为：扫描 AE/BEV 的 Linear。
    新阶段一模式令 ``attention_only=True``，只把 LoRA 挂到 AE 注意力块的投影层
    （``*_proj_mot_gen``），配合 ``freeze_base=True`` 后只有 rank16 的 LoRA
    A/B 可训练，UE 与 AE 原始权重一律 ``requires_grad=False``。
    """
    try:
        from peft import LoraConfig  # 惰性导入
        try:
            from peft.tuners.lora import LoraModel  # 纯 kwargs 透传，不用 task-specific PeftModel
            _HAS_LORA_MODEL = True
        except ImportError:  # 单测里的 fake peft 没有 tuners 子包
            from peft import get_peft_model as _get_peft_model
            _HAS_LORA_MODEL = False
    except ImportError as exc:  # pragma: no cover - 环境相关
        raise RuntimeError(
            "PEFT 不可用；请 pip install peft>=0.11，或加 --no-lora 走全量训练路径。"
        ) from exc

    pattern = re.compile(target_regex) if target_regex else None
    targets: List[str] = []
    if attention_only:
        targets = select_ae_attention_lora_targets(model, target_modules)
        if pattern is not None:
            targets = [n for n in targets if pattern.search(n)]
        if not targets:
            raise RuntimeError(
                "未找到 AE 注意力投影层；请确认 --layer-module 为 "
                "Qwen3VLMoTDecoderLayer（含 *_proj_mot_gen），或用 "
                "--lora-target-modules 显式指定。"
            )
    else:
        for name, module in model.named_modules():
            if not _is_linear_module(module):
                continue
            # UE（语言主干/视觉塔）绝不挂 LoRA；只放行 AE/BEV 生成与融合分支。
            if _is_ue_param_name(name + ".weight"):
                continue
            if not any(key in name for key in AE_KEYWORDS + BEV_KEYWORDS):
                continue
            if pattern is not None and not pattern.search(name):
                continue
            if target_modules and not any(p in name for p in target_modules):
                continue
            targets.append(name)
        if not targets:
            raise RuntimeError("未找到任何 AE/BEV Linear 层，请检查 BEV 适配器是否已挂载或 LoRA 正则是否过严")

    before = {name for name, p in model.named_parameters() if getattr(p, "requires_grad", False)}
    config = LoraConfig(
        r=rank, lora_alpha=alpha, lora_dropout=dropout, bias="none",
        task_type="FEATURE_EXTRACTION", target_modules=targets,
    )
    # 关键：不能用 get_peft_model 返回的 task-specific PeftModel。
    # PeftModelForCausalLM / PeftModelForFeatureExtraction 的 forward 都会
    # 强制注入 input_ids/attention_mask/labels 等参数，而 AutoMoT.forward 收
    # packed 张量，会报 "unexpected keyword argument 'input_ids'"。
    # 直接用 LoraModel：其 forward 是 self.model.forward(*args, **kwargs) 纯透传。
    if _HAS_LORA_MODEL:
        peft_model = LoraModel(model, {"default": config}, "default")
    else:  # 仅测试环境的 fake peft 走这条
        peft_model = _get_peft_model(model, config)
    # PEFT 可能重置 requires_grad；显式恢复：LoRA 参数 + 原本可训练的 BEV/AE 参数。
    # 精确匹配避免宽松 endswith 误放开 UE 冻结参数；UE 上的 LoRA 也不放行。
    for name, param in peft_model.named_parameters():
        want = (("lora_" in name and not _is_ue_param_name(name))
                or _matches_before_trainable(name, before))
        if freeze_base and not ("lora_" in name and not _is_ue_param_name(name)):
            want = False
        param.requires_grad = bool(want)
    assert_ue_frozen(peft_model)
    return peft_model


def freeze_all_base_params(model: Any) -> None:
    """把 base 模型所有参数置为 frozen（增量训练：UE / AE / BEV 原始权重全部冻结）。"""
    _set_requires_grad(model, False)
    assert_ue_frozen(model)


def load_lora_adapter(model: Any, adapter_dir: str, is_trainable: bool = True) -> Any:
    """从已有 PEFT adapter 目录加载 LoRA 并继续训练。

    用于增量轮次：base 始终由 ``--checkpoint`` 构造（同一份冻结权重），这里只恢复
    上一轮的 LoRA 增量。加载后严格保证只有非 UE 的 LoRA 参数可更新。
    """
    try:
        from peft import LoraConfig  # 惰性导入
        from peft.tuners.lora import LoraModel
        from safetensors.torch import load_file as _load_safetensors
    except ImportError as exc:  # pragma: no cover - 环境相关
        raise RuntimeError("加载已有 LoRA 需要 PEFT/safetensors：%s" % exc) from exc
    if not os.path.isdir(adapter_dir):
        raise FileNotFoundError(f"LoRA adapter 目录不存在: {adapter_dir}")
    config = LoraConfig.from_pretrained(adapter_dir)
    wrapped = LoraModel(model, {'default': config}, 'default')
    target_names = {n for n, _ in wrapped.named_parameters() if 'lora_' in n}
    state = _load_safetensors(os.path.join(adapter_dir, 'adapter_model.safetensors'))
    mapped = {}
    for key, tensor in state.items():
        candidates = [key]
        # 训练导出键：...lora_A.weight；PEFT 期望 ...lora_A.default.weight
        for lora_key in ('lora_A', 'lora_B'):
            old = '.' + lora_key + '.'
            new = '.' + lora_key + '.default.'
            if old in key:
                candidates += [key.replace(old, new),
                               'base_model.model.' + key.replace(old, new)]
        candidates += ['base_model.model.' + key]
        for name in candidates:
            if name in target_names:
                mapped[name] = tensor
                break
    missing = sorted(target_names - set(mapped))
    if missing:
        raise RuntimeError('LoRA adapter 缺少张量（前 4 个）: %s' % missing[:4])
    wrapped.load_state_dict(mapped, strict=False)
    peft_model = wrapped
    for name, param in peft_model.named_parameters():
        want = bool(is_trainable) and "lora_" in name and not _is_ue_param_name(name)
        param.requires_grad = want
    assert_ue_frozen(peft_model)
    return peft_model


# --------------------------------------------------------------------------------------
# 复用官方 loader 构造模型
# --------------------------------------------------------------------------------------


def load_automot_state_dict(checkpoint: str) -> Dict[str, Any]:
    """直接复用官方 ``load_safetensors_weights``；仅在导入失败时走等价兜底。

    发布 checkpoint 里 BEV→LLM 投影叫 ``transfuser_proj``，当前代码里同名层叫
    ``bev_encoder_proj``（shape 完全一致 [2560,1512]）。官方
    ``normalize_automot_state_dict`` 是恒等映射，不会重命名，导致 missing=2。
    这里显式对齐，避免这层 3.87M 参数随机初始化。
    """
    append_automot_paths()
    try:
        from train.train_automot import load_safetensors_weights  # 官方实现
        state = load_safetensors_weights(checkpoint)
    except Exception:
        from safetensors.torch import load_file
        from mot.modeling.automot.checkpoint_utils import normalize_automot_state_dict

        single = os.path.join(checkpoint, "model.safetensors")
        if os.path.isfile(single):
            return normalize_automot_state_dict(load_file(single))
        import glob
        files = sorted(glob.glob(os.path.join(checkpoint, "model-*.safetensors")))
        if not files:
            raise FileNotFoundError(f"checkpoint 下没有 safetensors: {checkpoint}")
        merged: Dict[str, Any] = {}
        for path in files:
            merged.update(load_file(path))
        state = normalize_automot_state_dict(merged)
    for old, new in (('transfuser_proj.weight', 'bev_encoder_proj.weight'),
                     ('transfuser_proj.bias', 'bev_encoder_proj.bias')):
        if old in state and new not in state:
            state[new] = state.pop(old)
    return state


def load_official_bev_state(model: Any, checkpoint: str) -> bool:
    """把官方 checkpoint 里的 ``bev_encoder.*`` 权重装进新挂载的 1ch 适配器。

    官方单文件 ``model.safetensors`` 含 1146 个 ``bev_encoder.*`` 张量（1ch LiDAR
    regnety_032），但 AutoMoT 模块本身没有 ``bev_encoder`` 子模块，``build_model``
    的 ``load_state_dict(strict=False)`` 会把这些键当成 unexpected 丢弃。若不显式
    搬运，适配器只会拿到 timm 随机/ImageNet 初始化，1ch 预训练 BEV 就白丢了。

    只在 ``init_lora`` 为空的第一轮调用；增量轮次继续用上一轮的
    ``bev_adapter.safetensors``（由 ``load_bev_adapter_state`` 负责）。
    """
    adapter = getattr(model, "ivfc_bev_adapter", None)
    backbone = getattr(adapter, "backbone", None)
    if backbone is None or not hasattr(backbone, "state_dict"):
        raise RuntimeError("官方 BEV 权重需要 model.ivfc_bev_adapter.backbone，当前未挂载")

    prefix = "bev_encoder."
    state: Dict[str, Any] = {}
    single = os.path.join(checkpoint, "model.safetensors")
    if os.path.isfile(single):
        try:
            from safetensors import safe_open
        except ImportError as exc:  # pragma: no cover
            raise RuntimeError("读取官方 BEV 权重需要 safetensors") from exc
        with safe_open(single, framework="pt", device="cpu") as fh:
            state = {k[len(prefix):]: fh.get_tensor(k)
                     for k in fh.keys() if k.startswith(prefix)}
    else:
        full = load_automot_state_dict(checkpoint)
        state = {k[len(prefix):]: v for k, v in full.items() if k.startswith(prefix)}
    if not state:
        raise RuntimeError(f"官方 checkpoint 中没有 {prefix}* 权重: {checkpoint}")

    target = backbone.state_dict()
    result = backbone.load_state_dict(state, strict=False)
    missing = list(getattr(result, "missing_keys", []) or [])
    unexpected = list(getattr(result, "unexpected_keys", []) or [])
    loaded = len(state) - len(unexpected)
    print(f"[ivfc_sft] 官方 BEV encoder 权重: loaded={loaded}/{len(state)} "
          f"missing={len(missing)} unexpected={len(unexpected)}", flush=True)
    if missing:
        print(f"[ivfc_sft] 官方 BEV missing 前 4 个: {missing[:4]}", flush=True)
    if unexpected:
        print(f"[ivfc_sft] 官方 BEV unexpected 前 4 个: {unexpected[:4]}", flush=True)
    if loaded < 1000:
        raise RuntimeError(f"官方 BEV 权重加载过少: {loaded}/{len(state)}")
    return True


def load_head_params_state(model: Any, path: str) -> bool:
    """把上一轮导出的 ``head_params.safetensors`` 装回 base 模型。

    ``route_head.* / waypoints_head.* / velocity_head.*`` 与 BEV 通道数无关，
    因此可以把 1ch r16 训练好的 heads 作为 6ch 增量训练的初始化，避免又从
    官方 base heads 重新学。必须在 LoRA 包装前调用，此时 key 没有
    ``base_model.model.`` 前缀。
    """
    if not os.path.isfile(path):
        raise FileNotFoundError(f"init_heads 不是文件: {path}")
    try:
        from safetensors.torch import load_file
    except ImportError as exc:  # pragma: no cover
        raise RuntimeError("读取 head params 需要 safetensors") from exc
    state = load_file(path)
    if not state:
        raise RuntimeError(f"init_heads 为空: {path}")
    target = model.state_dict()
    mapped = {k: v for k, v in state.items() if k in target}
    missing = sorted(k for k in state if k not in target)
    if not mapped:
        raise RuntimeError(
            "init_heads 没有匹配到模型（示例 key=%s）" % sorted(state)[:4])
    result = model.load_state_dict(mapped, strict=False)
    unexpected = list(getattr(result, "unexpected_keys", []) or [])
    print(f"[ivfc_sft] 已加载 init heads: loaded={len(mapped)}/{len(state)} "
          f"missing={len(missing)} unexpected={len(unexpected)}", flush=True)
    if missing:
        print(f"[ivfc_sft] init heads missing 前 4 个: {missing[:4]}", flush=True)
    return True


def build_model(args: argparse.Namespace) -> Any:
    """按官方 train_automot.py 的初始化顺序构造 AutoMoT，不重写加载逻辑。"""
    append_automot_paths()
    import torch
    from transformers import AutoProcessor
    from transformers.models.qwen3_vl.configuration_qwen3_vl import Qwen3VLVisionConfig
    from transformers.models.qwen3_vl.modeling_qwen3_vl import Qwen3VLVisionModel
    from mot.modeling.automot import (
        AutoMoT, AutoMoTConfig, Qwen3VLTextConfig, Qwen3VLForConditionalGenerationMoT,
    )

    qwen3vl_path = args.qwen3vl_path or args.checkpoint
    if not qwen3vl_path:
        raise ValueError("需要 --qwen3vl-path 或 --checkpoint 来读取 config.json")
    with open(os.path.join(qwen3vl_path, "config.json"), "r", encoding="utf-8") as f:
        full_config = json.load(f)

    llm_config = Qwen3VLTextConfig(**full_config["text_config"])
    llm_config.layer_module = args.layer_module
    llm_config.qk_norm = args.llm_qk_norm
    llm_config.tie_word_embeddings = args.tie_word_embeddings
    llm_config.freeze_und = bool(args.freeze_ue)  # UE 冻结时阻断理解侧 -> AE 的梯度
    llm_config.mot_num_attention_heads = args.mot_num_attention_heads
    llm_config.mot_num_key_value_heads = args.mot_num_key_value_heads
    llm_config.mot_intermediate_size = args.mot_intermediate_size

    if args.finetune_from_hf:
        language_model = Qwen3VLForConditionalGenerationMoT(llm_config)
    else:
        language_model = Qwen3VLForConditionalGenerationMoT.from_pretrained(
            args.llm_path, config=llm_config, attn_implementation="sdpa", dtype=torch.bfloat16,
        )
    if args.copy_init_mot:
        language_model.init_mot()

    vit_config = Qwen3VLVisionConfig(**full_config["vision_config"])
    vision_model = None
    if args.visual_und:
        vit_path = args.vit_path or qwen3vl_path
        if args.finetune_from_hf:
            vision_model = Qwen3VLVisionModel(vit_config)
        else:
            vision_model = Qwen3VLVisionModel.from_pretrained(vit_path, config=vit_config)
        vision_model.eval()

    config = AutoMoTConfig(
        visual_und=args.visual_und,
        llm_config=llm_config,
        vision_config=vit_config,
        vit_max_num_patch_per_side=args.vit_max_num_patch_per_side,
        connector_act=args.connector_act,
        interpolate_pos=args.interpolate_pos,
        reasoning_query_dim=args.reasoning_query_dim,
        reasoning_query_tokens=args.reasoning_query_tokens,
        action_query_dim=args.action_query_dim,
        action_query_tokens=args.action_query_tokens,
    )
    model = AutoMoT(language_model, vision_model, config)

    state_dict = load_automot_state_dict(args.checkpoint)
    missing, unexpected = model.load_state_dict(state_dict, strict=False)
    real_missing = [k for k in missing if k != "language_model.lm_head.weight"]
    real_unexpected = [k for k in unexpected
                       if not k.startswith("bev_encoder.")
                       and k != "language_model.lm_head.weight"]
    print(f"[ivfc_sft] AutoMoT 权重加载: missing={len(real_missing)}, unexpected={len(real_unexpected)}")

    processor = AutoProcessor.from_pretrained(qwen3vl_path)
    model.tokenizer = processor.tokenizer
    try:
        from train.train_automot import convert_model_dtype_with_exceptions
        model = convert_model_dtype_with_exceptions(
            model, torch.bfloat16, exclude_buffer_patterns=["inv_freq"]
        )
    except Exception:
        model = model.to(torch.bfloat16)
    return model


# --------------------------------------------------------------------------------------
# 训练骨架
# --------------------------------------------------------------------------------------


def iter_batches(dataset: SFTJsonlDataset, batch_size: int, epochs: int,
                 seed: int = 42, weights: Optional[Sequence[float]] = None,
                 num_samples: Optional[int] = None) -> Iterable[Tuple[int, List[SFTExample]]]:
    """避免引入 DataLoader；纯 Python 的 epoch / shuffle / batch 迭代。

    给 weights 时等价 WeightedRandomSampler(replacement=True)：
    每个 epoch 抽 num_samples 个索引（默认 len(dataset)），左/右转等稀有样本可被重复抽到。
    """
    rng = random.Random(seed)
    n = len(dataset)
    for epoch in range(epochs):
        if weights is not None:
            total = int(num_samples or n)
            order = rng.choices(range(n), weights=list(weights), k=total)
            rng.shuffle(order)
        else:
            order = list(range(n))
            rng.shuffle(order)
        for start in range(0, len(order), batch_size):
            idx = order[start: start + batch_size]
            batch = dataset.collate([dataset[i] for i in idx])
            yield epoch, batch


def build_sample_weights(dataset: Any, args: Any) -> List[float]:
    """按 decision/source 生成 WeightedRandomSampler 权重。"""
    turn_w = float(getattr(args, 'sample_weight_turn', 1.0) or 1.0)
    aux_w = float(getattr(args, 'sample_weight_left_aux', 1.0) or 1.0)
    stop_w = float(getattr(args, 'sample_weight_stop', 1.0) or 1.0)
    case_weights: Dict[str, float] = {}
    for item in str(getattr(args, 'sample_weight_case', '') or '').split(','):
        item = item.strip()
        if not item or '=' not in item:
            continue
        case, raw = item.split('=', 1)
        try:
            case_weights[case.strip()] = max(1.0, float(raw))
        except ValueError:
            continue
    weights: List[float] = []
    counts = {'turn': 0, 'left_aux': 0, 'stop': 0, 'case': 0}
    for i in range(len(dataset)):
        ex = dataset[i]
        meta = getattr(ex, 'metadata', {}) or {}
        token = str(meta.get('decision_token') or '').lower()
        source = str(meta.get('source') or '')
        case_id = str(meta.get('case_id') or '')
        w = 1.0
        if 'left' in token or 'right' in token:
            w = max(w, turn_w); counts['turn'] += 1
        if source == 'left_aux':
            w = max(w, aux_w); counts['left_aux'] += 1
        if 'stop' in token or 'slow' in token:
            w = max(w, stop_w); counts['stop'] += 1
        if case_id in case_weights:
            w = max(w, case_weights[case_id]); counts['case'] += 1
        weights.append(w)
    print('[ivfc_sft] sample weights: n=%d turn=%d left_aux=%d stop=%d case=%d '
          'w_turn=%.1f w_aux=%.1f w_stop=%.1f case_spec=%s mean=%.2f' % (
              len(weights), counts['turn'], counts['left_aux'], counts['stop'],
              counts['case'], turn_w, aux_w, stop_w, case_weights,
              sum(weights) / max(1, len(weights))), flush=True)
    return weights


def oom_error_types(torch_module: Any) -> Tuple[type, ...]:
    """收集可作为 ``except`` 参数的 OOM 异常类型，兼容真实 torch 与 fake torch。"""
    out: List[type] = []
    for owner in (getattr(torch_module, "cuda", None), torch_module):
        cls = getattr(owner, "OutOfMemoryError", None)
        if isinstance(cls, type) and cls not in out:
            out.append(cls)
    return tuple(out)


class CudaMemoryGuard:
    """显存守卫：周期性 ``empty_cache`` + 峰值日志 + 告警时 workers 降 0。

    所有 ``torch.cuda`` 调用都经 ``torch_module`` 注入（默认惰性 import torch），
    因此无 GPU / 无 torch 的纯 Python 单测可直接注入 fake cuda。本类不碰模型
    forward / 优化器，只在训练循环里做清理与观测，默认开关下不影响 CE 训练。
    """

    def __init__(self, torch_module: Any = None, *,
                 empty_cache_steps: int = DEFAULT_EMPTY_CACHE_STEPS,
                 num_workers: int = DEFAULT_NUM_WORKERS,
                 warn_ratio: float = MEMORY_WARN_RATIO):
        if torch_module is None:
            try:
                import torch as torch_module  # type: ignore
            except ImportError:  # pragma: no cover - 取决于环境
                torch_module = None
        self.torch = torch_module
        self.empty_cache_steps = max(0, int(empty_cache_steps))
        self.base_num_workers = max(0, int(num_workers))
        self.warn_ratio = float(warn_ratio)
        self.memory_pressure = False
        self.empty_cache_calls = 0
        self.last_peak_bytes: Optional[int] = None
        self._cpu_notice = False

    @property
    def cuda(self) -> Any:
        return getattr(self.torch, "cuda", None) if self.torch is not None else None

    def available(self) -> bool:
        fn = getattr(self.cuda, "is_available", None)
        return bool(fn()) if callable(fn) else False

    def effective_num_workers(self) -> int:
        """告警后强制 0，否则沿用 CLI / IVFC_NUM_WORKERS 的 worker 数。"""
        return 0 if self.memory_pressure else self.base_num_workers

    @staticmethod
    def format_bytes(value: int) -> str:
        return f"{int(value) / (1024 ** 3):.2f} GiB ({int(value)} bytes)"

    def peak_bytes(self) -> Optional[int]:
        """读取 ``torch.cuda.max_memory_allocated()``，不可用时返回 None。"""
        fn = getattr(self.cuda, "max_memory_allocated", None)
        if not callable(fn):
            return None
        try:
            value = int(fn())
        except (TypeError, ValueError, RuntimeError):  # pragma: no cover - mock
            return None
        self.last_peak_bytes = value
        return value

    def _total_bytes(self) -> Optional[int]:
        fn = getattr(self.cuda, "get_device_properties", None)
        if not callable(fn):
            return None
        try:
            total = int(getattr(fn(0), "total_memory", 0))
        except Exception:  # pragma: no cover - mock 兼容
            return None
        return total or None

    def log_peak(self, tag: str) -> Optional[int]:
        """打印显存峰值；CUDA 不可用时只提示一次，避免刷屏。"""
        if not self.available():
            if not self._cpu_notice:
                print("[ivfc_sft] CUDA 不可用：跳过显存峰值日志与 empty_cache", flush=True)
                self._cpu_notice = True
            return None
        peak = self.peak_bytes()
        if peak is None:
            if not self._cpu_notice:
                print("[ivfc_sft] CUDA 不可用：跳过显存峰值日志与 empty_cache", flush=True)
                self._cpu_notice = True
            return None
        print(f"[ivfc_sft] {tag} 显存峰值(max_memory_allocated): "
              f"{self.format_bytes(peak)}", flush=True)
        return peak

    def check_pressure(self) -> bool:
        """峰值达到总显存阈值时标记压力（workers 降 0）；返回是否本次新触发。"""
        if self.memory_pressure or not self.available():
            return False
        peak, total = self.peak_bytes(), self._total_bytes()
        if peak is None or not total or peak < self.warn_ratio * total:
            return False
        self.memory_pressure = True
        print(f"[ivfc_sft] 显存压力告警：峰值 {self.format_bytes(peak)} 已达总显存 "
              f"{self.warn_ratio:.0%}；num_workers {self.base_num_workers} -> 0", flush=True)
        return True

    def empty_cache(self) -> bool:
        """调用 ``torch.cuda.empty_cache()`` 并重置峰值统计；返回是否真的执行。"""
        if not self.available():
            return False
        fn = getattr(self.cuda, "empty_cache", None)
        if not callable(fn):
            return False
        fn()
        self.empty_cache_calls += 1
        reset = getattr(self.cuda, "reset_peak_memory_stats", None)
        if callable(reset):
            try:
                reset()
            except TypeError:  # pragma: no cover - mock 兼容
                pass
        return True

    def maybe_empty_cache(self, step: int, *, epoch_end: bool = False) -> bool:
        """每 N step 或 epoch 结束时打印峰值并清理；返回是否执行了 empty_cache。"""
        due = bool(epoch_end) or (
            self.empty_cache_steps > 0 and step > 0 and step % self.empty_cache_steps == 0
        )
        if due:
            self.log_peak("epoch 结束" if epoch_end else f"step={step}")
        self.check_pressure()
        if due:
            return self.empty_cache()
        return False

    def on_oom(self, exc: BaseException) -> None:
        """捕获 OOM 时立即清理并标记压力；是否重抛由调用方决定。"""
        if not self.memory_pressure:
            self.memory_pressure = True
            print(f"[ivfc_sft] 捕获 {type(exc).__name__}：num_workers "
                  f"{self.base_num_workers} -> 0，立即 empty_cache", flush=True)
        self.log_peak("OOM 前")
        self.empty_cache()

    def announce(self, *, mmap_features: bool, bev_cache_size: int) -> None:
        """训练开始时打印一次生效配置，便于从日志复核开关。"""
        print(f"[ivfc_sft] 显存守卫: empty_cache_steps={self.empty_cache_steps}, "
              f"num_workers={self.effective_num_workers()}（{NUM_WORKERS_ENV} 可覆盖）, "
              f"mmap_features={bool(mmap_features)}, bev_cache_size={bev_cache_size}",
              flush=True)
        if not self.available():
            print("[ivfc_sft] CUDA 不可用：显存守卫仅记录配置，不调用 cuda API", flush=True)


def load_bev_adapter_state(model: Any, adapter_dir: str) -> bool:
    """增量轮次加载上一轮的 BEV 前端权重（与 LoRA 配套，避免随机重初始化）。

    ``ivfc_sft.py`` 的 ``--init-lora`` 只恢复 LoRA；BEV adapter 是每轮重新构造的，
    若不加载上一轮 ``bev_adapter.safetensors``，LoRA 会在一个全新的随机 BEV 特征上
    继续训练，闭环时也必须配套本轮随机 BEV，等于每轮都换输入分布。
    """
    path = os.path.join(adapter_dir, "bev_adapter.safetensors")
    if not os.path.isfile(path):
        print("[ivfc_sft] 上一轮无 bev_adapter.safetensors，BEV 前端保持新初始化")
        return False
    try:
        from safetensors.torch import load_file
    except ImportError as exc:  # pragma: no cover
        raise RuntimeError("加载 BEV adapter 需要 safetensors") from exc
    try:
        from ivfc_model_adapter import find_bev_adapter
    except ImportError:  # 以包形式导入
        here = os.path.dirname(os.path.abspath(__file__))
        if here not in sys.path:
            sys.path.insert(0, here)
        from ivfc_model_adapter import find_bev_adapter
    adapter = find_bev_adapter(model)
    if adapter is None:
        print("[ivfc_sft] 未找到 ivfc_bev_adapter，跳过 BEV 权重加载")
        return False
    state = load_file(path)
    loaded = 0
    if callable(getattr(adapter, "state_dict", None)):
        target = adapter.state_dict()
        mapped = {k: v for k, v in state.items() if k in target}
        if mapped:
            adapter.load_state_dict(mapped, strict=False)
            loaded = len(mapped)
    else:
        for attr in ("backbone", "stem"):
            sub = getattr(adapter, attr, None)
            if sub is None:
                continue
            prefix = attr + "."
            sub_state = {k[len(prefix):]: v for k, v in state.items() if k.startswith(prefix)}
            if not sub_state:
                continue
            result = sub.load_state_dict(sub_state, strict=False)
            loaded += len(sub_state)
            if result.missing_keys:
                print("[ivfc_sft] BEV %s missing=%d" % (attr, len(result.missing_keys)), flush=True)
            if result.unexpected_keys:
                print("[ivfc_sft] BEV %s unexpected=%d" % (attr, len(result.unexpected_keys)), flush=True)
    print("[ivfc_sft] 已加载上一轮 BEV adapter: %s (%d tensors)" % (path, loaded), flush=True)
    return loaded > 0


def collect_bev_adapter_state(model: Any) -> Dict[str, Any]:
    """收集 ``model.ivfc_bev_adapter`` 的权重，供 ``bev_adapter.safetensors`` 导出。

    ``IVFCBEVEncoderAdapter`` 不是 nn.Module，真实可训练权重在 ``backbone``
    （以及可能的 ``stem``）上；因此按 ``backbone.*`` / ``stem.*`` 前缀展开。
    若 adapter 本身实现了 ``state_dict()``（通用 factory 的情况），则直接用它。
    """
    try:
        from ivfc_model_adapter import find_bev_adapter
    except ImportError:  # 以包形式导入时保证同目录模块可见
        here = os.path.dirname(os.path.abspath(__file__))
        if here not in sys.path:
            sys.path.insert(0, here)
        from ivfc_model_adapter import find_bev_adapter

    adapter = find_bev_adapter(model)
    if adapter is None:
        return {}

    def cpu_tensor(value: Any) -> Any:
        for name in ("detach", "cpu", "contiguous"):
            method = getattr(value, name, None)
            if callable(method):
                value = method()
        return value

    state: Dict[str, Any] = {}
    if callable(getattr(adapter, "state_dict", None)):
        for name, value in adapter.state_dict().items():
            state[name] = cpu_tensor(value)
    else:
        for attr in ("backbone", "stem"):
            sub = getattr(adapter, attr, None)
            if sub is None or not callable(getattr(sub, "state_dict", None)):
                continue
            for name, value in sub.state_dict().items():
                state[f"{attr}.{name}"] = cpu_tensor(value)
    return state


class SFTTrainer:
    """单卡 SFT 骨架；不接仿真。可选按 case 留出验证集并在每个 epoch 末监控 loss。"""

    def __init__(self, model: Any, dataset: SFTJsonlDataset, args: argparse.Namespace,
                 val_dataset: Optional[Any] = None):
        self.model = model
        self.dataset = dataset
        self.val_dataset = val_dataset
        self.args = args
        self._last_periodic_save_step = 0
        self.val_history: List[Dict[str, Any]] = []

    def maybe_periodic_save(self, optimizer_steps: int) -> None:
        """每 ``--save-steps`` 个优化器 step 存一次 ckpt_step_N（0 = 关闭）。

        计数按**优化器更新**而非 micro-batch：micro-batch 1 + grad_accum 8 时，
        step 8/16/24 才各存一次。周期性 ckpt 与 ``final`` 是同一套 save() 产物
        （LoRA adapter + 可选 BEV adapter + sft_args.json），可直接用于断点续训。
        """
        save_steps = int(getattr(self.args, "save_steps", 0) or 0)
        if save_steps <= 0 or optimizer_steps <= 0 or optimizer_steps % save_steps:
            return
        if optimizer_steps == self._last_periodic_save_step:
            return
        self._last_periodic_save_step = optimizer_steps
        out_dir = os.path.join(self.args.output_dir, f"ckpt_step_{optimizer_steps}")
        print(f"[ivfc_sft] 周期性保存 optimizer_step={optimizer_steps} -> {out_dir}", flush=True)
        self.save(out_dir)

    def training_step(self, batch: Mapping[str, Any]) -> Tuple[Any, Dict[str, float]]:
        # 传入 model：真实 AutoMoT（含 PEFT/DDP 包装）需要 packed 输入，
        # 老 mock 模型走原样透传，保持向后兼容。
        class_weights = getattr(self.args, "resolved_class_weights", None)
        model_inputs = build_model_inputs(
            batch, self.model,
            bev_real_forward=bool(getattr(self.args, "bev_real_forward", False)),
            decision_gen_segment=bool(getattr(self.args, "decision_gen_segment", False)),
            mmap_features=bool(getattr(self.args, "mmap_features", True)),
            bev_cache_size=int(getattr(self.args, "bev_cache_size", DEFAULT_BEV_CACHE_SIZE)),
            class_weights=class_weights,
        )
        if os.getenv('IVFC_SFT_DEBUG_ADAPTER'):
            print('[ivfc_sft:adapter] model_inputs keys=%s' % sorted(model_inputs.keys()), flush=True)
        outputs = self.model(**model_inputs)
        # 官方 packed 路径：逐 token CE 的类别权重已经按 packed_label_ids 写进
        # ce_loss_weights，这里取回来做加权平均（模型 forward 本身不做权重相乘）。
        ce_loss_weights = model_inputs.get("ce_loss_weights")
        return loss_from_model_outputs(
            outputs, batch, traj_weight=self.args.traj_weight,
            route_weight=getattr(self.args, "route_weight", 1.0),
            traj_steps=self.args.traj_steps,
            ce_loss_weights=ce_loss_weights,
            class_weights=class_weights,
        )

    def evaluate(self, dataset: Any) -> Dict[str, float]:
        """在留出验证集上算 loss：``no_grad`` 不更新参数，也不进反向传播。

        注意：AutoMoT 的 packed forward 依赖 ``model.training=True``（切 eval 会
        掉进 ``forward_inference`` 而报 unexpected keyword 'packed_sequence'），
        因此这里只关梯度、不切 eval；指标仅用于监控过拟合趋势，与训练 loss 同口径。
        """
        import torch  # 惰性导入
        totals = {"ce": 0.0, "l1": 0.0, "total": 0.0}
        route_total = 0.0
        route_samples = 0
        samples = 0
        for _, batch in iter_batches(dataset, self.args.batch_size, 1, seed=self.args.seed):
            with torch.no_grad():
                _, parts = self.training_step(batch)
            count = len(batch.get("decision_id") or batch.get("input_ids") or [1])
            samples += count
            for key in totals:
                totals[key] += float(parts.get(key, 0.0)) * count
            route_l1 = parts.get("route_l1")
            if route_l1 is not None:
                route_total += float(route_l1) * count
                route_samples += count
        if samples == 0:
            raise ValueError("验证集为空，无法计算 validation loss")
        metrics = {key: value / samples for key, value in totals.items()}
        if route_samples:
            metrics["route_l1"] = route_total / route_samples
        return metrics

    def _run_validation(self, epoch: int, step: int | None = None) -> None:
        """epoch 末记录验证集 loss；没有 val_dataset 时完全跳过（旧行为不变）。"""
        if self.val_dataset is None or len(self.val_dataset) == 0:
            return
        metrics = self.evaluate(self.val_dataset)
        metrics["epoch"] = int(epoch)
        self.val_history.append(metrics)
        # 旧日志格式（epoch/n/ce/l1/loss 顺序）原样保留，golden 标记只追加在行尾：
        # 既能从日志直接看出是否黄金验证集，旧解析正则仍可匹配。
        line = (f"[ivfc_sft] validation epoch={metrics['epoch']} "
                + (f"step={step} " if step is not None else "")
                + f"n={len(self.val_dataset)} ce={metrics['ce']:.4f} "
                f"l1={metrics['l1']:.4f} loss={metrics['total']:.4f}")
        if "route_l1" in metrics:
            line += f" route_l1={metrics['route_l1']:.4f}"
        if bool(getattr(self.args, "golden_val_active", False)):
            line += " golden=true"
        print(line, flush=True)

    def train(self) -> None:
        import torch  # 惰性导入；本骨架只在真正训练时才需要

        assert_ue_frozen(self.model)  # 训练前再核对一次，确保全程冻结
        # 显式上 GPU：build_model 只在 CPU 上加载并转 bf16，不会自动建立 CUDA context。
        # 这里统一搬运（LoRA 包装后仍可 .to()），适配器会从参数推断 device。
        device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
        self.model.to(device)
        # build_model 里视觉塔调用了 .eval()；AutoMoT.language_model.forward 依据
        # self.training 在 forward_train(packed_sequence)/forward_inference 间切换。
        # 不切回 train() 会报 forward_inference() unexpected keyword 'packed_sequence'。
        self.model.train()
        print(f"[ivfc_sft] 模型已移至 {device} 并切回 train 模式，显存已分配", flush=True)
        if getattr(self.args, "gradient_checkpointing", False):
            enable_gradient_checkpointing(self.model, True)  # 幂等，直接构造 trainer 时也生效
        head_patterns = parse_name_patterns(getattr(self.args, "unfreeze_heads", ""))
        head_lr = float(getattr(self.args, "head_lr", 0.0) or 0.0)
        if head_lr <= 0:
            head_lr = float(self.args.lr)
        base_params: List[Any] = []
        head_params: List[Any] = []
        for name, param in self.model.named_parameters():
            if not getattr(param, "requires_grad", False):
                continue
            if head_patterns and _matches_name_pattern(
                    _strip_peft_prefix(name), head_patterns):
                head_params.append(param)
            else:
                base_params.append(param)
        params = base_params + head_params
        if not params:
            raise RuntimeError("没有可训练参数：请检查 freeze_ue / LoRA 配置")
        if head_params and head_lr != float(self.args.lr):
            optimizer = torch.optim.AdamW(
                [{"params": base_params, "lr": float(self.args.lr)},
                 {"params": head_params, "lr": head_lr}],
                lr=float(self.args.lr),
            )
            print(f"[ivfc_sft] 参数组: base_lr={self.args.lr} "
                  f"head_lr={head_lr} head_tensors={len(head_params)}", flush=True)
        else:
            optimizer = torch.optim.AdamW(params, lr=self.args.lr)
        os.makedirs(self.args.output_dir, exist_ok=True)
        print(f"[ivfc_sft] micro-batch={self.args.batch_size} "
              f"grad_accum={self.args.grad_accum} "
              f"effective_batch={self.args.batch_size * self.args.grad_accum} "
              f"save_steps={int(getattr(self.args, 'save_steps', 0) or 0)}")

        # OOM 守卫：只做 cuda 缓存清理 / 峰值观测，不改 forward、优化器与 CE 逻辑。
        guard = CudaMemoryGuard(
            torch,
            empty_cache_steps=int(getattr(self.args, "empty_cache_steps",
                                          DEFAULT_EMPTY_CACHE_STEPS)),
            num_workers=resolve_num_workers(self.args),
        )
        self.memory_guard = guard
        self.effective_num_workers = guard.effective_num_workers()
        guard.announce(
            mmap_features=bool(getattr(self.args, "mmap_features", True)),
            bev_cache_size=int(getattr(self.args, "bev_cache_size", DEFAULT_BEV_CACHE_SIZE)),
        )
        oom_types = oom_error_types(torch)
        sample_weights = None
        if any(float(getattr(self.args, name, 1.0) or 1.0) > 1.0 for name in (
                'sample_weight_turn', 'sample_weight_left_aux', 'sample_weight_stop')):
            sample_weights = build_sample_weights(self.dataset, self.args)

        step = 0
        optimizer_steps = 0
        self._last_periodic_save_step = 0
        previous_epoch: Optional[int] = None
        for epoch, batch in iter_batches(
            self.dataset, self.args.batch_size, self.args.epochs, seed=self.args.seed,
            weights=sample_weights, num_samples=len(self.dataset),
        ):
            if previous_epoch is not None and epoch != previous_epoch:
                guard.maybe_empty_cache(step, epoch_end=True)
                self.effective_num_workers = guard.effective_num_workers()
                self._run_validation(previous_epoch + 1)
            previous_epoch = epoch
            try:
                loss, parts = self.training_step(batch)
                (loss / self.args.grad_accum).backward()
            except oom_types as exc:
                # 显存真的爆了：先把缓存放掉并记下压力（workers 降 0），再由上层决定
                # 是否重试/终止；这里不吞异常，避免训练在损坏状态下继续。
                guard.on_oom(exc)
                self.effective_num_workers = guard.effective_num_workers()
                raise
            step += 1
            if step % self.args.grad_accum == 0:
                optimizer.step()
                optimizer.zero_grad(set_to_none=True)
                optimizer_steps += 1
                self.maybe_periodic_save(optimizer_steps)
                val_steps = int(getattr(self.args, "val_steps", 0) or 0)
                if val_steps > 0 and optimizer_steps % val_steps == 0:
                    self._run_validation(epoch + 1, step=optimizer_steps)
            guard.maybe_empty_cache(step)
            self.effective_num_workers = guard.effective_num_workers()
            if step % 20 == 0:
                line = (f"[ivfc_sft] epoch={epoch + 1} step={step} "
                        f"ce={parts['ce']:.4f} l1={parts['l1']:.4f} "
                        f"loss={parts['total']:.4f}")
                if parts.get("route_l1") is not None:
                    line += f" route_l1={float(parts['route_l1']):.4f}"
                print(line, flush=True)
        # 尾批不足一个累积窗口时也要更新，否则最后几个 micro-batch 的梯度被丢弃。
        if step > 0 and step % self.args.grad_accum != 0:
            optimizer.step()
            optimizer.zero_grad(set_to_none=True)
            optimizer_steps += 1
            self.maybe_periodic_save(optimizer_steps)
        if step > 0:  # 最后一个 epoch 结束也清理一次并打印峰值
            guard.maybe_empty_cache(step, epoch_end=True)
        self._run_validation(int(getattr(self.args, "epochs", 1)))
        self.save(os.path.join(self.args.output_dir, "final"))

    def save(self, out_dir: str) -> None:
        """LoRA 模式存 adapter；全量模式只存可训练参数（避免复制 4B UE）。

        ``--export-bev-adapter`` 显式开启时，额外写 ``bev_adapter.safetensors``
        （BEV 前端权重），并在 ``sft_args.json`` 里记录 ``bev_channels /
        bev_exported / bev_real_forward`` 供部署自检。默认关闭时产物与旧版一致。
        """
        os.makedirs(out_dir, exist_ok=True)
        bev_state = (collect_bev_adapter_state(self.model)
                     if getattr(self.args, "export_bev_adapter", False) else {})
        # 只导出显式解冻的 head（route_head / waypoints_head / velocity_head）。
        # LoRA 模式下 PEFT 只会保存 adapter，若不单独保存这些 head，r15 的
        # traj/route 改进会在部署时丢失。
        head_patterns = parse_name_patterns(getattr(self.args, "unfreeze_heads", ""))
        head_state = {}
        if head_patterns:
            head_state = {
                _strip_peft_prefix(name): p.detach().cpu().contiguous()
                for name, p in self.model.named_parameters()
                if getattr(p, "requires_grad", False)
                and _matches_name_pattern(_strip_peft_prefix(name), head_patterns)
            }
        # resolved_class_weights 是运行时构造的 torch.Tensor，不能 JSON 序列化；
        # 配置里保留原始字符串 / 数值，便于复现。
        args_payload = {k: v for k, v in vars(self.args).items()
                        if k != "resolved_class_weights"}
        golden_payload = {
            "active": bool(getattr(self.args, "golden_val_active", False)),
            "requested": list(getattr(self.args, "golden_val_requested", []) or []),
            "used": list(getattr(self.args, "golden_val_used", []) or []),
            "missing": list(getattr(self.args, "golden_val_missing", []) or []),
        }
        args_payload.update({
            "bev_channels": int(getattr(self.args, "bev_channels", 0)),
            "bev_exported": bool(bev_state),
            "bev_real_forward": bool(getattr(self.args, "bev_real_forward", False)),
            "head_params_exported": bool(head_state),
            "head_params_count": int(len(head_state)),
            "golden_val_active": golden_payload["active"],
            "golden_val_requested": golden_payload["requested"],
            "golden_val_used": golden_payload["used"],
            "golden_val_missing": golden_payload["missing"],
        })
        with open(os.path.join(out_dir, "sft_args.json"), "w", encoding="utf-8") as f:
            json.dump(args_payload, f, ensure_ascii=False, indent=2)
        # 单独的审计文件：golden case 列表一眼可见，便于跨轮次核对是否一致。
        with open(os.path.join(out_dir, GOLDEN_VAL_FILENAME), "w", encoding="utf-8") as f:
            json.dump(golden_payload, f, ensure_ascii=False, indent=2)

        if not self.args.no_lora:
            # 注意：这里用的是 LoraModel（不是 PeftModel），它**没有**
            # save_pretrained；直接 hasattr 会落到内层 AutoMoT 的
            # PreTrainedModel.save_pretrained，把 12GB 全模型存下来。
            # 必须显式只导出 LoRA 增量（几十 MB），供增量轮次加载。
            from peft.utils import get_peft_model_state_dict
            from safetensors.torch import save_file

            adapter_state = get_peft_model_state_dict(self.model)
            save_file(
                {k: v.contiguous() for k, v in adapter_state.items()},
                os.path.join(out_dir, "adapter_model.safetensors"),
            )
            config = getattr(self.model, "peft_config", {}).get("default")
            if config is not None:
                config.save_pretrained(out_dir)
            if bev_state:
                save_file(bev_state, os.path.join(out_dir, "bev_adapter.safetensors"))
            if head_state:
                save_file(head_state, os.path.join(out_dir, "head_params.safetensors"))
            print(f"[ivfc_sft] 已保存 LoRA adapter: {len(adapter_state)} 个张量"
                  f"（BEV adapter {'已导出' if bev_state else '未导出'}，"
                  f"heads {'已导出' if head_state else '未导出'}）-> {out_dir}",
                  flush=True)
            if head_state:
                print(f"[ivfc_sft] 已保存 head_params.safetensors: "
                      f"{len(head_state)} 个张量 -> {out_dir}", flush=True)
            return
        import torch

        trainable = {
            name: p.detach().cpu()
            for name, p in self.model.named_parameters()
            if getattr(p, "requires_grad", False)
        }
        torch.save(trainable, os.path.join(out_dir, "trainable_params.pt"))
        if bev_state:
            from safetensors.torch import save_file

            save_file(bev_state, os.path.join(out_dir, "bev_adapter.safetensors"))
        if head_state:
            from safetensors.torch import save_file

            save_file(head_state, os.path.join(out_dir, "head_params.safetensors"))


def build_model_inputs(batch: Mapping[str, Any], model: Any = None,
                       **kwargs: Any) -> Dict[str, Any]:
    """把 collate 后的 batch 转成模型 forward 的关键字参数（适配层接缝）。

    * ``model=None`` 或老 mock 模型（forward 收 ``input_ids``）：返回原有字段，
      行为与旧版完全一致（``input_ids / attention_mask / decision_id / traj_gt / bev_ref``）。
    * 真实 AutoMoT（forward 收 ``packed_text_ids/sequence_length/sample_lens``，
      包括 PEFT / DDP 包装）：委托 ``ivfc_model_adapter`` 构造完整 packed 输入，
      字段清单见该模块 docstring；默认 BEV 用全零张量占位（无 BEV 特征的文本+轨迹
      骨架），显式传 ``bev_real_forward=True`` 时改为读取 ``bev_ref`` 指向的 .pt 并
      经 ``ivfc_bev_adapter`` 编码成真实 ``bev_encoder_feature``。

    ``kwargs`` 原样转发给适配器，例如 ``backend="numpy"`` / ``device=...`` /
    ``bev_real_forward=True`` / ``bev_adapter=...`` / ``bev_loader=...`` 便于离线验证。
    """
    try:
        from ivfc_model_adapter import uses_automot_packed_forward, build_automot_model_inputs
    except ImportError:  # 以包形式导入时保证同目录模块可见
        here = os.path.dirname(os.path.abspath(__file__))
        if here not in sys.path:
            sys.path.insert(0, here)
        from ivfc_model_adapter import uses_automot_packed_forward, build_automot_model_inputs

    packed = uses_automot_packed_forward(model)
    if os.getenv('IVFC_SFT_DEBUG_ADAPTER'):
        chain = []
        current = model
        seen = set()
        while current is not None and id(current) not in seen and len(chain) < 6:
            seen.add(id(current))
            chain.append(type(current).__name__)
            current = getattr(current, 'base_model', None) or getattr(current, 'model', None)
        print('[ivfc_sft:adapter] packed=%s chain=%s' % (packed, chain), flush=True)
    if packed:
        return build_automot_model_inputs(batch, model, **kwargs)
    return {
        "input_ids": batch["input_ids"],
        "attention_mask": batch.get("attention_mask"),
        "decision_id": batch["decision_id"],
        "traj_gt": batch["traj_gt"],
        "bev_ref": batch.get("bev_ref"),
    }


def load_decision_vocab(path: str) -> Optional[Dict[str, int]]:
    if not path:
        return None
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)
    if not isinstance(data, dict):
        raise ValueError("--decision-vocab 必须是 JSON object")
    return {str(k): int(v) for k, v in data.items()}


def main(argv: Optional[Sequence[str]] = None) -> None:
    args = parse_args(argv)
    # 校验解析在 dry-run 之前完成：配置写错时 dry-run 也能发现，不进入模型加载。
    raw_class_weights = parse_class_weights(getattr(args, "class_weights", ""))
    decision_class_ids = parse_decision_class_ids(getattr(args, "decision_class_ids", ""))
    class_weight_substrings = parse_class_weight_substrings(
        getattr(args, "class_weight_substrings", "")
    )
    # 黄金验证集也提前解析：dry-run 就能发现坏配置；解析结果供划分与审计共用。
    golden_requested = parse_golden_val_cases(getattr(args, "golden_val_cases", ""))
    if int(getattr(args, "save_steps", 0)) < 0:
        raise ValueError("--save-steps 不能为负数")
    if int(getattr(args, "val_num_cases", 0) or 0) < 0:
        raise ValueError("--val-num-cases 不能为负数")
    if args.dry_run:
        print(json.dumps(vars(args), ensure_ascii=False, indent=2))
        return
    if not args.freeze_ue:
        raise ValueError(
            "阶段一 SFT 必须冻结 UE（Qwen 语言模型 + 视觉塔）；"
            "--no-freeze-ue 仅供离线诊断，不能用于训练。"
        )
    if not args.data_jsonl:
        raise ValueError("必须提供 --data-jsonl（或用 --dry-run 查看配置）")
    if not args.checkpoint:
        raise ValueError("必须提供 --checkpoint（或用 --dry-run 查看配置）")
    if args.ae_attention_lora_only and args.no_lora:
        raise ValueError("--ae-attention-lora-only 需要 LoRA，不能与 --no-lora 同时使用")

    random.seed(args.seed)
    model = build_model(args)
    model = attach_bev_adapter(model, args)
    # 官方 checkpoint 的 bev_encoder.* 才是 1ch 预训练 BEV；build_model 会把它
    # 当 unexpected 丢掉，必须在挂载 adapter 后显式装回。增量轮次若上一轮有
    # bev_adapter.safetensors，会在下面 load_bev_adapter_state() 中覆盖。
    # 只有首轮（没有 init_lora）才需要从官方 1ch checkpoint 搬 BEV；
    # 增量轮的 6ch adapter 与官方 1ch stem 形状不同，先装官方会直接
    # size mismatch，必须交给下面的 load_bev_adapter_state()。
    if not args.init_lora:
        load_official_bev_state(model, args.checkpoint)
    if args.init_heads:
        load_head_params_state(model, args.init_heads)
    groups = freeze_ue(model, freeze=args.freeze_ue,
                       train_ae=not (args.train_bev_only or args.freeze_ae),
                       train_bev=True)
    assert_ue_frozen(model)
    print("[ivfc_sft] 可训练参数分组:", {k: len(v) for k, v in groups.items()})

    if args.init_lora:
        if args.no_lora:
            raise ValueError("--init-lora 与 --no-lora 互斥：已有 LoRA 只能在 LoRA 模式继续训练")
        # 增量轮次：同一份冻结 base + 上一轮 LoRA，只有 LoRA 参数更新。
        freeze_all_base_params(model)
        model = load_lora_adapter(model, args.init_lora, is_trainable=True)
        print(f"[ivfc_sft] 已加载上一轮 LoRA: {args.init_lora}")
        load_bev_adapter_state(model, args.init_lora)
    elif not args.no_lora:
        model = wrap_action_expert_with_lora(
            model, rank=args.lora_rank, alpha=args.lora_alpha, dropout=args.lora_dropout,
            freeze_base=args.freeze_base, target_regex=args.lora_target_regex,
            attention_only=args.ae_attention_lora_only,
            target_modules=parse_lora_target_modules(args.lora_target_modules),
        )
    head_patterns = parse_name_patterns(getattr(args, "unfreeze_heads", ""))
    if head_patterns:
        matched_heads = unfreeze_named_params(model, head_patterns)
        head_numel = sum(
            int(p.numel()) for n, p in model.named_parameters()
            if getattr(p, "requires_grad", False)
            and _matches_name_pattern(_strip_peft_prefix(n), head_patterns)
        )
        print(f"[ivfc_sft] 解冻 heads: patterns={head_patterns} "
              f"tensors={len(matched_heads)} params={head_numel}", flush=True)
        if not matched_heads:
            raise RuntimeError(f"--unfreeze-heads 没有匹配到参数: {head_patterns}")
    assert_ue_frozen(model)
    if args.freeze_ae:
        # AE 原始权重（含各 head / projector）必须全冻结；只放行显式解冻的 heads。
        assert_ae_frozen(model, allow_patterns=head_patterns)
    if args.gradient_checkpointing:
        enable_gradient_checkpointing(model, True)
        print("[ivfc_sft] 梯度检查点: 已开启（use_reentrant=False）")
    print("[ivfc_sft] 分组参数量:", describe_trainable(model))

    tokenizer = getattr(model, "tokenizer", None)
    if tokenizer is None:  # 兜底：从 checkpoint 读取，与官方 AutoProcessor 一致
        from transformers import AutoProcessor
        tokenizer = AutoProcessor.from_pretrained(args.qwen3vl_path or args.checkpoint).tokenizer

    vocab = load_decision_vocab(args.decision_vocab)
    dataset = SFTJsonlDataset(
        args.data_jsonl, tokenizer=tokenizer, spec=SFTFieldSpec.from_args(args),
        max_length=args.max_length, traj_steps=args.traj_steps,
        vocab=vocab, gen_segment=args.decision_gen_segment,
    )
    if dataset.skipped:
        print(f"[ivfc_sft] 跳过 {len(dataset.skipped)} 行：{dataset.skipped[:3]}")
    if len(dataset) == 0:
        raise RuntimeError("SFT 数据集中没有有效样本")

    # 类别权重必须在拿到真 tokenizer **和数据里真实 decision 文本**后解析：
    # r6 的 brake=刹车 在英文 decision_token 上映射落空，r7 默认可用子串模式修正。
    # 不传权重时两条路径都不执行，行为与旧版完全一致。
    args.resolved_class_weights = None
    if raw_class_weights:
        vocab_size = infer_class_weights_vocab_size(
            model, getattr(args, "class_weights_vocab_size", DEFAULT_CLASS_WEIGHTS_VOCAB_SIZE)
        )
        if getattr(args, "class_weights_by_substring", False):
            decision_texts = collect_decision_texts(args.data_jsonl, args.decision_field)
            args.resolved_class_weights = resolve_class_weights_by_substring(
                raw_class_weights, decision_texts, tokenizer=tokenizer, vocab=vocab,
                vocab_size=vocab_size, substrings=class_weight_substrings,
                decision_class_ids=decision_class_ids,
            )
        else:
            args.resolved_class_weights = resolve_class_weights(
                raw_class_weights, tokenizer=tokenizer,
                decision_class_ids=decision_class_ids, vocab_size=vocab_size,
            )
            if decision_class_ids:
                # 旧映射的静默失效审计：只打印警告，不擅自改用户配置。
                texts = collect_decision_texts(args.data_jsonl, args.decision_field)
                for warning in audit_class_weight_mapping(
                        decision_class_ids, texts, class_weight_substrings):
                    print(f"[ivfc_sft] 警告: {warning}", flush=True)

    # 按 case 留出验证集：默认三个开关都关，训练/验证划分与原版一致。
    train_dataset, val_dataset, split_info = split_dataset_by_case(
        dataset,
        val_cases=getattr(args, "val_cases", ""),
        val_num_cases=int(getattr(args, "val_num_cases", 0) or 0),
        seed=args.seed,
        case_field=getattr(args, "val_field", "case_id"),
        golden_val_cases=golden_requested,
    )
    if split_info["missing_cases"] and not split_info["golden"]:
        print(f"[ivfc_sft] 警告：--val-cases 中找不到这些 case_id，已忽略: "
              f"{split_info['missing_cases']}", flush=True)
    # 审计信息落到 args -> sft_args.json / golden_val.json，并供 epoch 末日志打标记。
    args.golden_val_active = bool(split_info["golden"])
    args.golden_val_requested = list(golden_requested)
    args.golden_val_used = (list(split_info["val_cases"])
                            if split_info["golden"] else [])
    args.golden_val_missing = (list(split_info["missing_cases"])
                               if split_info["golden"] else [])
    if val_dataset is not None:
        if not split_info["golden"]:
            print(f"[ivfc_sft] 按 case 划分验证集: cases={split_info['val_cases']} "
                  f"train_rows={split_info['train_rows']} val_rows={split_info['val_rows']}",
                  flush=True)
        if len(train_dataset) == 0:
            raise RuntimeError("验证集划分后训练集为空，请检查 --val-cases / --val-num-cases / "
                               "--golden-val-cases")

    SFTTrainer(model, train_dataset, args, val_dataset=val_dataset).train()


if __name__ == "__main__":
    main()
