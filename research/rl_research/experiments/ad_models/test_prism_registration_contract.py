#!/usr/bin/env python3
"""CPU-only PRISM paper/HTML v2 + project page + official repo audit contract check."""
from __future__ import annotations

import json
import sys
import warnings

sys.dont_write_bytecode = True
from pathlib import Path

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/prism_registration")
SHA = "be0cd116b3ca9efe83151e6e22f5e3fe7caf93fd"


def main() -> None:
    warnings.filterwarnings("ignore", category=SyntaxWarning)
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()
    commits = (REPO / "commits.txt").read_text()
    cpu = (REPO / "cpu_check_output.txt").read_text()

    assert d["model"].startswith("PRISM / Prompt-Queried Rotation-Equivariant Representations")
    assert d["title"] == "PRISM: Prompt-Queried Rotation-Equivariant Representations for Outdoor Point Cloud Registration under Large Rotations"
    assert d["arxiv"] == "2612.11085"
    ver = d["version"]
    assert "v2" in ver and "2026-12-07T13:45:59Z" in ver and "2026-12-13T15:13:47Z" in ver and "cs.RO" in ver
    assert "Accepted at AAAI 2027. 19 pages, 10 figures" in ver and "ea510chan.github.io/PRISM" in ver and "no journal ref" in ver
    assert "9 numbered tables (Table 1–3 + S1–S6)/10 numbered figures (Figure 1–5 + S1–S5)" in ver
    assert "arXiv nonexclusive-distrib 1.0" in ver and "Ea510chan/PRISM" in ver and "NOASSERTION" in ver
    assert "141 entries/103 blobs/5,162,603B" in ver and "curated snapshot root 6 + code/ 96 files/4,393,959B" in ver
    assert "exclusions 7 media assets 768,644B" in ver and "CC BY-NC 4.0" in ver and "not downloaded/unverified" in ver
    assert d["authors"] == ["Guohao Peng", "Yichen Zhou", "Heshan Li", "Zhipeng Gu", "Yanpu Yun", "Yuanzhe Wang", "Yufeng Yue", "Danwei Wang"]
    aff = " ".join(d["affiliations"])
    assert "Nanyang Technological University" in aff and "Shandong University" in aff and "Beijing Institute of Technology" in aff
    assert "yichen003@e.ntu.edu.sg" in aff
    pp = d["project_page"]
    assert "https://ea510chan.github.io/PRISM" in pp and "HTTP 200" in pp and "Eachan/PRISM" in pp
    assert "arXiv nonexclusive-distrib 1.0" in d["license"]["paper"]
    assert "PRISM original contributions — MIT License" in d["license"]["repo"]
    assert "kNN-CUDA attribution/noncommercial/share-alike" in d["license"]["repo"]
    assert "KITTI CC BY-NC-SA 3.0" in d["license"]["repo"] and "CC BY-NC 4.0" in d["license"]["repo"]
    deps = d["license"]["deps"]
    assert "Python 3.8" in deps and "PyTorch 1.13.1+cu117" in deps and "PyTorch3D 0.7.3" in deps and "CUDA 11.7" in deps
    assert "RTX 4090 required" in deps and "CUDAExtension" in deps and "local torch missing" in deps
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    assert "No weights/checkpoints in repo" in d["weights"]["available"]
    assert "Eachan/PRISM" in d["weights"]["available"] and "CC BY-NC 4.0" in d["weights"]["available"]
    c = d["code"]
    assert c["available"] is True and c["verified"] is True
    assert c["repo"] == "https://github.com/Ea510chan/PRISM" and c["commit"] == SHA
    rs = c["release_scope"]
    assert "main commit " + SHA in rs and "4 commits" in rs and "5 stars/0 forks/0 open issues" in rs
    assert "141 entries/103 blobs/5,162,603B" in rs and "53 Python/4,318 lines" in rs and "4 JSON configs" in rs
    assert "8 PKL metadata" in rs and "2 NPY example scans" in rs and "96 files/4,393,959B" in rs and "7 media assets 768,644B" in rs
    assert "no weights/checkpoints" in rs and "no tests in repo" in rs
    cc = c["cpu_check"]
    assert "53/53 Python AST OK (4,318 lines)" in cc and "4/4 JSON parsed" in cc and "2/2 example NPY loaded with allow_pickle=False" in cc
    assert "reference.npy 30,146x3 float32" in cc and "source.npy 28,913x3 float32" in cc
    assert "8 PKL metadata files present (not unpickled)" in cc and "CUDAExtension" in cc
    assert "local torch/PyTorch3D/CUDA/open3d/faiss missing" in cc and "no HF weights/datasets download" in cc
    assert "no __pycache__/.pyc/.pytest_cache" in cc and "test_prism_registration_contract.py passes" in cc

    pipe = d["method"]["pipeline"]
    assert "PRISM estimates rigid source-to-reference transform" in pipe
    assert "Prompt-Queried Aggregation (PQA)" in pipe and "Multi-Scale Hypothesis Proposer (MHP)" in pipe and "Super-Resolution Refinement (SRR)" in pipe
    assert "global (-G), patch (-S), and point (-P)" in pipe
    assert "Adam batch size 1" in pipe and "60 epochs KITTI and 100 epochs nuScenes" in pipe and "RTX 4090" in pipe
    assert "LaRotKITTI/LaRotNuScenes" in pipe and "100% of LaRotKITTI pairs and 99.1% of LaRotNuScenes pairs" in pipe
    ev = d["method"]["evaluation"]
    assert "KITTI 555 pairs 99.82%/94.95%/92.61%" in ev
    assert "LaRotKITTI 836 pairs 94.14%/80.38%/77.27%" in ev
    assert "nuScenes 1,412 pairs 100.00%/95.61%/91.64%" in ev
    assert "LaRotNuScenes 740 pairs 100.00%/94.05%/91.89%" in ev
    assert "PRISM nuScenes RRE 0.12/RTE 3.13/RR 91.64" in ev and "UMEReg 41.71" in ev
    assert "LaRotNuScenes RRE 0.14/RTE 2.60/RR 91.89" in ev and "UMEReg 47.30" in ev
    assert "point-level baseline 71.76/65.07" in ev and "+SRR full 94.05/80.38" in ev
    assert ">90deg PRISM 70.4/98.0" in ev and ">120deg PRISM 66.4/100.0" in ev and ">150deg PRISM 62.0/100.0" in ev
    assert "Indoor ScanNet Table: PRISM MHP+SRR RR 95.9/IR 95.4" in ev
    assert "nuScenes w/o SRR 0.527s/7,484 corr/RRE 0.186/RTE 3.86/IR 35.76/RR 93.06" in ev
    assert "+SRR 0.545s/11,732/0.117/2.25/90.11/95.61" in ev
    en = d["method"]["evaluation_note"]
    assert "Outdoor LiDAR point-cloud registration/perception evaluation" in en
    assert "not an autonomous-driving policy/planner" in en and "未实测" in en
    mr = d["metrics_results"]
    assert "KITTI Odometry (1,358 train/180 val/555 test pairs)" in mr["dataset"] and "all numbers 未实测" in mr["dataset"]
    assert "LaRotKITTI/LaRotNuScenes RR 1deg/10cm 80.38%/94.05%" in mr["results"]
    assert "runtime nuScenes 0.545s/RR 95.61, KITTI 0.524s/RR 94.95" in mr["results"]
    lim = mr["limitations"]
    assert "No dedicated paper Limitations section found" in lim and "weights HF Eachan/PRISM CC BY-NC 4.0" in lim
    assert "third-party kNN-CUDA noncommercial/share-alike" in lim and "all paper numbers 未实测" not in lim
    assert "paper numbers 未实测" in lim
    ca = d["code_audit"]
    assert "Official repo https://github.com/Ea510chan/PRISM verified" in ca["repo_check"] and SHA in ca["repo_check"]
    assert "4 commits" in ca["repo_check"] and "NOASSERTION" in ca["repo_check"]
    assert "96 files/4,393,959B" in ca["repo_check"] and "7 media assets 768,644B" in ca["repo_check"]
    contents = ca["contents"]
    assert "96 files/4,393,959B" in contents and "53 Python/4,318 lines" in contents and "8 PKL metadata" in contents
    assert "exclusions 7 media assets 768,644B" in contents and "no weights/checkpoints" in contents
    tr = ca["tests_runtime"]
    assert "53/53 Python AST OK (4,318 lines)" in tr and "4/4 JSON parsed" in tr
    assert "2/2 example NPY loaded allow_pickle=False" in tr and "8 PKL metadata files counted not unpickled" in tr
    assert "local torch/PyTorch3D/CUDA/open3d/faiss missing" in tr and "no __pycache__/.pyc/.pytest_cache in snapshot" in tr
    assert "test_prism_registration_contract.py passes" in tr
    ln = ca["license_note"]
    assert "Paper arXiv nonexclusive-distrib 1.0" in ln and "root LICENSE PRISM original contributions MIT" in ln
    assert "kNN-CUDA attribution/noncommercial/share-alike" in ln and "CC BY-NC 4.0" in ln
    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False and comp["b2d_eval"] is False
    assert comp["carla_eval"] is False and comp["work_zone"] is False
    assert comp["code_available"] is True and comp["weights_downloaded"] is False
    assert comp["s5_relevant"] is False and comp["s7_candidate"] is False
    assert "Outdoor LiDAR point-cloud registration algorithm" in comp["blockers"][0]
    assert "Repo requires Python 3.8, PyTorch 1.13.1+cu117" in comp["blockers"][1]
    assert "Weights HF Eachan/PRISM" in comp["blockers"][2] and "CC BY-NC 4.0" in comp["blockers"][2]
    assert "Third-party kNN-CUDA noncommercial/share-alike" in comp["blockers"][3]
    assert "watchlist only" in comp["s7_role"].lower() and "outdoor LiDAR localization/registration under large rotations" in comp["s7_role"]
    assert "does not change" in comp["s7_role"].lower() and "AlignDrive→SparseDriveV2→HiP-AD order" in comp["s7_role"]
    assert "SafeDriveVLA fallback" in comp["s7_role"] and "S5 LEAD/CaRL teacher route" in comp["s7_role"]
    assert "watchlist only" in comp["s5_relation"].lower()
    assert d["unmeasured"] == "未实测" and any("未实测" in n for n in d["notes"])

    assert audit["arxiv"] == "2612.11085v2" and audit["paper_date"] == "2026-12-07"
    assert audit["paper_tables"] == 9 and audit["paper_figures"] == 10
    assert audit["paper_html_tables"] == 9 and audit["paper_html_figures"] == 10
    assert audit["paper_main_tables"] == 3 and audit["paper_supp_tables"] == 6
    assert audit["paper_main_figures"] == 5 and audit["paper_supp_figures"] == 5
    assert audit["paper_license"] == "arXiv nonexclusive-distrib 1.0"
    assert "Accepted at AAAI 2027" in audit["paper_comments"] and "no journal ref" in audit["paper_comments"]
    assert "AAAI 2027" in audit["paper_venue"] and "cs.RO" in audit["paper_venue"]
    assert audit["authors"] == d["authors"]
    aa = " ".join(audit["affiliations"])
    assert "Nanyang Technological University" in aa and "Shandong University" in aa and "Beijing Institute of Technology" in aa
    assert "https://ea510chan.github.io/PRISM" in audit["project_page"]
    assert audit["repo_link"] == c["repo"] and audit["repo_verified"] is True and audit["commit"] == SHA
    rs2 = audit["repo_status"]
    assert SHA in rs2 and "4 commits" in rs2 and "141 entries/103 blobs/5,162,603B" in rs2
    assert "96 files/4,393,959B" in rs2 and "7 media assets 768,644B" in rs2
    assert audit["weights_verified"] is False and audit["weights_downloaded"] is False
    assert audit["dataset_verified"] is False and audit["dataset_downloaded"] is False
    lc = audit["local_code_check"]
    assert "53/53 Python AST OK (4,318 lines)" in lc and "4/4 JSON parsed" in lc and "2/2 example NPY loaded allow_pickle=False" in lc
    assert "no caches" in lc and "test_prism_registration_contract.py passes" in lc
    assert "2612.11085v2" in abstract and "2612.11085v2" in source
    assert "未实测" in abstract and "未实测" in source and "未实测" in audit["notes"]
    assert "does not change" in abstract.lower() and "does not change" in source.lower()
    assert "96 files/4,393,959B" in abstract and "96 files/4,393,959B" in source
    assert "https://github.com/Ea510chan/PRISM" in commits and "PRISM original contributions — MIT License" in commits
    assert "audited_commit: " + SHA in commits and "4 commits" in commits
    assert "141 entries / 103 blobs / 5,162,603B" in commits
    assert "curated snapshot: root 6 + code/ 96 files / 4,393,959B" in commits
    assert "exclusions: 7 media assets 768,644B" in commits
    assert "commits (4 total; latest first):" in commits and SHA in commits and "Restyle the README link buttons" in commits
    assert "53/53 Python AST OK (4,318 lines)" in cpu and "4/4 JSON configs parsed" in cpu
    assert "local torch/PyTorch3D/CUDA/open3d/faiss missing" in cpu and "no __pycache__/.pyc/.pytest_cache in snapshot" in cpu

    root_files = sorted(p.name for p in REPO.iterdir() if p.is_file())
    assert root_files == ["ABSTRACT.md", "FACTS.json", "SOURCE.md", "commits.txt", "cpu_check_output.txt", "repo_audit.json"], root_files
    assert sorted(p.name for p in REPO.iterdir()) == ["ABSTRACT.md", "FACTS.json", "SOURCE.md", "code", "commits.txt", "cpu_check_output.txt", "repo_audit.json"]
    code = REPO / "code"
    code_files = [p for p in code.rglob("*") if p.is_file()]
    assert len(code_files) == 96 and sum(p.stat().st_size for p in code_files) == 4393959
    assert len([p for p in code_files if p.suffix == ".py"]) == 53
    assert len([p for p in code_files if p.suffix == ".json"]) == 4
    assert len([p for p in code_files if p.suffix == ".pkl"]) == 8
    assert len([p for p in code_files if p.suffix == ".npy"]) == 2
    assert len([p for p in code_files if p.suffix in (".cu", ".cuh")]) == 2
    assert not any(p.suffix.lower() in {".png", ".webp", ".jpg", ".jpeg", ".gif", ".mp4", ".pt", ".pth", ".tar", ".safetensors", ".ckpt", ".bin", ".onnx"} for p in code_files)
    assert not (code / ".git").exists()
    assert not any(REPO.rglob("__pycache__")) and not any(REPO.rglob("*.pyc")) and not any(REPO.rglob(".pytest_cache"))
    lic = (code / "LICENSE").read_text()
    assert "PRISM original contributions" in lic and "MIT License" in lic
    tp = (code / "THIRD_PARTY.md").read_text()
    assert "GeoTransformer" in tp and "kNN-CUDA" in tp and "noncommercial" in tp
    assert "CUDAExtension" in (code / "setup.py").read_text()
    assert "Eachan/PRISM" in (code / "README.md").read_text() and "CC BY-NC 4.0" in (code / "README.md").read_text()
    for f in ["prism/models/registration.py", "prism/modules/prompt/prompt_queried_aggregation.py", "prism/modules/registration/multi_scale_hypothesis_proposer.py", "prism/modules/registration/super_resolution_refinement.py", "scripts/run.py", "examples/demo.py", "examples/kitti_pair/source.npy", "examples/kitti_pair/reference.npy"]:
        assert (code / f).exists(), f

    print("OK: PRISM paper/HTML v2 + project page + official repo audit contract check (CPU only).")
    print("  arXiv 2612.11085v2 (AAAI 2027, cs.RO, 19 pages/10 figures, HTML 9 numbered tables (Table 1–3 + S1–S6)/10 figures, paper arXiv nonexclusive-distrib 1.0; NTU/Shandong/BIT); repo Ea510chan/PRISM original MIT + third-party licenses incl kNN-CUDA noncommercial/share-alike commit " + SHA + "; tree 141 entries/103 blobs/5,162,603B; snapshot root 6 + code/ 96 files/4,393,959B (excl 7 media 768,644B; 53 Python/4,318 lines/4 JSON/8 PKL/2 NPY; no weights)")
    print("  code audit: 53/53 Python AST OK; 4/4 JSON; 2/2 example NPY loaded; 8 PKL not unpickled; CUDAExtension CUDA/PyTorch3D build needs torch/CUDA (missing locally); no build/demo/inference/GPU/CUDA/CARLA; weights HF Eachan/PRISM CC BY-NC 4.0 + datasets not downloaded/unverified; no caches")
    print("  study (未实测): PQA + MHP(global/patch/point) + SRR rotation-equivariant registration; KITTI 94.95%/LaRotKITTI 80.38%/nuScenes 95.61%/LaRotNuScenes 94.05% RR at 1°/10cm (cross-dataset 92.61/77.27/91.64/91.89); >150° IR/RR 62.0/100.0; ScanNet RR 95.9/IR 95.4; runtime 0.545s nuScenes/0.524s KITTI")
    print("  no CARLA/AD/fixed-rig6V/S5/LEAD; watchlist only for LiDAR localization/registration; not policy/teacher; does not change AlignDrive→SparseDriveV2→HiP-AD order, SafeDriveVLA fallback, or S5 LEAD/CaRL teacher route; 未实测")


if __name__ == "__main__":
    main()
