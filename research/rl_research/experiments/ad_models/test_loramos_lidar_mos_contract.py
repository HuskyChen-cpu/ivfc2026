#!/usr/bin/env python3
"""CPU-only LoRa-MOS / MinChoi0129/LoRaMOS contract check."""
from __future__ import annotations

import json
import sys

sys.dont_write_bytecode = True
from pathlib import Path

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/loramos_lidar_mos")
SHA = "6ccb4f1fe817db0cebff086d7367566a0bcd4156"


def main() -> None:
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()
    commits = (REPO / "commits.txt").read_text()
    cpu = (REPO / "cpu_check_output.txt").read_text()

    assert d["model"].startswith("LoRa-MOS: Density-Decay-Robust LiDAR Moving Object Segmentation")
    assert d["title"] == "LoRa-MOS: Density-Decay-Robust LiDAR Moving Object Segmentation via Logarithmic Spatial Representation and Range-Balanced Learning"
    assert d["arxiv"] == "2612.10538"
    ver = d["version"]
    assert "v1" in ver and "2026-12-07T07:48:59Z" in ver and "cs.RO" in ver
    assert "8 pages, 6 figures, 5 tables" in ver and "IEEE Robotics and Automation Letters" in ver
    assert "vol. 11, no. 12, pp. 13789-13796, 2026" in ver and "10.1109/LRA.2026.3742273" in ver
    assert "5 numbered tables" in ver and "6 numbered figures" in ver and "paper CC BY 4.0" in ver
    assert d["authors"] == ["Minjae Lee", "Jiho Bae", "Jongmin Kim", "Gun-Woo Kim", "Suwon Lee"]
    aff = " ".join(d["affiliations"])
    assert "Gyeongsang National University" in aff and "gunwoo.kim@gnu.ac.kr" in aff and "leesuwon@gnu.ac.kr" in aff
    assert "MinChoi0129/LoRaMOS" in d["project_page"] and "11731486" in d["project_page"]
    assert "CC BY 4.0" in d["license"]["paper"]
    rl = d["license"]["repo"]
    assert "No LICENSE file" in rl and "license None" in rl and "root LICENSE absent" in rl and "deformattn" in rl
    deps = d["license"]["deps"]
    assert "Python 3.9" in deps and "PyTorch 2.8.0+cu128" in deps and "requirements.txt" in deps and "deformattn" in deps
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    wav = d["weights"]["available"]
    assert "best_80.pth.part00" in wav and "112,613,800B" in wav and "not downloaded/excluded" in wav
    c = d["code"]
    assert c["available"] is True and c["verified"] is True
    assert c["repo"] == "https://github.com/MinChoi0129/LoRaMOS" and c["commit"] == SHA
    rs = c["release_scope"]
    assert "main commit " + SHA in rs and "10 commits" in rs and "4 stars/1 fork/0 open issues" in rs
    assert "88 entries/73 blobs/149,599,371B" in rs and "51 files/362,591B" in rs
    assert "22 files 149,236,780B" in rs and "no weights/datasets/caches" in rs
    cc = c["cpu_check"]
    assert "27/27 Python AST parse" in cc and "10/10 shell bash -n" in cc and "3/3 YAML PyYAML" in cc
    assert "missing torch/open3d/rerun/spconv" in cc and "repo has no tests" in cc
    assert "no __pycache__/.pyc/.pytest_cache" in cc and "test_loramos_lidar_mos_contract.py passes" in cc

    pipe = d["method"]["pipeline"]
    assert "Density-decay-robust LiDAR moving object segmentation" in pipe
    assert "k+1=8 accumulated LiDAR frames" in pipe and "SE(3)" in pipe and "ω=5.0" in pipe
    assert "LogBEV" in pipe and "stop-gradient residual attention" in pipe and "e_hat = e ⊗ (1 + m)" in pipe
    assert "Range-Balanced Learning (RBL)" in pipe and "far-field bins (30-40,40-50m)" in pipe
    assert "samples_per_bin=4000" in pipe and "Lovász-Softmax" in pipe and "SemanticKITTI train 00-07/09-10" in pipe
    ev = d["method"]["evaluation"]
    assert "LMNet .739/.657/.469/.405/.339/.671/.388" in ev
    assert "4DMOS w/RBL .709/.677/.701/.616/.269/.689/.436" in ev
    assert "StreamMOS .844/.705/.702/.667/.564/.778/.617" in ev
    assert "LoRa-MOS .755/.754/.681/.674/.613/.745/.644" in ev
    assert "LoRa-MOS .711/.741/.721/.654/.572/.714/.618" in ev
    assert "36.5±0.3ms" in ev and "29.90±0.08ms" in ev and "15.1Hz" in ev
    assert "KITTI Cart 1.01/45" in ev and "full case k .755/.754/.681/.674/.613/.745/.644" in ev
    assert "All numbers 未实测." in ev
    en = d["method"]["evaluation_note"]
    assert "LiDAR moving-object segmentation on SemanticKITTI/Apollo" in en
    assert "not S7 fixed-rig" in en and "未实测" in en

    mr = d["metrics_results"]
    assert "SemanticKITTI" in mr["dataset"] and "Apollo cross-dataset" in mr["dataset"] and "all numbers 未实测" in mr["dataset"]
    assert "SemanticKITTI LoRa-MOS moving IoU .755/.754/.681/.674/.613, Full .745, IDW-IoU .644" in mr["results"]
    assert "Apollo cross-dataset .711/.741/.721/.654/.572/.714/.618" in mr["results"]
    assert "36.5±0.3ms preprocessing +29.90±0.08ms GPU=15.1Hz" in mr["results"]
    lim = mr["limitations"]
    assert "No dedicated Limitations section" in lim and "extreme far-field" not in lim
    assert "extremely scarce" in lim and "no root LICENSE" in lim and "未实测" in lim

    ca = d["code_audit"]
    assert "Official repo https://github.com/MinChoi0129/LoRaMOS verified" in ca["repo_check"] and SHA in ca["repo_check"]
    assert "88 entries/73 blobs/149,599,371B" in ca["repo_check"]
    contents = ca["contents"]
    assert "51 files/362,591B" in contents and "27 Python" in contents and "10 shell" in contents
    assert "excludes checkpoint parts" in contents and "no .git/weights/datasets/caches" in contents
    tr = ca["tests_runtime"]
    assert "27/27 Python AST parse" in tr and "10/10 shell bash -n" in tr and "repo has no tests" in tr
    assert "test_loramos_lidar_mos_contract.py passes" in tr
    ln = ca["license_note"]
    assert "Paper CC BY 4.0" in ln and "no LICENSE/API None" in ln and "code license undeclared" in ln

    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False and comp["b2d_eval"] is False
    assert comp["carla_eval"] is False and comp["work_zone"] is False
    assert comp["code_available"] is True and comp["weights_downloaded"] is False
    assert comp["s5_relevant"] is False and comp["s7_candidate"] is False
    assert "LiDAR moving-object segmentation" in comp["blockers"][0]
    assert "SemanticKITTI-format 8-frame accumulated LiDAR" in comp["blockers"][1]
    assert "No root LICENSE" in comp["blockers"][2]
    assert "No S7 fixed-rig/B2D/S5/LEAD" in comp["blockers"][3]
    assert "watchlist only" in comp["s7_role"].lower() and "LiDAR moving-object segmentation" in comp["s7_role"]
    assert "does not change" in comp["s7_role"].lower() and "AlignDrive→SparseDriveV2→HiP-AD order" in comp["s7_role"]
    assert "SafeDriveVLA fallback" in comp["s7_role"] and "S5 LEAD/CaRL teacher route" in comp["s7_role"]
    assert "watchlist only" in comp["s5_relation"].lower()
    assert d["unmeasured"] == "未实测" and any("未实测" in n for n in d["notes"])

    assert audit["arxiv"] == "2612.10538v1" and audit["paper_date"] == "2026-12-07"
    assert audit["paper_tables"] == 5 and audit["paper_figures"] == 6
    assert audit["paper_main_tables"] == 5 and audit["paper_supp_tables"] == 0
    assert audit["paper_main_figures"] == 6 and audit["paper_supp_figures"] == 0
    assert audit["paper_license"] == "CC BY 4.0"
    assert "8 pages, 6 figures, 5 tables" in audit["paper_comments"] and "RA-L" in audit["paper_comments"]
    assert "IEEE Robotics and Automation Letters" in audit["paper_venue"] and "10.1109/LRA.2026.3742273" in audit["paper_venue"]
    assert audit["authors"] == d["authors"]
    aa = " ".join(audit["affiliations"])
    assert "Gyeongsang National University" in aa and "gunwoo.kim@gnu.ac.kr" in aa
    assert "MinChoi0129/LoRaMOS" in audit["project_page"]
    assert audit["repo_link"] == c["repo"] and audit["repo_verified"] is True and audit["commit"] == SHA
    rs2 = audit["repo_status"]
    assert "main commit " + SHA in rs2 and "10 commits" in rs2 and "88 entries/73 blobs/149,599,371B" in rs2
    assert "51 files/362,591B" in rs2 and "22 files 149,236,780B" in rs2
    assert audit["weights_verified"] is False and audit["weights_downloaded"] is False
    assert audit["dataset_verified"] is False and audit["dataset_downloaded"] is False
    lc = audit["local_code_check"]
    assert "27/27 Python AST" in lc and "10/10 shell bash -n" in lc and "test_loramos_lidar_mos_contract.py passes" in lc
    assert "2612.10538v1" in abstract and "2612.10538v1" in source
    assert "未实测" in abstract and "未实测" in source and "未实测" in audit["notes"]
    assert "does not change" in abstract.lower() and "does not change" in source.lower()
    assert "51 files/362,591B" in abstract and "51 files/362,591B" in source
    assert "https://github.com/MinChoi0129/LoRaMOS" in commits and "LICENSE" in commits
    assert "audited_commit: " + SHA in commits and "10 commits" in commits
    assert "88 entries / 73 blobs / 149,599,371B" in commits
    assert "curated snapshot: root 6 + code/ 51 files / 362,591B" in commits
    assert "exclusions 22 files 149,236,780B" in commits
    assert "commits (10 total; latest first):" in commits and SHA in commits and "Revise citation" in commits
    assert "27/27 Python AST parse OK" in cpu and "10/10 shell bash -n OK" in cpu
    assert "no __pycache__/.pyc/.pytest_cache in snapshot" in cpu

    root_files = sorted(p.name for p in REPO.iterdir() if p.is_file())
    assert root_files == ["ABSTRACT.md", "FACTS.json", "SOURCE.md", "commits.txt", "cpu_check_output.txt", "repo_audit.json"], root_files
    assert sorted(p.name for p in REPO.iterdir()) == ["ABSTRACT.md", "FACTS.json", "SOURCE.md", "code", "commits.txt", "cpu_check_output.txt", "repo_audit.json"]
    code = REPO / "code"
    code_files = [p for p in code.rglob("*") if p.is_file()]
    assert len(code_files) == 51 and sum(p.stat().st_size for p in code_files) == 362591
    assert len([p for p in code_files if p.suffix == ".py"]) == 27
    assert len([p for p in code_files if p.suffix == ".sh"]) == 10
    assert len([p for p in code_files if p.suffix == ".yaml"]) == 3
    assert len([p for p in code_files if p.suffix == ".h"]) == 3
    assert len([p for p in code_files if p.suffix == ".txt"]) == 2
    assert len([p for p in code_files if p.suffix == ".cpp"]) == 2
    assert len([p for p in code_files if p.suffix == ".md"]) == 1
    assert len([p for p in code_files if p.suffix == ".cu"]) == 1
    assert len([p for p in code_files if p.suffix == ".cuh"]) == 1
    assert len([p for p in code_files if p.suffix == ""]) == 1
    assert not any(p.suffix.lower() in {".png", ".jpg", ".jpeg", ".gif", ".webp", ".npy", ".part00", ".part01", ".part02", ".pt", ".pth"} for p in code_files)
    assert not (code / ".git").exists()
    assert not (code / "LICENSE").exists() and not (REPO / "LICENSE").exists()
    assert not any(REPO.rglob("__pycache__")) and not any(REPO.rglob("*.pyc")) and not any(REPO.rglob(".pytest_cache"))
    for f in ["networks/MainNetwork.py", "networks/backbone_moving.py", "config/semantic-kitti-mos.yaml", "scripts/setup_exp.sh", "deformattn/setup.py"]:
        assert (code / f).exists(), f

    print("OK: LoRa-MOS / MinChoi0129/LoRaMOS contract check (CPU only).")
    print("  arXiv 2612.10538v1 (2026-12-07, cs.RO, 8 pages/6 figures/5 tables, IEEE RA-L vol.11 no.12 pp.13789-13796 2026, DOI 10.1109/LRA.2026.3742273, paper CC BY 4.0; Gyeongsang National University); repo MinChoi0129/LoRaMOS commit " + SHA + "; tree 88 entries/73 blobs/149,599,371B; snapshot root 6 + code/ 51 files/362,591B (excl 22 files 149,236,780B checkpoint/visualization; no root LICENSE; checkpoint not downloaded)")
    print("  CPU-only audit: 27 Python AST/10 shell bash -n/3 YAML OK; C++/CUDA not compiled; torch/open3d/rerun/spconv missing; no GPU/CUDA/CARLA/checkpoint/data; no caches")
    print("  study (未实测): LogBEV ω=5.0 + RV movable/BEV moving dual-stream + RBL; SemanticKITTI moving IoU .755/.754/.681/.674/.613 Full .745 IDW .644; Apollo .711/.741/.721/.654/.572 Full .714 IDW .618; 36.5ms+29.90ms/15.1Hz")
    print("  no S7 fixed-rig/B2D/S5/LEAD; watchlist only for LiDAR MOS range robustness; not policy/teacher; does not change AlignDrive→SparseDriveV2→HiP-AD order, SafeDriveVLA fallback, or S5 LEAD/CaRL teacher route; 未实测")


if __name__ == "__main__":
    main()
