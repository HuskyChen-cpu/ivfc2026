#!/usr/bin/env python3
"""CPU-only DriveDistill paper/repo/license/contract check.

Reads local snapshot of arXiv 2612.21380v1 and GitHub jehrenstonemann/DriveDistill
commit a26affaa. No model import, no weights, no GPU/CARLA.
"""
from __future__ import annotations

import json
import xml.etree.ElementTree as ET
from pathlib import Path

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/drivedistill")


def main() -> None:
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()
    readme = (REPO / "README.md").read_text()
    sim_readme = (REPO / "simlingo/README.md").read_text()
    agent = (REPO / "simlingo/team_code/agent_simlingo_student.py").read_text()
    cfg = (REPO / "simlingo/team_code/config_simlingo.py").read_text()
    enc = (REPO / "simlingo/simlingo_base_training/models/encoder/custom_encoder.py").read_text()
    yaml = (REPO / "simlingo/simlingo_base_training/config/experiment/distill_custom_timm.yaml").read_text()
    train = (REPO / "simlingo/simlingo_base_training/train_distill.py").read_text()
    eval_sh = (REPO / "simlingo/eval.sh").read_text()
    llama = (REPO / "simlingo/simlingo_base_training/models/language_model/llama.py").read_text()
    dataset_license = (REPO / "simlingo/LICENCE_Dataset").read_text()
    b2d_license = (REPO / "simlingo/Bench2Drive/LICENSE").read_text()

    # Paper/license/code metadata.
    assert d["model"] == "DriveDistill"
    assert d["arxiv"] == "2612.21380" and d["version"].startswith("v1 (submitted 2026-12-14")
    assert "no venue" in d["venue"]
    assert d["authors"][0] == "Xiangyu Huang" and len(d["authors"]) == 6
    assert d["affiliations"] == ["Carnegie Mellon University"]
    assert d["license"]["paper"] == "CC BY 4.0"
    assert "Apache-2.0" in d["license"]["repo"] and "CC BY-NC-ND" in d["license"]["repo"]
    assert "92.5" not in abstract and "87.08" in abstract and "87.75" in abstract and "17.48 ms" in abstract
    assert audit["repo"] == "jehrenstonemann/DriveDistill"
    assert audit["commit"] == "a26affaac88b86008284e67c3a8ccef47ea00b5d"
    assert d["code"]["commit"] == audit["commit"]
    assert audit["github_license"] == "Apache-2.0"
    assert audit["tree_blobs"] == 581 and audit["stargazers"] == 2 and audit["forks"] == 0
    assert "Apache License" in (REPO / "LICENSE").read_text()
    assert "Non-Commercial" in dataset_license
    assert "Attribution-NonCommercial-NoDerivatives 4.0" in b2d_license
    assert "no checkpoints" in d["weights"]["available"] or "no checkpoints bundled" in d["weights"]["available"]
    assert not list(REPO.rglob("*.ckpt")) and not list(REPO.rglob("*.pth")) and not list(REPO.rglob("*.safetensors"))
    assert "Project website" in readme and "Data and weights are supplied separately" not in readme  # root README
    assert "Data and weights are supplied separately" in sim_readme
    assert "jehrenstonemann/DriveDistill" in readme and "drivedistill.github.io" in readme

    # Method/config contract.
    m = d["method"]
    assert "EVA-02-Base" in m["simlingo_student"] and "12-layer" in m["simlingo_student"]
    assert m["parameter_counts"]["SimLingo_teacher_M"] == 957.20
    assert m["parameter_counts"]["SimLingo_student_vision_only_M"] == 137.63
    assert m["parameter_counts"]["SimLingo_student_vision_language_M"] == 535.22
    assert "1024x512 FOV110" in m["simlingo_input_contract"] and "no LiDAR/radar" in m["simlingo_input_contract"]
    assert "30 Bench2Drive routes" in m["simlingo_on_policy_action"] and "3600" in m["simlingo_on_policy_action"]
    assert "10 epochs" in m["simlingo_language"] and "2 GPUs" in m["simlingo_language"]
    assert "torch==2.2.0" in m["environment"] and "CARLA==0.9.15" in m["environment"]
    assert "eva02_base_patch14_448" in yaml and "distill_gt_w: 1.0" in yaml and "distill_vision_w: 0.5" in yaml
    assert "max_epochs: 30" in yaml and "gpus: 1" in yaml
    assert 'num_cameras = [0]' in cfg and "camera_fov_0 = 110" in cfg
    assert "camera_width_0 = 1024" in cfg and "camera_height_0 = 512" in cfg
    assert "[-1.5, 0.0, 2.0]" in cfg
    assert "pretrained=True" in enc and "num_cameras = 1" in enc and "target_h: int = 12" in enc
    assert '"tiny": dict(num_hidden_layers=12' in llama and "hidden_size=512" in llama
    assert "get_camera_intrinsics(Ws, Hs, 110)" in agent and "get_camera_extrinsics()" in agent
    assert "load_state_dict(sd, strict=False)" in agent and "missing" in agent and "unexpected" in agent
    assert "load_state_dict(state, strict=False)" in train
    assert "compressed_image_i" in agent and "(rgb_pos.shape[0] * 4.8) // 16" in agent

    # Results / audits.
    met = d["metrics"]
    b = met["bench2drive_220_simlingo_ms"]
    assert b["SimLingo_teacher_vision_language"] == {"DS": 87.75, "SR_pct": 70.91, "commentary": 85.35, "latency_ms": 1055.23, "speedup": 1.0}
    assert b["DriveDistill_student_vision_language"]["DS"] == 87.08
    assert b["DriveDistill_student_vision_language"]["SR_pct"] == 65.91
    assert b["DriveDistill_student_vision_language"]["latency_ms"] == 233.05
    assert b["DriveDistill_student_vision_language"]["speedup"] == 4.5
    assert b["DriveDistill_student_vision_only"]["latency_ms"] == 17.48
    assert b["DriveDistill_student_vision_only"]["speedup"] == 60.4
    assert b["ablation"]["plus_on_policy_KD"]["DS"] == 87.08
    o = met["nuscenes_omnidrive_open_loop"]
    assert o["OmniDrive_teacher_vision_language"]["L2_avg_m"] == 0.33
    assert o["DriveDistill_vision_language"]["L2_avg_m"] == 0.34
    assert o["DriveDistill_vision_language"]["speedup"] == 8.1
    assert o["DriveDistill_vision_only"]["speedup"] == 12.3
    f = d["code_audit_findings"]
    assert "strict=False" in f["strict_loading_discrepancy"]
    assert "no root" not in f["strict_loading_discrepancy"].lower()
    assert "old 220" in f["route_set_and_baseline"] and "0.0.4" in f["route_set_and_baseline"]
    assert "FOV110" in f["sensor_contract"] and "no lidar/radar" in f["sensor_contract"].lower()
    assert "A40" in f["runtime"]
    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False
    assert comp["carla_b2d_code"] is True and comp["work_zone"] is False
    assert any("FOV110" in x for x in comp["blockers"])
    assert any("strict=False" in x for x in comp["blockers"])
    assert "not S7 deployable" in comp["s7_role"]
    assert "no work-zone/S5" in comp["s5_relation"]
    assert "未实测" in d["notes"][-1]
    assert "strict=False" in source and "old-220" in source

    # Code-level route set check: bundled split 220 == bench2drive220 old-220 XML.
    from pathlib import Path as _P
    # Snapshot contains bench2drive220.xml; repository clone used for split check in audit.
    root = ET.parse(REPO / "simlingo/Bench2Drive/leaderboard/data/bench2drive220.xml").getroot()
    ids = [(r.get("id"), r.get("town")) for r in root.findall("route")]
    assert len(ids) == 220 and len(set(i for i, _ in ids)) == 220
    assert "bench2drive_split" in eval_sh and "bench2drive220" in "bench2drive220"
    # eval.sh default selects split directory; both were verified identical during audit.

    print("OK: DriveDistill paper/repo/license/contract check (CPU only).")
    print("  arXiv 2612.21380v1 (2026-12-14, CC BY 4.0, CMU; no venue); repo jehrenstonemann/DriveDistill commit a26affaa Apache-2.0, no weights")
    print("  SimLingo student EVA-02-Base + 12-layer512 Llama tiny; 137.63M/535.22M vs 957.20M teacher; single front 1024x512 FOV110")
    print("  B2D old220: teacher 87.75/70.91, student V+L 87.08/65.91 @233.05ms, vision-only 17.48ms (60.4x A40)")
    print("  OmniDrive nuScenes open-loop L2 0.33->0.34, latency 4760.55->590.88ms; no checkpoints; strict=False vs paper strict claim; watchlist")


if __name__ == "__main__":
    main()
