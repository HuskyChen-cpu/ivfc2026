#!/usr/bin/env python3
"""CPU-only CAT paper/HTML v1 + project page + official repo audit contract check."""
from __future__ import annotations

import json
import sys
import warnings

sys.dont_write_bytecode = True
from pathlib import Path

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/cat_tokenization")
SHA = "33d8c01daaab88b4e21ee58b1391212d42101703"


def main() -> None:
    warnings.filterwarnings("ignore", category=SyntaxWarning)
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()
    commits = (REPO / "commits.txt").read_text()
    cpu = (REPO / "cpu_check_output.txt").read_text()

    assert d["model"].startswith("CAT / Control-Aware Tokenization")
    assert d["title"] == "Control-Aware Tokenization for Video World Models of Physical Interaction"
    assert d["arxiv"] == "2612.28335"
    ver = d["version"]
    assert "v1" in ver and "2026-12-17T10:20:36Z" in ver and "cs.CV" in ver and "no comments/journal ref" in ver
    assert "8 numbered tables (Tables 1–8)/9 figures (Figures 1–9)" in ver
    assert "13 <table>/18 <figure>" in ver and "CC BY-SA 4.0" in ver
    assert "xavihart/CAT" in ver and "MIT LICENSE 1,436B" in ver and SHA in ver
    assert "tree 91 blobs/1,847,660B" in ver and "curated snapshot root 6 + code/ 87 files/595,529B" in ver
    assert "exclusions 4 assets PNG 1,252,131B" in ver and "no weights/datasets included" in ver
    assert d["authors"] == ["Haotian Xue", "Lama Moukheiber", "Yongxin Chen"]
    aff = " ".join(d["affiliations"])
    assert "Georgia Institute of Technology" in aff and "No emails printed" in aff
    pp = d["project_page"]
    assert "https://xavihart.github.io/CAT/" in pp and "https://github.com/xavihart/CAT" in pp
    assert "https://github.com/xavihart/ACWM-Phys" in pp and "no HF/checkpoint download link" in pp
    assert "CC BY-SA 4.0" in d["license"]["paper"]
    assert "MIT License 1,436B" in d["license"]["repo"] and "Wan2.1" in d["license"]["repo"]
    assert "Apache-2.0" in d["license"]["repo"] and "NOASSERTION" in d["license"]["repo"]
    deps = d["license"]["deps"]
    assert "torch>=2.4.0" in deps and "diffusers>=0.30.0" in deps and "lpips>=0.1.4" in deps and "pyyaml>=6.0" in deps
    assert "torch/torchvision/diffusers/transformers/accelerate/safetensors/decord/av/einops/wandb/omegaconf/huggingface_hub/lpips missing" in deps
    assert "no GPU/H100/GB300/CUDA run" in deps and "no data/checkpoint download" in deps
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    assert "No weights/checkpoints in repo" in d["weights"]["available"]
    assert 'HF_REPO = \'ANONYMOUS/CAT\' placeholder' in d["weights"]["available"]
    assert "t1an/ACWM-Phys (~30 GB) not downloaded" in d["weights"]["available"]
    c = d["code"]
    assert c["available"] is True and c["verified"] is True
    assert c["repo"] == "https://github.com/xavihart/CAT" and c["commit"] == SHA
    rs = c["release_scope"]
    assert "main commit " + SHA in rs and "2 commits" in rs and "0 stars/0 forks/1 open issue" in rs
    assert "91 entries/91 blobs/1,847,660B" in rs and "72 Python/13,549 lines" in rs and "8 YAML" in rs
    assert "87 files/595,529B" in rs and "4 assets PNG 1,252,131B" in rs
    assert "assets/teaser.png 372,361B" in rs and "assets/rollouts.png 694,014B" in rs
    assert "assets/pipeline.png 170,702B" in rs and "assets/recon_vs_rollout.png 15,054B" in rs
    assert "download_ckpts.py placeholder HF_REPO" in rs and "no tests in repo" in rs
    cc = c["cpu_check"]
    assert "72/72 Python AST OK (13,549 lines)" in cc and "8/8 YAML parsed" in cc
    assert "3/3 shell bash -n OK" in cc and "requirements.txt parsed/listed" in cc and "no tests in repo" in cc
    assert "HF_REPO='ANONYMOUS/CAT' placeholder" in cc and "HF t1an/ACWM-Phys (~30 GB)" in cc
    assert "torch/torchvision/diffusers/transformers/accelerate/safetensors/decord/av/einops/wandb/omegaconf/huggingface_hub/lpips missing" in cc
    assert "NOT run training/inference/tokenizer adaptation/world model GPU/H100/GB300/CUDA/CARLA" in cc
    assert "no data/checkpoints downloaded" in cc and "no __pycache__/.pyc/.pytest_cache in snapshot" in cc
    assert "test_cat_tokenization_contract.py passes" in cc

    pipe = d["method"]["pipeline"]
    assert "CAT (Control-Aware Tokenization) adapts a pretrained image autoencoder (SD-VAE ft-mse)" in pipe
    assert "Stage 1 tokenizer adaptation (15k steps, batch 24 frame pairs)" in pipe
    assert "action-conditioned latent prediction loss w_p ||P_phi(z_t, a_bar_t) - z_{t+1}||^2" in pipe
    assert "lambda SIGReg(z) with lambda=0.1" in pipe and "P_phi is a 6-layer transformer width 384 with AdaLN" in pipe
    assert "Stage 2 decoder refinement (12k steps)" in pipe and "L1 + LPIPS" in pipe
    assert "Stage 3 channel-wise ZCA normalization" in pipe and "z' = s Sigma^{-1/2}(z - mu)" in pipe
    assert "Stage 4 identical ACWM-DiT-S world model" in pipe and "216M causal DiT, d=768, 10 layers, 12 heads" in pipe
    assert "60k steps batch 48 lr 1e-4 constant" in pipe and "3 seeds per tokenizer and environment" in pipe

    ev = d["method"]["evaluation"]
    assert "ACWM-Phys five environments (Table 1)" in ev
    assert "pour water (fluid, 4-dim per-step increment action, 128x128" in ev
    assert "cloth move (deformable, 8-dim per-step increment, 240x240" in ev
    assert "robot arm (articulated kinematics, 7-dim per-step joint increments" in ev
    assert "push rope (deformable, 2-dim absolute pusher position" in ev
    assert "push sand (granular, 7-dim absolute pusher pose" in ev
    assert "50 IND test trajectories per environment" in ev and "50 denoising steps" in ev and "3 seeds" in ev
    assert "pour water 28.91 vs 28.84 (+0.08±0.18, 2/3 seeds)" in ev
    assert "cloth move 28.61 vs 28.26 (+0.35±0.21, 3/3)" in ev
    assert "robot arm 42.31 vs 41.00 (+1.30±0.45, 3/3)" in ev
    assert "push rope 41.73 vs 41.48 (+0.25±0.13, 3/3)" in ev
    assert "push sand 37.74 vs 37.74 (+0.01±0.24, 2/3)" in ev
    assert "original SD-VAE 26.36/27.76/32.77/34.46/34.32" in ev
    assert "moving-part PSNR CAT 20.81/17.21/27.13/23.41/23.92 vs control 20.74/16.90/25.52/23.22/23.92" in ev
    assert "domain FT alone largest jump (+2.43/+0.44/+8.35/+6.87/+2.91)" in ev
    assert "+control-aware loss (+0.09/+0.46/+1.06/+0.33/+0.71)" in ev
    assert "Table 6 OOD: CAT 27.63/26.96/23.69/39.00/27.81 vs control 27.40/27.37/23.35/38.87/27.27" in ev
    assert "temporal motion collapse on sixth rigid stack-cube env" in ev and "diagnostic m(E)" in ev
    en = d["method"]["evaluation_note"]
    assert "Video world-model tokenizer/representation study on simulated ACWM-Phys" in en
    assert "not an autonomous-driving policy/planner, CARLA/fixed-rig 6V+5-radar/S5/LEAD model or teacher" in en
    assert "未实测" in en

    mr = d["metrics_results"]
    assert "ACWM-Phys simulated benchmark 5 environments" in mr["dataset"]
    assert "HF dataset t1an/ACWM-Phys (~30 GB) not downloaded" in mr["dataset"]
    assert "CAT PSNR 28.91/28.61/42.31/41.73/37.74 vs budget-matched control 28.84/28.26/41.00/41.48/37.74" in mr["results"]
    assert "robot arm domain adaptation 32.77→41.00 and CAT +1.30 dB" in mr["results"]
    lim = mr["limitations"]
    assert "In-distribution gains only; OOD splits lose most advantage" in lim
    assert "did not ablate action conditioning vs unconditional temporal prediction" in lim
    assert "one per-frame 4-channel SD-VAE + 216M causal DiT" in lim
    assert "HF_REPO='ANONYMOUS/CAT' placeholder" in lim and "no GPU/H100/GB300/CUDA/CARLA/weights run" in lim
    assert "未实测" in lim

    ca = d["code_audit"]
    assert "Official repo https://github.com/xavihart/CAT verified main commit " + SHA in ca["repo_check"]
    assert "tree 91 blobs/1,847,660B" in ca["repo_check"] and "87 files/595,529B" in ca["repo_check"]
    assert "4 assets PNG 1,252,131B" in ca["repo_check"] and "Wan2.1 Apache-2.0 notice" in ca["repo_check"]
    contents = ca["contents"]
    assert "87 files/595,529B" in contents and "72 Python/13,549 lines" in contents and "8 YAML" in contents
    assert "exclusions only assets/teaser.png 372,361B" in contents
    assert "download_ckpts.py placeholder HF_REPO='ANONYMOUS/CAT'" in contents
    tr = ca["tests_runtime"]
    assert "72/72 Python AST OK (13,549 lines)" in tr and "8/8 YAML parsed" in tr and "3/3 shell bash -n OK" in tr
    assert "HF_REPO='ANONYMOUS/CAT' placeholder" in tr and "HF t1an/ACWM-Phys (~30 GB)" in tr
    assert "NOT run training/inference/adaptation/world model/H100/GB300/CUDA/CARLA" in tr
    assert "no __pycache__/.pyc/.pytest_cache in snapshot" in tr and "test_cat_tokenization_contract.py passes" in tr
    ln = ca["license_note"]
    assert "Paper CC BY-SA 4.0" in ln and "repo MIT LICENSE 1,436B" in ln and "Wan2.1 remains Apache-2.0" in ln

    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False and comp["b2d_eval"] is False
    assert comp["carla_eval"] is False and comp["work_zone"] is False
    assert comp["code_available"] is True and comp["weights_downloaded"] is False
    assert comp["s5_relevant"] is False and comp["s7_candidate"] is False
    assert "Video world-model tokenizer/representation study on simulated ACWM-Phys" in comp["blockers"][0]
    assert "not an autonomous-driving policy/planner" in comp["blockers"][0]
    assert "Repo requires torch>=2.4/diffusers/transformers/accelerate/lpips" in comp["blockers"][1]
    assert "ACWM-Phys ~30 GB dataset and released checkpoints not downloaded" in comp["blockers"][2]
    assert "In-distribution gains only; OOD loses most advantage" in comp["blockers"][3] and "未实测" in comp["blockers"][3]
    assert "watchlist only" in comp["s7_role"].lower() and "world-model tokenizer/representation design" in comp["s7_role"]
    assert "does not change" in comp["s7_role"].lower()
    assert "AlignDrive→SparseDriveV2→HiP-AD order" in comp["s7_role"]
    assert "SafeDriveVLA fallback" in comp["s7_role"] and "S5 LEAD/CaRL teacher route" in comp["s7_role"]
    assert "watchlist only" in comp["s5_relation"].lower()
    assert d["unmeasured"] == "未实测" and any("未实测" in n for n in d["notes"])

    assert audit["arxiv"] == "2612.28335v1" and audit["paper_date"] == "2026-12-17"
    assert audit["paper_tables"] == 8 and audit["paper_figures"] == 9
    assert audit["paper_html_tables"] == 8 and audit["paper_html_figures"] == 9
    assert audit["paper_html_table_elements"] == 13 and audit["paper_html_figure_elements"] == 18
    assert audit["paper_license"] == "CC BY-SA 4.0"
    assert "No comments" in audit["paper_comments"] and "8 numbered tables (Tables 1–8)/9 figures (Figures 1–9)" in audit["paper_comments"]
    assert "no journal ref" in audit["paper_comments"]
    assert "cs.CV" in audit["paper_venue"] and "no journal ref" in audit["paper_venue"]
    assert audit["authors"] == d["authors"]
    aa = " ".join(audit["affiliations"])
    assert "Georgia Institute of Technology" in aa and "No emails printed" in aa
    assert "https://xavihart.github.io/CAT/" in audit["project_page"]
    assert audit["repo_link"] == c["repo"] and audit["repo_verified"] is True and audit["commit"] == SHA
    rs2 = audit["repo_status"]
    assert "root MIT LICENSE 1,436B" in rs2 and SHA in rs2 and "0 stars/0 forks/2 commits/1 open issue" in rs2
    assert "91 entries/91 blobs/1,847,660B" in rs2 and "87 files/595,529B" in rs2 and "4 assets PNG 1,252,131B" in rs2
    assert "MIT LICENSE 1,436B" in audit["repo_license"] and "Apache-2.0" in audit["repo_license"] and "NOASSERTION" in audit["repo_license"]
    assert audit["weights_verified"] is False and audit["weights_downloaded"] is False
    assert audit["dataset_verified"] is False and audit["dataset_downloaded"] is False
    lc = audit["local_code_check"]
    assert "72/72 Python AST OK (13,549 lines)" in lc and "8/8 YAML parsed" in lc and "3/3 shell bash -n OK" in lc
    assert "HF_REPO='ANONYMOUS/CAT' placeholder" in lc and "HF t1an/ACWM-Phys (~30 GB)" in lc
    assert "no caches" in lc and "test_cat_tokenization_contract.py passes" in lc
    assert "2612.28335v1" in abstract and "2612.28335v1" in source
    assert "未实测" in abstract and "未实测" in source and "未实测" in audit["notes"]
    assert "does not change" in abstract.lower() and "does not change" in source.lower()
    assert "CC BY-SA 4.0" in abstract and "CC BY-SA 4.0" in source
    assert "87 files/595,529B" in abstract and "87 files/595,529B" in source

    assert "https://github.com/xavihart/CAT" in commits and "MIT LICENSE 1,436B" in commits and "CC BY-SA 4.0" in commits
    assert "audited_commit: " + SHA in commits and "0 stars/0 forks ; 2 commits" in commits
    assert "91 entries / 91 blobs / 1,847,660B" in commits
    assert "curated snapshot: root 6 + code/ 87 files / 595,529B" in commits
    assert "exclusions: 4 assets PNG 1,252,131B" in commits
    assert "commits (2 total; latest first):" in commits and SHA in commits and "f172f94135f8b84d5a2e8b03931fd5f3305ea2e2" in commits
    assert "72/72 Python AST OK (13,549 lines)" in cpu and "8/8 YAML parsed" in cpu and "3/3 shell bash -n OK" in cpu
    assert "no test suite in repo" in cpu and 'HF_REPO = "ANONYMOUS/CAT" placeholder' in cpu
    assert "no __pycache__/.pyc/.pytest_cache in snapshot" in cpu

    root_files = sorted(p.name for p in REPO.iterdir() if p.is_file())
    assert root_files == ["ABSTRACT.md", "FACTS.json", "SOURCE.md", "commits.txt", "cpu_check_output.txt", "repo_audit.json"], root_files
    assert sorted(p.name for p in REPO.iterdir()) == ["ABSTRACT.md", "FACTS.json", "SOURCE.md", "code", "commits.txt", "cpu_check_output.txt", "repo_audit.json"]
    code = REPO / "code"
    code_files = [p for p in code.rglob("*") if p.is_file()]
    assert len(code_files) == 87 and sum(p.stat().st_size for p in code_files) == 595529
    assert len([p for p in code_files if p.suffix == ".py"]) == 72
    assert len([p for p in code_files if p.suffix == ".yaml"]) == 8
    assert len([p for p in code_files if p.suffix == ".sh"]) == 3
    assert not any(p.suffix.lower() in {".png", ".jpg", ".mp4", ".gif", ".pt", ".pth", ".safetensors", ".ckpt", ".bin", ".onnx", ".npz"} for p in code_files)
    assert not (code / ".git").exists()
    assert not any(REPO.rglob("__pycache__")) and not any(REPO.rglob("*.pyc")) and not any(REPO.rglob(".pytest_cache"))
    assert (code / "LICENSE").read_text().startswith("MIT License") and "Wan2.1" in (code / "LICENSE").read_text() and "Apache" in (code / "LICENSE").read_text()
    assert "torch>=2.4.0" in (code / "requirements.txt").read_text()
    assert 'HF_REPO = "ANONYMOUS/CAT"' in (code / "scripts/download_ckpts.py").read_text()
    assert "t1an/ACWM-Phys" in (code / "scripts/download_data.sh").read_text()
    assert (code / "cat/finetune_sdvae_lewm.py").exists() and (code / "cat/measure_whiten.py").exists()
    assert (code / "world_model/train.py").exists() and (code / "world_model/eval.py").exists()
    assert (code / "eval/eval_wm_tracks.py").exists() and (code / "eval/phys_metrics.py").exists()
    assert len(list((code / "world_model/configs/model").glob("*.yaml"))) == 3
    assert len(list((code / "world_model/configs/envs").glob("*.yaml"))) == 5
    assert not any((code / "tests").glob("*")) if (code / "tests").exists() else True

    print("OK: CAT paper/HTML v1 + project page + official repo audit contract check (CPU only).")
    print("  arXiv 2612.28335v1 (2026-12-17, cs.CV, 8 numbered tables/9 figures (13 <table>/18 <figure>), paper CC BY-SA 4.0; Georgia Institute of Technology; project page xavihart.github.io/CAT/); repo xavihart/CAT MIT LICENSE 1,436B + Wan2.1 Apache-2.0 notice commit " + SHA + "; tree 91 blobs/1,847,660B; snapshot root 6 + code/ 87 files/595,529B (excl 4 assets PNG 1,252,131B; 72 Python/13,549 lines; 8 YAML; 3 shell; no weights/datasets)")
    print("  study (未实测): action-conditioned latent prediction + SIGReg (lambda=0.1) + frozen-encoder decoder refit (L1+LPIPS) + channel ZCA; identical 216M ACWM-DiT-S; CAT PSNR 28.91/28.61/42.31/41.73/37.74 vs budget-matched control 28.84/28.26/41.00/41.48/37.74; seed-paired +0.08/+0.35/+1.30/+0.25/+0.01 dB; robot arm 32.77→42.31; OOD loses most advantage; stack-cube motion collapse diagnostic m(E)")
    print("  CPU-only audit: 72/72 Python AST OK; 8/8 YAML parsed; 3/3 shell bash -n OK; requirements parsed; no tests in repo; static audit flags download_ckpts.py HF_REPO='ANONYMOUS/CAT' placeholder and HF t1an/ACWM-Phys (~30 GB) not downloaded; local torch/diffusers/etc missing; NOT run training/inference/GPU/H100/GB300/CUDA/CARLA; no weights/data; watchlist only for world-model tokenizer/representation design; not policy/teacher; does not change AlignDrive→SparseDriveV2→HiP-AD order, SafeDriveVLA fallback, or S5 LEAD/CaRL teacher route; 未实测")


if __name__ == "__main__":
    main()
