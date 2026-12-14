"""CPU smoke: CORL EDAC loss/ensemble on random transitions.

EDAC: An et al., "Uncertainty-Based Offline Reinforcement Learning with
Diversified Q-Ensemble", NeurIPS 2021, arXiv:2110.01548.

CORL's edac.py imports d4rl/pyrallis/wandb; we stub those and load the file
directly, then run 100 updates on random tensors to verify the diversified
Q-ensemble, uncertainty penalty, actor/alpha losses and predict path.
This is a loss/code smoke, not offline training or a performance result.
"""
from __future__ import annotations

import importlib.util
import sys
import types
from pathlib import Path

import numpy as np
import torch

HERE = Path(__file__).resolve().parent
EDAC_PATH = HERE.parents[2] / "repos" / "rl_algorithms" / "corl" / "algorithms" / "offline" / "edac.py"


def stub_missing_modules():
    for name in ["d4rl"]:
        if name not in sys.modules:
            sys.modules[name] = types.ModuleType(name)
    if "gym" not in sys.modules:
        m = types.ModuleType("gym")
        m.Env = object
        m.wrappers = types.SimpleNamespace(
            TransformObservation=object, TransformReward=object)
        sys.modules["gym"] = m
    if "pyrallis" not in sys.modules:
        m = types.ModuleType("pyrallis")
        m.wrap = lambda: (lambda fn: fn)
        sys.modules["pyrallis"] = m
    if "wandb" not in sys.modules:
        m = types.ModuleType("wandb")
        m.init = lambda *a, **k: None
        m.run = None
        sys.modules["wandb"] = m


def load_edac():
    spec = importlib.util.spec_from_file_location("corl_edac", EDAC_PATH)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def main():
    stub_missing_modules()
    edac_mod = load_edac()
    torch.manual_seed(0)
    np.random.seed(0)

    state_dim, action_dim, hidden = 10, 3, 64
    num_critics = 5
    actor = edac_mod.Actor(state_dim, action_dim, hidden, max_action=1.0)
    critic = edac_mod.VectorizedCritic(state_dim, action_dim, hidden, num_critics)
    actor_opt = torch.optim.Adam(actor.parameters(), lr=3e-4)
    critic_opt = torch.optim.Adam(critic.parameters(), lr=3e-4)
    edac = edac_mod.EDAC(
        actor, actor_opt, critic, critic_opt,
        gamma=0.99, tau=0.005, eta=1.0, alpha_learning_rate=3e-4, device="cpu",
    )

    batch = [
        torch.randn(256, state_dim),
        torch.rand(256, action_dim) * 2 - 1,
        torch.randn(256, 1),
        torch.randn(256, state_dim),
        torch.zeros(256, 1),
    ]
    info = {}
    for _ in range(100):
        info = edac.update(batch)

    finite = all(np.isfinite(v) for v in info.values())
    obs = np.random.randn(state_dim).astype(np.float32)
    action = actor.act(obs, "cpu")
    print(
        f"EDAC_SMOKE_RESULT updates=100 finite={finite} "
        f"critic_loss={info['critic_loss']:.4f} actor_loss={info['actor_loss']:.4f} "
        f"alpha_loss={info['alpha_loss']:.4f} alpha={info['alpha']:.4f} "
        f"q_policy_std={info['q_policy_std']:.4f} q_random_std={info['q_random_std']:.4f} "
        f"action_shape={tuple(action.shape)} action_finite={np.isfinite(action).all()}",
        flush=True,
    )


if __name__ == "__main__":
    main()
