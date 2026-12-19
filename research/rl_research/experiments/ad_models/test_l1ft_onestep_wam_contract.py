#!/usr/bin/env python3
"""CPU-only L1FT paper HTML/project page + official repo code audit contract check."""
from __future__ import annotations

import json
import sys
import warnings

sys.dont_write_bytecode = True
from pathlib import Path

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/l1ft_onestep_wam")
SHA = "a606f7cb4bb980f4c1158eeaebf6c75d6f90d6a9"


def main() -> None:
    warnings.filterwarnings("ignore", category=SyntaxWarning)
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()
    commits = (REPO / "commits.txt").read_text()
    cpu = (REPO / "cpu_check_output.txt").read_text()

    assert d["model"].startswith("L1FT / You Only Denoise Once: L1 Fine-Tuning for One-Step Action Prediction in World Action Models")
    assert d["title"] == "You Only Denoise Once: L1 Fine-Tuning for One-Step Action Prediction in World Action Models"
    assert d["arxiv"] == "2612.27170"
    ver = d["version"]
    assert "v1" in ver and "2026-12-16" in ver and "cs.RO primary + cs.CV" in ver
    assert "Project page: this https URL" in ver and "no journal ref" in ver
    assert "HTML 9 tables/4 figures" in ver and "arXiv nonexclusive-distrib 1.0" in ver
    assert "https://haodong2000.github.io/L1FT HTTP 200" in ver
    assert "adobe-research/ASimpleWAM" in ver and "Adobe Research License" in ver and SHA in ver
    assert "root 6 + code/ 166 files/1,653,370B" in ver
    assert "haodongli/L1FT" in ver and "unreachable/not downloaded/unverified" in ver
    assert d["authors"] == [
        "Haodong Li",
        "Shaoteng Liu",
        "Wei Huang",
        "Tianyu Wang",
        "Chongjian Ge",
        "Shuai Yang",
        "Chenzhi Liu",
        "Zanyi Wang",
        "Xi Chen",
        "Xiaojuan Qi",
        "Yukang Chen",
        "Zhe Lin",
        "Manmohan Chandraker",
    ]
    aff = " ".join(d["affiliations"])
    assert "University of California San Diego (UCSD)" in aff and "Adobe" in aff
    assert "no author email printed" in aff
    pp = d["project_page"]
    assert "https://haodong2000.github.io/L1FT HTTP 200" in pp
    assert "https://github.com/adobe-research/ASimpleWAM" in pp and SHA in pp
    assert "https://huggingface.co/haodongli/L1FT" in pp and "HF-Model (soon)" in pp
    assert "unreachable/not downloaded/unverified" in pp and "root 6 + code/ 166 files/1,653,370B" in pp
    assert "arXiv nonexclusive-distrib 1.0" in d["license"]["paper"]
    assert "Adobe Research License" in d["license"]["repo"] and "LICENSE 2,307B" in d["license"]["repo"]
    assert "noncommercial research/teaching only, revocable" in d["license"]["repo"]
    assert "not an OSI open-source license" in d["license"]["repo"] and "FastWAM/ImageWAM/FasterWAM" in d["license"]["repo"]
    deps = d["license"]["deps"]
    assert "name l1ft 0.1.0" in deps and "torch>=2.7" in deps and "transformers>=4.51,<5" in deps
    assert "mujoco==3.3.2, robosuite==1.4.0" in deps and "FAR pyproject far-policy 0.1.0" in deps
    assert "LIBERO ~34 GB, RoboTwin 2.0 ~415 GB" in deps
    assert "local torch/torchvision/transformers/diffusers/safetensors/einops/timm/accelerate missing" in deps
    assert "no GPU/CUDA/LIBERO/RoboTwin/HF run" in deps and "no weights/data downloaded" in deps
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    w = d["weights"]["available"]
    assert "No weights/checkpoints in repo" in w and "10b93f1a738186654d4cde557593cb954fbc9693" in w
    assert "6 model.pt + fixed_noise.pt pairs" in w and "not downloaded/unverified" in w and "unreachable" in w
    c = d["code"]
    assert c["available"] is True and c["verified"] is True
    assert c["repo"] == "https://github.com/adobe-research/ASimpleWAM" and c["commit"] == SHA
    rs = c["release_scope"]
    assert "Adobe Research License LICENSE 2,307B" in rs and "14 commits" in rs and "53 stars/7 forks" in rs
    assert "166 files/1,653,370B" in rs and "128 Python/20,128 lines" in rs and "7 shell" in rs
    assert "3 gzip case JSON assets" in rs and "shared repo contains L1FT/ (106 files), FAR/ (44 files)" in rs
    assert "no weights/checkpoints/datasets in repo" in rs
    cc = c["cpu_check"]
    assert "128/128 Python AST parse OK (20,128 lines)" in cc and "12/12 JSON parsed" in cc
    assert "2/2 TOML parsed" in cc and "7/7 shell scripts bash -n OK" in cc
    assert "l1ft.config imports OK" in cc and "fastwam libero action_dim=7/state_dim=8/horizon=32/replan=10/context=128" in cc
    assert "imagewam libero 7/8/16/12/512" in cc and "fasterwam robotwin 14/14/32/28/128" in cc
    assert "torch/torchvision/transformers/diffusers/safetensors/einops/timm/accelerate missing" in cc
    assert "training/inference NOT run" in cc and "no LIBERO/RoboTwin/HF/GPU/CUDA/CARLA run" in cc
    assert "no __pycache__/.pyc/.pytest_cache" in cc

    assert audit["arxiv"] == "2612.27170v1" and audit["paper_date"] == "2026-12-16"
    assert audit["paper_tables"] == 9 and audit["paper_figures"] == 4
    assert audit["paper_html_tables"] == 9 and audit["paper_html_figures"] == 4
    assert audit["paper_license"] == "arXiv nonexclusive-distrib 1.0"
    assert "Project page: this https URL" in audit["paper_comments"] and "no journal ref" in audit["paper_comments"]
    assert "cs.RO primary + cs.CV" in audit["paper_venue"] and "no journal ref" in audit["paper_venue"]
    assert audit["authors"] == d["authors"]
    aa = " ".join(audit["affiliations"])
    assert "University of California San Diego (UCSD)" in aa and "Adobe" in aa and "no author email" in aa
    assert "https://haodong2000.github.io/L1FT HTTP 200" in audit["project_page"]
    assert audit["repo_link"] == c["repo"] and audit["repo_verified"] is True and audit["commit"] == SHA
    rs2 = audit["repo_status"]
    assert "Adobe Research License" in rs2 and SHA in rs2 and "14 commits" in rs2 and "53 stars/7 forks" in rs2
    assert "166 files/1,653,370B" in rs2 and "L1FT/ 106 files + FAR/ 44 files" in rs2
    assert "HF haodongli/L1FT checkpoint download script listed" in rs2 and "unreachable/not downloaded/unverified" in rs2
    assert "Adobe Research License" in audit["repo_license"] and "noncommercial research/teaching only, revocable" in audit["repo_license"]
    assert "NOT OSI open source" in audit["repo_license"] and "FastWAM/ImageWAM/FasterWAM" in audit["repo_license"]
    assert audit["weights_verified"] is False and audit["weights_downloaded"] is False
    assert audit["dataset_verified"] is False and audit["dataset_downloaded"] is False
    lc = audit["local_code_check"]
    assert "166 files/1,653,370B" in lc and "128/128 Python AST OK" in lc and "7/7 shell bash -n OK" in lc
    assert "l1ft.config import smoke OK" in lc and "horizon 32/16, replan 10/24/12/16/10/28" in lc
    assert "torch/torchvision/transformers/diffusers/safetensors/einops/timm/accelerate missing" in lc
    assert "training/inference NOT run" in lc and "no LIBERO/RoboTwin/HF/GPU/CUDA/CARLA run" in lc
    assert "no caches" in lc and "test_l1ft_onestep_wam_contract.py passes" in lc
    assert "2612.27170v1" in source and "2612.27170" in abstract
    assert "未实测" in source and "未实测" in abstract and "未实测" in audit["notes"]
    assert d["unmeasured"] == "未实测" and any("未实测" in n for n in d["notes"])
    assert "does not change" in source.lower() and "does not change" in abstract.lower()
    assert "arXiv nonexclusive-distrib 1.0" in abstract and "arXiv nonexclusive-distrib 1.0" in source
    assert "Adobe Research License" in abstract and "Adobe Research License" in source

    pipe = d["method"]["pipeline"]
    assert "L1FT (L1-based one-step fine-tuning)" in pipe and "iterative Gaussian action denoising" in pipe
    assert "L_act(theta) = (1/d_a)*(1/H)*sum_{h=0}^{H-1} ||a_hat_{t+h} - a_{t+h}||_1" in pipe
    assert "Instead of teacher distillation, consistency regularization or extra critic/score models" in pipe
    assert "retains architecture, task conditioning and non-action training objectives" in pipe
    assert "image flow-matching loss weight 0.5 for ImageWAM" in pipe and "Fixed Gaussian action noise" in pipe
    assert "CUDA Graphs" in pipe and "selective compilation" in pipe and "task-condition precomputation" in pipe
    assert "bitwise-identical action chunks" in pipe
    ev = d["method"]["evaluation"]
    assert "84%, 71%, 78%" in ev and "LIBERO" in ev and "2,000 episodes" in ev
    assert "RoboTwin 2.0" in ev and "10,000 episodes" in ev and "H100-80GB batch size 1" in ev
    assert "1.0 epoch" in ev and "7-8 h" in ev and "10-12 h" in ev and "Unitree G1" in ev and "3.0 cm/s" in ev
    assert "H=32 absolute actions with d_a=16 dimensions" in ev
    assert "91.30 (FastWAM; Clean 92.24/Random 90.36, native 69.10, original 91.20, P50 131.35 ms vs original 562.31 ms)" in ev
    assert "93.54 (ImageWAM; 93.64/93.44, native 36.16, original 93.45, 94.36 vs 314.73 ms)" in ev
    assert "92.50 (FasterWAM; 92.64/92.36, native 67.93, original 92.38, 116.52 vs 421.60 ms)" in ev
    assert "+22.2/+57.4/+24.6 points" in ev and "3.3-4.3x" in ev
    assert "FastWAM 97.30 vs original 96.45/native 96.10" in ev
    assert "ImageWAM 98.50 vs 97.50/96.20" in ev and "FasterWAM 98.90 vs 98.75/98.60" in ev
    assert "P50 133.36/99.04/116.70 ms vs original 571.91/311.68/428.86 ms" in ev
    assert "15.6-24.4x speedup" in ev and "16/20 yellow, 14/20 orange, 14/20 blue" in ev
    assert "80%/70%/70%" in ev and "565.04 -> 131.74 ms (4.3x)" in ev and "1.70 cm -> 0.40 cm" in ev
    en = d["method"]["evaluation_note"]
    assert "Robot-manipulation world-action-model inference-efficiency/fine-tuning research" in en
    assert "not an autonomous-driving policy, planner or CARLA/fixed-rig 6V/S5/LEAD model/teacher" in en
    assert "all numbers from paper HTML v1 (未实测)" in en

    mr = d["metrics_results"]
    assert "LIBERO (40 tasks, 2,000 episodes/checkpoint)" in mr["dataset"] and "RoboTwin 2.0 (50 bimanual tasks Clean+Random, 10,000 episodes/checkpoint)" in mr["dataset"]
    assert "no CARLA" in mr["dataset"] and "未实测" in mr["dataset"]
    r2 = mr["robotwin_table2"]
    assert "FastWAM original 91.20 (91.76/90.64) 562.31 ms; native one-step 69.10 (70.12/68.08) 131.27 ms" in r2
    assert "L1FT 91.30 (92.24/90.36) 131.35 ms" in r2
    assert "ImageWAM original 93.45 (93.62/93.28) 314.73 ms; native 36.16 (35.64/36.68) 94.53 ms" in r2
    assert "L1FT 93.54 (93.64/93.44) 94.36 ms" in r2
    assert "FasterWAM original 92.38 (92.86/91.90) 421.60 ms; native 67.93 (67.44/68.42) 116.52 ms" in r2
    assert "L1FT 92.50 (92.64/92.36) 116.52 ms" in r2
    l3 = mr["libero_table3"]
    assert "FastWAM original 96.45 (97.00/99.40/96.00/93.40) 571.91 ms" in l3
    assert "L1FT 97.30 (96.80/99.20/98.20/95.00) 133.36 ms" in l3
    assert "ImageWAM original 97.50 (96.20/99.60/98.00/96.20) 311.68 ms" in l3
    assert "L1FT 98.50 (98.60/99.60/98.00/97.80) 99.04 ms" in l3
    assert "FasterWAM original 98.75 (99.60/99.80/98.00/97.60) 428.86 ms" in l3
    assert "L1FT 98.90 (99.00/99.60/98.80/98.20) 116.70 ms" in l3
    ab = mr["ablations"]
    assert "FastWAM native 69.10; fresh noise+L2/FM MSE 88.74; fresh noise+L1 90.84; original 91.20; fixed noise+L1 (L1FT) 91.30" in ab
    assert "+2.10/+2.30/+2.44" in ab and "+0.46/+0.76/+0.57" in ab
    ac = mr["acceleration_tables"]
    assert "FastWAM 131.35 -> 34.53 -> 25.82, 23.09 ms" in ac
    assert "ImageWAM 94.36 -> 70.10 -> 26.84, 20.18 ms" in ac
    assert "FasterWAM 116.52 -> 37.15 -> 28.38, 25.72 ms" in ac
    assert "15.6-24.4x vs original multi-step" in ac
    rw = mr["real_world_table4"]
    assert "FastWAM original 15/20 yellow, 12/20 orange, 8/20 blue; native one-step 7/20, 5/20, 4/20; L1FT 16/20, 14/20, 14/20" in rw
    assert "565.04 -> 131.74 ms (4.3x)" in rw and "1.70 cm -> 0.40 cm" in rw
    lim = mr["limitations"]
    assert "short-horizon next-action-chunk prediction on trained tasks" in lim
    assert "robot manipulation benchmarks only" in lim and "not AD/CARLA" in lim
    assert "Adobe Research License noncommercial only" in lim and "未实测" in lim

    ca = d["code_audit"]
    assert "Official shared repo https://github.com/adobe-research/ASimpleWAM verified Adobe Research License" in ca["repo_check"]
    assert SHA in ca["repo_check"] and "14 commits" in ca["repo_check"] and "53 stars/7 forks" in ca["repo_check"]
    assert "166 files/1,653,370B" in ca["repo_check"] and "shared with FAR" in ca["repo_check"]
    assert "Snapshot root 6" in ca["contents"] and "code/ 166 files/1,653,370B" in ca["contents"]
    assert "128 Python/20,128 lines" in ca["contents"] and "no model weights/checkpoints/datasets" in ca["contents"]
    tr = ca["tests_runtime"]
    assert "HTML 9 tables/4 figures" in tr and "128/128 Python AST OK (20,128 lines)" in tr
    assert "7/7 shell bash -n OK" in tr and "l1ft.config import smoke OK" in tr
    assert "torch/torchvision/transformers/diffusers/safetensors/einops/timm/accelerate missing" in tr
    assert "training/inference NOT run" in tr and "no LIBERO/RoboTwin/HF/GPU/CUDA/CARLA run" in tr
    assert "no __pycache__/.pyc/.pytest_cache" in tr
    ln = ca["license_note"]
    assert "Paper arXiv nonexclusive-distrib 1.0" in ln and "Adobe Research License (LICENSE 2,307B; noncommercial research/teaching only, revocable; not OSI open source)" in ln

    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False and comp["b2d_eval"] is False
    assert comp["carla_eval"] is False and comp["work_zone"] is False
    assert comp["code_available"] is True and comp["weights_downloaded"] is False
    assert comp["s5_relevant"] is False and comp["s7_candidate"] is False
    assert "Robot-manipulation world-action-model one-step action-denoising efficiency research" in comp["blockers"][0]
    assert "not a driving policy" in comp["blockers"][0]
    assert "Adobe Research License (noncommercial research only, revocable)" in comp["blockers"][1]
    assert "No CARLA 0.9.15/0.9.16/Bench2Drive/fixed-rig 6V/S5 work-zone evaluation" in comp["blockers"][2]
    assert "shared with FAR (arXiv 2612.07966)" in comp["blockers"][3] and "未实测" in comp["blockers"][3]
    assert "watchlist only" in comp["s7_role"].lower() and "WAM inference-efficiency/fine-tuning ideas" in comp["s7_role"]
    assert "does not change" in comp["s7_role"].lower()
    assert "AlignDrive→SparseDriveV2→HiP-AD order" in comp["s7_role"]
    assert "SafeDriveVLA fallback" in comp["s7_role"] and "S5 LEAD/CaRL teacher route" in comp["s7_role"]
    assert "watchlist only" in comp["s5_relation"].lower()

    assert "adobe-research/ASimpleWAM" in commits and SHA in commits and "commits (14 total; latest first):" in commits
    assert "14 commits" in commits and "Adobe Research License" in commits
    assert "128/128 AST parse OK (20,128 lines)" in cpu
    assert "no GPU/CUDA/LIBERO/RoboTwin/HF/CARLA run" in cpu and "no __pycache__/.pyc/.pytest_cache" in cpu

    root_files = sorted(p.name for p in REPO.iterdir() if p.is_file())
    assert root_files == ["ABSTRACT.md", "FACTS.json", "SOURCE.md", "commits.txt", "cpu_check_output.txt", "repo_audit.json"], root_files
    assert sorted(p.name for p in REPO.iterdir()) == ["ABSTRACT.md", "FACTS.json", "SOURCE.md", "code", "commits.txt", "cpu_check_output.txt", "repo_audit.json"]
    code_files = [p for p in (REPO / "code").rglob("*") if p.is_file()]
    assert len(code_files) == 166 and sum(p.stat().st_size for p in code_files) == 1653370
    assert len([p for p in code_files if p.suffix == ".py"]) == 128
    assert not any(p.suffix in {".pt", ".pth", ".safetensors", ".ckpt", ".bin", ".onnx"} for p in code_files)
    assert not (REPO / "code" / ".git").exists()
    assert not any(REPO.rglob("__pycache__")) and not any(REPO.rglob("*.pyc")) and not any(REPO.rglob(".pytest_cache"))

    print("OK: L1FT paper HTML/project page + official ASimpleWAM repo code audit contract check (CPU only).")
    print("  arXiv 2612.27170v1 (2026-12-16, cs.RO+cs.CV, Project page comment, HTML 9 tables/4 figures, paper arXiv nonexclusive-distrib 1.0; UCSD/Adobe; project page https://haodong2000.github.io/L1FT HTTP 200); official shared repo adobe-research/ASimpleWAM Adobe Research License (noncommercial, revocable; NOT OSI) commit " + SHA + "; snapshot root 6 + code/ 166 files/1,653,370B (128 Python/20,128 lines), shared L1FT+FAR, no weights/datasets")
    print("  method: L1FT directly fine-tunes native one-step WAM sampler with mean L1 loss on demonstrated action chunks (L_act=(1/d_a)(1/H) sum ||a_hat-a||_1), no teacher distillation/extra critic/architecture change, retains non-action objectives (ImageWAM image flow-matching weight 0.5), fixed shared Gaussian action noise, CUDA Graphs + selective compilation + task-condition precomputation")
    print("  results (未实测): RoboTwin 2.0 average SR FastWAM 91.20/native 69.10/L1FT 91.30 (131.35 vs 562.31 ms), ImageWAM 93.45/36.16/93.54 (94.36 vs 314.73 ms), FasterWAM 92.38/67.93/92.50 (116.52 vs 421.60 ms), +22.2/+57.4/+24.6 points, 3.3-4.3x eager; LIBERO 97.30/98.50/98.90; hardware-accelerated E2E no-I/O 23.09/20.18/25.72 ms, 15.6-24.4x GPU-compute speedup; Unitree G1 dynamic grasping L1FT 16/20,14/20,14/20 vs original 15/20,12/20,8/20, latency 565.04->131.74 ms")
    print("  caveats: robot manipulation only (LIBERO/RoboTwin/G1), no AD/CARLA/fixed-rig/S5/LEAD; needs CUDA GPU+EGL, torch>=2.7, LIBERO/RoboTwin datasets ~34/~415 GB, six checkpoints; HF unreachable/not downloaded/unverified; Adobe Research License noncommercial; local torch/transformers/diffusers missing, no GPU/LIBERO/RoboTwin/CARLA run; watchlist only for WAM inference efficiency; not policy/teacher; does not change AlignDrive→SparseDriveV2→HiP-AD order, SafeDriveVLA fallback, or S5 LEAD/CaRL teacher route; 未实测")


if __name__ == "__main__":
    main()
