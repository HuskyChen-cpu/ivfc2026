#!/usr/bin/env python3
"""CPU-only DRUM code-level/metadata/license/static contract check."""
from __future__ import annotations
import ast
import json
import math
import runpy
import sys

sys.dont_write_bytecode = True
from pathlib import Path

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/drum")
CODE = REPO / "code"


def main() -> None:
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()
    commits = (REPO / "commits.txt").read_text()

    assert d["model"] == "DRUM (Dense Reliability Utilization Module)" and d["arxiv"] == "2612.24207"
    assert "v1" in d["version"] and "2026-12-15" in d["version"] and "cs.CV" in d["version"]
    assert "AAAI 2027" in d["version"] and "27 pages" in d["version"]
    assert "7 main" in d["version"] and "19 appendix" in d["version"]
    assert "26 table" in d["version"] and "6 figure" in d["version"] and "CC BY 4.0" in d["version"]
    assert "CC BY 4.0" in d["license"]["paper"]
    assert "CC BY-NC-SA 4.0" in d["license"]["repo"] and "BEVDepth" in d["license"]["repo"]
    assert "aiMotive" in d["license"]["repo"] and "noncommercial" in d["license"]["repo"]
    assert len(d["authors"]) == 3 and d["authors"][0] == "Junhyung Kim" and d["authors"][-1] == "YunSeok Choi"
    assert "Sungkyunkwan University" in d["affiliations"] and "Seoul National University" in d["affiliations"]
    assert d["code"]["available"] is True and d["code"]["verified"] is True
    assert d["code"]["repo"] == "https://github.com/Bellissimo-AI/DRUM"
    assert d["code"]["commit"] == "a8a19853f1da97cd73501d6c7e00804b3a410535"
    assert "54 text/code" in d["code"]["release_scope"] and "47 Python/8,141" in d["code"]["release_scope"]
    assert "355,714B" in d["code"]["release_scope"] and "excluding assets" in d["code"]["release_scope"]
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    assert audit["repo_verified"] is True and audit["commit"] == "a8a19853f1da97cd73501d6c7e00804b3a410535"
    assert audit["paper_pages"] == 27 and audit["paper_tables"] == 26 and audit["paper_figures"] == 6
    assert audit["paper_license"] == "CC BY 4.0"
    assert "2612.24207v1" in source and "a8a19853f1da97cd73501d6c7e00804b3a410535" in source and "未实测" in source
    assert "does not change" in abstract and "未实测" in abstract and "watchlist" in abstract.lower()
    assert "a8a19853f1da97cd73501d6c7e00804b3a410535" in commits and "readme-news" in commits and "licensing" in commits

    mr = d["metrics_results"]
    assert "DRUM 76.7/74.9, 67.2/66.9, 75.7/74.3, 51.3/51.4, 69.1/67.6" in mr["table1_aimotive_diverse"]
    assert "HyperDUM 66.7/66.0" in mr["table1_aimotive_diverse"]
    assert "DRUM 68.9/67.5, 68.9/67.5, 68.8/67.4, 67.7/66.9, 68.6/67.3" in mr["table2_aimotive_corner"]
    assert "DRUM 52.2/52.7 (rain 59.7/60.2)" in mr["table3_aimotive_distant"]
    assert "DRUM 69.1/67.6, 68.6/67.3, 52.2/52.7" in mr["table4_ablation"]
    assert "w/o ARA 66.5/65.2, 65.9/64.8, 49.1/48.6" in mr["table4_ablation"]
    assert "51.6/52.1 vs 47.9/49.6" in mr["table5_sigmoid_vs_softmax"]
    assert "DRUM 70.9/72.9" in mr["table6_nuscenes"] and "69.2/71.9" in mr["table6_nuscenes"]
    assert "258.08M" in mr["table7_overhead_latency"] and "0.93M" in mr["table7_overhead_latency"] and "121.2ms" in mr["table7_overhead_latency"]
    assert "0.49->0.17" in mr["gate_validation"] and "0.505->0.438" in mr["gate_validation"] and "47%" in mr["gate_validation"]
    assert "Perception-only" in mr["limits"] and "use_radar=True" in mr["limits"] and "no checkpoints" in mr["limits"]
    assert "??" not in json.dumps(d, ensure_ascii=False)

    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False and comp["carla_eval"] is False
    assert comp["work_zone"] is False and comp["code_available"] is True and comp["s7_candidate"] is False
    assert comp["perception_only"] is True and comp["lidar_camera_bev_fusion"] is True and comp["reliability_gating"] is True
    assert "watchlist" in comp["s7_role"] and "does not change" in comp["s7_role"]
    assert "no S5" in comp["s5_relation"]
    assert "未实测" in d["notes"][-1]

    files = sorted(p.name for p in REPO.iterdir() if p.is_file())
    assert files == ["ABSTRACT.md", "FACTS.json", "SOURCE.md", "commits.txt", "cpu_check_output.txt", "repo_audit.json"], files
    code_files = [p for p in CODE.rglob("*") if p.is_file()]
    assert len(code_files) == 54, len(code_files)
    assert sum(p.stat().st_size for p in code_files) == 355714
    assert not any(p.suffix.lower() in {".png", ".jpg", ".jpeg", ".pdf", ".pt", ".pth", ".ckpt", ".safetensors", ".bin"} for p in code_files)
    assert sorted(p.suffix for p in code_files).count(".py") == 47
    assert len(list(CODE.rglob("*.cpp"))) == 1 and len(list(CODE.rglob("*.cu"))) == 1

    py_files = sorted(CODE.rglob("*.py"))
    assert len(py_files) == 47
    total_lines = 0
    funcs = 0
    classes = 0
    for p in py_files:
        src = p.read_text(errors="ignore")
        total_lines += len(src.splitlines())
        tree = ast.parse(src, filename=str(p))
        funcs += sum(isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) for n in ast.walk(tree))
        classes += sum(isinstance(n, ast.ClassDef) for n in ast.walk(tree))
    assert total_lines == 8141 and funcs == 349 and classes == 35

    cfg = runpy.run_path(str(CODE / "exps/configs/drum.py"))
    assert cfg["H"] == 704 and cfg["W"] == 1280 and cfg["final_dim"] == (704, 1280)
    assert cfg["use_cam"] is True and cfg["use_lidar"] is True and cfg["use_radar"] is True
    assert cfg["use_gating"] is True and cfg["gate_regions"] == 7
    assert cfg["gating_lambda"] == 1.0 and cfg["depth_lambda"] == 3.0
    assert cfg["lidar_input_channels"] == 8
    assert cfg["precision"] == 32 and cfg["batch_size"] == 1 and cfg["learning_rate"] == 3e-4
    assert cfg["trainer_params"]["devices"] == 4 and cfg["trainer_params"]["strategy"] == "ddp"
    assert cfg["ida_aug_conf"]["Ncams"] == 6
    assert cfg["ida_aug_conf"]["cams"] == [
        "CAM_FRONT_LEFT", "CAM_FRONT", "CAM_FRONT_RIGHT",
        "CAM_BACK_LEFT", "CAM_BACK", "CAM_BACK_RIGHT",
    ]

    license_text = (CODE / "LICENSE").read_text()
    assert "CC BY-NC-SA 4.0" in license_text or "Attribution-NonCommercial-ShareAlike 4.0" in license_text
    assert "Copyright (c) 2026 The DRUM Authors" in license_text
    notice = (CODE / "NOTICE").read_text()
    for token in ("BEVDepth", "MIT License", "aiMotive", "CC BY-NC-SA 4.0"):
        assert token in notice, token
    req = (CODE / "requirements.txt").read_text()
    for token in ("numpy==1.23.5", "pytorch-lightning==1.6.0", "kornia==0.6.1",
                  "torch==1.9.0+cu111", "torchvision==0.10.0+cu111"):
        assert token in req, token
    readme = (CODE / "README.md").read_text()
    for token in ("torch==1.9.0+cu111", "mmcv-full==1.6.2", "mmsegmentation==0.28.0",
                  "mmdet==2.25.1", "mmdet3d==1.0.0.rc4", "torchrun --nproc_per_node=4 exps/training.py",
                  "checkpoint.ckpt", "0.93M", "121.2", "CC BY-NC-SA 4.0"):
        assert token in readme, token
    setup_text = (CODE / "setup.py").read_text()
    assert "voxel_pooling_ext" in setup_text and "CUDAExtension" in setup_text and "CppExtension" in setup_text
    voxel_text = (CODE / "ops/voxel_pooling/voxel_pooling.py").read_text()
    assert "from . import voxel_pooling_ext" in voxel_text and "VoxelPooling" in voxel_text

    fuse_text = (CODE / "layers/fusions/fuse_drum.py").read_text()
    for token in ("class DRUMFuseLayer", "shared_cam_gate", "shared_lidar_gate", "nn.Sigmoid()",
                  "competitive_gating", "_soft_region_assignment", "_region_pool", "_gate_forward",
                  "_fuse", "forward_with_vis", "entropy_loss", "load_balance_loss",
                  "torch.softmax", "nn.Conv2d", "nn.Linear"):
        assert token in fuse_text, token
    fuse_tree = ast.parse(fuse_text)
    fuse_cls = next(n for n in fuse_tree.body if isinstance(n, ast.ClassDef) and n.name == "DRUMFuseLayer")
    methods = {n.name for n in fuse_cls.body if isinstance(n, ast.FunctionDef)}
    assert {"_soft_region_assignment", "_region_pool", "_gate_forward", "_fuse", "forward", "forward_with_vis"} <= methods
    model_text = (CODE / "models/bev_depth.py").read_text()
    for token in ("from layers.fusions.fuse_drum import DRUMFuseLayer", "class BEVDepthLiDAR",
                  "def forward(", "self.bev_fuse = DRUMFuseLayer", "aux_losses"):
        assert token in model_text, token
    train_text = (CODE / "exps/training.py").read_text()
    for token in ("def _gate_aux_loss", "entropy_loss", "load_balance_loss", "gating_lambda * gate_loss"):
        assert token in train_text, token

    # Code-level discrepancies/caveats recorded in facts.
    data_loader_text = (CODE / "dataset/src/data_loader.py").read_text()
    loader_text = (CODE / "dataset/src/loaders/camera_loader.py").read_text()
    features_text = (CODE / "utils/features.py").read_text()
    aimotive_text = (CODE / "dataset/src/aimotive_dataset.py").read_text()
    assert "def concat_lidar_radar" in data_loader_text and "radar_data.back_radar.point_cloud" in data_loader_text
    assert "left_img, right_img = None, None" in loader_text
    assert "four cameras, two radars, one lidar" in aimotive_text
    assert "from exps.mm_training_aim import BEVDepthLightningModel" in features_text
    assert "from exps.conf_aim import point_cloud_range, bda_aug_conf" in features_text
    assert not (CODE / "exps/mm_training_aim.py").exists() and not (CODE / "exps/conf_aim.py").exists()

    # Pure-Python/NumPy-equivalent gate semantics sanity check (no torch needed).
    def sigmoid(z: float) -> float:
        return 1.0 / (1.0 + math.exp(-z))

    def softmax(xs: list[float]) -> list[float]:
        ex = [math.exp(x) for x in xs]
        s = sum(ex)
        return [x / s for x in ex]

    g_supp = [sigmoid(-2.0), sigmoid(-2.0)]
    g_trust = [sigmoid(2.0), sigmoid(2.0)]
    assert sum(g_supp) < 1.0 and sum(g_trust) > 1.0
    assert all(0.0 < g < 1.0 for g in g_supp + g_trust)
    sm = softmax([-2.0, -2.0])
    assert abs(sum(sm) - 1.0) < 1e-12 and abs(sm[0] - 0.5) < 1e-12
    sm2 = softmax([2.0, 2.0])
    assert abs(sum(sm2) - 1.0) < 1e-12
    # region assignment softmax sums to 1 for each downsampled cell
    logits = [0.1 * i - 0.3 for i in range(7)]
    p = softmax(logits)
    assert len(p) == 7 and abs(sum(p) - 1.0) < 1e-12 and all(x > 0 for x in p)
    # entropy target 0.6*log(R) as in code
    target_entropy = 0.6 * math.log(7)
    assert abs(target_entropy - 1.1675) < 0.001

    print("OK: DRUM code-level/metadata/license/static contract check (CPU only).")
    print("  arXiv 2612.24207v1 (2026-12-15, cs.CV, AAAI 2027; PDF 27 pages; main 7 tables/2 figures + appendix 19 tables/4 figures; paper CC BY 4.0; Sungkyunkwan University/Seoul National University; project page)")
    print("  repo Bellissimo-AI/DRUM commit a8a19853f1da97cd73501d6c7e00804b3a410535 (2026-12-02); code LICENSE CC BY-NC-SA 4.0 Copyright 2026 The DRUM Authors + NOTICE BEVDepth MIT + aiMotive dev-kit CC BY-NC-SA 4.0; tree 79 entries/60 files (54 text/code+6 images); snapshot code/ 54 text/code files/355,714B (~0.34MiB) excluding images; no checkpoints/weights/data")
    print("  method: reliability-aware LiDAR-camera BEV fusion: ARA R=7 learned soft reliability regions (gate_stride=2) + RFA region pooling + SGN independent non-competitive sigmoid gates per modality/channel projected dense + fusion_conv(cam_transform(cam*Gcam)+lidar_transform(lidar*Glidar)); optional competitive softmax; loss L_task+lambda_ent L_ent+lambda_bal L_bal; aiMotive/nuScenes 3D detection")
    print("  results (paper/README): Table1 aiMotive overall all-point/11-point AP DRUM 69.1/67.6 vs HyperDUM66.7/66.0/BEVFusion65.7/64.8 (Highway76.7/74.9 Urban67.2/66.9 Night75.7/74.3 Rain51.3/51.4); Table2 corner mean 68.6/67.3 vs65.2/64.6; Table3 >75m 52.2/52.7 vs46.5/48.3 (rain59.7/60.2); Table4 ablations full 69.1/68.6/52.2 vs w/o ARA66.5/65.9/49.1; Table5 sigmoid vs softmax MB+LF+rain51.6 vs47.9; Table6 nuScenes mAP/NDS 70.9/72.9 vs BEVFusion68.5/71.4/retrained69.2/71.9/HyperDUM67.8/71.0; Table7 aiMotive 258.08M dFLOPs/0.93M dParams/121.2ms vs HyperDUM111.84M/1.15M/134.6ms; gate camera0.49->0.17 blur/LiDAR0.505->0.438 fog/localized camera gate -47% inside/-2% outside")
    print("  CPU checks: 47 Python/8,141 lines AST-pass (349 functions/35 classes); config runpy checks (gate_regions7, use_gating/use_cam/use_lidar/use_radar True, gating_lambda1/depth_lambda3, final_dim704x1280, 6 cams, lidar_input_channels8, precision32, devices4 DDP, lr3e-4); requirements torch1.9.0+cu111/torchvision0.10.0+cu111/pytorch-lightning1.6.0/numpy1.23.5/kornia0.6.1; setup voxel_pooling_ext CUDA/Cpp; static DRUMFuseLayer/BEVDepthLiDAR/training checks; pure-Python sigmoid/softmax/region-assignment sanity")
    print("  code caveats: default use_radar=True merges 2 aiMotive radars into 8-channel LiDAR cloud while paper says LiDAR-camera and never discusses radar; camera_loader sets left/right None/config lists 6 CAM_* names/docstring four cameras; utils/features.py imports nonexistent exps.mm_training_aim/exps.conf_aim; no checkpoints/weights/data; requires Python3.8/PyTorch1.9+cu111/mmcv-full1.6.2/mmdet2.25.1/mmdet3d1.0.0.rc4/CUDA ext; host lacks torch/mmcv/mmdet/mmdet3d/GPU/data/CARLA")
    print("  boundary: perception-only BEV 3D detection on aiMotive/nuScenes, not planner/control/CARLA0.9.16/B2D/fixed-rig6V/S5 work-zone/LEAD; repo noncommercial CC BY-NC-SA; S7/S5 perception robustness/reliability-fusion watchlist; not S7/S5; 未实测")


if __name__ == "__main__":
    main()
