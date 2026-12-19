#!/usr/bin/env python3
"""CPU-only Certifying Segmentation Performance Gains / pooled-iou-margins contract check."""
from __future__ import annotations

import json
import sys
import warnings

sys.dont_write_bytecode = True
from pathlib import Path

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/pooled_iou_margins")
SHA = "0abf1cb480caeab9946919e3c5b6d2d2b445b00d"


def main() -> None:
    warnings.filterwarnings("ignore", category=SyntaxWarning)
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()
    commits = (REPO / "commits.txt").read_text()
    cpu = (REPO / "cpu_check_output.txt").read_text()

    assert d["model"].startswith("Certifying Segmentation Performance Gains Under Benchmark Reweighting / pooled-iou-margins")
    assert d["title"] == "Certifying Segmentation Performance Gains Under Benchmark Reweighting"
    assert d["arxiv"] == "2612.28719"
    ver = d["version"]
    assert "v1" in ver and "2026-12-17T13:59:42Z" in ver and "cs.CV" in ver
    assert "103 pages including supplementary material, 6 figures, 50 tables" in ver and "pooled-iou-margins/releases/tag/v2.0.0" in ver
    assert "no journal ref" in ver and "50 numbered tables (Tables 1–9 + S1–S41)/6 figures (Figures 1–4 + S1–S2)" in ver
    assert "arXiv nonexclusive-distrib 1.0" in ver and "MIT LICENSE 1,092B" in ver and SHA in ver
    assert "195 entries/171 blobs/5,580,751B" in ver and "curated snapshot root 6 + code/ 171 files/5,580,751B" in ver
    assert "exclusions none" in ver and "external benchmark datasets/models not bundled" in ver
    assert d["authors"] == ["Trong Cuong Tran", "Binh Minh Tran"]
    aff = " ".join(d["affiliations"])
    assert "University of Sydney" in aff and "Australian National University" in aff and "ttra0551@uni.sydney.edu.au" in aff
    assert "pooled-iou-margins/releases/tag/v2.0.0" in d["project_page"]
    assert "arXiv nonexclusive-distrib 1.0" in d["license"]["paper"]
    assert "MIT LICENSE 1,092B Copyright (c) 2026 Trong Cuong Tran and Binh Minh Tran" in d["license"]["repo"]
    assert "CC BY 4.0" in d["license"]["repo"] and "Cityscapes/MUSES/Foggy Driving/BDD100K" in d["license"]["repo"]
    deps = d["license"]["deps"]
    assert "Python 3.11+" in deps and "verify_release.py" in deps and "no GPU/CUDA/CARLA" in deps
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    assert "No model weights/checkpoints or benchmark images/labels bundled" in d["weights"]["available"]
    c = d["code"]
    assert c["available"] is True and c["verified"] is True
    assert c["repo"] == "https://github.com/cuongisme04/pooled-iou-margins" and c["commit"] == SHA
    rs = c["release_scope"]
    assert "main commit " + SHA in rs and "2 commits" in rs and "0 stars/0 forks/0 open issues" in rs
    assert "195 entries/171 blobs/5,580,751B" in rs and "96 Python" in rs and "24 JSON" in rs and "16 CSV" in rs
    assert "171 files/5,580,751B" in rs and "exclusions none" in rs and "no weights/benchmark data bundled" in rs
    cc = c["cpu_check"]
    assert "python3 -IB verify_release.py PASSED" in cc and "106 file checksums match" in cc
    assert "example/verify.py (8 tests 0.283s OK)" in cc and "replay/check.py (14 tests 1.502s OK)" in cc
    assert "checked 135 pairwise results, 631 eligible claims, 1,348 repeat requests and five-seed comparison" in cc
    assert "no private benchmark predictions regenerated" in cc
    assert "python3 -IB study/recount28.py PASSED" in cc and "python3 -IB replay/check.py PASSED" in cc
    assert "synthetic n=128 K=19 cap=2 doubled=53" in cc and "no __pycache__/.pyc/.pytest_cache" in cc
    assert "test_pooled_iou_margins_contract.py passes" in cc

    pipe = d["method"]["pipeline"]
    assert "Evaluates fixed predictions on a fixed benchmark of n units" in pipe
    assert "per-unit pooled mIoU" in pipe and "bounded range (e.g., factor 2 cap)" in pipe
    assert "group-share changes" in pipe and "within-group per-observation variation" in pipe
    assert "feasible counterexamples" in pipe and "paired quadratic lower bound" in pipe
    assert "first-order screen" in pipe and "positive intervals vs positive margins" in pipe
    assert "128-unit synthetic proof" in pipe and "report required gain, unit, weight cap, group restriction" in pipe
    ev = d["method"]["evaluation"]
    assert "40/135 pairwise rankings to reverse" in ev and "39 reversals" in ev and "6" in ev
    assert "50/171 leads can reverse" in ev and "25/146 positive intervals (17.1%)" in ev
    assert "120 protected/1 open" in ev and "25/155 (16.1%)" in ev
    assert "Cityscapes unrestricted 21/23/1" in ev and "MUSES 39/6/0" in ev and "Foggy Driving 34/11/0" in ev
    assert "all three 94/40/1" in ev and "fixed 94/39/2" in ev
    assert "631 passed at original weights; search refuted 254" in ev
    assert "combined controls proved 342" in ev and "paired bound added 28 guarantees across 21 pairs" in ev
    assert "additional 28/open 7" in ev
    assert "Table 7: BDD100K SegFormer B3 over B2 best control 0.71194, paired 1.42503, feasible 1.43833" in ev
    assert "COCO winner -0.57511/-0.57511/0.21883/0.27759" in ev and "Cityscapes loss change 0.14295/0.38631/0.38924" in ev
    assert "106 checksum checks" in ev and "replay/check verifies synthetic n=128/K=19/cap=2/doubled=53" in ev
    assert "original gap 2.08515292, feasible gap 1.34427105, I down 1.14333484/P down 1.34404328 with 38 positive leading minors" in ev
    en = d["method"]["evaluation_note"]
    assert "Statistical/benchmark-evaluation methodology for pooled mIoU under bounded unit reweighting" in en
    assert "not an autonomous-driving policy/planner" in en and "all paper numbers 未实测" in en
    mr = d["metrics_results"]
    assert "135 pairwise rankings (45 pairs per Cityscapes/MUSES/Foggy)" in mr["dataset"] and "all paper numbers 未实测" in mr["dataset"]
    assert "40/135 pairwise rankings reversible at 2x weight" in mr["results"]
    assert "631 eligible claims: 254 refuted, 342 controls, +28 paired across 21 pairs, 7 open" in mr["results"]
    assert "signs +7/141 (4.96%), positive margins +21/490 (4.29%)" in mr["results"]
    lim = mr["limitations"]
    assert "Decisions concern fixed predictions on recorded observations" in lim
    assert "no images/labels/checkpoints bundled" in lim and "all paper numbers 未实测" in lim
    ca = d["code_audit"]
    assert "Official repo https://github.com/cuongisme04/pooled-iou-margins verified MIT LICENSE 1,092B" in ca["repo_check"]
    assert SHA in ca["repo_check"] and "195 entries/171 blobs/5,580,751B" in ca["repo_check"]
    assert "171 files/5,580,751B" in ca["repo_check"] and "exclusions none" in ca["repo_check"]
    contents = ca["contents"]
    assert "171 files/5,580,751B" in contents and "96 Python" in contents and "replay/*" in contents
    assert "no weights/benchmark images/labels" in contents and "no .git" in contents
    tr = ca["tests_runtime"]
    assert "python3 -IB verify_release.py PASSED (106 file checksums match" in tr
    assert "example/verify 8 tests OK 0.283s" in tr and "replay/check 14 tests OK 1.502s" in tr
    assert "no __pycache__/.pyc/.pytest_cache in snapshot" in tr and "test_pooled_iou_margins_contract.py passes" in tr
    ln = ca["license_note"]
    assert "Paper arXiv nonexclusive-distrib 1.0" in ln and "repo MIT LICENSE 1,092B" in ln
    assert "CC BY 4.0" in ln and "Cityscapes/MUSES/Foggy Driving" in ln
    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False and comp["b2d_eval"] is False
    assert comp["carla_eval"] is False and comp["work_zone"] is False
    assert comp["code_available"] is True and comp["weights_downloaded"] is False
    assert comp["s5_relevant"] is False and comp["s7_candidate"] is False
    assert "Benchmark-evaluation/statistical certification methodology" in comp["blockers"][0]
    assert "No model weights/benchmark images/labels/checkpoints bundled" in comp["blockers"][1]
    assert "Decisions apply to fixed predictions on recorded observations" in comp["blockers"][2]
    assert "All paper numbers 未实测" in comp["blockers"][3]
    assert "watchlist only" in comp["s7_role"].lower() and "segmentation benchmark evaluation robustness/certification under bounded reweighting" in comp["s7_role"]
    assert "does not change" in comp["s7_role"].lower() and "AlignDrive→SparseDriveV2→HiP-AD order" in comp["s7_role"]
    assert "SafeDriveVLA fallback" in comp["s7_role"] and "S5 LEAD/CaRL teacher route" in comp["s7_role"]
    assert "watchlist only" in comp["s5_relation"].lower()
    assert d["unmeasured"] == "未实测" and any("未实测" in n for n in d["notes"])

    assert audit["arxiv"] == "2612.28719v1" and audit["paper_date"] == "2026-12-17"
    assert audit["paper_tables"] == 50 and audit["paper_figures"] == 6
    assert audit["paper_html_tables"] == 50 and audit["paper_html_figures"] == 6
    assert audit["paper_main_tables"] == 9 and audit["paper_supp_tables"] == 41
    assert audit["paper_main_figures"] == 4 and audit["paper_supp_figures"] == 2
    assert audit["paper_license"] == "arXiv nonexclusive-distrib 1.0"
    assert "103 pages including supplementary material, 6 figures, 50 tables" in audit["paper_comments"]
    assert "no journal ref" in audit["paper_comments"] and "cs.CV" in audit["paper_venue"]
    assert audit["authors"] == d["authors"]
    aa = " ".join(audit["affiliations"])
    assert "University of Sydney" in aa and "Australian National University" in aa
    assert "pooled-iou-margins/releases/tag/v2.0.0" in audit["project_page"]
    assert audit["repo_link"] == c["repo"] and audit["repo_verified"] is True and audit["commit"] == SHA
    rs2 = audit["repo_status"]
    assert "MIT LICENSE 1,092B" in rs2 and SHA in rs2 and "2 commits" in rs2
    assert "195 entries/171 blobs/5,580,751B" in rs2 and "171 files/5,580,751B" in rs2
    assert audit["weights_verified"] is False and audit["weights_downloaded"] is False
    assert audit["dataset_verified"] is False and audit["dataset_downloaded"] is False
    lc = audit["local_code_check"]
    assert "python3 -IB verify_release.py PASSED" in lc and "106 file checksums" in lc
    assert "replay/check.py PASSED" in lc and "no caches" in lc and "test_pooled_iou_margins_contract.py passes" in lc
    assert "2612.28719v1" in abstract and "2612.28719v1" in source
    assert "未实测" in abstract and "未实测" in source and "未实测" in audit["notes"]
    assert "does not change" in abstract.lower() and "does not change" in source.lower()
    assert "171 files/5,580,751B" in abstract and "171 files/5,580,751B" in source
    assert "https://github.com/cuongisme04/pooled-iou-margins" in commits and "MIT LICENSE 1,092B" in commits
    assert "audited_commit: " + SHA in commits and "2 commits" in commits
    assert "195 entries / 171 blobs / 5,580,751B" in commits
    assert "curated snapshot: root 6 + code/ 171 files / 5,580,751B" in commits
    assert "exclusions: none" in commits
    assert "commits (2 total; latest first):" in commits and SHA in commits and "Release the fixed-benchmark reweighting checks" in commits
    assert "verify_release.py (python3 -IB): PASSED" in cpu and "106 file checksums match" in cpu
    assert "replay/check.py: VERIFIED synthetic, n=128, K=19, cap=2, doubled=53" in cpu
    assert "no __pycache__/.pyc/.pytest_cache in snapshot" in cpu

    root_files = sorted(p.name for p in REPO.iterdir() if p.is_file())
    assert root_files == ["ABSTRACT.md", "FACTS.json", "SOURCE.md", "commits.txt", "cpu_check_output.txt", "repo_audit.json"], root_files
    assert sorted(p.name for p in REPO.iterdir()) == ["ABSTRACT.md", "FACTS.json", "SOURCE.md", "code", "commits.txt", "cpu_check_output.txt", "repo_audit.json"]
    code = REPO / "code"
    code_files = [p for p in code.rglob("*") if p.is_file()]
    assert len(code_files) == 171 and sum(p.stat().st_size for p in code_files) == 5580751
    assert len([p for p in code_files if p.suffix == ".py"]) == 96
    assert len([p for p in code_files if p.suffix == ".json"]) == 24
    assert len([p for p in code_files if p.suffix == ".md"]) == 17
    assert len([p for p in code_files if p.suffix == ".csv"]) == 16
    assert len([p for p in code_files if p.suffix == ".tex"]) == 5
    assert not any(p.suffix.lower() in {".png", ".jpg", ".jpeg", ".gif", ".webp", ".mp4", ".pt", ".pth", ".safetensors", ".ckpt", ".bin", ".onnx"} for p in code_files)
    assert not (code / ".git").exists()
    assert not any(REPO.rglob("__pycache__")) and not any(REPO.rglob("*.pyc")) and not any(REPO.rglob(".pytest_cache"))
    lic = (code / "LICENSE").read_text()
    assert "MIT License" in lic and "Trong Cuong Tran and Binh Minh Tran" in lic
    notice = (code / "v2/NOTICE.md").read_text()
    assert "MIT" in notice and "Creative Commons Attribution 4.0" in notice and "Cityscapes" in notice
    for f in ["v2/verify_release.py", "v2/study/recount28.py", "v2/replay/check.py", "v2/example/verify.py", "v2/NOTICE.md", "v2/VERIFY.md", "verify.py", "synthetic/test_bracket.py"]:
        assert (code / f).exists(), f

    print("OK: Certifying Segmentation Performance Gains / pooled-iou-margins contract check (CPU only).")
    print("  arXiv 2612.28719v1 (2026-12-17, cs.CV, 103 pages/6 figures/50 tables, HTML 50 numbered tables/6 figures, paper arXiv nonexclusive-distrib 1.0; University of Sydney/ANU); repo cuongisme04/pooled-iou-margins MIT LICENSE 1,092B commit " + SHA + "; tree 195 entries/171 blobs/5,580,751B; snapshot root 6 + code/ 171 files/5,580,751B (exclusions none; 96 Python/24 JSON/17 MD/16 CSV/5 TeX; no weights/benchmark data)")
    print("  CPU-only verification: verify_release.py PASSED (106 checksums; 8 tests 0.283s; 14 tests 1.502s; 135 pairwise/631 claims/1,348 requests/five-seed; no private predictions regenerated); recount28.py PASSED; replay/check.py PASSED (synthetic n=128/K=19/cap=2/doubled=53; I=1.14333484/P=1.34404328); no GPU/CUDA/CARLA; no caches")
    print("  study (未实测): 40/135 rankings reversible at 2x; fixed group shares 39; group-only 6; 631 eligible claims: 254 refuted/342 controls/+28 paired on 21 pairs/7 open; BDD100K one-point 0.71194->1.42503 (feasible 1.43833); Cityscapes quarter point 0.38631/0.38924")
    print("  no CARLA/AD/fixed-rig6V/S5/LEAD; watchlist only for segmentation benchmark evaluation robustness/certification; not policy/teacher; does not change AlignDrive→SparseDriveV2→HiP-AD order, SafeDriveVLA fallback, or S5 LEAD/CaRL teacher route; 未实测")


if __name__ == "__main__":
    main()
