#!/usr/bin/env python3
"""CPU-only X-MOS code-level/metadata/license + pure-NumPy synthetic check."""
from __future__ import annotations
import ast
import importlib.util
import json
import sys

sys.dont_write_bytecode = True
from pathlib import Path
import numpy as np
import yaml

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/xmos")
CODE = REPO / "code"


def main() -> None:
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()
    commits = (REPO / "commits.txt").read_text()

    assert d["model"] == "X-MOS" and d["arxiv"] == "2612.10540"
    assert "v1" in d["version"] and "2026-12-07" in d["version"] and "cs.RO" in d["version"]
    assert "9 pages" in d["version"] and "5 figures" in d["version"] and "3 tables" in d["version"]
    assert "10.1109/ICRA57385.2026.11696227" in d["version"]
    assert "nonexclusive-distrib 1.0" in d["license"]["paper"] and "2026 IEEE" in d["license"]["paper"]
    assert "MIT" in d["license"]["repo"] and "2022 Benedikt Mersch" in d["license"]["repo"]
    assert len(d["authors"]) == 5 and d["authors"][0] == "Minjae Lee" and d["authors"][-1] == "Suwon Lee"
    assert any("Gyeongsang National University" in a for a in d["affiliations"])
    assert d["code"]["available"] is True and d["code"]["verified"] is True
    assert d["code"]["repo"] == "https://github.com/MinChoi0129/X-MOS"
    assert d["code"]["commit"] == "f07b6d6f7b897b61da6b988134f3b9a4d0ded4eb"
    assert "59 text/code" in d["code"]["release_scope"] and "0.12MB" in d["code"]["release_scope"]
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    assert audit["repo_verified"] is True and audit["commit"] == "f07b6d6f7b897b61da6b988134f3b9a4d0ded4eb"
    assert audit["paper_pages"] == 9 and audit["paper_tables"] == 3 and audit["paper_figures"] == 5
    assert "10.1109/ICRA57385.2026.11696227" in audit["paper_venue"]
    assert "2612.10540v1" in source and "f07b6d6f7b897b61da6b988134f3b9a4d0ded4eb" in source and "未实测" in source
    assert "does not change" in abstract and "未实测" in abstract and "watchlist" in abstract.lower()
    assert "f07b6d6f7b897b61da6b988134f3b9a4d0ded4eb" in commits and "Restructure" in commits

    mr = d["metrics_results"]
    assert "Case001 Ouster .786/.471" in mr["table1_baselines"] and "Case007 All .831/.670" in mr["table1_baselines"]
    assert "Case007 All .831/.670 (O .776, V .386" in mr["table1_baselines"]
    assert "Case008 Velodyne MLA Teacher Generation .644/.634" in mr["table2_ablation"]
    assert "Case010 All (ours) .831/.717" in mr["table2_ablation"] and "O .799, V .486, Omni .643, A .824, L .757, Solid .791" in mr["table2_ablation"]
    assert "Apollo-Southbay Velodyne VLS-128 test IoU .779" in mr["table3_zero_shot"]
    assert "Sipailou Campus Avia Livox val .978/test .948" in mr["table3_zero_shot"]
    assert "SemanticKITTI Velodyne HDL-64E val .432/test .569" in mr["table3_zero_shot"]
    assert "5-6x" in mr["limits"] and "4DMOS" in mr["limits"]
    assert "??" not in json.dumps(d, ensure_ascii=False)

    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False and comp["carla_eval"] is False
    assert comp["work_zone"] is False and comp["code_available"] is True and comp["s7_candidate"] is False
    assert comp["lidar_mos_cross_sensor"] is True
    assert "watchlist" in comp["s7_role"] and "does not change" in comp["s7_role"]
    assert "no S5" in comp["s5_relation"]
    assert "未实测" in d["notes"][-1]

    files = sorted(p.name for p in REPO.iterdir() if p.is_file())
    assert files == ["ABSTRACT.md", "FACTS.json", "SOURCE.md", "commits.txt", "cpu_check_output.txt", "repo_audit.json"], files
    code_files = [p for p in CODE.rglob("*") if p.is_file()]
    assert len(code_files) == 59, len(code_files)
    assert not any(p.suffix.lower() in {".pt", ".pth", ".ckpt", ".h5", ".bin", ".label", ".png", ".pdf"} for p in code_files)
    license_text = (CODE / "LICENSE").read_text()
    assert "MIT License" in license_text and "Copyright (c) 2022 Benedikt Mersch & Cyrill Stachniss" in license_text
    readme = (CODE / "README.md").read_text()
    for token in ("X-MOS", "ICRA 2026", "4DMOS", "MinkowskiEngine", "HeLiMOS", "Ouster", "Velodyne", "Aeva", "Avia",
                  "config/xmos/5_student.yaml", "test_zero_shot.sh"):
        assert token in readme, token
    req = (CODE / "requirements.txt").read_text()
    for token in ("numpy<2", "pytorch_lightning==2.5.1", "kiss-icp==1.2.3", "diskcache", "pydantic>=2"):
        assert token in req, token
    docker = (CODE / "docker/Dockerfile").read_text()
    assert "12.8.1" in docker and "torch==2.7.1" in docker and "github.com/NVIDIA/MinkowskiEngine" in docker
    assert "patch_minkowski_engine.sh" in docker

    cfg = yaml.safe_load((CODE / "config/xmos/5_student.yaml").read_text())["training"]
    assert cfg["kd_mode"] == "sensor_aware" and cfg["lambda_ce"] == 0.3 and cfg["lambda_kd"] == 0.7
    assert cfg["temperature"] == 3.0 and cfg["is_distill_mode"] is True
    assert cfg["keep_training_weights"] == "checkpoints/helimos_mla_32to16.ckpt"
    for t in ("O_teacher_weights", "A_teacher_weights", "L_teacher_weights", "V_teacher_weights"):
        assert cfg[t].startswith("checkpoints/") and cfg[t].endswith(".ckpt"), t
    stages = []
    for name, idx in (("1_mla_128to64.yaml", 0), ("2_mla_64to32.yaml", 1), ("3_mla_32to16.yaml", 2)):
        c = yaml.safe_load((CODE / "config/xmos" / name).read_text())["training"]
        assert c["pseudo_beam_down"] is True and c["distill_chain"] == [128, 64, 32, 16] and c["distill_stage_index"] == idx
        stages.append(c["id"])
    assert stages == ["helimos_mla_128to64", "helimos_mla_64to32", "helimos_mla_32to16"]
    vcfg = yaml.safe_load((CODE / "config/xmos/4_velodyne_teacher.yaml").read_text())["training"]
    assert vcfg["train"] == ["Velodyne/train.txt"] and vcfg["keep_training_weights"] == "checkpoints/helimos_mla_32to16.ckpt"
    assert yaml.safe_load((CODE / "config/test/full_range.yaml").read_text())["mos"]["max_range_mos"] == -1.0
    for name in ("ouster", "velodyne", "aeva", "avia", "all", "omni", "solid"):
        assert (CODE / f"config/baseline/{name}.yaml").exists()
    for name in ("student_attention.yaml", "student_average.yaml", "student_random_init.yaml"):
        assert (CODE / f"config/ablation/{name}").exists()

    py_files = sorted(CODE.rglob("*.py"))
    assert len(py_files) == 30, len(py_files)
    total_lines = 0
    for p in py_files:
        src = p.read_text(errors="ignore")
        total_lines += src.count("\n") + 1
        ast.parse(src, filename=str(p))
    assert total_lines == 2469, total_lines
    yaml_files = sorted(CODE.rglob("*.yaml"))
    assert len(yaml_files) == 16, len(yaml_files)
    for p in yaml_files:
        yaml.safe_load(p.read_text())
    assert len(list(CODE.rglob("*.sh"))) == 7
    for rel in ("XMOS_train.py", "XMOS_test.py", "XMOS_precache.py", "networks/mos4d.py", "distillation/beam_down.py",
                "datasets/sensors.py", "tests/equivalence/make_synthetic_helimos.py"):
        assert (CODE / rel).exists(), rel

    def load(name: str, path: Path):
        spec = importlib.util.spec_from_file_location(name, path)
        mod = importlib.util.module_from_spec(spec)
        sys.modules[name] = mod
        spec.loader.exec_module(mod)
        return mod

    sensors = load("xmos_sensors_contract", CODE / "datasets/sensors.py")
    assert [(s.name, s.key, s.index) for s in sensors.SENSORS] == [
        ("Ouster", "O", 0), ("Velodyne", "V", 1), ("Aeva", "A", 2), ("Avia", "L", 3)
    ]
    assert sensors.TEACHER_KEYS == ("O", "A", "V", "L")
    assert sensors.SENSOR_NAME_TO_INDEX == {"Ouster": 0, "Velodyne": 1, "Aeva": 2, "Avia": 3}
    assert sensors.DEFAULT_SENSOR_INDEX == 0

    synth = load("xmos_synth_contract", CODE / "tests/equivalence/make_synthetic_helimos.py")
    assert synth.N_SCANS == 44
    assert {k: (v.start, v.stop) for k, v in synth.SPLITS.items()} == {"train": (0, 24), "val": (24, 34), "test": (34, 44)}
    assert synth.SENSORS["Ouster"][0] == 128 and synth.SENSORS["Velodyne"][0] == 16
    hit = synth.ray_box(np.zeros(3), np.array([[1.0, 0.0, 0.0], [0.0, 1.0, 0.0], [-1.0, 0.0, 0.0]]),
                        np.array([1.0, -1.0, -1.0]), np.array([2.0, 1.0, 1.0]))
    assert np.isclose(hit[0], 1.0) and np.isinf(hit[1]) and np.isinf(hit[2])
    rng = np.random.default_rng(0)
    expected = {"Ouster": (46080, 611), "Velodyne": (5760, 119), "Aeva": (10240, 564), "Avia": (5760, 126)}
    for name in ("Ouster", "Velodyne", "Aeva", "Avia"):
        pts, lab = synth.scan(name, 0, rng)
        assert pts.shape == (expected[name][0], 3) and pts.dtype == np.float32
        assert int((lab == synth.MOVING).sum()) == expected[name][1]
        assert np.all(np.isfinite(pts)) and lab.shape == (len(pts),)
    assert "CPU-only" in d["notes"][0] and "30 Python/2,469" in d["code_audit"]["cpu_run"]

    print("OK: X-MOS code-level/metadata/license + pure-NumPy synthetic contract check (CPU only).")
    print("  arXiv 2612.10540v1 (2026-12-07, cs.RO/cs.CV, 9 pages/5 figures/3 tables; arXiv nonexclusive-distrib 1.0 + IEEE ICRA 2026 accepted-version © 2026 IEEE personal-use notice; Gyeongsang National University; DOI 10.1109/ICRA57385.2026.11696227)")
    print("  repo MinChoi0129/X-MOS commit f07b6d6f7b897b61da6b988134f3b9a4d0ded4eb (2026-11-24); root LICENSE MIT Copyright (c) 2022 Benedikt Mersch & Cyrill Stachniss (4DMOS); tree 59 blobs/0.12MB; snapshot code/ 59 files/0.12MB; no weights/checkpoints/data; no GPU/torch/MinkowskiEngine")
    print("  method: 4DMOS/MinkowskiEngine sensor-specific expert teachers Ouster OS2-128 O/Velodyne VLP-16 V/Aeva Aeries II A/Livox Avia L; multi-level pseudo beam-down 128->64->32->16 (M=[64,32,16],K=[128,64,32],p0.5) to MP16; sensor-aware multi-teacher distillation using sensor type as privileged info (lambda .3/.7,temp3), 5-6x training time same params")
    print("  results (paper): TableI baselines All .831/.670 (O .776,V .386,Omni .581,A .795,L .723,Solid .759); TableII Case010 ours val .831 test .717 (O .799,V .486,Omni .643,A .824,L .757,Solid .791) vs random-init .689/attention .636/average .646; TableIII zero-shot Apollo-Southbay .779, Sipailou Livox .978/.948, SemanticKITTI HDL-64E .432/.569 (4DMOS original .719/.652)")
    print("  CPU checks: 30 Python/2,469 lines AST-pass; 16 YAML parse; stage/student/full-range config checks; pure-NumPy synthetic HeLiMOS generator ray_box and frame0 scan shapes/moving counts (Ouster 46080/611, Velodyne 5760/119, Aeva 10240/564, Avia 5760/126); sensor registry checks; no torch/MinkowskiEngine/GPU/data/checkpoint/CARLA")
    print("  caveats paper IEEE personal-use/accepted-version terms; repo MIT preserves 4DMOS copyright; 4DMOS/MinkowskiEngine/HeLiMOS external; perception MOS only, not CARLA0.9.16/B2D/fixed-rig6V/S5/planner; LiDAR cross-sensor MOS watchlist; not S7/S5; 未实测")


if __name__ == "__main__":
    main()
