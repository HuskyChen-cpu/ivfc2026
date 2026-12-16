#!/usr/bin/env python3
"""CPU-only GGDriver paper/HTML metadata/license contract check."""
from __future__ import annotations
import json
import sys

sys.dont_write_bytecode = True
from pathlib import Path

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/ggdriver")


def main() -> None:
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()

    assert d["model"] == "GGDriver" and d["arxiv"] == "2611.27330"
    assert "v1" in d["version"] and "2026-11-20" in d["version"] and "cs.AI" in d["version"]
    assert "14 pages/3 figures/7 tables" in d["version"] and "7 numbered tables/3 figures" in d["version"]
    assert "PDF 20,909KB not downloaded" in d["version"]
    assert "CC BY 4.0" in d["version"]
    assert "CC BY 4.0" in d["license"]["paper"]
    assert "no public repo/project page/code/checkpoint found" in d["license"]["repo"]
    assert len(d["authors"]) == 7 and d["authors"][0] == "Jiawei Sun" and d["authors"][-1] == "Michael Bi Mi"
    assert "not listed in arXiv abs/HTML" in d["affiliations"][0]
    assert d["code"]["available"] is False and d["code"]["verified"] is False
    assert d["code"]["repo"] is None and d["code"]["commit"] is None
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    assert audit["repo_verified"] is False and audit["repo_link"] is None and audit["commit"] is None
    assert audit["paper_pages"] is None and audit["paper_tables"] == 7 and audit["paper_figures"] == 3
    assert audit["paper_license"] == "CC BY 4.0"
    assert "2611.27330v1" in source and "GGDriver" in source and "未实测" in source
    assert "does not change" in abstract and "未实测" in abstract and "watchlist" in abstract.lower()

    mr = d["metrics_results"]
    assert "RFS 8.110, 5s ADE 2.682, 3s ADE 1.213" in mr["wod_e2e_table1"]
    assert "DrivoR reproduction 7.783/2.956/1.265" in mr["wod_e2e_table1"]
    assert "98.9/99.0/96.3/100/91.5/94.2" in mr["navsim_v1_table2"]
    assert "48.6; DrivoR round 48.3; ZTRS (RL) 48.1" in mr["navsim_v2_table3"]
    assert "DS 72.18, SR 45.00%" in mr["bench2drive_table4"]
    assert "DriveTransformer 63.46/35.01" in mr["bench2drive_table4"]
    assert "glance only 7.87/88.21" in mr["gaze_ablation_table5"]
    assert "both path gaze 8.07/94.20" in mr["gaze_ablation_table5"]
    assert "random same-count patches 7.71/83.23" in mr["gaze_ablation_table5"]
    assert "50.9 EPDMS (+2.6)" in mr["cross_representation_table6"]
    assert "68.9ms (+12.4ms, +22% latency)" in mr["cost_table7"]
    assert "89 MiB" in mr["cost_table7"] and "no public code/weights" in mr["limits"]
    assert "??" not in json.dumps(d, ensure_ascii=False)

    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False
    assert comp["b2d_eval"] is True and comp["b2d_004_eval"] is False and comp["work_zone"] is False
    assert comp["code_available"] is False and comp["perception_free_planner"] is True
    assert comp["path_aligned_evidence"] is True and comp["camera_calibration_required"] is True
    assert comp["s7_candidate"] is False
    assert "no code/weights" in comp["blockers"][1]
    assert "watchlist" in comp["s7_role"] and "does not change" in comp["s7_role"]
    assert "no S5" in comp["s5_relation"]
    assert "未实测" in d["notes"][-1]

    # repo_audit also carries the paper-only and JSON fields
    assert audit["paper_license"] == "CC BY 4.0" and audit["paper_tables"] == 7
    assert "no code snapshot" in audit["local_code_check"]

    files = sorted(p.name for p in REPO.iterdir() if p.is_file())
    assert files == ["ABSTRACT.md", "FACTS.json", "SOURCE.md", "repo_audit.json"], files
    assert not (REPO / "code").exists()

    print("OK: GGDriver paper/HTML metadata/license contract check (CPU only).")
    print("  arXiv 2611.27330v1 (2026-11-20, cs.AI, comments 14 pages/3 figures/7 tables; HTML 7 tables/3 figures; PDF 20,909KB not downloaded; paper CC BY 4.0; no venue/journal ref; affiliations not rendered)")
    print("  paper-only: no code/weights/checkpoint/data/repo found; GitHub exact-title search 0; snapshot 4 metadata files; no GPU/WOD-E2E/NAVSIM/B2D/CARLA run")
    print("  method: perception-free DINOv2 ViT-S/14+LoRA planner; 4 cameras, G=4 block grid, L=L_s=4 decoder/scorer, M=64 hypotheses, 3m corridor projected into camera views for path-aligned patch evidence; glance creates hypotheses, gaze refines and scorer re-projects/ranks; pure IL/no language/world/reward model/perception labels; camera calibration + trajectory only")
    print("  results (paper HTML, 未实测): WOD-E2E RFS8.110/5s ADE2.682 vs DriveMA8.075/RAP8.043; NAVSIM-v1 PDMS94.2 vs DrivoR93.1/DriveSuprim93.5/RAP-DINO93.8; NAVSIM-v2 navhard EPDMS48.6 vs DrivoR48.3/ZTRS48.1 (DrivoR registers glance 50.9); Bench2Drive 220 routes DS72.18/SR45.00% vs DriveTransformer63.46/35.01%; gaze ablation glance7.87/88.21 -> both8.07/94.20 (random7.71/83.23/all64 7.98/90.15); cost +12.8M params/+12.4ms/+89MiB")
    print("  caveats along-path gaze only/off-path cues via coarse tokens/needs calibration/closed-loop simulation only/4 cameras not fixed-rig 6V/no code/affiliations unavailable; planner-architecture/perception-free evidence-gating watchlist; not S7/S5; 未实测")


if __name__ == "__main__":
    main()
