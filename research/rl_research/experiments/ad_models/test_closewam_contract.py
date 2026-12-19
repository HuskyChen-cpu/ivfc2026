#!/usr/bin/env python3
"""CPU-only CLoSe-WAM paper/HTML v1/project-page/GitHub release metadata contract check."""
from __future__ import annotations

import json
import sys
import warnings

sys.dont_write_bytecode = True
from pathlib import Path

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/closewam")


def main() -> None:
    warnings.filterwarnings("ignore", category=SyntaxWarning)
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()

    assert d["model"].startswith("CLoSe-WAM")
    assert d["title"] == "CLoSe-WAM: Closed-Loop Self-Correction for World-Action Driving Models"
    assert d["arxiv"] == "2612.05381"
    assert "v1" in d["version"] and "2026-12-03" in d["version"] and "cs.CV" in d["version"] and "cs.RO" in d["version"]
    assert "no comments/journal ref" in d["version"] and "HTML 4 figures/5 tables" in d["version"]
    assert "PDF not downloaded" in d["version"] and "arXiv nonexclusive-distrib 1.0" in d["version"]
    assert "README/assets only" in d["version"] and "no code license" in d["version"]
    assert len(d["authors"]) == 11
    assert d["authors"][0] == "Fengcheng Yu" and d["authors"][-1] == "Vitor Campagnolo Guizilini"
    assert "University of Southern California" in " ".join(d["affiliations"])
    assert "Woven by Toyota" in " ".join(d["affiliations"]) and "Toyota Research Institute" in " ".join(d["affiliations"])
    assert "equal advising" in " ".join(d["affiliations"])
    assert d["project_page"] == "https://ffengc.github.io/CLoSe-WAM/"
    assert "arXiv nonexclusive-distrib 1.0" in d["license"]["paper"]
    lic = d["license"]["repo"]
    assert "license None" in lic and "README.md and 7 media assets" in lic and "5 GIF + 2 PNG" in lic
    deps = d["license"]["deps"]
    assert "Cosmos 3" in deps and "4B/16B" in deps and "NavSafe v0.1.0" in deps and "Navhard-CL" in deps
    assert "DreamStream" in deps and "no code/weights/requirements" in deps
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    w = d["weights"]["available"]
    assert "No weights/checkpoints/code in repo" in w and "README-only" in w and "no checkpoints/weights" in w
    assert d["code"]["available"] is False and d["code"]["verified"] is False
    assert d["code"]["repo"] == "https://github.com/ffengc/CLoSe-WAM"
    assert d["code"]["commit"] == "b431001f365f165bfe8eca39121886354d22aad4"
    rs = d["code"]["release_scope"]
    assert "b431001f365f165bfe8eca39121886354d22aad4" in rs and "2026-12-11T22:14:20Z" in rs
    assert "created 2026-12-04T03:28:21Z" in rs and "API size 41,174KB" in rs and "license None" in rs
    assert "tree 9 entries/8 blobs/19,265,895B raw" in rs and "README.md 6,454B + 5 GIFs + 2 PNGs" in rs
    assert "snapshot 4 metadata files only" in rs and "no code/ or cpu_check_output.txt" in rs
    assert "4 metadata files only" in d["code"]["cpu_check"] and "no GPU/CUDA/CARLA" in d["code"]["cpu_check"]

    assert audit["arxiv"] == "2612.05381v1" and audit["paper_date"] == "2026-12-03"
    assert audit["paper_tables"] == 5 and audit["paper_figures"] == 4
    assert audit["paper_html_tables"] == 5 and audit["paper_html_figures"] == 4
    assert audit["paper_license"] == "arXiv nonexclusive-distrib 1.0"
    assert audit["authors"] == d["authors"] and audit["project_page"] == d["project_page"]
    assert audit["repo_link"] == d["code"]["repo"] and audit["repo_verified"] is True and audit["commit"] == d["code"]["commit"]
    assert "No root LICENSE" in audit["repo_license"] and "license None" in audit["repo_license"]
    assert audit["weights_verified"] is False and audit["weights_downloaded"] is False
    assert audit["dataset_verified"] is False and audit["dataset_downloaded"] is False
    assert "No code/ or cpu_check_output.txt" in audit["local_code_check"]
    assert "2612.05381v1" in source and "2612.05381" in abstract
    assert "未实测" in source and "未实测" in abstract and "未实测" in audit["notes"]
    assert d["unmeasured"] == "未实测" and any("未实测" in n for n in d["notes"])
    assert "does not change" in source.lower() and "does not change" in abstract.lower()

    pipe = d["method"]["pipeline"]
    assert "slow-loop training correction" in pipe and "privileged rule-based teacher" in pipe
    assert "D_rec" in pipe and "counterfactual" in pipe and "event/twin" in pipe
    assert "K=4" in pipe and "m=clip(1/g,1,2.5)" in pipe and "only strengthens" in pipe

    mr = d["metrics_results"]
    assert "NavSafe v0.1.0" in mr["dataset"] and "280 closed-loop scenarios" in mr["dataset"]
    assert "Navhard-CL" in mr["dataset"] and "421" in mr["dataset"] and "no CARLA0.9.16/Bench2Drive0.0.4" in mr["dataset"]
    t1 = mr["table1_navsafe"]
    assert "CLoSe-WAM 4B 70.99 (+27.3)" in t1 and "CLoSe-WAM 16B 75.78 (+25.7)" in t1
    assert "Base WAM 16B 50.05" in t1 and "SparseDriveV2 65.26" in t1
    assert "success rate 15.4%" in t1 or "SR 15.4%" in t1
    assert "CLoSe-WAM 16B 64.58/74.81/86.70" in mr["table2_navhard"]
    assert "Closed-loop recovery demonstrations" in mr["table3_recovery"] and "55.5/37.1%" in mr["table3_recovery"]
    assert "89% for base WAM vs 13%" in mr["table3_recovery"]
    assert "Events with twin scenes (ours) 53.0/71.5/46.4" in mr["table4_counterfactual"]
    assert "34%" in mr["table4_counterfactual"] and "2%" in mr["table4_counterfactual"]
    assert "+16.9" in mr["table5_calibration"] and "+14.3" in mr["table5_calibration"] and "108->49" in mr["table5_calibration"]
    lim = mr["limitations"]
    assert "No dedicated Limitations section" in lim and "single seed" in lim and "7 s/9.5 s" in lim
    assert "m_max=2.5" in lim and "cannot weaken oversteer" in lim and "no code/weights/checkpoints" in lim
    assert "no CARLA0.9.16/B2D0.0.4" in lim

    ca = d["code_audit"]
    assert "GitHub ffengc/CLoSe-WAM" in ca["repo_check"] and "b431001f" in ca["repo_check"]
    assert "README.md 6,454B" in ca["repo_check"] and "navsafe_*.gif (3)" in ca["repo_check"] and "push_*.gif (2)" in ca["repo_check"]
    assert ca["contents"].startswith("Snapshot 4 metadata files only")
    assert "excluded 7 assets" in ca["contents"] and "no code/weights/checkpoints/license" in ca["contents"]
    assert "license None" in ca["license_note"] and "no code/weights/data released" in ca["license_note"]

    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False and comp["b2d_eval"] is False
    assert comp["carla_eval"] is False and comp["work_zone"] is False and comp["code_available"] is False
    assert comp["weights_downloaded"] is False and comp["s5_relevant"] is False and comp["s7_candidate"] is False
    assert "No public implementation code/weights/checkpoints" in comp["blockers"][0]
    assert "Cosmos 3 base WAMs" in comp["blockers"][1] and "Navhard-CL/DreamStream" in comp["blockers"][1]
    assert "not CARLA0.9.16/Bench2Drive0.0.4" in comp["blockers"][2]
    assert "m<=2.5" in comp["blockers"][3] and "single-seed" in comp["blockers"][3]
    assert "watchlist only" in comp["s7_role"].lower() and "does not change" in comp["s7_role"].lower()
    assert "watchlist only" in comp["s5_relation"].lower()

    root_files = sorted(p.name for p in REPO.iterdir() if p.is_file())
    assert root_files == ["ABSTRACT.md", "FACTS.json", "SOURCE.md", "repo_audit.json"], root_files
    assert sorted(p.name for p in REPO.iterdir()) == root_files
    assert not (REPO / "code").exists() and not (REPO / "cpu_check_output.txt").exists()

    print("OK: CLoSe-WAM paper/HTML v1/project-page/GitHub release metadata contract check (CPU only).")
    print("  arXiv 2612.05381v1 (2026-12-03, cs.CV+cs.RO, no comments/journal ref, HTML 4 figures/5 tables, PDF not downloaded, paper arXiv nonexclusive-distrib 1.0; 11 authors Fengcheng Yu/Dhruv Parikh/Thang Vu/Maulik Bhatt/Yu Zeng/Junjie Ye/Igor Vasiljevic/Rowan Thomas McAllister/Charles C Ochoa/Yue Wang/Vitor Campagnolo Guizilini; USC/Woven by Toyota/Toyota Research Institute; equal advising)")
    print("  official project page https://ffengc.github.io/CLoSe-WAM/ links arXiv/PDF/Code/BibTeX only; GitHub ffengc/CLoSe-WAM main commit b431001f365f165bfe8eca39121886354d22aad4 (2026-12-11T22:14:20Z; created 2026-12-04T03:28:21Z; API 41,174KB; 1 star/0 forks; license None; 2 commits; 0 releases; tree 9 entries/8 blobs/19,265,895B raw = README 6,454B + 5 GIF +2 PNG assets) is README/media only, no code/weights/checkpoints/license; snapshot 4 metadata files only (no code/ or cpu_check_output.txt)")
    print("  method: base Cosmos 3 WAM 4B/16B trained NAVSIM navtrain; slow loop round1 closed-loop recovery demos in reconstructed simulator (WAM drives 1-3s then privileged rule-based teacher takes over; plan+rendered-video targets; episodes 7s; exact waypoint execution); round2 counterfactual event/twin pairs (lead brakes/cuts in/pulls out vs twin continues; teacher no future event script; t>=t_h and t>t_e; episodes9.5s); each round 10k steps; D_rec 5,475/274 scenes, D_pair1,882/101 for4B; fast loop fits g over K=4 valid intervals (a_k=atan2(y2,x2), turn>=.5deg, g>=.3), scales lateral y by m=clip(1/g,1,2.5), no retraining/controller model, only strengthens turn")
    print("  results (paper HTML v1, 未实测): Table I NavSafe v0.1.0 280 scenarios/28 event types: Base4B 43.67 -> CLoSe-WAM4B 70.99 (+27.3), Base16B 50.05 -> CLoSe-WAM16B 75.78 (+25.7); SR 15.4%->55.6%/28.2%->60.7%; comparisons LTF53.04/DrivoR64.74/SparseDriveV2 65.26/GTRS SimScale73.54/SimWAM57.53; Table II Navhard-CL 421 DreamStream CLoSe-WAM16B64.58/74.81/86.70 vs Base62.16/73.50/85.51; Table III recovery demos55.5/37.1% vs base43.7/15.4%/teacher42.6/offline41.7/plan-only52.5, 70 pushes remaining offset89% vs13%; Table IV twins53.0/71.5/46.4 vs no-event44.8/no-twin45.3, false slow34% vs2%; Table V calibration +4.0/+16.9/+14.3 for base/recovery/counterfactual, LTF+5.0/DrivoR+6.5/SimWAM+14.2; turn completion52%->93%, off-road108->49")
    print("  caveats: no dedicated Limitations section; NavSafe v0.1.0/Navhard-CL 421 only; base WAMs/ablations/Navhard-CL single seed; reconstructed simulator short 7s/9.5s episodes/exact waypoint execution/privileged teacher current states no future event script/single actor pair; fast loop linear heading gain K=4 m<=2.5 only scales lateral y cannot weaken oversteer/fix bad plan; no implementation code/weights/checkpoints/license, no compute/GPU/latency, no real vehicle/adverse weather/safety cert; no CARLA0.9.16/B2D0.0.4/fixed-rig6V/S5/LEAD; S7/S5 closed-loop WAM self-correction watchlist; not deployable policy/teacher; does not change AlignDrive->SparseDriveV2->HiP-AD order, SafeDriveVLA fallback, or S5 LEAD/CaRL teacher route; 未实测")


if __name__ == "__main__":
    main()
