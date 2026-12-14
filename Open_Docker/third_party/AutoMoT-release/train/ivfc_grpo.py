"""IVFC 第二阶段闭环 GRPO 精调脚本骨架。

约定：
    UE = Understanding Encoder（理解编码器：BEV / ViT / 理解侧 LLM 通路），
         全程冻结，不参与梯度；不是仿真器进程。
    AE = Action Expert（动作专家 / 生成头），仅其 LoRA 参数可训练。
    无 Critic：优势由组内归一化得到 A_i = (R_i - mean(R)) / max(std(R), std_floor)。

本文件刻意不加载模型、不连接 CARLA、不做真实训练；`main()` 只做离线
dry-run 演示（合成 rollout + 假 logprobs），真实接入清单见
`docs/IVFC_GRPO.md`。torch / peft 均为惰性导入，因此纯 CPU 环境也能
py_compile 与跑单测。
"""

from __future__ import annotations

import argparse
import json
import math
import random
from dataclasses import dataclass, field
from typing import Any, Protocol, Sequence

try:  # 支持 `python train/ivfc_grpo.py` 与 `import train.ivfc_grpo` 两种用法
    from .ivfc_rewards import RewardConfig, reward as reward_fn
except ImportError:  # pragma: no cover - 取决于导入方式
    from ivfc_rewards import RewardConfig, reward as reward_fn

try:
    from typing import runtime_checkable
except ImportError:  # pragma: no cover - Python < 3.8
    runtime_checkable = lambda cls: cls  # type: ignore


# ---------------------------------------------------------------------------
# 数据结构与 rollout 接口
# ---------------------------------------------------------------------------


@dataclass
class RolloutResult:
    """一条候选轨迹及其闭环反馈。"""

    trajectory: list[dict[str, Any]]
    reward: float
    events: dict[str, Any]
    done: bool
    seed: int | None = None


@dataclass
class RolloutRequest:
    """一次组采样的请求。真实接入时附 CARLA 场景 / route / 天气等元数据。"""

    scenario_id: str
    group_size: int = 4
    horizon: int = 40
    seed: int = 0
    metadata: dict[str, Any] = field(default_factory=dict)


@runtime_checkable
class RolloutEnv(Protocol):
    """rollout 环境接口：真实 CARLA 客户端需实现 `rollout`。

    `reset` / `step` 只是建议的子步骤；GRPO 侧只依赖 `rollout`。
    实现时应保证：UE（理解编码器）与 AE 在采样阶段均处于 eval + no_grad，
    每次 rollout 用独立 seed，并返回冻结的 AE 权重快照下生成的轨迹。
    """

    def reset(self, request: RolloutRequest, seed: int) -> None:
        raise NotImplementedError("接入 CARLA 时需实现 reset")

    def step(self, action: Any) -> tuple[Any, float, bool, dict[str, Any]]:
        raise NotImplementedError("接入 CARLA 时需实现 step")

    def rollout(self, request: RolloutRequest, seed: int) -> RolloutResult:
        raise NotImplementedError("接入 CARLA 时需实现 rollout")


class CARLARolloutEnv:
    """占位类：禁止在本骨架里连 CARLA；真实实现请继承 RolloutEnv。

    需要补齐：客户端连接、场景重置、BEV 前端输入组装、动作执行、事件上报
    （collision / red_light / arrival / progress）、超时与异常回收。
    """

    def __init__(self, *args: Any, **kwargs: Any) -> None:
        raise NotImplementedError(
            "CARLARolloutEnv 是占位符：真实接入见 docs/IVFC_GRPO.md 的接入清单"
        )


