#!/usr/bin/env python3
"""CPU-only Robust Collaborative Perception thesis + PIB repo code audit contract check."""
from __future__ import annotations

import json
import sys
import warnings

sys.dont_write_bytecode = True
from pathlib import Path

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/pib_collab_perception")
SHA = "785897c6176464535c3207a7ed4d0514839b163f"


def main() -> None:
    warnings.filterwarnings("ignore", category=SyntaxWarning)
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()
    commits = (REPO / "commits.txt").read_text()
    cpu = (REPO / "cpu_check_output.txt").read_text()

    assert d["model"].startswith("Robust Collaborative Perception for Smart Cities and Low-Altitude Economy")
    assert d["title"] == "Robust Collaborative Perception for Smart Cities and Low-Altitude Economy"
    assert d["arxiv"] == "2612.29032"
    ver = d["version"]
    assert "v1" in ver and "Submitted on 3 Oct 2026" in ver and "April 2026" in ver
    assert "cs.NI primary + cs.RO" in ver and "Zhengru Fang's PhD thesis at City University of Hong Kong" in ver
    assert "no journal ref" in ver and "HTML 9 tables/50 numbered figures" in ver
    assert "CC BY 4.0" in ver and SHA in ver and "root 6 + code/ 54 files/240,925B" in ver
    assert "PIB chapter code only" in ver and "no PACP/R-ACP/O-VIB code" in ver
    assert d["authors"] == ["Zhengru Fang"]
    aff = " ".join(d["affiliations"])
    assert "City University of Hong Kong" in aff and "April 2026" in aff
    assert "Prof. Yuguang Fang" in aff and "no author email" in aff
    pp = d["project_page"]
    assert "https://github.com/fangzr/PIB-Prioritized-Information-Bottleneck-Framework" in pp
    assert "Apache-2.0" in pp and SHA in pp and "demo URL = same repo" in pp
    assert "no full-thesis code/weights/data URL" in pp and "no dataset URL for O-VIB" in pp
    assert "snapshot root 6 + code/ 54 files/240,925B" in pp
    assert "CC BY 4.0" in d["license"]["paper"]
    assert "Apache-2.0" in d["license"]["repo"] and "LICENSE 11,357B" in d["license"]["repo"] and SHA in d["license"]["repo"]
    deps = d["license"]["deps"]
    assert "Python 3.7.12" in deps and "PyTorch 1.10.0" in deps and "kornia 0.6.1" in deps
    assert "Wildtrack" in deps and "Jetson Orin Nano 4GB" in deps and "RTX 5000 Ada" in deps
    assert "local torch/torchvision/kornia missing" in deps and "no CARLA/GPU/CUDA/Wildtrack run" in deps
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    assert "No weights/checkpoints provided" in d["weights"]["available"] and "MultiviewDetector.pth" in d["weights"]["available"]
    c = d["code"]
    assert c["available"] is True and c["verified"] is True
    assert c["repo"] == "https://github.com/fangzr/PIB-Prioritized-Information-Bottleneck-Framework" and c["commit"] == SHA
    rs = c["release_scope"]
    assert "Apache-2.0 LICENSE 11,357B" in rs and "42 commits" in rs and "18 stars/1 fork" in rs
    assert "74 blobs/133,101,316B" in rs and "54 files/240,925B" in rs and "49 Python/4,823 lines" in rs
    assert "Demo/ 9 files/131,488,399B" in rs and "Figure/ 6 images/1,341,252B" in rs and "5 .DS_Store/30,740B" in rs
    assert "no weights/datasets in repo" in rs and "PIB chapter code only" in rs and "no PACP/R-ACP/O-VIB code" in rs
    cc = c["cpu_check"]
    assert "49/49 Python AST parse OK (4,823 lines)" in cc
    assert "UCB import+smoke OK" in cc and "select_arms(zeros(7))->[2,3,4,5,6]" in cc
    assert "counts_sum=5.0 values_sum=-25.0" in cc and "calculate_reward(-5.0,0.4,0.7)=-100" in cc
    assert "local torch/torchvision/kornia missing" in cc and "main training/inference not run" in cc
    assert "no Wildtrack/CARLA/GPU/CUDA run" in cc and "no __pycache__/.pyc/.pytest_cache" in cc

    assert audit["arxiv"] == "2612.29032v1" and "2026-10-03" in audit["paper_date"] and "April 2026" in audit["paper_date"]
    assert audit["paper_tables"] == 9 and audit["paper_figures"] == 50
    assert audit["paper_html_tables"] == 9 and audit["paper_html_figures"] == 50
    assert audit["paper_license"] == "CC BY 4.0"
    assert "Zhengru Fang's PhD thesis at City University of Hong Kong" in audit["paper_comments"]
    assert "no journal ref" in audit["paper_comments"] and "9 tables/50 numbered figures" in audit["paper_comments"]
    assert "cs.NI primary + cs.RO" in audit["paper_venue"] and "no journal ref" in audit["paper_venue"]
    assert audit["authors"] == d["authors"] and "City University of Hong Kong" in " ".join(audit["affiliations"])
    assert "PIB chapter GitHub repo" in audit["project_page"]
    assert audit["repo_link"] == c["repo"] and audit["repo_verified"] is True and audit["commit"] == SHA
    rs2 = audit["repo_status"]
    assert "Apache-2.0" in rs2 and SHA in rs2 and "42 commits" in rs2 and "18 stars/1 fork" in rs2
    assert "74 blobs/133,101,316B" in rs2 and "54 files/240,925B" in rs2 and "no PACP/R-ACP/O-VIB code" in rs2
    assert "Apache-2.0" in audit["repo_license"] and "CC BY 4.0" in audit["repo_license"]
    assert audit["weights_verified"] is False and audit["weights_downloaded"] is False
    assert audit["dataset_verified"] is False and audit["dataset_downloaded"] is False
    lc = audit["local_code_check"]
    assert "54 files/240,925B" in lc and "49/49 Python AST OK" in lc and "UCB import+smoke OK" in lc
    assert "local torch/torchvision/kornia missing" in lc and "no Wildtrack/CARLA/GPU/CUDA run" in lc
    assert "no caches" in lc and "test_pib_collab_perception_contract.py passes" in lc
    assert "2612.29032v1" in source and "2612.29032" in abstract
    assert "未实测" in source and "未实测" in abstract and "未实测" in audit["notes"]
    assert d["unmeasured"] == "未实测" and any("未实测" in n for n in d["notes"])
    assert "does not change" in source.lower() and "does not change" in abstract.lower()
    assert "CC BY 4.0" in abstract and "CC BY 4.0" in source and "Apache-2.0" in abstract and "Apache-2.0" in source

    pipe = d["method"]["pipeline"]
    assert "PACP" in pipe and "BEV-match" in pipe and "submodular collaborator selection" in pipe
    assert "CARLA with OpenCOOD" in pipe and "OPV2V" in pipe and "73 scenes" in pipe
    assert "11,464 frames" in pipe and "232,000" in pipe and "8.27%" in pipe and "13.60%" in pipe and "41.5%" in pipe
    assert "PIB" in pipe and "information-bottleneck" in pipe and "UCB" in pipe
    assert "EPFL Wildtrack" in pipe and "7 cameras" in pipe and "400 frames" in pipe and "40,000" in pipe and "300 pedestrians" in pipe
    assert "Jetson Orin Nano 4GB" in pipe and "RTX 5000 Ada" in pipe and "MODA" in pipe
    assert "17.8%" in pipe and "82.65%" in pipe and "766.15" in pipe and "229.34" in pipe and "37.80" in pipe
    assert "R-ACP" in pipe and "Age of Perceived Targets" in pipe and "Re-ID" in pipe
    assert "YOLOv5s" in pipe and "OSNet-x1.0" in pipe and "73+/-18 ms" in pipe
    assert "89.4%" in pipe and "25.49%" in pipe and "51.36%" in pipe and "40% packet loss" in pipe
    assert "O-VIB" in pipe and "5-camera UAV" in pipe and "CLIP ViT-B/32" in pipe
    assert "automatic relevance determination" in pipe and "split computing" in pipe
    assert "357,690 multi-view frames" in pipe and "8 representative maps" in pipe and "400x300" in pipe
    assert "Raspberry Pi 5 16GB" in pipe and "sub-10 m" in pipe and "8 KB/s" in pipe
    assert "42.1%" in pipe and "62.6%" in pipe and "95%" in pipe and "50 KB/s" in pipe
    ev = d["method"]["evaluation"]
    assert "CARLA+OpenCOOD OPV2V" in ev and "EPFL Wildtrack" in ev and "357,690-frame" in ev
    assert "IEEE ToN 2025" in ev and "IEEE JSAC 2025" in ev and "IEEE TMC 2024" in ev
    en = d["method"]["evaluation_note"]
    assert "Collaborative perception/communication PhD thesis" in en
    assert "not a CARLA closed-loop driving policy/planner" in en
    assert "no CARLA 0.9.15/0.9.16/B2D/fixed-rig 6V/S5/LEAD" in en and "未实测" in en

    mr = d["metrics_results"]
    assert "CARLA+OpenCOOD OPV2V" in mr["dataset"] and "357,690" in mr["dataset"] and "未实测" in mr["dataset"]
    assert "BEV-match" in mr["pacp"] and "+8.27%" in mr["pacp"] and "+13.60%" in mr["pacp"] and "41.5%" in mr["pacp"]
    assert "deterministic/variational IB" in mr["pib"] and "MODA up to +17.8%" in mr["pib"] and "-82.65%" in mr["pib"]
    assert "766.15" in mr["pib"] and "229.34" in mr["pib"] and "37.80" in mr["pib"]
    assert "AoPT" in mr["r_acp"] and "73+/-18 ms" in mr["r_acp"] and "+89.4%" in mr["r_acp"]
    assert "+25.49%" in mr["r_acp"] and "-51.36%" in mr["r_acp"] and "40% packet loss" in mr["r_acp"]
    assert "357,690" in mr["ovib"] and "-42.1%" in mr["ovib"] and "-62.6%" in mr["ovib"] and "95%" in mr["ovib"]
    lim = mr["limitations"]
    assert "Camera-only" in lim and "PIB repo covers Chapter 4 only" in lim and "no full-thesis code/weights/data" in lim
    assert "no CARLA0.9.15/0.9.16/B2D/fixed-rig6V/S5/LEAD" in lim and "未实测" in lim

    ca = d["code_audit"]
    assert "Thesis itself has no full code repo" in ca["repo_check"]
    assert "Apache-2.0" in ca["repo_check"] and SHA in ca["repo_check"] and "42 commits" in ca["repo_check"]
    assert "20 files/132,860,391B" in ca["repo_check"] and "no PACP/R-ACP/O-VIB code" in ca["repo_check"]
    assert "Snapshot root 6" in ca["contents"] and "code/ 54 files/240,925B" in ca["contents"]
    assert "49 Python/4,823 lines" in ca["contents"] and "excludes Demo/" in ca["contents"]
    tr = ca["tests_runtime"]
    assert "HTML 9 tables/50 numbered figures" in tr and "49/49 Python AST OK" in tr
    assert "UCB import+smoke OK" in tr and "torch/torchvision/kornia missing" in tr
    assert "no Wildtrack/CARLA/GPU/CUDA run" in tr and "no __pycache__/.pyc/.pytest_cache" in tr
    ln = ca["license_note"]
    assert "Thesis paper CC BY 4.0" in ln and "PIB repo Apache-2.0 (LICENSE 11,357B)" in ln

    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False and comp["b2d_eval"] is False
    assert comp["carla_eval"] is False and comp["work_zone"] is False
    assert comp["code_available"] is True and comp["weights_downloaded"] is False
    assert comp["s5_relevant"] is False and comp["s7_candidate"] is False
    assert "Collaborative perception/communication PhD thesis" in comp["blockers"][0]
    assert "not a driving policy" in comp["blockers"][0]
    assert "PIB chapter repo covers only Chapter 4" in comp["blockers"][1]
    assert "No CARLA 0.9.15/0.9.16,B2D,fixed-rig 6V or S5 work-zone closed-loop" in comp["blockers"][2]
    assert "No full-thesis code/weights/data" in comp["blockers"][3] and "未实测" in comp["blockers"][3]
    assert "watchlist only" in comp["s7_role"].lower() and "V2X/multi-agent collaborative perception" in comp["s7_role"]
    assert "does not change" in comp["s7_role"].lower()
    assert "AlignDrive→SparseDriveV2→HiP-AD order" in comp["s7_role"]
    assert "SafeDriveVLA fallback" in comp["s7_role"] and "S5 LEAD/CaRL teacher route" in comp["s7_role"]
    assert "watchlist only" in comp["s5_relation"].lower()

    assert "fangzr/PIB-Prioritized-Information-Bottleneck-Framework" in commits and SHA in commits
    assert "commits (42 total; latest first):" in commits and "42 commits" in commits
    assert "49/49 AST parse OK" in cpu and "no __pycache__/.pyc/.pytest_cache" in cpu

    root_files = sorted(p.name for p in REPO.iterdir() if p.is_file())
    assert root_files == ["ABSTRACT.md", "FACTS.json", "SOURCE.md", "commits.txt", "cpu_check_output.txt", "repo_audit.json"], root_files
    assert sorted(p.name for p in REPO.iterdir()) == ["ABSTRACT.md", "FACTS.json", "SOURCE.md", "code", "commits.txt", "cpu_check_output.txt", "repo_audit.json"]
    code_files = [p for p in (REPO / "code").rglob("*") if p.is_file()]
    assert len(code_files) == 54 and sum(p.stat().st_size for p in code_files) == 240925
    assert len([p for p in code_files if p.suffix == ".py"]) == 49
    assert not (REPO / "code" / "Demo").exists() and not (REPO / "code" / "Figure").exists()
    assert not any(p.name == ".DS_Store" for p in code_files)
    assert not any(REPO.rglob("__pycache__")) and not any(REPO.rglob("*.pyc")) and not any(REPO.rglob(".pytest_cache"))
    assert not (REPO / "code" / ".git").exists()

    print("OK: Robust Collaborative Perception thesis + PIB repo code audit contract check (CPU only).")
    print("  thesis arXiv 2612.29032v1 (abs history Submitted on 3 Oct 2026; April 2026; cs.NI+cs.RO; PhD thesis City University of Hong Kong; HTML 9 tables/50 numbered figures; paper CC BY 4.0); PIB repo fangzr/PIB-Prioritized-Information-Bottleneck-Framework Apache-2.0 commit " + SHA + "; snapshot root 6 + code/ 54 files/240,925B (49 Python/4,823 lines), exclusions 20 files/132,860,391B (Demo media/Figure images/.DS_Store)")
    print("  contributions: PACP (BEV-match priority + submodular selection; CARLA OPV2V 73 scenes/11,464 frames/>232k boxes; utility +8.27%, AP@IoU +13.60%, abstract up to +41.5%); PIB (priority IB + UCB edge selection; Wildtrack 7 cameras/400 frames@2fps/>40k boxes/>300 pedestrians; Jetson Nano 4GB/NX 16GB/P360 + RTX 5000 Ada; MODA +17.8%, comm -82.65%; encoder latency 766.15/229.34/37.80 ms); R-ACP (AoPT + Re-ID self-calibration 73+/-18 ms + loss-robust fusion; calibration +89.4%, MODA +25.49%, comm -51.36% under up to 40% packet loss); O-VIB (5-camera UAV + CLIP ViT-B/32 + orthogonal/ARD VIB + split computing; CARLA-derived 8-map 357,690 frames; sub-10 m at <10 KB/s, error -42.1% vs VIB/-62.6% vs WebP, >95% latency reduction vs JPEG/H.264/H.265)")
    print("  CPU-only audit: 49/49 Python AST OK; UCB pure-numpy import+smoke OK; local torch/torchvision/kornia missing, main training/inference not run; no Wildtrack/CARLA/GPU/CUDA/weights; PIB repo covers Chapter 4 only (no PACP/R-ACP/O-VIB code); watchlist only for V2X collaborative perception/communication; not policy/teacher; does not change AlignDrive→SparseDriveV2→HiP-AD order, SafeDriveVLA fallback, or S5 LEAD/CaRL teacher route; 未实测")


if __name__ == "__main__":
    main()
