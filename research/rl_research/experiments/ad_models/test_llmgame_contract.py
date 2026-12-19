#!/usr/bin/env python3
"""CPU-only LLMGame paper/HTML/project-page/curated GitHub code contract check."""
from __future__ import annotations

import ast
import collections
import json
import os
import subprocess
import sys
import warnings

sys.dont_write_bytecode = True
from pathlib import Path

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/llmgame")
COMMIT = "c5a302c069fabfa26d9a5a098b988f470f9159a8"


def main() -> None:
    warnings.filterwarnings("ignore", category=SyntaxWarning)
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()
    commits = (REPO / "commits.txt").read_text()
    cpu_out = (REPO / "cpu_check_output.txt").read_text()

    assert d["model"].startswith("LLMGame")
    assert d["title"] == "An Intention and Interaction-Driven Fast-Slow Decision-Making System for Autonomous Driving Under Human Uncertainty"
    assert d["arxiv"] == "2612.09686"
    assert "v1" in d["version"] and "2026-12-06" in d["version"] and "cs.RO" in d["version"]
    assert "HTML 9 numbered figures/3 numbered tables" in d["version"] and "PDF not downloaded" in d["version"]
    assert "arXiv nonexclusive-distrib 1.0" in d["version"] and "NO root LICENSE/GitHub API None" in d["version"]
    assert len(d["authors"]) == 7
    assert d["authors"] == ["Hai Lin", "Shiyu Fang", "Jiarui Zhang", "Zhoudong Yan", "Yiming Cui", "Peng Hang", "Jian Sun"]
    assert "Tongji University" in " ".join(d["affiliations"]) and "Shanghai 201804" in " ".join(d["affiliations"])
    assert d["project_page"] == "https://redwhiskeredbulbul.github.io/llmgame/"
    assert "nonexclusive-distrib 1.0" in d["license"]["paper"]
    lic = d["license"]["repo"]
    assert "NO root LICENSE / NO NOTICE" in lic and "license None" in lic
    assert "comparison algorithm implementations/pretrained weights" in lic and "original ROS deployment workspace" in lic
    deps = d["license"]["deps"]
    assert "numpy==1.26.4" in deps and "casadi" in deps and "gymnasium" in deps and "openai" in deps and "numba" in deps
    assert "DASHSCOPE_API_KEY" in deps and "LLM_VEHICLE_MODEL=qwen-turbo" in deps
    assert "missing gymnasium/casadi" in deps and "no API key/network call" in deps
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    assert "No model weights/checkpoints in repo" in d["weights"]["available"]
    assert "DASHSCOPE_API_KEY" in d["weights"]["available"] and "not called" in d["weights"]["available"]
    assert d["code"]["available"] is True and d["code"]["verified"] is True
    assert d["code"]["repo"] == "https://github.com/RedwhiskeredBulbul/llmgame" and d["code"]["commit"] == COMMIT
    rs = d["code"]["release_scope"]
    assert COMMIT in rs and "2026-11-17T12:33:10Z" in rs and "created 2026-10-28T14:21:06Z" in rs
    assert "pushed 2026-11-17T12:33:11Z" in rs and "API size 130,466KB" in rs and "0 stars/0 forks" in rs
    assert "license None" in rs and "7 commits" in rs and "tree 23,682 entries/19,362 blobs/323,097,683B raw" in rs
    assert "curated snapshot 6 root files + code/ 153 files/1,284,966B" in rs and "93 Python/25,573 lines" in rs
    assert "47 JSON; 4 MD; 3 TXT; 2 no-ext; 1 .example; 1 JS; 1 CSS; 1 HTML" in rs
    assert "excluded 19,209 files/321,812,717B" in rs and "simulation_results 19,054 files/308,384,170B" in rs
    assert "experiment_results 127 files/19,779B" in rs and "docs/ 28 files/13,408,768B" in rs
    cc = d["code"]["cpu_check"]
    assert "93 Python AST pass (25,573 lines)" in cc and "47 JSON parse pass" in cc
    assert "tests.test_vehicle_type_evaluation 5 tests OK in 0.001s" in cc
    assert "gymnasium/casadi missing" in cc and "no online LLM/API call" in cc

    assert audit["arxiv"] == "2612.09686v1" and audit["paper_date"] == "2026-12-06"
    assert audit["paper_tables"] == 3 and audit["paper_figures"] == 9
    assert audit["paper_html_tables"] == 3 and audit["paper_html_figures"] == 9
    assert audit["paper_license"] == "arXiv nonexclusive-distrib 1.0"
    assert audit["authors"] == d["authors"] and audit["project_page"] == d["project_page"]
    assert audit["repo_link"] == d["code"]["repo"] and audit["repo_verified"] is True and audit["commit"] == COMMIT
    assert "NO root LICENSE / NO NOTICE" in audit["repo_license"]
    assert audit["weights_verified"] is False and audit["weights_downloaded"] is False
    assert audit["dataset_verified"] is False and audit["dataset_downloaded"] is False
    assert "153 files/1,284,966B" in audit["local_code_check"] and "93 Python/25,573 lines" in audit["local_code_check"]
    assert "unittest tests.test_vehicle_type_evaluation 5 tests OK" in audit["local_code_check"]
    assert "gymnasium/casadi missing" in audit["local_code_check"]
    assert "2612.09686v1" in source and "2612.09686" in abstract
    assert "未实测" in source and "未实测" in abstract and "未实测" in audit["notes"]
    assert d["unmeasured"] == "未实测" and any("未实测" in n for n in d["notes"])
    assert "does not change" in source.lower() and "does not change" in abstract.lower()
    assert "NOT root LICENSE" in commits or "NO root LICENSE" in commits
    assert COMMIT in commits and "23,682 entries / 19,362 blobs / 323,097,683 bytes raw" in commits
    commit_lines = commits.split("commits (latest first):\n", 1)[1].strip().splitlines()
    assert len(commit_lines) == 7
    assert commit_lines[0].startswith(COMMIT + " 2026-11-17T12:33:10Z")
    assert commit_lines[-1].startswith("44c9c8f296c0fd0fa5d5073e6733309ff518552e 2026-10-28T14:22:12Z")
    assert "Initial release: LLM game decision model, four environments, and experiment artifacts" in commit_lines[-1]

    mr = d["metrics_results"]
    assert "50 random seeds" in mr["dataset"] and "1,332 vehicle-query samples" in mr["dataset"]
    t1 = mr["table1_intention"]
    assert "All vehicles 1332 samples, 70.9, 0.702, 0.427, 84.6" in t1
    assert "Key vehicles 523, 96.9, 0.960, 0.158, 99.8" in t1
    assert "Background vehicles 809, 54.0, 0.533, 0.601, 74.8" in t1
    assert "0.97s" in t1 and "48.8% first observation -> 54.0%" in t1 and "+15.3pp" in t1
    t2 = mr["table2_ablation"]
    assert "Full Model SR 100.0% (50/50), 0 collisions, avg merge time 13.80s, avg speed 6.97 m/s" in t2
    assert "Uniform Belief SR 74.0% (37/50), 13 collisions, avg merge time 19.43s, avg speed 6.99 m/s" in t2
    t3 = mr["table3_simulation"]
    assert "Highway cruising: DiLu 78/23.30/0.43/23.92; DQN 48/24.52/6.17/7.45; PPO 100/22.47/0.41/31.88" in t3
    assert "THCAD 100/25.46/0.38/8.65; Ours-Urgent 100/27.76/0.12/9.32; Ours-Unhurried 100/27.30/0.10/10.54" in t3
    assert "Ramp merging: DiLu 46/15.88/2.01/7.59; DQN 64/18.69/3.72/2.62; PPO 70/16.31/1.96/5.21" in t3
    assert "THCAD 84/14.51/0.32/18.93; Ours-Urgent 100/23.16/0.97/10.32; Ours-Unhurried 100/22.81/0.93/10.55" in t3
    assert "yielding case AV approaches lane boundary at 12s" in mr["field_test"]
    assert "competing case AV approaches at 9s" in mr["field_test"] and "Only two representative qualitative sequences/videos available" in mr["field_test"]
    lim = mr["limitations"]
    assert "no dedicated Limitations section" in lim and "more diverse traffic conditions" in lim
    assert "Only synthetic highway-env 4 scenarios / highway-type interactions and 50 random seeds" in lim and "no root LICENSE/NOTICE" in lim
    assert "qwen-flash-2025-07-28" in lim and "qwen-turbo" in lim
    assert "CARLA0.9.16/B2D0.0.4/fixed-rig6V" in lim
    pipe = d["method"]["pipeline"]
    assert "N_g=5 game set" in pipe and "TopK=3" in pipe and "Frenet" in pipe and "5-frame history" in pipe
    assert "Bayesian-Stackelberg" in pipe and "max(TTC, TTCP)" in pipe and "CasADi" in pipe and "Stanley" in pipe
    assert "step 380" in pipe and "Tongji Smart Town" in pipe and "qwen-flash-2025-07-28" in pipe and "qwen-turbo" in pipe

    ca = d["code_audit"]
    assert "GitHub RedwhiskeredBulbul/llmgame main commit" in ca["repo_check"] and "license None" in ca["repo_check"]
    assert "Snapshot 6 root files" in ca["contents"] and "153 files/1,284,966B" in ca["contents"]
    assert "simulation_results/ 19,054 files/308,384,170B" in ca["excluded"]
    assert "paper PDF 7,541,687B" in ca["excluded"]
    assert "No root LICENSE/NOTICE" in ca["license_note"]

    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False and comp["b2d_eval"] is False
    assert comp["carla_eval"] is False and comp["work_zone"] is False and comp["code_available"] is True
    assert comp["weights_downloaded"] is False and comp["s5_relevant"] is False and comp["s7_candidate"] is False
    assert "No root LICENSE/NOTICE" in comp["blockers"][0]
    assert "Only four highway-env-derived synthetic scenarios" in comp["blockers"][1] and "CARLA0.9.16" in comp["blockers"][1]
    assert "DashScope/OpenAI-compatible API key" in comp["blockers"][2] and "qwen-turbo" in comp["blockers"][2]
    assert "two qualitative Tongji Smart Town sequences" in comp["blockers"][3]
    assert "watchlist only" in comp["s7_role"].lower() and "does not change" in comp["s7_role"].lower()
    assert "watchlist only" in comp["s5_relation"].lower()

    root_files = sorted(p.name for p in REPO.iterdir() if p.is_file())
    assert root_files == ["ABSTRACT.md", "FACTS.json", "SOURCE.md", "commits.txt", "cpu_check_output.txt", "repo_audit.json"], root_files
    assert sorted(p.name for p in REPO.iterdir()) == sorted(root_files + ["code"])
    code = REPO / "code"
    files = sorted(p for p in code.rglob("*") if p.is_file())
    py = sorted(p for p in files if p.suffix == ".py")
    assert len(files) == 153, len(files)
    assert len(py) == 93, len(py)
    assert sum(p.stat().st_size for p in files) == 1284966
    assert sum(len(p.read_text(encoding="utf-8-sig", errors="ignore").splitlines()) for p in py) == 25573
    ext = collections.Counter(p.suffix.lower() for p in files)
    assert ext[".py"] == 93 and ext[".json"] == 47 and ext[".md"] == 4 and ext[".txt"] == 3
    assert ext[""] == 2 and ext[".example"] == 1 and ext[".js"] == 1 and ext[".css"] == 1 and ext[".html"] == 1
    forbidden = {".mp4", ".MP4", ".pdf", ".png", ".jpg", ".jpeg", ".gif", ".webp", ".svg", ".gz", ".pt", ".pth", ".ckpt", ".safetensors", ".whl", ".pyc"}
    for p in files:
        assert p.suffix not in forbidden and p.suffix.lower() not in forbidden, p
        assert "__pycache__" not in str(p) and ".pytest_cache" not in str(p), p
    assert not (code / "LICENSE").exists() and not (code / "LICENSE.md").exists()
    assert not (code / "simulation_results").exists() and not (code / "experiment_results").exists()
    assert not (code / "docs" / "assets" / "paper").exists()
    for p in py:
        ast.parse(p.read_text(encoding="utf-8-sig"))
    jss = sorted(p for p in files if p.suffix.lower() == ".json")
    assert len(jss) == 47
    for p in jss:
        json.loads(p.read_text())

    readme = (code / "README.md").read_text()
    assert "# LLMGame: LLM-Enhanced Game-Theoretic Decision-Making for Autonomous Driving" in readme
    assert "Python 3.11 is recommended" in readme and "DASHSCOPE_API_KEY" in readme
    assert "Available environments are `HighwayEnv`, `MergeEnv`, `AdversarialMergeEnv`, and `CutinEnv`" in readme
    assert "--no-llm" in readme and "Implementations or pretrained weights of the comparison algorithms" in readme
    assert "original ROS deployment workspace" in readme
    req = (code / "requirements.txt").read_text()
    assert "numpy==1.26.4" in req and "casadi" in req and "gymnasium" in req and "openai" in req and "numba" in req
    env_ex = (code / ".env.example").read_text()
    assert "DASHSCOPE_API_KEY=" in env_ex and "LLM_VEHICLE_MODEL=qwen-turbo" in env_ex
    assert "sk-" not in env_ex
    docs_val = (code / "docs" / "validation.md").read_text()
    assert "36 项通过" in docs_val and "2026-10-28" in docs_val
    sv = json.loads((code / "docs" / "structure_verification.json").read_text())
    assert sv["CutinEnv"]["records"] == 129 and sv["HighwayEnv"]["records"] == 153
    assert sv["AdversarialMergeEnv"]["records"] == 21 and sv["MergeEnv"]["records"] == 15
    assert all(v["steps"] == 3 and v["seed"] == 13 and v["status"] == "matched" for v in sv.values())
    page = (code / "docs" / "index.html").read_text()
    assert "LLMGame" in page and "Tongji" in page and "50 / 50" in page and "96.9%" in page
    configs = sorted((code / "configs").glob("*.json"))
    assert len(configs) == 45
    dev_cfg = json.loads((code / "configs" / "ablation_v2_dev.json").read_text())
    assert dev_cfg["protocol_version"] == "ablation-v2-dev-20261016"
    assert dev_cfg["scenarios"] == ["merge", "cutin", "traffic"] and dev_cfg["llm"]["model"] == "qwen-flash"
    assert dev_cfg["decision"]["av_optimizer"] == "scalar_grid" and dev_cfg["llm"]["temperature"] == 0.0
    cut_cfg = json.loads((code / "configs" / "ablation_v2_type_observable_df_cutin_key_scale50.json").read_text())
    assert len(cut_cfg["seeds"]) == 50 and cut_cfg["seeds"][0] == 9900 and cut_cfg["seeds"][-1] == 9949
    assert cut_cfg["llm"]["model"] == "qwen-flash-2025-07-28" and cut_cfg["llm"]["prompt_version"] == "relative_evidence_v5"
    assert cut_cfg["decision"]["route_progress_bonus"] == 50.0
    assert cut_cfg["df_cutin_key"]["required_target_lane"] == 0 and cut_cfg["df_cutin_key"]["horizon_s"] == 40.0
    worker = (code / "model" / "reasoning" / "worker.py").read_text()
    assert 'INTENT_LABELS: Tuple[str, str, str] = ("Yield", "Normal", "Force")' in worker
    assert 'runtime_setting("LLM_VEHICLE_MODEL", "qwen-turbo")' in worker
    assert 'runtime_setting("DASHSCOPE_API_KEY")' in worker and "def parse_llm_response(" in worker
    assert "def smooth_probabilities(" in worker and "relative_evidence_v6b" in worker
    solver = (code / "model" / "game" / "solver.py").read_text()
    assert "class GameSolver:" in solver and "def inject_llm_beliefs(" in solver
    assert "__reward_TTC" in solver and "__reward_delta_TTCP" in solver and "casadi as ca" in solver
    assert "STYLE_PARAMS" in solver and "_prallel_solve_game" in solver
    style = (code / "model" / "game" / "style_params.py").read_text()
    assert 'STYLE_PARAMS = {' in style and '"Aggressive"' in style and '"Normal"' in style and '"Conservative"' in style
    assert '"hv_idm_discount": 0.8' in style and '"hv_idm_discount": 0.3' in style and '"hv_idm_discount": 0.1' in style
    settings = (code / "model" / "settings.py").read_text()
    assert "SIM_DT: float = float(os.getenv(\"SIM_DT\", 0.0792))" in settings
    he_init = (code / "highway_env" / "__init__.py").read_text()
    assert "__version__ = \"1.10.2\"" in he_init
    for env_name in ("CutinEnv", "HighwayEnv", "AdversarialMergeEnv", "MergeEnv"):
        assert env_name in he_init
    runner = (code / "simulation" / "runner.py").read_text()
    assert "use_llm" in runner and "worker.start()" in runner and "inject_llm_beliefs(beliefs)" in runner
    assert "if step == 380:" in runner and 'solver.init_config(AV_style="Aggressive")' in runner
    assert "build_action(trajectory, acceleration, data.ego_state, controller)" in runner

    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
    r = subprocess.run([sys.executable, "-B", "-m", "unittest", "tests.test_vehicle_type_evaluation", "-v"],
                       cwd=code, capture_output=True, text=True, env=env, timeout=60)
    assert r.returncode == 0, (r.stdout, r.stderr)
    combined = r.stdout + r.stderr
    assert "Ran 5 tests" in combined and "OK" in combined
    assert not list(code.rglob("__pycache__")) and not list(code.rglob("*.pyc"))

    lines = [
        "OK: LLMGame paper/HTML v1/project-page/curated GitHub code contract check (CPU only).",
        "  arXiv 2612.09686v1 (2026-12-06, cs.RO, no comments/journal ref, HTML 9 numbered figures/3 numbered tables, PDF not downloaded, paper arXiv nonexclusive-distrib 1.0; 7 authors Hai Lin/Shiyu Fang/Jiarui Zhang/Zhoudong Yan/Yiming Cui/Peng Hang/Jian Sun; Tongji University Key Laboratory of Road and Traffic Engineering of the State Ministry of Education, Shanghai 201804)",
        "  repo RedwhiskeredBulbul/llmgame main commit c5a302c069fabfa26d9a5a098b988f470f9159a8 (2026-11-17T12:33:10Z; created 2026-10-28T14:21:06Z; pushed 2026-11-17T12:33:11Z; API size 130,466KB; 0 stars/0 forks; NO root LICENSE/NOTICE, API license None; 7 commits; tree 23,682 entries/19,362 blobs/323,097,683B raw; curated snapshot 6 root files + code/ 153 files/1,284,966B (93 Python/25,573 lines; 47 JSON; 4 MD; 3 TXT; 2 no-ext; 1 .example; 1 JS; 1 CSS; 1 HTML) excluding 19,209 files/321,812,717B = simulation_results 19,054/308,384,170B + experiment_results 127/19,779B + docs 28/13,408,768B incl paper PDF 7,541,687B; no weights/checkpoints/data/PDF/API keys in snapshot)",
        "  method: slow LLM maps passenger instruction + scene/motion history to bounded Aggressive/Normal/Conservative style parameters and [Yield/Cautious, Normal, Force/Aggressive] beliefs (game set N_g=5, LLM TopK=3, Frenet [lane,delta_s,delta_l,delta_v], 5-frame history, async updates); fast Bayesian-Stackelberg game with lane-keeping/partial-probing/complete-lane-change cubic Hermite branches, safety filtering, TTC/TTCP safety expected over beliefs/min across objects, CasADi solver + optional scalar-grid, 0.0792s execution grid + Stanley steering; 4 highway-env scenarios HighwayEnv/MergeEnv/AdversarialMergeEnv/CutinEnv with IDM/MOBIL Aggressive/Normal/Cautious vehicles calibrated by max-entropy IRL, 50 seeds; online LLM requires DASHSCOPE_API_KEY (paper qwen-flash-2025-07-28 temp0; repo default qwen-turbo); Tongji Smart Town field validation",
        "  results (paper HTML v1, 未实测): Table I intention accuracy all 1332 70.9%/macro-F1 .702/Brier .427/Force-vs-NonForce 84.6%; key 523 96.9%/.960/.158/99.8%; background 809 54.0%/.533/.601/74.8%, mean latency 0.97s; Table II cut-in 50 seeds Full Model SR100.0% (50/50)/0 collisions/13.80s/6.97m/s vs Uniform Belief 74.0% (37/50)/13/19.43s/6.99m/s; Table III highway DiLu78/23.30/.43/23.92, DQN48/24.52/6.17/7.45, PPO100/22.47/.41/31.88, THCAD100/25.46/.38/8.65, Ours-Urgent100/27.76/.12/9.32, Ours-Unhurried100/27.30/.10/10.54; ramp merging DiLu46/15.88/2.01/7.59, DQN64/18.69/3.72/2.62, PPO70/16.31/1.96/5.21, THCAD84/14.51/.32/18.93, Ours-Urgent100/23.16/.97/10.32, Ours-Unhurried100/22.81/.93/10.55; field only two qualitative yielding/competing sequences",
        "  CPU checks: 93 Python AST pass (25,573 lines), 47 JSON parse pass; unittest tests.test_vehicle_type_evaluation 5 tests OK in 0.001s (parsing/invalid-prob rejection/prompt no-ground-truth/temporal smoothing/metrics; no network/API); static README/requirements/.env.example/docs validation/structure_verification/configs(45, 50-seed cutin config)/worker/solver/style_params/settings/4 envs/runner/tests; gymnasium/casadi missing so full simulator/other tests not run; no online LLM API call; no GPU/CUDA/CARLA; no __pycache__/.pyc",
        "  caveats: NO root LICENSE/NOTICE; comparison implementations/weights and original ROS deployment workspace not included; no weights/checkpoints; only 4 synthetic highway-env scenarios/50 seeds; real vehicle only two qualitative Tongji Smart Town sequences; paper qwen-flash-2025-07-28 vs repo default qwen-turbo, project page 5 authors vs arXiv 7, README 'Lin Hai' vs arXiv 'Hai Lin'; no CARLA0.9.16/B2D0.0.4/fixed-rig6V/LiDAR/radar/S5 runtime/LEAD; S7/S5 intention/passenger-aware fast-slow decision-making/human-uncertainty watchlist; not deployable policy/teacher; does not change AlignDrive->SparseDriveV2->HiP-AD order, SafeDriveVLA fallback, or S5 LEAD/CaRL teacher route; 未实测",
    ]
    expected_out = "\n".join(lines) + "\n"
    print("\n".join(lines))
    assert cpu_out == expected_out, "cpu_check_output.txt must exactly match captured test stdout"


if __name__ == "__main__":
    main()