class MockRolloutEnv:
    """离线 mock：仅用于接口冒烟与单测，输出可复现的合成事件。"""

    def __init__(self, reward_config: RewardConfig | None = None) -> None:
        self.reward_config = reward_config or RewardConfig()

    def reset(self, request: RolloutRequest, seed: int) -> None:
        return None

    def step(self, action: Any) -> tuple[Any, float, bool, dict[str, Any]]:
        return None, 0.0, True, {}

    def rollout(self, request: RolloutRequest, seed: int) -> RolloutResult:
        rng = random.Random(seed)
        steps = min(max(request.horizon, 2), 64)
        actions = [(rng.uniform(-1.0, 1.0), rng.uniform(0.0, 1.0)) for _ in range(steps)]
        progress = rng.uniform(0.0, 1.0)

        outcome = seed % 5
        event_names = []
        if outcome == 0:
            event_names.append("collision")
        elif outcome == 1:
            event_names.append("red_light")
        elif outcome in (2, 3):
            event_names.append("arrival")

        events = {name: True for name in event_names}
        total = reward_fn(
            events,
            progress,
            prev_progress=0.0,
            actions=actions,
            config=self.reward_config,
        )
        trajectory = [{"t": t, "action": a} for t, a in enumerate(actions)]
        return RolloutResult(
            trajectory=trajectory,
            reward=total,
            events=events,
            done=True,
            seed=seed,
        )


def sample_group(env: RolloutEnv, request: RolloutRequest) -> list[RolloutResult]:
    """从同一场景并行/串行采样 4-8 条候选轨迹（仅调接口，不连仿真）。"""
    if not 4 <= request.group_size <= 8:
        raise ValueError(f"group_size 必须在 [4, 8]，收到 {request.group_size}")
    if request.horizon <= 0:
        raise ValueError(f"rollout_horizon 必须为正，收到 {request.horizon}")
    results = []
    for i in range(request.group_size):
        result = env.rollout(request, seed=request.seed + i)
        if not isinstance(result, RolloutResult):
            raise TypeError(f"env.rollout 必须返回 RolloutResult，收到 {type(result)!r}")
        results.append(result)
    return results


# ---------------------------------------------------------------------------
# GRPO 核心：组归一化优势 + 无 Critic policy gradient
# ---------------------------------------------------------------------------


def _clamp(x: float, lo: float, hi: float) -> float:
    return max(lo, min(hi, x))


def _mean(xs: Sequence[float]) -> float:
    return sum(xs) / len(xs)


def compute_group_advantages(
    rewards: Sequence[float],
    *,
    std_floor: float = 1e-4,
    clip: float | None = None,
) -> list[float]:
    """A_i = (R_i - mean(R)) / max(std(R), std_floor)，组内零均值。

    std 用总体方差（除以 N），std_floor 同时防止全相等奖励时除零。
    `clip` 可选，用于限制极端优势（例如 KL 爆炸时）。
    """
    if std_floor <= 0:
        raise ValueError("std_floor 必须为正")
    xs = [float(r) for r in rewards]
    if not xs:
        return []
    mean = _mean(xs)
    var = sum((x - mean) ** 2 for x in xs) / len(xs)
    std = max(math.sqrt(var), std_floor)
    advantages = [(x - mean) / std for x in xs]
    if clip is not None:
        if clip <= 0:
            raise ValueError("clip 必须为正")
        advantages = [_clamp(a, -clip, clip) for a in advantages]
    return advantages


def policy_entropy_proxy(token_logprobs: Sequence[float]) -> float:
    """策略熵的轻量代理：对 token 的 -log pi 取均值（surprisal）。

    真实熵需要对动作词表求和；这里只用于监控趋势——下降表示策略更确定，
    骤降应触发 KL / 熵正则检查。不参与训练目标。
    """
    xs = [float(x) for x in token_logprobs]
    return -_mean(xs) if xs else 0.0


@dataclass
class GRPOLossOutput:
    """loss 与诊断量；`loss` 可直接反向传播（torch 适配器版本）。"""

    loss: float
    advantages: list[float]
    metrics: dict[str, float]
    per_trajectory: list[float]


