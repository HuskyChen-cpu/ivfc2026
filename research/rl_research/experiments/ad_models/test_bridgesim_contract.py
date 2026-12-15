#!/usr/bin/env python3
"""CPU-only BridgeSim paper/repo/license/contract check.

Reads local snapshot of arXiv 2604.10856v1 and GitHub VAIL-UCLA/BridgeSim
commit d8495aff. No model import, no MetaDrive/GPU/CARLA, no weights.
"""
from __future__ import annotations

import json
from pathlib import Path

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/bridgesim")


def main() -> None:
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()
    readme = (REPO / "README.md").read_text()
    setup = (REPO / "setup.py").read_text()
    env_docs = (REPO / "docs/evaluation.md").read_text()
    tta_doc = (REPO / "docs/TTA_module.md").read_text()
    uni = (REPO / "bridgesim/evaluation/unified_evaluator.py").read_text()
    envm = (REPO / "bridgesim/evaluation/core/environment_manager.py").read_text()
    tta = (REPO / "bridgesim/evaluation/scorers/TTA_scorer.py").read_text()
    bev = (REPO / "bridgesim/evaluation/features/bev_calibrator.py").read_text()
    base_adapter = (REPO / "bridgesim/evaluation/models/base_adapter.py").read_text()
    base_eval = (REPO / "bridgesim/evaluation/core/base_evaluator.py").read_text()
    eval_readme = (REPO / "bridgesim/evaluation/README.md").read_text()
    mdsn = (REPO / "mdsn.yml").read_text()
    b2d = (REPO / "b2d.yml").read_text()

    # Paper/repo/license metadata.
    assert d["model"] == "BridgeSim"
    assert d["arxiv"] == "2604.10856" and d["version"].startswith("v1 (submitted 2026-04-12")
    assert "CoRL 2026" in d["venue"]
    assert len(d["authors"]) == 16 and d["authors"][0] == "Seth Z. Zhao"
    assert d["affiliations"] == ["UCLA", "UCSD", "Qualcomm"]
    assert d["license"]["paper"] == "CC BY-NC-SA 4.0"
    assert "null" in d["license"]["repo"] and "Apache-2.0" in d["license"]["repo"] and "MIT" in d["license"]["repo"]
    assert "87.77" not in abstract and "OL-CL gap" in abstract and "biased Q-value estimator" in abstract
    assert audit["repo"] == "VAIL-UCLA/BridgeSim"
    assert audit["commit"] == "d8495aff826080d4343d4d7b33e41cd6ce27f24f"
    assert d["code"]["commit"] == audit["commit"]
    assert audit["github_license"] is None and audit["stargazers"] == 58 and audit["forks"] == 2
    assert audit["tree_blobs"] == 2440 and audit["repo_size_kb"] == 69193
    assert audit["tree_blob_bytes"] == 107426646
    assert not (REPO / "LICENSE").exists() and not (REPO / "LICENSE.md").exists()
    assert "Apache License 2.0" in readme and "[Apache License 2.0](LICENSE)" in readme
    assert "License :: OSI Approved :: MIT License" in setup
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    assert "sethzhao506ucla/BridgeSim" in readme and "huggingface-cli download" in (REPO / "docs/qa.md").read_text()

    # Platform/environment contract.
    e = d["environment"]
    assert "MetaDrive" in e["platform"] and "NOT CARLA" in e["platform"]
    assert e["datasets_and_sizes"]["BridgeSim_NavHard"].startswith("421")
    assert "400" in e["datasets_and_sizes"]["BridgeSim_WOMD"]
    assert "143" in e["datasets_and_sizes"]["BridgeSim_nuScenes"]
    assert "no_traffic, log_replay, IDM only" in e["traffic_modes"]
    assert "ADV-BMT" in e["traffic_modes"]
    assert "1600x900" in e["sensor_contract"] and "900x900" in e["sensor_contract"]
    assert "no radar" in e["sensor_contract"] and "not CARLA or S7 fixed-rig" in e["sensor_contract"]
    assert "torch 2.7.1+cu118" in e["envs"]["mdsn"] and "torch 2.4.1+cu118" in e["envs"]["b2d"]
    assert "name: mdsn" in mdsn and "python=3.9" in mdsn and "torch==2.7.1+cu118" in mdsn
    assert "name: b2d" in b2d and "python=3.8" in b2d and "torch==2.4.1+cu118" in b2d

    # Code-level contract checks.
    assert 'choices=["no_traffic", "log_replay", "IDM"]' in uni
    assert 'NO_TRAFFIC = "no_traffic"' in envm and 'LOG_REPLAY = "log_replay"' in envm and 'IDM = "IDM"' in envm
    assert "adversarial" not in uni.split("--traffic-mode", 1)[1].split("parser.add_argument", 1)[0].lower()
    assert "RGBCamera, 900, 900" in envm
    assert "sensor.lens.setFov(cam_config['fov'])" in base_eval
    assert "cam_config['width']" not in base_eval and "cam_config['height']" not in base_eval
    assert "'CAM_FRONT':" in base_adapter and "'fov': 70, 'width': 1600, 'height': 900" in base_adapter
    assert "def get_camera_configs" in base_adapter and "CAM_THIRD_PERSON" in base_adapter
    assert "TTA_scorer" in (REPO / "bridgesim/evaluation/scorers/__init__.py").read_text()
    assert 'scorer_name == "tta"' in uni and "TTAScorer()" in uni
    assert "plan continuity" in tta.lower() and "agent extrapolation" in tta.lower()
    assert "self.gamma" in tta and "W_PROGRESS = 5.0" in tta
    assert "W_LANE_KEEPING = 2.0" in tta and "W_HISTORY_COMFORT = 2.0" in tta and "W_EXTENDED_COMFORT = 2.0" in tta
    assert "class TTAScorer" in tta and "truncated" not in tta.lower().split("class ttascorer", 1)[1]
    assert "flow matching" in bev.lower() and "BEVCalibrator" in bev and "FlowMatchingLit" in bev
    assert "enable-bev-calibrator" in uni and "enable_temporal_consistency" in uni
    assert "not implemented yet" in eval_readme
    assert "Placeholder for TTA module implementation" in tta_doc and len(tta_doc.encode()) < 200
    assert "- [ ] Implementation of TTA module" in readme
    assert "- [ ] Adversarial traffic mode" in readme
    assert "no_traffic" in env_docs and "log_replay" in env_docs and "IDM" in env_docs
    assert "Adversarial" not in env_docs.split("## Supported Models")[0][-500:]

    # Paper metrics.
    met = d["metrics"]
    t4 = met["navhard_paper_table4_replan5_8s"]
    assert t4["Human Expert"]["DS"] == 91.14 and t4["Human Expert"]["EPDMS"] == 91.96
    assert t4["UniAD"]["DS"] == 31.00 and t4["UniAD"]["EPDMS"] == 57.55
    assert t4["VAD"]["DS"] == 26.25 and t4["VAD"]["EPDMS"] == 57.60
    assert t4["DiffusionDrive"]["DS"] == 43.29 and t4["RAP"]["DS"] == 52.08
    assert t4["LEAD"]["DS"] == 26.34 and t4["LEAD"]["EPDMS"] == 54.02
    assert t4["TTA_DiffusionDrive"]["DS"] == 67.84 and t4["TTA_DiffusionDrive"]["DS_gain"] == 24.55
    assert t4["TTA_DiffusionDriveV2"]["DS"] == 61.46 and t4["TTA_RAP"]["DS"] == 80.92
    assert t4["TTA_RAP"]["EPDMS"] == 91.68
    t2 = met["reactive_table2"]
    assert t2["IDM"]["DiffusionDrive"]["DS"] == 45.30 and t2["IDM"]["DiffusionDriveV2"]["DS"] == 31.94
    assert t2["IDM"]["RAP"]["DS"] == 60.02
    assert t2["IDM"]["TTA_DiffusionDrive"]["DS"] == 62.68 and t2["IDM"]["TTA_DiffusionDrive"]["DS_gain"] == 17.4
    assert t2["IDM"]["TTA_DiffusionDriveV2"]["DS_gain"] == 22.0 and t2["IDM"]["TTA_RAP"]["DS_gain"] == 19.1
    assert t2["Safety_Critical"]["DiffusionDrive"]["DS"] == 38.68
    assert t2["Safety_Critical"]["TTA_DiffusionDrive"]["DS"] == 55.02
    assert t2["Safety_Critical"]["TTA_DiffusionDriveV2"]["DS"] == 47.64
    assert t2["Safety_Critical"]["TTA_RAP"]["DS"] == 65.94

    # Audit/compatibility.
    f = d["code_audit_findings"]
    assert "placeholder" in f["tta_partial_alignment"] and "not a literal" in f["tta_partial_alignment"]
    assert "no runtime adversarial" in f["traffic_mode_gap"]
    assert "CC BY-NC-ND" in f["license_ambiguity"] and "MIT" in f["license_ambiguity"]
    assert "single RGBCamera" in f["sensor_and_runtime"] and "no radar" in f["sensor_and_runtime"]
    assert "one top-level test" in f["repo_scope"] or "only one top-level test" in f["repo_scope"]
    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False
    assert comp["carla_b2d_code"] is False and comp["work_zone"] is False
    assert any("not CARLA" in x for x in comp["blockers"])
    assert any("no fixed-rig 6V" in x for x in comp["blockers"])
    assert "not S7 deployment" in comp["s7_role"]
    assert "no work-zone/S5" in comp["s5_relation"]
    assert "未实测" in d["notes"][-1]
    assert "MetaDrive" in source and "non-CARLA" in source.lower() or "not CARLA" in source

    print("OK: BridgeSim paper/repo/license/contract check (CPU only).")
    print("  arXiv 2604.10856v1 (2026-04-12, 26 pages, CoRL 2026, CC BY-NC-SA 4.0, UCLA/UCSD/Qualcomm)")
    print("  MetaDrive/ScenarioNet OL/CL platform: NavHard 421, WOMD 400, nuScenes 143; traffic no_traffic/log_replay/IDM; ADV-BMT offline; no CARLA/radar")
    print("  Paper NavHard TTA RAP 80.92/91.68, DD 67.84/79.77, DDv2 61.46/76.86; reactive IDM/Safety-Critical gains")
    print("  Repo no root LICENSE (README Apache vs setup MIT vs nested B2D CC BY-NC-ND); TTA_scorer heuristic + calibrator code; docs placeholder/stale; HF unverified; watchlist")


if __name__ == "__main__":
    main()
