#!/usr/bin/env python3
"""CPU-only SAGE paper/HTML/project-site metadata/license contract check."""
from __future__ import annotations

import json
import sys

sys.dont_write_bytecode = True
from pathlib import Path

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/sage")


def main() -> None:
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()

    assert d["model"] == "SAGE (Semantic-to-Action Grounded Execution)"
    assert d["title"] == "SAGE: A hybrid vision-language and geometry framework for work-zone pathway prediction under temporary traffic control"
    assert d["arxiv"] == "2610.31835"
    assert "v2" in d["version"] and "v1 2026-10-22" in d["version"] and "v2 2026-11-05" in d["version"]
    assert "cs.CV primary + cs.RO" in d["version"] and "comments 26 pages, 9 figures, 9 tables" in d["version"]
    assert "project page" in d["version"] and "no journal ref" in d["version"]
    assert "9 numbered tables/9 figures" in d["version"]
    assert "PDF not downloaded" in d["version"] and "CC BY 4.0" in d["version"]
    assert "project-site repo only, no ML code/weights/data" in d["version"]
    assert "no journal/venue reference" in d["venue"]
    assert len(d["authors"]) == 8 and d["authors"][0] == "Jiaxi Liu" and d["authors"][-1] == "Bin Ran"
    assert "University of Wisconsin–Madison" in d["affiliations"][0]
    assert "CC BY 4.0" in d["license"]["paper"]
    assert "hhjj233/SAGE-page" in d["license"]["repo"] and "NO root LICENSE" in d["license"]["repo"]
    assert "6210575fab8d4bc48c53f8bbb42144e168eeb288" in d["license"]["repo"]
    assert "intended for release with the final publication" in d["license"]["repo"]
    assert "Qwen3-VL-4B" in d["license"]["deps"] and "2,306 ROADWork validation episodes" in d["license"]["deps"]
    assert d["code"]["available"] is False and d["code"]["verified"] is False
    assert d["code"]["repo"] is None and d["code"]["commit"] is None
    assert "paper-only + static project page repo hhjj233/SAGE-page" in d["code"]["release_scope"]
    assert "snapshot metadata-only 4 files" in d["code"]["release_scope"]
    assert "no implementation code to execute" in d["code"]["cpu_check"]
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    assert "intended for release with final publication" in d["weights"]["available"]
    assert audit["repo_verified"] is True and audit["commit"] == "6210575fab8d4bc48c53f8bbb42144e168eeb288"
    assert audit["paper_pages"] == 26 and audit["paper_tables"] == 9 and audit["paper_figures"] == 9
    assert audit["paper_date"] == "2026-11-05" and audit["paper_v1_date"] == "2026-10-22"
    assert audit["paper_license"] == "CC BY 4.0"
    assert "NO root LICENSE" in audit["repo_license"]
    assert audit["weights_verified"] is False and audit["weights_downloaded"] is False
    assert "2610.31835v2" in source and "6210575fab8d4bc48c53f8bbb42144e168eeb288" in source
    assert "9 numbered tables/9 figures" in source and "CC BY 4.0" in abstract
    assert "未实测" in source and "未实测" in abstract
    assert "does not change" in abstract.lower() and "does not change" in source.lower()
    assert "watchlist" in abstract.lower() and "watchlist" in source.lower()
    assert "??" not in json.dumps(d, ensure_ascii=False)

    mr = d["metrics_results"]
    assert "SAGE ADE 11.79px, FDE 30.49px, lateral error 0.108m, lane miss 3.08%, collision 0.77%, hard violations 1.73%, safety score 96.9, hazard side 0.69%" in mr["main_table3"]
    assert "SAGE w/o VLM 12.85/34.63/0.109/3.26/0.86/2.73/95.9/1.47" in mr["main_table3"]
    assert "SAGE w/o Z0 11.74/30.34/0.108/3.08/0.77/2.11/96.6/0.85" in mr["main_table3"]
    assert "ADE -8.3%, FDE -12.0%, hard violations -37% (2.73->1.73%), hazard-side halved (1.47->0.69%)" in mr["main_table3"]
    assert "within 10px of human demonstration in 87%" in mr["selection_reading_tables4_5_6"]
    assert "all 2,306 -1.11 [-1.70,-0.51]" in mr["selection_reading_tables4_5_6"]
    assert "91.2%" in mr["selection_reading_tables4_5_6"] and "92.7%" in mr["selection_reading_tables4_5_6"]
    assert "13.1%->9.1%" in mr["bounded_intervention_tables7_8_9"]
    assert "changed 93 selections" in mr["bounded_intervention_tables7_8_9"]
    assert "complete output 3083/3233ms" in mr["bounded_intervention_tables7_8_9"]
    assert "3.06s vs OneVL trajectory 3.75s" in mr["bounded_intervention_tables7_8_9"]
    assert "Open-loop evaluation" in mr["limits"] and "MUTCD-derived predicates" in mr["limits"]
    assert "code/adapter/checkpoints intended for release with final publication" in mr["limits"]
    assert "未实测" in d["notes"][-1]

    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False
    assert comp["b2d_eval"] is False and comp["carla_eval"] is False and comp["work_zone"] is True
    assert comp["code_available"] is False and comp["open_loop"] is True
    assert comp["vlm_geometry_hybrid"] is True and comp["mutcd_predicates"] is True
    assert comp["s5_relevant"] is True and comp["s7_candidate"] is False
    assert "Work-zone pathway prediction framework" in comp["blockers"][0]
    assert "Paper + static project-page only" in comp["blockers"][1]
    assert "Open-loop 2D evaluation" in comp["blockers"][2]
    assert "No CARLA0.9.16/B2D0.0.4" in comp["blockers"][3]
    assert "S5 work-zone pathway selection" in comp["s7_role"]
    assert "does not change" in comp["s7_role"].lower() and "no s5" in comp["s5_relation"].lower()
    assert "watchlist" in comp["s7_role"].lower()

    files = sorted(p.name for p in REPO.iterdir() if p.is_file())
    assert files == ["ABSTRACT.md", "FACTS.json", "SOURCE.md", "repo_audit.json"], files
    assert not (REPO / "code").exists()
    assert not any(p.name in ("__pycache__", ".pytest_cache") or p.suffix == ".pyc" for p in REPO.rglob("*"))

    print("OK: SAGE paper/HTML/project-site metadata/license contract check (CPU only).")
    print("  arXiv 2610.31835v2 (v1 2026-10-22/v2 2026-11-05; cs.CV/cs.RO; comments 26 pages, 9 figures, 9 tables; project page; no journal ref; HTML 9 numbered tables/9 figures; PDF not downloaded; paper CC BY 4.0; UW–Madison; 8 authors)")
    print("  paper-only + static site hhjj233/SAGE-page main commit 6210575fab8d4bc48c53f8bbb42144e168eeb288 (2026-11-04T03:35:01Z; API size 17,116KB; NO root LICENSE/API None; tree 80 entries/63 blobs/14,450,154B raw; jpg/png/mp4/json/html/txt/svg only; no ML code/weights/data); Code link empty; adapter/eval/checkpoints intended for release with final publication; snapshot 4 metadata files; no GPU/model/CARLA run")
    print("  method: RD-YNet 60 free-space+60 TTC-conditioned=120 15-point candidates + geometric ranker; SAGE-VLM Qwen3-VL-4B (OneVL ROADWork ckpt) + LoRA MUTCD-structured read/decision/goal/trajectory; TAO rank fusion 0.7 geometric+0.3 distance-to-VLM-path; MUTCD image-space predicates RSI/CBC/hazard-side + bounded Z0 (≤0.15 score gap, ≤38.4px displacement); 2,306 ROADWork validation episodes/187 recordings")
    print("  results (paper/project page, 未实测): Table3 SAGE ADE11.79/FDE30.49/lateral.108m/lane miss3.08%/collision.77%/hard viol1.73%/score96.9/hazard side.69%; w/o VLM12.85/34.63/2.73/95.9/1.47; w/o Z0 11.74/30.34/2.11/96.6/.85; OneVL12.74/29.02/2.83/96.5/2.63; generic planner14.06/35.08/2.40/95.9/1.16; relative to w/o VLM ADE-8.3%/FDE-12.0%/hard violations-37%/hazard side halved; Table4 TAO -0.73 to -1.33; Table5 all -1.11[-1.70,-0.51]; reading+decision710ms/complete3083ms; SAGE-VLM3.06s vs OneVL3.75s")
    print("  caveats: open-loop 2D ROADWork US MUTCD proxies only, monocular RGB, no closed-loop/CARLA/3D LiDAR; drum calibration metric frame; one annotator 88/93; code/weights not public now; site no LICENSE; no S7/S5/fixed-rig/B2D0.0.4/LEAD; S5 work-zone pathway selection watchlist; not S7/S5 deployable/teacher; 未实测")


if __name__ == "__main__":
    main()
