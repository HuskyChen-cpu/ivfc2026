#!/usr/bin/env python3
"""CPU-only RIDE paper/HTML v1/GitHub search metadata contract check."""
from __future__ import annotations

import json
import sys
import warnings

sys.dont_write_bytecode = True
from pathlib import Path

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/ride")


def main() -> None:
    warnings.filterwarnings("ignore", category=SyntaxWarning)
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()

    assert d["model"].startswith("RIDE (Reasoning Internalization through Distillation for Efficient Driving")
    assert d["title"] == "Reason Slowly, Drive Fast: Distilling Explicit Reasoning into Latent Tokens for End-to-End Driving"
    assert d["arxiv"] == "2612.07060"
    ver = d["version"]
    assert "v1" in ver and "2026-12-04" in ver and "cs.CV primary + cs.AI + cs.CL + cs.LG" in ver
    assert "no comments/journal ref" in ver and "HTML 5 tables/3 figures" in ver
    assert "PDF not downloaded" in ver and "arXiv nonexclusive-distrib 1.0" in ver
    assert "no project page/own code or weights URL" in ver and "no code-release statement" in ver
    assert "GitHub exact-title/RIDE latent decision token searches 0" in ver and "snapshot 4 metadata files only" in ver
    assert d["authors"] == ["Yifeng Xiong", "Chenxi Lin", "Feng Qiao", "Wei Liu", "Yikai Wang", "Xiaohui Xie", "Xianming Liu", "Hang Zhang"]
    aff = " ".join(d["affiliations"])
    assert "University of California, Irvine" in aff and "XPeng Motors" in aff and "Waymo LLC" in aff
    assert "Washington University in St. Louis" in aff and "Work done at XPeng Motors" in aff
    assert "HTML does not print emails or corresponding author" in aff
    pp = d["project_page"]
    assert "No project page or own code/weights URL" in pp and "paper states no code release" in pp
    assert "Qwen3-VL-2B-Instruct" in pp and "no URL" in pp and "total_count 0 on 2026-12-18" in pp
    assert "snapshot 4 metadata files only" in pp
    assert "arXiv nonexclusive-distrib 1.0" in d["license"]["paper"]
    lic = d["license"]["repo"]
    assert "No public RIDE code/weights repo or LICENSE found" in lic and "no code-release statement" in lic
    assert "WOD-E2E/Waymo" in lic and "Qwen3-VL-2B-Instruct/Qwen3.5" in lic
    deps = d["license"]["deps"]
    assert "No RIDE code/requirements/weights released" in deps and "44,896 samples" in deps
    assert "slow 14 epochs/fast 6 epochs on 8xH800" in deps and "RL 40 epochs on 1xH800" in deps
    assert "RTX PRO 6000 Blackwell" in deps and "local host lacks GPU/CUDA/CARLA" in deps
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    w = d["weights"]["available"]
    assert "No RIDE checkpoints/weights released" in w and "Qwen3-VL-2B-Instruct" in w
    assert "not pretrained on WOD-E2E" in w and "not downloaded" in w
    assert d["code"]["available"] is False and d["code"]["verified"] is False
    assert d["code"]["repo"] is None and d["code"]["commit"] is None
    rs = d["code"]["release_scope"]
    assert "No public RIDE code/weights repo or commit found" in rs and "no code-release statement" in rs
    assert "total_count 0 on 2026-12-18" in rs and "snapshot 4 metadata files only" in rs
    assert "no cpu_check_output.txt" in rs
    cc = d["code"]["cpu_check"]
    assert "4 metadata files only" in cc and "no code execution possible" in cc
    assert "no RIDE/Qwen3-VL/WOD-E2E/GPU/CUDA/CARLA run" in cc and "no __pycache__/.pyc/.pytest_cache" in cc

    assert audit["arxiv"] == "2612.07060v1" and audit["paper_date"] == "2026-12-04"
    assert audit["paper_tables"] == 5 and audit["paper_figures"] == 3
    assert audit["paper_html_tables"] == 5 and audit["paper_html_figures"] == 3
    assert audit["paper_license"] == "arXiv nonexclusive-distrib 1.0"
    assert "No comments field" in audit["paper_comments"] and "cs.CV + cs.AI + cs.CL + cs.LG" in audit["paper_venue"]
    assert audit["authors"] == d["authors"] and "XPeng Motors" in " ".join(audit["affiliations"])
    assert "No project page or own code/weights URL" in audit["project_page"]
    assert "total_count 0 on 2026-12-18" in audit["project_page"]
    assert audit["repo_link"] is None and audit["repo_verified"] is False and audit["commit"] is None
    assert "No public RIDE code/weights repo found" in audit["repo_status"]
    assert "arXiv nonexclusive-distrib 1.0" in audit["repo_license"] and "WOD-E2E/Waymo" in audit["repo_license"]
    assert audit["weights_verified"] is False and audit["weights_downloaded"] is False
    assert audit["dataset_verified"] is False and audit["dataset_downloaded"] is False
    lc = audit["local_code_check"]
    assert "Snapshot 4 metadata files only" in lc and "no code/ or cpu_check_output.txt/commits.txt" in lc
    assert "no RIDE/Qwen3-VL/WOD-E2E/GPU/CUDA/CARLA run" in lc and "no caches" in lc
    assert "2612.07060v1" in source and "2612.07060" in abstract
    assert "未实测" in source and "未实测" in abstract and "未实测" in audit["notes"]
    assert d["unmeasured"] == "未实测" and any("未实测" in n for n in d["notes"])
    assert "does not change" in source.lower() and "does not change" in abstract.lower()

    pipe = d["method"]["pipeline"]
    assert "end-to-end driving" in pipe and "six current-frame cameras" in pipe and "no LiDAR/radar" in pipe
    assert "3,008 visual tokens/sample" in pipe and "Qwen3-VL-2B" in pipe
    assert "K=6 learnable latent token embeddings" in pipe and "R^{6x2048}" in pipe
    assert "9 behavior categories" in pipe and "3 residual FiLM blocks" in pipe and "8 deterministic Euler steps" in pipe
    assert "gradient firewall" in pipe and "p=0.35" in pipe and "8 differentiable Euler steps" in pipe
    assert "G=8 stochastic trajectories" in pipe and "416 of 478 rater-labeled val frames" in pipe
    assert "40 epochs 1xH800" in pipe and "group-normalized policy-gradient" in pipe
    ev = d["method"]["evaluation"]
    assert "WOD-E2E" in ev and "offline trajectory benchmark" in ev and "not CARLA/closed-loop" in ev
    assert "RFS against three human-rated reference trajectories" in ev and "ADE@3s and ADE@5s" in ev
    assert "RTX PRO 6000 Blackwell" in ev and "230 WOD-E2E test frames" in ev
    assert "no CARLA/B2D/NAVSIM/closed-loop evaluation" in ev

    mr = d["metrics_results"]
    ds = mr["dataset"]
    assert "44,896 training samples" in ds and "2,299" in ds and "478 rater-labeled" in ds
    assert "230 test frames" in ds and "未实测" in ds
    t1 = mr["table1_wode2e"]
    assert "RIDE Qwen3-VL 2B 1/103.2±0.8 ms/1.1609/2.6316/8.0163" in t1
    assert "DriveMA Qwen3.5 2B 76/582.3±21.5 ms/1.1631/2.6620/8.0748" in t1
    assert "Qwen-Drive-1.0-RL Qwen3.5 4B 20/441.0±29.7 ms/1.1900/2.6700/7.9100" in t1
    assert "AutoVLA Qwen2.5-VL 3B 45/330.0±0.2 ms/1.3507/2.9580/7.5566" in t1
    assert "2.6 ms preprocess + 97.4 ms VLM + 2.4 ms canonical decoder + 0.8 ms flow head" in t1
    cat = mr["table1_category_rfs"]
    assert "RIDE category-wise RFS" in cat and "Spotlight 7.1897/Constr. 8.4547" in cat
    assert "DriveMA 7.2635/8.5954" in cat
    t2 = mr["table2_ablation"]
    assert "Full RIDE 8.026" in t2 and "meta-action-only reasoning input 7.911" in t2
    assert "no canonical supervision 7.969" in t2 and "alignment-free transfer 7.713" in t2
    assert "independent fast-path initialization 7.277" in t2 and "no gradient firewall 7.970" in t2
    assert "SFT with canonical supervision 7.840" in t2 and "trajectory-only SFT 7.793" in t2
    t3 = mr["table3_oracle"]
    assert "8.079" in t3 and "8.026" in t3 and "gap 0.053" in t3
    lim = mr["limitations"]
    assert "leaderboard has higher-RFS entries" in lim and "only WOD-E2E evaluated" in lim
    assert "no NAVSIM/closed-loop/Bench2Drive" in lim and "62 validation frames" in lim
    assert "offline VLM reasoning generation" in lim and "no code/weights release" in lim
    assert "WOD-E2E 6-camera open-loop benchmark" in lim and "no LiDAR/radar" in lim
    assert "103.2 ms measured on RTX PRO 6000 Blackwell" in lim and "未实测" in lim

    ca = d["code_audit"]
    assert "No public RIDE code/weights repo or project page found" in ca["repo_check"]
    assert "no code-release statement" in ca["repo_check"] and "total_count 0 on 2026-12-18" in ca["repo_check"]
    assert ca["contents"].startswith("Snapshot 4 metadata files only")
    assert "no code/, no cpu_check_output.txt, no commits.txt" in ca["contents"]
    tr = ca["tests_runtime"]
    assert "4 metadata files only" in tr and "no code available to run" in tr
    assert "no RIDE/Qwen3-VL/WOD-E2E/GPU/CUDA/CARLA run" in tr and "no __pycache__/.pyc/.pytest_cache" in tr
    ln = ca["license_note"]
    assert "arXiv nonexclusive-distrib 1.0" in ln and "no RIDE code/weights repo or LICENSE" in ln
    assert "WOD-E2E/Waymo" in ln and "Qwen3-VL-2B-Instruct/Qwen3.5/checkpoint" in ln

    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False and comp["b2d_eval"] is False
    assert comp["carla_eval"] is False and comp["work_zone"] is False and comp["code_available"] is False
    assert comp["weights_downloaded"] is False and comp["s5_relevant"] is False and comp["s7_candidate"] is False
    assert "No public RIDE code/weights repo or LICENSE" in comp["blockers"][0] and "no code-release statement" in comp["blockers"][0]
    assert "WOD-E2E offline/global 6-camera Waymo-rig benchmark" in comp["blockers"][1]
    assert "not CARLA 0.9.15/0.9.16/Bench2Drive/CARLA closed-loop" in comp["blockers"][1]
    assert "not fixed-rig 6V+5 radar/LiDAR" in comp["blockers"][1] and "no LiDAR/radar" in comp["blockers"][1]
    assert "Qwen3-VL-2B driving-pretrained checkpoint (no URL)" in comp["blockers"][2]
    assert "offline VLM reasoning generator + independent verifier VLM" in comp["blockers"][2]
    assert "103.2 ms on RTX PRO 6000 Blackwell" in comp["blockers"][2]
    assert "62 val frames" in comp["blockers"][3] and "未实测" in comp["blockers"][3]
    assert "watchlist only" in comp["s7_role"].lower() and "does not change" in comp["s7_role"].lower()
    assert "AlignDrive→SparseDriveV2→HiP-AD order" in comp["s7_role"] and "SafeDriveVLA fallback" in comp["s7_role"]
    assert "S5 LEAD/CaRL teacher route" in comp["s7_role"]
    assert "watchlist only" in comp["s5_relation"].lower()

    root_files = sorted(p.name for p in REPO.iterdir() if p.is_file())
    assert root_files == ["ABSTRACT.md", "FACTS.json", "SOURCE.md", "repo_audit.json"], root_files
    assert sorted(p.name for p in REPO.iterdir()) == root_files
    assert not (REPO / "code").exists() and not (REPO / "cpu_check_output.txt").exists() and not (REPO / "commits.txt").exists()
    assert not any(REPO.rglob("__pycache__")) and not any(REPO.rglob("*.pyc")) and not any(REPO.rglob(".pytest_cache"))

    print("OK: RIDE paper/HTML v1/GitHub search metadata contract check (CPU only).")
    print("  arXiv 2612.07060v1 (2026-12-04, cs.CV+cs.AI+cs.CL+cs.LG, no comments/journal ref, HTML 5 tables/3 figures, PDF not downloaded, paper arXiv nonexclusive-distrib 1.0; 8 authors UC Irvine/XPeng Motors/Waymo/Washington University in St. Louis; no project page/own code/weights URL, no code-release statement, GitHub searches 0; snapshot 4 metadata files only)")
    print("  method: WOD-E2E 6 current-frame cameras + ego history text + route nav command (~3,008 visual tokens); Qwen3-VL-2B; offline VLM reasoning traces verified by independent evidence+alignment VLM; slow path K=6 latent tokens (2048-d) + canonical decoder (2 layers/512/8 heads, 9 speed actions+unknown) + 3xFiLM flow head (10x2 accel+heading controls/5s, 8 Euler steps); fast path cosine alignment + canonical/consistency with gradient firewall; single serial VLM pass at inference; rater-feedback RL 416/62 val frames G=8 trajectories, 40 epochs 1xH800")
    print("  results (paper HTML v1, 未实测): WOD-E2E test RIDE 2B 1 pass 103.2±0.8 ms/ADE@3s 1.1609/ADE@5s 2.6316/RFS 8.0163 (2.6+97.4+2.4+0.8 ms breakdown, RTX PRO 6000 Blackwell, 230 frames); below DriveMA RFS 8.0748 (76 passes/582.3 ms); val ablation Full 8.026 vs SFT 7.840/trajectory-only 7.793/independent init 7.277/no firewall 7.970; oracle slow 8.079 vs fast 8.026")
    print("  caveats: WOD-E2E only (no NAVSIM/closed-loop/B2D), higher-RFS leaderboard entries lack public implementation/paper, 2B compact/limited tuning, offline reasoning+verifier cost, 62 post-RL val frames; no code/weights/License; 6-camera offline WOD-E2E not CARLA0.9.15/0.9.16/B2D/fixed-rig6V/S5/LEAD; no LiDAR/radar; S7/S5 latent decision-token/single-pass VLM efficiency watchlist; not policy/teacher; does not change AlignDrive→SparseDriveV2→HiP-AD order, SafeDriveVLA fallback, or S5 LEAD/CaRL teacher route; 未实测")


if __name__ == "__main__":
    main()
