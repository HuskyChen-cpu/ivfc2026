#!/usr/bin/env python3
"""CPU-only SAFER / ys-qu/safer contract check."""
from __future__ import annotations

import json
import sys

sys.dont_write_bytecode = True
from pathlib import Path

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/safer_wm_planning")
SHA = "924ddff87e3f2fccfe14d34956dedb28e8a9de5a"


def main() -> None:
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()
    commits = (REPO / "commits.txt").read_text()
    cpu = (REPO / "cpu_check_output.txt").read_text()

    assert d["model"].startswith("SAFER: Navigating the Exploration–Exploitation Dilemma")
    assert d["title"] == "SAFER: Navigating the Exploration–Exploitation Dilemma in World-Model-Based Planning for Autonomous Driving"
    assert d["arxiv"] == "2611.20107"
    ver = d["version"]
    assert "v1" in ver and "2026-11-15T16:33:21Z" in ver and "cs.RO" in ver and "cs.AI" in ver
    assert "no journal_ref/DOI/comments" in ver and "Transportation Research Part C: Emerging Technologies" in ver
    assert "8 main figures/7 main tables + appendix 4 figures/2 tables" in ver
    assert "arXiv nonexclusive-distrib 1.0" in ver and "ys-qu.github.io/safer-website" in ver
    assert d["authors"] == ["Yansong Qu", "Zilin Huang", "Zihao Sheng", "Sikai Chen", "Samuel Labi"]
    aff = " ".join(d["affiliations"])
    assert "Purdue University" in aff and "University of Wisconsin–Madison" in aff and "sikai.chen@wisc.edu" in aff
    assert "ys-qu.github.io/safer-website" in d["project_page"] and "ys-qu/safer" in d["project_page"]
    assert "arXiv nonexclusive-distrib 1.0" in d["license"]["paper"]
    repo_lic = d["license"]["repo"]
    assert "LICENSE 1,993B" in repo_lic and "MIT" in repo_lic and "CC BY-NC 4.0" in repo_lic
    assert "THIRD_PARTY_NOTICES.md 7,247B" in repo_lic and "non-commercial" in repo_lic
    deps = d["license"]["deps"]
    assert "Python 3.10" in deps and "PyTorch 2.8.0+cu128" in deps and "CARLA 0.9.15" in deps
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    wav = d["weights"]["available"]
    assert "21.4 GB" in wav and "1.76 TB" in wav and "22.8 GB" in wav and "ys-qu/safer_checkpoints" in wav
    c = d["code"]
    assert c["available"] is True and c["verified"] is True
    assert c["repo"] == "https://github.com/ys-qu/safer" and c["commit"] == SHA
    rs = c["release_scope"]
    assert "main commit " + SHA in rs and "5 commits" in rs and "0 stars/0 forks/0 open issues" in rs
    assert "365 entries/262 blobs/33,734,388B" in rs and "258 files/6,028,919B" in rs
    assert "27,705,469B" in rs and "no weights/datasets/checkpoints bundled" in rs
    cc = c["cpu_check"]
    assert "120/120 Python AST parse" in cc and "52/52 XML ElementTree parse" in cc and "35/35 JSON parse" in cc
    assert "15/15 YAML PyYAML parse" in cc and "12/12 shell bash -n" in cc and "6/6 H5 loaded" in cc
    assert "no torch/carla/gym/hydra/omegaconf/shapely" in cc and "no __pycache__/.pyc/.pytest_cache" in cc
    assert "test_safer_wm_planning_contract.py passes" in cc

    pipe = d["method"]["pipeline"]
    assert "staged simulation failures" in pipe and "Roach PPO expert" in pipe and "13 intermediate checkpoints" in pipe
    assert "22.06M transitions" in pipe and "28.56M" in pipe and "context C=16, horizon H=16 steps" in pipe
    assert "latent width 256" in pipe and "collision/red-light/stop-sign" in pipe and "braking-monotonicity" in pipe
    assert "risk-aware MPPI" in pipe and "W=50" in pipe and "online adaptation over 1,000 cycles" in pipe
    assert "encoder/action prior/value ensemble frozen" in pipe
    ev = d["method"]["evaluation"]
    assert "SAFER DS 0.80, route completion 0.95, infraction penalty 0.84" in ev
    assert "DreamerV3 0.82/0.94/0.88" in ev and "IQL 0.73/0.88/0.82" in ev and "TD-MPC2 0.43/0.70/0.59" in ev
    assert "BC prior DS 0.647/RC 0.921/IP 0.701" in ev and "Mppi" not in ev
    assert "0.702/0.978/0.715" in ev and "0.768" in ev and "0.801/0.950/0.843" in ev
    assert "regular SAFER reward 53.4/road completion 79.7%" in ev
    assert "safety-critical SAFER 49.0/74.5/48.2/31.4/10.0" in ev
    assert "AUC separation 0.88 at 3.0s" in ev and ">=0.998 from 1.1s" in ev
    assert "15.5M params" in ev and "43Hz" in ev and "66h CARLA" in ev and "未实测" in ev
    assert "privileged BEV" in d["method"]["evaluation_note"] and "not a camera/LiDAR/radar fixed-rig policy" in d["method"]["evaluation_note"] and "未实测" in d["method"]["evaluation_note"]

    mr = d["metrics_results"]
    assert "CARLA 0.9.15" in mr["dataset"] and "MetaDrive/CAT" in mr["dataset"] and "all numbers 未实测" in mr["dataset"]
    assert "SAFER DS 0.80/RC 0.95/IP 0.84" in mr["results"]
    assert "53.4 reward/79.7% RC/18.6% crash" in mr["results"]
    assert "15.5M params, 43–45Hz" in mr["results"] and "all paper numbers 未实测" in mr["results"]
    lim = mr["limitations"]
    assert "privileged BEV-only observation" in lim and "no RGB/LiDAR/radar fixed-rig cameras" in lim
    assert "dual license" in lim and "no S7 fixed-rig 6V" in lim and "未实测" in lim

    ca = d["code_audit"]
    assert "Official repo https://github.com/ys-qu/safer verified" in ca["repo_check"] and SHA in ca["repo_check"]
    assert "365 entries/262 blobs/33,734,388B" in ca["repo_check"]
    contents = ca["contents"]
    assert "258 files/6,028,919B" in contents and "120 Python" in contents and "6 H5 BEV maps" in contents
    assert "excludes assets/" in contents and "no .git/weights/datasets/caches" in contents
    tr = ca["tests_runtime"]
    assert "120/120 Python AST parse" in tr and "6/6 H5 loaded with h5py" in tr
    assert "repo has no tests" in tr and "test_safer_wm_planning_contract.py passes" in tr
    ln = ca["license_note"]
    assert "arXiv nonexclusive-distrib 1.0" in ln and "MIT + CC BY-NC 4.0" in ln and "overall repo non-commercial" in ln

    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False and comp["b2d_eval"] is False
    assert comp["carla_eval"] is False and comp["work_zone"] is False
    assert comp["code_available"] is True and comp["weights_downloaded"] is False
    assert comp["s5_relevant"] is False and comp["s7_candidate"] is False
    assert "Privileged BEV 192×192" in comp["blockers"][0]
    assert "CARLA 0.9.15" in comp["blockers"][1] and "no CARLA/GPU run" in comp["blockers"][1]
    assert "CC BY-NC 4.0" in comp["blockers"][2]
    assert "No S5 work-zone" in comp["blockers"][3]
    assert "watchlist only" in comp["s7_role"].lower() and "world-model-based planning" in comp["s7_role"]
    assert "does not change" in comp["s7_role"].lower() and "AlignDrive→SparseDriveV2→HiP-AD order" in comp["s7_role"]
    assert "SafeDriveVLA fallback" in comp["s7_role"] and "S5 LEAD/CaRL teacher route" in comp["s7_role"]
    assert "watchlist only" in comp["s5_relation"].lower()
    assert d["unmeasured"] == "未实测" and any("未实测" in n for n in d["notes"])

    assert audit["arxiv"] == "2611.20107v1" and audit["paper_date"] == "2026-11-15"
    assert audit["paper_tables"] == 9 and audit["paper_figures"] == 12
    assert audit["paper_main_tables"] == 7 and audit["paper_supp_tables"] == 2
    assert audit["paper_main_figures"] == 8 and audit["paper_supp_figures"] == 4
    assert audit["paper_license"] == "arXiv nonexclusive-distrib 1.0"
    assert "Transportation Research Part C: Emerging Technologies" in audit["paper_comments"]
    assert "no arXiv comments/journal_ref/DOI" in audit["paper_comments"]
    assert "cs.RO" in audit["paper_venue"] and "journal_ref None" in audit["paper_venue"]
    assert audit["authors"] == d["authors"]
    aa = " ".join(audit["affiliations"])
    assert "Purdue University" in aa and "University of Wisconsin–Madison" in aa and "sikai.chen@wisc.edu" in aa
    assert "ys-qu.github.io/safer-website" in audit["project_page"]
    assert audit["repo_link"] == c["repo"] and audit["repo_verified"] is True and audit["commit"] == SHA
    rs2 = audit["repo_status"]
    assert "LICENSE 1,993B" in rs2 and "MIT + CC BY-NC 4.0" in rs2 and "5 commits" in rs2
    assert "365 entries/262 blobs/33,734,388B" in rs2 and "258 files/6,028,919B" in rs2
    assert audit["weights_verified"] is False and audit["weights_downloaded"] is False
    assert audit["dataset_verified"] is False and audit["dataset_downloaded"] is False
    lc = audit["local_code_check"]
    assert "120/120 Python AST" in lc and "6/6 H5" in lc and "no caches" in lc
    assert "test_safer_wm_planning_contract.py passes" in lc
    assert "2611.20107v1" in abstract and "2611.20107v1" in source
    assert "未实测" in abstract and "未实测" in source and "未实测" in audit["notes"]
    assert "does not change" in abstract.lower() and "does not change" in source.lower()
    assert "258 files/6,028,919B" in abstract and "258 files/6,028,919B" in source
    assert "https://github.com/ys-qu/safer" in commits and "CC BY-NC 4.0" in commits and "MIT" in commits
    assert "audited_commit: " + SHA in commits and "5 commits" in commits
    assert "365 entries / 262 blobs / 33,734,388B" in commits
    assert "curated snapshot: root 6 + code/ 258 files / 6,028,919B" in commits
    assert "exclusions: 4 visual assets" in commits
    assert "commits (5 total; latest first):" in commits and SHA in commits and "task_set: keep only the CARLA tasks" in commits
    assert "120/120 Python AST parse OK" in cpu and "6/6 H5 loaded via h5py" in cpu
    assert "HF dataset ys-qu/safer_dataset" in cpu and "no __pycache__/.pyc/.pytest_cache in snapshot" in cpu

    root_files = sorted(p.name for p in REPO.iterdir() if p.is_file())
    assert root_files == ["ABSTRACT.md", "FACTS.json", "SOURCE.md", "commits.txt", "cpu_check_output.txt", "repo_audit.json"], root_files
    assert sorted(p.name for p in REPO.iterdir()) == ["ABSTRACT.md", "FACTS.json", "SOURCE.md", "code", "commits.txt", "cpu_check_output.txt", "repo_audit.json"]
    code = REPO / "code"
    code_files = [p for p in code.rglob("*") if p.is_file()]
    assert len(code_files) == 258 and sum(p.stat().st_size for p in code_files) == 6028919
    assert len([p for p in code_files if p.suffix == ".py"]) == 120
    assert len([p for p in code_files if p.suffix == ".xml"]) == 52
    assert len([p for p in code_files if p.suffix == ".json"]) == 35
    assert len([p for p in code_files if p.suffix == ".yaml"]) == 15
    assert len([p for p in code_files if p.suffix == ".sh"]) == 12
    assert len([p for p in code_files if p.suffix == ".txt"]) == 11
    assert len([p for p in code_files if p.suffix == ".h5"]) == 6
    assert len([p for p in code_files if p.suffix == ".md"]) == 4
    assert len([p for p in code_files if p.suffix == ".patch"]) == 1
    assert not any(p.suffix.lower() in {".png", ".jpg", ".jpeg", ".gif", ".webp", ".mp4", ".pt", ".pth", ".ckpt", ".safetensors", ".bin", ".onnx"} for p in code_files)
    assert not (code / ".git").exists()
    assert not any(REPO.rglob("__pycache__")) and not any(REPO.rglob("*.pyc")) and not any(REPO.rglob(".pytest_cache"))
    lic = (code / "LICENSE").read_text()
    assert "MIT License" in lic and "The SAFER Authors" in lic and "Attribution-NonCommercial 4.0 International" in lic
    notice = (code / "THIRD_PARTY_NOTICES.md").read_text()
    assert "Roach (CC BY-NC 4.0)" in notice and "Dreamer 4 in PyTorch (MIT)" in notice and "SimDist (MIT)" in notice and "CAT (MIT)" in notice
    for f in ["safer/chunk_world_model.py", "safer/risk_head.py", "safer/eval_carla.py", "safer/train_online_loop.py", "config/eval_carla.yaml", "config/safer/obs_configs/birdview.yaml", "config/test_suites/lb_ablation.yaml", "environment.yaml"]:
        assert (code / f).exists(), f

    print("OK: SAFER / ys-qu/safer contract check (CPU only).")
    print("  arXiv 2611.20107v1 (2026-11-15, cs.RO+cs.AI, HTML header Journal Transportation Research Part C, 8 main figures/7 main tables + app 4/2, paper arXiv nonexclusive-distrib 1.0; Purdue/UW–Madison); repo ys-qu/safer dual MIT+CC BY-NC 4.0 commit " + SHA + "; tree 365 entries/262 blobs/33,734,388B; snapshot root 6 + code/ 258 files/6,028,919B (excl 4 assets 27,705,469B; no weights/datasets)")
    print("  CPU-only audit: 120 Python AST/52 XML/35 JSON/15 YAML/12 shell/6 H5 pass; no torch/carla/gym/hydra/omegaconf/shapely; no GPU/CUDA/CARLA/data/weights; no caches")
    print("  study (未实测): CARLA 0.9.15 76 routes DS 0.80/RC 0.95/IP 0.84; MetaDrive/CAT reward 53.4/49.0; risk head AUC 0.88@3.0s; 15.5M params/43–45Hz")
    print("  no S7 fixed-rig 6V/S5/LEAD; watchlist only for world-model planning/offline failure learning/online adaptation; not policy/teacher; does not change AlignDrive→SparseDriveV2→HiP-AD order, SafeDriveVLA fallback, or S5 LEAD/CaRL teacher route; 未实测")


if __name__ == "__main__":
    main()
