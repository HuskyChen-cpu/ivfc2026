#!/usr/bin/env python3
"""CPU-only check of SafeDriveVLA checkpoint dependencies and dtype paths.

The full `safedrive_vla` checkpoint needs three external pieces:
  * InternVL3-1B-HF (pinned revision, bf16),
  * V-JEPA2 ViT-L encoder (`ckpts/vjepa2/vitl.pt`),
  * latent world-model predictor (`world_model/latest.pt`).

`baseline_mode` drops the world model but keeps the mode token; `baseline`
drops both. The full training config points the predictor at `work_dirs/...`,
while the released-checkpoint docs point at `ckpts/safedrive-vla/...`; the
released `config.yaml` must be checked before a smoke run.

Also verifies the dtype path: the VLM is bf16, but the frozen world model is
forced back to fp32 before every forward. A missing `predictor_ckpt` is NOT a
hard error: `WorldModelDreamer` silently keeps a randomly initialized predictor
when the path is `None`.

No CARLA, no GPU, no weights downloaded.
"""
from __future__ import annotations

from pathlib import Path

import yaml

REPO = Path("/home/husky/IdeaProjects/ivfc2026/Open_Docker/rl_research/repos/ad_models/safedrive_vla")
AGENT = REPO / "team_code/agent_safedrive.py"
AGENT_CONFIG = REPO / "team_code/config.py"
DREAMING = REPO / "safedrive_vla/models/dreaming.py"
BACKBONE = REPO / "safedrive_vla/models/backbone.py"
INSTALL = REPO / "docs/install.md"
GETTING_STARTED = REPO / "docs/getting_started.md"
FULL_CFG = REPO / "safedrive_vla/configs/experiment/safedrive_vla.yaml"
MODE_CFG = REPO / "safedrive_vla/configs/experiment/baseline_mode.yaml"
BASE_CFG = REPO / "safedrive_vla/configs/experiment/baseline.yaml"


def load_cfg(path: Path) -> dict:
    return yaml.safe_load(path.read_text())


def main() -> None:
    full = load_cfg(FULL_CFG)
    mode = load_cfg(MODE_CFG)
    base = load_cfg(BASE_CFG)

    # Checkpoint matrix: full = mode + world model, baseline_mode = mode only,
    # baseline = neither. The model config defaults use_mode_token=True, so the
    # explicit false in baseline.yaml is the important one.
    assert full["model"]["use_mode_token"] is True
    assert mode["model"]["use_mode_token"] is True
    assert base["model"]["use_mode_token"] is False
    assert "world_model" in full["model"]
    assert "world_model" not in mode["model"]
    assert "world_model" not in base["model"]

    wm = full["model"]["world_model"]
    assert wm["encoder_ckpt"] == "ckpts/vjepa2/vitl.pt"
    assert wm["predictor_ckpt"] == "work_dirs/world_model/latest.pt"
    assert wm["action_input"] == "action_anchor"
    assert wm["action_anchor_path"] == "safedrive_vla/assets/action_anchors.npz"
    assert int(wm["rollout_steps"]) == 5
    assert int(wm.get("img_size", 256)) == 256

    assert int(full["model"]["action_token"]["num_tokens"]) == 2048
    assert int(full["model"]["action_token"]["horizon"]) == 10

    # The released docs and the training config intentionally use different
    # predictor paths. Do not silently reuse the training YAML for eval.
    install = INSTALL.read_text()
    getting = GETTING_STARTED.read_text()
    assert "ckpts/safedrive-vla/world_model/latest.pt" in getting
    assert "ckpts/vjepa2" in install and "vitl.pt" in install
    assert "baseline_mode" in install and "baseline" in install
    assert "safedrive_vla` also reads the world model" in getting
    assert wm["predictor_ckpt"] != "ckpts/safedrive-vla/world_model/latest.pt"

    agent = AGENT.read_text()
    agent_config = AGENT_CONFIG.read_text()
    dreaming = DREAMING.read_text()
    backbone = BACKBONE.read_text()

    # Relative checkpoint paths are resolved against the repository root.
    assert 'REPO_ROOT = Path(__file__).resolve().parents[1]' in agent
    assert "def _repo_path(path):" in agent
    assert 'for key in ("encoder_ckpt", "predictor_ckpt", "action_anchor_path"):' in agent
    assert "cfg.model.world_model[key] = _repo_path(cfg.model.world_model[key])" in agent

    # World model: missing predictor is not a hard failure.
    assert "if predictor_ckpt is not None:" in dreaming
    assert 'raise FileNotFoundError(f"World-model checkpoint not found: {predictor_ckpt}")' in dreaming
    assert "self.world_model.predictor.load_state_dict(state[\"predictor\"])" in dreaming

    # Dtype: VLM is bf16; the frozen world model is always returned to fp32.
    assert "torch.set_default_dtype(torch.bfloat16)" in agent
    assert "model.to(device).eval()" in agent
    assert "self.world_model.to(torch.float32)" in dreaming
    assert 'with torch.amp.autocast("cuda", enabled=False):' in dreaming
    assert "dtype=dtype" in backbone
    assert "torch.bfloat16" in backbone

    # Generation/timing budget and the 4 Hz world-model cadence.
    assert "self.max_new_tokens = 128" in agent_config
    assert "self.frame_subsample = int(round(self.config.carla_fps / float(cfg.model.action_token.hz)))" in agent
    assert "self.wm_frames = deque(maxlen=2)" in agent
    assert "self.wm_speeds = deque(maxlen=11)" in agent
    assert "dt = 1.0 / 4.0" in agent

    # A partial config (e.g. hand-written world_model without predictor_ckpt)
    # would keep random predictor weights; the full released config must set it.
    print("OK: SafeDriveVLA checkpoint dependencies (CPU only).")
    print("  full: mode token + world model (V-JEPA2 ViT-L + predictor)")
    print("  baseline_mode: mode token only; baseline: neither")
    print("  full predictor config:", wm["predictor_ckpt"])
    print("  released docs: ckpts/safedrive-vla/world_model/latest.pt (verify config.yaml)")
    print("  predictor_ckpt=None -> random predictor, no exception")
    print("  VLM bf16; frozen world model forced fp32; 128 new tokens; 4 Hz WM cadence")


if __name__ == "__main__":
    main()
