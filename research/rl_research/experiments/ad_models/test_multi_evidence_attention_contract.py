#!/usr/bin/env python3
"""CPU-only Multi-Evidence Attention paper/HTML metadata/license contract check."""
from __future__ import annotations

import json
import sys

sys.dont_write_bytecode = True
from pathlib import Path

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/multi_evidence_attention")


def main() -> None:
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()

    assert d["model"] == "Multi-Evidence Attention (MEA)"
    assert d["title"] == "Multi-Evidence Attention for Autonomous Driving Planners"
    assert d["arxiv"] == "2612.07348"
    assert "v2" in d["version"] and "2026-12-15" in d["version"] and "2026-12-04" in d["version"]
    assert "cs.RO primary + cs.CV" in d["version"] and "no comments/journal reference" in d["version"]
    assert "14 numbered tables/7 figures" in d["version"]
    assert "PDF v2 1,227KB / v1 8,087KB not downloaded" in d["version"]
    assert "arXiv nonexclusive-distrib 1.0" in d["version"] and "paper-only no code/weights" in d["version"]
    assert "no venue/journal reference/acceptance" in d["venue"]
    assert len(d["authors"]) == 8 and d["authors"][0] == "Lechen Hu" and d["authors"][-1] == "Jun Li"
    assert any("Beihang University" in a for a in d["affiliations"])
    assert any("Tsinghua University" in a for a in d["affiliations"])
    assert any("City University of Hong Kong" in a for a in d["affiliations"])
    assert any("Chinese Academy of Sciences" in a for a in d["affiliations"])
    assert "nonexclusive-distrib 1.0" in d["license"]["paper"]
    assert "no public repo/project page/code/weights found" in d["license"]["repo"]
    assert "GitHub exact-title search 0" in d["license"]["repo"]
    assert "no root LICENSE verified" in d["license"]["repo"]
    assert "Drive-JEPA" in d["license"]["deps"] and "NAVSIM" in d["license"]["deps"]
    assert d["code"]["available"] is False and d["code"]["verified"] is False
    assert d["code"]["repo"] is None and d["code"]["commit"] is None
    assert "paper-only HTML/abs metadata audit" in d["code"]["release_scope"]
    assert "snapshot 4 metadata files" in d["code"]["release_scope"]
    assert "no code to execute" in d["code"]["cpu_check"]
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    assert "no public code/weights/checkpoints found" in d["weights"]["available"]
    assert audit["repo_verified"] is False and audit["repo_link"] is None and audit["commit"] is None
    assert audit["project_page"] is None and audit["repo_license"].startswith("no public repo/code/weights found")
    assert audit["paper_tables"] == 14 and audit["paper_figures"] == 7
    assert audit["paper_license"] == "arXiv nonexclusive-distrib 1.0"
    assert audit["weights_verified"] is False and audit["weights_downloaded"] is False
    assert "2612.07348v2" in source and "14 numbered tables/7 figures" in source
    assert "未实测" in source and "未实测" in abstract
    assert "does not change" in abstract and "does not change" in source
    assert "watchlist" in abstract.lower() and "watchlist" in source.lower()
    assert "??" not in json.dumps(d, ensure_ascii=False)

    mr = d["metrics_results"]
    assert "Multi-Evidence Attention (MEA) 99.1/97.7/96.4/100/84.1/90.5" in mr["navsim_table1"]
    assert "Drive-JEPA reproduction 99.1/96.6/96.0/100/83.0/89.2" in mr["navsim_table1"]
    assert "PerceptDrive 99.2/99.0/98.0/100/82.9/90.4" in mr["navsim_table1"]
    assert "3-seed 90.45+/-0.01 PDMS for second-order aggregation" in mr["navsim_table1"]
    assert "MEA 33.5; Drive-JEPA reproduction 31.7; Epona 31.6; DriveLaW 30.6" in mr["navhard_table2"]
    assert "Baseline 89.2 PDMS/31.7 EPDMS -> +Sigmoid-L1 90.3/32.7 -> +Sigmoid-L1+Covariance 90.5/33.5" in mr["component_ablations_tables3_4_5"]
    assert "L=0.25 89.5; L=0.50 90.2; L=0.75 90.1; L=1.00 90.3" in mr["component_ablations_tables3_4_5"]
    assert "none 89.2; decoder-only 90.2; encoder+decoder 90.3" in mr["component_ablations_tables3_4_5"]
    assert "ranks 1-5 0.839/0.816/2.7%; 6-32 0.858/0.829/3.4%; 33-129 0.851/0.808/5.1%" in mr["mechanism_tables6_8"]
    assert "reducing zero-score cases from 520 to 394 (-24.2%)" in mr["mechanism_tables6_8"]
    assert "Sigmoid-L1 planner initialized from pretrained Drive-JEPA planner epoch12" in mr["training_table7"]
    assert "1x NVIDIA RTX PRO 6000 Blackwell Server Edition" in mr["training_table7"]
    assert "Conclusion states extending approach to other sensing configurations and proposal-based planning remains future work" in mr["limits"]
    assert "only Drive-JEPA front-view direct planner tested on NAVSIM/navhard" in mr["limits"]
    assert "no CARLA/B2D closed-loop or S7 fixed-rig 6V+LiDAR/5radar/S5 work-zone" in mr["limits"]

    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False
    assert comp["b2d_eval"] is False and comp["carla_eval"] is False and comp["work_zone"] is False
    assert comp["code_available"] is False and comp["attention_redesign"] is True
    assert comp["second_order_aggregation"] is True and comp["front_view_only"] is True
    assert comp["s7_candidate"] is False
    assert "no public code/weights/checkpoints/data" in comp["blockers"][1]
    assert "Drive-JEPA front-view direct planner" in comp["blockers"][0]
    assert "planner-attention/architecture watchlist" in comp["s7_role"]
    assert "does not change" in comp["s7_role"]
    assert "does not change" in d["notes"][-1] or "does not change" in d["compatibility"]["s7_role"]
    assert "未实测" in d["notes"][-1]

    files = sorted(p.name for p in REPO.iterdir() if p.is_file())
    assert files == ["ABSTRACT.md", "FACTS.json", "SOURCE.md", "repo_audit.json"], files
    assert not (REPO / "code").exists()

    print("OK: Multi-Evidence Attention paper/HTML metadata/license contract check (CPU only).")
    print("  arXiv 2612.07348v2 (v2 2026-12-15/v1 2026-12-04, cs.RO primary + cs.CV, no comments/journal ref; HTML 14 numbered tables/7 figures; PDF v2 1,227KB/v1 8,087KB not downloaded; paper arXiv nonexclusive-distrib 1.0; Beihang Hangzhou International Innovation Institute/Tsinghua/CityU HK/UCAS; 8 authors)")
    print("  paper-only: no repo/project/code/weights/checkpoints/data found; GitHub exact-title search 0; snapshot 4 metadata files; no GPU/NAVSIM/Navhard/Drive-JEPA/CARLA")
    print("  method: planner-internal Multi-Evidence Attention for Drive-JEPA direct planner (front-view observations only): Sigmoid-L1 normalized attention a_i(L)=sigma(z_i)^L/sum_j sigma(z_j)^L with L=1.00 in planning encoder+decoder (relaxes softmax exponential competition, reduces residual errors in subdominant safety-critical evidence); second-order weighted covariance/full covariance projection in one decoder attention layer (zero-initialized, frozen original planner); Stage1 Drive-JEPA epoch12 init/frozen visual backbone/trainable planning Transformer+head; Stage2 covariance projection only with FP32 covariance/BF16")
    print("  results (paper HTML, 未实测): Table1 NAVSIM navtest NC99.1/DAC97.7/TTC96.4/Comfort100/EP84.1/PDMS90.5 vs Drive-JEPA reproduction 89.2/PerceptDrive 90.4/DriveLaW 89.1/Drive-JEPA direct 89.0/DriveVLA-W0 88.4/Epona 86.2; 3-seed 90.45+/-0.01; Table2 Navhard EPDMS33.5 vs Drive-JEPA reproduction 31.7/Epona 31.6/DriveLaW 30.6/LTF+SimScale 30.3/LTF 23.4 (+1.8); Table3 89.2/31.7 -> +Sigmoid-L1 90.3/32.7 -> +covariance 90.5/33.5; Table4 L=.25/.50/.75/1.00 PDMS89.5/90.2/90.1/90.3 vs softmax89.2; Table5 decoder-only90.2/encoder+decoder90.3; Table6 linear probes ranks1-5 .839/.816/2.7%, 6-32 .858/.829/3.4%, 33-129 .851/.808/5.1%; zero/low-score scenes +43.0/+9.4 PDMS, 7.2% scenes ~2.1 PDMS outweigh 1.1 loss, recover243 zero-score but add117, 520->394 (-24.2%); rank6-32 risk intervention +1.8 vs control+1.5")
    print("  caveats: other sensing configurations and proposal-based planners are future work; front-view NAVSIM/navhard only, no CARLA0.9.16/B2D/fixed-rig6V+S5; finite-training theory/probes; no code/weights/data; planner-attention/architecture watchlist; not S7/S5; 未实测")


if __name__ == "__main__":
    main()
