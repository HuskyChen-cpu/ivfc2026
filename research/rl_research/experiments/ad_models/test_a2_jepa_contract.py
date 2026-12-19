#!/usr/bin/env python3
"""CPU-only A²-JEPA paper/HTML v1 audit contract check."""
from __future__ import annotations

import json
import sys
import warnings

sys.dont_write_bytecode = True
from pathlib import Path

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/a2_jepa")


def main() -> None:
    warnings.filterwarnings("ignore", category=SyntaxWarning)
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()

    assert d["model"].startswith("A²-JEPA / From Continuation to Consequences")
    assert d["title"] == "A²-JEPA: From Continuation to Consequences, Learning Action Dynamics in JEPA World Models"
    assert d["arxiv"] == "2612.28528"
    ver = d["version"]
    assert "v1" in ver and "2026-12-17T12:24:06Z" in ver and "cs.LG primary + cs.AI + cs.RO" in ver
    assert "17 pages, 8 figures" in ver and "Project page: this https URL" in ver and "no journal ref" in ver
    assert "3 numbered tables" in ver and "15 equation tables" in ver and "19 <table> elements" in ver
    assert "arXiv nonexclusive-distrib 1.0" in ver and "Code release coming soon" in ver
    assert "snapshot 4 metadata files only" in ver
    assert d["authors"] == ["Jin Li", "Yijun Shen", "Mingxi Huang", "Boyao Yang", "Jingheng Ma", "Zhiwei Yu", "Sen Cui", "Changshui Zhang"]
    aff = " ".join(d["affiliations"])
    assert "Department of Automation, Tsinghua University (1)" in aff
    assert "Beijing National Research Center for Information Science and Technology (BNRist), Tsinghua University (2)" in aff
    assert "Beijing Academy of Artificial Intelligence (BAAI) (4)" in aff and "Tensorwell (5)" in aff
    assert "Jin Li and Yijun Shen equal contribution" in aff and "no emails printed" in aff
    pp = d["project_page"]
    assert "https://jinnnn.dev/a2-jepa/" in pp and "Code release coming soon" in pp and "no GitHub/HF links" in pp
    assert "total_count 0" in pp and "slu-cs/a2-jepatt16" in pp and "zaafar01/jepang-a2-platform" in pp
    assert "arXiv nonexclusive-distrib 1.0" in d["license"]["paper"]
    assert "No public code/weights/data repo or LICENSE found" in d["license"]["repo"]
    assert "Code release coming soon" in d["license"]["repo"] and "snapshot 4 metadata files only" in d["license"]["repo"]
    assert "Meta-World" in d["license"]["deps"] and "no weights/data downloaded" in d["license"]["deps"]
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    assert "No public weights/checkpoints/code released" in d["weights"]["available"]
    c = d["code"]
    assert c["available"] is False and c["verified"] is False and c["repo"] is None and c["commit"] is None
    rs = c["release_scope"]
    assert "https://jinnnn.dev/a2-jepa/" in rs and "Code release coming soon" in rs
    assert "total_count 0" in rs and "snapshot 4 metadata files only" in rs
    assert "no code/'" in rs or "no code/" in rs
    cc = c["cpu_check"]
    assert "Snapshot 4 metadata files only" in cc and "3 numbered tables/8 figures" in cc
    assert "no code available to execute" in cc and "Meta-World/LeWM/Gymnasium/PyTorch/CEM/GPU/CUDA/CARLA" in cc
    assert "no caches" in cc

    pipe = d["method"]["pipeline"]
    assert "L_LeWM=MSE(Ẑ_{t+1},Z_{t+1})+β L_SIGReg" in pipe
    assert "expert action is nearly determined by state" in pipe and "continuation rather than consequences" in pipe
    assert "σ=1.5× expert std per coordinate" in pipe and "clip to [-1,1]" in pipe
    assert "record the actually executed actions" in pipe
    assert "3-layer MLP inverse-dynamics (IDM) head h(width 256)" in pipe
    assert "L=L_LeWM+λ MSE(h(Z_t,Z_{t+1}),A_t)" in pipe and "λ=30" in pipe
    assert "IDM head discarded at test time" in pipe
    assert "7 Meta-World manipulation tasks (Push, Drawer, Pick-place, Plate-slide, Bin-pick, Window, Door-lock)" in pipe
    assert "3,000 training episodes/task" in pipe and "episode length 100 steps (150 on Pick-place/Bin-pick)" in pipe
    assert "ViT-tiny encoder 224×224 patch 14" in pipe and "6-layer causal predictor frame-skip 5" in pipe
    assert "AdamW lr 5e-5, weight decay 1e-3, batch 128, 20 epochs" in pipe
    assert "CEM planner 300 candidates × 30 iterations, 30 elites, 5-block horizon, replan every 5 blocks" in pipe
    assert "300 start–goal pairs per split, 5 training seeds (3 for supporting comparisons)" in pipe
    assert "success = end-effector within 5 cm and object within 2–3 cm within 50 steps" in pipe
    assert "α²q²/(α²q+σ²) ≤ Δ ≤ q" in pipe

    ev = d["method"]["evaluation"]
    assert "Seven Meta-World tasks" in ev and "shifted goals" in ev and "base goals" in ev
    assert "Random 21.2" in ev and "Expert Demos 23.9" in ev and "Action Excitation+IDM 71.9" in ev
    assert "Push 85.4, Drawer 87.9, Pick-place 71.3, Plate-slide 51.6, Bin-pick 70.8, Window 78.9, Door-lock 57.6" in ev
    assert "base-goal mean Random 8.3/Expert 42.4/Expert+IDM 43.5/Excitation 60.6/**Exc+IDM 84.2**" in ev
    assert "Push 95.6, Drawer 98.6, Pick-place 99.1, Plate-slide 78.8, Bin-pick 76.3, Window 83.8, Door-lock 57.3" in ev
    assert "iCEM 25.0→57.7 / 26.5→75.8" in ev and "MPPI 19.5→58.8 / 17.5→81.5" in ev
    assert "INTACT 47.1→58.7 / 56.1→48.1" in ev and "PLDM 34.1→28.5 / 38.3→41.9" in ev
    assert "DINO-WM† 71.3→88.0 / 59.0→85.3" in ev and "DreamerV3 25.1→61.2 / 27.6→76.1" in ev
    assert "State WM 42.2→95.4 / 40.3→92.7" in ev
    assert "750 excited demonstrations outperform 6,000 expert demonstrations" in ev
    assert "Frozen-encoder probe" in ev and "FiLM" in ev and "pixel reconstruction/temporal regularization" in ev
    en = d["method"]["evaluation_note"]
    assert "Simulated robot manipulation (Meta-World)" in en
    assert "not an autonomous-driving policy/planner, CARLA/fixed-rig 6V/S5/LEAD model/teacher" in en
    assert "未实测" in en

    mr = d["metrics_results"]
    assert "Seven Meta-World manipulation tasks" in mr["dataset"] and "no CARLA" in mr["dataset"] and "未实测" in mr["dataset"]
    assert "Table 2 shifted/base goal success" in mr["tables"] and "3 numbered tables/8 figures" in mr["tables"]
    assert "Shifted-goal mean 23.9% → 71.9%" in mr["key_results"] and "base-goal mean 42.4% → 84.2%" in mr["key_results"]
    assert "750 excited demos beat 6,000 expert demos" in mr["key_results"]
    assert "INTACT Drawer 56.1→48.1" in mr["key_results"] and "PLDM Push 34.1→28.5" in mr["key_results"]
    lim = mr["limitations"]
    assert "Only simulated Meta-World manipulation" in lim and "no AD/CARLA/road/driving domain" in lim
    assert "no fixed-rig 6V/LiDAR/radar/S5/LEAD" in lim and "code/weights/data not released" in lim
    assert "Code release coming soon" in lim and "未实测" in lim

    ca = d["code_audit"]
    assert "No public code/weights/data repo or project page code link" in ca["repo_check"]
    assert "Code release coming soon" in ca["repo_check"] and "total_count 0" in ca["repo_check"]
    assert "Snapshot 4 metadata files" in ca["contents"] and "no code/" in ca["contents"]
    tr = ca["tests_runtime"]
    assert "3 numbered tables (Tables 1–3)/8 figures" in tr and "no code available to execute" in tr
    assert "no Meta-World/LeWM/Gymnasium/PyTorch/CEM/GPU/CUDA/CARLA run" in tr
    assert "no __pycache__/.pyc/.pytest_cache" in tr
    assert "Paper arXiv nonexclusive-distrib 1.0" in ca["license_note"] and "no public repo/LICENSE" in ca["license_note"]

    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False and comp["b2d_eval"] is False
    assert comp["carla_eval"] is False and comp["work_zone"] is False
    assert comp["code_available"] is False and comp["weights_downloaded"] is False
    assert comp["s5_relevant"] is False and comp["s7_candidate"] is False
    assert "Simulated Meta-World manipulation world-model planning" in comp["blockers"][0]
    assert "not an autonomous-driving policy/planner" in comp["blockers"][0]
    assert "No public code/weights/checkpoints/data" in comp["blockers"][1]
    assert "Meta-World tasks/success endpoints" in comp["blockers"][2]
    assert "No AD/road/highway domain" in comp["blockers"][3] and "未实测" in comp["blockers"][3]
    assert "watchlist only" in comp["s7_role"].lower() and "world-model data collection" in comp["s7_role"]
    assert "does not change" in comp["s7_role"].lower()
    assert "AlignDrive→SparseDriveV2→HiP-AD order" in comp["s7_role"]
    assert "SafeDriveVLA fallback" in comp["s7_role"] and "S5 LEAD/CaRL teacher route" in comp["s7_role"]
    assert "watchlist only" in comp["s5_relation"].lower()
    assert d["unmeasured"] == "未实测" and any("未实测" in n for n in d["notes"])

    assert audit["arxiv"] == "2612.28528v1" and audit["paper_date"] == "2026-12-17"
    assert audit["paper_tables"] == 3 and audit["paper_figures"] == 8
    assert audit["paper_html_tables"] == 3 and audit["paper_html_figures"] == 8
    assert audit["paper_html_table_elements"] == 19 and audit["paper_html_equation_tables"] == 15
    assert audit["paper_license"] == "arXiv nonexclusive-distrib 1.0"
    assert "17 pages, 8 figures" in audit["paper_comments"] and "Project page" in audit["paper_comments"]
    assert "no journal ref" in audit["paper_comments"]
    assert "cs.LG primary + cs.AI + cs.RO" in audit["paper_venue"] and "no journal ref" in audit["paper_venue"]
    assert audit["authors"] == d["authors"]
    aa = " ".join(audit["affiliations"])
    assert "Department of Automation, Tsinghua University" in aa and "Tensorwell" in aa and "no emails printed" in aa
    assert "https://jinnnn.dev/a2-jepa/" in audit["project_page"] and "Code release coming soon" in audit["project_page"]
    assert audit["repo_link"] is None and audit["repo_verified"] is False and audit["commit"] is None
    assert "No public repo found" in audit["repo_status"] and "Code release coming soon" in audit["repo_status"]
    assert "total_count 0" in audit["repo_status"] and "snapshot 4 metadata files only" in audit["repo_status"]
    assert "No public repo/LICENSE" in audit["repo_license"] and "arXiv nonexclusive-distrib 1.0" in audit["repo_license"]
    assert audit["weights_verified"] is False and audit["weights_downloaded"] is False
    assert audit["dataset_verified"] is False and audit["dataset_downloaded"] is False
    lc = audit["local_code_check"]
    assert "3 numbered tables" in lc and "no code available to execute" in lc
    assert "no Meta-World/LeWM/Gymnasium/PyTorch/CEM/GPU/CUDA/CARLA run" in lc
    assert "no caches" in lc and "test_a2_jepa_contract.py passes" in lc
    assert "2612.28528v1" in abstract and "2612.28528v1" in source
    assert "未实测" in abstract and "未实测" in source and "未实测" in audit["notes"]
    assert "does not change" in abstract.lower() and "does not change" in source.lower()
    assert "Code release coming soon" in abstract and "Code release coming soon" in source
    assert "snapshot 4 metadata files only" in source.lower() or "snapshot 4 metadata files only" in source.lower()
    assert "4 元数据文件" in abstract or "4 metadata files" in abstract

    root_files = sorted(p.name for p in REPO.iterdir() if p.is_file())
    assert root_files == ["ABSTRACT.md", "FACTS.json", "SOURCE.md", "repo_audit.json"], root_files
    assert sorted(p.name for p in REPO.iterdir()) == root_files
    assert not (REPO / "code").exists() and not (REPO / "commits.txt").exists() and not (REPO / "cpu_check_output.txt").exists()
    assert not any(REPO.rglob("__pycache__")) and not any(REPO.rglob("*.pyc")) and not any(REPO.rglob(".pytest_cache"))

    print("OK: A²-JEPA paper/HTML v1 audit contract check (CPU only).")
    print("  arXiv 2612.28528v1 (2026-12-17, cs.LG+cs.AI+cs.RO, 17 pages/8 figures, HTML 3 numbered tables/8 figures (19 <table> incl 15 equations), paper arXiv nonexclusive-distrib 1.0; Tsinghua/BNRist/BAAI/Tensorwell; project page Code release coming soon; GitHub exact-title searches 0; snapshot 4 metadata files only)")
    print("  study (未实测): action excitation σ=1.5× expert std + recorded executed actions; train-only 3-layer MLP IDM head (λ=30); LeWM 7 Meta-World tasks; shifted-goal mean 23.9→71.9%, base-goal 42.4→84.2%; 750 excited demos > 6,000 expert demos; Table 3 generalization with exceptions INTACT Drawer/PLDM Push")
    print("  caveats: Meta-World manipulation only; no code/weights/data (Code release coming soon); no Meta-World/LeWM/PyTorch/CEM/GPU/CUDA/CARLA run; watchlist only for world-model data/action-sensitivity/latent-planning evaluation; not policy/teacher; does not change AlignDrive→SparseDriveV2→HiP-AD order, SafeDriveVLA fallback, or S5 LEAD/CaRL teacher route; 未实测")


if __name__ == "__main__":
    main()
