#!/usr/bin/env python3
"""CPU-only SwiftWAM paper/HTML v1 + project page + official repo audit contract check."""
from __future__ import annotations

import json
import sys
import warnings

sys.dont_write_bytecode = True
from pathlib import Path

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/swiftwam")
SHA = "290380e70a74072f8ff342f30addea7c7047852e"


def main() -> None:
    warnings.filterwarnings("ignore", category=SyntaxWarning)
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()
    commits = (REPO / "commits.txt").read_text()
    cpu = (REPO / "cpu_check_output.txt").read_text()

    assert d["model"].startswith("SwiftWAM / Rolling Multi-Horizon Latent World-Action Models")
    assert d["title"] == "SwiftWAM: Rolling Multi-Horizon Latent World-Action Models from Scratch for Real-Time Manipulation"
    assert d["arxiv"] == "2612.29342"
    ver = d["version"]
    assert "v1" in ver and "2026-12-17T18:34:37Z" in ver and "cs.RO primary + cs.AI" in ver
    assert "23 pages, 8 figures, 10 tables" in ver and "dagroup-pku.github.io/SwiftWAM/" in ver
    assert "DAGroup-PKU/SwiftWAM" in ver and "no journal ref" in ver
    assert "10 numbered tables (Tables 1–10" in ver and "8 figures (Figures 1–8" in ver
    assert "11 .ltx_tabular blocks, 5 <table> tags" in ver and "18 <figure> tags" in ver
    assert "arXiv nonexclusive-distrib 1.0" in ver and "MIT LICENSE 1,073B" in ver and SHA in ver
    assert "tree 64 entries/54 blobs/33,537,669B" in ver and "curated snapshot root 6 + code/ 42 files/690,691B" in ver
    assert "exclusions 12 media assets 32,846,978B" in ver and "Laplx/SwiftWAM" in ver
    assert d["authors"] == ["Hao Chen", "Guodong Lv", "Kewei Zhang", "Wenbo Huang", "Yintianrun Zhang", "Daquan Zhou"]
    aff = " ".join(d["affiliations"])
    assert "Peking University" in aff and "Daquan Zhou† corresponding author" in aff and "no emails printed" in aff
    pp = d["project_page"]
    assert "https://dagroup-pku.github.io/SwiftWAM/" in pp and "https://github.com/DAGroup-PKU/SwiftWAM" in pp
    assert "https://huggingface.co/Laplx/SwiftWAM" in pp and "0.63B" in pp and "15 Hz" in pp and "13.3ms" in pp
    assert "arXiv nonexclusive-distrib 1.0" in d["license"]["paper"]
    assert "MIT LICENSE 1,073B Copyright (c) 2026 SwiftWAM Authors" in d["license"]["repo"]
    assert "RoboTwin 2.0 MIT code @ ea8b21121ebb3cd201ff5b3fe361944ac94eda3f" in d["license"]["repo"]
    assert "DINOv3 License" in d["license"]["repo"] and "Flan-T5-Large Apache-2.0" in d["license"]["repo"]
    deps = d["license"]["deps"]
    assert "Python>=3.10" in deps and "torch>=2.6" in deps and "transformers>=4.57" in deps and "opencv-python" in deps
    assert "local torch/transformers/h5py missing" in deps and "no GPU/RTX4090/B20Z/CUDA/simulators/CARLA run" in deps
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    assert "No weights/checkpoints in repo" in d["weights"]["available"]
    assert "https://huggingface.co/Laplx/SwiftWAM" in d["weights"]["available"]
    c = d["code"]
    assert c["available"] is True and c["verified"] is True
    assert c["repo"] == "https://github.com/DAGroup-PKU/SwiftWAM" and c["commit"] == SHA
    rs = c["release_scope"]
    assert "main commit " + SHA in rs and "1 commit" in rs and "1 star/0 forks/0 open issues" in rs
    assert "64 entries/54 blobs/33,537,669B" in rs and "15 Python/4,077 lines" in rs and "12 shell" in rs
    assert "1 JSON/327,479B" in rs and "42 files/690,691B" in rs and "12 media assets 32,846,978B" in rs
    assert "THIRD_PARTY" in rs and "no tests in repo" in rs and "no model weights/checkpoints/datasets" in rs
    cc = c["cpu_check"]
    assert "15/15 Python AST OK (4,077 lines)" in cc and "1/1 JSON parsed" in cc
    assert "pyproject TOML parsed" in cc and "12/12 shell bash -n OK" in cc and "no YAML/tests in repo" in cc
    assert "torch/transformers/h5py/scipy/trimesh/imageio missing" in cc
    assert "NOT run training/inference/real-robot/simulators/B20Z/RTX4090/CUDA/CARLA" in cc
    assert "no HF/weights/data download" in cc and "no __pycache__/.pyc/.pytest_cache in snapshot" in cc
    assert "test_swiftwam_contract.py passes" in cc

    pipe = d["method"]["pipeline"]
    assert "SwiftWAM is a minimal latent world-action model trained from scratch on frozen compact visual features" in pipe
    assert "frozen DINOv2-S/DINOv3-S" in pipe and "frozen Flan-T5-Large instruction embeddings" in pipe
    assert "RoboTwin: 13 slots {t+1..t+8, t+16, t+24, t+32, t+48, t+64}" in pipe
    assert "LIBERO: 11 slots {1..8,16,24,32}" in pipe
    assert "single rolling denoising step per decision (1-NFE" in pipe
    assert "Language-blind wrist Flow-IDM" in pipe and "never sees language" in pipe
    assert "RoboTwin 768 dim x 6 depth (127M, x3 IDMs)" in pipe and "LIBERO 512 dim x 4 depth (39.5M, x3)" in pipe
    assert "SwiftWAM-Async decodes actions from the previous decision's cached plan" in pipe
    assert "RoboTwin stage1 main+language 13 slots 80k steps, stage2 +both wrists +t+0 canonicalization 60k steps, IDM 32k steps/seed" in pipe
    assert "LIBERO stage1 main+language 11 slots 160k steps, stage2 +wrist +motion-weighted loss 20k steps, IDM 48k/seed" in pipe

    ev = d["method"]["evaluation"]
    assert "RoboTwin 2.0 official C2R (50 tasks x 100 episodes for Easy and Hard)" in ev
    assert "Clean Easy/Hard/Avg 83.92/11.96/47.94 (Async 84.48/12.56/48.52)" in ev
    assert "+2D aug 85.82/36.08/60.95 (Async 84.40/35.38/59.89)" in ev
    assert "+3D re-rendering 85.36/72.10/78.73 (Async 84.22/72.58/78.40)" in ev
    assert "π0.5<3D> 68.98/58.68/63.83" in ev and "GAWM-X<3D> 81.80/65.42/73.61" in ev
    assert "parameter-aligned 0.61B SwiftWAM 83.20/70.70/76.95" in ev
    assert "Std/Plus SwiftWAM 94.6/52.3, +2D 96.5/67.4, +Synth 96.2/81.1 (Async 95.5/80.4)" in ev
    assert "75.2/36.5/29.7/94.0/95.5/94.6/31.5" in ev and "82.9/68.3/62.4/97.4/95.0/97.0/71.3" in ev
    assert "SwiftWAM-Hist DINOv3-S All14 51.4%" in ev and "DINOv2-S 44.0%" in ev
    assert "DINOv2-S vs DINOv3-S RoboTwin official Avg/Hard 74.8/65.4 -> 78.7/72.1 (+3.9/+6.7)" in ev
    assert "3-seed IDM ensemble vs 1-IDM 74.3 -> 78.1 (+3.7)" in ev
    assert "feature canonicalization LIBERO Plus 2D 63.1->67.4 (+4.3), Synth 72.6->81.1 (+8.5)" in ev
    assert "RoboTwin B20Z 1.23B (864M) sync decision 50.7/per-step 25.4, Async 37.5/36.7 decision, 25.7/25.3 per-step" in ev
    assert "0.63B (610M) 1-IDM compile+Graph FP8 2-step 15Hz 13.3ms/17.0" in ev
    assert "TensorRT FP8+dedup 1-step 30Hz 7.5ms/24.0" in ev
    assert "69 controlled trials" in ev and "Conveyor Block Stacking (45 demos, ~48s) 60.0% (9/15)" in ev
    assert "Serve Cards and Seeds (500 demos, ~31s) 93.3% (14/15) static hand/62.5% (20/32) dynamic hand shifts" in ev
    assert "Bimanual Tabletop Cleanup (261 demos, ~47s) 85.7% (6/7)" in ev
    assert "action reversal 10.8%/3.9% -> 4.7%/0.6%" in ev
    en = d["method"]["evaluation_note"]
    assert "Robot manipulation world-action-model evaluation" in en
    assert "not an autonomous-driving policy/planner, CARLA/fixed-rig 6V+5-radar/S5/LEAD model or teacher" in en
    assert "未实测" in en

    mr = d["metrics_results"]
    assert "RoboTwin 2.0 C2R 50 tasks x 100 episodes Easy/Hard" in mr["dataset"]
    assert "all numbers 未实测" in mr["dataset"]
    assert "RoboTwin 2.0 Clean/2D/3D avg 47.94/60.95/78.73" in mr["results"]
    assert "MIKASA memory All14 51.4%" in mr["results"]
    assert "0.63B Async 15-30Hz, 13.3/7.5ms decision on 1x RTX 4090" in mr["results"]
    lim = mr["limitations"]
    assert "No dedicated Limitations section found" in lim and "not general real-world manipulation or AD/CARLA" in lim
    assert "~31k synthetic demo generator external" in lim and "HF Laplx/SwiftWAM checkpoints not downloaded/unverified" in lim
    assert "local torch/transformers/h5py missing" in lim and "no GPU/RTX4090/B20Z/CUDA/simulators/CARLA run" in lim
    assert "π0.5 multi-suite 82.9/68.3/62.4 vs SwiftWAM 75.2/36.5/29.7" in lim and "未实测" in lim

    ca = d["code_audit"]
    assert "Official repo https://github.com/DAGroup-PKU/SwiftWAM verified MIT LICENSE 1,073B" in ca["repo_check"]
    assert SHA in ca["repo_check"] and "64 entries/54 blobs/33,537,669B" in ca["repo_check"]
    assert "42 files/690,691B" in ca["repo_check"] and "12 media assets 32,846,978B" in ca["repo_check"]
    contents = ca["contents"]
    assert "42 files/690,691B" in contents and "15 Python/4,077 lines" in contents and "12 shell" in contents
    assert "exclusions 6 MP4+3 PNG+3 JPG 32,846,978B" in contents and "no tests in repo" in contents
    tr = ca["tests_runtime"]
    assert "15/15 Python AST OK (4,077 lines)" in tr and "1/1 JSON parsed" in tr
    assert "12/12 shell bash -n OK" in tr and "no YAML/tests in repo" in tr
    assert "NOT run training/inference/real-robot/RoboTwin/LIBERO/SAPIEN/CuRobo/B20Z/RTX4090/CUDA/CARLA" in tr
    assert "no HF/weights/data download" in tr and "no __pycache__/.pyc/.pytest_cache in snapshot" in tr
    ln = ca["license_note"]
    assert "Paper arXiv nonexclusive-distrib 1.0" in ln and "repo MIT LICENSE 1,073B" in ln
    assert "RoboTwin 2.0 MIT revision ea8b211" in ln and "DINOv3 gated License" in ln

    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False and comp["b2d_eval"] is False
    assert comp["carla_eval"] is False and comp["work_zone"] is False
    assert comp["code_available"] is True and comp["weights_downloaded"] is False
    assert comp["s5_relevant"] is False and comp["s7_candidate"] is False
    assert "From-scratch robot manipulation world-action model" in comp["blockers"][0]
    assert "not an autonomous-driving policy/planner" in comp["blockers"][0]
    assert "Repo requires torch>=2.6/transformers>=4.57/h5py/opencv" in comp["blockers"][1]
    assert "HF Laplx/SwiftWAM checkpoints, feature roots, ~31k synthetic demo generator" in comp["blockers"][2]
    assert "Only manipulation tasks/69 real trials" in comp["blockers"][3] and "未实测" in comp["blockers"][3]
    assert "watchlist only" in comp["s7_role"].lower() and "efficient world-action model architecture/deployment" in comp["s7_role"]
    assert "does not change" in comp["s7_role"].lower()
    assert "AlignDrive→SparseDriveV2→HiP-AD order" in comp["s7_role"]
    assert "SafeDriveVLA fallback" in comp["s7_role"] and "S5 LEAD/CaRL teacher route" in comp["s7_role"]
    assert "watchlist only" in comp["s5_relation"].lower()
    assert d["unmeasured"] == "未实测" and any("未实测" in n for n in d["notes"])

    assert audit["arxiv"] == "2612.29342v1" and audit["paper_date"] == "2026-12-17"
    assert audit["paper_tables"] == 10 and audit["paper_figures"] == 8
    assert audit["paper_html_tables"] == 10 and audit["paper_html_figures"] == 8
    assert audit["paper_html_table_elements"] == 5 and audit["paper_html_ltx_tabular"] == 11
    assert audit["paper_html_figure_elements"] == 18
    assert audit["paper_license"] == "arXiv nonexclusive-distrib 1.0"
    assert "23 pages, 8 figures, 10 tables" in audit["paper_comments"] and "no journal ref" in audit["paper_comments"]
    assert "cs.RO primary + cs.AI" in audit["paper_venue"] and "no journal ref" in audit["paper_venue"]
    assert audit["authors"] == d["authors"]
    aa = " ".join(audit["affiliations"])
    assert "Peking University" in aa and "Daquan Zhou† corresponding author" in aa
    assert "https://dagroup-pku.github.io/SwiftWAM/" in audit["project_page"]
    assert audit["repo_link"] == c["repo"] and audit["repo_verified"] is True and audit["commit"] == SHA
    rs2 = audit["repo_status"]
    assert "MIT LICENSE 1,073B" in rs2 and SHA in rs2 and "1 star/0 forks/1 commit/0 open issues" in rs2
    assert "64 entries/54 blobs/33,537,669B" in rs2 and "42 files/690,691B" in rs2 and "12 media assets 32,846,978B" in rs2
    assert "MIT LICENSE 1,073B" in audit["repo_license"] and "DINOv3" in audit["repo_license"]
    assert audit["weights_verified"] is False and audit["weights_downloaded"] is False
    assert audit["dataset_verified"] is False and audit["dataset_downloaded"] is False
    lc = audit["local_code_check"]
    assert "15/15 Python AST OK (4,077 lines)" in lc and "12/12 shell bash -n OK" in lc
    assert "local numpy/cv2 present, torch/transformers/h5py/scipy/trimesh/imageio missing" in lc
    assert "no caches" in lc and "test_swiftwam_contract.py passes" in lc
    assert "2612.29342v1" in abstract and "2612.29342v1" in source
    assert "未实测" in abstract and "未实测" in source and "未实测" in audit["notes"]
    assert "does not change" in abstract.lower() and "does not change" in source.lower()
    assert "42 files/690,691B" in abstract and "42 files/690,691B" in source

    assert "https://github.com/DAGroup-PKU/SwiftWAM" in commits and "MIT LICENSE 1,073B" in commits
    assert "audited_commit: " + SHA in commits and "1 star/0 forks ; 1 commit" in commits
    assert "64 entries / 54 blobs / 33,537,669B" in commits
    assert "curated snapshot: root 6 + code/ 42 files / 690,691B" in commits
    assert "exclusions: 12 media assets 32,846,978B" in commits
    assert "commits (1 total; latest first):" in commits and SHA in commits and "Initial release of SwiftWAM" in commits
    assert "15/15 Python AST OK (4,077 lines)" in cpu and "1/1 JSON parsed" in cpu and "12/12 shell bash -n OK" in cpu
    assert "no YAML/tests in repo" in cpu and "no __pycache__/.pyc/.pytest_cache in snapshot" in cpu

    root_files = sorted(p.name for p in REPO.iterdir() if p.is_file())
    assert root_files == ["ABSTRACT.md", "FACTS.json", "SOURCE.md", "commits.txt", "cpu_check_output.txt", "repo_audit.json"], root_files
    assert sorted(p.name for p in REPO.iterdir()) == ["ABSTRACT.md", "FACTS.json", "SOURCE.md", "code", "commits.txt", "cpu_check_output.txt", "repo_audit.json"]
    code = REPO / "code"
    code_files = [p for p in code.rglob("*") if p.is_file()]
    assert len(code_files) == 42 and sum(p.stat().st_size for p in code_files) == 690691
    assert len([p for p in code_files if p.suffix == ".py"]) == 15
    assert len([p for p in code_files if p.suffix == ".sh"]) == 12
    assert len([p for p in code_files if p.suffix == ".json"]) == 1
    assert not any(p.suffix.lower() in {".mp4", ".png", ".jpg", ".jpeg", ".gif", ".webp", ".pt", ".pth", ".safetensors", ".ckpt", ".bin", ".onnx"} for p in code_files)
    assert not (code / ".git").exists()
    assert not any(REPO.rglob("__pycache__")) and not any(REPO.rglob("*.pyc")) and not any(REPO.rglob(".pytest_cache"))
    assert (code / "LICENSE").read_text().startswith("MIT License") and "SwiftWAM Authors" in (code / "LICENSE").read_text()
    assert "torch>=2.6" in (code / "pyproject.toml").read_text()
    c2 = (code / "THIRD_PARTY.md").read_text()
    assert "RoboTwin 2.0" in c2 and "LIBERO" in c2 and "DINOv3" in c2 and "Flan-T5" in c2
    for f in ["swiftwam/model.py", "swiftwam/fm.py", "swiftwam/train.py", "swiftwam/idm.py", "swiftwam/policy.py", "swiftwam/data.py", "swiftwam/encode.py", "swiftwam/render_robotwin.py", "swiftwam/render_libero.py"]:
        assert (code / f).exists(), f
    assert len(list((code / "configs").rglob("*.sh"))) == 9
    assert len(list((code / "scripts").glob("*.sh"))) == 3
    assert (code / "swiftwam/datagen/lists/libero_para_aug_llm_all.json").exists()
    assert not (code / "tests").exists()
    assert not any((code / "docs/assets").rglob("*.mp4")) and not any((code / "docs/assets").rglob("*.png"))

    print("OK: SwiftWAM paper/HTML v1 + project page + official repo audit contract check (CPU only).")
    print("  arXiv 2612.29342v1 (2026-12-17, cs.RO+cs.AI, 23 pages/8 figures/10 tables, HTML 10 numbered tables/8 figures (11 .ltx_tabular, 5 <table>, 18 <figure>), paper arXiv nonexclusive-distrib 1.0; Peking University; project page dagroup-pku.github.io/SwiftWAM/); repo DAGroup-PKU/SwiftWAM MIT LICENSE 1,073B commit " + SHA + "; tree 64 entries/54 blobs/33,537,669B; snapshot root 6 + code/ 42 files/690,691B (excl 12 media 32,846,978B; 15 Python/4,077 lines; 1 JSON; 12 shell; no weights/datasets)")
    print("  study (未实测): from-scratch minimal latent flow-matching WAM on frozen DINOv2/v3-S + Flan-T5; dense near+sparse far slots, 1-NFE rolling; language-blind wrist Flow-IDM; feature canonicalization/full-episode memory; SwiftWAM-Async; RoboTwin 2.0 Clean/2D/3D avg 47.94/60.95/78.73; LIBERO 96.2/81.1; MIKASA memory All14 51.4% vs π0.5 30.3%; 0.63B Async 15-30Hz, 13.3/7.5ms on 1x RTX 4090; real COBOT MAGIC 60.0-93.3% over 69 trials")
    print("  CPU-only audit: 15/15 Python AST OK; 1/1 JSON; 12/12 shell bash -n; pyproject parsed; no tests; local torch/transformers/h5py missing; NOT run training/inference/real-robot/simulators/B20Z/RTX4090/CUDA/CARLA; HF Laplx/SwiftWAM checkpoints/data not downloaded/unverified; DINOv3 License gated; no CARLA/AD/fixed-rig6V/S5/LEAD; watchlist only for efficient WAM architecture/real-time deployment; not policy/teacher; does not change AlignDrive→SparseDriveV2→HiP-AD order, SafeDriveVLA fallback, or S5 LEAD/CaRL teacher route; 未实测")


if __name__ == "__main__":
    main()
