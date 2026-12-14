"""CPU smoke: ReBRAC validation curve every 500 steps on r16-like synthetic data.

Follow-up to r16_rebrac_smoke (Round 72): 2k/5k endpoints hide the best checkpoint.
This script evaluates val action MSE every 500 steps for actor_beta .1/1.0.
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
BETAS = [float(s) for s in os.environ.get("BETAS", "0.1,1.0").split(",")]
N_STEPS = int(os.environ.get("N_STEPS", "5000"))
EPOCH = int(os.environ.get("EPOCH", "500"))


def make_callback(beta, seed, val_obs, val_acts):
    def callback(algo, epoch, total_step):
        pred = np.asarray(algo.predict(val_obs))
        mse = float(np.mean((pred - val_acts) ** 2))
        mae = float(np.mean(np.abs(pred - val_acts)))
        print(f"REBRAC_CURVE beta={beta} seed={seed} step={total_step} "
              f"val_mse={mse:.6f} val_mae={mae:.6f}", flush=True)
    return callback


def main():
    t0 = time.time()
    rows = make_rows()
    episodes = list(build_episodes(rows, max_gap=5))
    train_eps, val_eps, val_cases = split_by_case(episodes, val_cases=4, seed=0)
    train = stack(train_eps)
    val = stack(val_eps)
    dataset = make_dataset(*train)
    print(f"REBRAC_CURVE_SPLIT train_transitions={len(train[0])} "
          f"val_transitions={len(val[0])} val_cases={val_cases}", flush=True)

    for beta in BETAS:
        for seed in SEEDS:
            np.random.seed(seed)
            torch.manual_seed(seed)
            encoder = VectorEncoderFactory(
                hidden_units=[256, 256, 256], activation="relu",
                use_layer_norm=True,
            )
            algo = ReBRACConfig(
                batch_size=256, gamma=0.999,
                actor_learning_rate=1e-3, critic_learning_rate=1e-3,
                actor_beta=beta, critic_beta=0.01,
                update_actor_interval=2, n_critics=2,
                actor_encoder_factory=encoder,
                critic_encoder_factory=encoder,
            ).create(device="cpu:0")
            t1 = time.time()
            algo.fit(
                dataset, n_steps=N_STEPS, n_steps_per_epoch=EPOCH,
                show_progress=False, save_interval=10_000,
                epoch_callback=make_callback(beta, seed, val[0], val[1]),
            )
            _, train_mse, train_mae = metrics(algo, train[0], train[1])
            _, val_mse, val_mae = metrics(algo, val[0], val[1])
            print(f"REBRAC_CURVE_FINAL beta={beta} seed={seed} "
                  f"train_mse={train_mse:.6f} val_mse={val_mse:.6f} "
                  f"val_mae={val_mae:.6f} wall_s={time.time()-t1:.1f}",
                  flush=True)
    print(f"REBRAC_CURVE_ALL_DONE wall_s={time.time()-t0:.1f}", flush=True)


if __name__ == "__main__":
    main()
