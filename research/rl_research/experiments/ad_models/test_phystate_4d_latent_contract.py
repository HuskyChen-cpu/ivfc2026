#!/usr/bin/env python3
"""CPU-only PhyState paper/HTML v1 + project page + official repo audit contract check."""
from __future__ import annotations

import json
import sys
import warnings

sys.dont_write_bytecode = True
from pathlib import Path

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/phystate_4d_latent")
SHA = "320ac0fabe7d2071ba456e5cffb546c5825bfcbc"


def main() -> None:
    warnings.filterwarnings("ignore", category=SyntaxWarning)
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()
    commits = (REPO / "commits.txt").read_text()
    cpu = (REPO / "cpu_check_output.txt").read_text()

    assert d["model"].startswith("PhyState / From RGB to Physics-Grounded 4D Latent World Models")
    assert d["title"] == "PhyState: From RGB to Physics-Grounded 4D Latent World Models"
    assert d["arxiv"] == "2612.28870"
    ver = d["version"]
    assert "v1" in ver and "2026-12-17T15:03:22Z" in ver and "cs.CV" in ver and "no comments/journal ref" in ver
    assert "10 numbered tables (Tables 1–10)/17 figures (Figures 1–17)" in ver
    assert "14 <table>/27 <figure>" in ver and "CC BY 4.0" in ver and "yuqunw/PhyState" in ver
    assert "Stability AI Community License" in ver and "DINOv3" in ver and "CC BY-NC" in ver and SHA in ver
    assert "31 files/1,952,297B" in ver and "curated snapshot root 6 + code/ 30 files/217,804B" in ver
    assert "exclusions 1 demo MP4 1,734,493B" in ver and "yuqun/PhyState-Eval" in ver
    assert d["authors"] == ["Yuqun Wu", "Vikram Voleti", "Mallikarjun Byrasandra Ramalinga Reddy", "Henry Che", "Wei Cao", "Derek Hoiem", "Shenlong Wang", "Shimon Vainer", "Mark Boss"]
    aff = " ".join(d["affiliations"])
    assert "Stability AI (1)" in aff and "University of Illinois at Urbana-Champaign (2)" in aff and "No emails printed" in aff
    pp = d["project_page"]
    assert "https://phystate.github.io/" in pp and "https://github.com/yuqunw/PhyState" in pp
    assert "https://huggingface.co/yuqun/PhyState" in pp and "https://huggingface.co/datasets/yuqun/PhyState-Eval" in pp
    assert "CC BY 4.0" in d["license"]["paper"]
    assert "Stability AI Community License Agreement" in d["license"]["repo"]
    assert "$1,000,000 annual revenue" in d["license"]["repo"] and "DINOv3 License" in d["license"]["repo"]
    assert "CC BY-NC 4.0" in d["license"]["repo"] and "PointWorld-DROID NVIDIA License non-commercial" in d["license"]["repo"]
    deps = d["license"]["deps"]
    assert "phystate Python>=3.11" in deps and "torch>=2.4" in deps
    assert "dinov3 @ git+https://github.com/facebookresearch/dinov3@346f38fee679c56a6888f91c51670fae61d364e0" in deps
    assert "local torch/dinov3/trimesh/rtree/torch-fidelity/h5py missing" in deps
    assert "no GPU/H200/CUDA run" in deps and "no data/weights download" in deps
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    assert "No checkpoints in repo" in d["weights"]["available"]
    assert "https://huggingface.co/yuqun/PhyState" in d["weights"]["available"] and "tokenizer.pt" in d["weights"]["available"]
    c = d["code"]
    assert c["available"] is True and c["verified"] is True
    assert c["repo"] == "https://github.com/yuqunw/PhyState" and c["commit"] == SHA
    rs = c["release_scope"]
    assert "main commit " + SHA in rs and "1 commit" in rs and "1 star/0 forks/0 open issues" in rs
    assert "API 1,777KB" in rs and "NOASSERTION" in rs and "LICENSE.md Stability AI Community License 11,716B" in rs
    assert "31 files/1,952,297B" in rs and "22 Python/3,104 lines" in rs and "30 files/217,804B" in rs
    assert "demo/example_box_bottle.mp4 1,734,493B" in rs and "no tests in repo" in rs
    cc = c["cpu_check"]
    assert "22/22 Python AST OK (3,104 lines)" in cc and "pyproject TOML parsed" in cc
    assert "no JSON/YAML/shell/tests in repo" in cc
    assert "torch/dinov3/trimesh/rtree/torch-fidelity/h5py/scipy missing" in cc
    assert "NOT run inference/Kubric/DROID/rope MPC/H200/CUDA/CARLA" in cc
    assert "no HF weights/eval data/DROID/PointWorld-DROID download" in cc
    assert "no __pycache__/.pyc/.pytest_cache in snapshot" in cc and "test_phystate_4d_latent_contract.py passes" in cc

    pipe = d["method"]["pipeline"]
    assert "PhyState forecasts a physics-grounded 4D future from RGB instead of pixels" in pipe
    assert "DINOv3 ViT-L/16 encoder (303M params) + 4D query decoder" in pipe
    assert "709M tokenizer params" in pipe and "DINOv3, V-JEPA 2.1 (F/C), VGGT-Omega, OpenD4RT, Wan2.2 VAE" in pipe
    assert "314M factorized space-time transformer" in pipe
    assert "29.5k MOVi-F-style scenes, 24 frames@12fps 256x256, observe K=4" in pipe
    assert "DROID robot manipulation (action/gripper-motion conditioned via 2D rendered hint maps, predicts 10 frames from one frame, 1-4 cameras)" in pipe
    assert "4D tokenizer loss L_tok" in pipe and "RGB reconstruction L_RGB" in pipe
    assert "rope manipulation MPC (9 planning steps, 48 candidate gripper trajectories" in pipe

    ev = d["method"]["evaluation"]
    assert "Table 1 Kubric rollout vs video world models" in ev
    assert "Video-latent baseline APD 43.5/Dir 13.9/|a-g| 3.04/±1% 70.4/Rigidity23 45.3/Merging 2.96/FID23 90.4" in ev
    assert "PhyState (Ours) 47.2/13.0/2.56/72.2/58.4/1.64/69.2" in ev
    assert "Cosmos-Edge (pretrained) 53.7/9.1/1.95/81.0/58.2/2.19/58.1" in ev
    assert "frozen DINOv3 tokenizer APD57.3 -> rollout APD39.8" in ev
    assert "finetuned DINOv3 tokenizer APD66.0/Rigidity61.0 -> rollout APD47.2/Rigidity58.4/Merging1.64/FID69.2" in ev
    assert "good perception does not imply good forecasting" in ev
    assert "L_tok 66.0->47.2; L_tok+L_RGB 66.0->47.3 but reconstruction FID 37.5, rollout FID 74.4 (worse)" in ev
    assert "L_tok+L_cons lambda=.005 66.3->48.0" in ev
    assert "PointWorld-S 353M 1.63/1.46/1.99; PointWorld-L 1.29B 1.30/1.21/1.71" in ev
    assert "PhyState (RGB 465M+709M) 1.30/0.88/1.91" in ev
    assert "matches PointWorld-L on All 1.30; better static 0.88 vs 1.21; moving 1.91 vs PointWorld-L 1.71 worse" in ev
    assert "DINOv3 ft tokenizer 0.87/0.70/1.42 -> rollout 1.30/0.88/1.91" in ev
    assert "DINOv3 world model reaches higher success rate than video baseline at every Chamfer threshold" in ev
    en = d["method"]["evaluation_note"]
    assert "Physics-grounded 4D latent world-model evaluation" in en
    assert "not an autonomous-driving policy/planner, CARLA/fixed-rig 6V+5-radar/S5/LEAD model or teacher" in en
    assert "未实测" in en

    mr = d["metrics_results"]
    assert "Kubric MOVi-F-style 31k scenes" in mr["dataset"] and "yuqun/PhyState-Eval" in mr["dataset"]
    assert "PhyState Kubric rollout APD47.2/Dir13.0/|a-g|2.56/±1%72.2/Rigidity58.4/Merging1.64/FID69.2" in mr["results"]
    assert "PointWorld-DROID 3D point flow error 1.30/0.88/1.91 cm" in mr["results"]
    lim = mr["limitations"]
    assert "synthetic rigid-object Kubric scenes only" in lim and "motion metrics stop at first object collision" in lim
    assert "velocity/collision predictions not enabled in robotics due to data scarcity" in lim
    assert "Stability AI Community License" in lim and "<$1M revenue threshold" in lim
    assert "CC BY-NC 4.0 rgb_decoder" in lim and "PointWorld-DROID non-commercial" in lim
    assert "local torch/dinov3/trimesh etc missing" in lim and "未实测" in lim

    ca = d["code_audit"]
    assert "Official repo https://github.com/yuqunw/PhyState verified main commit " + SHA in ca["repo_check"]
    assert "1,777KB" in ca["repo_check"] and "NOASSERTION" in ca["repo_check"]
    assert "31 files/1,952,297B" in ca["repo_check"] and "30 files/217,804B" in ca["repo_check"]
    contents = ca["contents"]
    assert "30 files/217,804B" in contents and "22 Python/3,104 lines" in contents and "5 MD" in contents
    assert "LICENSE.md 11,716B" in contents and "THIRD_PARTY_NOTICES.md 14,299B" in contents
    assert "exclusions only demo/example_box_bottle.mp4 1,734,493B" in contents and "no tests in repo" in contents
    tr = ca["tests_runtime"]
    assert "22/22 Python AST OK (3,104 lines)" in tr and "pyproject TOML parsed" in tr
    assert "no JSON/YAML/shell/tests" in tr and "local numpy/PIL present, torch/dinov3/trimesh/rtree/torch-fidelity/h5py/scipy missing" in tr
    assert "NOT run inference/Kubric/DROID/rope MPC/H200/CUDA/CARLA" in tr
    assert "no __pycache__/.pyc/.pytest_cache in snapshot" in tr and "test_phystate_4d_latent_contract.py passes" in tr
    ln = ca["license_note"]
    assert "Paper CC BY 4.0" in ln and "Stability AI Community License Agreement" in ln and "API NOASSERTION" in ln
    assert "tokenizer.pt DINOv3 License" in ln and "rgb_decoder.pt CC BY-NC 4.0" in ln and "PointWorld-DROID NVIDIA License" in ln

    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False and comp["b2d_eval"] is False
    assert comp["carla_eval"] is False and comp["work_zone"] is False
    assert comp["code_available"] is True and comp["weights_downloaded"] is False
    assert comp["s5_relevant"] is False and comp["s7_candidate"] is False
    assert "Physics-grounded 4D latent world model for RGB->3D tracks/velocities/collisions" in comp["blockers"][0]
    assert "not an autonomous-driving policy/planner" in comp["blockers"][0]
    assert "Repo requires Python>=3.11, torch>=2.4, DINOv3 git dependency" in comp["blockers"][1]
    assert "Restrictive layered licenses" in comp["blockers"][2] and "Stability AI Community License" in comp["blockers"][2]
    assert "Only synthetic rigid-object Kubric consistency" in comp["blockers"][3] and "未实测" in comp["blockers"][3]
    assert "watchlist only" in comp["s7_role"].lower() and "physics-grounded 4D latent world modeling" in comp["s7_role"]
    assert "does not change" in comp["s7_role"].lower()
    assert "AlignDrive→SparseDriveV2→HiP-AD order" in comp["s7_role"]
    assert "SafeDriveVLA fallback" in comp["s7_role"] and "S5 LEAD/CaRL teacher route" in comp["s7_role"]
    assert "watchlist only" in comp["s5_relation"].lower()
    assert d["unmeasured"] == "未实测" and any("未实测" in n for n in d["notes"])

    assert audit["arxiv"] == "2612.28870v1" and audit["paper_date"] == "2026-12-17"
    assert audit["paper_tables"] == 10 and audit["paper_figures"] == 17
    assert audit["paper_html_tables"] == 10 and audit["paper_html_figures"] == 17
    assert audit["paper_html_table_elements"] == 14 and audit["paper_html_figure_elements"] == 27
    assert audit["paper_license"] == "CC BY 4.0"
    assert "No comments" in audit["paper_comments"] and "10 numbered tables" in audit["paper_comments"]
    assert "no journal ref" in audit["paper_comments"]
    assert "cs.CV" in audit["paper_venue"] and "no journal ref" in audit["paper_venue"]
    assert audit["authors"] == d["authors"]
    aa = " ".join(audit["affiliations"])
    assert "Stability AI" in aa and "University of Illinois at Urbana-Champaign" in aa and "No emails printed" in aa
    assert "https://phystate.github.io/" in audit["project_page"]
    assert audit["repo_link"] == c["repo"] and audit["repo_verified"] is True and audit["commit"] == SHA
    rs2 = audit["repo_status"]
    assert "1,777KB" in rs2 and SHA in rs2 and "1 star/0 forks/1 commit/0 open issues" in rs2
    assert "31 files/1,952,297B" in rs2 and "30 files/217,804B" in rs2 and "demo/example_box_bottle.mp4 1,734,493B" in rs2
    assert "Stability AI Community License" in audit["repo_license"] and "CC BY-NC 4.0" in audit["repo_license"]
    assert audit["weights_verified"] is False and audit["weights_downloaded"] is False
    assert audit["dataset_verified"] is False and audit["dataset_downloaded"] is False
    lc = audit["local_code_check"]
    assert "22/22 Python AST OK (3,104 lines)" in lc and "no JSON/YAML/shell/tests" in lc
    assert "local numpy/PIL present, torch/dinov3/trimesh/rtree/torch-fidelity/h5py/scipy missing" in lc
    assert "no caches" in lc and "test_phystate_4d_latent_contract.py passes" in lc
    assert "2612.28870v1" in abstract and "2612.28870v1" in source
    assert "未实测" in abstract and "未实测" in source and "未实测" in audit["notes"]
    assert "does not change" in abstract.lower() and "does not change" in source.lower()
    assert "30 files/217,804B" in abstract and "30 files/217,804B" in source

    assert "https://github.com/yuqunw/PhyState" in commits and "Stability AI Community License" in commits
    assert "audited_commit: " + SHA in commits and "1 star/0 forks ; 1 commit" in commits
    assert "31 files / 1,952,297B" in commits and "curated snapshot: root 6 + code/ 30 files / 217,804B" in commits
    assert "exclusions: demo/example_box_bottle.mp4 1,734,493B" in commits
    assert "commits (1 total; latest first):" in commits and SHA in commits and "PhyState: inference code and model checkpoints" in commits
    assert "22/22 Python AST OK (3,104 lines)" in cpu and "pyproject TOML parsed" in cpu
    assert "no JSON/YAML/shell/tests" in cpu and "no __pycache__/.pyc/.pytest_cache in snapshot" in cpu

    root_files = sorted(p.name for p in REPO.iterdir() if p.is_file())
    assert root_files == ["ABSTRACT.md", "FACTS.json", "SOURCE.md", "commits.txt", "cpu_check_output.txt", "repo_audit.json"], root_files
    assert sorted(p.name for p in REPO.iterdir()) == ["ABSTRACT.md", "FACTS.json", "SOURCE.md", "code", "commits.txt", "cpu_check_output.txt", "repo_audit.json"]
    code = REPO / "code"
    code_files = [p for p in code.rglob("*") if p.is_file()]
    assert len(code_files) == 30 and sum(p.stat().st_size for p in code_files) == 217804
    assert len([p for p in code_files if p.suffix == ".py"]) == 22
    assert not any(p.suffix.lower() in {".mp4", ".png", ".jpg", ".jpeg", ".gif", ".webp", ".pt", ".pth", ".safetensors", ".ckpt", ".bin", ".onnx"} for p in code_files)
    assert not (code / ".git").exists()
    assert not any(REPO.rglob("__pycache__")) and not any(REPO.rglob("*.pyc")) and not any(REPO.rglob(".pytest_cache"))
    lic = (code / "LICENSE.md").read_text()
    assert lic.startswith("STABILITY AI COMMUNITY LICENSE AGREEMENT") and "$1,000,000" in lic
    assert "DINOv3" in (code / "THIRD_PARTY_NOTICES.md").read_text()
    assert "Open-D4RT" in (code / "THIRD_PARTY_NOTICES.md").read_text()
    assert "stable" not in (code / "pyproject.toml").read_text()
    assert "torch>=2.4" in (code / "pyproject.toml").read_text() and "346f38fee679c56a6888f91c51670fae61d364e0" in (code / "pyproject.toml").read_text()
    for f in ["phystate/__init__.py", "phystate/tokenizer.py", "phystate/dynamics.py", "phystate/pipeline.py", "phystate/rgb_decoder.py", "phystate/robot_hint.py", "phystate/sampling.py", "phystate/viewer.py", "phystate/camera.py"]:
        assert (code / f).exists(), f
    assert (code / "demo/run_video.py").exists() and (code / "kubric/eval/infer.py").exists()
    assert (code / "kubric/eval/score.py").exists() and (code / "droid/eval.py").exists() and (code / "droid/prepare.py").exists()
    assert len((code / "kubric/eval/scenes.txt").read_text().splitlines()) > 0
    assert not (code / "tests").exists()

    print("OK: PhyState paper/HTML v1 + project page + official repo audit contract check (CPU only).")
    print("  arXiv 2612.28870v1 (2026-12-17, cs.CV, 10 numbered tables/17 figures (14 <table>/27 <figure>), paper CC BY 4.0; Stability AI/UIUC; project page phystate.github.io/); repo yuqunw/PhyState Stability AI Community License LICENSE.md 11,716B + DINOv3/CC BY-NC/Apache-2.0 notices commit " + SHA + "; tree 31 files/1,952,297B; snapshot root 6 + code/ 30 files/217,804B (excl demo mp4 1,734,493B; 22 Python/3,104 lines; no weights/datasets)")
    print("  study (未实测): physics-grounded 4D latent world model; DINOv3 ViT-L/16 + 4D query decoder tokenizer (303M+709M); 314M factorized space-time dynamics; predicts 3D point tracks/velocities/collisions; 4D supervision L_tok vs RGB reconstruction; Kubric rollout APD47.2/Rigidity58.4/FID69.2 vs video-latent 43.5/45.3/90.4; PointWorld-DROID 1.30/0.88/1.91 cm vs video-latent 1.65/0.94/2.31; rope MPC DINOv3 WM higher success at every threshold")
    print("  CPU-only audit: 22/22 Python AST OK; pyproject TOML parsed (dinov3 git pin 346f38fe...); no JSON/YAML/shell/tests; local numpy/PIL present, torch/dinov3/trimesh/rtree/torch-fidelity/h5py/scipy missing; NOT run inference/Kubric/DROID/rope MPC/H200/CUDA/CARLA; HF yuqun/PhyState + PhyState-Eval/DROID/PointWorld-DROID not downloaded/unverified; licenses Stability AI Community License (<$1M/Enterprise/AUP/revocable) + DINOv3 + CC BY-NC 4.0 rgb_decoder + PointWorld-DROID non-commercial; no CARLA/AD/fixed-rig6V/S5/LEAD; watchlist only for physics-grounded 4D latent world modeling; not policy/teacher; does not change AlignDrive→SparseDriveV2→HiP-AD order, SafeDriveVLA fallback, or S5 LEAD/CaRL teacher route; 未实测")


if __name__ == "__main__":
    main()