def grpo_policy_gradient_loss(
    logprobs: Sequence[float],
    advantages: Sequence[float],
    *,
    old_logprobs: Sequence[float] | None = None,
    ref_logprobs: Sequence[float] | None = None,
    loss_type: str = "ce",
    clip_ratio: float | None = None,
    kl_coeff: float = 0.0,
) -> GRPOLossOutput:
    """无 Critic 的 policy gradient，CE / L1 两种代理目标（数值接口）。

    CE（默认）：
        无 old_logprobs 时 L = -mean(A_i * log pi_i)（优势加权交叉熵）；
        有 old_logprobs 时 L = -mean(min(rho_i A_i, clip(rho_i) A_i))，
        rho_i = exp(log pi_i - log pi_old_i)，即 GRPO/PPO 的 clip 目标。

    L1：把 log 概率换成归一化概率 p_i = clamp(exp(log pi_i), 0, 1)，
        L = mean(|A_i| * (1 - sign(A_i) * p_i))；有 old_logprobs 时用
        rho_i 代替 p_i，同样可选 clip。正优势抬高 p，负优势压低 p。

    可选 KL 惩罚（ Schulman 无偏估计）：
        kl_i = exp(log pi_ref - log pi) - (log pi_ref - log pi) - 1
        L += kl_coeff * mean(kl_i)
    """
    if loss_type not in ("ce", "l1"):
        raise ValueError(f"loss_type 只能是 'ce' 或 'l1'，收到 {loss_type!r}")
    lp = [float(x) for x in logprobs]
    adv = [float(x) for x in advantages]
    if len(lp) != len(adv):
        raise ValueError("logprobs 与 advantages 长度必须一致")
    if not lp:
        raise ValueError("group 不能为空")
    if old_logprobs is not None and len(old_logprobs) != len(lp):
        raise ValueError("old_logprobs 与 logprobs 长度必须一致")
    if ref_logprobs is not None and len(ref_logprobs) != len(lp):
        raise ValueError("ref_logprobs 与 logprobs 长度必须一致")

    eps = clip_ratio if clip_ratio is not None else 0.2
    per_trajectory: list[float] = []
    ratios: list[float] = []

    for i, (logp, a) in enumerate(zip(lp, adv)):
        old = float(old_logprobs[i]) if old_logprobs is not None else None
        raw_ratio: float | None = None
        if old is None:
            p = _clamp(math.exp(_clamp(logp, -20.0, 20.0)), 0.0, 1.0)
        else:
            raw_ratio = math.exp(_clamp(logp - old, -20.0, 20.0))
            ratios.append(raw_ratio)
            p = (
                _clamp(raw_ratio, 1.0 - eps, 1.0 + eps)
                if clip_ratio is not None
                else raw_ratio
            )

        if loss_type == "ce":
            if old is None:
                term = -a * logp  # 优势加权交叉熵（无 old policy）
            elif clip_ratio is None:
                term = -raw_ratio * a
            else:
                # PPO/GRPO 的 pessimistic clipped surrogate
                term = -min(raw_ratio * a, p * a)
        else:
            sign = 1.0 if a >= 0 else -1.0
            p_term = _clamp(p, 0.0, 1.0 + eps) if old is not None else _clamp(p, 0.0, 1.0)
            term = abs(a) * (1.0 - sign * p_term)
        per_trajectory.append(term)

    loss = _mean(per_trajectory)
    kl_values: list[float] = []
    if ref_logprobs is not None and kl_coeff != 0.0:
        for logp, logref in zip(lp, ref_logprobs):
            delta = _clamp(float(logref) - logp, -20.0, 20.0)
            kl_values.append(math.exp(delta) - delta - 1.0)
        loss += kl_coeff * _mean(kl_values)

    clip_fraction = 0.0
    if ratios and clip_ratio is not None:
        clip_fraction = sum(1 for r in ratios if not (1 - eps <= r <= 1 + eps)) / len(ratios)

    metrics = {
        "loss": float(loss),
        "mean_advantage": float(_mean(adv)),
        "adv_std": float(math.sqrt(sum((a - _mean(adv)) ** 2 for a in adv) / len(adv))),
        "mean_kl": float(_mean(kl_values)) if kl_values else 0.0,
        "clip_fraction": float(clip_fraction),
        "entropy_proxy": policy_entropy_proxy(lp),
    }
    return GRPOLossOutput(
        loss=float(loss),
        advantages=adv,
        metrics=metrics,
        per_trajectory=per_trajectory,
    )


