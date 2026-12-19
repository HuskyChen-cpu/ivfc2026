#!/usr/bin/env python3
"""CPU-only LCEM paper/HTML v1/GitHub search metadata contract check."""
from __future__ import annotations

import json
import sys
import warnings

sys.dont_write_bytecode = True
from pathlib import Path

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/lcem")


def main() -> None:
    warnings.filterwarnings("ignore", category=SyntaxWarning)
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()

    assert d["model"].startswith("LCEM (Learned Cross-Entropy Method structured continuous-action driving policy")
    assert d["title"] == "Can Policy Structure Compensate for Simplified Training Environments in Autonomous Driving?"
    assert d["arxiv"] == "2612.02001"
    ver = d["version"]
    assert "v1" in ver and "2026-12-01" in ver and "cs.RO" in ver and "no comments field" in ver
    assert "HTML 17 tables/15 figures (Tables I-X + XI-XVII; Figs. 1-15)" in ver
    assert "arXiv nonexclusive-distrib 1.0" in ver and "PDF not downloaded" in ver
    assert "https://github.com/cisimon7/LCEM-Autonomous-Driving" in ver and "HTTP 404 on 2026-12-18" in ver
    assert "GitHub searches total_count 0" in ver and "snapshot 4 metadata files only" in ver
    assert d["authors"] == ["Simon Idoko", "Arun Kumar Singh"]
    aff = " ".join(d["affiliations"])
    assert "University of Tartu, Estonia" in aff and "cisimon7@gmail.com" in aff and "arun.singh@ut.ee" in aff
    assert "PSG753" in aff and "TEM-TA101" in aff
    pp = d["project_page"]
    assert "No project page" in pp and "https://github.com/cisimon7/LCEM-Autonomous-Driving" in pp
    assert "HTTP 404 on 2026-12-18" in pp and "total_count 0" in pp and "snapshot 4 metadata files only" in pp
    assert "arXiv nonexclusive-distrib 1.0" in d["license"]["paper"]
    lic = d["license"]["repo"]
    assert "No public LCEM code/weights/data repo or LICENSE found" in lic and "claimed URL HTTP 404" in lic
    assert "CARLA 0.9.15" in lic and "PDM-Lite" in lic and "Think2Drive" in lic
    deps = d["license"]["deps"]
    assert "No LCEM code/requirements/weights released" in deps and "JAX/Equinox" in deps
    assert "CARLA 0.9.15 Longest6 v2" in deps and "lacks GPU/CUDA/JAX/CARLA" in deps
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    assert "No LCEM weights/checkpoints released" in d["weights"]["available"] and "HTTP 404" in d["weights"]["available"]
    assert d["code"]["available"] is False and d["code"]["verified"] is False
    assert d["code"]["repo"] is None and d["code"]["commit"] is None
    rs = d["code"]["release_scope"]
    assert "No public LCEM code/weights repo found" in rs
    assert "https://github.com/cisimon7/LCEM-Autonomous-Driving returned HTTP 404/API 404 on 2026-12-18" in rs
    assert "total_count 0" in rs and "snapshot 4 metadata files only" in rs and "no cpu_check_output.txt" in rs
    cc = d["code"]["cpu_check"]
    assert "4 metadata files only" in cc and "no code execution possible" in cc
    assert "no LCEM/CARLA/JAX/GPU run" in cc and "no __pycache__/.pyc/.pytest_cache" in cc

    assert audit["arxiv"] == "2612.02001v1" and audit["paper_date"] == "2026-12-01"
    assert audit["paper_tables"] == 17 and audit["paper_figures"] == 15
    assert audit["paper_html_tables"] == 17 and audit["paper_html_figures"] == 15
    assert audit["paper_license"] == "arXiv nonexclusive-distrib 1.0"
    assert "No comments field" in audit["paper_comments"]
    assert audit["authors"] == d["authors"] and "University of Tartu" in " ".join(audit["affiliations"])
    assert audit["repo_link"] is None and audit["repo_verified"] is False and audit["commit"] is None
    assert "returned HTTP 404" in audit["repo_status"] and "4 metadata files only" in audit["repo_status"]
    assert "No public LCEM repo/weights/data or LICENSE" in audit["repo_license"]
    assert audit["weights_verified"] is False and audit["weights_downloaded"] is False
    assert audit["dataset_verified"] is False and audit["dataset_downloaded"] is False
    lc = audit["local_code_check"]
    assert "Snapshot 4 metadata files only" in lc and "no code/ or cpu_check_output.txt/commits.txt" in lc
    assert "no LCEM/CARLA/JAX/GPU run" in lc and "test_lcem_contract.py passes" in lc
    assert "2612.02001v1" in source and "2612.02001" in abstract
    assert "未实测" in source and "未实测" in abstract and "未实测" in audit["notes"]
    assert d["unmeasured"] == "未实测" and any("未实测" in n for n in d["notes"])
    assert "does not change" in source.lower() and "does not change" in abstract.lower()

    pipe = d["method"]["pipeline"]
    assert "structured continuous-action driving policy modeled as a learned trajectory optimizer" in pipe
    assert "H=60 steps (6 s at 10 Hz)" in pipe and "latent-space CEM" in pipe
    assert "eight cost terms" in pipe and "lane corridor, collision, control magnitude" in pipe
    assert "Stage 1 CVAE" in pipe and "Stage 2 freezes encoder/decoder" in pipe
    assert "R_z (latent, 7,432 params)" in pipe and "R_u (control, 9,896 params)" in pipe and "R_cost (cost, 6,788 params)" in pipe
    assert "24,116 residual entries" in pipe and "one deployed member has 477,560 params" in pipe and "1,432,680 params" in pipe
    assert "straight roads only" in pipe and "3,740 collision-filtered episodes -> 1.18M samples" in pipe
    assert "428,000 env steps/s" in pipe and "512 envs" in pipe and "RTX 5090" in pipe
    assert "69,276 ARS iterations" in pipe and "104,646 and 125,584" in pipe and "39,737 iterations" in pipe
    ev = d["method"]["evaluation"]
    assert "Zero-shot transfer without CARLA fine-tuning to CARLA 0.9.15" in ev
    assert "Longest6 v2" in ev and "dynamic" in ev and "static" in ev
    assert "PDM-Lite" in ev and "CaRL v1.1" in ev and "Think2Drive" in ev and "Frenet-to-world" in ev

    mr = d["metrics_results"]
    assert "CARLA 0.9.15" in mr["dataset"] and "Longest6 v2" in mr["dataset"] and "未实测" in mr["dataset"]
    l6 = mr["longest6_v2"]
    assert "LCEM ensemble 61±2%/91±2%/0.03/0.35/1.35/28 ms" in l6
    assert "PDM-Lite 73/100%/0.00/0.18/7.67/9 ms" in l6 and "CaRL 73/83%/0.01/0.17/1.67/5 ms" in l6
    assert "PlanT 62±2/96±2%/0.07/0.43/3.18/18 ms" in l6 and "Think2Drive 7±1/39±19%/0.97/2.55/18.05/6 ms" in l6
    assert "DS 61±2->68±4, RC 91±2->98±1%" in l6
    dyn = mr["custom_dynamic"]
    assert "LCEM ensemble 77±5 DS/86±3% RC/Ped 0.00/Veh 0.09/21.41 ms" in dyn
    assert "PDM-Lite 61±7/77±8%/0.01/0.29/14.09 ms" in dyn and "PlanT 48±4/67±4%/0.14/0.17/28.40 ms" in dyn
    assert "CaRL 57±3/83±4%/0.04/0.96/4.97 ms" in dyn
    assert "clean success: lcem 60.19% vs pdm-lite 42.59%, plant 27.78%, carl 16.67%" in dyn.lower()
    assert "0.19 per km" in dyn and "104/69/1.05" in dyn
    st = mr["custom_static"]
    assert "LCEM ensemble 99±1 DS/99±1% RC/Veh 0.00/21.41 ms" in st
    assert "PDM-Lite 74±3/76±3%/0.13/7.93 ms" in st and "CaRL 26±5/27±4%/0.23/3.85 ms" in st
    assert "90.74%" in st and "48.15%" in st and "5.56%" in st
    ab = mr["ablations"]
    assert "IL-only DS 31±1/RC 40±3%" in ab and "ensemble 61±2/91±2" in ab
    assert "unstructured" in ab.lower() and "DS 8±0/RC 14±0%" in ab and "103/108" in ab
    assert "2.93 m/s^2" in ab and "5.07" in ab and "1.28 rad/100m" in ab
    lim = mr["limitations"]
    assert "sensitive to abrupt reference-line geometry" in lim and "privileged scene information" in lim
    assert "Longest6 v2 DS 61 remains 12 points below PDM-Lite/CaRL 73" in lim
    assert "claimed code URL HTTP 404 and GitHub search total_count 0" in lim
    assert "no CARLA 0.9.16/B2D/fixed-rig 6V/S5/LEAD" in lim and "未实测" in lim

    ca = d["code_audit"]
    assert "Paper claims https://github.com/cisimon7/LCEM-Autonomous-Driving" in ca["repo_check"]
    assert "HTTP 404 on 2026-12-18" in ca["repo_check"] and "total_count 0" in ca["repo_check"]
    assert "Snapshot 4 metadata files only" in ca["contents"]
    assert "4 metadata files only" in ca["tests_runtime"] and "no LCEM/CARLA/JAX/GPU run" in ca["tests_runtime"]
    assert "no __pycache__/.pyc/.pytest_cache" in ca["tests_runtime"]
    assert "Paper arXiv nonexclusive-distrib 1.0; no public LCEM repo/code/weights/data or LICENSE" in ca["license_note"]

    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False and comp["b2d_eval"] is False
    assert comp["carla_eval"] is False and comp["work_zone"] is False and comp["code_available"] is False
    assert comp["weights_downloaded"] is False and comp["s5_relevant"] is False and comp["s7_candidate"] is False
    assert "No public LCEM code/weights/data repo or LICENSE" in comp["blockers"][0]
    assert "Privileged scene inputs only" in comp["blockers"][1] and "no camera/LiDAR/radar/occupancy" in comp["blockers"][1]
    assert "custom straight-road JAX/Equinox simulator" in comp["blockers"][2]
    assert "no CARLA0.9.16/Bench2Drive/fixed-rig6V/S5/LEAD" in comp["blockers"][2]
    assert "Longest6 v2 DS 61 below PDM-Lite/CaRL 73" in comp["blockers"][3]
    assert "all results 未实测" in comp["blockers"][3]
    assert "watchlist only" in comp["s7_role"].lower() and "does not change" in comp["s7_role"].lower()
    assert "AlignDrive→SparseDriveV2→HiP-AD order" in comp["s7_role"] and "SafeDriveVLA fallback" in comp["s7_role"]
    assert "S5 LEAD/CaRL teacher route" in comp["s7_role"]
    assert "watchlist only" in comp["s5_relation"].lower()

    root_files = sorted(p.name for p in REPO.iterdir() if p.is_file())
    assert root_files == ["ABSTRACT.md", "FACTS.json", "SOURCE.md", "repo_audit.json"], root_files
    assert sorted(p.name for p in REPO.iterdir()) == root_files
    assert not (REPO / "code").exists() and not (REPO / "cpu_check_output.txt").exists() and not (REPO / "commits.txt").exists()
    assert not any(REPO.rglob("__pycache__")) and not any(REPO.rglob("*.pyc")) and not any(REPO.rglob(".pytest_cache"))

    print("OK: LCEM paper/HTML v1/GitHub search metadata contract check (CPU only).")
    print("  arXiv 2612.02001v1 (2026-12-01, cs.RO, no comments, no journal ref, HTML 17 tables/15 figures, PDF not downloaded, paper arXiv nonexclusive-distrib 1.0; 2 authors Simon Idoko/Arun Kumar Singh, University of Tartu; claimed GitHub https://github.com/cisimon7/LCEM-Autonomous-Driving HTTP 404 and GitHub searches total_count 0; snapshot 4 metadata files only)")
    print("  method/paper (未实测): LCEM = learned latent-space CEM trajectory optimizer (H=60/6s@10Hz, 8 cost terms, soft temperature 10->1); Stage 1 CVAE trajectory representation, Stage 2 frozen E/D + unrolled differentiable CEM cost learning; ARS residual RL (R_z 7,432/R_u 9,896/R_cost 6,788; 24,116 entries; 477,560 params/member; 1,432,680 3-member ensemble); privileged actor/lane inputs only; straight-road JAX/Equinox simulator (3,740 episodes/1.18M samples; 512 envs 428k env steps/s RTX5090); zero-shot CARLA 0.9.15 Longest6 v2 + custom dynamic/static; Frenet-to-world reference-line smoothing")
    print("  results (paper HTML v1, 未实测): Longest6 v2 LCEM ensemble DS 61±2/RC 91±2%/Ped 0.03/Veh 0.35/MS 1.35/28ms (smoothed reference 68±4/98±1%) vs PDM-Lite 73/100/0.00/0.18/7.67/9ms, CaRL 73/83/0.01/0.17/1.67/5ms, PlanT 62±2/96±2/0.07/0.43/3.18/18ms, Roach 22±14/77±19/0.45/2.42/7.12/7ms, Think2Drive 7±1/39±19/0.97/2.55/18.05/6ms; dynamic 77±5/86±3%/0.00/0.09/21.41ms (clean 60.19%; lane departures 0.19/km vs CaRL 1.05); static 99±1/99±1%/0.00/21.41ms (clean 90.74%); unstructured uniform-average 8±0/14±0% vs Conservative 60±4/89±1")
    print("  CPU/dispatch: 4 metadata files only; no code available to run; no LCEM/CARLA/JAX/GPU run; no caches; test_lcem_contract.py passes")
    print("  caveats: claimed code URL 404/no public code/weights/data/LICENSE; privileged inputs only (no sensors); Longest6 v2 12 DS below PDM-Lite/CaRL and Veh 0.35 vs 0.18/0.17; sensitive to reference geometry and IDM/MOBIL-vs-CARLA traffic mismatch; no CARLA0.9.16/B2D/fixed-rig6V/S5/LEAD; S7/S5 policy-structure/simplified-simulator transfer watchlist; not policy/teacher; does not change AlignDrive→SparseDriveV2→HiP-AD order, SafeDriveVLA fallback, or S5 LEAD/CaRL teacher route; 未实测")


if __name__ == "__main__":
    main()
