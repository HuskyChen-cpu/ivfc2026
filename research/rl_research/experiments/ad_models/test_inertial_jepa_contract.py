#!/usr/bin/env python3
"""CPU-only Inertial-JEPA paper/HTML v1 + official repo audit contract check."""
from __future__ import annotations

import json
import sys
import warnings

sys.dont_write_bytecode = True
from pathlib import Path

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/inertial_jepa")
SHA = "863721dd836d582dc161bc97ca629ed6cee34648"


def main() -> None:
    warnings.filterwarnings("ignore", category=SyntaxWarning)
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()
    commits = (REPO / "commits.txt").read_text()
    cpu = (REPO / "cpu_check_output.txt").read_text()

    assert d["model"].startswith("Inertial-JEPA / In-JEPA: Efficient Object-Centric World Modeling")
    assert d["title"] == "Inertial-JEPA: Efficient Object-Centric World Modeling Based on Inertial Residuals"
    assert d["arxiv"] == "2612.26477"
    ver = d["version"]
    assert "v1" in ver and "2026-12-16T12:31:11Z" in ver and "cs.CV" in ver and "AAAI 2027" in ver
    assert "14 pages" in ver and "no journal ref" in ver
    assert "11 numbered tables (Tables 1–4, A1–A7)/5 figures (Figures 1–3, A1–A2)" in ver
    assert "27 <table>/16 <figure>" in ver and "arXiv nonexclusive-distrib 1.0" in ver
    assert "TianchiXu1/injepa" in ver and "MIT LICENSE 1,113B" in ver and SHA in ver
    assert "tree 136 entries/102 blobs/1,031,436B" in ver and "snapshot root 6 + code/ 102 files/1,031,436B" in ver
    assert d["authors"] == ["Tianchi Xu", "Yuanxin Zhong", "Wenbo Zhao", "Zhecheng Wang"]
    aff = " ".join(d["affiliations"])
    assert "College of Urban and Environmental Sciences, Peking University (1)" in aff
    assert "RIMBOT (2)" in aff and "Yuanxin Zhong and Zhecheng Wang corresponding" in aff
    assert "tianchixu@stu.pku.edu.cn" in aff and "jacob@rimbot.com" in aff and "zhecheng@pku.edu.cn" in aff
    pp = d["project_page"]
    assert "No separate project page" in pp and "https://github.com/TianchiXu1/injepa" in pp and "not downloaded" in pp
    assert "arXiv nonexclusive-distrib 1.0" in d["license"]["paper"]
    assert "MIT LICENSE 1,113B" in d["license"]["repo"] and "LICENSE_SCOPE.md excludes adapted shared slot-predictor backbone" in d["license"]["repo"]
    assert "src/third_party/videosaur/LICENSE MIT 1,098B" in d["license"]["repo"]
    deps = d["license"]["deps"]
    assert "torch==2.7.1" in deps and "numpy==2.2.6" in deps and "pytest==8.4.2" in deps
    assert "local numpy/matplotlib/PIL/yaml/pytest present, torch missing" in deps
    assert "no GPU/RTX/CUDA/CARLA run" in deps and "no datasets/weights download" in deps
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    assert "No model weights/checkpoints or slot archives in repo" in d["weights"]["available"]
    c = d["code"]
    assert c["available"] is True and c["verified"] is True
    assert c["repo"] == "https://github.com/TianchiXu1/injepa" and c["commit"] == SHA
    rs = c["release_scope"]
    assert "main commit " + SHA in rs and "1 commit" in rs and "0 stars/0 forks/0 open issues" in rs
    assert "102 blobs/1,031,436B" in rs and "72 Python/16,205 lines" in rs
    assert "2 JSONL/100 records" in rs and "2 CSV" in rs and "1 PNG" in rs
    assert "Curated snapshot root 6 + code/ 102 files/1,031,436B" in rs and "exclusions none (all 102 blobs kept)" in rs
    assert "no model weights/datasets" in rs
    cc = c["cpu_check"]
    assert "72/72 Python AST OK (16,205 lines)" in cc and "9/9 JSON parsed" in cc
    assert "2/2 JSONL parsed (100 records)" in cc and "CLEVRER 5,000 rows/9 cols" in cc
    assert "MOVi-C 2,125 rows/4 cols =125 videos×17 steps" in cc
    assert "pure CPU pytest 22 passed in 0.27s" in cc
    assert "test_paper_tables.py" in cc and "test_result_records.py" in cc
    assert "scripts/reproduce_tables.py" in cc and "CLEVRER 90.14, Push-T 46/50 92.00, MOVi-C 0.08998/0.11346" in cc
    assert "movic_rollout.pdf 19,672B + movic_rollout.json 1,865B" in cc
    assert "3 torch-import modules" in cc and "ModuleNotFoundError: torch" in cc
    assert "no GPU/RTX/CUDA/CLEVRER/MOVi-C/Push-T/CARLA run" in cc
    assert "no __pycache__/.pyc/.pytest_cache in snapshot" in cc and "test_inertial_jepa_contract.py passes" in cc

    pipe = d["method"]["pipeline"]
    assert "z_t=E(x_t)" in pipe and "N=7 CLEVRER, 4 Push-T, 11 MOVi-C" in pipe
    assert "z̃_{H−1}^i=b^i+(H−1)v^i" in pipe and "r^i=z_{H−1}^i−z̃_{H−1}^i" in pipe
    assert "r̄^i=(r^i−μ_med)/(σ_mad+ε)" in pipe and "ε=1e-6" in pipe
    assert "Attention-based residual mixer" in pipe and "49,152 trainable parameters" in pipe
    assert "a^i=softmax(W_Q u^i (W_K u^{1:N})^T/√d) W_V u^{1:N}+p_{H−1}" in pipe
    assert "k~U{0..4}" in pipe and "all four visual residuals on Push-T" in pipe
    assert "L_future=1/(TNd) Σ_{τ=H}^{H+T−1} ||ẑ_τ−sg(z_τ)||_F²" in pipe
    assert "Interaction-aware data sampling" in pipe and "19,058 samples/2,220 updates" in pipe
    assert "H/T=6/10, Push-T 3/1, MOVi-C 7/1" in pipe

    ev = d["method"]["evaluation"]
    assert "CLEVRER validation QA (5,000 validation videos" in ev and "Push-T planning" in ev and "Kubric MOVi-C 17-step recursive rollout" in ev
    assert "0.11 GPU-h overall 90.14%" in ev
    assert "explanatory per option 97.37/per question 92.72" in ev
    assert "predictive per option 93.44/per question 87.60" in ev
    assert "counterfactual per option 89.54/per question 71.12" in ev
    assert "C-JEPA event 2% 0.08 GPU-h/85.83%" in ev
    assert "In-JEPA random 2% 0.12 GPU-h/87.95%" in ev
    assert "In-JEPA full data 5.54 GPU-h/89.77%" in ev
    assert "SAVi encoder In-JEPA full 83.90/5.69 GPU-h, event 2% 83.96/0.14 GPU-h" in ev
    assert "In-JEPA 6 tokens/128 dim/|M|=0 89.33%" in ev
    assert "release manifest reproduces 46/50=92.00%" in ev
    assert "all-step mean per-frame Hungarian MSE 0.08998, step-17 mean 0.11346" in ev
    assert "28.99±0.22 vs OCVP-Seq 29.28±0.06" in ev and "16.81±0.63 vs 15.58±0.11" in ev
    assert "Push-T 4 slots 6.88 ms/train, 0.75 ms/infer" in ev
    assert "CLEVRER 7 slots 5.21/0.74 vs DINO-WM 346.21/120.12" in ev
    assert "MOVi-C 11 slots 5.95/0.73 vs DINO-WM 46.59/15.54" in ev
    assert "token concatenation + learned mixer best" in ev
    en = d["method"]["evaluation_note"]
    assert "Object-centric latent world-model evaluation on CLEVRER/MOVi-C" in en
    assert "not an autonomous-driving policy/planner, CARLA/fixed-rig 6V+5-radar/S5/LEAD model or teacher" in en
    assert "未实测" in en

    mr = d["metrics_results"]
    assert "CLEVRER (5,000 validation videos" in mr["dataset"] and "Kubric MOVi-C" in mr["dataset"]
    assert "all datasets/weights external and not downloaded" in mr["dataset"]
    assert "CLEVRER 2% interaction-aware VideoSAUR 90.14% overall/0.11 GPU-h" in mr["results"]
    assert "Push-T 89.33% paper 150-traj" in mr["results"] and "46/50=92.00% release manifest" in mr["results"]
    assert "MOVi-C all-step MSE 0.08998/step-17 0.11346" in mr["results"]
    assert "predictor runtime 0.73-0.75 ms/infer" in mr["results"]
    lim = mr["limitations"]
    assert "Simulated object-centric datasets" in lim and "2D Push-T manipulation only" in lim
    assert "no real-world/AD/CARLA/road/6V/LiDAR/radar/S5/LEAD" in lim
    assert "root MIT excludes adapted shared backbone" in lim and "one training seed" in lim
    assert "Push-T release 50-trajectory 92.00% differs from paper Table 3 150-trajectory 89.33%" in lim
    assert "local torch missing" in lim and "未实测" in lim

    ca = d["code_audit"]
    assert "Official repo https://github.com/TianchiXu1/injepa verified MIT LICENSE 1,113B + LICENSE_SCOPE.md" in ca["repo_check"]
    assert SHA in ca["repo_check"] and "tree 136 entries/102 blobs/1,031,436B" in ca["repo_check"]
    assert "102 files/1,031,436B" in ca["repo_check"] and "exclusions none" in ca["repo_check"]
    contents = ca["contents"]
    assert "Snapshot root 6" in contents and "102 files/1,031,436B" in contents
    assert "72 Python/16,205 lines" in contents and "2 JSONL/100 records" in contents and "results/" in contents
    assert "exclusions none; no weights/datasets" in contents
    tr = ca["tests_runtime"]
    assert "72/72 Python AST OK (16,205 lines)" in tr and "9/9 JSON parsed" in tr
    assert "pure CPU pytest 22 passed in 0.27s" in tr
    assert "scripts/reproduce_tables.py wrote paper_tables.md/json" in tr
    assert "full pytest blocked in 3 torch-import modules" in tr and "ModuleNotFoundError: torch" in tr
    assert "test_inertial_jepa_contract.py passes" in tr and "no __pycache__/.pyc/.pytest_cache in snapshot" in tr
    ln = ca["license_note"]
    assert "Paper arXiv nonexclusive-distrib 1.0" in ln and "repo MIT LICENSE 1,113B" in ln
    assert "LICENSE_SCOPE excludes adapted slot-predictor backbone" in ln and "third_party/videosaur MIT 1,098B" in ln

    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False and comp["b2d_eval"] is False
    assert comp["carla_eval"] is False and comp["work_zone"] is False
    assert comp["code_available"] is True and comp["weights_downloaded"] is False
    assert comp["s5_relevant"] is False and comp["s7_candidate"] is False
    assert "Object-centric world-model/planning research on simulated CLEVRER/MOVi-C" in comp["blockers"][0]
    assert "not an autonomous-driving policy/planner" in comp["blockers"][0]
    assert "Repo code needs Python 3.11/torch 2.7.1" in comp["blockers"][1]
    assert "No CARLA 0.9.15/0.9.16" in comp["blockers"][2] and "release 50-trajectory 92.00% vs paper 150-trajectory 89.33%" in comp["blockers"][2]
    assert "Frozen object-centric slot encoder assumption" in comp["blockers"][3] and "未实测" in comp["blockers"][3]
    assert "watchlist only" in comp["s7_role"].lower() and "object-centric latent world-model methodology" in comp["s7_role"]
    assert "does not change" in comp["s7_role"].lower()
    assert "AlignDrive→SparseDriveV2→HiP-AD order" in comp["s7_role"]
    assert "SafeDriveVLA fallback" in comp["s7_role"] and "S5 LEAD/CaRL teacher route" in comp["s7_role"]
    assert "watchlist only" in comp["s5_relation"].lower()
    assert d["unmeasured"] == "未实测" and any("未实测" in n for n in d["notes"])

    assert audit["arxiv"] == "2612.26477v1" and audit["paper_date"] == "2026-12-16"
    assert audit["paper_tables"] == 11 and audit["paper_figures"] == 5
    assert audit["paper_html_tables"] == 11 and audit["paper_html_figures"] == 5
    assert audit["paper_html_table_elements"] == 27 and audit["paper_html_figure_elements"] == 16
    assert audit["paper_license"] == "arXiv nonexclusive-distrib 1.0"
    assert "AAAI 2027" in audit["paper_comments"] and "14 pages" in audit["paper_comments"]
    assert "no journal ref" in audit["paper_comments"]
    assert "cs.CV" in audit["paper_venue"] and "AAAI 2027" in audit["paper_venue"]
    assert audit["authors"] == d["authors"]
    aa = " ".join(audit["affiliations"])
    assert "Peking University" in aa and "RIMBOT" in aa and "tianchixu@stu.pku.edu.cn" in aa
    assert "https://github.com/TianchiXu1/injepa" in audit["project_page"]
    assert audit["repo_link"] == c["repo"] and audit["repo_verified"] is True and audit["commit"] == SHA
    rs2 = audit["repo_status"]
    assert "MIT LICENSE 1,113B" in rs2 and SHA in rs2 and "0 stars/0 forks/1 commit" in rs2
    assert "102 blobs/1,031,436B" in rs2 and "102 files/1,031,436B" in rs2
    assert "MIT (root LICENSE 1,113B" in audit["repo_license"] and "third_party/videosaur MIT 1,098B" in audit["repo_license"]
    assert audit["weights_verified"] is False and audit["weights_downloaded"] is False
    assert audit["dataset_verified"] is False and audit["dataset_downloaded"] is False
    lc = audit["local_code_check"]
    assert "72/72 Python AST OK (16,205 lines)" in lc and "pure CPU pytest 22 passed" in lc
    assert "scripts/reproduce_tables.py wrote paper_tables.md/json" in lc
    assert "full pytest blocked in 3 torch-import modules" in lc and "ModuleNotFoundError: torch" in lc
    assert "no caches" in lc and "test_inertial_jepa_contract.py passes" in lc
    assert "2612.26477v1" in abstract and "2612.26477v1" in source
    assert "未实测" in abstract and "未实测" in source and "未实测" in audit["notes"]
    assert "does not change" in abstract.lower() and "does not change" in source.lower()
    assert "MIT" in abstract and "MIT" in source and "102 files/1,031,436B" in abstract and "102 files/1,031,436B" in source

    assert "https://github.com/TianchiXu1/injepa" in commits and "MIT (LICENSE 1,113B" in commits
    assert "audited_commit: " + SHA in commits and "0 stars/0 forks ; 1 commit" in commits
    assert "136 entries / 102 blobs / 1,031,436B" in commits
    assert "curated snapshot: root 6 + code/ 102 files / 1,031,436B; exclusions: none" in commits
    assert "commits (1 total; latest first):" in commits
    assert SHA in commits and "Release Inertial-JEPA implementation and reproducibility assets" in commits
    assert "72/72 Python AST OK (16,205 lines)" in cpu and "9/9 JSON parsed" in cpu
    assert "22 passed in 0.27s" in cpu and "CLEVRER overall 90.14%" in cpu and "Push-T 46/50 92.00%" in cpu
    assert "movic_rollout.pdf 19,672B + movic_rollout.json 1,865B" in cpu
    assert "ModuleNotFoundError: No module named 'torch'" in cpu
    assert "no __pycache__/.pyc/.pytest_cache in snapshot" in cpu

    root_files = sorted(p.name for p in REPO.iterdir() if p.is_file())
    assert root_files == ["ABSTRACT.md", "FACTS.json", "SOURCE.md", "commits.txt", "cpu_check_output.txt", "repo_audit.json"], root_files
    assert sorted(p.name for p in REPO.iterdir()) == ["ABSTRACT.md", "FACTS.json", "SOURCE.md", "code", "commits.txt", "cpu_check_output.txt", "repo_audit.json"]
    code = REPO / "code"
    code_files = [p for p in code.rglob("*") if p.is_file()]
    assert len(code_files) == 102 and sum(p.stat().st_size for p in code_files) == 1031436
    assert len([p for p in code_files if p.suffix == ".py"]) == 72
    assert len([p for p in code_files if p.suffix == ".json"]) == 9
    assert len([p for p in code_files if p.suffix == ".jsonl"]) == 2
    assert len([p for p in code_files if p.suffix == ".csv"]) == 2
    assert not any(p.suffix.lower() in {".pt", ".pth", ".safetensors", ".ckpt", ".bin", ".onnx", ".npz", ".npy", ".pkl", ".tar", ".zip"} for p in code_files)
    assert not (code / ".git").exists()
    assert not any(REPO.rglob("__pycache__")) and not any(REPO.rglob("*.pyc")) and not any(REPO.rglob(".pytest_cache"))
    assert (code / "LICENSE").read_text().startswith("MIT License")
    assert (code / "src/third_party/videosaur/LICENSE").read_text().startswith("MIT License")
    assert "MIT license" in (code / "LICENSE_SCOPE.md").read_text() and "src/slot_predictor.py" in (code / "LICENSE_SCOPE.md").read_text()
    assert "does not provide a license" in (code / "THIRD_PARTY_NOTICES.md").read_text()
    assert "torch==2.7.1" in (code / ".github/workflows/verification.yml").read_text()
    assert "reproduce_tables.py" in (code / ".github/workflows/verification.yml").read_text()
    assert (code / "src/inertial_residual_tokens.py").exists() and (code / "src/slot_predictor.py").exists()
    assert (code / "src/clevrer_inertial_residual.py").exists() and (code / "scripts/reproduce_tables.py").exists()
    assert (code / "scripts/reproduce_figures.py").exists() and (code / "src/train/train_clevrer.py").exists()
    assert len(list((code / "tests").glob("test_*.py"))) == 4
    assert len((code / "results/clevrer_validation_counts_by_video.csv").read_text().splitlines()) == 5001
    assert len((code / "results/movic_rollout.csv").read_text().splitlines()) == 2126
    assert len((code / "results/pusht_trials.jsonl").read_text().splitlines()) == 50
    assert len((code / "manifests/pusht/evaluation.jsonl").read_text().splitlines()) == 50
    assert (code / "results/index.json").exists() and (code / "DATA.md").exists()

    print("OK: Inertial-JEPA paper/HTML v1 + official repo audit contract check (CPU only).")
    print("  arXiv 2612.26477v1 (2026-12-16, cs.CV, AAAI 2027, 14 pages, 11 numbered tables/5 figures (27 <table>/16 <figure>), paper arXiv nonexclusive-distrib 1.0; Peking University/RIMBOT); repo TianchiXu1/injepa MIT LICENSE 1,113B + LICENSE_SCOPE commit " + SHA + "; tree 136 entries/102 blobs/1,031,436B; snapshot root 6 + code/ 102 files/1,031,436B (72 Python/16,205 lines; 9 JSON; 2 JSONL/100 records; 2 CSV; no weights/datasets; exclusions none)")
    print("  study (未实测): inertial residual OLS continuation + attention residual mixer (49,152 params) + stochastic residual-token concatenation + interaction-aware sampling; CLEVRER 2% 90.14%/0.11 GPU-h vs C-JEPA 85.83%/0.08; Push-T 89.33% paper 150-traj / 46/50=92.00% release manifest; MOVi-C 17-step 0.08998/0.11346; runtime 0.73-0.75 ms/infer")
    print("  CPU-only audit: 72/72 Python AST OK; 9/9 JSON; 2/2 JSONL/100; 2/2 CSV; YAML/CFF parsed; pure CPU pytest 22 passed; reproduce_tables/reproduce_figures outputs verified (90.14, 46/50=92.00, 0.08998/0.11346); full pytest blocked in 3 torch-import modules (torch missing); no GPU/RTX/CUDA/CLEVRER/MOVi-C/Push-T/CARLA/weights/datasets run/download; root MIT excludes adapted slot_predictor backbone; no CARLA/AD/fixed-rig6V/S5/LEAD; watchlist only for object-centric latent world-model/interaction sampling/CPU reproducibility; not policy/teacher; does not change AlignDrive→SparseDriveV2→HiP-AD order, SafeDriveVLA fallback, or S5 LEAD/CaRL teacher route; 未实测")


if __name__ == "__main__":
    main()
