#!/usr/bin/env python3
"""CPU-only DARC paper/HTML v1 + project page + official repo audit contract check."""
from __future__ import annotations

import json
import sys
import warnings

sys.dont_write_bytecode = True
from pathlib import Path

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/darc_video_wm")
SHA = "978bad431ea394472c666e62ef9e254f16a2b7c3"


def main() -> None:
    warnings.filterwarnings("ignore", category=SyntaxWarning)
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()
    commits = (REPO / "commits.txt").read_text()
    cpu = (REPO / "cpu_check_output.txt").read_text()

    assert d["model"].startswith("DARC / Defect-Adaptive Reanchoring Controller")
    assert d["title"] == "DARC: Accelerating Video World Models at the Edge via Defect-Adaptive Reanchoring"
    assert d["arxiv"] == "2612.29444"
    ver = d["version"]
    assert "v1" in ver and "2026-12-17T18:59:57Z" in ver and "cs.CV primary + cs.AI" in ver
    assert "Accepted at ICLR 2027" in ver and "no journal ref" in ver
    assert "23 numbered tables (Tables 1–23)/11 figures (Figures 1–11)" in ver
    assert "50 <table>/36 <figure>" in ver and "CC BY 4.0" in ver
    assert "umair1221/DARC" in ver and "Apache-2.0 LICENSE 11,358B" in ver and SHA in ver
    assert "tree 57 entries/43 blobs/24,038,147B" in ver and "snapshot root 6 + code/ 39 files/479,752B" in ver
    assert "4 media mp4/gif 23,558,395B" in ver and "no weights/datasets" in ver
    assert d["authors"] == ["Umair Nawaz", "Ufaq Khan", "Abdelrahman M Shaker", "Muhammad Haris Khan", "Salman Khan", "Fahad Shahbaz Khan"]
    aff = " ".join(d["affiliations"])
    assert "Mohamed bin Zayed University of Artificial Intelligence (1)" in aff
    assert "Linköping University (2)" in aff and "No emails printed" in aff
    pp = d["project_page"]
    assert "https://umair1221.github.io/DARC-page/" in pp and "https://openreview.net/forum?id=7lPelnWkM5" in pp
    assert "https://github.com/umair1221/DARC" in pp and "rho=0.95" in pp and "2.26-3.35" in pp
    assert "CC BY 4.0" in d["license"]["paper"]
    assert "Apache-2.0 (LICENSE 11,358B" in d["license"]["repo"]
    deps = d["license"]["deps"]
    assert "Python>=3.10" in deps and "torch>=2.1" in deps and "numpy, lpips, scikit-image, imageio[pyav]" in deps
    assert "local torch missing -> pytest blocked at tests/conftest.py import torch" in deps
    assert "no weights/datasets downloaded" in deps
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    assert "No model weights/checkpoints in repo" in d["weights"]["available"]
    assert "7 benchmark prompt/sample manifests (420 records)" in d["weights"]["available"]
    c = d["code"]
    assert c["available"] is True and c["verified"] is True
    assert c["repo"] == "https://github.com/umair1221/DARC" and c["commit"] == SHA
    rs = c["release_scope"]
    assert "main commit " + SHA in rs and "6 commits" in rs and "1 star/0 forks/0 open issues" in rs
    assert "43 blobs/24,038,147B" in rs and "17 Python/2,088 lines" in rs and "7 JSONL/420 records" in rs
    assert "39 files/479,752B" in rs and "4 media assets 23,558,395B" in rs
    assert "assets/teaser.mp4 10,331,725B" in rs and "assets/demo_sana_wm.mp4 568,594B" in rs
    assert "no model weights/checkpoints/datasets" in rs
    cc = c["cpu_check"]
    assert "17/17 Python AST OK (2,088 lines)" in cc and "7/7 JSONL parsed (420 records" in cc
    assert "torch>=2.1" in cc and "pytest tests blocked at tests/conftest.py import torch" in cc
    assert "0 tests run" in cc and "no GPU/H200/Jetson AGX Thor/RTX 3090Ti/A6000/A100/CUDA" in cc
    assert "OpenReview/weights/datasets run/download" in cc and "no __pycache__/.pyc/.pytest_cache in snapshot" in cc

    pipe = d["method"]["pipeline"]
    assert "DARC (Defect-Adaptive Reanchoring Controller) is a training-free, plug-and-play controller" in pipe
    assert "anchors j0<j1" in pipe and "p=8192" in pipe
    assert "alpha_k^(i)=rho_k^(i) alpha_x,k^(i)+(1-rho_k^(i)) alpha_t,k" in pipe
    assert "Yhat_k = H + beta (S - H)" in pipe and "hold H=Y_j1" in pipe
    assert "relative RMS defect d_k" in pipe and "error_budget epsilon" in pipe and "max_transport_span m" in pipe
    assert "first three steps and last step always call model" in pipe
    assert "checkpoint, native timestep grid and solver update unchanged" in pipe
    assert "DarcConfig fields: num_steps, error_budget, max_transport_span=10, signature_values=8192" in pipe
    assert "predictor='calibrated_blend'" in pipe and "stacked_cfg=False" in pipe
    assert "3009aebfcd3f79c308a5f9d66319eef60b119be7" in pipe
    assert "18d7de53040f2e1ecb349c688f4b9eb895766aa1" in pipe
    assert "e484206bbd4360ae56ed8abad51c83f2457ac092" in pipe
    assert "3fb82e1939bfcf87d6e27a7da57d8b55ff9cb393" in pipe

    ev = d["method"]["evaluation"]
    assert "SANA-WM on SANA-Bench and VBench-I2V" in ev and "Cosmos-Predict2.5-2B on VBench-T2V and PAI-Bench-G" in ev
    assert "MiniWorld-1B on DROID-100 and RealEstate10K" in ev and "Astra on Sekai" in ev
    assert "SANA-Bench SANA-WM 986.2s -> 431.7s (2.28×, -60.8% energy)" in ev
    assert "20.79/0.699/0.159 -> 21.88/0.710/0.139 (+1.09 dB)" in ev
    assert "VBench-I2V 39.9s -> 11.9s (3.35×, -65.0%)" in ev and "27.40/0.876/0.060 -> 28.52/0.885/0.057 (+1.12 dB)" in ev
    assert "VBench-T2V Cosmos 289.6s -> 104.3s (2.78×, -64.3%)" in ev
    assert "DROID MiniWorld-1B 71.0s -> 31.4s (2.26×, -53.5%)" in ev
    assert "RealEstate10K 72.2s -> 30.7s (2.35×, -44.7%)" in ev
    assert "Sekai Astra 70.0s -> 28.3s (2.47×, -61.8%)" in ev
    assert "SANA-WM Thor 2.4×/-59.0%, RTX 3090Ti 2.6×/-61.6%, A6000 2.7×/-63.5%, A100 2.7×/-62.3%" in ev
    assert "Astra 2.8×/-64.6%, 3.1×/-65.1%, 2.6×/-62.6%, 3.8×/-71.0%" in ev
    assert "fastest in 15/16 model-device settings" in ev and "most energy-efficient in all 16/16" in ev
    assert "Spearman rho=0.95 vs ≤0.50" in ev and "0.61 vs ≤0.36" in ev
    assert "SANA-WM exact 60 calls/11.13 kJ -> DARC 21.2 calls/11.14 kJ per call, 2.11×, 56.4% energy saving" in ev
    assert "MiniWorld-1B exact 230 calls/31.1 J -> DARC 58 calls/32.1 J per call, 3.03×, 69.5% saving" in ev
    assert "periodic hold PSNR 19.52/SSIM .698/LPIPS .254" in ev
    assert "full DARC 23.18/.792/.162" in ev and "CamMC error .021 -> .012" in ev
    assert "DARC-FS few-step/distilled on 4-step SANA-WM (Table 22)" in ev and "1.45× full / 1.68× stream" in ev
    assert "at 4/8 sampler steps no speedup" in ev
    assert "paper Table 8 span caps m=5/8/5/5/5/5 vs repo DarcConfig default max_transport_span=10" in ev
    assert "explicit --darc_span" in ev
    en = d["method"]["evaluation_note"]
    assert "Video world-model inference acceleration/quality/energy evaluation" in en
    assert "not an autonomous-driving policy/planner, CARLA/fixed-rig 6V+5-radar/S5/LEAD model or teacher" in en
    assert "未实测" in en

    mr = d["metrics_results"]
    assert "7 benchmark prompt/sample manifests in repo" in mr["dataset"] and "420 JSONL records + 32 txt clips" in mr["dataset"]
    assert "actual datasets/videos and world-model checkpoints external/not downloaded" in mr["dataset"]
    assert "H200 2.26-3.35× speedup" in mr["results"] and "routing Spearman rho=0.95" in mr["results"]
    assert "32-65% lower energy" in mr["results"] or "32-65%" in mr["results"]
    assert "56.4%/69.5% measured energy savings" in mr["results"]
    lim = mr["limitations"]
    assert "Training-free empirical exposure score gives no certified trajectory-error bound" in lim
    assert "span-cap default discrepancy" in lim and "m=10 vs paper Table 8 m=5/8/5/5/5/5" in lim
    assert "no AD/CARLA/fixed-rig6V/S5/LEAD" in lim and "未实测" in lim

    ca = d["code_audit"]
    assert "Official repo https://github.com/umair1221/DARC verified Apache-2.0 LICENSE 11,358B" in ca["repo_check"]
    assert SHA in ca["repo_check"] and "tree 57 entries/43 blobs/24,038,147B" in ca["repo_check"]
    assert "39 files/479,752B" in ca["repo_check"] and "4 media assets 23,558,395B" in ca["repo_check"]
    contents = ca["contents"]
    assert "39 files/479,752B" in contents and "17 Python/2,088 lines" in contents and "7 JSONL/420 records" in contents
    assert "exclusions only assets/teaser_preview.gif 9,002,356B" in contents
    assert "no model weights/benchmark videos/datasets" in contents
    tr = ca["tests_runtime"]
    assert "17/17 Python AST OK (2,088 lines)" in tr and "7/7 JSONL parsed (420 records)" in tr
    assert "pyproject TOML parsed (darc; Python>=3.10; torch>=2.1" in tr
    assert "pytest tests blocked at tests/conftest.py import torch" in tr and "0 tests run" in tr
    assert "NOT run GPU/H200/Jetson AGX Thor/RTX 3090Ti/A6000/A100/CUDA" in tr
    assert "no __pycache__/.pyc/.pytest_cache in snapshot" in tr and "test_darc_video_wm_contract.py passes" in tr
    ln = ca["license_note"]
    assert "Paper CC BY 4.0" in ln and "repo Apache-2.0 LICENSE 11,358B" in ln and "standard Apache-2.0 text" in ln

    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False and comp["b2d_eval"] is False
    assert comp["carla_eval"] is False and comp["work_zone"] is False
    assert comp["code_available"] is True and comp["weights_downloaded"] is False
    assert comp["s5_relevant"] is False and comp["s7_candidate"] is False
    assert "Training-free video world-model inference acceleration controller" in comp["blockers"][0]
    assert "not an autonomous-driving policy/planner" in comp["blockers"][0]
    assert "Repo requires torch>=2.1 and external world models" in comp["blockers"][1]
    assert "Evaluated on video generation quality" in comp["blockers"][2]
    assert "No certified error bound" in comp["blockers"][3] and "未实测" in comp["blockers"][3]
    assert "watchlist only" in comp["s7_role"].lower() and "video-world-model inference acceleration" in comp["s7_role"]
    assert "does not change" in comp["s7_role"].lower()
    assert "AlignDrive→SparseDriveV2→HiP-AD order" in comp["s7_role"]
    assert "SafeDriveVLA fallback" in comp["s7_role"] and "S5 LEAD/CaRL teacher route" in comp["s7_role"]
    assert "watchlist only" in comp["s5_relation"].lower()
    assert d["unmeasured"] == "未实测" and any("未实测" in n for n in d["notes"])

    assert audit["arxiv"] == "2612.29444v1" and audit["paper_date"] == "2026-12-17"
    assert audit["paper_tables"] == 23 and audit["paper_figures"] == 11
    assert audit["paper_html_tables"] == 23 and audit["paper_html_figures"] == 11
    assert audit["paper_html_table_elements"] == 50 and audit["paper_html_figure_elements"] == 36
    assert audit["paper_license"] == "CC BY 4.0"
    assert "Accepted at ICLR 2027" in audit["paper_comments"] and "50 <table>/36 <figure>" in audit["paper_comments"]
    assert "no journal ref" in audit["paper_comments"]
    assert "cs.CV primary + cs.AI" in audit["paper_venue"] and "Accepted at ICLR 2027" in audit["paper_venue"]
    assert audit["authors"] == d["authors"]
    aa = " ".join(audit["affiliations"])
    assert "Mohamed bin Zayed University of Artificial Intelligence" in aa and "Linköping University" in aa and "No emails printed" in aa
    assert "https://umair1221.github.io/DARC-page/" in audit["project_page"]
    assert audit["repo_link"] == c["repo"] and audit["repo_verified"] is True and audit["commit"] == SHA
    rs2 = audit["repo_status"]
    assert "Apache-2.0 LICENSE 11,358B" in rs2 and SHA in rs2 and "1 star/0 forks/6 commits" in rs2
    assert "43 blobs/24,038,147B" in rs2 and "39 files/479,752B" in rs2 and "OpenReview PDF not downloaded" in rs2
    assert "Apache-2.0" in audit["repo_license"] and "CC BY 4.0" in audit["repo_license"]
    assert audit["weights_verified"] is False and audit["weights_downloaded"] is False
    assert audit["dataset_verified"] is False and audit["dataset_downloaded"] is False
    lc = audit["local_code_check"]
    assert "17/17 Python AST OK (2,088 lines)" in lc and "7/7 JSONL parsed (420 records)" in lc
    assert "pytest blocked at tests/conftest.py import torch" in lc and "0 tests run" in lc
    assert "NOT run GPU/H200/Jetson AGX Thor/RTX 3090Ti/A6000/A100/CUDA" in lc
    assert "no caches" in lc and "test_darc_video_wm_contract.py passes" in lc
    assert "2612.29444v1" in abstract and "2612.29444v1" in source
    assert "未实测" in abstract and "未实测" in source and "未实测" in audit["notes"]
    assert "does not change" in abstract.lower() and "does not change" in source.lower()
    assert "CC BY 4.0" in abstract and "CC BY 4.0" in source
    assert "39 files/479,752B" in abstract and "39 files/479,752B" in source

    assert "https://github.com/umair1221/DARC" in commits and "Apache-2.0 (LICENSE 11,358B" in commits
    assert "audited_commit: " + SHA in commits and "1 star/0 forks ; 6 commits" in commits
    assert "57 entries / 43 blobs / 24,038,147B" in commits
    assert "curated snapshot: root 6 + code/ 39 files / 479,752B" in commits
    assert "exclusions: 4 media assets 23,558,395B" in commits
    assert "commits (6 total; latest first):" in commits
    for sha, msg in [(SHA, "Updated repos"), ("f6e38f5e0c9117b9f40a76e51d1815ced26bf486", "Updated repos"), ("2139343ede0a3c4b92f0ef723ddbb1cc226c34de", "Updated repos"), ("1b335f4e3479bcbc83380679f8d634f5fa659fcd", "Add demo video to the README"), ("81de096a1c9ae9fc8ffd06c42261969e6be73470", "Add one-sample SANA-WM demo"), ("895c093aba020ee6937c10cab7f137e3975ebf3a", "Initial release of DARC")]:
        assert sha in commits and msg in commits
    assert "17/17 Python AST OK (2,088 lines)" in cpu and "7/7 JSONL parsed (420 records" in cpu
    assert "ModuleNotFoundError: No module named 'torch'" in cpu
    assert "2026-12-17T18:59:57Z" in cpu and "Accepted at ICLR 2027" in cpu and "CC BY 4.0" in cpu
    assert "no __pycache__/.pyc/.pytest_cache in snapshot" in cpu

    root_files = sorted(p.name for p in REPO.iterdir() if p.is_file())
    assert root_files == ["ABSTRACT.md", "FACTS.json", "SOURCE.md", "commits.txt", "cpu_check_output.txt", "repo_audit.json"], root_files
    assert sorted(p.name for p in REPO.iterdir()) == ["ABSTRACT.md", "FACTS.json", "SOURCE.md", "code", "commits.txt", "cpu_check_output.txt", "repo_audit.json"]
    code = REPO / "code"
    code_files = [p for p in code.rglob("*") if p.is_file()]
    assert len(code_files) == 39 and sum(p.stat().st_size for p in code_files) == 479752
    assert len([p for p in code_files if p.suffix == ".py"]) == 17
    assert len([p for p in code_files if p.suffix == ".jsonl"]) == 7
    assert not any(p.suffix.lower() in {".mp4", ".gif", ".webp", ".pt", ".pth", ".safetensors", ".ckpt", ".bin", ".onnx", ".npz", ".npy", ".pdf"} for p in code_files)
    assert not (code / ".git").exists()
    assert not any(REPO.rglob("__pycache__")) and not any(REPO.rglob("*.pyc")) and not any(REPO.rglob(".pytest_cache"))
    assert (code / "LICENSE").read_text().lstrip().startswith("Apache License")
    assert "torch>=2.1" in (code / "pyproject.toml").read_text()
    assert "license: Apache-2.0" in (code / "CITATION.cff").read_text()
    ctrl = (code / "darc/controller.py").read_text()
    assert "class DarcConfig" in ctrl and "max_transport_span: int = 10" in ctrl and "signature_values: int = 8192" in ctrl
    assert 'predictor: Predictor = "calibrated_blend"' in ctrl
    assert "def signal_weight" in ctrl and "class DarcController" in ctrl
    assert "darc/integrations/sana_wm.py" and (code / "darc/integrations/sana_wm.py").exists()
    assert (code / "darc/integrations/cosmos.py").exists() and (code / "darc/integrations/window.py").exists()
    assert (code / "Models/SANA-WM/inference_sana_wm_darc.py").exists()
    assert (code / "Models/Cosmos-Predict2.5/inference_darc.py").exists()
    assert (code / "Models/MiniWorld/miniworld_darc.patch").exists()
    assert (code / "Models/Astra/infer_astra_darc.py").exists()
    assert len(list((code / "tests").glob("test_*.py"))) == 3 and (code / "tests/conftest.py").exists()
    assert "pip install torch --index-url https://download.pytorch.org/whl/cpu" in (code / ".github/workflows/tests.yml").read_text()
    assert "3.10" in (code / ".github/workflows/tests.yml").read_text() and "3.12" in (code / ".github/workflows/tests.yml").read_text()

    print("OK: DARC paper/HTML v1 + project page + official repo audit contract check (CPU only).")
    print("  arXiv 2612.29444v1 (2026-12-17, cs.CV+cs.AI, ICLR 2027, 23 numbered tables/11 figures (50 <table>/36 <figure>), paper CC BY 4.0; MBZUAI/Linköping; project page umair1221.github.io/DARC-page/); repo umair1221/DARC Apache-2.0 LICENSE 11,358B commit " + SHA + "; tree 57 entries/43 blobs/24,038,147B; snapshot root 6 + code/ 39 files/479,752B (excl 4 media mp4/gif 23,558,395B; 17 Python/2,088 lines; 7 JSONL/420 records; no weights/datasets)")
    print("  study (未实测): training-free plug-and-play DARC controller; fresh calls as anchors+forecast feedback; state-conditioned complete-output transport/calibrated secant+blend; defect-exposure budget/adaptive reanchoring; H200 2.26-3.35× across 7 benchmarks with matched-speed PSNR +0.70-1.42 dB; Jetson AGX Thor 2.4-3.0× + 59-70% energy; up to 3.8× across 5 GPU platforms; routing rho=0.95 vs ≤0.50")
    print("  CPU-only audit: 17/17 Python AST OK; 7/7 JSONL parsed; pyproject/YAML parsed; pytest blocked at tests/conftest.py import torch (torch missing, 0 tests run); local torch missing; NOT run GPU/H200/Jetson/RTX/CUDA/OpenReview/weights/datasets/CARLA; discrepancy code/README max_transport_span=10 vs paper Table 8 m=5/8/5/5/5/5; no CARLA/AD/fixed-rig6V/S5/LEAD; watchlist only for video-world-model inference efficiency/edge; not policy/teacher; does not change AlignDrive→SparseDriveV2→HiP-AD order, SafeDriveVLA fallback, or S5 LEAD/CaRL teacher route; 未实测")


if __name__ == "__main__":
    main()
