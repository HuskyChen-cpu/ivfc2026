#!/usr/bin/env python3
"""CPU-only check of SafeDriveVLA action codebook / world-model anchors.

The released assets should align in time:
  * action codebook: 2048 x 3 (dx,dy,dtheta), hz=4.0 -> dt=0.25s;
  * VLA action horizon=10 -> 10 * 0.25 = 2.5s;
  * world-model action anchors: 6 x 5 x 3, rollout_steps=5, dt_wm=0.5
    -> 5 * 0.5 = 2.5s.

So the world model rolls 5 coarse steps over the same 2.5s horizon as the
10 fine action tokens. This test verifies shapes/meta and the time alignment.

No CARLA, no GPU, no weights.
"""
from __future__ import annotations

import pickle
from pathlib import Path

import numpy as np

REPO = Path("/home/husky/IdeaProjects/ivfc2026/Open_Docker/rl_research/repos/ad_models/safedrive_vla")
CODEBOOK = REPO / "safedrive_vla/assets/action_codebook.pkl"
ANCHORS = REPO / "safedrive_vla/assets/action_anchors.npz"
EXP = REPO / "safedrive_vla/configs/experiment/safedrive_vla.yaml"
AGENT = REPO / "team_code/agent_safedrive.py"
TOKENIZER = REPO / "safedrive_vla/action_tokenizer.py"


def main() -> None:
    with CODEBOOK.open("rb") as f:
        book = pickle.load(f)
    codebook = np.asarray(book["codebook"])
    meta = book["meta"]
    anchors = np.load(ANCHORS)

    assert codebook.shape == (2048, 3), codebook.shape
    assert int(meta["num_tokens"]) == 2048
    assert abs(float(meta["hz"]) - 4.0) < 1e-9
    assert abs(float(meta["dt"]) - 0.25) < 1e-9
    assert meta["repr"] == "dxdydtheta"

    a = anchors["anchors"]
    assert a.shape == (6, 5, 3), a.shape
    assert int(anchors["rollout_steps"]) == 5
    assert abs(float(anchors["dt_wm"]) - 0.5) < 1e-9
    assert anchors["meta_names"].tolist() == [
        "follow_road", "go_straight_intersection", "turn_left",
        "turn_right", "lane_change_left", "lane_change_right",
    ]
    assert (anchors["counts"] > 0).all()

    exp = EXP.read_text()
    assert "horizon: 10" in exp
    assert "hz: 4.0" in exp
    assert "rollout_steps: 5" in exp

    vla_span = 10 * 0.25
    wm_span = 5 * 0.5
    assert abs(vla_span - wm_span) < 1e-9
    assert vla_span == 2.5

    # A zero-action rollout is 10x2; the zero codebook entry is not index 0.
    zero_idx = int(np.where(np.all(np.abs(codebook) < 1e-8, axis=1))[0][0])
    pos = np.zeros(2, dtype=np.float32)
    theta = 0.0
    out = []
    for _ in range(10):
        dx, dy, dtheta = codebook[zero_idx]
        c, s = np.cos(theta), np.sin(theta)
        pos = pos + np.array([c * dx - s * dy, s * dx + c * dy], dtype=np.float32)
        theta += float(dtheta)
        out.append([pos[0], pos[1]])
    out = np.asarray(out)
    assert out.shape == (10, 2)
    assert np.allclose(out, 0.0)

    # Padding bug check: agent pads missing actions with index 0, not zero_idx.
    agent_src = AGENT.read_text()
    assert "indices += [0] * (self.horizon - len(indices))" in agent_src
    assert "steer_points = path if path is not None else trajectory" in agent_src
    tokenizer_src = TOKENIZER.read_text()
    assert "if idx < 0 or idx >= self.num_tokens:" in tokenizer_src
    assert "idx = 0" in tokenizer_src
    pad_out = []
    pos = np.zeros(2, dtype=np.float32)
    theta = 0.0
    for _ in range(10):
        dx, dy, dtheta = codebook[0]  # padding uses 0
        c, s = np.cos(theta), np.sin(theta)
        pos = pos + np.array([c * dx - s * dy, s * dx + c * dy], dtype=np.float32)
        theta += float(dtheta)
        pad_out.append([pos[0], pos[1]])
    pad_out = np.asarray(pad_out)
    pad_end = float(np.linalg.norm(pad_out[-1]))
    pad_speed = float(np.linalg.norm(pad_out[1] - pad_out[3]) * 2.0)
    assert pad_end > 10.0, pad_end
    assert pad_speed > 7.0, pad_speed

    print("OK: SafeDriveVLA action assets (CPU only).")
    print("  codebook:", codebook.shape, "hz", meta["hz"], "dt", meta["dt"])
    print("  anchors:", a.shape, "rollout", int(anchors["rollout_steps"]),
          "dt_wm", float(anchors["dt_wm"]))
    print("  meta_names:", anchors["meta_names"].tolist())
    print("  VLA 10*0.25s = world-model 5*0.5s = 2.5s")
    print("  zero-action index:", zero_idx, "rollout:", out.shape,
          "all-zero", bool(np.allclose(out, 0.0)))
    print("  padding with index 0 -> endpoint", round(pad_end, 2),
          "m, speed target", round(pad_speed, 2), "m/s (NOT stop)")


if __name__ == "__main__":
    main()