def grpo_loss(
    group_rewards: Sequence[float],
    logprobs: Sequence[float],
    **kwargs: Any,
) -> GRPOLossOutput:
    """便利入口：先组内归一化，再算 policy gradient。kwargs 同上。"""
    std_floor = float(kwargs.pop("std_floor", 1e-4))
    adv_clip = kwargs.pop("advantage_clip", None)
    advantages = compute_group_advantages(group_rewards, std_floor=std_floor, clip=adv_clip)
    return grpo_policy_gradient_loss(logprobs, advantages, **kwargs)


def grpo_loss_torch(
    group_rewards: Any,
    logprobs: Any,
    *,
    old_logprobs: Any = None,
    ref_logprobs: Any = None,
    std_floor: float = 1e-4,
    loss_type: str = "ce",
    clip_ratio: float = 0.2,
    kl_coeff: float = 0.0,
) -> Any:
    """与上面公式一致的可微版本，供真实训练循环调用（惰性 import torch）。"""
    import torch

    def as_tensor(x: Any) -> Any:
        if isinstance(x, torch.Tensor):
            return x
        if isinstance(x, (list, tuple)) and x and isinstance(x[0], torch.Tensor):
            return torch.stack([t.float() if not t.is_floating_point() else t for t in x])
        return torch.as_tensor(x, dtype=torch.float32)

    rewards = as_tensor(group_rewards).float().reshape(-1)
    advantages = (rewards - rewards.mean()) / rewards.std(unbiased=False).clamp_min(std_floor)
    logp = as_tensor(logprobs).reshape(-1)

    if loss_type == "ce":
        if old_logprobs is None:
            per = -advantages * logp
        else:
            old = as_tensor(old_logprobs).reshape(-1)
            ratio = torch.exp((logp - old).clamp(-20.0, 20.0))
            surr1 = ratio * advantages
            surr2 = ratio.clamp(1 - clip_ratio, 1 + clip_ratio) * advantages
            per = -torch.minimum(surr1, surr2)
    elif loss_type == "l1":
        p = torch.exp(logp.clamp(-20.0, 20.0)).clamp(0.0, 1.0)
        if old_logprobs is not None:
            old = as_tensor(old_logprobs).reshape(-1)
            p = torch.exp((logp - old).clamp(-20.0, 20.0)).clamp(0.0, 1 + clip_ratio)
        sign = torch.where(advantages >= 0, torch.ones_like(advantages), -torch.ones_like(advantages))
        per = advantages.abs() * (1.0 - sign * p)
    else:
        raise ValueError(f"loss_type 只能是 'ce' 或 'l1'，收到 {loss_type!r}")

    loss = per.mean()
    if ref_logprobs is not None and kl_coeff != 0.0:
        ref = as_tensor(ref_logprobs).reshape(-1)
        delta = (ref - logp).clamp(-20.0, 20.0)
        loss = loss + kl_coeff * (torch.exp(delta) - delta - 1.0).mean()
    return loss


# ---------------------------------------------------------------------------
# UE 冻结 / 仅 AE LoRA 可训练
# ---------------------------------------------------------------------------

DEFAULT_AE_PREFIXES = ("action_expert", "generation", "waypoints_head", "route_head")
DEFAULT_UE_PREFIXES = (
    "bev_encoder",
    "vision_model",
    "visual",
    "und",
    "reasoning_query",
)


def assert_only_ae_lora_trainable(
    model: Any,
    *,
    ue_prefixes: Sequence[str] = DEFAULT_UE_PREFIXES,
) -> list[str]:
    """校验没有 UE 参数进入梯度；返回可训练参数名。"""
    trainable = [name for name, p in model.named_parameters() if p.requires_grad]
    # UE 上即使挂了 LoRA 也算泄漏：target_modules 必须只覆盖 AE
    leaked = [
        name
        for name in trainable
        if any(prefix in name for prefix in ue_prefixes)
    ]
    if leaked:
        raise RuntimeError(f"UE 必须全程冻结，但检测到可训练 UE 参数: {leaked[:5]}")
    return trainable


