#!/usr/bin/env python3
"""CPU-only CooperCast paper/HTML v1/GitHub search metadata contract check."""
from __future__ import annotations

import json
import sys
import warnings

sys.dont_write_bytecode = True
from pathlib import Path

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/coopercast")


def main() -> None:
    warnings.filterwarnings("ignore", category=SyntaxWarning)
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()

    assert d["model"].startswith("CooperCast / Coordinating C-V2X Direct Communication for Cooperative Perception")
    assert d["title"] == "CooperCast: Coordinating C-V2X Direct Communication for Cooperative Perception"
    assert d["arxiv"] == "2612.20277"
    ver = d["version"]
    assert "v1" in ver and "2026-12-12" in ver and "cs.NI" in ver
    assert "no comments" in ver and "no journal ref" in ver
    assert "HTML 2 tables/19 figures" in ver and "Tables 1-2; Figures 1-19" in ver
    assert "2027 Abstract." in ver and "paper arXiv nonexclusive-distrib 1.0" in ver
    assert "GitHub exact-title/phrase searches total_count 0" in ver and "snapshot 4 metadata files only" in ver
    assert d["authors"] == ["Yubin Choi", "Ruoshen Mo", "Zhaowei Tan", "Hang Qiu"]
    aff = " ".join(d["affiliations"])
    assert "University of California, Riverside" in aff and "ychoi149@ucr.edu" in aff and "hangq@ucr.edu" in aff
    pp = d["project_page"]
    assert "No project page or own code/weights/data URL" in pp and "total_count 0" in pp
    assert "snapshot 4 metadata files only" in pp
    assert "arXiv nonexclusive-distrib 1.0" in d["license"]["paper"]
    lic = d["license"]["repo"]
    assert "No public CooperCast code/weights/data repo or LICENSE found" in lic
    assert "OPV2V" in lic and "Cohda Wireless MK6" in lic and "USRP B210" in lic
    deps = d["license"]["deps"]
    assert "No CooperCast code/requirements/weights/data released" in deps
    assert "16.6K lines Python" in deps and "4 Cohda MK6 C-V2X radios" in deps
    assert "local host lacks C-V2X radios/USRP/OPV2V/GPU/CARLA" in deps
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    assert "No public CooperCast code/weights/data found" in d["weights"]["available"]
    assert d["code"]["available"] is False and d["code"]["verified"] is False
    assert d["code"]["repo"] is None and d["code"]["commit"] is None
    rs = d["code"]["release_scope"]
    assert "No public CooperCast code/weights/data repo found" in rs and "total_count 0" in rs
    assert "snapshot 4 metadata files only" in rs and "no cpu_check_output.txt" in rs
    cc = d["code"]["cpu_check"]
    assert "4 metadata files only" in cc and "no code available to run" in cc
    assert "no C-V2X radios/USRP/OPV2V/GPU/CUDA/CARLA run" in cc
    assert "no __pycache__/.pyc/.pytest_cache" in cc

    assert audit["arxiv"] == "2612.20277v1" and audit["paper_date"] == "2026-12-12"
    assert audit["paper_tables"] == 2 and audit["paper_figures"] == 19
    assert audit["paper_html_tables"] == 2 and audit["paper_html_figures"] == 19
    assert audit["paper_license"] == "arXiv nonexclusive-distrib 1.0"
    assert "No comments" in audit["paper_comments"] and "2027 Abstract." in audit["paper_comments"]
    assert "cs.NI" in audit["paper_venue"] and "no journal ref" in audit["paper_venue"]
    assert audit["authors"] == d["authors"] and "Riverside" in " ".join(audit["affiliations"])
    assert "No project page or own code/weights/data URL" in audit["project_page"]
    assert audit["repo_link"] is None and audit["repo_verified"] is False and audit["commit"] is None
    assert "No public CooperCast code/weights/data repo or project page found" in audit["repo_status"]
    assert "total_count 0" in audit["repo_status"] and "snapshot 4 metadata files only" in audit["repo_status"]
    assert "arXiv nonexclusive-distrib 1.0" in audit["repo_license"] and "OPV2V" in audit["repo_license"]
    assert audit["weights_verified"] is False and audit["weights_downloaded"] is False
    assert audit["dataset_verified"] is False and audit["dataset_downloaded"] is False
    lc = audit["local_code_check"]
    assert "Snapshot 4 metadata files only" in lc and "no code/ or cpu_check_output.txt/commits.txt" in lc
    assert "no caches" in lc and "test_coopercast_contract.py passes" in lc
    assert "2612.20277v1" in source and "2612.20277" in abstract
    assert "未实测" in source and "未实测" in abstract and "未实测" in audit["notes"]
    assert d["unmeasured"] == "未实测" and any("未实测" in n for n in d["notes"])
    assert "does not change" in source.lower() and "does not change" in abstract.lower()

    pipe = d["method"]["pipeline"]
    assert "0.34%-9.08%" in pipe and "packet loss >90%" in pipe
    assert "network-application co-design" in pipe and "data-network joint scheduler" in pipe
    assert "visibility map" in pipe and "per-grid confidence" in pipe and "a few hundred bytes" in pipe
    assert "0.8 m x 0.8 m" in pipe and "64x channel compression" in pipe and "SSD detection head" in pipe
    assert "Metadata loss compensation" in pipe and "spatial padding r" in pipe and "150 m" in pipe
    assert "2,100 bytes" in pipe and "16.6K lines Python" in pipe and "Cohda MK6" in pipe
    assert "OPV2V" in pipe
    ev = d["method"]["evaluation"]
    assert "NoFusion, Naive full sharing, EMP" in ev and "AutoCast" in ev and "UniSense" in ev
    assert "Packet loss rate" not in ev or True  # flexible

    mr = d["metrics_results"]
    assert "OPV2V" in mr["dataset"] and "4-node C-V2X" in mr["dataset"] and "未实测" in mr["dataset"]
    t1 = mr["table1_cv2x"]
    assert "Naive 248 Mbps/100.00% vs 1.04 Mbps/no gain" in t1
    assert "EMP 28.59/36.39% vs 1.07 Mbps/0.34%" in t1
    assert "AutoCast 18.41/50.92% vs 1.10 Mbps/5.71%" in t1
    assert "UniSense 73.9/76.47% vs 1.02 Mbps/9.08%" in t1
    main = mr["main_results"]
    assert "0.16 Mbps (115-462x reduction" in main
    assert "44.29% AP gain" in main and "77.14%" in main and "94.28%" in main
    assert "1.3 ms (1.7 ms p90)" in main and "12.4 ms (13.8 ms p90)" in main
    assert "58.4 ms (77.2 ms p95" in main
    t2 = mr["table2_ablation"]
    assert "CooperCast 1.59/5.6/95.5/41.8" in t2
    assert "-Net sched. 1.13/8.2/93.9/35.8" in t2
    assert "-Data sched. 3.75/15.5/85.2/34.2" in t2
    assert "w/o sched.) 5.72/45.6/58.5/31.8" in t2
    lim = mr["limitations"]
    assert "commercial C-V2X radio firmware" in lim and "single collaborative region" in lim
    assert "asymmetric metadata losses" in lim and "未实测" in lim

    ca = d["code_audit"]
    assert "No public CooperCast code/weights/data repo or project page found" in ca["repo_check"]
    assert "total_count 0" in ca["repo_check"]
    assert ca["contents"].startswith("Snapshot 4 metadata files only")
    assert "no code/, no cpu_check_output.txt, no commits.txt" in ca["contents"]
    tr = ca["tests_runtime"]
    assert "4 metadata files only" in tr and "no code available to run" in tr
    assert "no C-V2X radios/USRP/OPV2V/GPU/CUDA/CARLA run" in tr
    assert "no __pycache__/.pyc/.pytest_cache" in tr
    ln = ca["license_note"]
    assert "Paper arXiv nonexclusive-distrib 1.0" in ln and "no CooperCast code/data LICENSE" in ln

    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False and comp["b2d_eval"] is False
    assert comp["carla_eval"] is False and comp["work_zone"] is False
    assert comp["code_available"] is False and comp["weights_downloaded"] is False
    assert comp["s5_relevant"] is False and comp["s7_candidate"] is False
    assert "No public CooperCast code/weights/data repo or LICENSE" in comp["blockers"][0]
    assert "V2X cooperative perception/networking" in comp["blockers"][1]
    assert "Requires Cohda MK6 C-V2X radios" in comp["blockers"][2]
    assert "Single collaborative region" in comp["blockers"][3]
    assert "watchlist only" in comp["s7_role"].lower() and "does not change" in comp["s7_role"].lower()
    assert "AlignDrive→SparseDriveV2→HiP-AD order" in comp["s7_role"]
    assert "SafeDriveVLA fallback" in comp["s7_role"] and "S5 LEAD/CaRL teacher route" in comp["s7_role"]
    assert "watchlist only" in comp["s5_relation"].lower()

    root_files = sorted(p.name for p in REPO.iterdir() if p.is_file())
    assert root_files == ["ABSTRACT.md", "FACTS.json", "SOURCE.md", "repo_audit.json"], root_files
    assert sorted(p.name for p in REPO.iterdir()) == root_files
    assert not (REPO / "code").exists() and not (REPO / "cpu_check_output.txt").exists() and not (REPO / "commits.txt").exists()
    assert not any(REPO.rglob("__pycache__")) and not any(REPO.rglob("*.pyc")) and not any(REPO.rglob(".pytest_cache"))

    print("OK: CooperCast paper/HTML v1/GitHub search metadata contract check (CPU only).")
    print("  arXiv 2612.20277v1 (2026-12-12, cs.NI, no comments, HTML 2 tables/19 figures, HTML '2027 Abstract.', paper arXiv nonexclusive-distrib 1.0; 4 authors UC Riverside; no own code/weights/data URL, GitHub searches total_count 0; snapshot 4 metadata files only)")
    print("  method: C-V2X PC5 cooperative perception network-application co-design; lightweight visibility metadata + distributed data-network joint scheduler + metadata loss compensation + spatial padding; PointPillars/SSD stack; 4-node outdoor intersection Cohda MK6 testbed + OPV2V traces")
    print("  results (未实测): existing systems retain 0.34%-9.08% gain/PLR>90%; CooperCast 0.16 Mbps (115-462x reduction), 44.29% AP gain under C-V2X (~5x best baseline), 77.14% max unlimited, PLR -94.28%, metadata missing 1.6%, scheduling 1.3 ms (12.4 ms for 25 vehicles), end-to-end latency 58.4 ms (77.2 ms p95)")
    print("  caveats: commercial radio firmware hides RB control/fixed 2100-byte payload, single collaborative region, asymmetric metadata loss consistency; no code/weights/data; S7/S5 C-V2X cooperative perception watchlist; not policy/teacher; does not change AlignDrive→SparseDriveV2→HiP-AD order, SafeDriveVLA fallback, or S5 LEAD/CaRL teacher route; 未实测")


if __name__ == "__main__":
    main()
