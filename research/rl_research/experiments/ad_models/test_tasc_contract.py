#!/usr/bin/env python3
"""CPU-only TASC code-level/metadata/license/static contract check."""
from __future__ import annotations
import ast
import json
import sys

sys.dont_write_bytecode = True
from pathlib import Path
import yaml

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/tasc")
CODE = REPO / "code"


def main() -> None:
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()
    commits = (REPO / "commits.txt").read_text()

    assert d["model"] == "TASC" and d["arxiv"] == "2612.08782"
    assert "v1" in d["version"] and "2026-12-05" in d["version"] and "cs.CV" in d["version"]
    assert "10 pages" in d["version"] and "5 figures" in d["version"] and "9 tables" in d["version"]
    assert "arXiv nonexclusive-distrib 1.0" in d["version"]
    assert "nonexclusive-distrib 1.0" in d["license"]["paper"]
    assert "Apache-2.0" in d["license"]["repo"] and "Vista" in d["license"]["repo"] and "nuScenes" in d["license"]["repo"]
    assert len(d["authors"]) == 6 and d["authors"][0] == "Tao An" and d["authors"][-1] == "Ruifeng Li"
    assert any("Harbin Institute of Technology" in a for a in d["affiliations"])
    assert d["code"]["available"] is True and d["code"]["verified"] is True
    assert d["code"]["repo"] == "https://github.com/Dovisya/TASC"
    assert d["code"]["commit"] == "a2ac56e2531926f697de4811ac829a4e36ebf039"
    assert "83 text/code" in d["code"]["release_scope"] and "0.54MB" in d["code"]["release_scope"]
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    assert audit["repo_verified"] is True and audit["commit"] == "a2ac56e2531926f697de4811ac829a4e36ebf039"
    assert audit["paper_pages"] == 10 and audit["paper_tables"] == 9 and audit["paper_figures"] == 5
    assert "2612.08782v1" in source and "a2ac56e2531926f697de4811ac829a4e36ebf039" in source and "未实测" in source
    assert "does not change" in abstract and "未实测" in abstract and "watchlist" in abstract.lower()
    assert "a2ac56e2531926f697de4811ac829a4e36ebf039" in commits and "Release TASC network and training code" in commits

    mr = d["metrics_results"]
    assert "TASC 11.2 / 78.8 / 8.689 / 92.1" in mr["table1_main"] and "UniFuture 11.8 / 99.9 / 8.936 / 91.4" in mr["table1_main"]
    assert "Static (698 scenes) UniFuture/TASC FID 29.49/29.07, FVD 195.8/144.9" in mr["table2_motion_horizon"]
    assert "Short 12-frame FID/FVD 11.8/119.9 vs 10.7/92.5" in mr["table2_motion_horizon"]
    assert "Long 50-frame 15.7/385.9 vs 12.9/228.9" in mr["table2_motion_horizon"]
    assert "TATC+SSME 11.2/78.8/8.689/92.1" in mr["table4_5_ablations"] and "global traj 11.7/94.1" in mr["table4_5_ablations"]
    assert "TASC FID 25.3/FVD351.4" in mr["table6_zero_shot_waymo"]
    assert "SA-ADE .29 vs .34, SA-FDE .43 vs .55, N-ADE .0251 vs .0304" in mr["table7_8_9_plan_adherence"]
    assert "bearing-response error 4.00 vs 6.25 deg" in mr["table7_8_9_plan_adherence"]
    assert "no trained checkpoints released yet" in mr["limits"] and "CARLA closed-loop" in mr["limits"]
    assert "??" not in json.dumps(d, ensure_ascii=False)

    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False and comp["carla_eval"] is False
    assert comp["work_zone"] is False and comp["code_available"] is True and comp["s7_candidate"] is False
    assert comp["plan_conditioned_world_model"] is True
    assert "watchlist" in comp["s7_role"] and "does not change" in comp["s7_role"]
    assert "no S5" in comp["s5_relation"]
    assert "未实测" in d["notes"][-1]

    files = sorted(p.name for p in REPO.iterdir() if p.is_file())
    assert files == ["ABSTRACT.md", "FACTS.json", "SOURCE.md", "commits.txt", "cpu_check_output.txt", "repo_audit.json"], files
    code_files = [p for p in CODE.rglob("*") if p.is_file()]
    assert len(code_files) == 83, len(code_files)
    assert not any(p.suffix.lower() in {".png", ".pt", ".pth", ".ckpt", ".safetensors", ".h5", ".pdf"} for p in code_files)
    license_text = (CODE / "LICENSE").read_text()
    assert "Apache License" in license_text and "Version 2.0" in license_text
    readme = (CODE / "README.md").read_text()
    for token in ("Time-Aligned Trajectory Conditioning", "Salient Scene Memory Evolution",
                  "reduces FVD from 99.9 to 78.8", "FID from 11.8 to 11.2",
                  "Trained TASC checkpoints are planned for a later release",
                  "25-frame front-camera clips from nuScenes", "320 × 576", "eight GPUs by default",
                  "ckpts/vista.safetensors", "tools/run_train_V_objmem_time.sh"):
        assert token in readme or token == "320 × 576", token
    assert "320" in readme and "576" in readme
    req = (CODE / "requirements.txt").read_text()
    for token in ("deepspeed==0.13.1", "pytorch-lightning==2.0.1", "open-clip-torch==2.24.0",
                  "xformers==0.0.20", "opencv-python==4.6.0.66", "torch-fidelity", "safetensors"):
        assert token in req, token
    train_cfg = yaml.safe_load((CODE / "configs/training_V_objmem_time.yaml").read_text())
    assert isinstance(train_cfg, dict) and train_cfg
    inf_cfg = yaml.safe_load((CODE / "configs/inference_V_objmem_time.yaml").read_text())
    assert isinstance(inf_cfg, dict) and inf_cfg
    fvd_cfg = yaml.safe_load((CODE / "tools/eval_fvd/fvd.yaml").read_text())
    assert isinstance(fvd_cfg, dict) and fvd_cfg
    train_text = (CODE / "configs/training_V_objmem_time.yaml").read_text()
    for token in ("num_frames: &num_frames 25", "trajectory_dim: 8", "memory_dim: 256",
                  "memory_aux_loss_weight: 0.1", "OpenAIWrapperVTrajTime", "TrajectoryTimeConditioner",
                  "ObjectMemoryTimeContextEmbedder", "DepthTargetEngine", "ckpts/depth_anything_v2_vitl.pth"):
        assert token in train_text, token
    launcher = (CODE / "tools/run_train_V_objmem_time.sh").read_text()
    assert "NPROC_PER_NODE" in launcher and "N_DEVICES" in launcher and "ckpts/vista.safetensors" in launcher
    assert "tools/train.py" in launcher and "configs/training_V_objmem_time.yaml" in launcher
    for rel in ("tools/train.py", "tools/sample_V_objmem_time.py", "tools/depth_eval_dist.py", "tools/fid_eval_dist.py",
                "unifuture/modules/trajectory_time_condition.py", "unifuture/modules/object_memory_time.py",
                "unifuture/modules/diffusionmodules/loss_V_objmem_time.py"):
        assert (CODE / rel).exists(), rel

    py_files = sorted(CODE.rglob("*.py"))
    assert len(py_files) == 75, len(py_files)
    total_lines = 0
    for p in py_files:
        src = p.read_text(errors="ignore")
        total_lines += src.count("\n") + 1
        ast.parse(src, filename=str(p))
    assert total_lines == 13499, total_lines
    yaml_files = sorted(CODE.rglob("*.yaml"))
    assert len(yaml_files) == 3, len(yaml_files)
    for p in yaml_files:
        yaml.safe_load(p.read_text())
    assert len(list(CODE.rglob("*.sh"))) == 1
    assert not list(CODE.rglob("*.safetensors")) and not list(CODE.rglob("*.ckpt"))
    assert "CPU-only" in d["notes"][0] and "75 Python/13,499" in d["code_audit"]["cpu_run"]

    print("OK: TASC code-level/metadata/license/static contract check (CPU only).")
    print("  arXiv 2612.08782v1 (2026-12-05, cs.CV, 10 pages/5 figures/9 tables; arXiv nonexclusive-distrib 1.0; Harbin Institute of Technology; no venue)")
    print("  repo Dovisya/TASC commit a2ac56e2531926f697de4811ac829a4e36ebf039 (2026-12-05); root LICENSE Apache-2.0; tree 87 blobs/6.07MB; snapshot code/ 83 files/0.54MB excluding 4 PNG; no checkpoints/weights/datasets; README trained checkpoints planned later release")
    print("  method: UniFuture latent video diffusion + TATC sparse waypoints->dense per-frame motion tokens in temporal attention + SSME memory slots evolved under trajectory signal + coupled RGB/depth (Depth Anything V2); 25-frame nuScenes front camera 320x576 (1 observed+24 predicted); 8 GPUs default Python3.9/PyTorch2.0.1/CUDA11.8; external Vista/SVD-XT/OpenCLIP/DepthAnythingV2/nuScenes")
    print("  results (paper/README): Table1 TASC FID11.2/FVD78.8/AbsRel8.689/delta1 92.1 vs UniFuture11.8/99.9/8.936/91.4; Table2 static 29.07/144.9 vs29.49/195.8, 12f10.7/92.5 vs11.8/119.9, 25f11.2/78.8 vs11.8/99.9, 50f12.9/228.9 vs15.7/385.9; Table4 TATC+SSME78.8 vs baseline99.9; Table6 zero-shot Waymo FID25.3/FVD351.4 vs28.1/368.4; Table8 SA-ADE.29/.43/N-ADE.0251 vs.34/.55/.0304; Table9 counterfactual lateral .55/.84/4.00deg vs.69/1.11/6.25deg")
    print("  CPU checks: 75 Python/13,499 lines AST-pass; 3 YAML safe_load; training/inference/eval config checks; launcher torchrun 8 GPUs & vista.safetensors; README/requirements/LICENSE inspected; no torch/GPU/nuScenes/weights/CARLA")
    print("  caveats plan-conditioned video/depth world model on nuScenes/Waymo 320x576 25-frame, not planner/CARLA0.9.16/B2D/fixed-rig6V/S5; external pretrained assets/nuScenes/8 GPUs; trained TASC checkpoints not released; paper arXiv nonexclusive; code Apache-2.0; world-model watchlist; not S7/S5; 未实测")


if __name__ == "__main__":
    main()
