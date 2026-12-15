#!/usr/bin/env python3
"""CPU-only NegWAM paper/repo/safety-post-training contract check."""
from __future__ import annotations
import ast
import json
from pathlib import Path

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/negwam")
CODE = REPO / "code"


def main() -> None:
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()

    assert d["model"] == "NegWAM" and d["arxiv"] == "2611.08111"
    assert "v2" in d["version"] and "2026-12-12" in d["version"] and "v1 2026-11-05" in d["version"]
    assert "15 pages" in d["version"] and "11 figures" in d["version"] and "8 tables" in d["version"]
    assert "cs.RO" in d["version"] and "no venue" in d["venue"].lower()
    assert len(d["authors"]) == 7 and d["authors"][0] == "Zihao Zhang" and d["authors"][-1] == "Ziyuan Pu"
    assert any("Southeast University" in a for a in d["affiliations"])
    assert "CC BY 4.0" in d["license"]["paper"]
    assert "Apache License 2.0" in d["license"]["repo"]
    code = d["code"]
    assert code["available"] is True and code["repo"] == "https://github.com/Zizizi-hao/NegWAM"
    assert code["commit"] == audit["commit"] == "7ef835ed078588a95326530b438a62522b695fb6"
    assert code["files"] == audit["repo_files"] == 205 and code["verified"] is True
    assert "Apache-2.0" in audit["repo_license"]
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    assert "36.3" in abstract and "90.3" in abstract and "40.4" in abstract and "93.3" in abstract
    assert "single front camera" in abstract and "no S5 work-zone" in abstract
    assert "does not change" in abstract and "未实测" in abstract
    assert "CC BY 4.0" in source and "Apache-2.0" in source and "2611.08111v2" in source
    assert "NumPy" in source and "single front camera" in source and "no S5 work-zone" in source

    mr = d["metrics_results"]
    nh = mr["navsim_v2_navhard_corrected_official_v2_2"]
    assert nh["NegWAM_EPDMS"] == 36.3 and nh["pretrained_DriveWAM"] == 33.8
    assert nh["BeyondDrive"] == 35.1 and nh["EponaV2"] == 36.1 and nh["SpanVLA_VLA_based"] == 40.1
    nt = mr["navsim_v2_navtest_corrected"]
    assert nt["NegWAM_EPDMS"] == 90.3 and nt["NegWAM_NC"] == 98.2 and nt["NegWAM_DAC"] == 98.4
    assert nt["Discrete_WAM"] == 90.4 and nt["DriveWAM"] == 89.2
    hg = mr["hugsim_zero_shot_table3"]
    assert hg["NegWAM_RC_overall"] == 45.1 and hg["NegWAM_HD_Score_overall"] == 30.6
    assert hg["DriveWAM_RC_overall"] == 43.6 and hg["DriveWAM_HD_Score_overall"] == 27.2
    assert hg["NegWAM_RC_E_M_H_X"] == "90.3/32.8/31.2/26.1"
    ab = mr["ablations_table4_navhard"]
    assert ab["pretrained_baseline"] == 33.8 and ab["standard_post_training_control"] == 34.3
    assert ab["plus_repulsive_anchors"] == 35.2 and ab["plus_rider_tokens_only"] == 34.8 and ab["plus_both"] == 36.3
    ec = mr["evaluation_correction"]
    assert "40.4" in ec["v1_originally_reported"] and "93.3" in ec["v1_originally_reported"]
    assert "36.3" in ec["v2_and_README_2026_11_23_corrected"] and "90.3" in ec["v2_and_README_2026_11_23_corrected"]
    assert "NumPy" in ec["cause"] and "1.26.4" in ec["cause"] and "1.23.4" in ec["cause"]
    eff = mr["inference_efficiency_table6"]
    assert "877.86ms" in eff["NegWAM"] and "871.35ms" in eff["DriveWAM"]
    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False
    assert comp["carla_eval"] is False and comp["work_zone"] is False and comp["code_available"] is True
    assert comp["safety_post_training"] is True and comp["navsim_single_front_camera"] is True
    assert "watchlist" in comp["s7_role"] and "no s5" in comp["s5_relation"].lower()
    assert "未实测" in d["notes"][-1]

    # Full repo snapshot static checks (no torch/GPU)
    all_files = [p for p in CODE.rglob("*") if p.is_file()]
    assert len(all_files) == 205, len(all_files)
    py_files = sorted(CODE.rglob("*.py"))
    assert len(py_files) == 135, len(py_files)
    for p in py_files:
        ast.parse(p.read_text())
    lic = (CODE / "LICENSE").read_text()
    assert "Apache License" in lic and "Version 2.0" in lic
    env = (CODE / "environment.yml").read_text()
    for pin in ["python=3.10", "torch==2.9.0+cu129", "torchvision==0.24.0+cu129",
                "nuplan-devkit==2.0.0", "pytorch-lightning==2.6.5", "transformers==4.55.2",
                "diffusers==0.36.0", "numpy==2.2.6"]:
        assert pin in env, pin
    readme = (CODE / "README.md").read_text()
    assert "flash-attn==2.8.3" in readme and "CUDA Toolkit 12.9" in readme
    assert "40.4 | 36.3" in readme and "93.3 | 90.3" in readme
    assert "Training code" in readme and "HUGSIM closed-loop" in readme
    cfg = (CODE / "navsim/agents/negwam/negwam_config.py").read_text()
    assert "height: int = 256" in cfg and "width: int = 448" in cfg
    assert "future_action_steps: int = 8" in cfg and "history_num_frames: int = 4" in cfg
    assert "enable_compat_head: bool = False" in cfg and "xxx/checkpoints/lingbot-va-base" in cfg
    agent = (CODE / "navsim/agents/negwam/negwam_agent.py").read_text()
    assert "time_horizon=4, interval_length=0.5" in agent and "SensorConfig.build_no_sensors()" in agent
    for sh in ["scripts/evaluation/navhard/run_negwam_navhard_evaluation_multi_gpu.sh",
               "scripts/evaluation/navtest/run_negwam_navtest_evaluation_multi_gpu.sh"]:
        t = (CODE / sh).read_text()
        assert "checkpoint_path=xxx/" in t and "GPUS_PER_NODE=8" in t and "NUM_NODES=3" in t
    for p in (CODE / "navsim/agents/negwam").rglob("*.py"):
        assert "import carla" not in p.read_text() and "from carla" not in p.read_text()
    assert "NegWAM code snapshot static check OK" in (REPO / "cpu_check_output.txt").read_text()
    assert len((REPO / "repo_tree.txt").read_text().splitlines()) == 205

    print("OK: NegWAM paper/repo/safety-post-training contract check (CPU only).")
    print("  arXiv 2611.08111v2 (v2 2026-12-12/v1 2026-11-05, 15 pages/11 figures/8 tables, cs.RO/cs.CV; CC BY 4.0; no venue; Southeast University et al.)")
    print("  repo Zizizi-hao/NegWAM commit 7ef835e (2026-11-23, 205 files, 135 Python AST-parsed, Apache-2.0); full code snapshot")
    print("  method near-expert failure negatives: repulsive anchors + scene-conditioned rider tokens; discarded at inference; 4xH100 22h+2h; model6241.81MB/peak14029.08MB; 877.86ms/1.14FPS")
    print("  I/O single front camera 256x448 +4 ego poses -> 8 waypoints@0.5s (4s); config/env python3.10/torch2.9.0+cu129/nuplan-devkit2.0.0/flash-attn2.8.3/CUDA12.9")
    print("  corrected NAVSIM v2.2 navhard EPDMS36.3 (DriveWAM33.8/BeyondDrive35.1/EponaV236.1; SpanVLA40.1 VLA) / navtest90.3; HUGSIM zero-shot RC45.1/HD30.6 vs DriveWAM43.6/27.2")
    print("  v1->v2 score correction navhard40.4->36.3/navtest93.3->90.3 due NumPy metric cache; README training/HUGSIM roadmap unchecked but partial scripts present")
    print("  single front camera 256x448 not CARLA/S7 fixed-rig6V+radar/LiDAR; HF weights/nuPlan/NAVSIM data not downloaded; no S5 work-zone; safety post-training watchlist; 未实测")


if __name__ == "__main__":
    main()
