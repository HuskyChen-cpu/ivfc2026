"""CPU smoke: d3rlpy ReBRAC on synthetic r16-like case-level split.

Reuses the exact dataset/split from r16_offline_val_smoke (16 train / 4 val
cases, synthetic transitions). This is a pipeline/early-stopping smoke, NOT an
r16 benchmark and NOT a real-data claim.
"""
import os
import sys
import time
from pathlib import Path

import numpy as np
import torch
from d3rlpy.algos import ReBRACConfig
from d3rlpy.models.encoders import VectorEncoderFactory

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "r16_offline_val_smoke"))
sys.path.insert(0, str(HERE.parent / "r16_transitions"))
from run import make_rows, split_by_case, stack, make_dataset, metrics  # noqa: E402
from build_transitions import build_episodes  # noqa: E402

SEEDS = [int(s) for s in os.environ.get("SEEDS", "0,1").split(",")]
STEPS = [int(s) for s in os.environ.get("STEPS", "2000,5000").split(",")]
ACTOR_BETA = float(os.environ.get("ACTOR_BETA", "1.0"))


def main():
    t0 = time.time()
    rows = make_rows()
    episodes = list(build_episodes(rows, max_gap=5))
    train_eps, val_eps, val_cases = split_by_case(episodes, val_cases=4, seed=0)
    train = stack(train_eps)
    val = stack(val_eps)
    dataset = make_dataset(*train)
    print(f"REBRAC_SPLIT train_episodes={len(train_eps)} train_transitions={len(train[0])} "
          f"val_episodes={len(val_eps)} val_transitions={len(val[0])} "
          f"val_cases={val_cases} state_dim={train[0].shape[1]}", flush=True)

    for seed in SEEDS:
        for n_steps in STEPS:
            try:
                np.random.seed(seed)
                torch.manual_seed(seed)
                t1 = time.time()
                # ReBRAC paper: 3-layer + LayerNorm, gamma=.999, larger batch.
                encoder = VectorEncoderFactory(
                    hidden_units=[256, 256, 256], activation="relu",
                    use_layer_norm=True,
                )
                cfg = ReBRACConfig(
                    batch_size=256, gamma=0.999,
                    actor_learning_rate=1e-3, critic_learning_rate=1e-3,
                    actor_beta=ACTOR_BETA, critic_beta=0.01,
                    update_actor_interval=2, n_critics=2,
                    actor_encoder_factory=encoder,
                    critic_encoder_factory=encoder,
                )
                algo = cfg.create(device="cpu:0")
                history = algo.fit(
                    dataset, n_steps=n_steps,
                    n_steps_per_epoch=max(500, n_steps // 5),
                    show_progress=False, save_interval=10_000,
                )
                _, train_mse, train_mae = metrics(algo, train[0], train[1])
                pred_val, val_mse, val_mae = metrics(algo, val[0], val[1])
                finite = bool(np.isfinite(pred_val).all())
                hist_finite = all(np.isfinite(v) for _, ms in history for v in ms.values())
                print(f"REBRAC_RESULT seed={seed} n_steps={n_steps} "
                      f"actor_beta={ACTOR_BETA} "
                      f"train_mse={train_mse:.5f} train_mae={train_mae:.5f} "
                      f"val_mse={val_mse:.5f} val_mae={val_mae:.5f} "
                      f"pred_finite={finite} history_finite={hist_finite} "
                      f"wall_s={time.time()-t1:.1f}", flush=True)
            except Exception as exc:
                print(f"REBRAC_FAIL seed={seed} n_steps={n_steps} "
                      f"error={type(exc).__name__}: {exc}", flush=True)
    print(f"REBRAC_ALL_DONE wall_s={time.time()-t0:.1f}", flush=True)


if __name__ == "__main__":
    main()
