#!/usr/bin/env python3
"""CPU-only DriveMirror paper/HTML v1/project-page/curated GitHub benchmark/toolkit snapshot contract check."""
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

import yaml

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/drivemirror")
COMMIT = "c42b4c7c57c367099ebc9c2bc5a6fd020a36532c"


def main() -> None:
    warnings.filterwarnings("ignore", category=SyntaxWarning)
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()
    commits = (REPO / "commits.txt").read_text()
    cpu_out = (REPO / "cpu_check_output.txt").read_text()

    assert d["model"].startswith("DriveMirror (benchmark and evaluation toolkit")
    assert d["title"] == "DriveMirror: Benchmarking Executable Driving Scene Construction from Video and Language"
    assert d["arxiv"] == "2612.29442"
    ver = d["version"]
    assert "v1" in ver and "2026-12-17" in ver and "cs.CV" in ver
    assert "The benchmark data and evaluation toolkit are available at this https URL" in ver
    assert "no journal ref" in ver and "HTML 8 tables/12 figures" in ver and "PDF not downloaded" in ver
    assert "CC BY 4.0" in ver and "MIT" in ver and "CC BY-NC-SA 4.0" in ver
    assert d["authors"] == ["Xin Zhou", "Zongchuang Zhao", "Zhibo Yang", "Zhaohai Li", "Dingkang Liang", "Xiang Bai"]
    aff = " ".join(d["affiliations"])
    assert "Huazhong University of Science and Technology" in aff and "Alibaba Token Hub" in aff
    assert "equal contribution" in aff and "project lead" in aff
    assert d["project_page"].startswith("https://h-embodvis.github.io/DriveMirror/") and "HTTP 200" in d["project_page"]
    assert "CC BY 4.0" in d["license"]["paper"]
    lic = d["license"]["repo"]
    assert "MIT LICENSE 1,080B" in lic and "The DriveMirror Authors" in lic
    assert "LICENSE-DATA 1,622B" in lic and "CC BY-NC-SA 4.0" in lic
    assert "PhysicalAI-AV" in lic and "NAVSIM/OpenScene" in lic and "nuScenes" in lic
    deps = d["license"]["deps"]
    assert "numpy>=1.26,<3" in deps and "Pillow>=10" in deps and "harbor==0.23.0" in deps
    assert "torch>=2.4" in deps and "torchmetrics==1.8.2" in deps and "torch-fidelity==0.3.0" in deps
    assert "python>=3.12" in deps.lower() or "Python>=3.12" in deps
    assert "Blender 5.2.2 LTS" in deps and "Codex CLI 0.153.4" in deps and "Claude Code 2.1.263" in deps
    assert "not installed" in deps and "no GPU" in deps
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    assert "No trained model weights/checkpoints in repo" in d["weights"]["available"]
    assert "data/ and docs/assets/ excluded" in d["weights"]["available"]
    assert "Qwen-Drive-1.0" in d["weights"]["available"] and "MiniMax-H3/Cosmos3-Nano" in d["weights"]["available"]
    assert d["code"]["available"] is True and d["code"]["verified"] is True
    assert d["code"]["repo"] == "https://github.com/H-EmbodVis/DriveMirror" and d["code"]["commit"] == COMMIT
    rs = d["code"]["release_scope"]
    assert COMMIT in rs and "2026-12-18T06:50:53Z" in rs and "created 2026-12-07T08:47:13Z" in rs
    assert "pushed 2026-12-18T06:51:14Z" in rs and "API size 195,128KB" in rs and "32 stars/0 forks" in rs
    assert "MIT license" in rs and "1 commit" in rs and "0 releases" in rs
    assert "tree 753 entries/711 blobs/14,733,125B raw" in rs
    assert "6 root files + code/ 156 files/1,187,419B" in rs and "98 Python/16,941 lines" in rs
    assert "excluded 555 blobs/13,545,706B" in rs and "data/ 547 files/8,475,779B" in rs
    assert "docs/assets/ 8 images/5,069,927B" in rs and "no data/media/weights/PDF in snapshot" in rs
    cc = d["code"]["cpu_check"]
    assert "98 Python AST (16,941 lines) pass" in cc and "1 YAML safe_load pass" in cc
    assert "1 JSON parse pass" in cc and "6 shell scripts bash -n pass" in cc
    assert "python3 -m drivemirror --help and --version (1.0.0) pass" in cc
    assert "no unit test suite" in cc and "not executed" in cc and "no GPU/CUDA/CARLA" in cc

    assert audit["arxiv"] == "2612.29442v1" and audit["paper_date"] == "2026-12-17"
    assert audit["paper_tables"] == 8 and audit["paper_figures"] == 12
    assert audit["paper_html_tables"] == 8 and audit["paper_html_figures"] == 12
    assert audit["paper_license"] == "CC BY 4.0"
    assert audit["authors"] == d["authors"] and audit["project_page"].startswith("https://h-embodvis.github.io/DriveMirror/")
    assert audit["repo_link"] == d["code"]["repo"] and audit["repo_verified"] is True and audit["commit"] == COMMIT
    rl = audit["repo_license"]
    assert "MIT LICENSE 1,080B" in rl and "LICENSE-DATA 1,622B" in rl and "CC BY-NC-SA 4.0" in rl
    assert "PhysicalAI-AV" in rl and "nuScenes" in rl and "CC BY 4.0" in rl
    assert audit["weights_verified"] is False and audit["weights_downloaded"] is False
    assert audit["dataset_verified"] is False and audit["dataset_downloaded"] is False
    lc = audit["local_code_check"]
    assert "156 files/1,187,419B" in lc and "98 Python/16,941 lines" in lc
    assert "excluded 555 blobs/13,545,706B" in lc and "data/ 547/8,475,779B" in lc
    assert "docs/assets/ 8 images/5,069,927B" in lc and "no caches" in lc
    assert "2612.29442v1" in source and "2612.29442" in abstract
    assert "未实测" in source and "未实测" in abstract and "未实测" in audit["notes"]
    assert d["unmeasured"] == "未实测" and any("未实测" in n for n in d["notes"])
    assert "does not change" in source.lower() and "does not change" in abstract.lower()
    assert COMMIT in commits and "2026-12-18T06:50:53Z" in commits and "1 total" in commits

    pipe = d["method"]["pipeline"]
    assert "Video-to-code (V2C)" in pipe and "Image-and-text-to-code (IT2C)" in pipe
    assert "100 disjoint clips per task" in pipe and "60 PhysicalAI-AV, 20 NAVSIM/nuPlan, 20 nuScenes" in pipe
    assert "1280x720, 24 fps, 192 frames" in pipe and "17 poses" in pipe
    assert "Basic B1-B8" in pipe and "Static S1-S6" in pipe and "Dynamic D1-D3" in pipe
    assert "15 fixed BEV questions" in pipe and "C1-C4" in pipe and "T1-T6" in pipe and "M1-M5" in pipe
    assert "CD within 50m" in pipe and "AbsRel" in pipe and "delta1" in pipe
    assert "FID/FVD over front+front_left+front_right" in pipe and "ADE/FDE" in pipe
    assert "Harbor 0.23.0" in pipe and "15 frontier models" in pipe

    mr = d["metrics_results"]
    assert "200 clips = 100 V2C + 100 IT2C" in mr["dataset"] and "no CARLA0.9.16/B2D0.0.4/fixed-rig6V/S5/LEAD" in mr["dataset"]
    rb = mr["rubric_banks"]
    assert "V2C 1,884 rubrics / 4,466 checkpoints" in rb and "Basic 792/840" in rb and "Static 729/2,542" in rb
    assert "Dynamic 363/1,084" in rb and "IT2C 1,338/3,267" in rb and "Basic 501/502" in rb
    assert "Static 505/1,672" in rb and "Dynamic 332/1,093" in rb and "15 fixed questions" in rb
    assert "V2C 1,038 rubrics/questions" in rb and "IT2C 998" in rb and "1.4-2.3%" in rb and "1.2-4.7%" in rb
    t1 = mr["table1_comparison"]
    assert "BlenderGym" in t1 and "3DCodeBench" in t1 and "BlenderWorld" in t1 and "4DCodeBench" in t1
    assert "BVB" in t1 and "CineRecon" in t1 and "Video2World" in t1 and "Real2Gym" in t1 and "DrivingGen" in t1
    assert "DriveMirror (V and I+T+tau" in t1
    t2 = mr["table2_main_results"]
    assert "Claude Sonnet 5.5 Rubric 59.4 / CP 72.5 / Plaus 36.0 / CD 0.85m / AbsRel 12.5% / delta1 86.0%" in t2
    assert "FID 52.2 / FVD 274.9 / ADE 1.03m / FDE 2.01m" in t2
    assert "Claude Opus 5.5 56.1/69.2/40.0 (best plausibility), CD 0.70 best" in t2
    assert "ADE 0.90 best, FDE 1.72 best" in t2
    assert "GPT-6 Astra 58.8/71.3/32.9" in t2 and "DeepSeek-V4.1-Flash 37.9/41.2/28.3" in t2
    assert "Grok 4.7 26.2/21.0/24.3" in t2 and "GPT-6 Astra 71.0/84.7/47.6" in t2
    assert "Claude Opus 5.5 70.1/84.7/53.7 best plausibility" in t2 and "Doubao-Seed-2.1-Pro 33.8/39.9/16.5" in t2
    t3 = mr["table3_judge_agreement"]
    assert "0.989/0.994/0.935" in t3 and "0.985/0.991/0.952" in t3 and "0.905" in t3
    assert "0.950-0.974" in t3 and "76-83%" in t3 and "88.6 V2C/82.2 IT2C" in t3
    t4 = mr["table4_ablations"]
    assert "Claude Code 36.4/38.7/24.9; 48.8/67.0/32.5" in t4 and "Codex 37.2/39.7/25.7" in t4
    assert "Qoder CLI 33.8/34.6/21.9" in t4 and "<5 points" in t4
    app = mr["appendix_tables"]
    assert "B1-B8" in app and "S1-S6" in app and "D1-D3" in app and "Table A3" in app and "Table A4" in app
    pol = mr["policy_use_and_limitations"]
    assert "22.3m original -> 5.3m" in pol and "3.1s" in pol and "2.6s" in pol
    assert "18.1% across 86 windows" in pol and "17.4%" in pol and "16.9%" in pol
    assert "MiniMax-H3/Cosmos3-Nano" in pol and "CARLA" in pol
    assert "multi-turn long-horizon" in pol and "millions of output tokens" in pol
    assert "LLM judge" in pol and "25-clip subsets" in pol and "no CARLA0.9.16/B2D0.0.4" in pol

    ca = d["code_audit"]
    assert "GitHub H-EmbodVis/DriveMirror" in ca["repo_check"] and COMMIT in ca["repo_check"]
    assert "195,128KB" in ca["repo_check"] and "32 stars/0 forks" in ca["repo_check"]
    assert "tree 753 entries/711 blobs/14,733,125B raw" in ca["repo_check"]
    assert "156 files/1,187,419B" in ca["contents"] and "drivemirror/ 124 files" in ca["contents"]
    assert "eval/fidelity 14 files" in ca["contents"] and "eval/plausibility 29 files" in ca["contents"]
    assert "eval/geometry 11 files" in ca["contents"] and "eval/ego 7 files" in ca["contents"]
    assert "eval/appearance 10 files" in ca["contents"] and "results/" in ca["contents"]
    tr = ca["tests_runtime"]
    assert "98 Python AST (16,941 lines) pass" in tr and "1 YAML safe_load pass" in tr
    assert "1 JSON parse pass" in tr and "6 shell scripts bash -n pass" in tr
    assert "drivemirror 1.0.0" in tr and "no unit test suite" in tr and "no __pycache__/.pyc" in tr
    ln = ca["license_note"]
    assert "CC BY 4.0" in ln and "MIT LICENSE 1,080B" in ln and "CC BY-NC-SA 4.0" in ln and "PhysicalAI-AV" in ln

    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False and comp["b2d_eval"] is False
    assert comp["carla_eval"] is False and comp["work_zone"] is False and comp["code_available"] is True
    assert comp["weights_downloaded"] is False and comp["s5_relevant"] is False and comp["s7_candidate"] is False
    assert "data/ 547 files/8,475,779B + docs/assets/ 8 images/5,069,927B excluded" in comp["blockers"][0]
    assert "No trained policy weights/checkpoints in repo" in comp["blockers"][1]
    assert "not a deployable S7 driving policy/teacher" in comp["blockers"][2]
    assert "paper CC BY 4.0, code MIT, data/docs/assets CC BY-NC-SA 4.0" in comp["blockers"][3]
    assert "watchlist only" in comp["s7_role"].lower() and "does not change" in comp["s7_role"].lower()
    assert "watchlist only" in comp["s5_relation"].lower()

    root_files = sorted(p.name for p in REPO.iterdir() if p.is_file())
    assert root_files == ["ABSTRACT.md", "FACTS.json", "SOURCE.md", "commits.txt", "cpu_check_output.txt", "repo_audit.json"], root_files
    assert sorted(p.name for p in REPO.iterdir()) == sorted(root_files + ["code"])
    code = REPO / "code"
    files = sorted(p for p in code.rglob("*") if p.is_file())
    py = sorted(p for p in files if p.suffix == ".py")
    yml = sorted(p for p in files if p.suffix in (".yaml", ".yml"))
    js = sorted(p for p in files if p.suffix == ".json")
    sh = sorted(p for p in files if p.suffix == ".sh")
    assert len(files) == 156 and len(py) == 98 and len(yml) == 1 and len(js) == 1 and len(sh) == 6
    assert sum(p.stat().st_size for p in files) == 1187419
    assert sum(len(p.read_text(encoding="utf-8", errors="ignore").splitlines()) for p in py) == 16941
    ext = collections.Counter(p.suffix.lower() if p.suffix else p.name for p in files)
    assert ext[".py"] == 98 and ext[".md"] == 39 and ext[".sh"] == 6 and ext[".toml"] == 2 and ext[".txt"] == 2
    assert ext[".json"] == 1 and ext[".yaml"] == 1 and ext[".gitignore"] == 1 and ext[".cff"] == 1
    assert ext["LICENSE"] == 1 and ext["LICENSE-DATA"] == 1 and ext["Dockerfile"] == 1 and ext[".agent"] == 1 and ext[".verifier"] == 1
    forbidden = {".png", ".jpg", ".jpeg", ".gif", ".webp", ".svg", ".pdf", ".mp4", ".pt", ".pth", ".ckpt", ".safetensors", ".npy", ".npz", ".pkl", ".pickle", ".whl", ".pyc", ".bin", ".zip", ".bag", ".gz"}
    for p in files:
        assert p.suffix.lower() not in forbidden, p
        assert "__pycache__" not in str(p) and ".pytest_cache" not in str(p) and ".git" not in p.parts, p
    assert not (code / "data").exists() and not (code / "docs" / "assets").exists()
    assert (code / "drivemirror" / "generation" / "harbor_assets" / "Dockerfile.agent").is_file()
    assert (code / "drivemirror" / "generation" / "harbor_assets" / "Dockerfile.verifier").is_file()
    for p in py:
        ast.parse(p.read_text(encoding="utf-8", errors="ignore"))
    for p in yml:
        yaml.safe_load(p.read_text(encoding="utf-8", errors="ignore"))
    for p in js:
        json.loads(p.read_text(encoding="utf-8", errors="ignore"))
    for p in sh:
        r = subprocess.run(["bash", "-n", str(p)], capture_output=True, text=True)
        assert r.returncode == 0, (p, r.stderr)

    compose = yaml.safe_load((code / "drivemirror" / "generation" / "harbor_assets" / "docker-gpu.compose.yaml").read_text())
    assert "services" in compose and "main" in compose["services"]
    lock = json.loads((code / "drivemirror" / "eval" / "plausibility" / "prompts" / "prompt_lock.json").read_text())
    assert lock["schema"] == "drivemirror-bev-scoring-prompt-lock/1"
    assert lock["version"] == "three-verdicts-v3.2" and lock["allowed_verdicts"] == ["pass", "fail", "unassessable"]
    assert lock["shared_across_candidate_models"] is True and lock["files"]["scoring_prompt"]["sha256"]
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1", PYTHONPATH=str(code))
    r = subprocess.run([sys.executable, "-m", "drivemirror", "--help"], cwd=code, env=env, capture_output=True, text=True)
    assert r.returncode == 0, r.stderr + r.stdout
    assert "data" in r.stdout and "gen" in r.stdout and "eval" in r.stdout and "results" in r.stdout
    r = subprocess.run([sys.executable, "-m", "drivemirror", "--version"], cwd=code, env=env, capture_output=True, text=True)
    assert r.returncode == 0 and r.stdout.strip() == "drivemirror 1.0.0", r.stdout + r.stderr
    assert not list(code.rglob("__pycache__"))

    readme = (code / "README.md").read_text()
    assert "DriveMirror" in readme and "V2C" in readme and "IT2C" in readme and "Harbor" in readme
    assert "100 (60 PhysicalAI-AV, 20 NAVSIM, 20 nuScenes)" in readme
    lic_txt = (code / "LICENSE").read_text()
    assert "MIT License" in lic_txt and "Copyright (c) 2026 The DriveMirror Authors" in lic_txt
    data_lic = (code / "LICENSE-DATA").read_text()
    assert "CC BY-NC-SA 4.0" in data_lic and "PhysicalAI-Autonomous-Vehicles" in data_lic
    assert "nuScenes and nuPlan (Motional)" in data_lic and "NAVSIM / OpenScene" in data_lic
    pyproj = (code / "pyproject.toml").read_text()
    assert 'name = "drivemirror"' in pyproj and 'version = "1.0.0"' in pyproj
    assert "harbor==0.23.0" in pyproj and "torch>=2.4" in pyproj and "torch-fidelity==0.3.0" in pyproj
    assert "requires-python = \">=3.10\"" in pyproj
    data_md = (code / "docs" / "data.md").read_text()
    assert "No source data is redistributed" in data_md and "1280x720" in data_md
    fidelity_md = (code / "docs" / "eval_fidelity.md").read_text()
    assert "unscored" in fidelity_md and "unassessable" in fidelity_md
    plaus_md = (code / "docs" / "eval_plausibility.md").read_text()
    assert "15 questions" in plaus_md and "1,038" in plaus_md and "998" in plaus_md
    geometry_md = (code / "docs" / "eval_geometry.md").read_text()
    assert "front-view Chamfer distance" in geometry_md and "AbsRel" in geometry_md
    appearance_md = (code / "docs" / "eval_appearance.md").read_text()
    assert "600 clips, 9,600 frames" in appearance_md and "torchmetrics" in appearance_md
    docker_agent = (code / "drivemirror" / "generation" / "harbor_assets" / "Dockerfile.agent").read_text()
    assert "Blender 5.2.2" in docker_agent or "Blender 5.2" in docker_agent
    assert "@openai/codex@0.153.4" in docker_agent and "@anthropic-ai/claude-code@2.1.263" in docker_agent
    docker_ver = (code / "drivemirror" / "generation" / "harbor_assets" / "Dockerfile.verifier").read_text()
    assert "python:3.11-slim-bookworm" in docker_ver and "check_submission.py" in docker_ver

    lines = [
        "OK: DriveMirror paper/HTML v1/project-page/curated GitHub benchmark/toolkit snapshot contract check (CPU only).",
        "  arXiv 2612.29442v1 (2026-12-17, cs.CV, comments 'The benchmark data and evaluation toolkit are available at this https URL', no journal ref, HTML 8 tables/12 figures, PDF not downloaded, paper CC BY 4.0; 6 authors Xin Zhou*/Zongchuang Zhao*/Zhibo Yang†/Zhaohai Li/Dingkang Liang†/Xiang Bai; HUST + Alibaba Token Hub; project page https://h-embodvis.github.io/DriveMirror/ HTTP 200)",
        "  repo H-EmbodVis/DriveMirror main commit c42b4c7c57c367099ebc9c2bc5a6fd020a36532c (2026-12-18T06:50:53Z init commit; created 2026-12-07T08:47:13Z; pushed 2026-12-18T06:51:14Z; API 195,128KB; 32 stars/0 forks; MIT license; 1 commit; 0 releases; tree 753 entries/711 blobs/14,733,125B raw; snapshot 6 root + code/ 156 files/1,187,419B: 98 Python/16,941 lines, 39 MD, 6 SH, 2 TOML, 2 TXT, 1 JSON, 1 YAML, CITATION.cff, LICENSE, LICENSE-DATA, Dockerfile + Dockerfile.agent + Dockerfile.verifier; excluded 555 blobs/13,545,706B = data/ 547/8,475,779B + docs/assets/ 8/5,069,927B)",
        "  benchmark: V2C + IT2C, 100 disjoint clips each (60 PhysicalAI-AV, 20 NAVSIM/nuPlan, 20 nuScenes), 8s 24fps 1280x720 192 frames; fidelity banks V2C 1,884 rubrics/4,466 CPs (Basic 792/840, Static 729/2,542, Dynamic 363/1,084), IT2C 1,338/3,267 (Basic 501/502, Static 505/1,672, Dynamic 332/1,093); plausibility 15 fixed questions C1-C4/T1-T6/M1-M5, V2C 1,038, IT2C 998; 17 sub-dimensions B1-B8/S1-S6/D1-D3; geometry virtual LiDAR 5 frames, appearance FID/FVD 600 clips/9,600 frames, V2C ADE/FDE",
        "  results (HTML v1, 未实测): Table 2 V2C best Claude Sonnet 5.5 rubric 59.4/CP 72.5/plaus 36.0/CD 0.85/AbsRel 12.5/delta1 86.0/FID 52.2/FVD 274.9/ADE 1.03/FDE 2.01, Claude Opus 5.5 plaus 40.0/CD 0.70/AbsRel 10.6/delta1 88.2/ADE 0.90/FDE 1.72, GPT-6 Astra 58.8/71.3/32.9, DeepSeek-V4.1-Flash 37.9/41.2/28.3, Grok 4.7 lowest 26.2/21.0/24.3; IT2C best GPT-6 Astra 71.0/84.7/47.6, Claude Opus plaus 53.7/CD 0.89/FID 51.8/FVD 246.3, Doubao lowest 33.8/39.9/16.5; judge Pearson 0.905-0.997, rank Spearman 0.950-0.974, vote agreement 76-83%; ablations harness <5 points, max effort best",
        "  policy demos: Qwen-Drive-1.0 closed-loop 22.3m->5.3m guard, cone collision 3.1s, SUV 2.6s; action-head fine-tuning ADE -18.1% over 86 windows (dog 17.4%, turkey 16.9%); MiniMax-H3/Cosmos3-Nano drift/blur vs scripted CARLA fixed maps/assets vs GPT-6 Astra Blender",
        "  CPU checks: 98 Python AST (16,941 lines), 1 YAML safe_load, 1 JSON parse, 6 shell bash -n pass; CLI --help and --version 1.0.0 pass; no unit tests; data/ 547 + docs/assets 8 excluded/not downloaded; Blender 5.2.2/Harbor 0.23.0/GPU not exercised; no data/weights/judging/rendering/CARLA; no __pycache__/.pyc",
        "  caveats: paper CC BY 4.0, code MIT, data/docs/assets CC BY-NC-SA 4.0, source datasets own terms (PhysicalAI-AV gated HF, NAVSIM/nuPlan/nuScenes); LLM judge imperfect, 25-clip subsets for judge/ablation, long-horizon costs hours/millions tokens; no policy weights/unit tests; not CARLA0.9.16/B2D0.0.4/fixed-rig6V/S5/LEAD; S7/S5 executable-scene coding-agent benchmark/toolkit watchlist; not policy/teacher; does not change AlignDrive->SparseDriveV2->HiP-AD order, SafeDriveVLA fallback, or S5 LEAD/CaRL teacher route; 未实测",
    ]
    expected_out = "\n".join(lines) + "\n"
    print("\n".join(lines))
    assert cpu_out == expected_out, "cpu_check_output.txt must exactly match captured test stdout"


if __name__ == "__main__":
    main()
