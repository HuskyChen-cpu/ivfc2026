#!/usr/bin/env python3
"""CPU-only VOLA paper/repo/mask-pipeline/config contract check."""
from __future__ import annotations
import ast
import importlib.util
import json
import subprocess
import sys

sys.dont_write_bytecode = True
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/vola")
CODE = REPO / "code"


def _load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def main() -> None:
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()

    assert d["model"] == "VOLA" and d["arxiv"] == "2608.11777"
    assert "v2" in d["version"] and "2026-12-14" in d["version"] and "v1 2026-08-12" in d["version"]
    assert "16 pages" in d["version"] and "8 figures" in d["version"] and "7 tables" in d["version"]
    assert "cs.CV" in d["version"] and "WACV 2027" in d["version"]
    assert len(d["authors"]) == 4 and d["authors"][0] == "Yuchen Zhang" and d["authors"][-1] == "Johannes Betz"
    assert any("Technical University of Munich" in a for a in d["affiliations"])
    assert "nonexclusive-distrib 1.0" in d["license"]["paper"]
    assert "NO LICENSE" in d["license"]["repo"] and "license null" in d["license"]["repo"]
    code = d["code"]
    assert code["available"] is True and code["repo"] == "https://github.com/TUM-AVS/VOLA"
    assert code["commit"] == audit["commit"] == "936fec0b73e00689683f07edf6d022197acbbbb0"
    assert code["files"] == audit["repo_files"] == 49 and code["verified"] is True
    assert "NO LICENSE" in audit["repo_license"]
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    assert "69.4%" in abstract and "57.1%" in abstract and "53.9%" in abstract
    assert "79.74" in abstract and "83.57" in abstract and "CARLA 0.9.15" in abstract
    assert "NO LICENSE" in abstract and "does not change" in abstract and "未实测" in abstract
    assert "2608.11777v2" in source and "936fec0" in source
    assert "no license" in source.lower() and "does not change" in source and "未实测" in source

    mr = d["metrics_results"]
    c = mr["comparison_vision_only_Table2"]
    assert "79.74/83.57" in c["CARLA_test_mIoU_driv_vul"] and "73.50/83.97" in c["CARLA_test_mIoU_driv_vul"]
    assert "80.87/87.15" in c["CARLA_val_mIoU_driv_vul"] and "84.38/80.39" in c["Cityscapes_mIoU_driv_vul"]
    assert "67.24" in c["novel_object_vuln_recall_StreetHazards"] and "54.91" in c["novel_object_vuln_recall_StreetHazards"]
    assert "69.35" in c["novel_object_vuln_recall_SMIYC"] and "77.52" in c["novel_object_vuln_recall_SMIYC"]
    v = mr["comparison_prompted_VLM_Table3"]
    assert "VOLA79.74/83.57" in v["CARLA_test_mIoU_driv_vul"] and "LISA30.79/55.72" in v["CARLA_test_mIoU_driv_vul"]
    assert "99.11/67.24" in v["StreetHazards_anomaly_recall_driv_vul"]
    assert "98.63/69.35" in v["SMIYC_anomaly_recall_driv_vul"]
    ab = mr["ablations"]
    assert "80.87/87.15" in ab["loss_Table4_CARLA_val_mIoU_rankMAE"]
    assert "layer19" in ab["layer_sweep_Fig3"] and "4096" in ab["PointRend_Fig4"]
    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False
    assert comp["carla_eval"] is False and comp["carla_data_generation"] is True and comp["carla_version"] == "0.9.15"
    assert comp["work_zone"] is False and comp["code_available"] is True and comp["license_declared"] is False
    assert "watchlist" in comp["s7_role"] and "no s5" in comp["s5_relation"].lower()
    assert "未实测" in d["notes"][-1]

    # Snapshot static checks (no torch/unsloth/CARLA/weights/data)
    all_files = sorted(p for p in CODE.rglob("*") if p.is_file())
    assert len(all_files) == 49, len(all_files)
    py_files = sorted(CODE.rglob("*.py"))
    assert len(py_files) == 34, len(py_files)
    for p in py_files:
        ast.parse(p.read_text())
    assert not any(p.name.upper().startswith("LICENSE") for p in all_files)
    assert not any(p.suffix.lower() in {".pt", ".pth", ".ckpt", ".safetensors", ".npz", ".pkl"} for p in all_files)
    assert len((REPO / "repo_tree.txt").read_text().splitlines()) == 49
    preact = json.loads((CODE / "roadseg/train_class_freq.json").read_text())
    assert len(preact["driv_axis_freq"]) == 7 and len(preact["vul_axis_freq"]) == 5
    readme = (CODE / "README.md").read_text()
    assert "Qwen3.5" in readme and "Hugging Face" in readme and "TUM-AVS/VOLA" in readme
    assert "LICENSE" not in readme.upper()

    # CLI defaults match paper Table 5; dataclass defaults are different (caveat)
    sys.path.insert(0, str(CODE))
    try:
        import train  # noqa: PLC0415
        from roadseg.config import TrainingConfig  # noqa: PLC0415
        args = train._parse_args([])
        assert args.model_name == "Qwen/Qwen3.5-4B"
        assert args.epochs == 12 and args.batch_size == 4
        assert args.lr == 1e-4 and args.decoder_lr == 5e-4
        assert args.decoder_channels == 256 and args.rgb_skip_channels == 64
        assert args.points_per_step == 4096 and args.fine_encoder == "mobilevit"
        assert args.head_type == "nominal" and args.focal_gamma == 2.0 and args.focal_alpha == 0.25
        assert args.llm_tap_ratio == 0.6 and args.seed == 42
        assert args.max_image_pixels == 921600 and args.decoder_upsample == 8
        cfg = TrainingConfig()
        assert cfg.model_name == "unsloth/Qwen3-VL-8B-Thinking"
        assert cfg.epochs == 10 and cfg.batch_size == 1 and cfg.head_type == "corn"
        assert cfg.decoder_channels == 128 and cfg.points_per_step == 2048 and cfg.fine_encoder == "cnn"
    finally:
        sys.path.pop(0)

    # CARLA collection contract strings
    cc_readme = (CODE / "carla_collection/README.md").read_text()
    assert "CARLA 0.9.15" in cc_readme and "Python 3.7" in cc_readme
    assert "Town02-05, val = Town01, test = Town10HD" in cc_readme or "Town02-05" in cc_readme
    main_py = (CODE / "carla_collection/main.py").read_text()
    assert "MAX_FRAMES = 1200" in main_py and "COLLECTION_INTERVAL = 2.0" in main_py
    assert "IMAGE_WIDTH = 1280" in main_py and "IMAGE_HEIGHT = 720" in main_py and "CAMERA_FOV = 90.0" in main_py
    assert "carla.Location(x=2.5, z=1.5)" in main_py and "pitch=-10" in main_py
    assert "MIN_MOVEMENT_DISTANCE = 0.1" in main_py and "NUM_VEHICLES = 100" in main_py and "NUM_WALKERS = 100" in main_py
    start_sh = (CODE / "carla_collection/start_collection.sh").read_text()
    assert "carla-0.9.15-py3.7-linux-x86_64.egg" in start_sh
    assert "Town01 Town02 Town03 Town04 Town05 Town10HD" in start_sh

    # Run released c_attribute_masks.py on synthetic 11-class masks (numpy/PIL only)
    with tempfile.TemporaryDirectory() as td_s:
        root = Path(td_s)
        ann = root / "annotations/train"
        ann.mkdir(parents=True)
        mask = np.tile(np.arange(11, dtype=np.uint8), (4, 1))
        Image.fromarray(mask, mode="L").save(ann / "synthetic.png")
        r = subprocess.run(
            [sys.executable, str(CODE / "carla_collection/c_attribute_masks.py"), "--carla-root", str(root)],
            capture_output=True, text=True, timeout=60,
        )
        assert r.returncode == 0, (r.stdout, r.stderr)
        driv = np.array(Image.open(root / "attributes/driv/train/synthetic.png"))
        vul = np.array(Image.open(root / "attributes/vul/train/synthetic.png"))
        assert driv.shape == mask.shape and vul.shape == mask.shape
        assert driv[0].tolist() == [6, 5, 4, 1, 3, 2, 0, 0, 0, 0, 0]
        assert vul[0].tolist() == [0, 0, 0, 0, 0, 0, 1, 2, 3, 4, 0]
        # reject class >= 11
        root2 = Path(td_s) / "bad"
        (root2 / "annotations/train").mkdir(parents=True)
        bad = np.array([[11]], dtype=np.uint8)
        Image.fromarray(bad, mode="L").save(root2 / "annotations/train/bad.png")
        r2 = subprocess.run(
            [sys.executable, str(CODE / "carla_collection/c_attribute_masks.py"), "--carla-root", str(root2)],
            capture_output=True, text=True, timeout=60,
        )
        assert r2.returncode != 0 and "outside 0..10" in r2.stderr

    # Released projection utility (pure numpy for K)
    proj = _load_module("vola_projection", CODE / "carla_collection/projection.py")
    K = proj.build_intrinsic_matrix(1280, 720, 90.0)
    assert np.allclose(K, np.array([[640.0, 0.0, 640.0], [0.0, 640.0, 360.0], [0.0, 0.0, 1.0]]))

    print("OK: VOLA paper/repo/mask-pipeline/config contract check (CPU only).")
    print("  arXiv 2608.11777v2 (v1 2026-08-12/v2 2026-12-14, 16 pages/8 figures/7 tables, cs.CV, WACV 2027 accepted; arXiv nonexclusive-distrib 1.0)")
    print("  repo TUM-AVS/VOLA commit 936fec0 (2026-12-14, 49 files, NO LICENSE/GitHub API null); snapshot full code/34 Python AST-parsed; checkpoints HF/data not downloaded")
    print("  method Qwen3.5-4B layer19/32 image tokens + MobileViT-XXS boundary decoder + 2-stage PointRend (2^12=4096 pts/stage) -> 7-rank drivability + 5-rank vulnerability; sigmoid focal γ2/α0.25")
    print("  CARLA0.9.15 single front cam x2.5,z1.5,pitch-10 FOV90 1280×720; train Town02-05 3752/val Town01 736/test Town10HD 200; 34 Python AST + CLI defaults vs Table5 + synthetic 11-class rank masks + K(1280,720,90) CPU checked")
    print("  results: CARLA test mIoU79.74/83.57; novel-object vuln mean67.24 StreetHazards/69.35 SMIYC (69.4 vs57.1/53.9); config.py dataclass defaults stale vs CLI; no planner/action; open-world risk-attribute perception watchlist; 未实测")


if __name__ == "__main__":
    main()
