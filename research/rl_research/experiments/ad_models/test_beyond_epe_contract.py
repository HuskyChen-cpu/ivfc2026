#!/usr/bin/env python3
"""CPU-only Beyond Endpoint Error paper/HTML/Zenodo code contract check."""
from __future__ import annotations

import ast
import json
import subprocess
import sys

sys.dont_write_bytecode = True
from pathlib import Path

import yaml

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/beyond_epe")
SHA256 = "0be4320dd169ef0314e0b02c10733c08613e39215cfefccf19119d8ffbb43eba"


def main() -> None:
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()
    commits = (REPO / "commits.txt").read_text()
    cpu_out = (REPO / "cpu_check_output.txt").read_text()

    assert d["model"].startswith("Beyond Endpoint Error")
    assert d["title"] == "Beyond Endpoint Error: Evaluating Event-Based Optical Flow by Driving Outcomes"
    assert d["arxiv"] == "2612.13148"
    assert "v1" in d["version"] and "2026-12-08" in d["version"] and "cs.CV" in d["version"]
    assert "comments 19 pages (9 main + 10 supplementary), 8 figures" in d["version"]
    assert "no journal ref" in d["version"] and "HTML 17 numbered tables" in d["version"]
    assert "PDF not downloaded" in d["version"] and "CC BY 4.0" in d["version"]
    assert "GPL-3.0 OF_EV_SNN" in d["version"] and "weights/checkpoints and dataset not included/downloaded" in d["version"]
    assert "no journal/venue reference" in d["venue"]
    assert d["authors"] == ["Joseph Mitchell", "Marika Taylor", "Luca Arnaboldi"]
    assert "University of Birmingham" in d["affiliations"] and "University College London" in d["affiliations"]
    assert "CC BY 4.0" in d["license"]["paper"]
    assert "24973638" in d["license"]["repo"] and "license MIT" in d["license"]["repo"]
    assert "GNU GPL v3" in d["license"]["repo"] and "Copyright (c) 2024 Yi Tian" in d["license"]["repo"]
    assert "DSEC CC BY-SA 4.0" in d["license"]["repo"]
    assert "1,350 CARLA 0.9.13 hazard encounters" in d["license"]["deps"]
    assert "carla==0.9.13" in d["license"]["deps"] and "torch2.13" in d["license"]["deps"]
    assert d["code"]["available"] is True and d["code"]["verified"] is True
    assert d["code"]["repo"] == "https://doi.org/10.5281/zenodo.24973638"
    assert d["code"]["commit"] is None
    assert "record 24973638" in d["code"]["release_scope"] and "beyond_epe_code.zip 578,462B" in d["code"]["release_scope"]
    assert SHA256 in d["code"]["release_scope"]
    assert "archived tree 224 files/2,627,362B" in d["code"]["release_scope"]
    assert "222 selected text/code files/1,207,446B" in d["code"]["release_scope"]
    assert "91 Python/23,710 lines" in d["code"]["release_scope"]
    assert "excluded 2 data files/1,419,916B" in d["code"]["release_scope"]
    assert "91 Python AST-parse pass" in d["code"]["cpu_check"]
    assert "100 JSON json.loads pass" in d["code"]["cpu_check"]
    assert "av_model tests python -m av_model.tests.run_all all tests passed (65 ok checks, 4 SKIPPED no capture)" in d["code"]["cpu_check"]
    assert "flow.test_batch_infer fails import torch" in d["code"]["cpu_check"]
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    assert "checkpoints/ only .keep" in d["weights"]["available"]
    assert audit["repo_verified"] is True and audit["commit"] is None
    assert audit["paper_pages"] == 19 and audit["paper_tables"] == 17 and audit["paper_figures"] == 8
    assert audit["paper_license"] == "CC BY 4.0" and audit["paper_date"] == "2026-12-08"
    assert "Zenodo record 24973638 license MIT" in audit["repo_license"]
    assert audit["weights_verified"] is False and audit["weights_downloaded"] is False
    assert "2612.13148v1" in source and SHA256 in source
    assert "17 numbered tables" in source and "CC BY 4.0" in abstract
    assert "未实测" in source and "未实测" in abstract
    assert "does not change" in abstract.lower() and "does not change" in source.lower()
    assert "watchlist" in abstract.lower() and "watchlist" in source.lower()
    assert "24973638" in commits and SHA256 in commits
    assert "224 files / 2,627,362" in commits and "222 selected text/code files / 1,207,446" in commits
    assert "??" not in json.dumps(d, ensure_ascii=False)

    mr = d["metrics_results"]
    assert "all: 18.0/17.1/3.7%" in mr["collision_table2"]
    assert "S4 36.3/33.3/10.4" in mr["collision_table2"] and "S9 43.7/53.3/20.0" in mr["collision_table2"]
    assert "EPE poor predictor" in mr["flow_error_tables8_9"] and "0.38-0.46" in mr["flow_error_tables8_9"]
    assert "OF 243->96, SD 231->171, ST 50->31" in mr["flow_error_tables8_9"]
    assert "from <1% to 46%" in mr["flow_error_tables8_9"]
    assert "Open-loop evaluation" in mr["protocol_limits"] and "CARLA 0.9.13 synthetic DVS" in mr["protocol_limits"]
    assert "未实测" in d["notes"][-1]

    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False
    assert comp["b2d_eval"] is False and comp["carla_eval"] is True and comp["work_zone"] is False
    assert comp["code_available"] is True and comp["event_camera"] is True
    assert comp["open_loop_protocol"] is True and comp["weights_missing"] is True and comp["s7_candidate"] is False
    assert "Event-based optical-flow evaluation dataset/protocol" in comp["blockers"][0]
    assert "DVS 640x480 FOV58.6" in comp["blockers"][1]
    assert "Network checkpoints not included" in comp["blockers"][2]
    assert "Licensing mixed" in comp["blockers"][3]
    assert "S7/S5 event-perception / safety-metric evaluation watchlist" in comp["s7_role"]
    assert "does not change" in comp["s7_role"].lower() and "no s5" in comp["s5_relation"].lower()
    assert cpu_out.startswith("OK:")
    root_files = sorted(p.name for p in REPO.iterdir() if p.is_file())
    assert root_files == ["ABSTRACT.md", "FACTS.json", "SOURCE.md", "commits.txt", "cpu_check_output.txt", "repo_audit.json"], root_files
    code = REPO / "code"
    assert code.is_dir()
    files = sorted(p for p in code.rglob("*") if p.is_file())
    py = sorted(p for p in files if p.suffix == ".py")
    assert len(files) == 222, len(files)
    assert len(py) == 91, len(py)
    assert sum(p.stat().st_size for p in files) == 1207446
    py_lines = sum(len(p.read_text(errors="ignore").splitlines()) for p in py)
    assert py_lines == 23710, py_lines
    forbidden = {
        ".npy", ".npz", ".csv", ".png", ".jpg", ".jpeg", ".gif", ".pdf", ".zip",
        ".parquet", ".tfrecord", ".ckpt", ".pth", ".pt", ".bin", ".safetensors", ".pyc",
    }
    for p in files:
        assert p.suffix.lower() not in forbidden, p
        assert "__pycache__" not in str(p) and ".pytest_cache" not in str(p), p
        assert p.stat().st_size < 600_000, p
    for p in py:
        ast.parse(p.read_text(errors="ignore"))
    json_files = sorted(code.rglob("*.json"))
    yml_files = sorted(code.rglob("*.yml")) + sorted(code.rglob("*.yaml"))
    assert len(json_files) == 100 and len(yml_files) == 2
    for p in json_files:
        json.loads(p.read_text())
    for p in yml_files:
        yaml.safe_load(p.read_text())
    sh_files = sorted(code.rglob("*.sh"))
    assert len(sh_files) == 11
    for p in sh_files:
        subprocess.run(["bash", "-n", str(p)], check=True)
    assert not (code / "capture/scenarios/scenario_matrix.csv").exists()
    assert not (code / "third_party/OF_EV_SNN/results/carla_eval/dsec_validity_prior.npy").exists()
    assert not list(code.rglob("*.pth")) and not list(code.rglob("*.pt"))
    assert (code / "checkpoints/.keep").exists()

    # Licenses and code/text evidence
    root_lic = (code / "LICENSE").read_text()
    assert "MIT License" in root_lic and "Beyond Endpoint Error" in root_lic
    assert "GNU GENERAL PUBLIC LICENSE" in (code / "third_party/OF_EV_SNN/LICENSE").read_text()
    assert "MIT License" in (code / "third_party/SDformerFlow/LICENSE").read_text()
    assert "Copyright (c) 2024 Yi Tian" in (code / "third_party/SDformerFlow/LICENSE").read_text()
    readme = (code / "README.md").read_text()
    assert "1,350 hazard encounters recorded in CARLA 0.9.13" in readme
    assert "python -m av_model.tests.run_all" in readme
    assert "GNU GPL v3" in readme and "MIT" in readme and "Scenario Quality" not in readme
    req = (code / "requirements.txt").read_text()
    assert "numpy==2.2.6" in req and "torch==2.13.0" in req
    req_c = (code / "requirements-carla.txt").read_text()
    assert "carla==0.9.13" in req_c
    assert "CARLA 0.9.13" in (code / "setup.sh").read_text() or "0.9.13" in (code / "setup/install_carla.sh").read_text()
    assert "def plan(" in (code / "av_model/control/rss.py").read_text()
    assert "def choose_action(" in (code / "av_model/control/policy.py").read_text()
    assert "def run_case(" in (code / "av_model/eval/run_case.py").read_text()
    assert "CASES" in (code / "capture/record/capture_scenario.py").read_text()
    assert "def choose" not in (code / "av_model/tests/run_all.py").read_text()
    assert "all tests passed" in (code / "av_model/tests/run_all.py").read_text()
    for name in [
        "av_model/tests/test_rss.py", "av_model/tests/test_policy.py", "av_model/tests/test_bicycle.py",
        "av_model/tests/test_experiments.py", "capture/record/tests/test_event_writer.py",
        "capture/record/tests/test_kinematics.py", "flow/test_batch_infer.py",
        "third_party/OF_EV_SNN/test_carla_event_binning.py",
        "third_party/SDformerFlow/carla_eval/test_representation_match.py",
    ]:
        assert (code / name).stat().st_size > 100, name

    print("OK: Beyond Endpoint Error paper/HTML/Zenodo code contract check (CPU only).")
    print("  arXiv 2612.13148v1 (2026-12-08, cs.CV, comments 19 pages (9 main + 10 supplementary), 8 figures, code Zenodo link, no journal ref; HTML 17 numbered tables; PDF not downloaded; paper CC BY 4.0; Univ Birmingham/UCL; 3 authors)")
    print("  Zenodo record 24973638 DOI 10.5281/zenodo.24973638 (published 2026-12-08 rev4; license MIT; beyond_epe_code.zip 578,462B md5 e64ff8654a69a64d632fb21eda1614fb sha256 0be4320dd169ef0314e0b02c10733c08613e39215cfefccf19119d8ffbb43eba; archive 224 files/2,627,362B; snapshot code/ 222 files/1,207,446B (91 Python/23,710 lines) excluding scenario_matrix.csv 190,988B + dsec_validity_prior.npy 1,228,928B; root MIT/OF_EV_SNN GPL-3.0/SDformerFlow MIT; checkpoints only .keep)")
    print("  method: CARLA 0.9.13 1,350 staged hazard encounters (10 cases S1-S10 x3 sites x3 ego speeds x3 variants x5 illuminations); DVS 640x480 FOV58.6 20ms windows; dense GT flow from depth+instance+poses; open-loop RSS planner + kinematic bicycle; networks OF_EV_SNN 1.2M SNN IF / SDformerFlow 54.9M SNN PSN / STTFlowNet-en4 57.5M ANN; controlled flow damage")
    print("  results (paper HTML, 未实测): Table II collisions OF18.0%/SD17.1%/ST3.7% (S4 36.3/33.3/10.4, S9 43.7/53.3/20.0); EPE AUROC 0.38-0.46; divergence error AUROC .57/.58/.46; Table VIII GT TTC collisions OF243->96/SD231->171/ST50->31, GT lateral 243->188/231->169/50->38; similar-EPE damage causes <1%-46% collisions")
    print("  CPU checks: 91 Python/23,710 lines AST-pass; 100 JSON/2 YML/11 shell parse pass; av_model.tests.run_all all tests passed (65 ok checks, 4 skipped no capture); capture record tests 6+9 passed; flow.test_batch_infer fails import torch; OF_EV_SNN test missing hdf5plugin; SDformerFlow test missing torch; no GPU/CARLA/weights/data run")
    print("  caveats: open-loop/oracle hazard mask; CARLA0.9.13 synthetic DVS only; 3 networks differ in neuron/arch/size/input; weights missing (OF published, SD/ST not published); mixed MIT/GPL-3.0/MIT license; no SNN latency/energy measurement; no S7/S5/fixed-rig/B2D0.0.4/LEAD; event-perception/safety-metric evaluation watchlist; not S7/S5; 未实测")


if __name__ == "__main__":
    main()