def freeze_ue_and_attach_ae_lora(
    model: Any,
    *,
    lora_r: int = 8,
    lora_alpha: int = 16,
    lora_dropout: float = 0.05,
    target_modules: Sequence[str] | None = None,
    ue_prefixes: Sequence[str] = DEFAULT_UE_PREFIXES,
) -> tuple[Any, dict[str, Any]]:
    """冻结全部权重，然后只在 AE 上挂 LoRA（惰性 import torch / peft）。

    注意：BEV 前端不在此处修改；UE（理解编码器）保持 SFT 得到的权重。
    """
    import torch  # noqa: F401  确保 torch 可用
    from peft import LoraConfig, get_peft_model

    for param in model.parameters():
        param.requires_grad = False

    cfg = LoraConfig(
        r=lora_r,
        lora_alpha=lora_alpha,
        lora_dropout=lora_dropout,
        bias="none",
        task_type="CAUSAL_LM",
        target_modules=list(target_modules) if target_modules else None,
    )
    model = get_peft_model(model, cfg)
    trainable = assert_only_ae_lora_trainable(model, ue_prefixes=ue_prefixes)
    non_lora = [n for n in trainable if "lora" not in n.lower()]
    if non_lora:
        raise RuntimeError(f"仅 AE LoRA 可更新，但发现非 LoRA 可训练参数: {non_lora[:5]}")
    return model, {
        "trainable_params": trainable,
        "num_trainable": len(trainable),
        "ue_frozen": True,
        "critic": False,
    }


# ---------------------------------------------------------------------------
# CLI / 配置（dry-run 默认，绝不加载模型或连 CARLA）
# ---------------------------------------------------------------------------


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="IVFC GRPO 精调骨架（离线 dry-run）")
    parser.add_argument("--checkpoint", default="", help="SFT 产出的 AE checkpoint 路径")
    parser.add_argument("--output", default="./outputs/ivfc_grpo", help="输出目录")
    parser.add_argument("--config", default="", help="可选 YAML 配置，CLI 显式参数优先")
    parser.add_argument("--scenario-id", default="dryrun", help="CARLA 关键场景 id（dry-run 仅占位）")
    parser.add_argument("--group-size", type=int, default=4, help="组采样条数，4-8")
    parser.add_argument("--rollout-horizon", type=int, default=40, help="每条轨迹步数")
    parser.add_argument(
        "--sparse-reward",
        action=argparse.BooleanOptionalAction,
        default=True,
        help="稀疏奖励主导（--no-sparse-reward 关闭 shaping 截断）",
    )
    parser.add_argument("--shaping-weight", type=float, default=0.05, help="进度 shaping 权重")
    parser.add_argument("--shaping-cap", type=float, default=0.25, help="shaping 截断幅值")
    parser.add_argument("--smoothness-weight", type=float, default=0.01)
    parser.add_argument("--jerk-weight", type=float, default=0.01)
    parser.add_argument("--lora-r", type=int, default=8)
    parser.add_argument("--lora-alpha", type=int, default=16)
    parser.add_argument("--lora-dropout", type=float, default=0.05)
    parser.add_argument(
        "--lora-target-modules",
        default="q_proj,k_proj,v_proj,o_proj",
        help="逗号分隔；真实模块名需按 AE 结构确认",
    )
    parser.add_argument("--lr", type=float, default=1e-5)
    parser.add_argument("--std-floor", type=float, default=1e-4)
    parser.add_argument("--loss-type", choices=("ce", "l1"), default="ce")
    parser.add_argument("--clip-ratio", type=float, default=0.2)
    parser.add_argument("--kl-coeff", type=float, default=0.0)
    parser.add_argument("--max-steps", type=int, default=200)
    parser.add_argument("--log-every", type=int, default=10)
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--dry-run", action=argparse.BooleanOptionalAction, default=True)
    return parser


