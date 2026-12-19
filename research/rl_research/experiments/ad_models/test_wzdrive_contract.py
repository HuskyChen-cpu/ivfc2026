#!/usr/bin/env python3
"""CPU-only WZDrive paper/HTML/curated GitHub code contract check."""
from __future__ import annotations

import ast
import collections
import json
import tomllib

import sys

sys.dont_write_bytecode = True
from pathlib import Path

import yaml

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/wzdrive")
COMMIT = "4baade26aa3c3ca16431bef050eee38fb34e8786"


def main() -> None:
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()
    commits = (REPO / "commits.txt").read_text()
    cpu_out = (REPO / "cpu_check_output.txt").read_text()

    assert d["model"].startswith("WZDrive")
    assert d["title"] == "Trajectory Prediction for Autonomous Driving in Road Construction Zones Using Human-in-the-Loop Driving Data"
    assert d["arxiv"] == "2610.12747"
    assert "v1" in d["version"] and "2026-10-08" in d["version"] and "cs.RO" in d["version"]
    assert "4 numbered tables/4 figures" in d["version"] and "PDF not downloaded" in d["version"]
    assert "CC BY 4.0" in d["version"] and "no venue/journal ref" in d["version"]
    assert d["authors"] == ["Shuo Zhang", "Aman Sunesh", "Semiha Ergan", "Kaan Ozbay"]
    assert any("New York University" in a for a in d["affiliations"])
    assert "CC BY 4.0" in d["license"]["paper"]
    assert "NO root LICENSE" in d["license"]["repo"] and "participant data" in d["license"]["repo"]
    assert "shuoz/WZDrive" in d["license"]["repo"] and "shuoz/WZDrive-checkpoints" in d["license"]["repo"]
    assert "CARLA-SUMO" in d["license"]["deps"] and "RTX 4090" in d["license"]["deps"]
    assert d["code"]["available"] is True and d["code"]["verified"] is True
    assert d["code"]["repo"] == "https://github.com/shuo9898-zs/WZDrive"
    assert d["code"]["commit"] == COMMIT
    assert COMMIT in d["code"]["release_scope"] and "2026-12-10T17:13:59Z" in d["code"]["release_scope"]
    assert "801 entries/652 blobs/30,116,267B" in d["code"]["release_scope"]
    assert "140 selected project/core files/935,588B" in d["code"]["release_scope"]
    assert "121 Python/34,269 lines" in d["code"]["release_scope"]
    assert "121 Python AST-pass" in d["code"]["cpu_check"] and "torch missing" in d["code"]["cpu_check"]
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    assert "shuoz/WZDrive-checkpoints" in d["weights"]["available"]
    assert audit["repo_verified"] is True and audit["commit"] == COMMIT
    assert audit["paper_tables"] == 4 and audit["paper_figures"] == 4 and audit["paper_date"] == "2026-10-08"
    assert audit["paper_license"] == "CC BY 4.0"
    assert "NO root LICENSE" in audit["repo_license"] and "LAformer/MTR/QCNet Apache-2.0" in audit["repo_license"]
    assert audit["weights_verified"] is False and audit["weights_downloaded"] is False
    assert "2610.12747v1" in source and COMMIT in source
    assert "4 numbered tables/4 figures" in source and "未实测" in source and "未实测" in abstract
    assert "does not change AlignDrive" in source and "does not change AlignDrive" in abstract
    assert "S5 work-zone" in source and "S5 work-zone" in abstract and "未实测" in d["notes"][-1]
    assert COMMIT in commits and "2026-12-10T17:13:59Z" in commits
    assert "652 blobs / 30,116,267" in commits and "140 selected project/core files / 935,588" in commits
    assert "NO root LICENSE" in commits and "shuoz/WZDrive-checkpoints" in commits

    mr = d["metrics_results"]
    assert "33 drivers" in mr["dataset_table1"] and "26,892" in mr["dataset_table1"] and "22,540/2,119/2,233" in mr["dataset_table1"]
    assert "Stay Ego 21.635/42.053" in mr["rule_time_series_table2"]
    assert "GRU Ego+control+WZ+lane 2.860/7.320" in mr["rule_time_series_table2"]
    assert "WZDrive (ours) 1.094+-0.022" in mr["sota_table3"] and "2.115+-0.082" in mr["sota_table3"]
    assert "without gaze 1.108/2.116" in mr["ablation_table4"]
    assert "AnchorCal 1.094/2.115, 1.345/2.539, 1.496/2.809" in mr["ablation_table4"]
    assert "33 young drivers" in mr["limits"] and "no root LICENSE" in mr["limits"]
    assert "fixed-rig" in mr["limits"]

    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False and comp["b2d_eval"] is False
    assert comp["carla_eval"] is False and comp["work_zone"] is True and comp["code_available"] is True
    assert comp["weights_downloaded"] is False and comp["s5_relevant"] is True and comp["s7_candidate"] is False
    assert "no root LICENSE" in comp["blockers"][3] and "torch missing so smoke_test.py not executed" in d["code_audit"]["cpu_run"]
    assert "does not change" in comp["s7_role"] and "S5 work-zone" in comp["s5_relation"]
    assert "未实测" in d["notes"][-1] and cpu_out.startswith("OK:")

    root_files = sorted(p.name for p in REPO.iterdir() if p.is_file())
    assert root_files == ["ABSTRACT.md", "FACTS.json", "SOURCE.md", "commits.txt", "cpu_check_output.txt", "repo_audit.json"], root_files
    code = REPO / "code"
    files = sorted(p for p in code.rglob("*") if p.is_file())
    py = sorted(p for p in files if p.suffix == ".py")
    assert len(files) == 140, len(files)
    assert len(py) == 121, len(py)
    assert sum(p.stat().st_size for p in files) == 935588
    assert sum(len(p.read_text(encoding="utf-8-sig", errors="ignore").splitlines()) for p in py) == 34269
    ext = collections.Counter(p.suffix.lower() for p in files)
    assert ext[".py"] == 121 and ext[".yaml"] == 6 and ext[".md"] == 4 and ext[".toml"] == 1
    assert ext[".txt"] == 1 and ext[".json"] == 1 and ext[""] == 6
    forbidden = {".pt", ".pth", ".ckpt", ".npy", ".npz", ".jpg", ".jpeg", ".png", ".gif", ".mp4", ".svg", ".pdf", ".csv", ".sh", ".cu", ".cpp", ".h", ".yml", ".pyc"}
    for p in files:
        assert p.suffix.lower() not in forbidden, p
        assert "__pycache__" not in str(p) and ".pytest_cache" not in str(p), p
    bom = []
    for p in py:
        raw = p.read_bytes()
        if raw.startswith(b"\xef\xbb\xbf"):
            bom.append(p.relative_to(code).as_posix())
        ast.parse(raw.decode("utf-8-sig"))
    assert len(bom) == 4, bom
    assert "ours/scripts/train_pipeline.py" in bom and "ours/src/wztarf/data/targets.py" in bom
    yml = sorted(p for p in files if p.suffix.lower() in {".yaml", ".yml"})
    assert len(yml) == 6
    for p in yml:
        yaml.safe_load(p.read_text(encoding="utf-8-sig"))
    js = sorted(p for p in files if p.suffix.lower() == ".json")
    assert len(js) == 1 and js[0].name == "sample_manifest.json"
    manifest = json.loads(js[0].read_text())
    assert {s["participant"] for s in manifest["samples"]} == {"P10"}
    toml = tomllib.loads((code / "ours/pyproject.toml").read_text())
    assert toml["project"]["name"] == "wztarf" and toml["project"]["requires-python"] == ">=3.10"
    assert any("torch>=2.3" in x for x in toml["project"]["dependencies"])
    readme = (code / "README.md").read_text()
    assert "26,892 trajectory windows" in readme and "1,183" not in readme  # README states totals, paper table has 1,183
    assert "Hugging Face" in readme and "AnchorCal" in readme and "smoke_test.py" in readme
    assert "1,183" in abstract and "33 drivers" in abstract
    smoke = (code / "smoke_test.py").read_text()
    assert "tuple(pred.shape) == (1,6,25,2)" in smoke and "random; no accuracy claim" in smoke
    cfg = yaml.safe_load((code / "ours/configs/wz.yaml").read_text())
    assert cfg["data"]["fps"] == 5 and cfg["data"]["history_steps"] == 10 and cfg["data"]["future_steps"] == 25
    assert cfg["model"]["d_model"] == 128 and cfg["model"]["num_modes"] == 6
    assert cfg["model"]["topology_mode"] == "workzone" and cfg["model"]["use_controls"] is True
    assert cfg["model"]["use_gaze"] is True and cfg["model"]["use_workers"] is True
    assert cfg["canonical_pipeline"]["anchor_calibration"]["structural_output"]["trainable_params"] == 16770
    pipeline = (code / "ours/scripts/train_pipeline.py").read_text(encoding="utf-8-sig")
    for token in ["Phase", "ProgressFix", "HEADONLY", "TARGET", "AnchorCal", "anchor_calibrated.pt"]:
        assert token in pipeline, token
    docs = (code / "docs/BASELINES.md").read_text()
    assert "14 confirmed table checkpoints" in docs and "three AnchorCal seeds" in docs
    assert "22,540 train, 2,119 validation, and 2,233 test" in (code / "docs/REPRODUCIBILITY.md").read_text()
    assert "Apache License" in (code / "baselines/LAformer/LICENSE").read_text()
    assert "MIT License" in (code / "baselines/PGP/LICENSE").read_text()
    assert "MIT License" in (code / "baselines/RouteFormer/LICENSE").read_text()
    skill = (code / ".agents/skills/wzdrive/SKILL.md").read_text()
    assert "WZDrive" in skill and "smoke" in skill.lower()
    assert not list(code.rglob("*.pt")) and not list(code.rglob("*.jpg")) and not list(code.rglob("*.png"))

    print("OK: WZDrive paper/HTML/curated GitHub code contract check (CPU only).")
    print("  arXiv 2610.12747v1 (2026-10-08, cs.RO/cs.AI/cs.LG, no comments/journal ref, HTML 4 numbered tables/4 figures, PDF not downloaded, paper CC BY 4.0; Shuo Zhang*/Aman Sunesh*/Semiha Ergan/Kaan Ozbay, NYU)")
    print("  repo shuo9898-zs/WZDrive main commit 4baade26aa3c3ca16431bef050eee38fb34e8786 (2026-12-10T17:13:59Z; created 2026-09-15; API size 20,145KB; NO root LICENSE; tree 801 entries/652 blobs/30,116,267B raw; curated snapshot 6 root files + code/ 140 files/935,588B (121 Python/34,269 lines; 6 YAML/4 MD/1 TOML/1 TXT/1 JSON/6 no-ext=5 LICENSE+.gitignore) excluding 512 blobs/29,180,679B (297 baseline/other Python, 86 JPG, 40 PNG, 18 PT tensors 7,385,841B, 13 MD, 12 YAML, 7 TXT, 13 CPP/CU/H, 4 SH, 4 JSON, 3 YML/SVG/CSV, 2 TOML, 7 no-ext; vendored baselines except licenses); HF dataset shuoz/WZDrive + checkpoints shuoz/WZDrive-checkpoints not downloaded/verified)")
    print("  dataset/model: WZDrive-Data DualSense CARLA-SUMO human-in-loop, 1,183 segments/33 drivers/26,892 windows/~3.7h at 5Hz, 3 work-zone layouts/6 scenario conditions S1-S6, 2s observation (10 frames) -> 5s future (25 positions), modalities ego/controls/gaze/agents/VR worker/RGB/seg/UI/lane map/work-zone; splits 22,540/2,119/2,233; WZDrive modality encoders + six-stage Phase A -> Phase B -> ProgressFix -> HeadOnly -> Direct-K6 -> AnchorCal; K=6 trajectories 25x2; package wztarf Python>=3.10/numpy>=1.24/PyYAML>=6.0/torch>=2.3; RTX4090 experiments")
    print("  results (paper HTML, 未实测): Table2 K=1 Stay 21.635/42.053, CV 7.237/16.896, LSTM 2.988/7.513, Transformer 2.876/7.284, GRU 2.860/7.320; Table3 K=6 with WZ WZDrive 1.094+-0.022/2.115+-0.082 (-7.18%/-13.18% vs LAformer with WZ/DeMo without WZ), PGP 1.286/2.749->1.260/2.742, MTR 1.317/2.660->1.299/2.567, Forecast-MAE 1.373/2.650->1.264/2.475, LAformer 1.204/2.662->1.179/2.550, DeMo 1.514/2.436->1.281/2.462, RouteFormer 2.106/4.023->2.050/3.847, MM-GRU 1.234/2.682->1.124/2.242; Table4 full 1.103/2.119 vs without gaze 1.108/2.116, without controls 1.293/2.419, without WZ/workers 1.187/2.390; AnchorCal Set1/Set2/Set3 1.094/2.115, 1.345/2.539, 1.496/2.809")
    print("  CPU checks: 121 Python AST pass (UTF-8-BOM decode; 4 BOM files), 6 YAML safe_load, 1 JSON, pyproject tomllib; static README/pyproject/wz.yaml/smoke_test shape (1,6,25,2)/run.py/docs BASELINES+REPRODUCIBILITY/SKILL/sample_manifest P10/train_pipeline AnchorCal; torch missing so smoke_test.py not run; no GPU/CUDA/model/training/data/checkpoint; no __pycache__/.pyc")
    print("  caveats: human-in-loop simulator data only (33 young drivers/one institution/3 layouts/6 scenarios); ego trajectory prediction 2s->5s only, no closed-loop control/planner/3D perception/6V/LiDAR/radar; gaze ablation limited; repo no root LICENSE + mixed/missing baseline licenses (DeMo/Forecast-MAE no standalone LICENSE); HF data/checkpoints not downloaded; no CARLA0.9.16/B2D0.0.4/fixed-rig/S5 runtime/LEAD; S5 work-zone human-in-loop dataset/trajectory-prediction benchmark watchlist; not deployable S7/S5 policy/teacher; does not change AlignDrive->SparseDriveV2->HiP-AD order, SafeDriveVLA fallback, or S5 LEAD/CaRL teacher route; 未实测")


if __name__ == "__main__":
    main()
