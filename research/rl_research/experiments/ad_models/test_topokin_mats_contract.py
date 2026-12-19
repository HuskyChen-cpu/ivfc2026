#!/usr/bin/env python3
"""CPU-only TopoKin paper/HTML v1 contract check."""
from __future__ import annotations

import json
import sys
import warnings

sys.dont_write_bytecode = True
from pathlib import Path

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/topokin_mats")


def main() -> None:
    warnings.filterwarnings("ignore", category=SyntaxWarning)
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()

    assert d["model"].startswith("TopoKin / Multi-agent traffic simulation")
    assert d["title"] == "TopoKin: Multi-agent traffic simulation via topology-guided attention and kinematics-constrained tokenization"
    assert d["arxiv"] == "2612.09675"
    ver = d["version"]
    assert "v1" in ver and "2026-12-06T12:24:33Z" in ver and "cs.RO" in ver and "no comments/journal ref" in ver
    assert "4 numbered tables (Tables I–IV)/6 figures (Figures 1–6)" in ver
    assert "arXiv nonexclusive-distrib 1.0" in ver and "no public repo/code/data/weights" in ver and "snapshot root 4 metadata files only" in ver
    assert d["authors"] == ["Shiyu Fang", "Haotian Shi", "Zirui Li", "Qihang Huang", "Zhan Chen", "Yuhao Yang", "Jie Sun", "Peng Hang", "Guoyang Qin", "Chen Lv", "Jian Sun"]
    aff = " ".join(d["affiliations"])
    assert "Tongji University" in aff and "Nanyang Technological University" in aff and "2015qgy@tongji.edu.cn" in aff
    pp = d["project_page"]
    assert "No project page" in pp or "N/A" in pp
    assert "top_count 0" in pp or "total_count 0" in pp
    assert "arXiv nonexclusive-distrib 1.0" in d["license"]["paper"]
    assert "No public repo/LICENSE/code/data/weights released" in d["license"]["repo"]
    assert "No code released" in d["license"]["deps"] and "no local GPU/CUDA/CARLA run" in d["license"]["deps"]
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    assert "No weights/checkpoints/datasets in paper" in d["weights"]["available"]
    c = d["code"]
    assert c["available"] is False and c["verified"] is False and c["commit"] is None
    assert "None found" in c["repo"] and "total_count 0" in c["repo"]
    assert "paper-only; snapshot root 4 metadata files only" in c["release_scope"]
    cc = c["cpu_check"]
    assert "No code to execute" in cc and "4 numbered tables/6 figures" in cc
    assert "no public repo/data/weights" in cc and "no caches" in cc and "test_topokin_mats_contract.py passes" in cc

    pipe = d["method"]["pipeline"]
    assert "Tokenized autoregressive multi-agent traffic simulation (MATS)" in pipe
    assert "SMART/CATK/TrafficBots" in pipe and "preserving backbone architecture and original next-token training objective" in pipe
    assert "symmetry augmentation (Flip(x,y)=(x,-y))" in pipe and "DDTW-based kinematic filtering/re-clustering" in pipe
    assert "conflict-aware attention derived from downstream lane connectivity" in pipe
    assert "A^TopoKin=A^E∨A^C" in pipe and "Jensen-Shannon divergence" in pipe
    ev = d["method"]["evaluation"]
    assert "TopoKin-SMART 0.7589 (+1.0%)/0.3679 (+0.9%)/0.8299 (-0.2%)/1.3841 (-10.4%)" in ev
    assert "SMART 0.7511/0.3645/0.8318/1.5450" in ev and "highest-error quartile minADE reduction 19.4%" in ev
    assert "CATK 0.7635/0.3854/0.8350/1.3206" in ev and "SMART-RLFTSim 0.7857/0.3837/0.8292/1.3252" in ev
    assert "baseline 0.7443/0.3426/0.8293/0.3628" in ev
    assert "conflict attention only 0.7473 (+0.40%)/0.3609 (+5.34%)/0.8293 (0.00%)/0.3555 (-2.00%)" in ev
    assert "kinematic token only 0.7493 (+0.67%)/0.3457 (+0.90%)/0.8326 (+0.39%)/0.3243 (-10.61%)" in ev
    assert "both 0.7499 (+0.75%)/0.3588 (+4.72%)/0.8338 (+0.54%)/0.3156 (-13.01%)" in ev
    assert "TrafficBots V1.5* 0.4941/0.0929/0.7518/3.3045 vs +Conf.Attn 0.5016 (+1.5%)/0.0926 (-0.3%)/0.7519 (+0.01%)/3.3476 (+1.3%)" in ev
    assert "CATK* 0.7540/0.3622/0.8293/0.2935 vs TopoKin-CATK* 0.7611 (+0.9%)/0.3972 (+9.6%)/0.8352 (+0.7%)/0.2711 (-7.6%)" in ev
    assert "linear speed 0.1931→0.1724" in ev and "relative speed 0.1361→0.1427 (worse)" in ev and "TTC 0.0833→0.0885 (worse)" in ev
    en = d["method"]["evaluation_note"]
    assert "Multi-agent traffic simulation (MATS) realism evaluation" in en
    assert "not an autonomous-driving policy/planner" in en and "未实测" in en
    mr = d["metrics_results"]
    assert "Waymo Open Motion Dataset (WOMD) Sim Agents benchmark" in mr["dataset"] and "all numbers 未实测" in mr["dataset"]
    assert "SMART→TopoKin-SMART WOMD RMM 0.7511→0.7589 (+1.0%)" in mr["results"]
    assert "minADE 1.5450→1.3841 (-10.4%)" in mr["results"] and "highest-error quartile minADE -19.4%" in mr["results"]
    assert "CATK transfer RMM +0.9%/Speed +9.6%/TTC +0.7%/minADE -7.6%" in mr["results"]
    lim = mr["limitations"]
    assert "No dedicated Limitations section" in lim and "small regressions" in lim
    assert "no public repo/code/data/weights" in lim and "all numbers 未实测" in lim
    ca = d["code_audit"]
    assert "No public repo/project page/code/data/weights found" in ca["repo_check"] and "total_count 0" in ca["repo_check"]
    assert "root 4 metadata files" in ca["contents"] and "no code/" in ca["contents"] and "no weights/datasets" in ca["contents"]
    tr = ca["tests_runtime"]
    assert "no code to execute" in tr and "4 numbered tables/6 figures" in tr and "no caches" in tr
    ln = ca["license_note"]
    assert "Paper arXiv nonexclusive-distrib 1.0" in ln and "no repo/code/data/weights released" in ln
    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False and comp["b2d_eval"] is False
    assert comp["carla_eval"] is False and comp["work_zone"] is False
    assert comp["code_available"] is False and comp["weights_downloaded"] is False
    assert comp["s5_relevant"] is False and comp["s7_candidate"] is False
    assert "Tokenized autoregressive multi-agent traffic simulation (MATS) method" in comp["blockers"][0]
    assert "No public repo/code/data/weights" in comp["blockers"][1]
    assert "Not CARLA 0.9.15/0.9.16/B2D/fixed-rig6V/S5 work-zone evaluation" in comp["blockers"][2]
    assert "All numbers 未实测" in comp["blockers"][3]
    assert "watchlist only" in comp["s7_role"].lower() and "multi-agent traffic simulation (MATS) background-traffic realism" in comp["s7_role"]
    assert "does not change" in comp["s7_role"].lower() and "AlignDrive→SparseDriveV2→HiP-AD order" in comp["s7_role"]
    assert "SafeDriveVLA fallback" in comp["s7_role"] and "S5 LEAD/CaRL teacher route" in comp["s7_role"]
    assert "watchlist only" in comp["s5_relation"].lower()
    assert d["unmeasured"] == "未实测" and any("未实测" in n for n in d["notes"])

    assert audit["arxiv"] == "2612.09675v1" and audit["paper_date"] == "2026-12-06"
    assert audit["paper_tables"] == 4 and audit["paper_figures"] == 6
    assert audit["paper_html_tables"] == 4 and audit["paper_html_figures"] == 6
    assert audit["paper_license"] == "arXiv nonexclusive-distrib 1.0"
    assert "no comments/journal ref" in audit["paper_comments"] and "4 numbered tables" in audit["paper_comments"]
    assert "cs.RO" in audit["paper_venue"] and "no journal ref" in audit["paper_venue"]
    assert audit["authors"] == d["authors"]
    aa = " ".join(audit["affiliations"])
    assert "Tongji University" in aa and "Nanyang Technological University" in aa and "2015qgy@tongji.edu.cn" in aa
    assert "No project page" in audit["project_page"] or "N/A" in audit["project_page"]
    assert audit["repo_link"] is None and audit["repo_verified"] is False and audit["commit"] is None
    rs2 = audit["repo_status"]
    assert "No public repo/code/data/weights" in rs2 and "total_count 0" in rs2 and "root 4 metadata files only" in rs2
    assert "No public repo/LICENSE/code/data/weights" in audit["repo_license"]
    assert audit["weights_verified"] is False and audit["weights_downloaded"] is False
    assert audit["dataset_verified"] is False and audit["dataset_downloaded"] is False
    lc = audit["local_code_check"]
    assert "No code released/executable" in lc and "4 numbered tables/6 figures" in lc
    assert "test_topokin_mats_contract.py passes" in lc
    assert "2612.09675v1" in abstract and "2612.09675v1" in source
    assert "未实测" in abstract and "未实测" in source and "未实测" in audit["notes"]
    assert "does not change" in abstract.lower() and "does not change" in source.lower()
    assert "root 4 metadata files only" in abstract and "root 4 metadata files only" in source

    root_files = sorted(p.name for p in REPO.iterdir() if p.is_file())
    assert root_files == ["ABSTRACT.md", "FACTS.json", "SOURCE.md", "repo_audit.json"], root_files
    assert sorted(p.name for p in REPO.iterdir()) == ["ABSTRACT.md", "FACTS.json", "SOURCE.md", "repo_audit.json"]
    assert not (REPO / "code").exists()
    assert not (REPO / "commits.txt").exists() and not (REPO / "cpu_check_output.txt").exists()
    assert not any(REPO.rglob("__pycache__")) and not any(REPO.rglob("*.pyc")) and not any(REPO.rglob(".pytest_cache"))

    print("OK: TopoKin paper/HTML v1 contract check (CPU only).")
    print("  arXiv 2612.09675v1 (2026-12-06, cs.RO, no comments/journal ref, HTML 4 numbered tables (Tables I–IV)/6 figures (Figures 1–6), paper arXiv nonexclusive-distrib 1.0; Tongji University/NTU Singapore); no public repo/code/data/weights; snapshot root 4 metadata files only")
    print("  study (未实测): motion-vocabulary refinement + conflict-topology attention preserving SMART/CATK/TrafficBots; TopoKin-SMART WOMD RMM 0.7589 (+1.0%), Speed 0.3679 (+0.9%), TTC 0.8299 (-0.2%), minADE 1.3841 (-10.4%), highest-error quartile minADE -19.4%; reduced-data both RMM +0.75%/minADE -13.01%; CATK transfer RMM +0.9%/minADE -7.6%; zero-shot 6/8 JS improved")
    print("  CPU-only audit: no code to execute; no GPU/CUDA/CARLA/data/weights download; no caches; no CARLA/AD/fixed-rig6V/S5/LEAD; watchlist only for MATS background-traffic realism; not policy/teacher; does not change AlignDrive→SparseDriveV2→HiP-AD order, SafeDriveVLA fallback, or S5 LEAD/CaRL teacher route; 未实测")


if __name__ == "__main__":
    main()
