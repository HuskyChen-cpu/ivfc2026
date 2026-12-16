#!/usr/bin/env python3
"""CPU-only BADAS-3-Edge paper-only/hosted-model metadata/license contract check."""
from __future__ import annotations
import json
import sys

sys.dont_write_bytecode = True
from pathlib import Path

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/badas_3_edge")


def main() -> None:
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()

    assert d["model"] == "BADAS-3-Edge" and d["arxiv"] == "2612.25011"
    assert "v1" in d["version"] and "2026-12-15" in d["version"] and "cs.CV" in d["version"] and "cs.CL" in d["version"]
    assert "23 pages" in d["version"] and "32 tables" in d["version"] and "7 figures" in d["version"]
    assert "CC BY 4.0" in d["version"]
    assert "CC BY 4.0" in d["license"]["paper"]
    assert "hosted model" in d["license"]["repo"] and "weights are not released" in d["license"]["repo"]
    assert "returns 1 irrelevant" in d["license"]["repo"]
    assert len(d["authors"]) == 4 and d["authors"][0] == "Roni Goldshmidt" and d["authors"][-1] == "Lorenzo Niccolini"
    assert d["affiliations"] == ["Empiric Earth"]
    assert d["code"]["available"] is False and d["code"]["verified"] is False
    assert d["code"]["repo"] is None and d["code"]["commit"] is None
    assert "paper-only metadata snapshot (4 files)" in d["code"]["release_scope"]
    assert "hosted model" in d["code"]["release_scope"]
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    assert "hosted model only" in d["weights"]["available"]
    assert audit["repo_verified"] is False and audit["repo_link"] is None and audit["commit"] is None
    assert audit["paper_pages"] == 23 and audit["paper_tables"] == 32 and audit["paper_figures"] == 7
    assert audit["paper_license"] == "CC BY 4.0"
    assert "2612.25011v1" in source and "hosted" in source and "未实测" in source
    assert "does not change" in abstract and "未实测" in abstract and "watchlist" in abstract.lower()

    mr = d["metrics_results"]
    assert "0.933 whole window / 0.901 cached stream" in mr["table1_collision_risk"]
    assert "long-tail AP 0.981 / 0.975" in mr["table1_collision_risk"]
    assert "Teacher BADAS-3.0 1.04B 0.949/0.898/0.995/1.51s/0.97" in mr["table1_collision_risk"]
    assert "BADAS-3-Edge gold-eval-644 1.26/3.50" in mr["table2_trajectory"]
    assert "BADAS-3.0 0.93/2.70, 0.90/2.62, 1.01/2.87, 1.00/2.73" in mr["table2_trajectory"]
    assert "80.1ms/8/yes/57.0+12.9" in mr["table3_on_camera_cost"]
    assert "185.4ms/5.39/no" in mr["table3_on_camera_cost"]
    assert "0.933 [0.917,0.948]" in mr["table15_bootstrap"] and "0.901 [0.879,0.922]" in mr["table15_bootstrap"]
    assert "BADAS-3-Edge window pass GPS/IMU selects lower error than CV/CTRV all sets" in mr["table20_trajectory_full"]
    assert "Alpamayo1.5 10B 0.95/2.08 gold" in mr["table20_trajectory_full"]
    assert "nuScenes 0.945/0.499/1.006" in mr["table24_speed_pose"]
    assert "BADAS-3-Edge K-way pick GPS/IMU 42/0.143/0.0" in mr["table26_crash_benchmarks"]
    assert "Alpamayo1.5 11.3/0.171/0.4" in mr["table26_crash_benchmarks"]
    assert "mean of six 21/15/14/0.046/9.6" in mr["table28_selector_vs_mean"]
    assert "slowest fixed 59/125/103/0.221/32.0" in mr["table28_selector_vs_mean"]
    assert "AGX Thor 74.9 ->8.3 (9.0x)" in mr["table31_jetson"] and "Orin Nano 676.5 ->24.9 (27.2x)" in mr["table31_jetson"]
    assert "cached tick fp16 81.2ms vs int8 54.5ms" in mr["table32_int8"]
    assert "80.79" in mr["on_camera_hour"] and "84.19" in mr["on_camera_hour"] and "112.65" in mr["on_camera_hour"]
    assert "338MB" in mr["on_camera_hour"] and "2.92W" in mr["on_camera_hour"] and "28,800" in mr["on_camera_hour"]
    assert "6,000-step pilots" in mr["limits"] and "hosted model weights not released" in mr["limits"]
    assert "??" not in json.dumps(d, ensure_ascii=False)

    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False and comp["carla_eval"] is False
    assert comp["work_zone"] is False and comp["code_available"] is False and comp["s7_candidate"] is False
    assert comp["edge_dashcam_world_model"] is True and comp["single_front_camera"] is True
    assert "watchlist" in comp["s7_role"] and "does not change" in comp["s7_role"]
    assert "no S5" in comp["s5_relation"]
    assert "未实测" in d["notes"][-1]

    files = sorted(p.name for p in REPO.iterdir() if p.is_file())
    assert files == ["ABSTRACT.md", "FACTS.json", "SOURCE.md", "repo_audit.json"], files
    assert not (REPO / "code").exists()

    print("OK: BADAS-3-Edge paper-only/hosted-model metadata/license contract check (CPU only).")
    print("  arXiv 2612.25011v1 (2026-12-15, cs.CV/cs.CL; PDF 23 pages/32 tables/7 figures; CC BY 4.0; Empiric Earth; no venue)")
    print("  paper-only/hosted model: no code/data/project URL; GitHub search no matching repo on 2026-12-16; weights not released; snapshot 4 metadata files; no weights/data/NPU/GPU/CARLA")
    print("  method: 29.1M causal ViT-S student distilled from 1.04B BADAS-3.0; single front 128x128 8fps + speed scalar; KV cache 448+64 tokens 2.35GMACs/step + two phase-shifted streams ->8Hz; outputs collision risk, 6 candidate trajectories/6.4s + risk-aware K-way selector, ego pose, speed; teacher 221,572 streams/5.84M ticks; ~259k trunk steps")
    print("  results (paper): Table1 whole/stream Kaggle mAP@TTA .933/.901 AP .889/.868 long-tail AP .981/.975 mTTA1.18/0.88s vs teacher .949/.898/.995/1.51s; Table2 selected path 3.50/2.92/3.03/2.96m native/nuScenes/AV2/Waymo (teacher2.70/2.62/2.87/2.73); Table3 RV1126B cached80.1ms/8 outputs/s/57.0+12.9MB vs window185.4ms/5.39/no; Table26 DCA42/NCAP.143/0% false brake vs mean-six21/NCAP.046; Table28 pick42 vs mean21/random26.3; Table31 Jetson8.3/15.0/24.9ms vs teacher74.9/228.8/676.5; hour28,800ticks median80.79ms p9984.19 worst112.65/peak338MB/2.92W/0.365J output")
    print("  caveats 6k-step pilots ~2% recipe/1-3 seeds; open-loop DCA/CARLA-rendered EuroNCAP; non-reactive recorded traffic; hosted weights not released; 128px single camera not fixed-rig6V; not planner/CARLA0.9.16 closed-loop/B2D/S5; edge-world-model/ADAS efficiency watchlist; not S7/S5; 未实测")


if __name__ == "__main__":
    main()
