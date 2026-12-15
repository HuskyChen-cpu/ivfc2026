#!/usr/bin/env python3
"""CPU-only OOD-Aware PnP (LAPnP) paper/license/contract check."""
from __future__ import annotations
import json
from pathlib import Path

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/oodaware_pnp")


def main() -> None:
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()

    assert d["model"] == "OOD-Aware PnP (LAPnP)" and d["arxiv"] == "2612.15629"
    assert "v1" in d["version"] and "2026-12-09" in d["version"] and "19 pages" in d["version"]
    assert "13 figures" in d["version"] and "4 tables" in d["version"] and "cs.RO" in d["version"]
    assert "no venue" in d["venue"].lower()
    assert len(d["authors"]) == 4 and d["authors"][0] == "Yiran Zhang" and d["authors"][3] == "Chen Lv"
    assert any("Nanyang Technological University" in a for a in d["affiliations"])
    assert "nonexclusive" in d["license"]["paper"]
    assert "no public repo/code/weights" in d["license"]["repo"]
    assert d["code"]["available"] is False and d["code"]["repo"] is None
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    assert audit["repo_verified"] is False and audit["repo_link"] is None
    assert "paper-only" in audit["notes"].lower()
    assert "85.3%" in abstract and "85.3" in source and "Argoverse 2" in abstract
    assert "AV2" in source and "HighD" in source and "RounD" in source and "NGSIM" in source and "nuScenes" in source
    assert "no S5" in source or "not S5" in source
    assert "2026-12-09" in source

    m = d["metrics"]
    t2 = m["table2_aggregated_macro_ac_pct"]
    assert t2["LSTM_SP"] == [62.6, 64.4, 70.8, 67.0, 66.2]
    assert t2["LSTM_OP"] == [66.8, 74.6, 78.2, 72.2, 73.0]
    assert t2["NN_Entropy"] == [45.2, 50.0, 56.0, 48.4, 49.9]
    assert t2["NN_MD"] == [69.6, 76.8, 86.0, 75.6, 77.0]
    assert t2["NN_Null"] == [36.8, 40.4, 47.0, 40.8, 41.3]
    assert t2["LAPnP0"] == [77.5, 86.2, 93.6, 83.8, 85.2]
    assert t2["LAPnP1"] == [77.4, 86.0, 93.8, 84.0, 85.3]
    t1 = m["table1_selected_ac_pct"]
    assert t1["LAPnP1_AV2_200"] == [83.0, 89.0, 95.0, 90.0]
    assert t1["LAPnP1_RD_164"] == [57.3, 92.7, 96.3, 67.1]
    assert t1["LAPnP1_HD_177"] == [86.4, 72.3, 100.0, 91.5]
    assert t1["LAPnP1_NU_183"] == [69.9, 83.1, 84.2, 76.0]
    assert t1["LAPnP1_NG_197"] == [90.9, 93.4, 93.9, 94.9]
    cfg = m["thresholds_and_config"]
    assert cfg["lr_th"] == 1.5 and cfg["lc_th"] == 0.1 and cfg["joint_candidates"] == 384
    assert cfg["dictionary_classes_per_agent"] == 100 and cfg["N_EV_dynamic"] == 9
    assert cfg["M_EV_static"] == 3 and cfg["O_SV"] == 2 and cfg["L_SVs"] == 5
    mt = d["method"]
    assert "Stackelberg" in mt["negative_generation"] and "diffusion" in mt["negative_generation"]
    assert "l_r,th=1.5" in mt["inference_filter"] and "l_c,th=0.1" in mt["inference_filter"]
    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False
    assert comp["carla_eval"] is False and comp["work_zone"] is False
    assert comp["code_available"] is False and comp["pnp_ood_safety"] is True
    assert "watchlist" in comp["s7_role"] and "no s5" in comp["s5_relation"].lower()
    assert "未实测" in d["notes"][-1]

    print("OK: OOD-Aware PnP (LAPnP) paper/license/contract check (CPU only).")
    print("  arXiv 2612.15629v1 (2026-12-09, 19 pages/13 figures/4 tables, cs.RO; arXiv nonexclusive-distrib 1.0; no venue; NTU Singapore)")
    print("  paper-only: no repo/code/weights/URL (GitHub search 0); AV2/HighD/RounD/NGSIM/nuScenes datasets + fmincon not downloaded/run")
    print("  8 counterfactual negatives/anchor (Stackelberg sequential + diffusion), LSTM contrastive encoder + anchor reconstruction decoder")
    print("  static K-means 100 classes/agent + dynamic 9 EV plans -> 384 joint PnP candidates; lr_th=1.5/lc_th=0.1 + contingency stop")
    print("  AV2 train; 6s closed-loop across AV2/RD/HD/NU/NG and LOG/COOP/COOPH/ADV; LAPnP1 macro AC 85.3% (85.2 LAPnP0)")
    print("  baselines NN MD 77.0, LSTM OP 73.0, LSTM SP 66.2, NN Entropy 49.9, NN Null 41.3; RD-LOG 57.3% lowest; HD-ADV 72.3%")
    print("  no CARLA/0.9.x, no S7 6V+radar/LiDAR, no progress/comfort metric, conservative OOD stops, no S5; OOD PnP watchlist; 未实测")


if __name__ == "__main__":
    main()
