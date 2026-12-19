#!/usr/bin/env python3
"""CPU-only Closed-Loop Post-Training / AlpaGym paper/HTML v1/curated GitHub code snapshot contract check."""
from __future__ import annotations

import ast
import collections
import json
import os
import subprocess
import sys
import tomllib
import warnings

sys.dont_write_bytecode = True
from pathlib import Path

import yaml

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/closedloop")
COMMIT = "7f761d7cd5538054686d75b8f8364bcf0257d4a3"


def main() -> None:
    warnings.filterwarnings("ignore", category=SyntaxWarning)
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()
    commits = (REPO / "commits.txt").read_text()
    cpu_out = (REPO / "cpu_check_output.txt").read_text()

    assert d["model"].startswith("Closed-Loop Post-Training of Flow-Matching Policies / AlpaGym")
    assert d["title"] == "Closed-Loop Post-Training of Flow-Matching Policies for Autonomous Driving"
    assert d["arxiv"] == "2612.29249"
    ver = d["version"]
    assert "v1" in ver and "2026-12-17" in ver and "cs.RO" in ver and "cs.AI" in ver
    assert "no comments/journal ref" in ver and "HTML 15 tables/9 figures" in ver
    assert "PDF not downloaded" in ver and "CC BY 4.0" in ver and "Apache-2.0" in ver
    assert len(d["authors"]) == 10 and d["authors"][0] == "Yuxiao Chen" and d["authors"][-1] == "Marco Pavone"
    aff = " ".join(d["affiliations"])
    assert "NVIDIA" in aff and "EPFL" in aff and "Stanford University" in aff and "contributed equally" in aff
    assert "NVlabs/alpagym" in d["project_page"] and "major update" in d["project_page"]
    assert "CC BY 4.0" in d["license"]["paper"]
    lic = d["license"]["repo"]
    assert "Apache-2.0 LICENSE 11,470B" in lic and COMMIT in lic and "227 blobs/1,724,156B" in lic
    assert "AlpaSim" in lic and "Cosmos-RL" in lic and "PhysicalAI-AV" in lic
    deps = d["license"]["deps"]
    assert "Python ==3.12.*" in deps and "cuda:12.8.1-cudnn-devel-ubuntu22.04" in deps
    assert "NCCL 2.26.2-1+cuda12.8" in deps and "torch==2.8.0" in deps and "flash-attn==2.8.3" in deps
    assert "2 GPUs >=40GB VRAM" in deps and "1.5TB" in deps and "local host lacks" in deps
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    w = d["weights"]["available"]
    assert "No model checkpoints/weights in AlpaGym repo" in w and "Alpamayo 1.5 10B" in w
    assert "over 30k scene reconstructions" in w and "Alpamayo 2 Edge" in w and "No CSD/E-CSD/R-CSD recipes" in w
    assert d["code"]["available"] is True and d["code"]["verified"] is True
    assert d["code"]["repo"] == "https://github.com/NVlabs/alpagym" and d["code"]["commit"] == COMMIT
    rs = d["code"]["release_scope"]
    assert COMMIT in rs and "2026-11-18T13:48:03Z" in rs and "created 2026-05-19T15:28:57Z" in rs
    assert "API 1,547KB" in rs and "183 stars/24 forks" in rs and "15 commits" in rs and "0 releases" in rs
    assert "tree 298 entries/227 blobs/1,724,156B raw" in rs
    assert "6 root files + code/ 226 regular files/1,724,147B" in rs and "177 Python/34,382 lines" in rs
    assert "24 YAML+1 YML" in rs and "11 MD" in rs and "6 TOML" in rs and "2 SH" in rs and "uv.lock 215,754B" in rs
    assert "symlink AGENTS.md -> CLAUDE.md" in rs
    cc = d["code"]["cpu_check"]
    assert "177 Python AST (34,382 lines) pass" in cc and "25 YAML safe_load pass" in cc
    assert "6 TOML parse pass" in cc and "2 shell scripts bash -n pass" in cc
    assert "8 passed in 0.03s" in cc and "61 test files / 448 test functions" in cc
    assert "remaining 59 test files not run" in cc and "no GPU/CUDA/CARLA" in cc and "no __pycache__/.pyc" in cc

    assert audit["arxiv"] == "2612.29249v1" and audit["paper_date"] == "2026-12-17"
    assert audit["paper_tables"] == 15 and audit["paper_figures"] == 9
    assert audit["paper_html_tables"] == 15 and audit["paper_html_figures"] == 9
    assert audit["paper_license"] == "CC BY 4.0"
    assert audit["authors"] == d["authors"] and "NVlabs/alpagym" in audit["project_page"]
    assert audit["repo_link"] == d["code"]["repo"] and audit["repo_verified"] is True and audit["commit"] == COMMIT
    assert "Apache-2.0 LICENSE 11,470B" in audit["repo_license"] and "AlpaSim" in audit["repo_license"]
    assert audit["weights_verified"] is False and audit["weights_downloaded"] is False
    assert audit["dataset_verified"] is False and audit["dataset_downloaded"] is False
    lc = audit["local_code_check"]
    assert "226 files/1,724,147B" in lc and "177 Python/34,382 lines" in lc and "8 passed" in lc
    assert "61 test files/448 test functions" in lc and "remaining 59 test files not run" in lc and "no caches" in lc
    assert "2612.29249v1" in source and "2612.29249" in abstract
    assert "未实测" in source and "未实测" in abstract and "未实测" in audit["notes"]
    assert d["unmeasured"] == "未实测" and any("未实测" in n for n in d["notes"])
    assert "does not change" in source.lower() and "does not change" in abstract.lower()
    assert COMMIT in commits and "15 total" in commits and "a873f3aee95e" in commits

    pipe = d["method"]["pipeline"]
    assert "AlpaGym wires AlpaSim" in pipe and "Cosmos-RL" in pipe and "TF-PAI-flow" in pipe and "A2E" in pipe
    assert "2.45B VLM backbone + 0.2B action expert" in pipe and "64 future ego poses" in pipe
    assert "E-CSD" in pipe and "R-CSD" in pipe and "K=32 plans/tick" in pipe and "K=8 plans/tick" in pipe
    assert "w=4m" in pipe and "gamma=0.7" in pipe and "gamma*=0.9" in pipe and "mu=0.5m" in pipe
    assert "Bernstein" in pipe and "Adam" in pipe and "S<=120" in pipe and "single-turn" in pipe
    assert "32,800 reconstructed scenes" in pipe and "165.76h" in pipe and "PAI-875" in pipe
    assert "186 -> 1,345" in pipe and "8,070 camera images/s" in pipe and "81%" in pipe
    assert "initial release" in pipe and "NOT the paper's R-CSD/E-CSD/A2E recipes" in pipe

    mr = d["metrics_results"]
    assert "PAI-875" in mr["dataset"] and "32,800 reconstructed scenes/165.76h" in mr["dataset"]
    assert "no CARLA0.9.16/B2D0.0.4/fixed-rig6V/S5/LEAD" in mr["dataset"]
    t1 = mr["table1_closed_loop_results"]
    assert "A2E base 0.893±0.002/6.64±0.42" in t1 and "R-CSD 0.939±0.003/16.96±3.60" in t1
    assert "E-CSD 0.914±0.010/17.53±5.46" in t1 and "Flow-GRPO 0.924±0.001/12.47±2.29" in t1
    assert "FPO++ 0.884/7.62" in t1 and "RoaD 0.901/11.15" in t1 and "243h" in t1
    assert "TF-PAI-flow base 0.876/4.89" in t1 and "R-CSD 0.942/6.04/192h" in t1 and "E-CSD 0.936/8.00/154h" in t1
    assert "2.6x" in t1 and "<3% of BC compute" in t1
    t2 = mr["table2_stopsign"]
    assert "base 14.3/0.893" in t2 and "R-CSD 83.9±1.8/0.944±.005" in t2 and "E-CSD 33.3±4.5" in t2
    t3 = mr["table3_online_offline"]
    assert "E-CSD offline 0.681±.033" in t3 and "online 0.914±.010" in t3 and "R-CSD offline 0.932±.004" in t3
    t4 = mr["table4_ablations"]
    assert "R-CSD 0.936±.005/15.97±3.01" in t4 and "w/o trajectory correction 0.903±.015/7.99±2.18" in t4
    assert "w/o closed-loop data 0.752±.016/3.62±.32" in t4 and "E-CSD w/o CAT-K K=1 0.760±.057/2.37±.59" in t4
    assert "linear 0.908/15.36" in t4 and "constant-velocity 0.452/0.59" in t4
    t5 = mr["table5_reactive"]
    assert "R-CSD log-replay 0.943±.003/14.66±2.41" in t5 and "IDM 0.938±.007/15.82±6.49" in t5
    t6 = mr["table6_renderer"]
    assert "base 0.887/3.65 (OmniDreams), 0.729/2.52 (NuRec)" in t6 and "R-CSD 0.923/4.29, 0.890/2.62" in t6
    ts = mr["tables7_15_supplement"]
    assert "32,800/165.76/20s/6.9/8.2" in ts and "63.663" in ts and "62.535" in ts
    assert "367.43 vs 296.90" in ts and "186->1,345" in ts and "8,070" in ts
    lim = mr["limitations"]
    assert "all training/evaluation in simulation" in lim and "small set of rule-based metrics" in lim
    assert "single-turn" in lim and "does NOT contain CSD/E-CSD/R-CSD" in lim
    assert "100-150GB disk" in lim and "no CARLA0.9.16/B2D0.0.4" in lim

    ca = d["code_audit"]
    assert "GitHub NVlabs/alpagym" in ca["repo_check"] and COMMIT in ca["repo_check"]
    assert "226 regular files/1,724,147B" in ca["repo_check"] and "AGENTS.md -> CLAUDE.md" in ca["repo_check"]
    assert "226 files/1,724,147B" in ca["contents"] and "packages/runtime 112 files" in ca["contents"]
    assert "no CSD/E-CSD/R-CSD or Alpamayo 2 Edge recipe files" in ca["contents"]
    tr = ca["tests_runtime"]
    assert "177 Python AST (34,382 lines)" in tr and "8 passed in 0.03s" in tr and "remaining 59 test files not run" in tr
    ln = ca["license_note"]
    assert "CC BY 4.0" in ln and "Apache-2.0 LICENSE 11,470B" in ln and "PhysicalAI-AV-NuRec" in ln

    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False and comp["b2d_eval"] is False
    assert comp["carla_eval"] is False and comp["work_zone"] is False and comp["code_available"] is True
    assert comp["weights_downloaded"] is False and comp["s5_relevant"] is False and comp["s7_candidate"] is False
    assert "initial release supporting Alpamayo 1.5 10B GRPO pipeline" in comp["blockers"][0]
    assert "2 GPUs >=40GB VRAM" in comp["blockers"][1] and "flash-attn 2.8.3" in comp["blockers"][1]
    assert "AlpaSim NuRec 3DGS" in comp["blockers"][2] and "not CARLA0.9.16" in comp["blockers"][2]
    assert "simulation-only" in comp["blockers"][3].lower()
    assert "watchlist only" in comp["s7_role"].lower() and "does not change" in comp["s7_role"].lower()
    assert "watchlist only" in comp["s5_relation"].lower()

    root_files = sorted(p.name for p in REPO.iterdir() if p.is_file())
    assert root_files == ["ABSTRACT.md", "FACTS.json", "SOURCE.md", "commits.txt", "cpu_check_output.txt", "repo_audit.json"], root_files
    assert sorted(p.name for p in REPO.iterdir()) == sorted(root_files + ["code"])
    code = REPO / "code"
    files = sorted(p for p in code.rglob("*") if p.is_file())
    py = sorted(p for p in files if p.suffix == ".py")
    yml = sorted(p for p in files if p.suffix in (".yaml", ".yml"))
    toml = sorted(p for p in files if p.suffix == ".toml")
    sh = sorted(p for p in files if p.suffix == ".sh")
    assert len(files) == 226 and len(py) == 177 and len(yml) == 25 and len(toml) == 6 and len(sh) == 2
    assert sum(p.stat().st_size for p in files) == 1724147
    assert sum(len(p.read_text(encoding="utf-8", errors="ignore").splitlines()) for p in py) == 34382
    ext = collections.Counter(p.suffix.lower() if p.suffix else p.name for p in files)
    assert ext[".py"] == 177 and ext[".yaml"] == 24 and ext[".yml"] == 1 and ext[".md"] == 11
    assert ext[".toml"] == 6 and ext[".sh"] == 2 and ext[".lock"] == 1 and ext[".txt"] == 1
    assert ext[".gitignore"] == 1 and ext["LICENSE"] == 1 and ext["Dockerfile"] == 1
    forbidden = {".png", ".jpg", ".jpeg", ".gif", ".webp", ".svg", ".pdf", ".mp4", ".pt", ".pth", ".ckpt", ".safetensors", ".npy", ".npz", ".pkl", ".pickle", ".whl", ".pyc", ".bin", ".zip", ".bag", ".gz"}
    for p in files:
        assert p.suffix.lower() not in forbidden, p
        assert "__pycache__" not in str(p) and ".pytest_cache" not in str(p) and ".git" not in p.parts, p
    assert not (code / "AGENTS.md").exists() and (code / "CLAUDE.md").is_file()
    for p in py:
        ast.parse(p.read_text(encoding="utf-8", errors="ignore"))
    for p in yml:
        yaml.safe_load(p.read_text(encoding="utf-8", errors="ignore"))
    for p in toml:
        tomllib.loads(p.read_text(encoding="utf-8", errors="ignore"))
    for p in sh:
        r = subprocess.run(["bash", "-n", str(p)], capture_output=True, text=True)
        assert r.returncode == 0, (p, r.stderr)

    pyproj = tomllib.loads((code / "pyproject.toml").read_text())
    assert pyproj["project"]["name"] == "alpagym-workspace" and pyproj["project"]["requires-python"] == "==3.12.*"
    assert "packages/runtime" in pyproj["tool"]["uv"]["workspace"]["members"]
    srcs = pyproj["tool"]["uv"]["sources"]
    assert "torch==2.8.0" in (code / "packages" / "runtime" / "pyproject.toml").read_text()
    assert "flash-attn==2.8.3" in (code / "packages" / "runtime" / "pyproject.toml").read_text()
    assert "46b401beaec27977cbb86826df8e39cec2d49e49" in srcs["alpasim-grpc"]["rev"]
    assert "d2a2c57c4bd6496482bc42da19a59b4432705eda" in srcs["cosmos-rl"]["rev"]
    readme = (code / "README.md").read_text()
    assert "initial release of AlpaGym" in readme and "major update is coming soon" in readme
    assert "Alpamayo 2 Edge" in readme and "Alpamayo 1.5" in readme and "10b parameters" in readme
    lic_txt = (code / "LICENSE").read_text()
    assert "Apache License" in lic_txt and "Version 2.0" in lic_txt and "NVIDIA CORPORATION" in lic_txt
    onb = (code / "docs" / "ONBOARDING.md").read_text()
    assert "at least 40 GB" in onb and "100–150 GB" in onb and "~21 GB" in onb and "~1.5 TB" in onb
    docker = (code / "install" / "Dockerfile").read_text()
    assert "CI_CUDA_VERSION=12.8.1" in docker and "CI_UBUNTU_VERSION=22.04" in docker
    assert "cudnn-devel-ubuntu" in docker and "NCCL_VERSION=2.26.2-1+cuda12.8" in docker

    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1", PYTHONPATH=str(code / "packages" / "plugins" / "src"))
    r = subprocess.run(
        [sys.executable, "-m", "pytest", "-p", "no:cacheprovider", "-q",
         "packages/plugins/tests/test_plugins.py", "tests/test_pytest_collection_gate.py"],
        cwd=code, env=env, capture_output=True, text=True,
    )
    assert r.returncode == 0, r.stderr + r.stdout
    assert "8 passed" in r.stdout, r.stdout
    assert not list(code.rglob("__pycache__")) and not list(code.rglob(".pytest_cache"))

    lines = [
        "OK: Closed-Loop Post-Training / AlpaGym paper/HTML v1/curated GitHub code snapshot contract check (CPU only).",
        "  arXiv 2612.29249v1 (2026-12-17, cs.RO+cs.AI, no comments/journal ref, HTML 15 tables/9 figures, PDF not downloaded, paper CC BY 4.0; 10 authors Yuxiao Chen*/Maximilian Igl*/Peter Karkus*/Alexander Naumann/Jef Packer/Bertrand Douillard/Michael Watson/Lan Feng/Boris Ivanovic/Marco Pavone; NVIDIA/EPFL/Stanford; no dedicated project page; official NVIDIA AlpaGym repo https://github.com/NVlabs/alpagym HTTP 200)",
        "  repo NVlabs/alpagym main commit 7f761d7cd5538054686d75b8f8364bcf0257d4a3 (2026-11-18T13:48:03Z; created 2026-05-19T15:28:57Z; pushed 2026-11-18; API 1,547KB; 183 stars/24 forks; Apache-2.0 LICENSE 11,470B; 15 commits; 0 releases; tree 298 entries/227 blobs/1,724,156B raw; snapshot 6 root + code/ 226 regular files/1,724,147B: 177 Python/34,382 lines, 24 YAML+1 YML, 11 MD, 6 TOML, 2 SH, uv.lock 215,754B, LICENSE, .txt, Dockerfile, .gitignore; symlink AGENTS.md -> CLAUDE.md 9B excluded; no weights/data/scenes/media/PDF)",
        "  status/method: README initial release supports Alpamayo 1.5 10b, major update coming soon with throughput/new recipes/Alpamayo 2 Edge post-training; paper's CSD/E-CSD/R-CSD/A2E recipes, checkpoints, and 30k scene reconstructions NOT present at commit. AlpaGym host (Hydra CLI/AlpaSim checkout pin/Wizard/Slurm/artifacts) + runtime (Cosmos-RL streaming rollout backend, AlpaSim gRPC egodriver, inference engine, AlpamayoPolicy buffers/selectors, rewards, disk/NCCL transport) + policies/alpamayo_r1 (bundle/tokenizer/checkpoint conversion) + plugins + AlpaSim topology configs. Paper method: AlpaSim NuRec 3DGS simulator + Cosmos-RL; A2E (2.45B VLM + 0.2B action expert, 6 cameras/22 frames/20 ego poses/nav text, 64 poses 6.4s; BC ~9,500 H100h) and TF-PAI-flow (68M, 1 front camera); E-CSD blends to expert first 3s (K=32/6 passes), R-CSD checks clearance/road/corridor w=4m/progress gamma=.7->.9, mu=.5m; Bernstein/Adam corrector or peer retargeting (K=8/10 passes, batch576, 300 steps, 3 seeds, single-turn); 32,800 scenes/165.76h, PAI-875 eval, stop-sign 690/28",
        "  results (paper HTML v1, 未实测): Table 1 A2E base 0.893/6.64 vs R-CSD 0.939±.003/16.96±3.60 (2.6x km/Inf, 0.7% coll, 0.5% off, 4.2% corridor, 89.3% progress, 243 GPUh = <3% BC), E-CSD 0.914/17.53/346h, Flow-GRPO 0.924/12.47/410h, FPO++ 0.884/7.62/333h, RoaD 0.901/11.15/358h, SFT rendered 0.899/7.44/38h; TF-PAI-flow base 0.876/4.89 vs R-CSD 0.942/6.04/192h, E-CSD 0.936/8.00/154h; Table 2 stop-sign base 14.3% -> R-CSD 83.9% (~6x); Table 3 online > offline; Table 4 correction/retargeting/closed-loop data key; Table 5 reactive IDM retains gains; Table 6 OmniDreams renderer transfer; Tables 7-15 pool/hyperparams/VADv2 World Engine reproduction/throughput 186->1,345 steps/s 8->64 nodes (90% linear), >=8,070 images/s 1080p, GPU util 81%",
        "  CPU checks: 177 Python AST (34,382 lines), 25 YAML safe_load, 6 TOML parse, 2 shell bash -n pass; 61 test files/448 test funcs; pure pytest packages/plugins/tests/test_plugins.py + tests/test_pytest_collection_gate.py 8 passed in 0.03s; 59 other test files not run (no torch/hydra/omegaconf/grpc/NCCL/CUDA/GPUs); no AlpaSim/Cosmos-RL/Alpamayo weights/NuRec scenes/Docker/CARLA; no __pycache__/.pyc; cpu_check_output.txt matches stdout",
        "  caveats: repo initial release only supports Alpamayo 1.5 10b; CSD/E-CSD/R-CSD/A2E recipe/checkpoints/30k scenes promised in upcoming major update (not in commit 7f761d7); require 2 GPUs >=40GB VRAM, 100-150GB disk, Alpamayo-1.5-10B ~21GB, gated PhysicalAI-AV-NuRec full public_2601 ~1.5TB, Python 3.12, torch 2.8.0, flash-attn 2.8.3, CUDA 12.8/NCCL 2.26, Docker; simulation-only/small rule metrics/single-turn; paper CC BY 4.0, repo Apache-2.0, external pins/data own terms; no CARLA0.9.16/B2D0.0.4/fixed-rig6V/S5/LEAD/real vehicle/safety cert; S7/S5 flow-matching closed-loop post-training watchlist; not policy/teacher; does not change AlignDrive->SparseDriveV2->HiP-AD order, SafeDriveVLA fallback, or S5 LEAD/CaRL teacher route; 未实测",
    ]
    expected_out = "\n".join(lines) + "\n"
    print("\n".join(lines))
    assert cpu_out == expected_out, "cpu_check_output.txt must exactly match captured test stdout"


if __name__ == "__main__":
    main()
