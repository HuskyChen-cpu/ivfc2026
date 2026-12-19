#!/usr/bin/env python3
"""CPU-only Offline Abstract World Model/Dream2Drive paper + author repo code audit contract check."""
from __future__ import annotations

import json
import sys
import warnings

sys.dont_write_bytecode = True
from pathlib import Path

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/offline_world_model")


def main() -> None:
    warnings.filterwarnings("ignore", category=SyntaxWarning)
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()
    commits = (REPO / "commits.txt").read_text()
    cpu = (REPO / "cpu_check_output.txt").read_text()

    assert d["model"].startswith("Offline Abstract World Model for Autonomous Racing from LiDAR")
    assert d["title"] == "Offline Abstract World Model for Autonomous Racing from LiDAR"
    assert d["arxiv"] == "2612.27239"
    ver = d["version"]
    assert "v1" in ver and "2026-10-23" in ver and "cs.RO" in ver and "cs.AI" in ver
    assert "no comments" in ver and "no journal ref" in ver
    assert "HTML 3 tables/3 figures" in ver and "paper CC BY 4.0" in ver
    assert "aymen-000/Dream2Drive" in ver and "bbf0f22f89bb329fe79b9d79d7f40465fd9be0ba" in ver
    assert "snapshot root 6 + code/ 53 files/362,820B" in ver
    assert d["authors"] == ["Aimen Boukhari"]
    assert "ESI" in d["affiliations"][0] and "mn_boukhari@esi.dz" in d["affiliations"][0]
    pp = d["project_page"]
    assert "https://github.com/aymen-000/Dream2Drive" in pp and "MIT" in pp and "paper coming soon" in pp
    assert "root 6 + curated code/ 53 files/362,820B" in pp
    assert "CC BY 4.0" in d["license"]["paper"]
    assert "MIT License" in d["license"]["repo"] and "Aimen Boukhari" in d["license"]["repo"]
    deps = d["license"]["deps"]
    assert "torch>=2.0.0" in deps and "f1tenth_gym" in deps and "train device default 'cuda'" in deps
    assert "local host lacks torch/gym/gymnasium/stable_baselines3/sb3_contrib" in deps
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    assert "No pretrained weights/checkpoints in repo tree" in d["weights"]["available"]
    c = d["code"]
    assert c["available"] is True and c["verified"] is True
    assert c["repo"] == "https://github.com/aymen-000/Dream2Drive"
    assert c["commit"] == "bbf0f22f89bb329fe79b9d79d7f40465fd9be0ba"
    rs = c["release_scope"]
    assert "8 commits" in rs and "MIT LICENSE" in rs and "53 files/362,820B" in rs
    assert "excluding data/offline/*.csv" in rs and "figs/" in rs and "notebook/" in rs
    cc = c["cpu_check"]
    assert "48/48 Python AST OK" in cc and "configs/default.yaml parsed via PyYAML" in cc
    assert "10 CUDA mentions" in cc and "19 torch-import files" in cc
    assert "get_distance((0,0),(3,4))=5.0" in cc and "Normalizer mean [2.0,4.0]/std [1.0,2.0]" in cc
    assert "no torch/GPU/CUDA/Gym/F1TENTH/racing/CARLA run" in cc

    assert audit["arxiv"] == "2612.27239v1" and audit["paper_date"] == "2026-10-23"
    assert audit["paper_tables"] == 3 and audit["paper_figures"] == 3
    assert audit["paper_html_tables"] == 3 and audit["paper_html_figures"] == 3
    assert audit["paper_license"] == "CC BY 4.0"
    assert "No comments" in audit["paper_comments"]
    assert "cs.RO" in audit["paper_venue"] and "no journal ref" in audit["paper_venue"]
    assert audit["authors"] == d["authors"] and "ESI" in " ".join(audit["affiliations"])
    assert audit["repo_link"] == "https://github.com/aymen-000/Dream2Drive" and audit["repo_verified"] is True
    assert audit["commit"] == "bbf0f22f89bb329fe79b9d79d7f40465fd9be0ba"
    rs2 = audit["repo_status"]
    assert "Author repo verified MIT main commit bbf0f22f89bb329fe79b9d79d7f40465fd9be0ba" in rs2
    assert "8 commits" in rs2 and "no weights/HF/dataset URL" in rs2
    assert "MIT" in audit["repo_license"] and "CC BY 4.0" in audit["repo_license"]
    assert audit["weights_verified"] is False and audit["weights_downloaded"] is False
    assert audit["dataset_verified"] is False and audit["dataset_downloaded"] is False
    lc = audit["local_code_check"]
    assert "Snapshot root 6 + code/ 53 files/362,820B" in lc and "48/48 Python AST OK" in lc
    assert "planning.reward/utils.normalization OK" in lc and "no caches" in lc
    assert "test_offline_world_model_contract.py passes" in lc
    assert "2612.27239v1" in source and "2612.27239" in abstract
    assert "未实测" in source and "未实测" in abstract and "未实测" in audit["notes"]
    assert d["unmeasured"] == "未实测" and any("未实测" in n for n in d["notes"])
    assert "does not change" in source.lower() and "does not change" in abstract.lower()

    pipe = d["method"]["pipeline"]
    assert "Adapts Online Planning with Offline Skill Models (OPOSM)" in pipe
    assert "D_lidar=20 beams" in pipe and "Rmax=10.0 m" in pipe
    assert "16" in pipe and "macro-horizon T=9" in pipe
    assert "temporally abstract world model p_xi(o_T|o_0,z)" in pipe
    assert "L=2 skills, Nc=256 candidates, top 10% elites, Niter=5" in pipe
    assert "d_safe=0.35 m" in pipe and "P_coll=100.0" in pipe
    ev = d["method"]["evaluation"]
    assert "19 maps with 3 seeds per map = 57 episodes per method" in ev
    assert "PPO-LSTM" in ev and "IQL offline RL" in ev and "130-d input" in ev

    mr = d["metrics_results"]
    assert "F1TENTH Gym" in mr["dataset"] and "未实测" in mr["dataset"]
    t1 = mr["table1_ablation"]
    assert "Default 2/256/5/1 skill 13/15 (86.7%), 20.56±13.77" in t1
    assert "Big Population 2/512/5/1 10/15 (66.7%), 18.95±12.38" in t1
    assert "Replan every 2 skills 2/512/5/2 11/15 (73.3%), 19.55±13.63" in t1
    t2 = mr["table2_heldout"]
    assert "PPO-LSTM online RL 24/57 (42.1%), collisions 9/57 (15.8%" in t2
    assert "IQL offline RL 38/57 (66.7%), collisions 19/57 (33.3%), lap 77.11±13.61 s" in t2
    assert "OPOSM+CEM offline reward-free 47/57 (82.5%), collisions 10/57 (17.5%), lap 21.80±14.40 s" in t2
    t3 = mr["table3_settings"]
    assert "LiDAR beams 20/FOV pi/Rmax 10.0 m" in t3 and "batch 128/lr 1e-4 (E,M)/Adam/gradient clipping 5.0" in t3
    lim = mr["limitations"]
    assert "simulation-only evaluation" in lim and "physical F1TENTH vehicle" in lim
    assert "LiDAR-only" in lim and "open regions beyond track boundaries" in lim and "未实测" in lim

    ca = d["code_audit"]
    assert "https://github.com/aymen-000/Dream2Drive verified MIT" in ca["repo_check"]
    assert "bbf0f22f89bb329fe79b9d79d7f40465fd9be0ba" in ca["repo_check"]
    cont = ca["contents"]
    assert "Snapshot root 6 files" in cont and "code/ 53 files/362,820B" in cont
    assert "excluded original repo data/offline/*.csv" in cont and "no checkpoints/weights/data archives" in cont
    tr = ca["tests_runtime"]
    assert "48/48 Python AST OK" in tr and "PyYAML config parsed" in tr
    assert "get_distance((0,0),(3,4))=5.0" in tr and "no __pycache__/.pyc/.pytest_cache" in tr
    ln = ca["license_note"]
    assert "MIT LICENSE" in ln and "paper CC BY 4.0" in ln

    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False and comp["b2d_eval"] is False
    assert comp["carla_eval"] is False and comp["work_zone"] is False
    assert comp["code_available"] is True and comp["weights_downloaded"] is False
    assert comp["s5_relevant"] is False and comp["s7_candidate"] is False
    assert "F1TENTH Gym 2D LiDAR-only autonomous racing" in comp["blockers"][0]
    assert "Requires torch>=2.0.0, f1tenth_gym" in comp["blockers"][1]
    assert "No pretrained weights/checkpoints or maps" in comp["blockers"][2]
    assert "Simulation-only F1TENTH" in comp["blockers"][3]
    assert "watchlist only" in comp["s7_role"].lower() and "does not change" in comp["s7_role"].lower()
    assert "AlignDrive→SparseDriveV2→HiP-AD order" in comp["s7_role"]
    assert "SafeDriveVLA fallback" in comp["s7_role"] and "S5 LEAD/CaRL teacher route" in comp["s7_role"]
    assert "watchlist only" in comp["s5_relation"].lower()

    # root 6 + code/ snapshot
    root_files = sorted(p.name for p in REPO.iterdir() if p.is_file())
    assert root_files == ["ABSTRACT.md", "FACTS.json", "SOURCE.md", "commits.txt", "cpu_check_output.txt", "repo_audit.json"], root_files
    assert sorted(p.name for p in REPO.iterdir()) == sorted(root_files + ["code"])
    codefiles = sorted(p for p in (REPO / "code").rglob("*") if p.is_file())
    assert len(codefiles) == 53, len(codefiles)
    assert sum(p.stat().st_size for p in codefiles) == 362820
    pys = [p for p in codefiles if p.suffix == ".py"]
    assert len(pys) == 48
    assert (REPO / "code" / "LICENSE").exists() and (REPO / "code" / "requirements.txt").exists()
    assert (REPO / "code" / "configs" / "default.yaml").exists()
    assert not any((REPO / "code").rglob("*.csv")) and not any((REPO / "code").rglob("*.pt"))
    assert not any((REPO / "code").rglob("*.png")) and not any((REPO / "code").rglob("*.ipynb"))
    assert "bbf0f22f89bb329fe79b9d79d7f40465fd9be0ba" in commits and "8 commits" in commits
    assert "MIT" in commits and "data/offline" in commits
    assert "48/48 OK" in cpu and "get_distance((0,0),(3,4))=5.0" in cpu and "local modules missing: torch" in cpu
    assert not any(REPO.rglob("__pycache__")) and not any(REPO.rglob("*.pyc")) and not any(REPO.rglob(".pytest_cache"))

    print("OK: Offline Abstract World Model/Dream2Drive paper + author repo code audit contract check (CPU only).")
    print("  arXiv 2612.27239v1 (2026-10-23, cs.RO+cs.AI, no comments, HTML 3 tables/3 figures, paper CC BY 4.0; author repo MIT commit bbf0f22f89bb329fe79b9d79d7f40465fd9be0ba; snapshot root 6 + code/ 53 files/362,820B)")
    print("  method: OPOSM adapted to F1TENTH LiDAR-only racing (20 beams/FOV pi/10 m; z16 skill, macro-horizon T=9; biGRU posterior/prior/policy/TAWM; CEM L=2/Nc=256/Niter=5; map-free LiDAR clearance reward; 19 held-out maps x3 seeds)")
    print("  results (未实测): OPOSM+CEM 47/57 (82.5%), collisions 10/57 (17.5%), lap 21.80±14.40 s vs IQL 38/57 (66.7%), collisions 19/57 (33.3%), lap 77.11±13.61 s vs PPO-LSTM 24/57 (42.1%), collisions 9/57 (15.8%), lap 99.31±10.73 s; CEM ablation default 13/15 vs big population 10/15")
    print("  code audit: 48/48 Python AST OK, YAML config parsed, 10 CUDA mentions/19 torch imports, pure planning.reward/utils.normalization smoke OK; CSV/PNG/JPG/IPYNB/weights excluded; no torch/GPU/CUDA/Gym/F1TENTH/racing/CARLA run")
    print("  caveats: simulation-only F1TENTH, LiDAR-only, reward may favor open space beyond track boundaries/no obstacles; S7/S5 offline LiDAR world-model/CEM planning watchlist; not policy/teacher; does not change AlignDrive→SparseDriveV2→HiP-AD order, SafeDriveVLA fallback, or S5 LEAD/CaRL teacher route; 未实测")


if __name__ == "__main__":
    main()
