#!/usr/bin/env python3
"""CPU-only FORGE paper/HTML/curated GitHub code contract check."""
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
warnings.filterwarnings("ignore", category=SyntaxWarning)

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/forge")
COMMIT = "a5deba38edd05fbfddbdfbfb99ce62d750b2800d"


def main() -> None:
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()
    commits = (REPO / "commits.txt").read_text()
    cpu_out = (REPO / "cpu_check_output.txt").read_text()

    assert d["model"].startswith("FORGE")
    assert d["title"] == "FORGE: Towards Adaptive Symbolic Learning for Multimodal Neuro-Symbolic System with Hierarchical Action"
    assert d["arxiv"] == "2612.22230"
    assert "v1" in d["version"] and "2026-12-14" in d["version"] and "cs.AI" in d["version"]
    assert "HTML 7 numbered tables/2 figures" in d["version"] and "PDF not downloaded" in d["version"]
    assert "arXiv nonexclusive-distrib 1.0" in d["version"] and "repo no root LICENSE" in d["version"]
    assert d["authors"] == ["Zihao Deng", "Peijun Ye", "Renrui Zhang", "Jinyi Huang", "Yisheng Lv", "Shanguang Chen"]
    assert any("Chinese Academy of Sciences" in a for a in d["affiliations"]) and any("Tongji University" in a for a in d["affiliations"])
    assert "nonexclusive-distrib 1.0" in d["license"]["paper"]
    assert "NO root LICENSE" in d["license"]["repo"] and "OpenAI-compatible" in d["license"]["repo"]
    assert "torch>=2.5" in d["license"]["deps"] and "DriveLMM" not in d["license"]["deps"]
    assert d["code"]["available"] is True and d["code"]["verified"] is True
    assert d["code"]["repo"] == "https://github.com/ReicheAnimation/ns_drive" and d["code"]["commit"] == COMMIT
    rs = d["code"]["release_scope"]
    assert COMMIT in rs and "2026-12-14T12:52:52Z" in rs and "103 entries/86 blobs/46,427,017B" in rs
    assert "82 selected code/docs/scripts/catalog files/581,595B" in rs and "71 Python/13,061 lines" in rs
    assert "45,845,422B" in rs and "drivelmmo1/DriveLMMo1_TRAIN.json 32,838,945B" in rs
    assert "71 Python AST pass" in d["code"]["cpu_check"] and "test_scene_data` 5 tests OK" in d["code"]["cpu_check"]
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    assert "Qwen3.5-4B" in d["weights"]["available"] and "45,845,422B" in d["weights"]["available"]
    assert audit["repo_verified"] is True and audit["commit"] == COMMIT
    assert audit["paper_tables"] == 7 and audit["paper_figures"] == 2 and audit["paper_date"] == "2026-12-14"
    assert audit["paper_license"] == "arXiv nonexclusive-distrib 1.0"
    assert "NO root LICENSE" in audit["repo_license"]
    assert audit["weights_verified"] is False and audit["weights_downloaded"] is False
    assert "2612.22230v1" in source and COMMIT in source
    assert "7 numbered tables/2 figures" in source and "未实测" in source and "未实测" in abstract
    assert "does not change" in source.lower() and "does not change" in abstract.lower()
    assert COMMIT in commits and "2026-12-14T12:52:52Z" in commits
    assert "86 blobs / 46,427,017" in commits and "82 selected code/docs/scripts/catalog files / 581,595" in commits
    assert "NO root LICENSE" in commits

    mr = d["metrics_results"]
    assert "5,678 template-specific rules" in d["method"]["pipeline"] and "Qwen3.5-4B" in d["method"]["pipeline"]
    assert "0.879" not in mr["planning_table4"] and "0.19/0.34/0.59/Avg0.37" in mr["planning_table4"]
    assert "0.04/0.05/0.18/Avg0.09%" in mr["planning_table4"]
    assert "0.24/0.59/1.26/Avg0.70" in mr["planning_table4"] and "0.03/0.05/0.61/Avg0.23%" in mr["planning_table4"]
    assert "0.404" in mr["proposition_tables1_3"] and "0.498/0.449/0.472" in mr["proposition_tables1_3"]
    assert "v3 Avoid 0.6967/0.2326/0.3727/0.0899" in mr["ablations_tables5_7"]
    assert "v3 0.2326 vs 0.3877 (+67%)" in mr["ablations_tables5_7"]
    assert "1.0812/0.4541/0.6351/0.2160" in mr["ablations_tables5_7"]
    assert "Open-loop nuScenes" in mr["limits"] and "no root LICENSE" in mr["limits"]

    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False and comp["b2d_eval"] is False
    assert comp["carla_eval"] is False and comp["work_zone"] is False and comp["code_available"] is True
    assert comp["weights_downloaded"] is False and comp["s5_relevant"] is False and comp["s7_candidate"] is False
    assert "nuScenes open-loop" in comp["blockers"][0] and "NO root LICENSE" in comp["blockers"][2]
    assert "does not change" in comp["s7_role"] and "watchlist" in comp["s5_relation"]
    assert "未实测" in d["notes"][-1] and cpu_out.startswith("OK:")

    root_files = sorted(p.name for p in REPO.iterdir() if p.is_file())
    assert root_files == ["ABSTRACT.md", "FACTS.json", "SOURCE.md", "commits.txt", "cpu_check_output.txt", "repo_audit.json"], root_files
    code = REPO / "code"
    files = sorted(p for p in code.rglob("*") if p.is_file())
    py = sorted(p for p in files if p.suffix == ".py")
    assert len(files) == 82, len(files)
    assert len(py) == 71, len(py)
    assert sum(p.stat().st_size for p in files) == 581595
    assert sum(len(p.read_text(encoding="utf-8-sig", errors="ignore").splitlines()) for p in py) == 13061
    ext = collections.Counter(p.suffix.lower() for p in files)
    assert ext[".py"] == 71 and ext[".md"] == 3 and ext[".json"] == 3 and ext[".sh"] == 3
    assert ext[".txt"] == 1 and ext[""] == 1
    forbidden = {".pt", ".pth", ".ckpt", ".safetensors", ".npy", ".npz", ".pdf", ".png", ".jpg", ".jpeg", ".gif", ".mp4", ".pyc"}
    for p in files:
        assert p.suffix.lower() not in forbidden, p
        assert "__pycache__" not in str(p) and ".pytest_cache" not in str(p), p
    assert not (code / "drivelmmo1").exists()
    assert not any("LICENSE" in str(p).upper() for p in files)
    for p in py:
        ast.parse(p.read_text(encoding="utf-8-sig"))
    jss = sorted(p for p in files if p.suffix.lower() == ".json")
    assert len(jss) == 3
    for p in jss:
        json.loads(p.read_text())
    shs = sorted(p for p in files if p.suffix.lower() == ".sh")
    assert len(shs) == 3
    for p in shs:
        subprocess.run(["bash", "-n", str(p)], check=True)
    inspect = json.loads((code / "driving_knowledge_pipeline/proposition_catalog_v1.json").read_text())
    assert isinstance(inspect, (dict, list)) and inspect
    readme = (code / "README.md").read_text()
    assert "FORGE" in readme and "Qwen/Qwen3.5-4B" in readme and "OPENAI_API_KEY" in readme
    assert "python smoke_public_training.py" in readme and "python smoke_pipeline.py" in readme
    reqs = (code / "requirements.txt").read_text()
    assert "torch>=2.5" in reqs and "transformers>=5.3,<6" in reqs and "openai>=1" in reqs
    stages = (code / "run_pipeline.sh").read_text()
    for stage in ["annotate", "data", "sft", "cache", "symbolic", "index", "planner"]:
        assert stage in stages, stage
    assert "380" in (code / "run_planner.sh").read_text() and "torch.distributed.run" in (code / "run_planner.sh").read_text()
    util = (code / "symbolic_learning/rule_utility_learn.py").read_text()
    assert "stable_softmax" in util and "classification_prf" in util
    assert "5,678" in abstract or "5,678" in source
    assert "0.09" in abstract and "0.23" in abstract
    # Pure-Python offline unit test (no torch/data/API)
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
    r = subprocess.run([sys.executable, "-B", "-m", "unittest", "test_scene_data"], cwd=code, env=env, capture_output=True, text=True)
    assert r.returncode == 0, r.stdout + "\n" + r.stderr
    assert "Ran 5 tests" in (r.stdout + r.stderr) and "OK" in (r.stdout + r.stderr)

    print("OK: FORGE paper/HTML/curated GitHub code contract check (CPU only).")
    print("  arXiv 2612.22230v1 (2026-12-14, cs.AI, no comments/journal ref, HTML 7 numbered tables/2 figures, PDF not downloaded, paper arXiv nonexclusive-distrib 1.0; Zihao Deng/Peijun Ye/Renrui Zhang/Jinyi Huang/Yisheng Lv/Shanguang Chen; CAS Institute of Automation/UCAS/Tongji/National Key Lab Human Factors Engineering)")
    print("  repo ReicheAnimation/ns_drive main commit a5deba38edd05fbfddbdfbfb99ce62d750b2800d (2026-12-14T12:52:52Z; created 2026-04-01; API size 6,250KB; NO root LICENSE; tree 103 entries/86 blobs/46,427,017B raw; curated snapshot 6 root files + code/ 82 files/581,595B (71 Python/13,061 lines; 3 MD/3 JSON/3 SH/requirements.txt/.gitignore); excluded 4 drivelmmo1 JSON 45,845,422B (TRAIN 32,838,945B/TEST 7,511,749B/TEST_action_only 2,430,713B/question_templates 3,064,015B); no weights/checkpoints/data downloaded)")
    print("  method: adaptive neuro-symbolic auto-formalization: proposition catalog + typed production rules (5,678 template-specific rules from DriveLMM-o1; templates avoid_collision/least_likely/safest_action); Qwen3.5-4B multimodal proposition grounding (OPSD+GRPO); KB retrieval + learned ACT-R utilities/top-K gates -> symbolic decision conditions every denoising step of diffusion-transformer planner (adapts Diffusion Planner) on nuScenes open-loop; pipeline annotate(OpenAI-compatible API)->data->sft(4 GPUs)->cache->symbolic->index->planner(380 epochs 8 GPUs)")
    print("  results (paper HTML, 未实测): Table1 proposition test SFT .416/.394/.404 vs OPSD+GRPO greedy .498/.449/.472/beam .504/.442/.471/majority .466/.504/.482; Table3 top-16 learned F1 .7405 vs zero .6298, full .7398 vs .5467; Table4 nuScenes open-loop FORGE ST-P3 L2 .19/.34/.59/Avg .37, collision .04/.05/.18/.09%; UniAD L2 .24/.59/1.26/.70, collision .03/.05/.61/.23%; Table5 v3 Avoid .6967/.2326/.3727/.0899 vs v2 all .6569/.3046/.3443/.1325; Table6 learned vs zero utilities collision v2 .3046/.3710 (+22%), v3 .2326/.3877 (+67%), v4 .3932/.4365 (+11%), v5 .3212/.2658 (-17%); Table7 random symbolic decision U-L2 1.0812/U-Coll .4541/S-L2 .6351/S-Coll .2160")
    print("  CPU checks: 71 Python AST pass; 3 JSON parse; 3 SH bash -n; pure-Python `unittest test_scene_data` 5 tests OK; smoke_public_training.py/smoke_pipeline.py need torch/PIL/Qwen/OpenAI not run; static README/stages/requirements/scripts/catalog; no GPU/CUDA/data/weights/API; no __pycache__/.pyc")
    print("  caveats: open-loop nuScenes only (no CARLA0.9.16/B2D closed-loop); 3 templates, long-tailed propositions (~5,000 training cases); Qwen3.5-4B + OpenAI-compatible annotation API fees/credentials + 4/1/8 GPUs; repo NO root LICENSE and credits Diffusion Planner/UniAD without license files; data JSON 45.8MB excluded/weights not included; no fixed-rig 6V/LiDAR/radar/S5 runtime/LEAD; S7/S5 planner/knowledge-grounding watchlist; not deployable policy/teacher; does not change AlignDrive->SparseDriveV2->HiP-AD order, SafeDriveVLA fallback, or S5 LEAD/CaRL teacher route; 未实测")


if __name__ == "__main__":
    main()
