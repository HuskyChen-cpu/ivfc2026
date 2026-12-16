#!/usr/bin/env python3
"""CPU-only NaviDrive code-level/metadata/license + pure-Python/static contract check."""
from __future__ import annotations
import ast
import importlib.util
import json
import sys
import types

sys.dont_write_bytecode = True
from pathlib import Path
import yaml

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/navidrive")
CODE = REPO / "code"


def main() -> None:
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()
    commits = (REPO / "commits.txt").read_text()

    assert d["model"] == "NaviDrive" and d["arxiv"] == "2612.07032"
    assert "v1" in d["version"] and "2026-12-04" in d["version"] and "cs.RO" in d["version"]
    assert "24 pages" in d["version"] and "12 tables" in d["version"] and "15 figures" in d["version"]
    assert "CC BY-NC-SA 4.0" in d["version"]
    assert "CC BY-NC-SA 4.0" in d["license"]["paper"]
    assert "MIT" in d["license"]["repo"] and "DINOv3" in d["license"]["repo"] and "nuPlan" in d["license"]["repo"]
    assert len(d["authors"]) == 9 and d["authors"][0] == "Jungho Kim" and d["authors"][-1] == "Jun Won Choi"
    assert any("Seoul National University" in a for a in d["affiliations"])
    assert any("Hanyang University" in a for a in d["affiliations"])
    assert d["code"]["available"] is True and d["code"]["verified"] is True
    assert d["code"]["repo"] == "https://github.com/IamJiyong/NaviDrive"
    assert d["code"]["commit"] == "dcd42e2f27ebb11fb06f7a22b72d1ae06a880246"
    assert "293 text/code" in d["code"]["release_scope"] and "1.79MB" in d["code"]["release_scope"]
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    assert audit["repo_verified"] is True and audit["commit"] == "dcd42e2f27ebb11fb06f7a22b72d1ae06a880246"
    assert audit["paper_pages"] == 24 and audit["paper_tables"] == 12 and audit["paper_figures"] == 15
    assert audit["paper_license"] == "CC BY-NC-SA 4.0"
    assert "2612.07032v1" in source and "dcd42e2f27ebb11fb06f7a22b72d1ae06a880246" in source and "未实测" in source
    assert "does not change" in abstract and "未实测" in abstract and "watchlist" in abstract.lower()
    assert "dcd42e2f27ebb11fb06f7a22b72d1ae06a880246" in commits and "Initial commit" in commits

    mr = d["metrics_results"]
    assert "NaviDrive 74.4" in mr["table1_odyssey_closed_loop"] and "78.1" in mr["table1_odyssey_closed_loop"]
    assert "SafeDrive* 54.4" in mr["table1_odyssey_closed_loop"] and "DrivoR 36.5/41.4" in mr["table1_odyssey_closed_loop"]
    assert "NaviDrive 74.9/49.4/23.3/27.0/40.9" in mr["table2_hugsim_closed_loop"]
    assert "SafeDrive 60.8/46.5/22.5/22.9/36.6" in mr["table2_hugsim_closed_loop"]
    assert "NaviDrive 99.3/98.7/99.8/85.0/98.7/97.0/87.3/90.8" in mr["table3_navsim_open_loop"]
    assert "DrivoR 98.9/98.8/98.8/92.3/98.3/94.9/78.9/90.5" in mr["table3_navsim_open_loop"]
    assert "Baseline 48.4" in mr["table4_components"] and "+Safety Guardrail 74.4" in mr["table4_components"]
    assert "Command-guided (driving cmd.) 55.3" in mr["table5_meta_action_input"] and "Meta-action-5 (ours) 74.4" in mr["table5_meta_action_input"]
    assert "Decoder (ours) 74.4/75.7" in mr["table6_expert_separation_latency"]
    assert "DrivoR 36.5/45.2/47.7" in mr["table7_augmentation"] and "NaviDrive 55.9/62.4/74.4" in mr["table7_augmentation"]
    assert "75.6% w/o CFN Aug -> 90.6%" in mr["table9_10_11_12_ablations"]
    assert "780.85GB" in mr["limits"] and "CC BY-NC-SA 4.0" in mr["limits"]
    assert "??" not in json.dumps(d, ensure_ascii=False)

    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False and comp["carla_eval"] is False
    assert comp["work_zone"] is False and comp["code_available"] is True and comp["s7_candidate"] is False
    assert comp["e2e_navigation_planner"] is True
    assert "watchlist" in comp["s7_role"] and "does not change" in comp["s7_role"]
    assert "no S5" in comp["s5_relation"]
    assert "未实测" in d["notes"][-1]

    files = sorted(p.name for p in REPO.iterdir() if p.is_file())
    assert files == ["ABSTRACT.md", "FACTS.json", "SOURCE.md", "commits.txt", "cpu_check_output.txt", "repo_audit.json"], files
    code_files = [p for p in CODE.rglob("*") if p.is_file()]
    assert len(code_files) == 293, len(code_files)
    assert not any(p.suffix.lower() in {".webp", ".svg", ".npy", ".pt", ".pth", ".ckpt", ".h5", ".pdf"} for p in code_files)
    license_text = (CODE / "LICENSE").read_text()
    assert "MIT License" in license_text and "Copyright (c) 2026 The NaviDrive Authors" in license_text
    notices = (CODE / "THIRD_PARTY_NOTICES.md").read_text()
    for token in ("NAVSIM", "Apache-2.0", "PDM-Closed", "DINOv3", "nuPlan", "OSMnx", "GTRS"):
        assert token in notices, token
    readme = (CODE / "README.md").read_text()
    for token in ("RouteDS", "74.4", "EPDMS", "90.8", "IntentGuide", "IntentExpert", "Safety Guardrail", "CFN Aug",
                  "Google Drive", "navidrive_15ep.ckpt", "DINOv3"):
        assert token in readme, token
    assert "85k" in readme and "65k CFN Aug" in readme
    install = (CODE / "docs/install.md").read_text()
    assert "Python 3.10" in install and "torch==2.7.0 torchvision==0.22.0" in install and "mmcv==2.1.0" in install
    assert "MMCV 2.1.0" in install
    req = (CODE / "requirements.txt").read_text()
    for token in ("numpy==2.2.6", "pytorch-lightning==2.2.1", "hydra-core==1.2.0", "mmdet==3.3.0", "ray==2.54.0"):
        assert token in req, token
    odyssey = yaml.safe_load((CODE / "odyssey/navidrive.yaml").read_text())
    assert odyssey["model"]["name"] == "navidrive"
    assert odyssey["navigation"] == {"driving_command": False, "sd_route": "targets"}
    assert odyssey["output"] == {"plan_dt": 0.5, "shape": [8, 3]}
    assert set(odyssey["camera_times_s"]) == {"CAM_F0", "CAM_L0", "CAM_R0"}
    assert odyssey["history_times_s"] == [-1.5, -1.0, -0.5, 0.0]
    agent_cfg = yaml.safe_load((CODE / "navsim/planning/script/config/common/agent/navidrive.yaml").read_text())
    assert "config" in agent_cfg or "agent" in agent_cfg

    manifest = json.loads((CODE / "download/MANIFEST.json").read_text())
    assert set(manifest["groups"]) == {"annotations", "cfn_aug_logs", "cfn_aug_cam3", "cfn_aug_cam5", "safety_gt_navtrain", "safety_gt_cfn_aug"}
    assert len(manifest["files"]) == 129
    total = sum(f["bytes"] for f in manifest["files"])
    assert abs(total / 1e9 - 780.85) < 0.02, total
    assert all(len(f["sha256"]) == 64 and f["bytes"] > 0 and f["drive_id"] for f in manifest["files"])
    assert any(f["name"] == "annotations.tar" for f in manifest["files"])
    for rel in ("navsim/agents/navidrive/navidrive_agent.py", "navsim/agents/navidrive/modules/intent_guide.py",
                "navsim/agents/navidrive/modules/intent_expert.py", "navsim/agents/navidrive/modules/safety_guardrail.py",
                "odyssey/navidrive_adapter.py", "download/download_navidrive_data.py"):
        assert (CODE / rel).exists(), rel

    py_files = sorted(CODE.rglob("*.py"))
    assert len(py_files) == 223, len(py_files)
    total_lines = 0
    for p in py_files:
        src = p.read_text(errors="ignore")
        total_lines += src.count("\n") + 1
        ast.parse(src, filename=str(p))
    assert total_lines == 35597, total_lines
    yaml_files = sorted(CODE.rglob("*.yaml"))
    assert len(yaml_files) == 54, len(yaml_files)
    for p in yaml_files:
        yaml.safe_load(p.read_text())
    assert len(list(CODE.rglob("*.sh"))) == 4

    # pure-Python meta-action label logic (torch import stubbed, function itself is pure Python)
    fake_torch = types.ModuleType("torch")
    fake_torch.int64 = "int64"
    fake_torch.tensor = lambda *a, **k: None
    sys.modules["torch"] = fake_torch
    spec = importlib.util.spec_from_file_location("navidrive_meta_contract", CODE / "navsim/agents/navidrive/meta_action_labels.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules["navidrive_meta_contract"] = mod
    spec.loader.exec_module(mod)
    assert mod.derive_labels([0, 0, 1, 1, 0, 2, 2, 2], 2) == [1, 1, 1, 2, 2, 2, 2, 2]
    assert mod.derive_labels([0, 1, 1, 3], 0) == [0, 1, 1, 3]
    assert mod._runs([0, 0, 1, 2, 2]) == [(0, 2, 0), (2, 3, 1), (3, 5, 2)]
    assert "CPU-only" in d["notes"][0] and "223 Python/35,597" in d["code_audit"]["cpu_run"]

    print("OK: NaviDrive code-level/metadata/license + pure-Python/static contract check (CPU only).")
    print("  arXiv 2612.07032v1 (2026-12-04, cs.RO/cs.CV, 24 pages/12 tables/15 figures; CC BY-NC-SA 4.0 noncommercial; SNU/Hanyang; no venue; project page)")
    print("  repo IamJiyong/NaviDrive commit dcd42e2f27ebb11fb06f7a22b72d1ae06a880246 (2026-12-07); root LICENSE MIT Copyright 2026 The NaviDrive Authors + NAVSIM/PDM/navsim_v2 Apache-2.0/OSMnx MIT/GTRS anchors; checkpoint Google Drive SHA256 8089d2fd... NOT downloaded; data 129 archives/780.85GB NOT downloaded; snapshot code/ 293 files/1.79MB excluding 2 webp+1 svg+npy+10 large >100KB split YAML; no weights/data/GPU")
    print("  method: 3 front cameras CAM_F0/L0/R0 480x270 + OSM SD route -> BEV scene encoder (DINOv3 ViT-S/16); IntentGuide 5 meta-actions LK/LT/RT/LLC/RLC+confidence; IntentExpert dedicated decoders 256 anchors + generalist fallback<0.7; Safety Guardrail PDM sub-scores thresholds NC/PwNC>=0.92,DAC/TwDAC>=0.1 then imitation argmax; CFN Aug Lane Deviation/Route Redirection 3DGS 65k samples; 15 epochs 8xB200 ~33h 150,109 samples")
    print("  results (paper/README): Odyssey RouteDS 74.4 non-reactive/78.1 reactive vs SafeDrive* 54.4/56.1; HUGSIM HD-Score 40.9 vs SafeDrive 36.6; NAVSIM EPDMS 90.8 vs DrivoR 90.5; components 48.4->74.4; CFN Aug vs SimScale 74.4 vs 62.4; B200 latency 75.7ms; meta-action accuracy 75.6->90.6%")
    print("  CPU checks: 223 Python/35,597 lines AST-pass; 54 YAML parse; derive_labels pure-Python check; manifest 129 archives/780.85GB; docs/requirements/THIRD_PARTY_NOTICES/README inspected; host Python3.14 no torch/MMCV/nuplan/GPU/data/checkpoint; no Odyssey/HUGSIM/NAVSIM/CARLA run")
    print("  caveats paper CC BY-NC-SA noncommercial; code MIT + third-party/DINOv3/nuPlan/OSM terms; 3 front cameras no LiDAR/radar; not CARLA0.9.16/B2D/fixed-rig6V/S5; E2E navigation/CFN watchlist; not S7/S5; 未实测")


if __name__ == "__main__":
    main()
