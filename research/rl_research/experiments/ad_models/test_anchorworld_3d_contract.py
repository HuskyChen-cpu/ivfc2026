#!/usr/bin/env python3
"""CPU-only AnchorWorld / hhhyl567/AnchorWorld-Code contract check."""
from __future__ import annotations

import json
import sys

sys.dont_write_bytecode = True
from pathlib import Path

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/anchorworld_3d")
SHA = "0a53ed979dedc00a858c21282f50b0277611a6d6"


def main() -> None:
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()
    commits = (REPO / "commits.txt").read_text()
    cpu = (REPO / "cpu_check_output.txt").read_text()

    assert d["model"].startswith("AnchorWorld: Spatially Controllable 3D World Generation")
    assert d["title"] == "AnchorWorld: Spatially Controllable 3D World Generation via Optimal Transport"
    assert d["arxiv"] == "2612.18458"
    ver = d["version"]
    assert "v1" in ver and "2026-12-11T12:57:50Z" in ver and "cs.CV" in ver and "comments Preprint" in ver
    assert "no journal ref/DOI" in ver and "10 numbered figures" in ver and "8 numbered tables" in ver
    assert "arXiv nonexclusive-distrib 1.0" in ver and "hhhyl567.github.io/AnchorWorld-website" in ver
    assert d["authors"] == ["Yinghao Li", "Lingdong Shen", "Jiacheng Li", "Siheng Wang", "Jiulu Liu", "Zhengdao Li"]
    aff = " ".join(d["affiliations"])
    assert "Peking University" in aff and "Tsinghua University" in aff and "Westlake University" in aff
    assert "Independent Researcher" in aff and "emails not printed" in aff
    assert "hhhyl567.github.io/AnchorWorld-website" in d["project_page"]
    assert "hhhyl567/AnchorWorld-Code" in d["project_page"]
    assert "arXiv nonexclusive-distrib 1.0" in d["license"]["paper"]
    rl = d["license"]["repo"]
    assert "No root LICENSE" in rl and "license None" in rl and "MorphAny3D-LICENSE.txt" in rl
    assert "MIT License" in rl and "2025 Xiaokun Sun" in rl and "original AnchorWorld code license not declared" in rl
    deps = d["license"]["deps"]
    assert "Python 3.10+" in deps and "requirements.txt" in deps and "torch2.4.0" in deps and "RTX 4090" in deps
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    wav = d["weights"]["available"]
    assert "TRELLIS-text-large" in wav and "TRELLIS-image-large" in wav and "clip-vit-large-patch14" in wav
    c = d["code"]
    assert c["available"] is True and c["verified"] is True
    assert c["repo"] == "https://github.com/hhhyl567/AnchorWorld-Code" and c["commit"] == SHA
    rs = c["release_scope"]
    assert "main commit " + SHA in rs and "1 commit" in rs and "1 star/0 forks/0 open issues" in rs
    assert "274 entries/258 blobs/14,971,001B" in rs and "218 files/1,533,048B" in rs
    assert "13,437,953B" in rs and "no weights/datasets/checkpoints bundled" in rs
    cc = c["cpu_check"]
    assert "111/111 Python AST parse" in cc and "86/86 JSON parse" in cc and "4/4 CSV parsed" in cc
    assert "4/4 JS node --check" in cc and "9 passed / 3 failed" in cc and "missing plyfile" in cc
    assert "no __pycache__/.pyc/.pytest_cache" in cc and "test_anchorworld_3d_contract.py passes" in cc

    pipe = d["method"]["pipeline"]
    assert "Training-free spatially controllable 3D Gaussian world generation" in pipe
    assert "TRELLIS text-large" in pipe and "25 integration steps" in pipe and "CFG strength γ=7.5" in pipe
    assert "Wasserstein barycenter" in pipe and "preactivation pooling" in pipe
    assert "coverage-preserving opacity redistribution" in pipe and "sketch-guided structure composition" in pipe
    assert "64^3 occupancy voxels" in pipe and "σ_D=16" in pipe and "RTX4090 24G" in pipe
    ev = d["method"]["evaluation"]
    assert "BB AC 0.2120/RS 0.5872/time 175.9s" in ev
    assert "Linear–B 0.2111/0.5686/150.1s" in ev and "OB (ours) 0.2124/0.5756/146.6s" in ev
    assert "all intervals include zero" in ev and "no statistically resolved quality gain" in ev
    assert "OO 0.2180/0.6305/293.8s" in ev and "Table 4 transport diagnostics K=2/3/4" in ev
    assert "OB 350.6±65.9/7.19/808.2" in ev
    assert "321.4s cold" in ev and "320.7±1.6s warm" in ev and "6.95GiB" in ev
    assert "未实测" in ev
    en = d["method"]["evaluation_note"]
    assert "Training-free 3D scene/content generation" in en and "not an autonomous-driving policy/planner" in en
    assert "未实测" in en

    mr = d["metrics_results"]
    assert "Grid3 3×3 benchmark" in mr["dataset"] and "144 pairs/method" in mr["dataset"] and "all numbers 未实测" in mr["dataset"]
    assert "Table 1 BB/Linear–B/OB AC 0.2120/0.2111/0.2124" in mr["results"]
    assert "no resolved gain" in mr["results"] and "all numbers 未实测" in mr["results"]
    lim = mr["limitations"]
    assert "Dedicated Discussion and Limitations (Section 5)" in lim
    assert "Euclidean contextual token distance not calibrated" in lim and "single vertical layer" in lim
    assert "occupancy connectedness ≠ usable road" in lim and "No root LICENSE" in lim and "未实测" in lim

    ca = d["code_audit"]
    assert "Official repo https://github.com/hhhyl567/AnchorWorld-Code verified" in ca["repo_check"]
    assert SHA in ca["repo_check"] and "274 entries/258 blobs/14,971,001B" in ca["repo_check"]
    contents = ca["contents"]
    assert "218 files/1,533,048B" in contents and "111 Python" in contents and "50 test files" in contents
    assert "no .git/weights/datasets/caches" in contents
    tr = ca["tests_runtime"]
    assert "111/111 Python AST parse" in tr and "9 passed/3 failed" in tr and "test_anchorworld_3d_contract.py passes" in tr
    ln = ca["license_note"]
    assert "arXiv nonexclusive-distrib 1.0" in ln and "no root LICENSE" in ln and "MorphAny3D-LICENSE.txt MIT" in ln

    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False and comp["b2d_eval"] is False
    assert comp["carla_eval"] is False and comp["work_zone"] is False
    assert comp["code_available"] is True and comp["weights_downloaded"] is False
    assert comp["s5_relevant"] is False and comp["s7_candidate"] is False
    assert "Training-free 3D Gaussian scene/world generation" in comp["blockers"][0]
    assert "TRELLIS-text-large" in comp["blockers"][1] and "RTX4090 24G" in comp["blockers"][1]
    assert "No root LICENSE" in comp["blockers"][2]
    assert "AC/RS are CLIP regional semantic metrics" in comp["blockers"][3]
    assert "watchlist only" in comp["s7_role"].lower() and "simulation/scene-content generation" in comp["s7_role"]
    assert "does not change" in comp["s7_role"].lower() and "AlignDrive→SparseDriveV2→HiP-AD order" in comp["s7_role"]
    assert "SafeDriveVLA fallback" in comp["s7_role"] and "S5 LEAD/CaRL teacher route" in comp["s7_role"]
    assert "watchlist only" in comp["s5_relation"].lower()
    assert d["unmeasured"] == "未实测" and any("未实测" in n for n in d["notes"])

    assert audit["arxiv"] == "2612.18458v1" and audit["paper_date"] == "2026-12-11"
    assert audit["paper_tables"] == 8 and audit["paper_figures"] == 10
    assert audit["paper_main_tables"] == 2 and audit["paper_supp_tables"] == 6
    assert audit["paper_main_figures"] == 5 and audit["paper_supp_figures"] == 5
    assert audit["paper_license"] == "arXiv nonexclusive-distrib 1.0"
    assert "Preprint" in audit["paper_comments"] and "10 numbered figures" in audit["paper_comments"]
    assert "cs.CV" in audit["paper_venue"] and "no journal ref/DOI" in audit["paper_venue"]
    assert audit["authors"] == d["authors"]
    aa = " ".join(audit["affiliations"])
    assert "Peking University" in aa and "Tsinghua University" in aa and "Westlake University" in aa and "Independent Researcher" in aa
    assert "hhhyl567.github.io/AnchorWorld-website" in audit["project_page"]
    assert audit["repo_link"] == c["repo"] and audit["repo_verified"] is True and audit["commit"] == SHA
    rs2 = audit["repo_status"]
    assert "main commit " + SHA in rs2 and "1 commit" in rs2 and "274 entries/258 blobs/14,971,001B" in rs2
    assert "218 files/1,533,048B" in rs2 and "13,437,953B" in rs2
    assert audit["weights_verified"] is False and audit["weights_downloaded"] is False
    assert audit["dataset_verified"] is False and audit["dataset_downloaded"] is False
    lc = audit["local_code_check"]
    assert "111/111 Python AST" in lc and "9 passed/3 failed" in lc and "no caches" in lc
    assert "test_anchorworld_3d_contract.py passes" in lc
    assert "2612.18458v1" in abstract and "2612.18458v1" in source
    assert "未实测" in abstract and "未实测" in source and "未实测" in audit["notes"]
    assert "does not change" in abstract.lower() and "does not change" in source.lower()
    assert "218 files/1,533,048B" in abstract and "218 files/1,533,048B" in source
    assert "https://github.com/hhhyl567/AnchorWorld-Code" in commits and "LICENSE" in commits
    assert "audited_commit: " + SHA in commits and "1 commit" in commits
    assert "274 entries / 258 blobs / 14,971,001B" in commits
    assert "curated snapshot: root 6 + code/ 218 files / 1,533,048B" in commits
    assert "exclusions 40 media assets" in commits
    assert "commits (1 total; latest first):" in commits and SHA in commits and "Release AnchorWorld with Studio" in commits
    assert "111/111 Python AST parse OK" in cpu and "9 passed, 3 failed" in cpu
    assert "no __pycache__/.pyc/.pytest_cache in snapshot" in cpu

    root_files = sorted(p.name for p in REPO.iterdir() if p.is_file())
    assert root_files == ["ABSTRACT.md", "FACTS.json", "SOURCE.md", "commits.txt", "cpu_check_output.txt", "repo_audit.json"], root_files
    assert sorted(p.name for p in REPO.iterdir()) == ["ABSTRACT.md", "FACTS.json", "SOURCE.md", "code", "commits.txt", "cpu_check_output.txt", "repo_audit.json"]
    code = REPO / "code"
    code_files = [p for p in code.rglob("*") if p.is_file()]
    assert len(code_files) == 218 and sum(p.stat().st_size for p in code_files) == 1533048
    assert len([p for p in code_files if p.suffix == ".py"]) == 111
    assert len([p for p in code_files if p.suffix == ".json"]) == 86
    assert len([p for p in code_files if p.suffix == ".txt"]) == 4
    assert len([p for p in code_files if p.suffix == ".png"]) == 4
    assert len([p for p in code_files if p.suffix == ".js"]) == 4
    assert len([p for p in code_files if p.suffix == ".csv"]) == 4
    assert len([p for p in code_files if p.suffix == ".md"]) == 2
    assert len([p for p in code_files if p.suffix == ".html"]) == 1
    assert len([p for p in code_files if p.suffix == ".css"]) == 1
    assert not any(p.suffix.lower() in {".jpg", ".jpeg", ".gif", ".webp", ".mp4", ".pt", ".pth", ".ckpt", ".safetensors", ".bin", ".onnx", ".svg"} for p in code_files)
    assert not any(p.suffix.lower() == ".png" and "assets/topology_maps" not in p.as_posix() for p in code_files)
    assert not (REPO / "LICENSE").exists() and not (code / "LICENSE").exists()
    assert (code / "assets/MorphAny3D-LICENSE.txt").exists()
    lic = (code / "assets/MorphAny3D-LICENSE.txt").read_text()
    assert "MIT License" in lic and "2025 Xiaokun Sun" in lic
    assert not (code / ".git").exists()
    assert not any(REPO.rglob("__pycache__")) and not any(REPO.rglob("*.pyc")) and not any(REPO.rglob(".pytest_cache"))
    for f in ["pipeline/build_anchorworld.py", "core/spatial_ot_barycenter.py", "core/anchorworld/world_multidiffusion.py", "demo_ui/studio.js", "configs/site53_fork_river.json", "experiments/results/comparison.csv", "tests/test_anchorworld.py"]:
        assert (code / f).exists(), f

    print("OK: AnchorWorld / hhhyl567/AnchorWorld-Code contract check (CPU only).")
    print("  arXiv 2612.18458v1 (2026-12-11, cs.CV, Preprint, 10 numbered figures/8 numbered tables, paper arXiv nonexclusive-distrib 1.0; Peking/Tsinghua/Westlake/Independent); repo hhhyl567/AnchorWorld-Code commit " + SHA + "; tree 274 entries/258 blobs/14,971,001B; snapshot root 6 + code/ 218 files/1,533,048B (excl 40 media 13,437,953B; no weights/datasets; no root LICENSE, MorphAny3D MIT notice only)")
    print("  CPU-only audit: 111 AST/86 JSON/4 CSV/4 JS node --check OK; targeted pytest 9 passed/3 failed (missing plyfile/fire); no GPU/CUDA/TRELLIS/weights; no caches")
    print("  study (未实测): training-free 3D Gaussian world generation (OT barycenter + stage fusion + coordinated Gaussian decoding + sketch guides); Grid3 BB/Linear-B/OB AC 0.2120/0.2111/0.2124, RS 0.5872/0.5686/0.5756, time 175.9/150.1/146.6s (no resolved quality gain; OB lowest time); 5x5 OB 350.6s/7.19GiB")
    print("  no S7 fixed-rig6V/B2D/S5/LEAD; watchlist only for simulation/scene-content generation; not policy/teacher; does not change AlignDrive→SparseDriveV2→HiP-AD order, SafeDriveVLA fallback, or S5 LEAD/CaRL teacher route; 未实测")


if __name__ == "__main__":
    main()
