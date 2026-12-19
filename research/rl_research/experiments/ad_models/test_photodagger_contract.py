#!/usr/bin/env python3
"""CPU-only PhotoDAgger paper/HTML v1/GitHub search metadata contract check."""
from __future__ import annotations

import json
import sys
import warnings

sys.dont_write_bytecode = True
from pathlib import Path

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/photodagger")


def main() -> None:
    warnings.filterwarnings("ignore", category=SyntaxWarning)
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()

    assert d["model"].startswith("PhotoDAgger (On-Policy Distillation of Self-Play Driving Policies")
    assert d["title"] == "PhotoDAgger: On-Policy Distillation of Self-Play Driving Policies into End-to-End Planners via Render-to-Photo Feature Translation"
    assert d["arxiv"] == "2612.28250"
    ver = d["version"]
    assert "v1" in ver and "2026-12-17" in ver and "cs.RO primary + cs.CV" in ver
    assert "no comments/journal ref" in ver and "HTML 17 tables/7 figures" in ver
    assert "Tables 1-5 + S1-S12; Figures 1-4 + S1-S3" in ver and "PDF not downloaded" in ver
    assert "arXiv nonexclusive-distrib 1.0" in ver and "snapshot 4 metadata files only" in ver
    assert d["authors"] == ["Chihiro Noguchi", "Takaki Yamamoto"]
    aff = " ".join(d["affiliations"])
    assert "InfoTech, Toyota Motor Corporation" in aff and "chihiro_noguchi_aa" in aff and "takaki_yamamoto" in aff
    pp = d["project_page"]
    assert "No project page or own code/weights URL" in pp and "https://github.com/Emerge-Lab/PufferDrive" in pp
    assert "search 0 relevant matches" in pp and "2026-12-18" in pp and "snapshot 4 metadata files only" in pp
    assert "arXiv nonexclusive-distrib 1.0" in d["license"]["paper"]
    lic = d["license"]["repo"]
    assert "No public PhotoDAgger code/weights/checkpoint repo or LICENSE found" in lic
    assert "PufferDrive" in lic and "DrivoR" in lic and "DINOv2" in lic and "NAVSIM/nuPlan" in lic and "HUGSIM" in lic
    deps = d["license"]["deps"]
    assert "No code/requirements released" in deps and "GPUDrive/PufferDrive" in deps
    assert "~10^12 agent steps on 8 GPUs" in deps and "50M simulator steps at 210x126 then 25M at 434x252" in deps
    assert "40 epochs batch128 pairs" in deps and "5M steps" in deps and "8 worlds/GPU" in deps and "6 camera agents/world" in deps
    assert "no measured latency" in deps and "local host lacks GPU/CUDA/CARLA" in deps
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    w = d["weights"]["available"]
    assert "No public PhotoDAgger code/weights/checkpoints or trained student released" in w
    assert "DrivoR" in w and "DINOv2 ViT-S/14" in w and "HUGSIM" in w and "not downloaded" in w
    assert d["code"]["available"] is False and d["code"]["verified"] is False
    assert d["code"]["repo"] is None and d["code"]["commit"] is None
    rs = d["code"]["release_scope"]
    assert "No public PhotoDAgger code/weights repo or commit found" in rs
    assert "https://github.com/Emerge-Lab/PufferDrive" in rs and "no own code-release URL" in rs
    assert "snapshot 4 metadata files only" in rs and "no cpu_check_output.txt" in rs
    cc = d["code"]["cpu_check"]
    assert "4 metadata files only" in cc and "no code execution possible" in cc
    assert "no PhotoDAgger/GPUDrive/PufferDrive/DrivoR/HUGSIM/NAVSIM/GPU/CUDA/CARLA run" in cc
    assert "no __pycache__/.pyc/.pytest_cache" in cc

    assert audit["arxiv"] == "2612.28250v1" and audit["paper_date"] == "2026-12-17"
    assert audit["paper_tables"] == 17 and audit["paper_figures"] == 7
    assert audit["paper_html_tables"] == 17 and audit["paper_html_figures"] == 7
    assert audit["paper_license"] == "arXiv nonexclusive-distrib 1.0"
    assert audit["authors"] == d["authors"] and "InfoTech, Toyota Motor Corporation" in audit["affiliations"][0]
    assert "No project page/own code/weights URL" in audit["project_page"] and "search 0 relevant matches" in audit["project_page"]
    assert audit["repo_link"] is None and audit["repo_verified"] is False and audit["commit"] is None
    assert "No public PhotoDAgger code/weights repo found" in audit["repo_status"]
    assert "arXiv nonexclusive-distrib 1.0" in audit["repo_license"] and "PufferDrive" in audit["repo_license"]
    assert audit["weights_verified"] is False and audit["weights_downloaded"] is False
    assert audit["dataset_verified"] is False and audit["dataset_downloaded"] is False
    lc = audit["local_code_check"]
    assert "Snapshot 4 metadata files only" in lc and "no code/ or cpu_check_output.txt" in lc
    assert "no PhotoDAgger/GPUDrive/PufferDrive/DrivoR/HUGSIM/NAVSIM/GPU/CUDA/CARLA run" in lc and "no caches" in lc
    assert "2612.28250v1" in source and "2612.28250" in abstract
    assert "未实测" in source and "未实测" in abstract and "未实测" in audit["notes"]
    assert d["unmeasured"] == "未实测" and any("未实测" in n for n in d["notes"])
    assert "does not change" in source.lower() and "does not change" in abstract.lower()

    pipe = d["method"]["pipeline"]
    assert "privileged self-play driving teacher pi_T" in pipe and "camera-only student pi_S" in pipe
    assert "8 CARLA towns Town01-07/Town10HD" in pipe and "12 nuPlan tiles" in pipe and "512 parallel worlds" in pipe
    assert "1-150 vehicles" in pipe and "PPO" in pipe and "~10^12 agent steps" in pipe
    assert "4 cameras 434x252" in pipe and "DINOv2 ViT-S/14" in pipe and "LoRA rank32" in pipe
    assert "4x16 scene tokens width 256" in pipe and "64 trajectory proposals (8 poses over 4s)" in pipe
    assert "source token e_tau (teacher/human)" in pipe and "Four training cells" in pipe
    assert "Stage1 co-train" in pipe and "50M simulator steps at 210x126 +25M at 434x252" in pipe
    assert "Stage2 fit feature translator Phi" in pipe and "lambda_cyc=0.1, lambda_fun=1" in pipe and "batch128 pairs, 40 epochs" in pipe
    assert "Stage3 adapt planner/scorer for 5M simulator steps" in pipe and "Phi is discarded" in pipe
    ev = d["method"]["evaluation"]
    assert "HUGSIM closed-loop 345 scenarios" in ev and "NAVSIM navhard official EPDMS" in ev
    assert "575 student vehicles" in ev and "85k logged frames from nuPlan" in ev and "4 cameras" in ev
    assert "baselines BC, sim-only DAgger, Gigapixel-style feature alignment, RAP-style transfer" in ev
    assert "seeds vary stages 2-3 from one stage-1 run per model" in ev

    mr = d["metrics_results"]
    ds = mr["dataset"]
    assert "NAVSIM navtrain 85k logged frames" in ds and "HUGSIM 345 scenarios" in ds and "575 student vehicles" in ds
    assert "~10^12 agent steps" in ds and "no CARLA0.9.16/B2D0.0.4/fixed-rig6V/S5/LEAD" in ds
    t1 = mr["table1_main_results"]
    assert "BC 0.322±0.007/0.431±0.006/42.9±1.0/52.3±0.9" in t1
    assert "Gigapixel-style 0.320±0.018/0.434±0.016/41.7±0.6/54.4±0.4" in t1
    assert "RAP-style 0.310±0.004/0.415±0.003/45.1±0.5/54.7±0.4" in t1
    assert "PhotoDAgger (token + Phi, human token at eval) 0.408±0.005/0.498±0.006/44.8±0.3/56.9±0.8" in t1
    assert "+0.086 over BC" in t1 and "+0.088 vs Gigapixel-style" in t1 and "+0.098 vs RAP-style" in t1
    assert "translator without token drops EPDMS -2.9" in t1
    t2 = mr["table2_navhard_subscores"]
    assert "BC 0.983/0.941/0.976/0.808/0.689/42.9" in t2
    assert "PhotoDAgger human 0.979/0.945/0.979/0.755/0.545/44.8" in t2
    assert "PhotoDAgger teacher 0.956/0.829/0.941/0.822/0.424/32.7" in t2
    t3 = mr["table3_translator_ablation"]
    assert "no Phi 0.334±0.014/0.426/45.0±0.6" in t3 and "L_reg only 0.384±0.004/0.477/44.4±0.9" in t3
    assert "ours (all losses, fixed Phi) 0.408±0.005/0.498/44.8±0.3" in t3
    assert "ours unfrozen 0.337±0.015/0.408/44.9±0.4" in t3 and "ours logged" in t3 and "0.276±0.010/0.332/43.8±0.3" in t3
    t4 = mr["table4_planner_token_effect"]
    assert "regression planner none +0.056±0.010/-3.9±0.4" in t4 and "human +0.020±0.008/+1.2±0.8" in t4
    assert "scoring planner none +0.047±0.013/-2.9±1.0" in t4 and "human +0.074±0.020/-0.2±0.7" in t4
    assert "teacher +0.076±0.002/-12.2±1.7" in t4
    t5 = mr["table5_photo_vs_render"]
    assert "0.69m (no token w/o Phi)" in t5 and "0.67 (token w/o Phi)" in t5
    assert "0.43m w/o Phi ->1.07m w/Phi" in t5 and "Spearman 0.83/0.81/0.82/0.82" in t5
    assert "linear probe still separates render/photo 1.00" in t5
    sup = mr["tables_s1_s12"]
    assert "DrivoR 0.357/48.3" in sup and "Gigapixel-DrivoR 0.385/50.1" in sup
    assert "434x252 vs BC 1148x672" in sup and "not evaluation of originals in own setting" in sup
    assert "shared 4.9/4.2 vs separate 159/291" in sup
    assert "teacher path at human pace scores 42.0" in sup and "human path at teacher pace 33.2" in sup
    assert "PhotoDAgger human token completion80.0/collision11.3/offroad19.3/score49.4" in sup
    assert "self-play teacher 97.2/3.5/4.5/89.2" in sup
    lim = mr["limitations"]
    assert "Phi defined on fixed image encoder" in lim and "joint training of encoder+Phi left open" in lim
    assert "supervised only on logged states" in lim and "one stage-1 run per model" in lim
    assert "self-play teacher not human-like" in lim and "controlled-setting only" in lim
    assert "simulator closed-loop still far below self-play teacher" in lim and "no real-car/on-road" in lim
    assert "no code/weights/LICENSE" in lim and "no CARLA0.9.16/B2D0.0.4" in lim and "未实测" in lim

    ca = d["code_audit"]
    assert "No public PhotoDAgger repo/commit/project page found" in ca["repo_check"]
    assert "https://github.com/Emerge-Lab/PufferDrive" in ca["repo_check"] and "search 0 relevant matches" in ca["repo_check"]
    assert ca["contents"].startswith("Snapshot 4 metadata files only")
    assert "no code/, no cpu_check_output.txt, no commits.txt" in ca["contents"]
    tr = ca["tests_runtime"]
    assert "4 metadata files only" in tr and "no code available to run" in tr
    assert "no PhotoDAgger/GPUDrive/PufferDrive/DrivoR/HUGSIM/NAVSIM/GPU/CUDA/CARLA run" in tr
    assert "no __pycache__/.pyc/.pytest_cache" in tr
    ln = ca["license_note"]
    assert "arXiv nonexclusive-distrib 1.0" in ln and "no own code/weights repo or LICENSE" in ln
    assert "PufferDrive/GPUDrive" in ln and "DrivoR" in ln

    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False and comp["b2d_eval"] is False
    assert comp["carla_eval"] is False and comp["work_zone"] is False and comp["code_available"] is False
    assert comp["weights_downloaded"] is False and comp["s5_relevant"] is False and comp["s7_candidate"] is False
    assert "No public code, weights, or trained student released" in comp["blockers"][0]
    assert "no LICENSE" in comp["blockers"][0]
    assert "4 cameras 434x252" in comp["blockers"][1] and "not S7 fixed-rig 6V+5 radar/LiDAR" in comp["blockers"][1]
    assert "not CARLA0.9.16/B2D0.0.4" in comp["blockers"][1]
    assert "~10^12 PPO agent steps" in comp["blockers"][2] and "8 GPUs" in comp["blockers"][2]
    assert "HUGSIM 345 3DGS scenarios" in comp["blockers"][3] and "no measured latency" in comp["blockers"][3]
    assert "未实测" in comp["blockers"][3]
    assert "watchlist only" in comp["s7_role"].lower() and "does not change" in comp["s7_role"].lower()
    assert "watchlist only" in comp["s5_relation"].lower()

    root_files = sorted(p.name for p in REPO.iterdir() if p.is_file())
    assert root_files == ["ABSTRACT.md", "FACTS.json", "SOURCE.md", "repo_audit.json"], root_files
    assert sorted(p.name for p in REPO.iterdir()) == root_files
    assert not (REPO / "code").exists() and not (REPO / "cpu_check_output.txt").exists() and not (REPO / "commits.txt").exists()
    assert not any(REPO.rglob("__pycache__")) and not any(REPO.rglob("*.pyc")) and not any(REPO.rglob(".pytest_cache"))

    print("OK: PhotoDAgger paper/HTML v1/GitHub search metadata contract check (CPU only).")
    print("  arXiv 2612.28250v1 (2026-12-17, cs.RO+cs.CV, no comments/journal ref, HTML 17 tables/7 figures, PDF not downloaded, paper arXiv nonexclusive-distrib 1.0; 2 authors Chihiro Noguchi and Takaki Yamamoto, InfoTech Toyota Motor Corporation)")
    print("  code/weights: no project page or own code/weights URL; only external PufferDrive https://github.com/Emerge-Lab/PufferDrive; GitHub exact-title/PhotoDAgger search 0 relevant matches on 2026-12-18; snapshot 4 metadata files only (no code/, cpu_check_output.txt, commits.txt); no code/weights/data/PDF downloaded")
    print("  method: privileged self-play PPO teacher in GPUDrive/PufferDrive ~10^12 agent steps (8 CARLA towns + 12 nuPlan tiles, 512 worlds, up to 150 vehicles) -> camera-only DrivoR scoring student (4 cameras 434x252, frozen DINOv2 ViT-S/14 + LoRA rank32, 4x16 tokens width 256, 64 proposals x8 poses/4s, PDM scorer); stage1 co-train 50M@210x126 + 25M@434x252 on 4 cells, stage2 render->photo translator Phi+Phi^-1 40 epochs batch128 pairs (L_reg+lambda_cyc L_cyc+lambda_fun L_fun), stage3 planner 5M steps with fixed Phi only on student's own rendered rollouts; Phi discarded at deployment; source token teacher/human added to ego query, human token at deployment")
    print("  results (paper HTML v1, 未实测): Table 1 HUGSIM-345 HD/RC PhotoDAgger 0.408±0.005/0.498±0.006 vs BC 0.322/0.431, Gigapixel-style 0.320/0.434, RAP-style 0.310/0.415, sim-only 0.184/0.361; NAVSIM navhard EPDMS 44.8±0.3 vs BC 42.9±1.0, RAP-style 45.1±0.5, Gigapixel-style 41.7; Table 2 human-token navhard NC .979/DAC .945/TTC .979/EP .755/2FC .545 vs teacher-token 32.7 EPDMS; Table 3 no Phi 0.334, L_reg-only 0.384, ours 0.408, unfrozen 0.337, logged 0.276; Table 4 scoring planner human token +0.074 HUGSIM/-0.2 navhard; Table 5 photo-vs-render 0.67m, teacher token photo shift 0.43->1.07m; Tables S1-S12 incl controlled baseline differences (434x252 vs 1148x672/1024x576), teacher path at human pace 42.0, simulator closed loop 575 vehicles PhotoDAgger human score49.4, teacher-token score55.1 vs self-play teacher score89.2/completion97.2")
    print("  caveats: no code/weights/License; baselines re-implemented inside student architecture and authors warn comparisons are controlled-setting only, not evaluations of originals; Phi fixed encoder/refit, logged-state extrapolation, one stage-1 run per token comparison, teacher not human-like pace, no real-car; no CARLA0.9.16/B2D0.0.4/fixed-rig6V/S5/LEAD; S7/S5 self-play distillation/render-to-photo feature translation watchlist; not policy/teacher; does not change AlignDrive->SparseDriveV2->HiP-AD order, SafeDriveVLA fallback, or S5 LEAD/CaRL teacher route; 未实测")


if __name__ == "__main__":
    main()
