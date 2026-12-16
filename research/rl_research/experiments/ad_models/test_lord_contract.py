#!/usr/bin/env python3
"""CPU-only LoRD code-level/metadata/license + pure-NumPy geometry contract check."""
from __future__ import annotations
import ast
import importlib.util
import json
import math
import sys

sys.dont_write_bytecode = True
from pathlib import Path
import numpy as np
import yaml

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/lord")
CODE = REPO / "code"


def main() -> None:
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()
    commits = (REPO / "commits.txt").read_text()

    assert d["model"] == "LoRD (Lord of the Rigs)" and d["arxiv"] == "2612.09726"
    assert "v1" in d["version"] and "2026-12-06" in d["version"] and "cs.CV" in d["version"]
    assert "23 pages" in d["version"] and "14 tables" in d["version"] and "12 figures" in d["version"]
    assert "CC BY 4.0" in d["version"]
    assert d["license"]["paper"] == "CC BY 4.0 (arXiv abs license)"
    assert "Apache-2.0" in d["license"]["repo"] and "NVIDIA Source Code License" in d["license"]["repo"]
    assert "non-commercial" in d["license"]["repo"] and "nsereyjol/lord" in d["license"]["repo"]
    assert len(d["authors"]) == 5 and d["authors"][0] == "Nicolas Sereyjol-Garros" and d["authors"][-1] == "Vincent Lepetit"
    assert any("Valeo.ai" in a for a in d["affiliations"]) and any("LIGM" in a for a in d["affiliations"])
    assert d["code"]["available"] is True and d["code"]["verified"] is True
    assert d["code"]["repo"] == "https://github.com/valeoai/lord"
    assert d["code"]["commit"] == "02f7230593abb64a3a302deaf66acb2c509d019c"
    assert "208 text/code" in d["code"]["release_scope"] and "1.64MB" in d["code"]["release_scope"]
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    assert audit["repo_verified"] is True and audit["commit"] == "02f7230593abb64a3a302deaf66acb2c509d019c"
    assert audit["paper_pages"] == 23 and audit["paper_tables"] == 14 and audit["paper_figures"] == 12
    assert "Apache-2.0" in audit["repo_license"] and "NVIDIA" in audit["repo_license"]
    assert "2612.09726v1" in source and "02f7230593abb64a3a302deaf66acb2c509d019c" in source and "未实测" in source
    assert "does not change" in abstract and "未实测" in abstract and "watchlist" in abstract.lower()
    assert "02f7230593abb64a3a302deaf66acb2c509d019c" in commits
    assert "initial release" in commits and "a30f00f21bef3c4262b5d10b5f9fb02f7e3eab56" in commits

    mr = d["metrics_results"]
    assert "LoRD-S 39.9/33.3" in mr["table1_bev_seg"] and "LoRD-B 41.8/34.3" in mr["table1_bev_seg"]
    assert "LoRD-L 43.6/35.8" in mr["table1_bev_seg"] and "PointBeV 38.7/27.4" in mr["table1_bev_seg"]
    assert "LoRD-S 25.1/20.4" in mr["table2_detection_pccr"] and "LoRD-L 31.9/28.0" in mr["table2_detection_pccr"]
    assert "LoRD-S 94.1 / 83.2" in mr["table3_driving"] and "DrivoR 93.7/71.3" in mr["table3_driving"]
    assert "w/o virtual cameras 36.6/16.2" in mr["table4_ablations"] and "w/o pose augmentation 37.5/23.0" in mr["table4_ablations"]
    assert "LoRD-S (DrivoR decoder) 84.3" in mr["table13_alpasim_closed_loop"]
    assert "17.6" in mr["table14_runtime"] and "16.6" in mr["table14_runtime"] and "L40S" in mr["table14_runtime"]
    assert "31.3M" in mr["parameter_counts"] and "314M" in mr["parameter_counts"]
    assert "LiDAR" in mr["limits"] and "NVIDIA non-commercial" in mr["limits"]
    assert "??" not in json.dumps(d, ensure_ascii=False)

    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False and comp["carla_eval"] is False
    assert comp["work_zone"] is False and comp["code_available"] is True and comp["s7_candidate"] is False
    assert comp["cross_rig_camera_tokenizer"] is True
    assert "watchlist" in comp["s7_role"] and "does not change" in comp["s7_role"]
    assert "no S5" in comp["s5_relation"]
    assert "未实测" in d["notes"][-1]

    files = sorted(p.name for p in REPO.iterdir() if p.is_file())
    assert files == ["ABSTRACT.md", "FACTS.json", "SOURCE.md", "commits.txt", "cpu_check_output.txt", "repo_audit.json"], files
    code_files = sorted(p.relative_to(CODE).as_posix() for p in CODE.rglob("*") if p.is_file())
    assert len(code_files) == 208, len(code_files)
    assert not any(p.suffix.lower() in {".png", ".jpg", ".jpeg", ".npz", ".pt", ".pth", ".ckpt", ".h5", ".pdf"} for p in CODE.rglob("*"))
    assert "Apache License" in (CODE / "LICENSE").read_text() and "Version 2.0" in (CODE / "LICENSE").read_text()
    notice = (CODE / "NOTICE.md").read_text()
    assert "lord/models/lss_bev.py" in notice and "NVIDIA Source Code License" in notice and "non-commercial" in notice
    lss = (CODE / "lord/models/lss_bev.py").read_text()
    assert "NVIDIA Source Code License" in lss and "Non-commercial use only" in lss
    readme = (CODE / "README.md").read_text()
    for token in ("huggingface.co/nsereyjol/lord", "non-commercial use", "detection models and the LoRD-B planner will be added",
                  "LoRD-S | `seg/lord_s` | 39.9 | 33.3", "LoRD-L | `seg/lord_l` | 43.6 | 35.8",
                  "LoRD-S | `det/lord_s` | 25.1 | 20.4", "84.3", "94.1", "83.2"):
        assert token in readme, token
    pyproject = (CODE / "pyproject.toml").read_text()
    assert 'requires-python = ">=3.10,<3.11"' in pyproject and "opencv-python-headless>=4.9" in pyproject
    uvlock = (CODE / "uv.lock").read_text()
    assert 'name = "opencv-python"' in uvlock and 'version = "4.11.0.86"' in uvlock
    agents = (CODE / "AGENTS.md").read_text()
    assert "Frames" in agents and "rear axle" in agents and "TileSpec" in agents

    # Code-level static + pure-NumPy/OpenCV CPU checks
    py_files = sorted(CODE.rglob("*.py"))
    assert len(py_files) == 82, len(py_files)
    total_lines = 0
    for p in py_files:
        src = p.read_text(errors="ignore")
        total_lines += src.count("\n") + 1
        ast.parse(src, filename=str(p))
    assert total_lines == 14644, total_lines
    yaml_files = sorted(CODE.rglob("*.yaml"))
    assert len(yaml_files) == 95, len(yaml_files)
    for p in yaml_files:
        yaml.safe_load(p.read_text())
    assert len(list(CODE.rglob("*.sh"))) == 13
    assert len(list(CODE.rglob("*.md"))) == 8
    for rel in ("lord/geometry/tiling.py", "lord/geometry/virtual_pinhole.py", "lord/views.py", "lord/models/tokenizer.py",
                "lord/models/lss_bev.py", "lord/tools/weights.py"):
        assert (CODE / rel).exists(), rel
    assert "Everything is pure numpy" in (CODE / "lord/geometry/tiling.py").read_text()

    def load(name: str, path: Path):
        spec = importlib.util.spec_from_file_location(name, path)
        mod = importlib.util.module_from_spec(spec)
        sys.modules[name] = mod
        spec.loader.exec_module(mod)
        return mod

    tiling = load("lord_tiling_contract", CODE / "lord/geometry/tiling.py")
    assert tiling.RUNGS == (369.5, 549.4)
    assert abs(tiling.hfov_deg(369.5, 960) - 104.82244649695) < 1e-9
    assert tiling.assign_rung(400) == 369.5 and tiling.assign_rung(600) == 549.4
    try:
        tiling.assign_rung(300)
    except ValueError as exc:
        assert "below every rung" in str(exc)
    else:
        raise AssertionError("assign_rung should reject upsampling by default")
    assert tiling.assign_rung(300, allow_upsample=True) == 369.5
    specs = tiling.fixed_grid_tile_specs(900, 1600, 900, 8, 16, 379.93)
    assert len(specs) == 10 and specs[0].W_t == 112 and specs[0].H_t == 224
    s0 = specs[0]
    assert s0.f_c == 379.93 and s0.K_tile.shape == (3, 3)
    assert s0.K_tile[0, 0] == 379.93 and s0.K_tile[0, 2] == 56.0 and s0.K_tile[1, 2] == 112.0
    assert s0.R_tile.shape == (3, 3) and abs(float(np.linalg.det(s0.R_tile)) - 1.0) < 1e-9
    assert abs(s0.resample_factor - 379.93 / 900.0) < 1e-12
    assert abs(s0.resample_factor - 0.42214444444444443) < 1e-12
    assert abs(tiling.rot_yaw(0.0)[0, 0] - 1.0) < 1e-12 and abs(tiling.rot_pitch(0.0)[1, 1] - 1.0) < 1e-12
    free = tiling.free_tile_spec(379.93, 8, 16, 10.0, -5.0, 900.0)
    assert free.W_t == 112 and free.H_t == 224 and abs(free.psi_deg - 10.0) < 1e-12

    try:
        import cv2
    except Exception as exc:  # pragma: no cover
        raise AssertionError(f"OpenCV required for LoRD pinhole render check: {exc}")
    vp = load("lord_virtual_pinhole_contract", CODE / "lord/geometry/virtual_pinhole.py")
    K = np.array([[900.0, 0.0, 800.0], [0.0, 900.0, 450.0], [0.0, 0.0, 1.0]])
    im = np.zeros((900, 1600, 3), dtype=np.uint8)
    im[:, :, 0] = (np.arange(1600) % 256).astype(np.uint8)[None, :]
    im[:, :, 1] = (np.arange(900) % 256).astype(np.uint8)[:, None]
    out = vp.render_tiles(im, K, specs[:2])
    assert isinstance(out, list) and len(out) == 2 and isinstance(out[0], tuple) and len(out[0]) == 2
    tile, valid = out[0]
    assert tile.shape == (224, 112, 3) and tile.dtype == np.uint8
    assert valid.shape == (224, 112) and valid.dtype == bool and int(valid.sum()) > 10000
    # Local OpenCV 5.1.0 lacks cv2.undistortPointsIter used by opencv_projector; repo uv.lock pins 4.11.0.86.
    if hasattr(cv2, "undistortPointsIter"):
        proj = vp.opencv_projector(K, (0.0, 0.0, 0.0, 0.0, 0.0), 1600, 900)
        assert np.allclose(proj(np.array([0.0, 0.0, 1.0])), [800.0, 450.0], atol=1e-6)
    else:
        try:
            vp.opencv_projector(K, (0.0, 0.0, 0.0, 0.0, 0.0), 1600, 900)
        except AttributeError as exc:
            assert "undistortPointsIter" in str(exc)
        else:
            raise AssertionError("expected local OpenCV incompatibility for undistortPointsIter")
    assert "opencv_projector" in d["code_audit"]["cpu_run"] and "4.11.0.86" in d["code_audit"]["cpu_run"]
    assert "torch/lightning not installed" in d["code_audit"]["cpu_run"]

    print("OK: LoRD code-level/metadata/license + pure-NumPy/OpenCV geometry contract check (CPU only).")
    print("  arXiv 2612.09726v1 (2026-12-06, cs.CV, 23 pages/14 tables/12 figures; CC BY 4.0; Valeo.ai/LIGM CNRS; no venue; project page)")
    print("  repo valeoai/lord commit 02f7230593abb64a3a302deaf66acb2c509d019c (2026-12-10); root Apache-2.0 with LSS NVIDIA non-commercial exception; HF nsereyjol/lord weights non-commercial NOT downloaded; snapshot code/ 208 text/code files/1.64MB excluding 2 PNG+2 NPZ; no weights/datasets/GPU")
    print("  method: canonical virtual pinhole tiles + DINOv2 ViT + Plucker ray positional embeddings + shared queries cross-attention + max-pool fixed scene tokens; LiDAR-lifted DINOv2 ViT-L BEV feature distillation pretraining + rig/OVIE augmentation; heads seg/det/DrivoR/GTRS-Dense; LoRD-S/B/L 31.3M/96.1M/314M")
    print("  reported results: BEV IoU nuScenes/avg LoRD-S39.9/33.3, LoRD-B41.8/34.3, LoRD-L43.6/35.8; PCCR mAP Rig1/avg LoRD-S25.1/20.4, LoRD-L31.9/28.0; driving PDMS/EPDMS avg LoRD-S94.1/83.2 vs DrivoR93.7/71.3; AlpaSim 17 rigs avg LoRD-S(DrivoR)84.3 vs DrivoR78.5; L40S runtime 17.6ms vs16.6ms")
    print("  CPU checks: 82 Python/14,644 lines AST pass; 95 YAML parse; pure-NumPy tiling checks pass; OpenCV 5.1 pinhole render_tiles synthetic check pass; local OpenCV 5.1 lacks undistortPointsIter for opencv_projector while uv.lock pins 4.11.0.86; host Python3.14 no torch/lightning so model/train/eval not run; no CARLA0.9.16/B2D/fixed-rig/S5")
    print("  caveats backbone/tokenizer not planner; LiDAR-dependent pretraining; non-commercial HF weights/LSS head; external datasets/planners; fixed-rig cross-rig watchlist; not S7/S5; 未实测")


if __name__ == "__main__":
    main()
