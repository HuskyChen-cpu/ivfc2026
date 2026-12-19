#!/usr/bin/env python3
"""CPU-only CrossViewReasoner paper/HTML v1 + official repo audit contract check."""
from __future__ import annotations

import json
import sys
import warnings

sys.dont_write_bytecode = True
from pathlib import Path

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/crossview_reasoner")
SHA = "446eb02f421dca7b3404e4d0f9298f8751872199"


def main() -> None:
    warnings.filterwarnings("ignore", category=SyntaxWarning)
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()
    commits = (REPO / "commits.txt").read_text()
    cpu = (REPO / "cpu_check_output.txt").read_text()

    assert d["model"].startswith("CrossViewReasoner / Spatial Reasoning for Active Perception")
    assert d["title"] == "CrossViewReasoner: Spatial Reasoning for Active Perception"
    assert d["arxiv"] == "2612.28172"
    ver = d["version"]
    assert "v1" in ver and "2026-12-17T08:28:32Z" in ver and "cs.CV" in ver
    assert "12 pages, 6 figures" in ver and "https://github.com/ZhongyaoTuo/CrossViewReasoner" in ver
    assert "no journal ref" in ver and "4 numbered tables (Tables 1–4)/6 figures (Figures 1–6)" in ver
    assert "arXiv nonexclusive-distrib 1.0" in ver and "MIT LICENSE 1,091B" in ver and SHA in ver
    assert "tree 33 entries/26 blobs/1,592,942B" in ver and "curated snapshot root 6 + code/ 25 files/74,409B" in ver
    assert "exclusions assets/overview.png 1,518,533B" in ver and "no dataset/model checkpoints included" in ver
    assert d["authors"] == ["Zhongyao Tuo", "Ruiqi Yao", "Xuming He", "Yujiao Shi"]
    aff = " ".join(d["affiliations"])
    assert "ShanghaiTech University" in aff and "Yujiao Shi corresponding author" in aff and "no emails printed" in aff
    assert "https://github.com/ZhongyaoTuo/CrossViewReasoner" in d["project_page"]
    assert "arXiv nonexclusive-distrib 1.0" in d["license"]["paper"]
    assert "MIT LICENSE 1,091B Copyright (c) 2026 UE5 Multiview Capture contributors" in d["license"]["repo"]
    assert "THIRD_PARTY.md" in d["license"]["repo"] and "HERCULES" in d["license"]["repo"]
    assert "Coming soon" in d["license"]["repo"]
    deps = d["license"]["deps"]
    assert "Python>=3.10" in deps and "numpy>=1.23,<2" in deps and "Pillow>=9" in deps
    assert "UE 5.2.1 + HERCULES/hercules_cosysairsim" in deps and "numpy 2.4.6" in deps
    assert "no live simulator/CARLA run" in deps
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    assert "No model weights/checkpoints/dataset in repo" in d["weights"]["available"]
    assert "Coming soon" in d["weights"]["available"] and "v0.1.0/v0.1.1/v0.1.2" in d["weights"]["available"]
    c = d["code"]
    assert c["available"] is True and c["verified"] is True
    assert c["repo"] == "https://github.com/ZhongyaoTuo/CrossViewReasoner" and c["commit"] == SHA
    rs = c["release_scope"]
    assert "main commit " + SHA in rs and "12 commits" in rs and "0 stars/0 forks/0 open issues" in rs
    assert "33 entries/26 blobs/1,592,942B" in rs and "10 Python/868 lines" in rs and "3 JSON" in rs and "7 MD" in rs
    assert "25 files/74,409B" in rs and "assets/overview.png 1,518,533B" in rs and "no model weights/dataset/simulator assets" in rs
    cc = c["cpu_check"]
    assert "10/10 Python AST OK (868 lines)" in cc and "3/3 JSON parsed" in cc and "pyproject TOML parsed" in cc
    assert "offline unittest 11/11 passed in 0.091s" in cc and "CLI fixture generated 3-view analytic fixture" in cc
    assert "no UE5/HERCULES/live simulator/CARLA" in cc and "no dataset/weights/ZIP downloads" in cc
    assert "no __pycache__/.pyc/.pytest_cache" in cc and "test_crossview_reasoner_contract.py passes" in cc

    pipe = d["method"]["pipeline"]
    assert "CrossViewReasoner learns 3D-grounded cross-view spatial reasoning from CrossView3D" in pipe
    assert "City Sample/Rural Australia/Electric Dreams" in pipe and "ray-mesh intersections" in pipe
    assert "L1 local visual structures, L2 cross-view physical entity associations, L3 global spatial relationships" in pipe
    assert "59,323 training question-answer pairs" in pipe and "neither optimal next-viewpoint labels nor active perception trajectories" in pipe
    assert "Qwen3.6-27B and QLoRA on eight NVIDIA A100 GPUs" in pipe
    assert "task-specific prompting" in pipe and "five predefined CrossGeo candidate views" in pipe
    assert "direct next-viewpoint relative pose prediction" in pipe and "pi^3, DA3, AerialMegaDepth" in pipe
    assert "CARLA and on a real-world campus" in pipe and "9,000 UAV flight images" in pipe and "13,792 ground traversal images" in pipe
    assert "607 UAV and 4,011 ground images (~20.3%" in pipe and "Urban-GS reconstruction" in pipe
    ev = d["method"]["evaluation"]
    assert "SpatialUAV 13 tasks overall: Human 91.84" in ev and "Base Qwen 46.62, CrossViewReasoner (Ours) 58.05" in ev
    assert "GPT-Astra 70.41" in ev and "+11.43 over Base Qwen" in ev
    assert "pi^3 UAV e_R 5.08/e_t 3.55 vs Base Qwen 5.37/3.87" in ev
    assert "AerialMegaDepth UAV 4.67/3.28 vs 6.06/4.83" in ev
    assert "pi^3 UAV 2.27/3.21 vs Base Qwen 2.52/4.16" in ev and "AerialMegaDepth UAV 6.75/17.12 vs 9.58/23.12" in ev
    assert "C50T/F50T 94.27/95.61 vs 91.02/92.83" in ev and "C+50/F+50 87.01/91.89 vs 83.52/89.05" in ev
    assert "CrossViewReasoner 92.38/20.73/0.68/0.34" in ev and "Base Qwen 85.72/20.06/0.65/0.37" in ev
    assert "+6.66 coverage over Base Qwen, +8.84 over MAGICIAN" in ev
    en = d["method"]["evaluation_note"]
    assert "Outdoor cross-view active perception/3D reconstruction evaluation" in en
    assert "not an autonomous-driving policy/planner" in en and "未实测" in en
    mr = d["metrics_results"]
    assert "CrossView3D 59,323 training QA pairs" in mr["dataset"] and "all numbers 未实测" in mr["dataset"]
    assert "SpatialUAV zero-shot overall 58.05" in mr["results"]
    assert "CARLA sequential reconstruction C50T/F50T 94.27/95.61 UAV and C+50/F+50 87.01/91.89 ground" in mr["results"]
    assert "real campus coverage 92.38%" in mr["results"]
    lim = mr["limitations"]
    assert "No dedicated paper Limitations section found" in lim and "Coming soon" in lim
    assert "only UE5 data-acquisition toolkit" in lim and "CARLA only simulation evaluation" in lim
    assert "all numbers 未实测" in lim
    ca = d["code_audit"]
    assert "Official repo https://github.com/ZhongyaoTuo/CrossViewReasoner verified MIT LICENSE 1,091B" in ca["repo_check"]
    assert SHA in ca["repo_check"] and "33 entries/26 blobs/1,592,942B" in ca["repo_check"]
    assert "25 files/74,409B" in ca["repo_check"] and "Coming soon" in ca["repo_check"]
    contents = ca["contents"]
    assert "25 files/74,409B" in contents and "10 Python/868 lines" in contents and "3 JSON" in contents and "7 MD" in contents
    assert "assets/overview.png 1,518,533B" in contents and "no model weights/checkpoints/dataset/simulator" in contents
    tr = ca["tests_runtime"]
    assert "10/10 Python AST OK (868 lines)" in tr and "3/3 JSON parsed" in tr and "pyproject TOML parsed" in tr
    assert "offline unittest 11/11 passed in 0.091s" in tr and "fixture 3-view analytic fixture (336K) + validate passed" in tr
    assert "numpy 2.4.6 outside pyproject <2 pin" in tr and "no __pycache__/.pyc/.pytest_cache" in tr
    ln = ca["license_note"]
    assert "Paper arXiv nonexclusive-distrib 1.0" in ln and "repo MIT LICENSE 1,091B" in ln
    assert "HERCULES" in ln and "Coming soon" in ln
    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False and comp["b2d_eval"] is False
    assert comp["carla_eval"] is False and comp["work_zone"] is False
    assert comp["code_available"] is True and comp["weights_downloaded"] is False
    assert comp["s5_relevant"] is False and comp["s7_candidate"] is False
    assert "Outdoor cross-view active perception/3D reconstruction VLM" in comp["blockers"][0]
    assert "Repo is only UE5/HERCULES data-acquisition toolkit" in comp["blockers"][1]
    assert "Requires UE 5.2.1 + HERCULES" in comp["blockers"][2] and "8xA100" in comp["blockers"][2]
    assert "CARLA only used for simulation active-reconstruction evaluation" in comp["blockers"][3]
    assert "watchlist only" in comp["s7_role"].lower() and "active viewpoint selection/cross-view spatial reasoning/data acquisition" in comp["s7_role"]
    assert "does not change" in comp["s7_role"].lower() and "AlignDrive→SparseDriveV2→HiP-AD order" in comp["s7_role"]
    assert "SafeDriveVLA fallback" in comp["s7_role"] and "S5 LEAD/CaRL teacher route" in comp["s7_role"]
    assert "watchlist only" in comp["s5_relation"].lower()
    assert d["unmeasured"] == "未实测" and any("未实测" in n for n in d["notes"])

    assert audit["arxiv"] == "2612.28172v1" and audit["paper_date"] == "2026-12-17"
    assert audit["paper_tables"] == 4 and audit["paper_figures"] == 6
    assert audit["paper_html_tables"] == 4 and audit["paper_html_figures"] == 6
    assert audit["paper_license"] == "arXiv nonexclusive-distrib 1.0"
    assert "12 pages, 6 figures" in audit["paper_comments"] and "no journal ref" in audit["paper_comments"]
    assert "cs.CV" in audit["paper_venue"] and "no journal ref" in audit["paper_venue"]
    assert audit["authors"] == d["authors"]
    aa = " ".join(audit["affiliations"])
    assert "ShanghaiTech University" in aa and "Yujiao Shi corresponding" in aa
    assert "https://github.com/ZhongyaoTuo/CrossViewReasoner" in audit["project_page"]
    assert audit["repo_link"] == c["repo"] and audit["repo_verified"] is True and audit["commit"] == SHA
    rs2 = audit["repo_status"]
    assert "MIT LICENSE 1,091B" in rs2 and SHA in rs2 and "12 commits" in rs2
    assert "33 entries/26 blobs/1,592,942B" in rs2 and "25 files/74,409B" in rs2 and "Coming soon" in rs2
    assert audit["weights_verified"] is False and audit["weights_downloaded"] is False
    assert audit["dataset_verified"] is False and audit["dataset_downloaded"] is False
    lc = audit["local_code_check"]
    assert "10/10 Python AST OK (868 lines)" in lc and "offline unittest 11/11 passed in 0.091s" in lc
    assert "no __pycache__/.pyc/.pytest_cache" in lc and "test_crossview_reasoner_contract.py passes" in lc
    assert "2612.28172v1" in abstract and "2612.28172v1" in source
    assert "未实测" in abstract and "未实测" in source and "未实测" in audit["notes"]
    assert "does not change" in abstract.lower() and "does not change" in source.lower()
    assert "25 files/74,409B" in abstract and "25 files/74,409B" in source
    assert "https://github.com/ZhongyaoTuo/CrossViewReasoner" in commits and "MIT LICENSE 1,091B" in commits
    assert "audited_commit: " + SHA in commits and "12 commits" in commits
    assert "33 entries / 26 blobs / 1,592,942B" in commits
    assert "curated snapshot: root 6 + code/ 25 files / 74,409B" in commits
    assert "exclusions: assets/overview.png 1,518,533B" in commits
    assert "commits (12 total; latest first):" in commits and SHA in commits and "Update README.md" in commits
    assert "10/10 Python AST OK (868 lines)" in cpu and "11/11 passed in 0.091s" in cpu
    assert "no __pycache__/.pyc/.pytest_cache in snapshot" in cpu

    root_files = sorted(p.name for p in REPO.iterdir() if p.is_file())
    assert root_files == ["ABSTRACT.md", "FACTS.json", "SOURCE.md", "commits.txt", "cpu_check_output.txt", "repo_audit.json"], root_files
    assert sorted(p.name for p in REPO.iterdir()) == ["ABSTRACT.md", "FACTS.json", "SOURCE.md", "code", "commits.txt", "cpu_check_output.txt", "repo_audit.json"]
    code = REPO / "code"
    code_files = [p for p in code.rglob("*") if p.is_file()]
    assert len(code_files) == 25 and sum(p.stat().st_size for p in code_files) == 74409
    assert len([p for p in code_files if p.suffix == ".py"]) == 10
    assert len([p for p in code_files if p.suffix == ".json"]) == 3
    assert len([p for p in code_files if p.suffix == ".md"]) == 7
    assert not any(p.suffix.lower() in {".png", ".jpg", ".jpeg", ".gif", ".webp", ".mp4", ".pt", ".pth", ".safetensors", ".ckpt", ".bin", ".onnx"} for p in code_files)
    assert not (code / ".git").exists()
    assert not any(REPO.rglob("__pycache__")) and not any(REPO.rglob("*.pyc")) and not any(REPO.rglob(".pytest_cache"))
    assert (code / "LICENSE").read_text().startswith("MIT License") and "UE5 Multiview Capture contributors" in (code / "LICENSE").read_text()
    assert "numpy>=1.23,<2" in (code / "pyproject.toml").read_text()
    c3 = (code / "THIRD_PARTY.md").read_text()
    assert "HERCULES" in c3 and "Unreal Engine" in c3 and "NumPy" in c3 and "Pillow" in c3
    for f in ["src/ue5capture/__init__.py", "src/ue5capture/capture.py", "src/ue5capture/cli.py", "src/ue5capture/config.py", "src/ue5capture/demo.py", "src/ue5capture/geometry.py", "src/ue5capture/inspect.py", "tests/test_toolkit.py", "unreal/create_box_demo.py", "unreal/export_selected_meshes.py"]:
        assert (code / f).exists(), f
    assert not (code / "assets/overview.png").exists()

    print("OK: CrossViewReasoner paper/HTML v1 + official repo audit contract check (CPU only).")
    print("  arXiv 2612.28172v1 (2026-12-17, cs.CV, 12 pages/6 figures, HTML 4 numbered tables/6 figures, paper arXiv nonexclusive-distrib 1.0; ShanghaiTech University); repo ZhongyaoTuo/CrossViewReasoner MIT LICENSE 1,091B commit " + SHA + "; tree 33 entries/26 blobs/1,592,942B; snapshot root 6 + code/ 25 files/74,409B (excl assets/overview.png 1,518,533B; 10 Python/868 lines; 3 JSON; 7 MD; no weights/dataset)")
    print("  code audit: 10/10 Python AST OK; 3/3 JSON; pyproject TOML; offline unittest 11/11 passed in 0.091s; CLI fixture/validate pass (analytic_fixture_not_ue); CrossView3D dataset/model checkpoints/training/inference/eval code Coming soon; no UE5/HERCULES/CARLA/QLoRA/A100; no data/weights/ZIP download")
    print("  study (未实测): CrossView3D 59,323 QA at L1/L2/L3; Qwen3.6-27B+QLoRA 8xA100; prompt-only active viewpoint planning; SpatialUAV overall 58.05 vs Base Qwen 46.62 (GPT-Astra 70.41); CARLA C50T/F50T 94.27/95.61 and C+50/F+50 87.01/91.89; campus coverage 92.38/PSNR 20.73/SSIM 0.68/LPIPS 0.34")
    print("  no CARLA/AD/fixed-rig6V/S5/LEAD; watchlist only for active perception/data acquisition/cross-view spatial reasoning; not policy/teacher; does not change AlignDrive→SparseDriveV2→HiP-AD order, SafeDriveVLA fallback, or S5 LEAD/CaRL teacher route; 未实测")


if __name__ == "__main__":
    main()
