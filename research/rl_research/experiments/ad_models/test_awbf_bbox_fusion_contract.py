#!/usr/bin/env python3
"""CPU-only AWBF / anr-multitrans/AWBF contract check."""
from __future__ import annotations

import json
import sys

sys.dont_write_bytecode = True
from pathlib import Path

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/awbf_bbox_fusion")
SHA = "b6f8a0bf46f2c33ca227a5c8901c4f7e92cdd401"


def main() -> None:
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()
    commits = (REPO / "commits.txt").read_text()
    cpu = (REPO / "cpu_check_output.txt").read_text()

    assert d["model"].startswith("An Adaptive Multi-Agent Framework for Decentralized Bounding-Box Fusion in Object Detection")
    assert d["title"] == "An Adaptive Multi-Agent Framework for Decentralized Bounding-Box Fusion in Object Detection"
    assert d["arxiv"] == "2612.15425"
    ver = d["version"]
    assert "v1" in ver and "2026-12-09T18:25:44Z" in ver and "cs.CV" in ver
    assert "Accepted manuscript" in ver and "Dec. 7th 2026" in ver and "European Journal On Artificial Intelligence" in ver
    assert "no journal_ref/DOI" in ver and "6 numbered tables" in ver and "8 numbered figures" in ver
    assert "CC BY-NC-SA 4.0" in ver
    assert d["authors"] == ["Alaa Daoud", "Hiba Alqasir", "Corentin Bunel", "Maxime Gueriau"]
    aff = " ".join(d["affiliations"])
    assert "Université Polytechnique Hauts-de-France" in aff and "CEREMA" in aff and "INSA Rouen Normandie" in aff
    assert "alaa.daoud@uphf.fr" in aff
    assert "anr-multitrans/AWBF" in d["project_page"] and "ATT 2024" in d["project_page"]
    assert "CC BY-NC-SA 4.0" in d["license"]["paper"]
    rl = d["license"]["repo"]
    assert "MIT License" in rl and "1,081B" in rl and "Weighted-Boxes-Fusion" in rl
    deps = d["license"]["deps"]
    assert "Python 3.*" in deps and "NumPy" in deps and "Numba" in deps
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    wav = d["weights"]["available"]
    assert "No model weights/checkpoints bundled" in wav and "benchmark.zip" in wav and "not downloaded" in wav
    c = d["code"]
    assert c["available"] is True and c["verified"] is True
    assert c["repo"] == "https://github.com/anr-multitrans/AWBF" and c["commit"] == SHA
    rs = c["release_scope"]
    assert "default branch master" in rs and "audited commit " + SHA in rs and "2026-07-08T14:02:34Z" in rs
    assert "1204 entries/1062 blobs/17,866,353B" in rs and "67 files/315,374B" in rs
    assert "995 files 17,550,979B" in rs and "no weights/datasets/caches" in rs
    cc = c["cpu_check"]
    assert "46/46 Python AST parse" in cc and "50 passed, 1 skipped" in cc and "1.81s" in cc
    assert "reproduce_paper_results.py --sample" in cc and "exit 0" in cc
    assert "no __pycache__/.pyc/.pytest_cache" in cc and "test_awbf_bbox_fusion_contract.py passes" in cc

    pipe = d["method"]["pipeline"]
    assert "Adaptive Weighted Boxes Fusion (AWBF) multi-agent framework" in pipe
    assert "BoundingBox Agent" in pipe and "shared blackboard" in pipe
    assert "Model-specific Agents" in pipe and "Coordinator Agents" in pipe and "Data-processing Agents" in pipe
    assert "decentralized cooperative WBF" in pipe and "auction/competition" in pipe and "adaptive multi-round negotiation" in pipe
    assert "Incremental AWBF" in pipe and "cooperation threshold T" in pipe and "adjustment weight W" in pipe and "R_max" in pipe
    assert "21 heterogeneous detector outputs" in pipe and "pycocotools" in pipe
    ev = d["method"]["evaluation"]
    assert "WBF AP 0.489/AP50 0.673/AP75 0.538/APs 0.349/APm 0.536/APl 0.615/AR1 0.376/AR10 0.639/AR100 0.708/ARs 0.584/ARm 0.746/ARl 0.834" in ev
    assert "AWBF identical 0.489/0.673/0.538/0.349/0.536/0.615/0.376/0.639/0.708/0.584/0.746/0.834" in ev
    assert "AWBF-Competition 0.478/0.658/0.523/0.332/0.524/0.627/0.376/0.628/0.696/0.569/0.735/0.826" in ev
    assert "AWBF-Negotiation 0.468/0.663/0.509/0.320/0.517/0.606/0.371/0.612/0.673/0.532/0.715/0.811" in ev
    assert "WBF 6m19s; AWBF 7m09s; AWBF-Competition 7m46s; Incremental AWBF 8m47s; AWBF-Negotiation 31m54s" in ev
    assert "Table 4 ablation (AP/AR100): WBF 0.489/0.708" in ev and "AWBF-Compet-Inc. 0.258/0.555" in ev
    assert "Table 6 30 bootstrap replicates ×1000 images: WBF/AWBF/Incremental 0.5129 [0.4987,0.5308]" in ev
    assert "All numbers 未实测." in ev
    en = d["method"]["evaluation_note"]
    assert "Post-processing bounding-box fusion evaluation on COCO 2017 validation" in en
    assert "not an AD policy/planner" in en and "未实测" in en

    mr = d["metrics_results"]
    assert "MS COCO 2017 validation" in mr["dataset"] and "21 heterogeneous detector outputs" in mr["dataset"] and "all numbers 未实测" in mr["dataset"]
    assert "Full AWBF AP/AR100 .489/.708 identical to WBF and Incremental AWBF" in mr["results"]
    assert "competition .478/.696; negotiation .468/.673" in mr["results"]
    assert "all numbers 未实测" in mr["results"]
    lim = mr["limitations"]
    assert "No dedicated Limitations section" in lim and "WBF already strong" in lim
    assert "W optimal [0.15,0.4]" in lim and "only COCO 2017 validation" in lim
    assert "all numbers 未实测" in lim

    ca = d["code_audit"]
    assert "Official repo https://github.com/anr-multitrans/AWBF verified" in ca["repo_check"]
    assert SHA in ca["repo_check"] and "1204 entries/1062 blobs/17,866,353B" in ca["repo_check"]
    contents = ca["contents"]
    assert "67 files/315,374B" in contents and "46 Python" in contents and "tests/ 16 files" in contents
    assert "no weights/datasets/caches" in contents
    tr = ca["tests_runtime"]
    assert "46/46 Python AST parse" in tr and "50 passed, 1 skipped" in tr and "exit 0" in tr
    assert "test_awbf_bbox_fusion_contract.py passes" in tr
    ln = ca["license_note"]
    assert "Paper CC BY-NC-SA 4.0" in ln and "repo MIT LICENSE 1,081B" in ln and "Weighted-Boxes-Fusion" in ln

    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False and comp["b2d_eval"] is False
    assert comp["carla_eval"] is False and comp["work_zone"] is False
    assert comp["code_available"] is True and comp["weights_downloaded"] is False
    assert comp["s5_relevant"] is False and comp["s7_candidate"] is False
    assert "Bounding-box fusion/post-processing framework" in comp["blockers"][0]
    assert "No model weights/checkpoints bundled" in comp["blockers"][1]
    assert "Paper CC BY-NC-SA 4.0" in comp["blockers"][2]
    assert "All paper numbers 未实测" in comp["blockers"][3]
    assert "watchlist only" in comp["s7_role"].lower() and "detection post-processing" in comp["s7_role"]
    assert "does not change" in comp["s7_role"].lower() and "AlignDrive→SparseDriveV2→HiP-AD order" in comp["s7_role"]
    assert "SafeDriveVLA fallback" in comp["s7_role"] and "S5 LEAD/CaRL teacher route" in comp["s7_role"]
    assert "watchlist only" in comp["s5_relation"].lower()
    assert d["unmeasured"] == "未实测" and any("未实测" in n for n in d["notes"])

    assert audit["arxiv"] == "2612.15425v1" and audit["paper_date"] == "2026-12-09"
    assert audit["paper_tables"] == 6 and audit["paper_figures"] == 8
    assert audit["paper_main_tables"] == 6 and audit["paper_supp_tables"] == 0
    assert audit["paper_main_figures"] == 8 and audit["paper_supp_figures"] == 0
    assert audit["paper_license"] == "CC BY-NC-SA 4.0"
    assert "Accepted manuscript" in audit["paper_comments"] and "Algorithm 1/2" in audit["paper_comments"]
    assert "European Journal on Artificial Intelligence" in audit["paper_venue"] and "no journal_ref/DOI" in audit["paper_venue"]
    assert audit["authors"] == d["authors"]
    aa = " ".join(audit["affiliations"])
    assert "Université Polytechnique Hauts-de-France" in aa and "CEREMA" in aa and "LITIS" in aa
    assert "anr-multitrans/AWBF" in audit["project_page"]
    assert audit["repo_link"] == c["repo"] and audit["repo_verified"] is True and audit["commit"] == SHA
    rs2 = audit["repo_status"]
    assert "master commit " + SHA in rs2 and "1204 entries/1062 blobs/17,866,353B" in rs2
    assert "67 files/315,374B" in rs2 and "995 files 17,550,979B" in rs2
    assert audit["weights_verified"] is False and audit["weights_downloaded"] is False
    assert audit["dataset_verified"] is False and audit["dataset_downloaded"] is False
    lc = audit["local_code_check"]
    assert "46/46 Python AST" in lc and "50 passed, 1 skipped" in lc and "test_awbf_bbox_fusion_contract.py passes" in lc
    assert "2612.15425v1" in abstract and "2612.15425v1" in source
    assert "未实测" in abstract and "未实测" in source and "未实测" in audit["notes"]
    assert "does not change" in abstract.lower() and "does not change" in source.lower()
    assert "67 files/315,374B" in abstract and "67 files/315,374B" in source
    assert "https://github.com/anr-multitrans/AWBF" in commits and "MIT License" in commits
    assert "audited_commit: " + SHA in commits and "default_branch: master" in commits
    assert "1204 entries / 1062 blobs / 17,866,353B" in commits
    assert "curated snapshot: root 6 + code/ 67 files / 315,374B" in commits
    assert "exclusions 995 files 17,550,979B" in commits
    assert "commits (latest 10 of repository history; latest first):" in commits and SHA in commits and "Merge pull request #2" in commits
    assert "50 passed, 1 skipped" in cpu and "exit 0" in cpu
    assert "no __pycache__/.pyc/.pytest_cache in snapshot" in cpu

    root_files = sorted(p.name for p in REPO.iterdir() if p.is_file())
    assert root_files == ["ABSTRACT.md", "FACTS.json", "SOURCE.md", "commits.txt", "cpu_check_output.txt", "repo_audit.json"], root_files
    assert sorted(p.name for p in REPO.iterdir()) == ["ABSTRACT.md", "FACTS.json", "SOURCE.md", "code", "commits.txt", "cpu_check_output.txt", "repo_audit.json"]
    code = REPO / "code"
    code_files = [p for p in code.rglob("*") if p.is_file()]
    assert len(code_files) == 67 and sum(p.stat().st_size for p in code_files) == 315374
    assert len([p for p in code_files if p.suffix == ".py"]) == 46
    assert len([p for p in code_files if p.suffix == ".md"]) == 14
    assert len([p for p in code_files if p.suffix == ".csv"]) == 2
    assert len([p for p in code_files if p.suffix == ""]) == 5
    assert not any(p.suffix.lower() in {".pyc", ".exe", ".ipynb", ".jpg", ".png", ".db", ".pem", ".bat", ".ps1", ".xml"} for p in code_files)
    assert not (code / "awbf_env").exists() and not (code / ".git").exists()
    assert not any(REPO.rglob("__pycache__")) and not any(REPO.rglob("*.pyc")) and not any(REPO.rglob(".pytest_cache"))
    lic = (code / "LICENSE").read_text()
    assert "MIT License" in lic and "Permission is hereby granted" in lic
    for f in ["wbf_agents/awbf.py", "wbf_agents/agents/bounding_box_agent.py", "wbf_agents/blackboard/blackboard.py", "ensemble_boxes/ensemble_boxes_wbf.py", "scripts/reproduce_paper_results.py", "tests/test_bbox.py", "tests/test_incremental_awbf.py"]:
        assert (code / f).exists(), f

    print("OK: AWBF / anr-multitrans/AWBF contract check (CPU only).")
    print("  arXiv 2612.15425v1 (2026-12-09, cs.CV, accepted manuscript Dec 7 2026 European Journal on Artificial Intelligence, HTML 6 numbered tables/8 numbered figures + 2 algorithms, paper CC BY-NC-SA 4.0; UPHF/CNRS LAMIH/CEREMA/INSA Rouen); repo anr-multitrans/AWBF master commit " + SHA + "; MIT LICENSE 1,081B; tree 1204 entries/1062 blobs/17,866,353B; snapshot root 6 + code/ 67 files/315,374B (excl 995 files 17,550,979B: awbf_env/pycache/notebooks/images/data/db; no weights/datasets)")
    print("  CPU-only audit: 46 Python AST; pytest tests/ 50 passed, 1 skipped in 1.81s; sample reproduce smoke exit 0 (fusion/export; COCO eval skipped; WBF vs AWBF equivalence identical); no GPU/CUDA/CARLA/weights/dataset; no caches")
    print("  study (未实测): AWBF multi-agent blackboard/coordination (cooperative/competition/negotiation/incremental); COCO 2017 val 21 detectors WBF/AWBF/Incremental AP .489/AR100 .708 identical, competition .478/.696, negotiation .468/.673; runtime 6m19s/7m09s/31m54s; bootstrap .5129 [.4987,.5308]")
    print("  no S7 fixed-rig6V/B2D/S5/LEAD; watchlist only for detection post-processing/decentralized bounding-box fusion; not policy/teacher; does not change AlignDrive→SparseDriveV2→HiP-AD order, SafeDriveVLA fallback, or S5 LEAD/CaRL teacher route; 未实测")


if __name__ == "__main__":
    main()
