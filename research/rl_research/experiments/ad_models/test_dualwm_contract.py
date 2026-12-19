#!/usr/bin/env python3
"""CPU-only DualWM paper/HTML v1 + official repo audit contract check."""
from __future__ import annotations

import json
import sys
import warnings

sys.dont_write_bytecode = True
from pathlib import Path

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/dualwm")
SHA = "4007b3e34d8f5e9250ce35257fcff324fc7d2182"


def main() -> None:
    warnings.filterwarnings("ignore", category=SyntaxWarning)
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()

    assert d["model"].startswith("DualWM: Feature-Space Planning and Video Generation from a Single Diffusion Network")
    assert d["title"] == "DualWM: Feature-Space Planning and Video Generation from a Single Diffusion Network"
    assert d["arxiv"] == "2612.29191"
    ver = d["version"]
    assert "v1" in ver and "2026-12-17" in ver and "cs.RO primary + cs.CV + cs.LG" in ver
    assert "42 pages (11 main + 31 supplementary), 13 figures, 44 tables. Project page: this https URL" in ver
    assert "HTML 44 tables/13 figures" in ver and "CC BY 4.0" in ver
    assert "official GitHub repo MIT commit" in ver and SHA in ver
    assert "snapshot root 6 + code/ 55 files/508,061B" in ver
    assert d["authors"] == ["Jai Bardhan", "Elizaveta Isianova", "Josef Sivic", "Vladimir Petrik"]
    aff = " ".join(d["affiliations"])
    assert "Czech Institute of Informatics, Robotics and Cybernetics" in aff and "Czech Technical University in Prague" in aff
    assert "no individual author emails" in aff
    pp = d["project_page"]
    assert "https://jaibardhan.com/dualwm/" in pp and "HTTP 200" in pp
    assert "https://github.com/Jai2500/dualwm" in pp and "MIT" in pp and "4 commits" in pp
    assert "https://huggingface.co/jaibrdhn/DualWM" in pp and "not downloaded/unverified" in pp
    assert "code/ 55 files/508,061B" in pp
    assert "CC BY 4.0" in d["license"]["paper"]
    assert "MIT" in d["license"]["repo"] and "LICENSE 1,075B" in d["license"]["repo"]
    assert "Stability AI Community License" in d["license"]["repo"] and "Ctrl-World MIT" in d["license"]["repo"]
    deps = d["license"]["deps"]
    assert "Python 3.12" in deps and "PyTorch 2.10.0" in deps and "diffusers 0.34.0" in deps and "transformers 4.57.6" in deps
    assert "8 GPUs" in deps and "missing torch/torchvision/diffusers/transformers/timm/einops/accelerate/safetensors" in deps
    assert "no GPU/CUDA/HF/DROID/CARLA run" in deps
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    assert "dualwm_3view_118k.safetensors" in d["weights"]["available"] and "not downloaded/unverified" in d["weights"]["available"]
    c = d["code"]
    assert c["available"] is True and c["verified"] is True
    assert c["repo"] == "https://github.com/Jai2500/dualwm" and c["commit"] == SHA
    rs = c["release_scope"]
    assert "MIT" in rs and "55 files/508,061B" in rs and "41 Python/5,615 lines" in rs and "uv.lock 181,069B" in rs
    assert "no weights/data/assets" in rs and "exclusion: .git metadata only" in rs
    cc = c["cpu_check"]
    assert "41/41 Python AST OK" in cc and "5,615 lines" in cc
    assert "YAML parsed" in cc and "pyproject.toml parsed" in cc and "requirements.txt 89 pinned lines" in cc
    assert "bash -n scripts/eval/run_generation_eval.sh OK" in cc
    assert "import dualwm.config OK" in cc and "num_history=6" in cc and "192x320" in cc
    assert "import dualwm.planning.actions OK" in cc and "action_error=6.0" in cc and "pose shape (2,5,6)" in cc
    assert "tests/test_dino_head.py NOT run because torch missing" in cc
    assert "no GPU/CUDA/HF/DROID/CARLA run" in cc and "no __pycache__/.pyc/.pytest_cache" in cc

    assert audit["arxiv"] == "2612.29191v1" and audit["paper_date"] == "2026-12-17"
    assert audit["paper_tables"] == 44 and audit["paper_figures"] == 13
    assert audit["paper_html_tables"] == 44 and audit["paper_html_figures"] == 13
    assert audit["paper_license"] == "CC BY 4.0"
    assert "42 pages (11 main + 31 supplementary), 13 figures, 44 tables" in audit["paper_comments"]
    assert "cs.RO primary + cs.CV + cs.LG" in audit["paper_venue"] and "no journal ref" in audit["paper_venue"]
    assert audit["authors"] == d["authors"] and "CIIRC" in " ".join(audit["affiliations"])
    assert "https://jaibardhan.com/dualwm/" in audit["project_page"]
    assert audit["repo_link"] == "https://github.com/Jai2500/dualwm" and audit["repo_verified"] is True
    assert audit["commit"] == SHA
    rs2 = audit["repo_status"]
    assert "MIT" in rs2 and SHA in rs2 and "4 commits/0 releases/tags" in rs2
    assert "55 files/508,061B" in rs2 and "HF link listed but network unreachable/not downloaded/unverified" in rs2
    assert "MIT" in audit["repo_license"] and "Stability AI Community License" in audit["repo_license"]
    assert audit["weights_verified"] is False and audit["weights_downloaded"] is False
    assert audit["dataset_verified"] is False and audit["dataset_downloaded"] is False
    lc = audit["local_code_check"]
    assert "Snapshot root 6 + code/ 55 files/508,061B" in lc and "41/41 Python AST OK" in lc
    assert "tests/test_dino_head.py NOT run (torch missing)" in lc
    assert "local torch/diffusers/transformers/timm/einops/accelerate/safetensors missing" in lc
    assert "no GPU/CUDA/HF/DROID/CARLA run" in lc and "no caches" in lc
    assert "test_dualwm_contract.py passes" in lc
    assert "2612.29191v1" in source and "2612.29191" in abstract
    assert "未实测" in source and "未实测" in abstract and "未实测" in audit["notes"]
    assert d["unmeasured"] == "未实测" and any("未实测" in n for n in d["notes"])
    assert "does not change" in source.lower() and "does not change" in abstract.lower()

    pipe = d["method"]["pipeline"]
    assert "Ctrl-World action-conditioned Stable Video Diffusion UNet" in pipe
    assert "six history frames (0.8-4.8 s back)" in pipe and "next four frames at 5 Hz" in pipe
    assert "777 channels" in pipe and "DINO head reads all four decoder blocks" in pipe and "copy gate" in pipe
    assert "loss = EDM loss + 0.05 x confidence-weighted cosine loss" in pipe and "15% of samples drop pixel context" in pipe
    assert "DINO forecast" in pipe and "CEM (M=300 samples, R=15 iterations" in pipe
    assert "open-loop action steps 0.27 s" in pipe and "3 steps of 0.53 s" in pipe and "at most 20 cycles" in pipe
    assert "damped band feedback" in pipe and "sigma in [1,20]" in pipe and "50 Euler steps from sigma=700" in pipe
    assert "38k further steps on one node with 8 GPUs, global batch 32, ~28 h on H200" in pipe
    assert "max_train_steps=118000" in pipe and "df_weight=0.05" in pipe
    ev = d["method"]["evaluation"]
    assert "DROID 72.3k training episodes" in ev and "offline goal reaching" in ev.lower()
    assert "cloth set 110 windows" in ev and "other-tasks set 110 windows" in ev and "27 whole subtasks" in ev
    assert "REALM and RoboLab" in ev and "real Franka arm" in ev and "90 runs" in ev
    assert "ten-chunk (8 s) rollouts from 256 held-out windows" in ev and "DINO-WM, JEPA-WM, V-JEPA 2-AC" in ev
    en = d["method"]["evaluation_note"]
    assert "Robotics manipulation/DROID benchmark, not AD/CARLA" in en and "explicit Limitations" in en

    mr = d["metrics_results"]
    assert "DROID (72.3k training episodes)" in mr["dataset"] and "no CARLA" in mr["dataset"] and "未实测" in mr["dataset"]
    t1 = mr["table1_open_loop"]
    assert "Ours exterior only 2.6±0.4 / 3.7±0.5 / 2.9 / 11.1±2.2" in t1
    assert "Ours three views 1.5±0.3 / 2.5±0.4 / – / 12.3±4.1" in t1
    assert "JEPA-WM 4.3±0.6 / 5.6±0.8 / 3.6 / 26.7±5.4" in t1
    assert "4.3 cm (best baseline JEPA-WM) to 2.6 cm" in t1
    t2 = mr["table2_closed_loop"]
    assert "Ours exterior only 8/10 / 3.9 / 6/9 / 8/10 / 8/10 / 16/20 / 14/19 / 22/35 / 1/15" in t2
    assert "Ours three views 9/10 / 4.3 / 9/9 / 7/10 / 8/10 / 16/20 / 17/19 / 24/36 / 4/15" in t2
    assert "DINO-WM 0/10 / 18.0 / 3/9" in t2 and "REALM median closest approach 4.3 cm vs at least 18.0 cm" in t2
    t3 = mr["table3_video"]
    assert "Base: exterior 22.38/0.829/0.082/9.1/22.9; wrist 17.14/0.590/0.314/28.8/94.9" in t3
    assert "Ours damped band: exterior 22.48/0.830/0.080/9.0/23.4; wrist 17.18/0.592/0.307/27.8/83.3" in t3
    assert "oracle features" in t3 and "24.92/0.871/0.054/7.4/18.6" in t3
    t4 = mr["table4_controls"]
    assert "Base + DINO head 1.5 / 9.6 / 4/10 / 7/9" in t4
    assert "DualWM 1.5 / 12.3 / 9/10 / 9/9" in t4 and "p=0.004" in t4
    assert "Figures 1-3 + S1-S10" in mr["figures"] and "13 total" in mr["figures"]
    lim = mr["limitations"]
    assert "requires a goal image of the same scene" in lim
    assert "no AD/CARLA/0.9.15/0.9.16/B2D/fixed-rig6V/S5/LEAD" in lim and "未实测" in lim

    ca = d["code_audit"]
    assert "Jai2500/dualwm verified MIT" in ca["repo_check"] and SHA in ca["repo_check"]
    assert "55 files/508,061B" in ca["contents"] and "exclusions: .git metadata only" in ca["contents"]
    tr = ca["tests_runtime"]
    assert "41/41 Python AST OK" in tr and "tests/test_dino_head.py NOT run (torch missing)" in tr
    assert "no GPU/CUDA/HF/DROID/CARLA run" in tr and "no __pycache__/.pyc/.pytest_cache" in tr
    ln = ca["license_note"]
    assert "Paper CC BY 4.0" in ln and "repo MIT" in ln and "Stability AI Community License" in ln

    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False and comp["b2d_eval"] is False
    assert comp["carla_eval"] is False and comp["work_zone"] is False
    assert comp["code_available"] is True and comp["weights_downloaded"] is False
    assert comp["s5_relevant"] is False and comp["s7_candidate"] is False
    assert "Robot manipulation world model" in comp["blockers"][0]
    assert "Requires Python 3.12/PyTorch 2.10" in comp["blockers"][1]
    assert "Stability AI Community License" in comp["blockers"][2]
    assert "Planner needs goal image of same scene" in comp["blockers"][3]
    assert "watchlist only" in comp["s7_role"].lower() and "does not change" in comp["s7_role"].lower()
    assert "AlignDrive→SparseDriveV2→HiP-AD order" in comp["s7_role"]
    assert "SafeDriveVLA fallback" in comp["s7_role"] and "S5 LEAD/CaRL teacher route" in comp["s7_role"]
    assert "watchlist only" in comp["s5_relation"].lower()

    root_files = sorted(p.name for p in REPO.iterdir() if p.is_file())
    assert root_files == ["ABSTRACT.md", "FACTS.json", "SOURCE.md", "commits.txt", "cpu_check_output.txt", "repo_audit.json"], root_files
    code = REPO / "code"
    assert code.is_dir()
    code_files = [p for p in code.rglob("*") if p.is_file()]
    assert len(code_files) == 55, len(code_files)
    assert sum(p.stat().st_size for p in code_files) == 508061
    py = [p for p in code_files if p.suffix == ".py"]
    assert len(py) == 41 and sum(len(p.read_text(errors="ignore").splitlines()) for p in py) == 5615
    assert (code / "tests" / "test_dino_head.py").exists() and (code / "dualwm" / "config.py").exists()
    assert not any(p.suffix.lower() in (".pt", ".pth", ".safetensors", ".bin", ".onnx", ".png", ".jpg", ".mp4", ".pdf", ".csv", ".npz", ".npy") for p in code_files)
    assert not any(p.name == ".git" for p in REPO.rglob("*"))
    assert not any(REPO.rglob("__pycache__")) and not any(REPO.rglob("*.pyc")) and not any(REPO.rglob(".pytest_cache"))

    print("OK: DualWM paper/HTML v1 + official repo audit contract check (CPU only).")
    print("  arXiv 2612.29191v1 (2026-12-17, cs.RO+cs.CV+cs.LG, HTML 44 tables/13 figures (Tables 1-4 + S1-S40; Figures 1-3 + S1-S10), paper CC BY 4.0; Jai Bardhan/Elizaveta Isianova/Josef Sivic/Vladimir Petrik, CIIRC CTU Prague; GitHub Jai2500/dualwm MIT main commit 4007b3e34d8f5e9250ce35257fcff324fc7d2182, 4 commits, 0 stars/0 forks, API 180KB; snapshot root 6 + code/ 55 files/508,061B; HF jaibrdhn/DualWM unreachable/not downloaded/unverified)")
    print("  method: action-conditioned SVD/Ctrl-World video diffusion world model for robot manipulation; same network outputs DINOv2 forecast in first denoising step for CEM planning (M=300/R=15, 0.27s open-loop steps, 3x0.53s closed-loop steps) and generates video with damped-band DINO feedback; 6 history+current+4 future at 5Hz, 192x320, 3 views, 777 input channels, 4-block DINO pyramid head + copy gate, two-pass EDM + 0.05 confidence-weighted cosine loss, 15% pixel drop; Ctrl-World 80k EMA + 38k steps on 8 GPUs global batch 32 ~28h H200")
    print("  results (未实测): Table 1 open-loop E cloth/other/lab/subtasks: DualWM ext-only 2.6/3.7/2.9/11.1 cm vs JEPA-WM 4.3/5.6/3.6/26.7, DINO-WM 6.1/6.8/4.2/40.0; 3-view 1.5/2.5/-/12.3; Table 2 closed-loop 3-view REALM 9/10 reach, 4.3cm closest, 9/9 carry; RoboLab 7/10, 8/10; aggregate 16/20 reach, 17/19 carry; real robot 24/36 subgoals, 4/15 runs; Table 3 wrist video Base 17.14/0.590/0.314/28.8/94.9 vs DualWM damped band 17.18/0.592/0.307/27.8/83.3; Table 4 Base+DINO head offline 1.5/9.6 cm but REALM 4/10 reach, 7/9 carry vs DualWM 9/10, 9/9; predictor-only 9/10, 9/9")
    print("  code audit: 41/41 Python AST OK (5,615 lines); YAML/TOML/requirements parsed; bash -n eval script OK; dualwm.config + dualwm.planning.actions imports/smoke OK (DualWMConfig defaults; normalize_rows/action_error=6.0/steps_to_frames shapes); tests/test_dino_head.py NOT run (torch missing); local torch/diffusers/transformers/timm/einops/accelerate/safetensors missing; HF unreachable/not downloaded; no GPU/CUDA/HF/DROID/CARLA run; no caches")
    print("  caveats: robot manipulation only (DROID/REALM/RoboLab/Franka); planner needs goal image of same scene; HF weights Stability AI Community License/unverified; no CARLA/B2D/fixed-rig6V/S5/LEAD; S7/S5 feature-space planning/video world-model watchlist; not policy/teacher; does not change AlignDrive→SparseDriveV2→HiP-AD order, SafeDriveVLA fallback, or S5 LEAD/CaRL teacher route; 未实测")


if __name__ == "__main__":
    main()
