#!/usr/bin/env python3
"""CPU-only SceneFactory-3D paper/HTML/project-site metadata contract check."""
from __future__ import annotations

import json
import sys

sys.dont_write_bytecode = True
from pathlib import Path

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/scenefactory3d")
SITE_COMMIT = "1104e2f4629e579775b9a69a384742a1ae8bc027"
PARENT_COMMIT = "c9895ca641ea9851020daf305ab8a3349b497f89"


def main() -> None:
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()

    assert d["model"].startswith("SceneFactory-3D")
    assert d["title"] == "SceneFactory-3D: Lifting 2D Traffic Scenes into 3D Physical Counterfactuals for Scalable Physically Grounded Safety Evaluation"
    assert d["arxiv"] == "2610.02874"
    assert "v2" in d["version"] and "2026-10-13" in d["version"] and "2026-10-02" in d["version"]
    assert "cs.RO + cs.MA" in d["version"] and "18 numbered tables/6 figures" in d["version"]
    assert "PDF not downloaded" in d["version"] and "CC BY 4.0" in d["version"]
    assert "SmallWorldLab/SceneFactory_3D" in d["version"] and "HTTP 404" in d["version"]
    assert len(d["authors"]) == 7 and d["authors"][0] == "Yicheng Zhu" and d["authors"][-1] == "Zilin Bian"
    assert "Rochester Institute of Technology" in d["affiliations"] and "City University of Hong Kong" in d["affiliations"]
    assert "New York University" in d["affiliations"]
    assert "CC BY 4.0" in d["license"]["paper"]
    assert "SceneFactory_3D" in d["license"]["repo"] and "404" in d["license"]["repo"] and "NO root LICENSE" in d["license"]["repo"]
    assert "older parent repo SmallWorldLab/SceneFactory" in d["license"]["repo"] and "MIT" in d["license"]["repo"]
    assert "Isaac Lab DirectRLEnv" in d["license"]["deps"] and "Newton XPBD" in d["license"]["deps"]
    assert "RTX PRO 6000 Blackwell" in d["license"]["deps"]
    assert d["code"]["available"] is False and d["code"]["verified"] is True and d["code"]["commit"] is None
    assert "SmallWorldLab/SceneFactory_3D" in d["code"]["repo"] and "HTTP 404" in d["code"]["repo"] and "unreleased" in d["code"]["repo"]
    rs = d["code"]["release_scope"]
    assert SITE_COMMIT in rs and "2026-10-24T03:30:40Z" in rs and "50 entries/40 blobs/13,566,928B" in rs
    assert "NO root LICENSE" in rs and "no simulator/training/eval code" in rs
    assert PARENT_COMMIT in rs and "178 entries/162 blobs/6,558,085B" in rs and "2x1,868,171B" in rs.replace("2×", "2x") or "1,868,171B" in rs
    assert "not the SceneFactory-3D release" in rs
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    assert "No SceneFactory-3D weights/checkpoints public" in d["weights"]["available"]
    assert d["code_audit"]["cpu_run"].startswith("CPU-only metadata check")
    assert audit["repo_verified"] is False and audit["repo_status"].startswith("code link HTTP 404")
    assert audit["paper_tables"] == 18 and audit["paper_figures"] == 6
    assert audit["paper_date"] == "2026-10-13" and audit["paper_v1_date"] == "2026-10-02"
    assert audit["paper_license"] == "CC BY 4.0"
    assert audit["site_repo"] == "SmallWorldLab/Scenefactory_3D_site" and audit["site_commit"] == SITE_COMMIT
    assert "NO root LICENSE" in audit["site_license"]
    assert PARENT_COMMIT in audit["related_repo"] and "not SceneFactory-3D" in audit["related_repo"]
    assert audit["weights_verified"] is False and audit["weights_downloaded"] is False
    assert "no code/ or cpu_check_output.txt" in audit["local_code_check"]
    assert "2610.02874v2" in source and SITE_COMMIT in source
    assert "18 numbered tables/6 figures" in source and "未实测" in source and "未实测" in abstract
    assert "does not change" in source.lower() and "does not change" in abstract.lower()
    assert "18%" in abstract and "29%" in abstract and "6–90" in abstract
    assert "18%/29%" in d["notes"][1] and "6-90pp" in d["notes"][1]
    assert "未实测" in d["notes"][-1]

    mr = d["metrics_results"]
    assert "18%" in mr["headline_results"] and "29%" in mr["headline_results"]
    assert "6-90 percentage points" in mr["headline_results"] or "6–90" in mr["headline_results"]
    assert "Frozen L0 .81/-.27/-.57/-.69/-.05/.06/16.3" in mr["headline_results"] or "Frozen L0 0.81" in mr["headline_results"]
    assert "1,024 worlds" in mr["headline_results"] and "28.4M vehicle-steps/s" in mr["headline_results"]
    assert "verified but not calibrated" in mr["limits"] and "one lane-closure geometry" in mr["limits"]
    assert "not released yet" in mr["limits"] and "no CARLA 0.9.16/B2D 0.0.4" in mr["limits"]

    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False and comp["b2d_eval"] is False
    assert comp["carla_eval"] is False and comp["work_zone"] is True and comp["code_available"] is False
    assert comp["weights_downloaded"] is False and comp["s5_relevant"] is True and comp["s7_candidate"] is False
    assert "SceneFactory_3D HTTP 404" in comp["blockers"][1] and "RTX PRO 6000 Blackwell 96GB" in comp["blockers"][2]
    assert "does not change" in comp["s7_role"] and "watchlist/reference only" in comp["s5_relation"]
    assert "not calibrated" in mr["limits"] and "unresolved" in d["unmeasured"][1]

    root_files = sorted(p.name for p in REPO.iterdir() if p.is_file())
    assert root_files == ["ABSTRACT.md", "FACTS.json", "SOURCE.md", "repo_audit.json"], root_files
    assert not (REPO / "code").exists() and not (REPO / "cpu_check_output.txt").exists()
    assert sorted(p.name for p in REPO.iterdir()) == ["ABSTRACT.md", "FACTS.json", "SOURCE.md", "repo_audit.json"]
    assert "SceneFactory-3D" in (REPO / "SOURCE.md").read_text()
    assert "1,024 matched 12-vehicle worlds" in abstract or "1,024" in abstract
    assert "18 numbered tables/6 figures" in abstract

    print("OK: SceneFactory-3D paper/HTML/project-site metadata/license contract check (CPU only).")
    print("  arXiv 2610.02874v2 (v1 2026-10-02/v2 2026-10-13, cs.RO/cs.MA, no comments/journal ref, HTML 18 numbered tables/6 figures, PDF not downloaded, paper CC BY 4.0; Yicheng Zhu/Linfeng Tian/Tianmu Zhao/Yang Chen/Fan Zuo/Tao Li/Zilin Bian; RIT/CityU HK/NYU)")
    print("  code: SmallWorldLab/SceneFactory_3D HTTP 404/unreleased (planned MIT per project site); project-site repo SmallWorldLab/Scenefactory_3D_site main commit 1104e2f4629e579775b9a69a384742a1ae8bc027 (2026-10-24T03:30:40Z; created 2026-10-02; API size 24,389KB; NO root LICENSE; tree 50 entries/40 blobs/13,566,928B static site + vehicle demo tools only); related older SmallWorldLab/SceneFactory MIT (commit c9895ca641ea9851020daf305ab8a3349b497f89; 2026-11-06; 178 entries/162 blobs/6,558,085B; 2 checkpoints) is separate parent repo, not SceneFactory-3D; snapshot 4 metadata files; no code/")
    print("  method: GPU-batched physics-grounded simulator (Isaac Lab DirectRLEnv + Newton XPBD, 240Hz physics/60Hz actuation, CUDA graphs; raycast suspension + per-wheel friction forces; spatially varying friction patches + per-world 3D heightfields + gravity + rigid contact; per-world terrain isolation; canonical routes 0.5m; matched physical counterfactuals; ~259,000 twelve-vehicle rollouts; 21 friction/grade conditions; Tier2 1,024 matched 12-vehicle worlds per condition x 3 learned families Frozen L0/L0-T/L1 preview x 4 seeds; Tier1 IDM-17/PDM-Closed-17 on 32 worlds)")
    print("  results (paper HTML, 未实测): headline discrepancy: HTML abstract/intro friction 1->0.18 passage rate -18% / driving risk +29% vs arXiv abs abstract safe-clearance share falls 6-90pp across learned policies (18-19pp classical planners); Table1 ref/Delta mu=.18/Delta mu<=.08/Delta grade: Frozen L0 .81/-.57/-.69/-.05, L0-T .87/-.49/-.70/-.03, L1 .86/-.26/-.65/-.06; IDM-17 .68/-.18, PDM-Closed 1.00/-.19; Table11 64 worlds 0.15s loop 27.0M vehicle-steps/s 0.56GB; 1,024 worlds 2.24s log/1.40s log+safety 28.4M vehicle-steps/s 8.67GB eff .95")
    print("  caveats: simulator verified not calibrated; one lane-closure geometry/one policy architecture/noise-free preview/4 seeds; simulator safety not real-road safety; code/weights unreleased; static site no root LICENSE; requires Isaac Lab/Newton/RTX PRO 6000 96GB (Python3.12/torch2.10/CUDA12.8); no CARLA0.9.16/B2D0.0.4/fixed-rig6V/S5 runtime/LEAD; S5/S7 safety-evaluation environment/counterfactual methodology watchlist; not deployable S7/S5 policy/teacher; does not change AlignDrive->SparseDriveV2->HiP-AD order, SafeDriveVLA fallback, or S5 LEAD/CaRL teacher route; 未实测")


if __name__ == "__main__":
    main()
