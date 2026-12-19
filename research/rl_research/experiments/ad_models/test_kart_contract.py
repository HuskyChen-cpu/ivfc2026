#!/usr/bin/env python3
"""CPU-only KART paper/HTML v1/GitHub search metadata contract check."""
from __future__ import annotations

import json
import sys
import warnings

sys.dont_write_bytecode = True
from pathlib import Path

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/kart")


def main() -> None:
    warnings.filterwarnings("ignore", category=SyntaxWarning)
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()

    assert d["model"].startswith("KART (Key-Value Adapter for Rig Transfer")
    assert d["title"] == "KART: Key-Value Adapter for Rig Transfer to Generalize a Driving VLA Across Vehicle Platforms"
    assert d["arxiv"] == "2612.28003"
    ver = d["version"]
    assert "v1" in ver and "2026-12-17" in ver and "cs.CV" in ver and "cs.RO" in ver
    assert "8 pages/7 figures/4 tables" in ver and "no journal ref" in ver
    assert "HTML 4 tables/7 figures" in ver and "PDF not downloaded" in ver
    assert "arXiv nonexclusive-distrib 1.0" in ver and "Code and adapter weights will be released" in ver
    assert d["authors"] == ["HyunSeo Jang", "Seung-Hyun Kong"]
    aff = " ".join(d["affiliations"])
    assert "KAIST" in aff and "Cho Chun Shik Graduate School of Mobility" in aff and "corresponding author" in aff
    assert "No project page" in d["project_page"] and "0 matches" in d["project_page"] and "will be released" in d["project_page"]
    assert "arXiv nonexclusive-distrib 1.0" in d["license"]["paper"]
    lic = d["license"]["repo"]
    assert "No public code/adapter-weights repo or LICENSE yet" in lic and "0 matches" in lic
    assert "AlpaSim" in lic and "Alpamayo 2 Edge" in lic and "TruckDrive" in lic
    deps = d["license"]["deps"]
    assert "No code/requirements released" in deps and "Alpamayo 2 Edge" in deps
    assert "rank r=32 (4.13M params, 0.16% model)" in deps and "RTX PRO 6000" in deps and "RTX 5080" in deps
    assert "GPU available locally" in deps
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    w = d["weights"]["available"]
    assert "No KART adapter weights or code released" in w and "Alpamayo 2 Edge" in w
    assert "not downloaded" in w and "no checkpoints in snapshot" in w
    assert d["code"]["available"] is False and d["code"]["verified"] is False
    assert d["code"]["repo"] is None and d["code"]["commit"] is None
    rs = d["code"]["release_scope"]
    assert "No public KART code or adapter-weights repo/commit found" in rs and "will be released" in rs
    assert "GitHub exact title/author search total_count 0" in rs and "snapshot 4 metadata files only" in rs
    cc = d["code"]["cpu_check"]
    assert "4 metadata files only" in cc and "no code execution possible" in cc and "no GPU/CUDA/CARLA" in cc

    assert audit["arxiv"] == "2612.28003v1" and audit["paper_date"] == "2026-12-17"
    assert audit["paper_pages"] == 8 and audit["paper_tables"] == 4 and audit["paper_figures"] == 7
    assert audit["paper_html_tables"] == 4 and audit["paper_html_figures"] == 7
    assert audit["paper_license"] == "arXiv nonexclusive-distrib 1.0"
    assert audit["authors"] == d["authors"] and "total_count 0" in audit["project_page"]
    assert audit["repo_link"] is None and audit["repo_verified"] is False and audit["commit"] is None
    assert "No public KART code/adapter-weights repository found" in audit["repo_status"]
    assert "arXiv nonexclusive-distrib 1.0" in audit["repo_license"] and "TruckDrive" in audit["repo_license"]
    assert audit["weights_verified"] is False and audit["weights_downloaded"] is False
    assert audit["dataset_verified"] is False and audit["dataset_downloaded"] is False
    lc = audit["local_code_check"]
    assert "No code/ or cpu_check_output.txt" in lc and "snapshot 4 metadata files only" in lc
    assert "no AlpaSim/Alpamayo 2 Edge/TruckDrive/GPU/CARLA run" in lc and "no caches" in lc
    assert "2612.28003v1" in source and "2612.28003" in abstract
    assert "未实测" in source and "未实测" in abstract and "未实测" in audit["notes"]
    assert d["unmeasured"] == "未实测" and any("未实测" in n for n in d["notes"])
    assert "does not change" in source.lower() and "does not change" in abstract.lower()

    pipe = d["method"]["pipeline"]
    assert "Alpamayo 2 Edge" in pipe and "28-layer LM" in pipe and "64 pairs of acceleration and curvature" in pipe
    assert "10 Euler steps" in pipe and "6.4s" in pipe and "KV cache" in pipe
    assert "car (1.9,1.3), van (2.6,2.0), bus (8.3,2.6), truck (5.0,3.0)" in pipe
    assert "X~_l = X_l + [(X_l A_l) * (1 + gamma_l(c)) + beta_l(c)] B_l" in pipe
    assert "rank r=32 -> 4.13M params (0.16% of model)" in pipe and "4.2ms of 307ms" in pipe
    assert "1,717 rendered states" in pipe and "962 truck states" in pipe and "800 TruckDrive instants" in pipe
    assert "Best-of-N" in pipe and "3,479 states" in pipe and "26 min on one RTX PRO 6000" in pipe
    assert "validation 101 scenes" in pipe and "test 157 scenes" in pipe and "TruckDrive" in pipe

    mr = d["metrics_results"]
    assert "101 validation scenes" in mr["dataset"] and "157 test scenes" in mr["dataset"]
    assert "TruckDrive real heavy-truck recordings 451 training scenes" in mr["dataset"]
    assert "no CARLA0.9.16/B2D0.0.4/fixed-rig6V/S5/LEAD" in mr["dataset"]
    t1 = mr["table1_cross_rig"]
    assert "Car (1.9,1.3) 0.953" in t1 and "Van (2.6,2.0) 0.904" in t1
    assert "Bus (8.3,2.6) 0.698" in t1 and "Truck (5.0,3.0) 0.775" in t1
    t2 = mr["table2_truck_adaptation"]
    assert "released 0.775/–/0.119/0.079" in t2
    assert "KART sim only 0.821/+0.046" in t2 and "KART with truck recordings 0.827/+0.052" in t2
    assert "0.670->0.732 (+0.062 [+0.025,+0.103])" in t2 and "0.144->0.096" in t2 and "27% [12%,42%]" in t2
    assert "4.07->2.56" in t2 and "4.67->2.69" in t2
    t3 = mr["table3_unseen_rigs"]
    assert "Van 0.904->0.917" in t3 and "Bus 0.698->0.803 (+0.105" in t3 and "Bus test 0.657->0.710" in t3
    assert "real passenger vehicle 1.99->1.78" in t3 and "14%" in t3
    t4 = mr["table4_ablation"]
    assert "KART with truck recordings 2.56/2.69/0.827" in t4 and "reference paths as targets 2.66/2.95/0.705" in t4
    assert "without closed-loop states 2.74/2.89/0.822" in t4 and "released model 10% slower –/–/0.569" in t4
    lim = mr["limitations"]
    assert "only camera positions" in lim and "body, dynamics, blind spots" in lim
    assert "2.56 vs 2.31m" in lim and "adapter lowers scene score by 0.025" in lim
    assert "single model (Alpamayo 2 Edge)" in lim and "code and adapter weights only 'will be released'" in lim
    assert "no CARLA0.9.16/B2D0.0.4" in lim

    ca = d["code_audit"]
    assert "No KART code/adapter-weights repo found" in ca["repo_check"] and "total_count 0" in ca["repo_check"]
    assert ca["contents"].startswith("Snapshot 4 metadata files only")
    assert "no code/ or cpu_check_output.txt" in ca["contents"]
    tr = ca["tests_runtime"]
    assert "4 metadata files only" in tr and "no code available to run" in tr and "no Alpamayo 2 Edge/AlpaSim" in tr
    ln = ca["license_note"]
    assert "arXiv nonexclusive-distrib 1.0" in ln and "no code/adapter-weights repo/LICENSE yet" in ln

    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False and comp["b2d_eval"] is False
    assert comp["carla_eval"] is False and comp["work_zone"] is False and comp["code_available"] is False
    assert comp["weights_downloaded"] is False and comp["s5_relevant"] is False and comp["s7_candidate"] is False
    assert "No public KART code or adapter weights" in comp["blockers"][0] and "0 matches" in comp["blockers"][0]
    assert "4.1M low-rank KV-cache adapter" in comp["blockers"][1] and "Alpamayo 2 Edge" in comp["blockers"][1]
    assert "truck test scene score 0.670->0.732" in comp["blockers"][2] and "constant-velocity baseline" in comp["blockers"][2]
    assert "arXiv nonexclusive-distrib 1.0" in comp["blockers"][3]
    assert "watchlist only" in comp["s7_role"].lower() and "does not change" in comp["s7_role"].lower()
    assert "watchlist only" in comp["s5_relation"].lower()

    root_files = sorted(p.name for p in REPO.iterdir() if p.is_file())
    assert root_files == ["ABSTRACT.md", "FACTS.json", "SOURCE.md", "repo_audit.json"], root_files
    assert sorted(p.name for p in REPO.iterdir()) == root_files
    assert not (REPO / "code").exists() and not (REPO / "cpu_check_output.txt").exists()

    print("OK: KART paper/HTML v1/GitHub search metadata contract check (CPU only).")
    print("  arXiv 2612.28003v1 (2026-12-17, cs.CV+cs.RO, comments 8 pages/7 figures/4 tables, no journal ref, HTML 4 tables/7 figures, PDF not downloaded, paper arXiv nonexclusive-distrib 1.0; 2 authors HyunSeo Jang and Seung-Hyun Kong, KAIST Cho Chun Shik Graduate School of Mobility; corresponding Seung-Hyun Kong)")
    print("  code/weights: no project page or repo URL; paper says Code and adapter weights will be released; GitHub exact title/author search total_count 0 on 2026-12-18; snapshot 4 metadata files only (no code/ or cpu_check_output.txt); no code/weights/data/PDF downloaded")
    print("  method: frozen Alpamayo 2 Edge (6 cameras/22 frames/20 ego poses/nav text, 28-layer VLM + 0.2B action expert, 64 accel-curvature pairs via 10 Euler flow-matching steps/6.4s; KV cache only path from images to trajectory); cross-rig AlpaSim moves cameras only (car 1.9/1.3, van 2.6/2.0, bus 8.3/2.6, truck 5.0/3.0 m x/z); KART low-rank KV adapter X~_l = X_l + [(X_l A_l)*(1+gamma_l(c))+beta_l(c)] B_l, rank 32, 4.13M params (0.16%), FiLM rig vector c in R^4, zero-init identity, in-place cache with CUDA graph, 4.2ms of 307ms call RTX PRO 6000/+2.8% RTX 5080; states 1,717 rendered across 3 rigs + 962 closed-loop truck + optional 800 TruckDrive = 3,479; best-of-N model samples; 1 epoch AdamW lr 3e-4, 8 noise samples/state, 26 min RTX PRO 6000")
    print("  results (paper HTML v1, 未实测): Table I released A2E scene score car 0.953/van 0.904/bus 0.698/truck 0.775 (at-fault collision 0.030/0.069/0.267/0.198; AlpaSim km 5.80/2.41/0.55/0.80); Table II KART with truck recordings 0.827 (+0.052 [-0.006,+0.114]) vs released 0.775, collision 0.119->0.059, TruckDrive ADE 4.07->2.56 (37%), disjoint 4.67->2.69 (42%); KART sim-only 0.821 (+0.046); test scenes 0.670->0.732 (+0.062 [+0.025,+0.103]), collision 0.144->0.096, recovered 27% truck gap; Table III bus 0.698->0.803, bus test 0.657->0.710 (+0.054), Van 0.904->0.917, real passenger vehicle ADE 1.99->1.78 (-0.21) / sim-only randomized rigs -14%; Table IV reference paths 2.66/2.95/0.705, w/o closed-loop states 2.74/2.89/0.822, 10% slower 0.569")
    print("  caveats: only camera mounts simulated (body/dynamics/controller passenger-vehicle), truck dynamics test no material change, neural render off-viewpoint, real truck ADE 2.56 above constant-velocity 2.31, passenger-rig adapter -0.025, low-speed collisions/early turns persist, validation mostly 1 run, fixed nominal reasoning token, single VLA/simulator, transfer to other VLAs untested; no code/weights/License; external AlpaSim/Alpamayo 2 Edge/PhysicalAI-AV/TruckDrive/in-house data not downloaded; no CARLA0.9.16/B2D0.0.4/fixed-rig6V/S5/LEAD/real vehicle/safety cert; S7/S5 camera-rig transfer/low-rank KV-adapter watchlist; not policy/teacher; does not change AlignDrive->SparseDriveV2->HiP-AD order, SafeDriveVLA fallback, or S5 LEAD/CaRL teacher route; 未实测")


if __name__ == "__main__":
    main()
