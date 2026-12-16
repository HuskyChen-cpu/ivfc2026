#!/usr/bin/env python3
"""CPU-only PEMs4CAD code-level/metadata/license + Python/MATLAB/README audit check."""
from __future__ import annotations
import ast
import importlib.util
import json
import math
import sys

sys.dont_write_bytecode = True
from pathlib import Path
import numpy as np

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/pems4cad")
CODE = REPO / "code"


def main() -> None:
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()
    commits = (REPO / "commits.txt").read_text()

    assert d["model"] == "PEMs4CAD" and d["arxiv"] == "2612.23484"
    assert "v1" in d["version"] and "2026-12-15" in d["version"] and "cs.RO" in d["version"]
    assert "5 pages" in d["version"] and "2 tables" in d["version"] and "5 figures" in d["version"]
    assert "CC BY 4.0" in d["version"]
    assert d["license"]["paper"] == "CC BY 4.0 (arXiv abs license)"
    assert "MIT License" in d["license"]["repo"] and "Luca Lusvarghi" in d["license"]["repo"]
    assert len(d["authors"]) == 5 and d["authors"][0] == "Luca Lusvarghi" and d["authors"][-1] == "Jaime Torres Gisbert"
    assert any("Universidad Miguel Hernandez" in a for a in d["affiliations"])
    assert d["code"]["available"] is True and d["code"]["verified"] is True
    assert d["code"]["repo"] == "https://github.com/umh-networked-systems-lab/PEMs4CAD"
    assert d["code"]["commit"] == "a186c7a1a0f386b55a29ca9e8b4bfb31d736286c"
    assert "12 text/code" in d["code"]["release_scope"] and "2 PNG" in d["code"]["release_scope"]
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    assert audit["repo_verified"] is True and audit["commit"] == "a186c7a1a0f386b55a29ca9e8b4bfb31d736286c"
    assert audit["paper_pages"] == 5 and audit["paper_tables"] == 2 and audit["paper_figures"] == 5
    assert "MIT" in audit["repo_license"]
    assert "2612.23484v1" in source and "a186c7a1a0f386b55a29ca9e8b4bfb31d736286c" in source and "未实测" in source
    assert "does not change" in abstract and "未实测" in abstract and "watchlist" in abstract.lower()
    assert "a186c7a1a0f386b55a29ca9e8b4bfb31d736286c" in commits
    assert "Delete Matlab/getPositionEstimationError.asv" in commits and "releases: 0" in commits

    mr = d["metrics_results"]
    assert "max RMSE <0.069" in mr["fit_quality"] and "3.5e-3" in mr["fit_quality"]
    assert "<0.027m" in mr["fit_quality"] and "<0.3deg" in mr["fit_quality"] and "<0.02" in mr["fit_quality"]
    assert "OS2-128 detection 0.0057/7.05, validation 0.0081/9.65" in mr["detection_probability_fit"]
    assert "OS2-64 detection 0.0079/6.05, validation 0.0113/6.1" in mr["detection_probability_fit"]
    assert "OS1-64 detection 0.0145/7.1, validation 0.018/4.8" in mr["detection_probability_fit"]
    assert "D_max=250m" in mr["domain_detection_ranges"] and "OS2-128 240m detection/170m validation" in mr["domain_detection_ranges"]
    assert "OS2-64 190m/160m" in mr["domain_detection_ranges"] and "OS1-64 120m/100m" in mr["domain_detection_ranges"]
    assert "2,621,440" in mr["lidar_config_table"] and "+/-25deg" in mr["lidar_config_table"]
    assert "3.5e-3" in mr["kl_table"] and "9.8e-3" in mr["kl_table"] and "3.7e-2" in mr["kl_table"]
    assert "1.3e-2" in mr["kl_table"]
    assert "0.981172" in mr["cpu_sanity"] and "0.786440" in mr["cpu_sanity"] and "1.0038" in d["code_audit"]["cpu_run"]
    assert "MATLAB OS1-64 validation heading mean" in mr["limits"]
    assert "XXXX.XXXXX" in mr["limits"]

    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False and comp["carla_eval"] is False
    assert comp["work_zone"] is False and comp["code_available"] is True and comp["s7_candidate"] is False
    assert comp["perception_error_model"] is True and comp["fixed_rig_lidar_match"] is False
    assert "watchlist" in comp["s7_role"] and "does not change" in comp["s7_role"]
    assert "no S5" in comp["s5_relation"]
    assert "未实测" in d["notes"][-1]

    # Snapshot + license + README/MATLAB/Python static checks
    files = sorted(p.name for p in REPO.iterdir() if p.is_file())
    assert files == ["ABSTRACT.md", "FACTS.json", "SOURCE.md", "commits.txt", "cpu_check_output.txt", "repo_audit.json"], files
    code_files = sorted(p.relative_to(CODE).as_posix() for p in CODE.rglob("*") if p.is_file())
    expected_code = sorted([
        ".gitignore", "LICENSE", "README.md", "index.html",
        "Python/PEMs_Example.py", "Python/pems.py",
        "Matlab/PEMs_Example.m", "Matlab/getExistenceProbability.m",
        "Matlab/getHeadingEstimationError.m", "Matlab/getObjectDetectionProbability.m",
        "Matlab/getPositionEstimationError.m", "Matlab/validateInputs.m",
    ])
    assert code_files == expected_code, code_files
    assert not any(p.suffix.lower() in {".png", ".jpg", ".jpeg", ".pt", ".pth", ".ckpt", ".h5", ".pdf", ".mat"} for p in CODE.rglob("*"))
    license_text = (CODE / "LICENSE").read_text()
    assert "MIT License" in license_text and "Copyright (c) 2026 Luca Lusvarghi" in license_text
    readme = (CODE / "README.md").read_text()
    for token in ("Object detection probability", "Longitudinal position estimation error", "Lateral position estimation error",
                  "Heading estimation error", "Existence probability", "a = 0.0057, b = 7.05", "a = 0.0081, b = 9.65",
                  "a = 0.0079, b = 6.05", "a = 0.0113, b = 6.1", "a = 0.0145, b = 7.1", "a = 0.018, b = 4.8",
                  "a = 1.0038, b = 0.0133, c = 1.8569", "Table I.", "Table VI.", "XXXX.XXXXX"):
        assert token in readme, token
    assert readme.count("<b>Table ") >= 6
    py_src = (CODE / "Python/pems.py").read_text()
    assert "1.0038 + np.exp((0.0133 * d) ** 1.8569)" in py_src
    assert "mean = 0038" in (CODE / "Matlab/getHeadingEstimationError.m").read_text()
    assert "1.0038" not in (CODE / "Matlab/getHeadingEstimationError.m").read_text()
    for p in CODE.rglob("*.py"):
        ast.parse(p.read_text(), filename=str(p))
    for token in ("OS2-128", "OS2-64", "OS1-64", "D_max = 250", "validateInputs"):
        assert token in (CODE / "Matlab/getObjectDetectionProbability.m").read_text() or token in (CODE / "Matlab/validateInputs.m").read_text()

    # CPU-only Python runtime checks
    spec = importlib.util.spec_from_file_location("pems4cad_python_contract", CODE / "Python/pems.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules["pems4cad_python_contract"] = mod
    spec.loader.exec_module(mod)

    expected_p100 = {
        ("OS2-128", "detection"): (0.0057, 7.05),
        ("OS2-128", "validation"): (0.0081, 9.65),
        ("OS2-64", "detection"): (0.0079, 6.05),
        ("OS2-64", "validation"): (0.0113, 6.1),
        ("OS1-64", "detection"): (0.0145, 7.1),
        ("OS1-64", "validation"): (0.018, 4.8),
    }
    for (lidar, stage), (a, b) in expected_p100.items():
        got = mod.get_object_detection_probability(lidar, stage, 100, 0)
        assert isinstance(got, float) and 0.0 <= got <= 1.0
        assert math.isclose(got, math.exp(-((a * 100.0) ** b)), rel_tol=1e-12, abs_tol=1e-15), (lidar, stage, got)
    assert abs(mod.get_object_detection_probability("OS2-128", "detection", 100, 0) - 0.9811723154704329) < 1e-12
    assert abs(mod.get_object_detection_probability("OS2-128", "validation", 100, 0) - 0.8773211575197698) < 1e-12
    assert abs(mod.get_object_detection_probability("OS2-64", "detection", 100, 0) - 0.7864397094289282) < 1e-12
    assert abs(mod.get_object_detection_probability("OS2-64", "validation", 100, 0) - 0.12153499881363923) < 1e-12
    assert abs(mod.get_object_detection_probability("OS1-64", "detection", 100, 0) - 8.42728250156423e-07) < 1e-15
    assert abs(mod.get_object_detection_probability("OS1-64", "validation", 100, 0) - 5.056777273143018e-08) < 1e-15
    vec = mod.get_object_detection_probability("OS2-128", "detection", np.array([50.0, 100.0]), 0)
    assert isinstance(vec, np.ndarray) and vec.shape == (2,) and vec[0] > vec[1]
    vec_ang = mod.get_object_detection_probability("OS2-64", "validation", np.array([10.0, 30.0]), np.array([0.0, 15.0]))
    assert isinstance(vec_ang, np.ndarray) and vec_ang.shape == (2,)

    mod.set_seed(42)
    x, y = mod.get_position_estimation_error("OS2-128", "detection", 100, 0)
    assert abs(x - 0.7684343333827879) < 1e-12 and abs(y - 0.019250429696560947) < 1e-12
    mod.set_seed(42)
    x2, y2 = mod.get_position_estimation_error("OS2-128", "detection", 100, 0)
    assert abs(x - x2) < 1e-15 and abs(y - y2) < 1e-15
    mod.set_seed(42)
    h1 = mod.get_heading_estimation_error("OS2-128", "detection", 100, 0)
    h2 = mod.get_heading_estimation_error("OS2-128", "detection", 100, 0)
    assert isinstance(h1, float) and isinstance(h2, float) and math.isfinite(h1) and math.isfinite(h2) and abs(h1) > 0 and abs(h2) > 0
    mod.set_seed(42)
    e1 = mod.get_existence_probability("OS2-128", "detection", 100, 0)
    e2 = mod.get_existence_probability("OS2-128", "detection", 100, 0)
    assert 0.0 <= e1 <= 1.0 and 0.0 <= e2 <= 1.0 and isinstance(e1, float)
    xv, yv = mod.get_position_estimation_error("OS2-64", "validation", np.array([10.0, 20.0]), np.array([0.0, 0.0]))
    assert isinstance(xv, np.ndarray) and xv.shape == (2,) and np.all(np.isfinite(xv)) and np.all(np.isfinite(yv))
    hv = mod.get_heading_estimation_error("OS1-64", "validation", np.array([10.0, 30.0]), 0)
    assert isinstance(hv, np.ndarray) and hv.shape == (2,)
    ev = mod.get_existence_probability("OS1-64", "validation", np.array([10.0, 30.0]), 0)
    assert isinstance(ev, np.ndarray) and ev.shape == (2,) and np.all((ev >= 0) & (ev <= 1))

    def expect_error(ident: str, fn) -> None:
        try:
            fn()
        except mod.PEMsError as exc:
            assert exc.identifier == ident, (exc.identifier, ident)
        else:
            raise AssertionError(f"expected PEMsError {ident}")

    expect_error("validateInputs:outOfDomain", lambda: mod.get_object_detection_probability("OS2-128", "detection", 251, 0))
    expect_error("validateInputs:outOfDomain", lambda: mod.get_object_detection_probability("OS2-64", "detection", 51, 15))
    expect_error("validateInputs:outOfDomain", lambda: mod.get_object_detection_probability("OS1-64", "validation", 21, 60))
    expect_error("validateInputs:outOfDomain", lambda: mod.get_position_estimation_error("OS2-128", "validation", 171, 0))
    expect_error("validateInputs:outOfDomain", lambda: mod.get_heading_estimation_error("OS1-64", "detection", 121, 0))
    expect_error("validateInputs:outOfDomain", lambda: mod.get_existence_probability("OS2-64", "validation", 161, 0))
    # detection probability uses D_max=250 after angle gating; error/confidence use tighter per-config ranges
    assert mod.get_object_detection_probability("OS2-128", "detection", 241, 0) > 0
    assert mod.get_object_detection_probability("OS2-128", "detection", 250, 0) > 0
    expect_error("validateInputs:notSupported", lambda: mod.get_object_detection_probability("OS3-128", "detection", 100, 0))
    expect_error("validateInputs:badStage", lambda: mod.get_object_detection_probability("OS2-128", "predict", 100, 0))
    expect_error("validateInputs:negativeD", lambda: mod.get_object_detection_probability("OS2-128", "detection", -1, 0))
    expect_error("validateInputs:badNumeric", lambda: mod.get_object_detection_probability("OS2-128", "detection", True, 0))
    expect_error("validateInputs:badNumeric", lambda: mod.get_object_detection_probability("OS2-128", "detection", float("nan"), 0))
    expect_error("validateInputs:sizeMismatch", lambda: mod.get_object_detection_probability("OS2-128", "detection", np.array([10.0, 20.0]), np.array([0.0, 0.0, 0.0])))
    expect_error("validateInputs:badDmax", lambda: mod.validate_inputs("OS2-128", "detection", 10, 0, 0))
    # geometry-domain boundary: 50 m accepted at 15 deg, >50 rejected; scalar/array combinations
    mod.validate_inputs("OS2-128", "detection", 50, 15, 250)
    expect_error("validateInputs:outOfDomain", lambda: mod.validate_inputs("OS2-128", "detection", 50.1, 15, 250))
    mod.validate_inputs("OS2-128", "detection", np.array([250.0, 50.0, 20.0]), np.array([0.0, 15.0, 90.0]), 250)

    # MATLAB file has the confirmed mean=0038 typo vs Python/README 1.0038
    mat_head = (CODE / "Matlab/getHeadingEstimationError.m").read_text()
    assert "case \"OS1-64\"" in mat_head and "else  % validation" in mat_head
    assert "mean = 0038 + exp( (0.0133 .* d) .^ 1.8569 );" in mat_head
    assert "mean = 1.0038 + exp( (0.0133 .* d) .^ 1.8569 );" not in mat_head

    assert not list(CODE.rglob("*.pt")) and not list(CODE.rglob("*.h5")) and not list(CODE.rglob("*.png"))
    assert "CPU-only" in d["notes"][0]

    print("OK: PEMs4CAD code-level/metadata/license + Python/MATLAB/README audit check (CPU only).")
    print("  arXiv 2612.23484v1 (2026-12-15, cs.RO/cs.AI, 5 pages/2 tables/5 figures; CC BY 4.0; UMH Elche, Spain; no venue)")
    print("  repo umh-networked-systems-lab/PEMs4CAD commit a186c7a1a0f386b55a29ca9e8b4bfb31d736286c (2026-12-15); root LICENSE MIT; tree 16 entries/14 blobs/382KB; snapshot code/ 12 text/code files/0.07MB excluding 2 PNGs; 0 releases; README arXiv XXXX.XXXXX placeholders; no calibration dataset/bridge/weights")
    print("  method: CARLA-SUMO + Autoware CenterPoint Town04 4-lane highway stationary ego + single target 250m behind->250m ahead 50km/h 10Hz; 3 Ouster rooftop LiDAR emulations OS2-128/OS2-64/OS1-64; Bernoulli detection p=exp(-(a*d)^b), Gaussian position/heading/existence at detection+validation stages, angle/distance domain D_lim, 108 fitted parameters README tables I-VI")
    print("  reported fit: detection max RMSE<0.069 KL3.5e-3; position max RMSE<0.027m KL9.8e-3/3.7e-2; heading<0.3deg KL9.1e-3; existence<0.02 KL1.3e-2; no downstream planner/closed-loop eval")
    print("  CPU checks: Python/NumPy 2.4.6 runtime tests pass (6 configs, deterministic RNG, vector inputs, domain/error IDs, schema/path checks); static comparison confirms MATLAB OS1-64 validation heading mean='0038' (=38.0) vs Python/README 1.0038; MATLAB not executed; no CARLA/SUMO/Autoware/GPU")
    print("  caveats synthetic single-target stationary-ego highway; statistical abstraction only not planner/CARLA closed-loop/S7 fixed-rig6V/70m LiDAR/S5 work-zone; watchlist; 未实测")


if __name__ == "__main__":
    main()
