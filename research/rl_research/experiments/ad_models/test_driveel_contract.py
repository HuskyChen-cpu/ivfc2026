#!/usr/bin/env python3
"""CPU-only DriveEL paper/HTML + project-page repo metadata/license contract check."""
from __future__ import annotations
import json
import sys

sys.dont_write_bytecode = True
from pathlib import Path

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/driveel")


def main() -> None:
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()

    assert d["model"] == "DriveEL" and d["arxiv"] == "2612.01252"
    assert "v1" in d["version"] and "2026-12-01" in d["version"] and "cs.CV" in d["version"]
    assert "17 pages/9 figures/15 tables" in d["version"]
    assert "15 numbered tables (Tables 1-8 + A1-A7)/9 figures" in d["version"]
    assert "PDF 5,691KB not downloaded" in d["version"] and "CC BY 4.0" in d["version"]
    assert "CC BY 4.0" in d["license"]["paper"]
    assert "official project-page repo Ambitious-idiot/driveel-project" in d["license"]["repo"]
    assert "NO root LICENSE" in d["license"]["repo"] and "no training/inference code/weights/data" in d["license"]["repo"]
    assert len(d["authors"]) == 8 and d["authors"][0] == "Yuehao Song" and d["authors"][-1] == "Xinggang Wang"
    assert "Huazhong University of Science & Technology" in d["affiliations"]
    assert "Anyverse Dynamics" in d["affiliations"] and "Horizon Robotics" in d["affiliations"]
    assert d["code"]["available"] is False and d["code"]["verified"] is True
    assert d["code"]["repo"] == "https://github.com/Ambitious-idiot/driveel-project"
    assert d["code"]["commit"] == "d365b2af469d20aa8d4646a13d9273f86016171c"
    assert "project-page repo only" in d["code"]["release_scope"]
    assert "7,177,055B" in d["code"]["release_scope"]
    assert "no training/eval/model code" in d["code"]["release_scope"]
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    assert audit["repo_verified"] is True and audit["commit"] == "d365b2af469d20aa8d4646a13d9273f86016171c"
    assert audit["paper_tables"] == 15 and audit["paper_figures"] == 9 and audit["paper_license"] == "CC BY 4.0"
    assert "NO root LICENSE" in audit["repo_license"]
    assert "2612.01252v1" in source and "d365b2af469d20aa8d4646a13d9273f86016171c" in source and "未实测" in source
    assert "does not change" in abstract and "未实测" in abstract and "watchlist" in abstract.lower()

    mr = d["metrics_results"]
    assert "DriveEL 99.3/97.5/99.6/99.9/87.5/98.7/98.1/98.3/85.4/90.6" in mr["navsim_v2_table1"]
    assert "DriveWLA 98.8/97.8/99.7/99.9/87.4/98.8/97.8/98.4/82.5/90.1" in mr["navsim_v2_table1"]
    assert "DriveEL 66.9/97.0/61.4/96.4/60.6/53.9/83.9/54.5/29.1/11.3/44.1" in mr["hugsim_table2"]
    assert "DriveWLA 65.8/95.1/59.3/75.8/54.9/55.0/73.9/47.9/31.4/15.9/41.5" in mr["hugsim_table2"]
    assert "DriveEL 0.552/0.205/0.279" in mr["senna2_tables3_4"]
    assert "Senna-2 0.597/0.225/0.288" in mr["senna2_tables3_4"]
    assert "RS+LLM 0.584/0.217/0.308" in mr["senna2_tables3_4"]
    assert "full FS+CC+RV 0.585/0.218/0.310" in mr["ablations_tables5_6_7_8"]
    assert "SFT 87.0 -> Stage1 90.2 -> Stage1+Stage2 90.6" in mr["ablations_tables5_6_7_8"]
    assert "12.8% relative FDE reduction" in mr["ablations_tables5_6_7_8"]
    assert "training remains open-loop" in mr["limits"] and "reference trajectories" in mr["limits"]
    assert "no public code/weights" in mr["limits"] and "project-page repo no LICENSE" in mr["limits"]
    assert "??" not in json.dumps(d, ensure_ascii=False)

    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False and comp["b2d_eval"] is False
    assert comp["carla_eval"] is False and comp["work_zone"] is False and comp["code_available"] is False
    assert comp["experience_learning"] is True and comp["vla_posttraining"] is True
    assert comp["no_experience_inference"] is True and comp["iterative_context_distillation"] is True
    assert comp["s7_candidate"] is False
    assert "Project-page repo only" in comp["blockers"][1]
    assert "watchlist" in comp["s7_role"] and "does not change" in comp["s7_role"]
    assert "no S5" in comp["s5_relation"]
    assert "未实测" in d["notes"][-1]

    files = sorted(p.name for p in REPO.iterdir() if p.is_file())
    assert files == ["ABSTRACT.md", "FACTS.json", "SOURCE.md", "repo_audit.json"], files
    assert not (REPO / "code").exists()

    print("OK: DriveEL paper/HTML + project-page repo metadata/license contract check (CPU only).")
    print("  arXiv 2612.01252v1 (2026-12-01, cs.CV, comments 17 pages/9 figures/15 tables; HTML 15 numbered tables (1-8,A1-A7)/9 figures; PDF 5,691KB not downloaded; paper CC BY 4.0; no venue/journal ref; HUST/Anyverse Dynamics/Horizon Robotics)")
    print("  project-page repo Ambitious-idiot/driveel-project commit d365b2af469d20aa8d4646a13d9273f86016171c (2026-12-04; 16 entries/15 blobs; NO root LICENSE; static page only, no ML code/weights/data; source private per README); snapshot 4 metadata files; no GPU/Qwen3.5/NAVSIM/HUGSIM/Senna-2/data/CARLA")
    print("  method: experience-learning for Qwen3.5-2B driving VLA; on-policy rollouts -> failure-frame selection -> structured motion/outcome augmentation -> VLM four-part analysis -> clip consolidation (max 3/clip) -> experience-conditioned re-rollout validation; Stage1 EgSFT (mixed context rho=0.5, periodic refresh); Stage2 EI on-policy context distillation (same params student/teacher, stop-grad teacher, JSD) + iterative EgSFT/EI; final experience-free policy")
    print("  results (paper HTML, 未实测): NAVSIM-v2 navtest EPDMS90.6 (NC99.3/DAC97.5/DDC99.6/TL99.9/EP87.5/TTC98.7/LK98.1/HC98.3/EC85.4) vs DriveWLA90.1/Coworld-VLA90.0; HUGSIM zero-shot PDMS60.6/RC53.9/HD avg44.1 vs DriveWLA54.9/55.0/41.5; Senna-2 FDE0.552/ADE0.205/CR0.279% vs Senna-2 .597/.225/.288 and reward-based RS+LLM .584/.217/.308; Table5 pipeline full .585/.218/.310; Table6 Stage1 .566/Stage2 .587/both .559/+repeat .552; Table7 SFT87.0->Stage1 90.2->both90.6; Table8 experience 0.571 vs reasoning .584/reflection .582; EgSFT 12.8% FDE reduction after 8K")
    print("  caveats training open-loop even with closed-loop eval; extraction relies on reference trajectories; refresh doesn't retain knowledge across iterations; no public code/weights (project page only/no LICENSE); Qwen3.5-2B/NAVSIM v2/HUGSIM/Senna-2 not CARLA0.9.16/B2D/fixed-rig6V/S5; experience-learning/post-training watchlist; not S7/S5; 未实测")


if __name__ == "__main__":
    main()
