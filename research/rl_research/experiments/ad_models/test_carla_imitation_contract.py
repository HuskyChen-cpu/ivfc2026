#!/usr/bin/env python3
"""CPU-only CARLA Imitation Learning paper/HTML/GitHub code contract check."""
from __future__ import annotations

import ast
import json
import sys

sys.dont_write_bytecode = True
from pathlib import Path

import yaml

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/carla_imitation")
COMMIT = "0871b52e8ff04694bf674ad128768634cebe2c4e"


def main() -> None:
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()
    commits = (REPO / "commits.txt").read_text()
    cpu_out = (REPO / "cpu_check_output.txt").read_text()

    assert d["model"].startswith("CARLA Imitation Learning")
    assert d["title"] == "Imitation Learning for Autonomous Driving in CARLA"
    assert d["arxiv"] == "2609.17757"
    assert "v1" in d["version"] and "2026-09-15" in d["version"]
    assert "cs.AI primary + cs.RO" in d["version"] and "comments 13 pages, 4 figures" in d["version"]
    assert "no journal ref" in d["version"] and "4 numbered tables/4 figures" in d["version"]
    assert "PDF not downloaded" in d["version"] and "CC BY 4.0" in d["version"]
    assert "code repo no root LICENSE" in d["version"] and "Keras/ONNX weights in repo not downloaded" in d["version"]
    assert "no journal/venue reference" in d["venue"]
    assert d["authors"] == ["Jordy Kieto"] and "Not stated" in d["affiliations"][0]
    assert "CC BY 4.0" in d["license"]["paper"]
    assert "NO root LICENSE" in d["license"]["repo"] and "license None" in d["license"]["repo"]
    assert "jordykieto/carla-imitation-learning" in d["license"]["repo"]
    assert "artifacts/policy.keras 5,635,290B" in d["license"]["repo"]
    assert "artifacts/policy.onnx 5,547,545B" in d["license"]["repo"]
    assert "1,358,211 params" in d["license"]["deps"] and "carla==0.9.16" in d["license"]["deps"]
    assert d["code"]["available"] is True and d["code"]["verified"] is True
    assert d["code"]["repo"] == "https://github.com/JordyKieto/carla-imitation-learning"
    assert d["code"]["commit"] == COMMIT
    assert COMMIT in d["code"]["release_scope"] and "2026-11-02T14:04:55Z" in d["code"]["release_scope"]
    assert "tree 58 entries/47 blobs/29,981,492B raw" in d["code"]["release_scope"]
    assert "28 selected text/code files/271,322B" in d["code"]["release_scope"]
    assert "20 Python/4,106 lines" in d["code"]["release_scope"]
    assert "excluded 19 blobs/29,710,170B" in d["code"]["release_scope"]
    assert "Keras+ONNX weights 11,182,835B" in d["code"]["release_scope"]
    assert "20 Python AST-parse pass" in d["code"]["cpu_check"] and "config.yaml PyYAML safe_load pass" in d["code"]["cpu_check"]
    assert "no tests in repo" in d["code"]["cpu_check"]
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    assert "artifacts/policy.keras 5,635,290B" in d["weights"]["available"]
    assert "jordykieto/carla-imitation-learning" in d["weights"]["available"]
    assert audit["repo_verified"] is True and audit["commit"] == COMMIT
    assert audit["paper_pages"] == 13 and audit["paper_tables"] == 4 and audit["paper_figures"] == 4
    assert audit["paper_license"] == "CC BY 4.0" and audit["paper_date"] == "2026-09-15"
    assert "NO root LICENSE" in audit["repo_license"]
    assert audit["weights_verified"] is False and audit["weights_downloaded"] is False
    assert "2609.17757v1" in source and COMMIT in source
    assert "4 numbered tables/4 figures" in source and "CC BY 4.0" in abstract
    assert "未实测" in source and "未实测" in abstract
    assert "does not change" in abstract.lower() and "does not change" in source.lower()
    assert "watchlist" in abstract.lower() and "watchlist" in source.lower()
    assert COMMIT in commits and "2026-11-02T14:04:55Z" in commits
    assert "47 blobs / 29,981,492" in commits and "28 selected text/code files / 271,322" in commits
    assert "??" not in json.dumps(d, ensure_ascii=False)

    mr = d["metrics_results"]
    assert "1,358,211 parameters" in d["method"]["pipeline"]
    assert "Table 1: RGB forward FOV90 (0.4,0,1.6)m 224^2->96^2 (96x96x3)" in mr["observations_table1"]
    assert "LiDAR 32ch 50m 50k pts/s BEV 64x64x1" in mr["observations_table1"]
    assert "waypoints 25x3 (2m spacing)" in mr["observations_table1"]
    assert "448 recordings" in mr["training_table2"] and "236,882 five-frame windows ~3.3h 20Hz" in mr["training_table2"]
    assert "straight 89.47%/left 5.85%/right 4.67%" in mr["training_table2"]
    assert "epoch10 released val loss 1.53e-3, MAE throttle .017/brake .017/steer .013, turn F1 .78" in mr["offline_table3"]
    assert "epochs50-53 val loss .70e-3" in mr["offline_table3"]
    assert "hours" in mr["closed_loop_qualitative"] and "NOT YET RUN" in mr["closed_loop_qualitative"]
    assert "single 90deg front RGB" in mr["limits"] and "no S5 work-zone/LEAD/B2D0.0.4" in mr["limits"]
    assert "未实测" in d["notes"][-1]

    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False
    assert comp["b2d_eval"] is False and comp["carla_eval"] is True and comp["work_zone"] is False
    assert comp["code_available"] is True and comp["weights_in_repo"] is True
    assert comp["weights_downloaded"] is False and comp["single_front_rgb_fov90"] is True
    assert comp["lidar_bev_64"] is True and comp["privileged_waypoints"] is True and comp["s7_candidate"] is False
    assert "Compact behavioral-cloning CARLA 0.9.16 policy" in comp["blockers"][0]
    assert "author-reported qualitative" in comp["blockers"][1]
    assert "NO root LICENSE" in comp["blockers"][2]
    assert "No S5 runtime" in comp["blockers"][3]
    assert "lightweight CARLA imitation-learning baseline" in comp["s7_role"]
    assert "does not change" in comp["s7_role"].lower() and "no s5" in comp["s5_relation"].lower()
    assert cpu_out.startswith("OK:")

    # Snapshot structure and code hygiene
    root_files = sorted(p.name for p in REPO.iterdir() if p.is_file())
    assert root_files == ["ABSTRACT.md", "FACTS.json", "SOURCE.md", "commits.txt", "cpu_check_output.txt", "repo_audit.json"], root_files
    code = REPO / "code"
    assert code.is_dir()
    assert not (code / "LICENSE").exists()
    files = sorted(p for p in code.rglob("*") if p.is_file())
    py = sorted(p for p in files if p.suffix == ".py")
    assert len(files) == 28, len(files)
    assert len(py) == 20, len(py)
    assert sum(p.stat().st_size for p in files) == 271322
    py_lines = sum(len(p.read_text(errors="ignore").splitlines()) for p in py)
    assert py_lines == 4106, py_lines
    forbidden = {
        ".keras", ".onnx", ".pdf", ".png", ".jpg", ".jpeg", ".gif", ".tfrecord", ".parquet",
        ".csv", ".ipynb", ".ckpt", ".pth", ".pt", ".bin", ".safetensors", ".pyc",
    }
    for p in files:
        assert p.suffix.lower() not in forbidden, p
        assert "__pycache__" not in str(p) and ".pytest_cache" not in str(p), p
        assert p.stat().st_size < 100_000, p
    for p in py:
        ast.parse(p.read_text(errors="ignore"))
    cfg = yaml.safe_load((code / "config.yaml").read_text())
    assert cfg["carla"]["fixed_delta_seconds"] == 0.05
    assert cfg["sensors"]["camera"]["fov"] == 90 and cfg["sensors"]["camera"]["width"] == 224
    assert cfg["sensors"]["camera"]["mount"] == {"x": 0.4, "y": 0.0, "z": 1.6}
    assert cfg["sensors"]["lidar"]["channels"] == 32 and cfg["sensors"]["lidar"]["range_m"] == 50.0
    assert cfg["sensors"]["lidar"]["points_per_second"] == 50000
    assert cfg["sensors"]["lidar"]["hist"] == {"x_min": 0.0, "x_max": 30.0, "y_min": -10.0, "y_max": 10.0}
    assert cfg["waypoints"]["path_len"] == 25
    assert cfg["data"]["stack_size"] == 5 and cfg["data"]["vision_resize"] == [96, 96]
    assert cfg["training"]["batch_size"] == 409 and cfg["training"]["learning_rate"] == 0.003
    assert cfg["training"]["train_split"] == 0.7 and cfg["training"]["seed"] == 42
    req = (code / "requirements.txt").read_text()
    assert "carla==0.9.16" in req and "tensorflow==2.20.0" in req and "tf2onnx" in req
    readme = (code / "README.md").read_text()
    assert "CARLA 0.9.16" in readme and "Hugging Face" in readme
    assert "jordykieto/carla-imitation-learning" in (code / "README.md").read_text() or "jordykieto/carla-imitation-learning" in readme
    assert "policy.keras" in readme and "policy.onnx" in readme
    assert "236,882" in readme and "FOV 90" in readme
    claims = (code / "paper/CLAIMS.md").read_text()
    assert "1,358,211 parameters" in claims and "NO" not in claims[:5]
    assert "U: **not claimed**" in claims
    policy = (code / "model/policy.py").read_text()
    assert "def build_policy(" in policy and "tf.keras.layers.MultiHeadAttention(num_heads=4, key_dim=64)" in policy
    assert 'out = tf.keras.layers.Dense(3, name="controls")(x)' in policy
    assert 'tf.keras.layers.Embedding(input_dim=stack_size, output_dim=256)' in policy
    for name in ["collect.py", "preprocess.py", "train.py", "drive.py", "export_onnx.py",
                 "model/metrics.py", "dataset/records.py", "dataset/windows.py",
                 "vehicle/vehicle_sensors.py", "vehicle/vehicle_waypoints.py", "vehicle/vehicle_telemetry.py"]:
        assert (code / name).stat().st_size > 100, name
    sensors = (code / "vehicle/vehicle_sensors.py").read_text()
    assert "CONFIG[\"sensors\"][\"lidar\"]" in sensors
    waypoints = (code / "vehicle/vehicle_waypoints.py").read_text()
    assert "class Waypoints" in waypoints
    assert not list(code.rglob("test_*.py")) and not list(code.rglob("*_test.py"))

    print("OK: CARLA Imitation Learning paper/HTML/GitHub code contract check (CPU only).")
    print("  arXiv 2609.17757v1 (2026-09-15, cs.AI primary + cs.RO, comments 13 pages/4 figures, code/data/policy link, no journal ref; HTML 4 numbered tables/4 figures; PDF not downloaded; paper CC BY 4.0; Jordy Kieto; affiliation not stated)")
    print("  repo JordyKieto/carla-imitation-learning main commit 0871b52e8ff04694bf674ad128768634cebe2c4e (2026-11-02T14:04:55Z; created 2026-09-15; API size 26,608KB; NO root LICENSE/license None; tree 58 entries/47 blobs/29,981,492B raw; snapshot 6 root files + code/ 28 files/271,322B (20 Python/4,106 lines) excluding 19 blobs/29,710,170B (Keras+ONNX weights 11,182,835B, assets 10,287,619B, PDF 3,096,937B, results/samples); no weights downloaded)")
    print("  method: 1,358,211-param multimodal BC at 20Hz CARLA 0.9.16: 5-frame history front RGB FOV90 224^2->96^2, 32ch LiDAR BEV 64x64 (x0-30m |y|<10m), telemetry 5 (two duplicates), 25 HD-map lane waypoints 2m (privileged map+GT ego pose; debug waypoints drawn in RGB); per-modality encoders + 2 Transformer blocks + throttle/brake/steer; Town01/Town02 448 recordings/236,882 windows ~3.3h (89.47% straight)/53 epochs, released epoch-10")
    print("  results (paper HTML, 未实测): Table3 epoch10 val loss1.53e-3, MAE throttle.017/brake.017/steer.013, turn F1.78, MSE .84/.98/1.57e-3; epochs50-53 .70e-3/MAE .008/.004/.006/F1.82; closed-loop author-reported qualitative (hours no collision, unseen town, recovery), Table4 quantitative protocol NOT YET RUN")
    print("  CPU checks: 20 Python/4,106 lines AST-pass; config.yaml safe_load pass (dt0.05/FOV90 224/LiDAR32ch 50m 64x64/25 waypoints/batch409 lr.003/split.7); no tests in repo; no GPU/CARLA/TensorFlow/ONNX/weights run")
    print("  caveats: privileged HD-map waypoints/GT ego pose + debug waypoints in RGB; qualitative-only closed loop; no traffic/weather, 2 maps, 89% straight; repo NO LICENSE (paper CC BY 4.0 only); Keras/ONNX weights/HF model+dataset not downloaded/verified; single 90deg front RGB + LiDAR BEV not fixed-rig6V+radar; no S5 work-zone/LEAD/B2D0.0.4; lightweight CARLA BC baseline/evidence-audit watchlist; not S7/S5; 未实测")


if __name__ == "__main__":
    main()
