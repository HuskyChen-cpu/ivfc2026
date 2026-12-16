#!/usr/bin/env python3
"""CPU-only Self-Regulated Online Adaptation paper/HTML metadata/license contract check."""
from __future__ import annotations
import json
import sys

sys.dont_write_bytecode = True
from pathlib import Path

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/self_regulated_adaptation")


def main() -> None:
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()

    assert d["model"] == "Self-Regulated Online Adaptation for End-to-End Driving"
    assert d["arxiv"] == "2612.09568"
    assert "v1" in d["version"] and "2026-12-06" in d["version"] and "cs.RO" in d["version"]
    assert "no comments/journal reference" in d["version"]
    assert "7 numbered tables/4 figures" in d["version"]
    assert "PDF 11,395KB not downloaded" in d["version"]
    assert "arXiv nonexclusive-distrib 1.0" in d["version"]
    assert "nonexclusive-distrib 1.0" in d["license"]["paper"]
    assert "no public code/repo/project page found" in d["license"]["repo"]
    assert "GitHub exact-title repository search 0" in d["license"]["repo"]
    assert len(d["authors"]) == 11 and d["authors"][0] == "Shiyu Fang" and d["authors"][-1] == "Jian Sun"
    assert "Tongji University" in d["affiliations"] and "Nanyang Technological University" in d["affiliations"]
    assert d["code"]["available"] is False and d["code"]["verified"] is False
    assert d["code"]["repo"] is None and d["code"]["commit"] is None
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    assert audit["repo_verified"] is False and audit["repo_link"] is None and audit["commit"] is None
    assert audit["paper_tables"] == 7 and audit["paper_figures"] == 4
    assert audit["paper_license"] == "arXiv nonexclusive-distrib 1.0"
    assert "2612.09568v1" in source and "未实测" in source
    assert "does not change" in abstract and "未实测" in abstract and "watchlist" in abstract.lower()

    mr = d["metrics_results"]
    assert "Mean RR 46.1% L2 / 17.9% BoxCol" in mr["nuscenes_table1"]
    assert "UniAD 0.94/0.29, 1.38/0.95, 1.26 (26.1%)/0.81 (19.8%)" in mr["nuscenes_table1"]
    assert "Mean RR 6.4% across 5 planners" in mr["navsim_table2"]
    assert "DiffusionDrive 88.08, 77.86, 78.65 (7.7%)" in mr["navsim_table2"]
    assert "Mean RR 85.2% DS / 66.7% SR / 67.8% Col" in mr["bench2drive_dev10_table3"]
    assert "DriveTransformer 55.34/30/50 -> 34.75/20/80 -> 43.22 (41.2%)/20 (0.0%)/70 (33.3%)" in mr["bench2drive_dev10_table3"]
    assert "Fog L2 83.9%/BoxCol 29.6%; Snow 47.2%/8.9%; Brightness 130.2%/26.8%; GPS (sigma 0.25m per axis) 7.8%/20.1%" in mr["disturbances_table4"]
    assert "Fixed 0.31 (2.0%)/0.12 (-11.8%)" in mr["ablations_tables5_6_7"]
    assert "dynamic 1.34/0.82" in mr["ablations_tables5_6_7"]
    assert "Ours 1.26 (26.1%)/0.81 (19.8%)" in mr["ablations_tables5_6_7"]
    assert "no dedicated Limitations section" in mr["limits"]
    assert "Bench2Drive only DEV10 10-route pilot" in mr["limits"]
    assert "no code/weights/data" in mr["limits"]
    assert "??" not in json.dumps(d, ensure_ascii=False)

    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False
    assert comp["b2d_dev10_eval"] is True and comp["b2d_004_eval"] is False
    assert comp["local_carla_run"] is False and comp["work_zone"] is False
    assert comp["code_available"] is False and comp["online_adaptation"] is True
    assert comp["self_supervised_update_proposal"] is True and comp["no_future_labels"] is True
    assert comp["s7_candidate"] is False
    assert "no public code/weights/data/project page" in comp["blockers"][1]
    assert "watchlist" in comp["s7_role"] and "does not change" in comp["s7_role"]
    assert "no S5" in comp["s5_relation"]
    assert "未实测" in d["notes"][-1]

    files = sorted(p.name for p in REPO.iterdir() if p.is_file())
    assert files == ["ABSTRACT.md", "FACTS.json", "SOURCE.md", "repo_audit.json"], files
    assert not (REPO / "code").exists()

    print("OK: Self-Regulated Online Adaptation paper/HTML metadata/license contract check (CPU only).")
    print("  arXiv 2612.09568v1 (2026-12-06, cs.RO, no comments/journal ref; HTML 7 numbered tables/4 figures; PDF 11,395KB not downloaded; paper arXiv nonexclusive-distrib 1.0; Tongji University/Nanyang Technological University; 11 authors)")
    print("  paper-only: no code/weights/checkpoint/data/repo found; GitHub exact-title search 0; snapshot 4 metadata files; no GPU/nuScenes/NAVSIM/Bench2Drive/CARLA")
    print("  method: test-time online adaptation for pretrained E2E driving models; self-supervised update proposal from replayed historical planning contexts vs observed completed ego displacement (SmoothL1 + Adam proposal d_t); Scale selects alpha relative to ordinary optimizer step via direct replay/archived train-next replay historical probes; Gate commits b_t based on historical geometric trajectory-error deterioration tolerance + current-plan change; only observed history/ego motion, no future labels/eval scores")
    print("  results (paper HTML, 未实测): nuScenes Gaussian noise mean RR 46.1% L2/17.9% BoxCol (UniAD 1.38->1.26/26.1%, BoxCol .95->.81/19.8%; ST-P3 5.28->3.94/66.5%; SparseDrive .78->.71/41.8%); NAVSIM Gaussian noise mean RR 6.4% (DiffusionDrive 88.08/77.86/78.65/7.7%; WoTE 4.5%; GoalFlow 9.9%; MeanFuser 5.3%; TransFuser 4.8%); Bench2Drive DEV10 DriveTransformer43.22(41.2%)/20(0%)/70(33.3%), UniAD51.81(93.9%)/20(0%)/70(20%), TCP-traj55.76(120.6%)/30(200%)/50(150%), mean RR85.2%/66.7%/67.8%; disturbances Fog83.9%/29.6%, Snow47.2%/8.9%, Brightness130.2%/26.8%, GPS7.8%/20.1%; Scale+Gate 56.9%/17.1%; dynamic1.34/.82 vs fixed; UniAD ours1.26(26.1%)/.81(19.8%) vs Tent/SAR/PALM/CONGA/DeYO")
    print("  caveats no dedicated Limitations section; simulation-only nuScenes/NAVSIM synthetic perturbations and DEV10 10-route pilot; SR recovery 0% for DriveTransformer/UniAD; requires historical replay/Adam proposal/candidate evaluation; no runtime/compute overhead; no code/weights; not S7 6V/CARLA0.9.16/B2D0.0.4/S5/LEAD; online robustness watchlist; 未实测")


if __name__ == "__main__":
    main()
