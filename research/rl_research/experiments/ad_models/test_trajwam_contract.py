#!/usr/bin/env python3
"""CPU-only TrajWAM paper/code/license/contract check.

Reads local snapshot of FangWD520/TrajWAM commit 33f163cd + old B2D route XML.
No model import, no weights, no GPU/CARLA.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/trajwam")
B2D_REF = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/bench2drive_004")


def main() -> None:
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()
    readme = (REPO / "README.md").read_text()
    license_text = (REPO / "LICENSE").read_text()
    qwen_license = (REPO / "licenses/QWEN_RESEARCH_LICENSE.txt").read_text()
    dino_license = (REPO / "licenses/DINOV3_LICENSE.md").read_text()
    model_card = (REPO / "docs/MODEL_CARD.md").read_text()
    model_download = (REPO / "docs/MODEL_DOWNLOAD.md").read_text()
    repro = (REPO / "docs/REPRODUCIBILITY.md").read_text()
    requirements = (REPO / "requirements.txt").read_text()
    agent = (REPO / "bench2drive/team_code/qwen_b2d_agent.py").read_text()
    native = (REPO / "src/wam/native_loading.py").read_text()
    patch = (REPO / "src/wam/install_runtime_patch.py").read_text()
    wam = (REPO / "src/wam/wam_modules.py").read_text()
    sha_doc = (REPO / "docs/WEIGHT_SHARDS_SHA256SUMS").read_text().strip().splitlines()

    assert d["model"] == "TrajWAM" and d["arxiv"] == "2611.24192"
    assert "v1 (2026-11-18" in d["version"]
    assert "Trajectory-Conditioned World Action Modeling" in d["title"]
    assert "Trajectory-Conditioned Future Learning" in d["arxiv_metadata_title"]
    assert "arXiv metadata" in d["title_note"]
    assert "arXiv preprint" in d["venue"]
    assert len(d["authors"]) == 4 and d["authors"][0] == "Xuerui Fang"
    assert any("Xinjiang Agricultural" in a for a in d["affiliations"])
    assert any("Jiangnan" in a for a in d["affiliations"])
    assert d["license"]["paper"] == "arXiv nonexclusive-distrib 1.0"
    assert d["license"]["code"] == "Apache-2.0 (root LICENSE)"
    assert license_text.lstrip().startswith("Apache License")
    assert "Qwen RESEARCH LICENSE AGREEMENT" in qwen_license
    assert "DINOv3" in dino_license or "DINO" in dino_license.upper()
    assert "Qwen Research" in model_card and "DINOv3 License" in model_card

    assert audit["github_license"] == "Apache-2.0"
    assert audit["commit"].startswith("33f163cd")
    assert d["code"]["commit"].startswith("33f163cd")
    assert audit["repo_size_kb"] == 7481 and audit["stargazers"] == 2
    assert "evaluation runtime" in d["code"]["scope"] or "closed-loop evaluation runtime" in d["code"]["scope"]
    assert "training and auxiliary prediction entry points" in source

    # Weights.
    w = d["weights"]
    assert w["available"] is True and w["downloaded"] is False and w["separate_from_git"] is True
    assert w["host"] == "Baidu Netdisk" and w["file"] == "TrajWAM-v1.0.0.zip"
    assert "pan.baidu.com/s/10GRbfS7DTxYw7yINi5rpQw" in model_download and "1234" in model_download
    assert w["parameters"] == 4085644803 and w["base_planner_parameters"] == 4063126528
    assert w["param_increase"] == 22520000 and w["payload_gb"] == 8.8
    assert w["base_payload_gb"] == 8.755 and w["payload_increase_mb"] == 45.04
    assert "Qwen Research License" in model_card and "DINOv3 License" in model_card
    assert len(sha_doc) == 2 and all(len(line.split()[0]) == 64 for line in sha_doc)
    assert "model-00001-of-00002.safetensors" in sha_doc[0]
    assert "model-00002-of-00002.safetensors" in sha_doc[1]
    assert not list(REPO.rglob("*.safetensors"))

    # Architecture/modules/loading.
    assert "wam_enabled" in native and "Qwen2_5_VLForConditionalGeneration" in native
    assert 'attn_implementation="sdpa"' in native and "local_files_only=True" in native
    assert "missing_keys" in native and "unexpected_keys" in native
    assert '{"cuda:0"}' in native and "Insufficient GPU memory" in native
    assert "EXPECTED_TRANSFORMERS_VERSION = \"4.56.0\"" in patch
    assert "modeling_qwen2_5_vl.py" in patch and "dinov3_vit" in patch
    assert "class ActionEncoder" in wam and "num_waypoints: int = 4" in wam
    assert "hidden_size: int = 2048" in wam and "waypoint_scale: float = 10.0" in wam
    assert "class FiLM" in wam
    assert "native waypoint generation bypasses" in model_card.lower() or "bypasses the auxiliary" in model_card

    # Environment/docs.
    assert "torch==2.7.1" in requirements and "transformers==4.56.0" in requirements
    assert "torch==2.7.1" in repro and "4.56.0" in repro
    assert "CARLA 0.9.16" in repro and "FlashAttention is not required" in repro
    assert "SDPA" in repro
    assert "bench2drive220.xml" in repro and "220" in repro
    assert "91.53" in readme and "75.45%" in readme
    assert "TrajWAM" in readme and "Qwen2.5-VL-3B" in readme

    # Agent sensor/input contract.
    assert "'id': 'CAM_FRONT'" in agent and "'id': 'CAM_FRONT_LEFT'" in agent
    assert "'id': 'CAM_FRONT_RIGHT'" in agent and "'id': 'CAM_BACK'" in agent
    assert "'id': 'CAM_BACK_LEFT'" in agent and "'id': 'CAM_BACK_RIGHT'" in agent
    assert "'id': 'CAM_BEV'" in agent and "'id': 'IMU'" in agent and "'id': 'GPS'" in agent
    assert "'id': 'SPEED'" in agent
    assert "'width': 1600, 'height': 900, 'fov': 70" in agent
    assert "'width': 1600, 'height': 900, 'fov': 110" in agent
    assert "'x': 0.80, 'y': 0.0, 'z': 1.60" in agent
    assert "'x': 0.27, 'y': -0.55, 'z': 1.60" in agent
    assert "'x': 0.27, 'y': 0.55, 'z': 1.60" in agent
    assert "'x': -2.0, 'y': 0.0, 'z': 1.60" in agent
    assert "'x': -0.32, 'y': -0.55, 'z': 1.60" in agent
    assert "'x': -0.32, 'y': 0.55, 'z': 1.60" in agent
    assert "CAM_FRONT historical images: 2.0s ago" in agent
    assert "1.5s ago <image> 1.0s ago <image> 0.5s ago <image>" in agent
    assert "current frame six-view images" in agent
    assert "plan waypoints (0.5s intervals) for the next 2 seconds" in agent
    assert '"resized_height":364, "resized_width":644' in agent
    assert "hisblack.jpg" in agent
    assert "assert len(images) == 10" in agent
    assert "self.lidar2img" in agent and "self.lidar2cam" in agent and "self.lidar2ego" in agent
    assert "self.manager.ego_vehicles[0]" in agent
    assert "cv2.imwrite(img_path, img, [cv2.IMWRITE_JPEG_QUALITY, 20])" in agent
    assert "IS_BENCH2DRIVE" in agent and "SAVE_PATH" in agent
    assert "output_text.split('future waypoints: ')[1].split('. </answer>')[0]" in agent
    assert "future_trajs = [[float(matches[i+1]), float(matches[i])]" in agent
    assert "max_new_tokens=15000" in agent
    assert "control.steer = np.clip(float(steer_traj), -1, 1)" in agent
    assert "control.throttle = np.clip(float(throttle_traj), 0, 0.75)" in agent
    assert "control.brake = np.clip(float(brake_traj), 0, 1)" in agent

    # Route XML: old 220, not 0.0.4 val.
    xml = (REPO / "bench2drive/leaderboard/data/bench2drive220.xml").read_text()
    tw_ids = set(re.findall(r'<route[^>]*\bid="([^"]+)"', xml))
    assert len(tw_ids) == 220
    if (B2D_REF / "bench2drive220.xml").exists() and (B2D_REF / "bench2drive_0.0.4_val.xml").exists():
        old = set(re.findall(r'<route[^>]*\bid="([^"]+)"', (B2D_REF / "bench2drive220.xml").read_text()))
        v004 = set(re.findall(r'<route[^>]*\bid="([^"]+)"', (B2D_REF / "bench2drive_0.0.4_val.xml").read_text()))
        assert len(old) == 220 and len(v004) == 220
        assert len(tw_ids & old) == 220 and len(tw_ids & v004) == 2
    assert "old 220" in d["results"]["bench2drive"]["split"] or "old 220" in d["compatibility"]["blockers"][3]

    # Metrics.
    r = d["results"]
    b = r["bench2drive"]
    assert b["ds"] == 91.53 and b["sr_pct"] == 75.45
    assert b["efficiency"] == 171.41 and b["smoothness"] == 15.27
    assert "166/220" in b["strict_success"]
    assert b["outcomes"] == {
        "completed_with_disqualifying_infraction": 24,
        "route_deviation": 12,
        "timeout": 12,
        "vehicle_blocked": 5,
        "agent_crash": 1,
    }
    ab = r["multi_ability_pct"]
    assert ab == {"merging": 75.0, "overtaking": 82.22, "emergency_brake": 65.0,
                  "give_way": 50.0, "traffic_sign": 77.37, "mean": 69.92}
    assert r["comparisons"]["DeepSight"] == {"ds": 86.23, "sr_pct": 71.36}
    assert r["comparisons"]["SparseDriveV2"] == {"ds": 89.15, "sr_pct": 70.0}
    assert r["comparisons"]["DynVLA"] == {"ds": 88.34, "sr_pct": 72.73}
    av = r["ablation_220"]
    assert av["planning_only_ft"] == {"ds": 86.22, "sr_pct": 71.36}
    assert av["unconditioned_future_ft"] == {"ds": 85.34, "sr_pct": 73.18}
    assert av["trajwam_wo_separation"] == {"ds": 89.34, "sr_pct": 74.55}
    assert av["trajwam_full"] == {"ds": 91.53, "sr_pct": 75.45}
    ts = r["two_seed_120_route"]
    assert ts["planning_only_ds_mean_sd"] == [82.90, 0.37]
    assert ts["full_correct_pairing_ds_mean_sd"] == [88.45, 0.34]
    assert ts["shuffled_pairing_ds_mean_sd"] == [84.20, 0.25]
    assert ts["gain_220_ds"] == 5.31 and ts["gain_220_sr_pct_points"] == 4.09
    rt = r["runtime_rtx5090_bf16"]
    assert rt["generation_s"] == 3.5086 and rt["file_to_waypoints_s"] == 3.7676
    assert rt["peak_allocated_gib"] == 8.2217 and rt["pid_ms"] == 0.1982
    assert rt["mean_output_tokens"] == 93.25

    c = d["compatibility"]
    assert c["s7_direct_dropin"] is False and c["fixed_rig_6v"] is False
    assert c["carla_b2d_old220"] is True and c["carla_b2d_004_val"] is False
    assert any("3.5s generation" in x for x in c["blockers"])
    assert any("Qwen Research License" in x for x in c["blockers"])
    assert any("old 220" in x for x in c["blockers"])
    assert "no work-zone/S5 eval" in c["s5_role"]
    assert "TrajWAM" in abstract and "91.53" in abstract and "75.45%" in abstract
    assert "Qwen2.5-VL-3B" in source and "old Bench2Drive 220" in source
    assert "No GPU/CARLA run" in d["notes"][-1]

    print("OK: TrajWAM paper/code/license/contract check (CPU only).")
    print("  arXiv 2611.24192v1 (PDF title World Action Modeling; arXiv metadata Future Learning); code Apache-2.0 commit 33f163cd")
    print("  eval-only release; weights Baidu (not downloaded) Qwen Research + DINOv3 licenses; 4.086B / 8.8GB BF16")
    print("  Qwen2.5-VL-3B + trajectory-conditioned DINOv3-aligned BEV aux; native inference bypasses aux branch")
    print("  6 cams 1600x900 FOV70/110 + CAM_BEV + IMU/GPS/SPEED; 4 hist CAM_FRONT + 6V; 4x2 waypoints @0.5s 2s")
    print("  B2D old 220 (220/220 old IDs, 2/220 overlap 0.0.4) DS 91.53/SR 75.45%; RTX5090 3.51s/8.22GiB; not S7 10Hz/6V")


if __name__ == "__main__":
    main()
