#!/usr/bin/env python3
"""CPU-only PACR loss integration smoke for S7-style 6x2 trajectories.

Runs the released PACR loss (snapshot in repos/ad_models/pacr/src) on CPU:
- [..., P, 2] with P=4/6/30
- batched [2, 3, 6, 2] -> [2, 3]
- float32/float64
- backward gradients
- vehicle/road profiles
- invalid shape/dtype/dt errors

No GPU, CARLA, weights or training. Run with a Python that has torch, e.g.:
  CUDA_VISIBLE_DEVICES='' python test_pacr_cpu_smoke.py
"""
from __future__ import annotations

import os
import sys

os.environ["CUDA_VISIBLE_DEVICES"] = ""

import torch

ROOT = "/home/husky/IdeaProjects/ivfc2026/Open_Docker/rl_research"
SRC = f"{ROOT}/repos/ad_models/pacr/src"
sys.path.insert(0, SRC)

from pacr import pacr_loss  # noqa: E402


def make_straight(points: int, batch=1, time=1, dtype=torch.float32):
    xy = torch.zeros(batch, time, points, 2, dtype=dtype)
    xy[..., 0] = torch.arange(1, points + 1, dtype=dtype) * 2.5
    return xy


def make_turn(dtype=torch.float32):
    return torch.tensor(
        [[
            [2.5, 0.0],
            [5.0, 0.0],
            [7.5, 0.2],
            [10.0, 1.0],
            [12.5, 2.8],
            [15.0, 5.5],
        ]],
        dtype=dtype,
    )


def main() -> None:
    torch.set_num_threads(1)
    assert not any(p.is_cuda for p in (make_straight(6), make_turn()))
    print("torch", torch.__version__, "cuda_available", torch.cuda.is_available())
    print("device", "cpu")

    # 1) S7-style 6x2: feasible straight -> zero loss, finite gradient.
    straight = make_straight(6)[0]
    straight.requires_grad_(True)
    loss = pacr_loss(straight)
    assert loss.shape == (1,), loss.shape
    assert float(loss) == 0.0
    loss.mean().backward()
    assert torch.isfinite(straight.grad).all()
    assert float(straight.grad.abs().sum()) == 0.0
    print("P6 straight loss", float(loss))

    # 2) Aggressive turn -> positive loss and non-zero gradient.
    turn = make_turn()
    turn.requires_grad_(True)
    turn_loss = pacr_loss(turn, vehicle="van", road="snow")
    assert turn_loss.shape == (1,), turn_loss.shape
    assert torch.isfinite(turn_loss).all()
    assert float(turn_loss) > 0.1, float(turn_loss)
    turn_loss.mean().backward()
    assert torch.isfinite(turn.grad).all()
    assert float(turn.grad.abs().sum()) > 0.0
    print("P6 van/snow turn loss", float(turn_loss), "grad_abs_sum", float(turn.grad.abs().sum()))

    # 3) Same turn is feasible for passenger/dry in this sample.
    passenger_dry = make_turn()
    loss_pd = pacr_loss(passenger_dry, vehicle="passenger", road="dry")
    assert float(loss_pd) == 0.0
    assert float(turn_loss) > float(loss_pd)
    print("P6 passenger/dry turn loss", float(loss_pd))

    # 4) Batched/time [2,3,6,2] -> [2,3].
    batched = make_turn().unsqueeze(0).repeat(2, 3, 1, 1)
    batched.requires_grad_(True)
    b_loss = pacr_loss(batched, vehicle="van", road="snow")
    assert b_loss.shape == (2, 3), b_loss.shape
    assert torch.isfinite(b_loss).all()
    b_loss.mean().backward()
    assert torch.isfinite(batched.grad).all()
    print("batch/time shape", tuple(b_loss.shape), "mean", float(b_loss.mean()))

    # 5) P=4 / P=30 and float64.
    for points in (4, 6, 30):
        xy = make_straight(points)[0]
        out = pacr_loss(xy)
        assert out.shape == (1,), out.shape
        assert torch.isfinite(out).all()
        print(f"P{points} straight loss", float(out))
    turn64 = make_turn(torch.float64)
    out64 = pacr_loss(turn64, vehicle="van", road="snow")
    assert out64.dtype == torch.float64
    assert torch.isfinite(out64).all()
    print("float64 van/snow turn loss", float(out64))

    # 6) All benchmark vehicle/road profiles are accepted and finite.
    for vehicle in ("micro", "passenger", "performance", "van"):
        for road in ("dry", "wet", "snow"):
            out = pacr_loss(make_turn(), vehicle=vehicle, road=road)
            assert torch.isfinite(out).all(), (vehicle, road, out)
    print("vehicle/road grid ok: 4 vehicles x 3 roads")

    # 7) Invalid inputs are rejected.
    for bad, why in (
        (torch.zeros(1, 3, 2), "P<4"),
        (torch.zeros(1, 6, 3), "last dim != 2"),
        (torch.zeros(1, 6, 2, dtype=torch.int64), "int dtype"),
    ):
        try:
            pacr_loss(bad)
        except ValueError:
            pass
        else:
            raise AssertionError(f"accepted invalid input: {why}")
    try:
        pacr_loss(torch.zeros(1, 6, 2), dt=0)
    except ValueError:
        pass
    else:
        raise AssertionError("accepted dt=0")
    print("invalid input checks ok")

    print("OK: PACR CPU loss smoke (S7 6x2).")
    print("  P=4/6/30; batch [2,3,6,2] -> [2,3]; float32/float64")
    print("  feasible straight = 0; van/snow turn > 0; gradients finite")
    print("  no GPU/CARLA/weights")


if __name__ == "__main__":
    main()