def parse_config(argv: Sequence[str] | None = None) -> dict[str, Any]:
    """YAML 提供默认值，显式 CLI 参数覆盖；返回合并后的配置。"""
    parser = build_parser()
    args = parser.parse_args(argv)
    cli = vars(args)

    config_path = cli.pop("config")
    cfg: dict[str, Any] = {}
    if config_path:
        try:
            import yaml
        except ImportError as exc:  # pragma: no cover - 取决于环境
            raise SystemExit("读取 --config 需要 PyYAML，请先安装或去掉该参数") from exc
        with open(config_path, "r", encoding="utf-8") as handle:
            loaded = yaml.safe_load(handle) or {}
        if not isinstance(loaded, dict):
            raise SystemExit("YAML 配置顶层必须是 mapping")
        cfg.update(loaded)

    defaults = vars(build_parser().parse_args([]))
    for key, value in cli.items():
        if value != defaults.get(key):
            cfg[key] = value
        elif key not in cfg:
            cfg[key] = value
    return cfg


def validate_config(cfg: dict[str, Any]) -> None:
    if not 4 <= int(cfg["group_size"]) <= 8:
        raise ValueError(f"group_size 必须在 [4, 8]，收到 {cfg['group_size']}")
    if int(cfg["rollout_horizon"]) <= 0:
        raise ValueError("rollout_horizon 必须为正")
    if float(cfg["lr"]) <= 0:
        raise ValueError("lr 必须为正")
    if float(cfg["std_floor"]) <= 0:
        raise ValueError("std_floor 必须为正")
    if float(cfg["shaping_weight"]) < 0 or float(cfg["shaping_cap"]) < 0:
        raise ValueError("shaping 权重/上限不能为负")
    if not cfg.get("dry_run", True):
        raise NotImplementedError(
            "真实训练未接入：需先实现 CARLARolloutEnv、加载 SFT checkpoint 并挂载 AE LoRA，"
            "详见 docs/IVFC_GRPO.md"
        )


def run_dry_run(cfg: dict[str, Any]) -> dict[str, Any]:
    """离线冒烟：合成 group rewards 与 mock logprobs，验证整条数值链路。"""
    random.seed(int(cfg["seed"]))
    reward_config = RewardConfig(
        shaping_weight=float(cfg["shaping_weight"]),
        shaping_cap=float(cfg["shaping_cap"]),
        smoothness_weight=float(cfg["smoothness_weight"]),
        jerk_weight=float(cfg["jerk_weight"]),
        sparse_reward=bool(cfg["sparse_reward"]),
    )
    env = MockRolloutEnv(reward_config)
    request = RolloutRequest(
        scenario_id=str(cfg["scenario_id"]),
        group_size=int(cfg["group_size"]),
        horizon=int(cfg["rollout_horizon"]),
        seed=int(cfg["seed"]),
    )
    results = sample_group(env, request)
    rewards = [r.reward for r in results]
    advantages = compute_group_advantages(rewards, std_floor=float(cfg["std_floor"]))

    # 假 logprobs：仅保证有限且与奖励单调相关，不代表真实策略输出。
    logprobs = [-1.0 + 0.2 * r for r in rewards]
    output = grpo_loss(
        rewards,
        logprobs,
        std_floor=float(cfg["std_floor"]),
        loss_type=str(cfg["loss_type"]),
        clip_ratio=float(cfg["clip_ratio"]),
        kl_coeff=float(cfg["kl_coeff"]),
    )
    return {
        "dry_run": True,
        "group_size": len(results),
        "rewards": rewards,
        "advantages": advantages,
        "reward_std": float(math.sqrt(sum((r - _mean(rewards)) ** 2 for r in rewards) / len(rewards))),
        "loss": output.loss,
        "metrics": output.metrics,
        "note": "未加载模型、未连接 CARLA、UE 冻结/仅 AE LoRA 的校验在真实入口执行",
    }


def main(argv: Sequence[str] | None = None) -> int:
    cfg = parse_config(argv)
    validate_config(cfg)
    report = run_dry_run(cfg)
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
