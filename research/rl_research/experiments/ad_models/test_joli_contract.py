#!/usr/bin/env python3
"""CPU-only JoLI paper/repo/license/contract check."""
from __future__ import annotations
import json
from pathlib import Path

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/joli")


def main() -> None:
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()
    readme = (REPO / "README.md").read_text()
    license_text = (REPO / "LICENSE").read_text()
    notice = (REPO / "NOTICE").read_text()
    repro = (REPO / "REPRODUCTION.md").read_text()
    generation = (REPO / "GENERATION.md").read_text()
    protocols = (REPO / "PROTOCOLS.md").read_text()
    ltx = (REPO / "configs/ltx.yaml").read_text()
    wan = (REPO / "configs/wan-low.yaml").read_text()
    reqs = (REPO / "requirements.txt").read_text()
    gen_py = (REPO / "recipes/generate.py").read_text()

    assert d["model"] == "JoLI" and d["arxiv"] == "2612.17126"
    assert "v2" in d["version"] and "30 pages" in d["version"]
    assert "no venue" in d["venue"].lower()
    assert len(d["authors"]) == 5 and d["authors"][0] == "Stéphane Eilles-Chan Way"
    assert "Valeo.ai" in d["affiliations"][0] and "LIGM" in d["affiliations"][2]
    assert "CC BY 4.0" in d["license"]["paper"] and "Apache-2.0" in d["license"]["repo"]
    assert "private" in d["license"]["weights"].lower() and "read-access" in d["license"]["weights"].lower()
    assert "360" in abstract and "FVD of 59" in abstract and "43%" in abstract
    assert audit["repo"] == "stephecw/JoLI"
    assert audit["commit"] == "55efd4078a425e089d10edb1ee9f4c6def6f1aaf"
    assert d["code"]["commit"] == audit["commit"] and audit["tree_files"] == 337
    assert "Apache License" in license_text and "Version 2.0" in license_text
    assert "LTX-Video-Trainer" in notice and "Wan2.1" in notice and "PRoPE" in notice and "UCPE" in notice
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    assert "stephecw/JoLI" in readme and "JoLI-LTX" in readme and "JoLI-Wan" in readme
    assert "currently private" in repro and "read access" in repro
    assert "57 poses at 12 Hz" in generation and "768" in generation and "cam calibration" in generation.lower() or "custom rig" in generation.lower()
    assert "57 frames" in protocols or "57-frame" in protocols
    assert not list(REPO.rglob("*.pt")) and not list(REPO.rglob("*.pth")) and not list(REPO.rglob("*.ckpt")) and not list(REPO.rglob("*.safetensors"))

    assert "training_mode: lora" in ltx and "dual_branch_rgb_lidar: true" in ltx
    assert "rank: 512" in ltx and "alpha: 512" in ltx and "lidar_loss_coeff: 0.5" in ltx
    assert "steps: 30000" in ltx and "raxel_dim: 128" in ltx and "modality_drop_mode: cross_attn_identity" in ltx
    assert "backbone: wan2.1_t2v_1.3b" in wan and "steps: 25000" in wan and "batch_size: 4" in wan
    assert "torch==2.6.0" in reqs and "diffusers==0.33.1" in reqs and "transformers==4.52.2" in reqs
    assert 'reader.fieldnames != ["x_m", "y_m", "yaw_deg"]' in gen_py
    assert "rows.shape != (57, 3)" in gen_py and "scale=768:448" in gen_py
    assert "Expected a rigid sensor-to-ego transform" in gen_py
    assert "Wan2.1-T2V-1.3B" in source and "4.36" in source and "19.39" in source

    m = d["metrics"]
    assert m["nuscenes_single_view_short_5img_25frames_fid_fvd"]["JoLI_LTX"] == [6.2, 69.9]
    assert m["nuscenes_single_view_short_5img_25frames_fid_fvd"]["JoLI_WAN"] == [3.8, 59.2]
    assert m["nuscenes_single_view_long_57frames_fid_fvd"]["JoLI_WAN"] == [6.2, 81.3]
    assert m["nuscenes_long_horizon_ade_m"]["JoLI_WAN"] == 0.98
    assert m["nuscenes_long_horizon_ade_m"]["JoLI_LTX"] == 1.07
    g = m["generation_a100_40gb_b1"]
    assert g["JoLI_LTX"]["time_s"] == 43.21 and g["JoLI_LTX"]["peak_gib"] == 19.39
    assert g["JoLI_LTX_lidar_off"]["time_s"] == 21.82 and g["JoLI_MV"]["time_s"] == 217.65
    assert g["JoLI_WAN"]["time_s"] == 202.25 and g["JoLI_WAN"]["peak_gib"] == 17.64
    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False
    assert comp["carla_b2d_code"] is False and comp["work_zone"] is False and comp["world_model_only"] is True
    assert "watchlist" in comp["s7_role"] and "no work-zone" in comp["s5_relation"].lower()
    assert "未实测" in d["notes"][-1]

    print("OK: JoLI paper/repo/license/contract check (CPU only).")
    print("  arXiv 2612.17126v2 (2026-12-14 update, 30 pages, CC BY 4.0, no venue; Valeo.ai/École Polytechnique/LIGM)")
    print("  repo stephecw/JoLI 55efd407 Apache-2.0 + NOTICE (LTX/Wan2.1 Apache, PRoPE/UCPE MIT), 337 files, no weights")
    print("  HF stephecw/JoLI weights currently private/read-access per REPRODUCTION; unverified/not downloaded")
    print("  dual-stream RGB+360 LiDAR world model on LTX-Video 2B / Wan2.1-T2V-1.3B; LoRA rank512; ray cross-attn + raxel AdaLN")
    print("  57 poses @12Hz / 768x448 / 57 frames; initial RGB + trajectory + caption; LiDAR optional at inference; no CARLA/B2D")
    print("  nuScenes JoLI-WAN FVD 59.2 short / 81.3 long, ADE 0.98m; JoLI-LTX 69.9/93.1, 1.07m; A100 43.2s LTX, 202.3s WAN; watchlist")


if __name__ == "__main__":
    main()
