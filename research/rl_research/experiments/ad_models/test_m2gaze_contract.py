#!/usr/bin/env python3
"""CPU-only M2Gaze code-level/metadata/license contract check."""
from __future__ import annotations
import ast
import gzip
import importlib.util
import json
import sys

sys.dont_write_bytecode = True
from pathlib import Path

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/m2gaze")
CODE = REPO / "code"


def main() -> None:
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()

    assert d["model"] == "M2Gaze / M2GTE" and d["arxiv"] == "2612.20092"
    assert "v1" in d["version"] and "2026-12-12" in d["version"] and "cs.CV" in d["version"]
    assert len(d["authors"]) == 9 and d["authors"][0] == "Zixin Ma" and d["authors"][-1] == "Yunchao Wei"
    assert any("Beijing Jiaotong University" in a for a in d["affiliations"])
    assert "nonexclusive-distrib 1.0" in d["license"]["paper"]
    assert "NO root LICENSE" in d["license"]["repo"] and "CC BY-NC 4.0" in d["license"]["repo"]
    assert "ModelScope" in d["license"]["repo"] and "not downloaded" in d["license"]["repo"]
    assert d["code"]["available"] is True and d["code"]["verified"] is True
    assert d["code"]["commit"] == "e13cc1a72bdec229ab3cc3a9f9d3ba401c7998c0"
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    assert audit["repo_verified"] is True and audit["commit"] == "e13cc1a72bdec229ab3cc3a9f9d3ba401c7998c0"
    assert "NO root LICENSE" in audit["repo_license"] and "CC BY-NC 4.0" in audit["repo_license"]
    assert "2612.20092v1" in source and "e13cc1a72bdec229ab3cc3a9f9d3ba401c7998c0" in source
    assert "does not change" in abstract and "未实测" in abstract and "watchlist" in abstract.lower()

    mr = d["metrics_results"]
    assert "Rel2D mean0.061/median0.040" in mr["Table1_benchmark"]
    assert "Rel3D mean0.837/median0.197" in mr["Table1_benchmark"] and "OR99.9%" in mr["Table1_benchmark"]
    assert "MVGT 0.064/0.037" in mr["Table1_benchmark"] and "54.7%" in mr["Table1_benchmark"]
    assert "1.869" in mr["3D_supervision_Table4"] and "1.620" in mr["3D_supervision_Table4"] and "0.957" in mr["3D_supervision_Table4"]
    assert "40.9%" in mr["3D_supervision_Table4"]
    assert "0.162" in mr["real_driving"] and "0.180" in mr["real_driving"] and "23.4%" in mr["real_driving"]

    # CPU code-level checks
    assert sum(1 for p in CODE.rglob("*") if p.is_file()) == 70
    assert not list(CODE.rglob("*.webp"))
    py_files = sorted(CODE.rglob("*.py"))
    assert len(py_files) == 51, len(py_files)
    total_lines = 0
    for p in py_files:
        src = p.read_text(errors="ignore")
        total_lines += src.count("\n") + 1
        ast.parse(src, filename=str(p))
    assert total_lines == 8426, total_lines
    assert not any("license" in p.name.lower() for p in CODE.rglob("*") if p.is_file())
    req = (CODE / "requirements.txt").read_text()
    for token in ("torch>=2.5,<3", "numpy>=1.26,<3", "scipy>=1.13", "opencv-python-headless>=4.10", "PyYAML>=6"):
        assert token in req, token
    readme = (CODE / "README.md").read_text()
    assert "creativecommons.org/licenses/by-nc/4.0" in readme
    assert "ModelScope" in readme and "Release pretrained M2GTE checkpoints" in readme
    assert "m2gte" in (CODE / "train.py").read_text()

    with gzip.open(CODE / "benchmark/cameras.json.gz", "rt") as fp:
        cameras = json.load(fp)
    with gzip.open(CODE / "benchmark/predictions.json.gz", "rt") as fp:
        saved = json.load(fp)
    assert len(cameras) == 19800 and sum(bool(v) for v in cameras.values()) == 19797
    assert len(saved) == 19785 and set(saved) <= set(cameras)
    for group, expected in zip(("group_01", "group_02", "group_03"), (6595, 6596, 6594)):
        assert sum(k.startswith(group + "/") for k in cameras) == 6600
        assert sum(k.startswith(group + "/") for k in saved) == expected

    spec = importlib.util.spec_from_file_location("m2gaze_metrics_contract", CODE / "benchmark/metrics.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules["m2gaze_metrics_contract"] = mod
    spec.loader.exec_module(mod)
    assert mod.vector([1, 2], 2).tolist() == [1.0, 2.0] and mod.vector([1], 2) is None
    dist = mod.distribution([1.0, 2.0, 3.0])
    assert dist["count"] == 3 and dist["mean"] == 2.0 and dist["median"] == 2.0
    sv = mod.score_view({"view": "V1", "gt_uv": [10, 10], "size": [640, 480], "K": [[1, 0, 0], [0, 1, 0], [0, 0, 1]], "T": [[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, 0]]},
                        prediction={"status": "ok", "uv_px": [10, 10]})
    assert sv["status"] == "valid" and sv["in_image"] is True and sv["relative_2d_mvgt"] == 0.0
    try:
        mod.score_view({"view": "V1", "gt_uv": [999, 10], "size": [640, 480]})
        raise AssertionError("expected invalid frozen 2D GT ValueError")
    except ValueError:
        pass

    assert not list(CODE.rglob("*.pt")) and not list(CODE.rglob("*.pth")) and not list(CODE.rglob("*.safetensors"))
    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False and comp["carla_eval"] is False
    assert comp["work_zone"] is False and comp["code_available"] is True and comp["s7_candidate"] is False
    assert comp["gaze_target_benchmark"] is True
    assert "watchlist" in comp["s7_role"] and "does not change" in comp["s7_role"]
    assert "no S5" in comp["s5_relation"]
    assert "未实测" in d["notes"][-1]

    print("OK: M2Gaze code-level/metadata/license contract check (CPU only).")
    print("  arXiv 2612.20092v1 (2026-12-12, cs.CV; arXiv nonexclusive-distrib 1.0; Beijing Jiaotong University; 9 authors; project page)")
    print("  repo Zixin-Ma/M2Gaze commit e13cc1a72bdec229ab3cc3a9f9d3ba401c7998c0 (2026-12-15); NO root LICENSE (GitHub API null); README dataset badge CC BY-NC 4.0 for ModelScope dataset not downloaded; M2GTE checkpoints TODO after acceptance; 5 upstream backbones not downloaded")
    print("  CPU checks: 70 files (full 78-file repo minus 8 webp images)/51 Python AST-pass 8,426 lines; requirements torch>=2.5/numpy/scipy/opencv>=4.10/PyYAML verified; cameras.json.gz 19,800 events (19,797 truthy) predictions.json.gz 19,785 subset groups 6,600 cameras each/saved 6,595/6,596/6,594; numpy metrics helpers vector/distribution/score_view tested; torch not installed so torch tests not run; no dataset/backbones/checkpoints/GPU/CARLA")
    print("  results (paper/project page): M2GTE Rel2D 0.061/0.040 IFR95.1%, Rel3D0.837/0.197 OR99.9%, angle6.148/3.654 deg vs MVGT0.064/0.037, Rel3D1.116/0.435 (54.7% lower median3D); direct3D rel3D0.957 vs multi-view2D1.620/single-view2D1.869 (-40.9%); MVGT real 2D error0.162 vs0.180; LBW adaptation -23.4%")
    print("  caveats synthetic 10-view cabin+road multi-occupant gaze dataset/benchmark not AD planner/CARLA; no root LICENSE/dataset CC BY-NC4.0 ModelScope/backbones/checkpoints not downloaded; CUDA GPU+C++17+torch2.10 pipeline; in-cabin human-factors gaze benchmark watchlist; not S7 fixed-rig6V/S5; 未实测")


if __name__ == "__main__":
    main()
