#!/usr/bin/env python3
"""CPU-only HARP paper/HTML/GitHub code contract check."""
from __future__ import annotations

import ast
import json
import subprocess
import sys

sys.dont_write_bytecode = True
from pathlib import Path
import tomllib

import yaml

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/harp")
COMMIT = "ecda2c160171872c76919d416ec6aac03819d0cd"


def main() -> None:
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()
    commits = (REPO / "commits.txt").read_text()
    cpu_out = (REPO / "cpu_check_output.txt").read_text()

    assert d["model"].startswith("HARP + FLUTE")
    assert d["title"] == "HARP: Hindsight Reflection Autonomously Improves Robot Policies"
    assert d["arxiv"] == "2612.13865"
    assert "v2" in d["version"] and "v1 2026-12-08" in d["version"] and "v2 2026-12-10" in d["version"]
    assert "cs.RO" in d["version"] and "no comments/journal ref" in d["version"]
    assert "21 numbered tables/8 figures" in d["version"]
    assert "PDF not downloaded" in d["version"] and "CC BY 4.0" in d["version"]
    assert "no comments/journal reference/acceptance" in d["venue"]
    assert len(d["authors"]) == 5 and d["authors"][0] == "Catherine Glossop" and d["authors"][-1] == "Sergey Levine"
    assert "University of California, Berkeley" in d["affiliations"]
    assert "CC BY 4.0" in d["license"]["paper"]
    assert "MIT License" in d["license"]["repo"] and "Copyright (c) 2024 OGBench Authors" in d["license"]["repo"]
    assert "Apache-2.0" in d["license"]["repo"] and "Gemma Terms of Use" in d["license"]["repo"]
    assert "cltan/steervla" in d["license"]["repo"] and "cltan/harp-flute-pi" in d["license"]["repo"]
    assert "Gemini-3.7-Flash" in d["license"]["deps"] and "Qwen3.8-27B" in d["license"]["deps"]
    assert "torch==2.8.*" in d["license"]["deps"] and "carla==0.9.16" in d["license"]["deps"]
    assert d["code"]["available"] is True and d["code"]["verified"] is True
    assert d["code"]["repo"] == "https://github.com/harp-flute/harp-flute"
    assert d["code"]["commit"] == COMMIT
    assert "latest" not in d["code"]["release_scope"]
    assert COMMIT in d["code"]["release_scope"] and "2026-12-10T01:06:21Z" in d["code"]["release_scope"]
    assert "tree 454 entries/425 blobs/82,488,420B raw" in d["code"]["release_scope"]
    assert "190 selected text/code files/3,492,517B" in d["code"]["release_scope"]
    assert "167 Python/60,065 lines" in d["code"]["release_scope"]
    assert "12 speed-limit .npy 78,295,796B" in d["code"]["release_scope"]
    assert "223 data/ files 700,107B" in d["code"]["release_scope"]
    assert "167 Python AST-parse pass" in d["code"]["cpu_check"]
    assert "impls/vlas/test_reanchor_cached_chunk.py 3 passed in 0.34s" in d["code"]["cpu_check"]
    assert "remaining 6 test files fail collection" in d["code"]["cpu_check"]
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    assert "no weights/checkpoints in repo tree or downloaded" in d["weights"]["available"]
    assert "Qwen/Qwen3.8-27B" in d["weights"]["available"]
    assert audit["repo_verified"] is True and audit["commit"] == COMMIT
    assert audit["paper_tables"] == 21 and audit["paper_figures"] == 8
    assert audit["paper_license"] == "CC BY 4.0"
    assert audit["paper_v1_date"] == "2026-12-08" and audit["paper_date"] == "2026-12-10"
    assert "MIT License" in audit["repo_license"] and "Gemma Terms of Use" in audit["repo_license"]
    assert audit["project_page"] == "https://harp-flute.github.io/"
    assert audit["weights_verified"] is False and audit["weights_downloaded"] is False
    assert "2612.13865v2" in source and COMMIT in source
    assert "21 numbered tables/8 figures" in source and "CC BY 4.0" in abstract
    assert "未实测" in source and "未实测" in abstract
    assert "does not change" in abstract.lower() and "does not change" in source.lower()
    assert "watchlist" in abstract.lower() and "watchlist" in source.lower()
    assert COMMIT in commits and "2026-12-10T01:06:21Z" in commits
    assert "425 blobs / 82,488,420" in commits and "190 selected text/code files / 3,492,517" in commits
    assert "??" not in json.dumps(d, ensure_ascii=False)

    mr = d["metrics_results"]
    assert "Base 68.54±9.46" in mr["bench2drive_subset_table10"]
    assert "71.01±2.28 (+2.47)" in mr["bench2drive_subset_table10"]
    assert "71.97±1.60 (+3.43)" in mr["bench2drive_subset_table10"]
    assert "HARP+FLUTE 74.39±2.49 (+5.86; relative +8.5%)" in mr["bench2drive_subset_table10"]
    assert "Base 63.53±4.17" in mr["fail2drive_subset_table11"]
    assert "60.44±3.83 (-3.09)" in mr["fail2drive_subset_table11"]
    assert "66.40±0.12 (+2.87)" in mr["fail2drive_subset_table11"]
    assert "HARP+FLUTE 74.65±3.21 (+11.12; relative +17.5%)" in mr["fail2drive_subset_table11"]
    assert "FLUTE inference: description 5.50s + scoring 4 candidates 2.16s = 7.66s" in mr["inference_and_ablation"]
    assert "Qwen3.8-27B 74.65 (77.67) B2D / 74.39 (77.00) F2D" in mr["inference_and_ablation"]
    assert "FLUTE inference 7.66s" in mr["limits"]
    assert "no LiDAR/radar/fixed-rig6V/S5 work-zone/LEAD" in mr["limits"]
    assert "74.39" in audit["notes"] and "74.65" in audit["notes"]
    assert "未实测" in d["notes"][-1]

    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False
    assert comp["b2d_eval"] is False and comp["carla_eval"] is False and comp["work_zone"] is False
    assert comp["code_available"] is True and comp["hierarchical_vla_post_training"] is True
    assert comp["hindsight_reflection"] is True and comp["test_time_vlm_critic"] is True
    assert comp["bench2drive_003"] is True and comp["fail2drive_0915"] is True and comp["s7_candidate"] is False
    assert "Post-training/test-time framework" in comp["blockers"][0]
    assert "Bench2Drive 0.0.3 evaluator on CARLA 0.9.16" in comp["blockers"][1]
    assert "FLUTE inference 7.66s" in comp["blockers"][2]
    assert "No weights/checkpoints in repo" in comp["blockers"][3]
    assert "VLA post-training/test-time safety mitigation watchlist" in comp["s7_role"]
    assert "does not change" in comp["s7_role"].lower() and "no S5" in comp["s5_relation"]
    assert cpu_out.startswith("OK:")

    # Snapshot structure and code hygiene
    root_files = sorted(p.name for p in REPO.iterdir() if p.is_file())
    assert root_files == ["ABSTRACT.md", "FACTS.json", "SOURCE.md", "commits.txt", "cpu_check_output.txt", "repo_audit.json"], root_files
    code = REPO / "code"
    assert code.is_dir()
    assert not (code / "data").exists()
    files = sorted(p for p in code.rglob("*") if p.is_file())
    py = sorted(p for p in files if p.suffix == ".py")
    assert len(files) == 190, len(files)
    assert len(py) == 167, len(py)
    assert sum(p.stat().st_size for p in files) == 3492517
    py_lines = sum(len(p.read_text(errors="ignore").splitlines()) for p in py)
    assert py_lines == 60065, py_lines
    forbidden = {
        ".png", ".jpg", ".jpeg", ".gif", ".webp", ".mp4", ".pdf", ".npy", ".npz", ".xml",
        ".ckpt", ".pth", ".pt", ".bin", ".safetensors", ".pyc",
    }
    for p in files:
        assert p.suffix.lower() not in forbidden, p
        assert "__pycache__" not in str(p) and ".pytest_cache" not in str(p), p
        assert p.stat().st_size < 500_000, p
    for p in py:
        ast.parse(p.read_text(errors="ignore"))
    for p in sorted(code.rglob("*.json")):
        json.loads(p.read_text())
    for p in sorted(code.rglob("*.toml")):
        tomllib.loads(p.read_text())
    for p in sorted(code.rglob("*.yaml")):
        yaml.safe_load(p.read_text())
    for name in ["run_carla.sh", "carla_job.sh"]:
        subprocess.run(["bash", "-n", str(code / name)], check=True)

    # License and key code/text evidence
    assert "MIT License" in (code / "LICENSE").read_text() and "OGBench Authors" in (code / "LICENSE").read_text()
    assert "Apache License" in (code / "impls/vlas/internvl2_runtime/LICENSE").read_text()
    assert "Apache License" in (code / "vendor/openpi/LICENSE").read_text()
    assert "Gemma Terms of Use" in (code / "vendor/openpi/LICENSE_GEMMA.txt").read_text()
    main_pyproject = (code / "pyproject.toml").read_text()
    assert 'requires-python = ">=3.11,<3.12"' in main_pyproject and '"carla==0.9.16"' in main_pyproject
    assert "ogbench-steervla-runtime" in main_pyproject
    flute_pyproject = (code / "FLUTE/pyproject.toml").read_text()
    assert "torch==2.8.*" in flute_pyproject and "transformers>=5.15.1,<6" in flute_pyproject
    readme = (code / "README.md").read_text()
    assert "2645714eb1f3a100217928dd113093cae0779f36" in readme
    assert "bceb18afb7d62e06e990739e013e750d92ad7a88" in readme
    assert "carla==0.9.15" in readme and "GEMINI_API_KEY" in readme
    assert "generalization-wall-1097" in readme and "HARP" in readme and "FLUTE" in readme
    assert "GIT_LFS_SKIP_SMUDGE=1" in readme
    flute_readme = (code / "FLUTE/README.md").read_text()
    assert "Qwen/Qwen3.8-27B" in flute_readme and "risk-weight" in flute_readme
    gmodels = (code / "impls/coaches/gemini_models.py").read_text()
    assert 'DEFAULT_GEMINI_MODEL = "gemini-3.7-flash"' in gmodels
    sim_cfg = (code / "impls/configs/simlingo_steervla_cast_relabel_train_config.py").read_text()
    assert "HL_UPDATE_EVERY_ENV_STEPS = 200" in sim_cfg and "HL_UPDATE_NUM_STEPS = 10" in sim_cfg
    assert "s.hl_lr = 1e-5" in sim_cfg and "s.hl_update_batch_size = 64" in sim_cfg
    assert 's.image_key = "image_viz"' in sim_cfg and "s.cot_temperature = 0.0" in sim_cfg
    cast_cfg = (code / "impls/configs/steervla_cast_relabel_config.py").read_text()
    assert 'hl_freeze_regexes=[".*img.*", ".*embedder.*"]' in cast_cfg
    cast_relabel = (code / "impls/coaches/cast_relabel.py").read_text()
    assert "class OnlineCastRelabelSession" in cast_relabel
    assert 'credit_source="precursor"' in cast_relabel and "action_loss_mask" in cast_relabel
    steervla = (code / "impls/vlas/steervla.py").read_text()
    assert "class SteerVLAActor" in steervla and "def update_hl(" in steervla
    assert "def _reanchor_route_to_current_pose" in steervla
    flute_agent = (code / "impls/flute_agent.py").read_text()
    assert "class FluteAgent" in flute_agent and "QwenActionSelector" in flute_agent
    selector = (code / "impls/qwen_bon_selector.py").read_text()
    assert "class QwenActionSelector" in selector and "/score" in selector
    bon = (code / "FLUTE/vlcritic/bon.py").read_text()
    assert "def choose(" in bon and "crash_threshold" in bon and "traffic_threshold" in bon
    serve = (code / "FLUTE/scripts/serve_bon.py").read_text()
    assert 'default="Qwen/Qwen3.8-27B"' in serve and '"--image-size"' in serve
    test_reanchor = code / "impls/vlas/test_reanchor_cached_chunk.py"
    assert test_reanchor.stat().st_size > 1000
    carla_cfg = yaml.safe_load((code / "impls/configs/carla_config.yaml").read_text())
    assert "fail2drive_carla_root" in carla_cfg and "host" in carla_cfg and "traffic_manager_seed" in carla_cfg

    print("OK: HARP paper/HTML/GitHub code contract check (CPU only).")
    print("  arXiv 2612.13865v2 (v1 2026-12-08/v2 2026-12-10, cs.RO, no comments/journal ref; HTML 21 numbered tables/8 figures; PDF not downloaded; paper CC BY 4.0; UC Berkeley; 5 authors)")
    print("  repo harp-flute/harp-flute main commit ecda2c160171872c76919d416ec6aac03819d0cd (2026-12-10T01:06:21Z; MIT Copyright 2024 OGBench Authors + nested Apache-2.0/Gemma terms; tree 454 entries/425 blobs/82,488,420B raw; snapshot 6 root files + code/ 190 files/3,492,517B (167 Python/60,065 lines) excluding 12 npy/223 data; no weights/checkpoints)")
    print("  method: hierarchical VLA high-level language command + low-level action; HARP hindsight reflection via Gemini-3.7-Flash labels chunks/corrects subtask+new CoT, high-level updates (326.1M trainable, lr1e-5, KL.05, batch64, 10 steps/200 env steps, 10k env steps ~8min sim at 20Hz 1024x512); FLUTE N=4 best-of-N candidates scored by local Qwen3.8-27B critic (512px scene description; crash/offroad/traffic/goal/progress/correctness; thresholds .8; weights crash1/8, others.5, progress.1)")
    print("  results (paper HTML, 未实测): B2D 16-route subset base 68.54 -> HARP 71.01 (+2.47), FLUTE 71.97 (+3.43), HARP+FLUTE 74.39 (+5.86, +8.5%); F2D base 63.53 -> HARP 60.44 (-3.09), FLUTE 66.40 (+2.87), HARP+FLUTE 74.65 (+11.12, +17.5%); HARP alone pi0.5AD 62.64->67.03/28.47->46.50, SteerVLA 62.89->72.11/52.62->48.24; baselines Residual RL 74.67/59.69, YAY Robot 62.93/48.11; FLUTE 7.66s (5.50 desc+2.16 scoring4)")
    print("  CPU checks: 167 Python/60,065 lines AST-pass; 3 JSON/3 TOML/2 YAML/2 shell pass; pure test_reanchor_cached_chunk.py 3 passed in 0.34s; 6 other test files fail collection (jax/ml_collections/torch/py_trees missing); no GPU/CARLA/weights/model/API run")
    print("  caveats: low-level steerability limits; F2D HARP-alone regressions; FLUTE 7.66s too slow; Gemini Qwen3.8-27B APIs/models; HF checkpoints cltan/steervla & cltan/harp-flute-pi not downloaded/verified (API timeout); 16-route subsets not full benchmark; B2D 0.0.3 CARLA 0.9.16 + modified F2D CARLA 0.9.15; no LiDAR/radar/fixed-rig6V/S5 work-zone/LEAD; VLA post-training/test-time safety mitigation watchlist; not S7/S5; 未实测")


if __name__ == "__main__":
    main()
