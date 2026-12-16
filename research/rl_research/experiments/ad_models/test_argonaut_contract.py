#!/usr/bin/env python3
"""CPU-only Argonaut paper/project-page metadata/license contract check."""
from __future__ import annotations
import json
import sys

sys.dont_write_bytecode = True
from pathlib import Path

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/argonaut")


def main() -> None:
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()

    assert d["model"] == "Argonaut" and d["arxiv"] == "2612.23374"
    assert "v1" in d["version"] and "2026-12-14" in d["version"] and "cs.CV" in d["version"] and "cs.ET" in d["version"]
    assert "39 pages" in d["version"] and "8 tables" in d["version"] and "6 figures" in d["version"]
    assert "CC BY 4.0" in d["version"]
    assert "CC BY 4.0" in d["license"]["paper"]
    assert "Coming Soon" in d["license"]["repo"] and "0" in d["license"]["repo"] and "Argoverse 2" in d["license"]["repo"]
    assert len(d["authors"]) == 5 and d["authors"][0] == "Zhijie Qiao" and d["authors"][-1] == "Henry X. Liu"
    assert any("University of Michigan" in a for a in d["affiliations"])
    assert d["code"]["available"] is False and d["code"]["verified"] is False
    assert d["code"]["repo"] is None and d["code"]["commit"] is None
    assert "paper/project-page metadata snapshot (4 files)" in d["code"]["release_scope"]
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    assert audit["repo_verified"] is False and audit["repo_link"] is None and audit["commit"] is None
    assert audit["paper_pages"] == 39 and audit["paper_tables"] == 8 and audit["paper_figures"] == 6
    assert audit["paper_license"] == "CC BY 4.0"
    assert "project_page" in audit and "michigan-traffic-lab.github.io/Argonaut" in audit["project_page"]
    assert "2612.23374v1" in source and "Coming Soon" in source and "未实测" in source
    assert "does not change" in abstract and "未实测" in abstract and "watchlist" in abstract.lower()

    mr = d["metrics_results"]
    assert "HOTA-Temporal 37.04" in mr["test_split_table4"] and "HOTA-Track 55.11" in mr["test_split_table4"]
    assert "Timestamp BA 75.50" in mr["test_split_table4"] and "Log BA 80.75" in mr["test_split_table4"]
    assert "RefProg 26.27/36.18/68.07/70.46" in mr["test_split_table4"]
    assert "Argonaut 35.62/51.34/74.35/78.75" in mr["validation_split_table5"]
    assert "Symbolic matching (1,262 pairs) 35.84/53.02/74.00/79.56" in mr["validation_split_table5"]
    assert "Visual reasoning (238 pairs) 35.06/46.98/75.26/76.64" in mr["validation_split_table5"]
    assert "Gemini-3.8-Flash 35.06/46.98/75.26/76.64 cost $27.56" in mr["table6_7_vlm_comparison"]
    assert "Claude-Sonnet-5.5 32.82/45.44/74.70/77.23 $289.97" in mr["table6_7_vlm_comparison"]
    assert "All-symbolic 34.37/50.43/67.68/71.08" in mr["table8_ablation"]
    assert "All-visual 27.00/41.23/68.22/72.43" in mr["table8_ablation"]
    assert "w/ GT perception 41.98/61.71/75.20/78.69" in mr["table8_ablation"]
    assert "$308.81" in mr["table8_ablation"] and "11" in mr["table8_ablation"]
    assert "single pathway" in mr["limits"] and "upstream perception" in mr["limits"] and "no code release" in mr["limits"]
    assert "??" not in json.dumps(d, ensure_ascii=False)

    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False and comp["carla_eval"] is False
    assert comp["work_zone"] is False and comp["code_available"] is False and comp["s7_candidate"] is False
    assert comp["scenario_mining"] is True and comp["natural_language_retrieval"] is True
    assert "watchlist" in comp["s7_role"] and "does not change" in comp["s7_role"]
    assert "no S5" in comp["s5_relation"]
    assert "未实测" in d["notes"][-1]

    files = sorted(p.name for p in REPO.iterdir() if p.is_file())
    assert files == ["ABSTRACT.md", "FACTS.json", "SOURCE.md", "repo_audit.json"], files
    assert not (REPO / "code").exists()

    print("OK: Argonaut paper/project-page metadata/license contract check (CPU only).")
    print("  arXiv 2612.23374v1 (2026-12-14, cs.CV/cs.ET; PDF 39 pages/8 tables/6 figures; CC BY 4.0; University of Michigan; AV2 Scenario Mining Challenge; no arXiv venue/comments)")
    print("  paper/project-page only: project page https://michigan-traffic-lab.github.io/Argonaut/ shows Code (Coming Soon) + demo; paper says source code upon publication; GitHub search 0 on 2026-12-16; snapshot 4 metadata files; no code/data/Argoverse/VLM/GPU/CARLA")
    print("  method: evidence-aware multimodal natural-language scenario mining: LLM query planner routes structured actor-motion/map geometry to deterministic symbolic matching over 33 atomic functions/3D tracks/HD maps (+optional BEV verification), appearance/context to VLM visual reasoning over camera windows (front/all-camera selection) with actor-to-3D-track linking; outputs matching logs/timestamps/actor tracks")
    print("  results (paper/project): test 1,500 query-log pairs Argonaut HOTA-Temporal37.04(2nd,-1.46)/HOTA-Track55.11(1st,+2.48)/TimestampBA75.50(2nd,-1.71)/LogBA80.75(1st,+1.65) vs RefProg26.27/36.18/68.07/70.46; validation1,500 RefProg21.73/30.54/66.04/67.50/Argonaut35.62/51.34/74.35/78.75/symbolic1,262pairs35.84/53.02/74.00/79.56/visual238pairs35.06/46.98/75.26/76.64; VLM238 Gemini-3.8-Flash35.06/46.98/75.26/76.64 $27.56 vs Claude-Sonnet-5.5 32.82/45.44/74.70/77.23 $289.97/GPT-6-Sol32.66/44.63/72.77/73.96 $256.22; ablation all-symbolic34.37/50.43/67.68/71.08 all-visual27.00/41.23/68.22/72.43 w/oBEV35.55/51.30/74.17/77.98 w/oCameraSel36.21/52.31/74.89/79.24 GTperception41.98/61.71/75.20/78.69 all-visual cost$308.81 11x")
    print("  caveats single pathway per query; mixed structured+visual to visual less accurate spatial/kinematic; actor grounding bounded by upstream perception; test GT hidden; code Coming Soon/not released; AV2 logs/commercial VLM APIs only; not planner/CARLA0.9.16 closed-loop/B2D/fixed-rig6V/S5/LEAD; scenario-mining/dataset-curation watchlist; not S7/S5; 未实测")


if __name__ == "__main__":
    main()
