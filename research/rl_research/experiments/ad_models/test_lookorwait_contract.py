#!/usr/bin/env python3
"""CPU-only Look or Wait paper/HTML metadata contract check."""
from __future__ import annotations

import json
import sys

sys.dont_write_bytecode = True
from pathlib import Path

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/lookorwait")


def main() -> None:
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()

    assert d["model"].startswith("Look or Wait")
    assert d["title"] == "Look or Wait: Dispersion-Gated Sensor Acquisition for Driving Vision-Language-Action Models"
    assert d["arxiv"] == "2612.04672"
    assert "v1" in d["version"] and "2026-12-02" in d["version"] and "cs.CV" in d["version"]
    assert "13 pages, 9 figures" in d["version"] and "7 numbered tables/9 figures" in d["version"]
    assert "PDF not downloaded" in d["version"] and "arXiv nonexclusive-distrib 1.0" in d["version"]
    assert len(d["authors"]) == 6 and d["authors"][0] == "Cigdem Kokenoz" and d["authors"][-1] == "Bing Li"
    assert "Clemson University" in " ".join(d["affiliations"])
    assert "nonexclusive-distrib 1.0" in d["license"]["paper"]
    assert "HTTP 404" in d["license"]["repo"] and "look-or-wait" in d["license"]["repo"]
    assert "Alpamayo 1.5" in d["license"]["deps"] and "A100 80GB" in d["license"]["deps"]
    assert d["code"]["available"] is False and d["code"]["verified"] is True and d["code"]["repo"] is None
    assert "404" in d["code"]["status"] and "4 metadata files" in d["code"]["release_scope"]
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    assert audit["repo_verified"] is False and "404" in audit["repo_status"]
    assert audit["paper_tables"] == 7 and audit["paper_figures"] == 9
    assert audit["paper_html_tables"] == 7 and audit["paper_html_figures"] == 9
    assert audit["paper_date"] == "2026-12-02" and audit["paper_license"] == "arXiv nonexclusive-distrib 1.0"
    assert "no code/ or cpu_check_output.txt" in audit["local_code_check"]
    assert "2612.04672v1" in source and "look-or-wait" in source
    assert "7 numbered tables/9 figures" in source and "未实测" in source and "未实测" in abstract
    assert "does not change" in source.lower() and "does not change" in abstract.lower()
    assert "2026-12-02" in abstract and "nonexclusive-distrib 1.0" in abstract

    mr = d["metrics_results"]
    assert "1.49/0.48/2.54/+1.01" in mr["table1_ade"] and "8.24/2.64/12.69/+5.60" in mr["table1_ade"]
    assert "rho=+0.33" in mr["dispersion_correlations"] and "+0.58m" in mr["dispersion_correlations"]
    assert "+1.49m" in mr["dispersion_correlations"] and "37%" in mr["dispersion_correlations"]
    assert "tau2.13m flagged30% captures43%" in mr["table2_threshold"]
    assert "closes 43%" in mr["table2_threshold"]
    assert "8.24m (1-cam) to 3.45m" in mr["camera_dose"]
    assert "86% [83%,89%]" in mr["camera_dose"] and "34% [25%,44%]" in mr["camera_dose"]
    assert "0.492m" in mr["table3_bestofk"] and "92%/96%" in mr["table3_bestofk"]
    assert "rho_err +0.24" in mr["table4_crossmodel"] and "+0.22m" in mr["table4_crossmodel"]
    assert "68%" in mr["table4_crossmodel"] and "flags26% scenes captures78%" in mr["table4_crossmodel"]
    assert "2.79/2.75/2.87" in mr["ask_tables5to7"] and "4.08/3.62/3.67" in mr["ask_tables5to7"]
    assert "do not ask" in mr["conclusion"]
    assert "3.3s/frame degraded" in mr["cost"] and "9.5s/frame full rig" in mr["cost"]
    assert "404/not released" in mr["limits"] and "CARLA0.9.16/Bench2Drive0.0.4" in mr["limits"]

    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False and comp["b2d_eval"] is False
    assert comp["carla_eval"] is False and comp["work_zone"] is False and comp["code_available"] is False
    assert comp["weights_downloaded"] is False and comp["s5_relevant"] is False and comp["s7_candidate"] is False
    assert "404" in comp["blockers"][0] and "PhysicalAI-AV" in comp["blockers"][1]
    assert "Alpamayo K=16" in comp["blockers"][2] and "no fixed-rig" in comp["blockers"][2]
    assert "watchlist" in comp["s7_role"] and "does not change" in comp["s7_role"].lower()
    assert "watchlist only" in comp["s5_relation"].lower()
    assert "未实测" in d["notes"][-1]

    root_files = sorted(p.name for p in REPO.iterdir() if p.is_file())
    assert root_files == ["ABSTRACT.md", "FACTS.json", "SOURCE.md", "repo_audit.json"], root_files
    assert sorted(p.name for p in REPO.iterdir()) == ["ABSTRACT.md", "FACTS.json", "SOURCE.md", "repo_audit.json"]
    assert not (REPO / "code").exists() and not (REPO / "cpu_check_output.txt").exists()

    print("OK: Look or Wait paper/HTML metadata contract check (CPU only).")
    print("  arXiv 2612.04672v1 (2026-12-02, cs.CV, comments 13 pages/9 figures, no journal ref, HTML 7 numbered tables/9 figures, PDF not downloaded, paper arXiv nonexclusive-distrib 1.0; 6 authors Cigdem Kokenoz/Alkim Domeke/Christopher Salas/Long Cheng/Mert D. Pesé/Bing Li; Clemson University Automotive Engineering/School of Computing)")
    print("  release: no public code/weights/data (planned github.com/cigdemkknz/look-or-wait returns HTTP 404/Not Found 2026-12-17; paper says code/audit code will be released); snapshot 4 metadata files only (no code/ or cpu_check_output.txt); no PDF/GPU/CARLA/weights/data")
    print("  method: split-half sampling dispersion (K=16 split 8/8, mean pairwise endpoint distance vs committed mean) on Alpamayo 1.5 10B (8.2B VLM+expert, 4camx4frames+1.5s ego history, 6.4s traj) PhysicalAI-AV 768 frames/179 clips (268 turning/150 pre-turn/100 mild/250 straight); 1-cam degraded vs 4-cam; partial +tele/+crosses; actions Look (acquire sensor if disp>tau), Wait (deferral risk-coverage), Ask (language test); DiffusionDrive NAVSIM navtest 790 scenes/131 logs with LiDAR; best-of-K spread-matched Gaussian null audit")
    print("  results (paper, 未实测): Table1 ADE 1-3s all 1.49/0.48/CV2.54 +1.01m, 4-6s 8.24/2.64/12.69 +5.60m; rho error +0.33/rho gain +0.26, quartile gain +0.58->+1.49m; Table2 25% budget tau2.13 flags30% captures43%, deferral closes43% risk-coverage gap; dose +tele late 3.45m vs crosses6.38m/full2.64m, tele closes86% vs crosses34%; Table3 null explains 92/96% best-of-8 gap; Table4 DiffusionDrive rho +0.24/+0.29, cap68%, LiDAR +0.22m; Ask wrong helps as much as correct on 4-cam; A100 K=16 3.3s degraded/9.5s full rig")
    print("  caveats: code planned but 404; simulated acquisition/no switching latency/cold-start; dose-response confounded with training-config familiarity; two models; open-loop ADE only, closed-loop future; trigger captures65% at50% budget vs oracle91%; pre-turn AUC .57; no CARLA0.9.16/B2D0.0.4/fixed-rig6V/S5 runtime/LEAD; S7/S5 sensor-uncertainty/active-perception watchlist; does not change AlignDrive->SparseDriveV2->HiP-AD order, SafeDriveVLA fallback, or S5 LEAD/CaRL teacher route; 未实测")


if __name__ == "__main__":
    main()
