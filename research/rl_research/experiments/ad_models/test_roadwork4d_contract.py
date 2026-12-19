#!/usr/bin/env python3
"""CPU-only ROADWork4D / Dash2Sim paper/HTML/curated dataset-tools code contract check."""
from __future__ import annotations

import ast
import collections
import json
import sys
import tomllib

sys.dont_write_bytecode = True
from pathlib import Path

import numpy as np
import yaml

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/roadwork4d")
COMMIT = "3a532b5a7427cf7d35e789e7968773b52bf30e46"


def main() -> None:
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()
    commits = (REPO / "commits.txt").read_text()
    cpu_out = (REPO / "cpu_check_output.txt").read_text()

    assert d["model"].startswith("ROADWork4D")
    assert d["title"] == "Dash2Sim: Driving Simulation from the in-the-wild Dashcam Videos in Work Zones"
    assert d["arxiv"] == "2606.07366"
    assert "v2" in d["version"] and "2026-11-30" in d["version"] and "2026-06-05" in d["version"]
    assert "cs.CV" in d["version"] and "15 numbered tables/32 figures" in d["version"]
    assert "PDF not downloaded" in d["version"] and "arXiv nonexclusive-distrib 1.0" in d["version"]
    assert len(d["authors"]) == 7 and d["authors"][0] == "Anurag Ghosh" and d["authors"][-1] == "Srinivasa Narasimhan"
    assert "Carnegie Mellon University" in d["affiliations"] and "NEC Labs America" in d["affiliations"]
    assert "Massachusetts Institute of Technology" in d["affiliations"] and "UC San Diego" in d["affiliations"]
    assert "nonexclusive-distrib 1.0" in d["license"]["paper"]
    assert "Code MIT" in d["license"]["repo"] and "1,069B" in d["license"]["repo"]
    assert "ODC-By 1.0" in d["license"]["repo"] and "anuragxel/roadwork4d-dataset" in d["license"]["repo"]
    assert "Python>=3.10" in d["license"]["deps"] and "nuPlan" in d["license"]["deps"] and "OneVL" in d["license"]["deps"]
    assert d["code"]["available"] is True and d["code"]["verified"] is True
    assert d["code"]["repo"] == "https://github.com/anuragxel/roadwork4d-dataset" and d["code"]["commit"] == COMMIT
    rs = d["code"]["release_scope"]
    assert COMMIT in rs and "2026-12-07T22:15:10Z" in rs and "48 entries/44 blobs/32,880,296B raw" in rs
    assert "43 selected text/code files/1,510,111B" in rs and "25 Python/6,649 lines" in rs
    assert "31,370,185B assets/roadwork4d-banner.gif" in rs
    assert "25 Python AST pass" in d["code"]["cpu_check"] and "12 YAML safe_load pass" in d["code"]["cpu_check"]
    assert "conventions/reader import pass" in d["code"]["cpu_check"] and "4,244" in d["code"]["cpu_check"]
    assert "3,732" in d["code"]["cpu_check"] and "2,043" in d["code"]["cpu_check"]
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    assert "anuragxel/roadwork4d-dataset" in d["weights"]["available"]
    assert audit["repo_verified"] is True and audit["commit"] == COMMIT
    assert audit["paper_tables"] == 15 and audit["paper_figures"] == 32
    assert audit["paper_html_tables"] == 15 and audit["paper_html_figures"] == 32
    assert audit["paper_date"] == "2026-11-30" and audit["paper_v1_date"] == "2026-06-05"
    assert audit["paper_license"] == "arXiv nonexclusive-distrib 1.0"
    assert "MIT" in audit["repo_license"] and "ODC-By 1.0" in audit["repo_license"]
    assert audit["weights_verified"] is False and audit["weights_downloaded"] is False
    assert audit["dataset_verified"] is False and audit["dataset_downloaded"] is False
    assert "2606.07366" in source and "2026-11-30" in source and COMMIT in source
    assert "15 numbered tables/32 figures" in source and "未实测" in source and "未实测" in abstract
    assert "does not change" in source.lower() and "does not change" in abstract.lower()
    assert COMMIT in commits and "2026-12-07T22:15:10Z" in commits
    assert "44 blobs / 32,880,296" in commits and "43 selected text/code files / 1,510,111" in commits
    assert "MIT" in commits and "anuragxel/roadwork4d-dataset" in commits

    mr = d["metrics_results"]
    assert "4,244" in mr["dataset"] and "2,201" in mr["dataset"] and "3,732" in mr["dataset"] and "2,043" in mr["dataset"]
    assert "724.5 km" in mr["dataset"] and "142,863" in mr["dataset"] and "2.74M" in mr["dataset"]
    assert "1.0024" in mr["geometry_depth"] and ".072/5.83" in mr["geometry_depth"]
    assert "79.18" in mr["geometry_depth"] and "26.2 cm" in mr["geometry_depth"]
    assert "57.5/4.7" in mr["closed_loop"] and "59.7/1.6" in mr["closed_loop"]
    assert "53.0/2.2" in mr["closed_loop"] and "17.7/4.3" in mr["closed_loop"]
    assert "68.8/1.2" in mr["closed_loop"] and "62.2/0.8" in mr["closed_loop"]
    assert "1.390" in mr["e2e"] and "0.808" in mr["e2e"] and "3.326" in mr["e2e"] and "2.034" in mr["e2e"]
    assert "0.31 m -> 0.11 m" in mr["e2e"] and "65%" in mr["e2e"]
    assert "14.9 (-19%)" in mr["nvs_generative"] and "104.1" in mr["nvs_generative"]
    assert "89.7 (-14%)" in mr["nvs_generative"] and "18.5" in mr["nvs_generative"]
    assert "limits" in mr and "nuPlan" in mr["limits"] and "no CARLA0.9.16" in mr["limits"]

    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False and comp["b2d_eval"] is False
    assert comp["carla_eval"] is False and comp["work_zone"] is True and comp["code_available"] is True
    assert comp["weights_downloaded"] is False and comp["s5_relevant"] is True and comp["s7_candidate"] is False
    assert "nuPlan" in comp["blockers"][0] and "not CARLA 0.9.16" in comp["blockers"][0]
    assert "Single forward-facing monocular dashcam" in comp["blockers"][1] and "no active_scenarios" in comp["blockers"][1]
    assert "not downloaded/verified" in comp["blockers"][2] and "paper arXiv nonexclusive" in comp["blockers"][2]
    assert "watchlist" in comp["s7_role"] and "does not change" in comp["s7_role"].lower()
    assert "S5 work-zone reference" in comp["s5_relation"] and "Watchlist/reference only" in comp["s5_relation"]
    assert "未实测" in d["notes"][-1] and cpu_out.startswith("OK:")

    root_files = sorted(p.name for p in REPO.iterdir() if p.is_file())
    assert root_files == ["ABSTRACT.md", "FACTS.json", "SOURCE.md", "commits.txt", "cpu_check_output.txt", "repo_audit.json"], root_files
    code = REPO / "code"
    files = sorted(p for p in code.rglob("*") if p.is_file())
    py = sorted(p for p in files if p.suffix == ".py")
    assert len(files) == 43, len(files)
    assert len(py) == 25, len(py)
    assert sum(p.stat().st_size for p in files) == 1510111
    assert sum(len(p.read_text(encoding="utf-8").splitlines()) for p in py) == 6649
    ext = collections.Counter(p.suffix.lower() for p in files)
    assert ext[".py"] == 25 and ext[".yaml"] == 11 and ext[".yml"] == 1 and ext[".toml"] == 1
    assert ext[".md"] == 1 and ext[".txt"] == 2 and ext[""] == 2
    forbidden = {".pt", ".pth", ".ckpt", ".safetensors", ".npy", ".npz", ".pdf", ".png", ".jpg", ".jpeg", ".gif", ".mp4", ".whl", ".pyc", ".pkl", ".h5", ".bin"}
    for p in files:
        assert p.suffix.lower() not in forbidden, p
        assert "__pycache__" not in str(p) and ".pytest_cache" not in str(p), p
    assert not (code / "assets").exists()
    assert "MIT License" in (code / "LICENSE").read_text()
    for p in py:
        ast.parse(p.read_text(encoding="utf-8-sig"))
    yml = sorted(p for p in files if p.suffix.lower() in {".yaml", ".yml"})
    assert len(yml) == 12
    filters = {}
    for p in sorted((code / "scenario_filters").glob("*.yaml")):
        obj = yaml.safe_load(p.read_text())
        assert obj["_target_"].endswith("ROADWork4DScenarioFilter")
        tokens = obj["scenario_tokens"]
        assert len(tokens) == len(set(tokens))
        filters[p.stem] = set(tokens)
    env = yaml.safe_load((code / "environment.yml").read_text())
    assert env["name"] == "roadwork4d" and "ffmpeg" in env["dependencies"]
    assert len(filters) == 11
    expected_counts = {
        "roadwork4d_all": 4244, "roadwork4d_clean": 2201, "roadwork4d_clean_train": 1689,
        "roadwork4d_clean_500": 512, "roadwork4d_clean_50": 50, "roadwork4d_train_1city": 371,
        "roadwork4d_train_3city": 880, "roadwork4d_train_5city": 1159, "roadwork4d_train_10city": 1524,
        "roadwork4d_train_17city": 1689, "roadwork4d_train_debug10": 10,
    }
    assert {k: len(v) for k, v in filters.items()} == expected_counts
    assert filters["roadwork4d_clean"] <= filters["roadwork4d_all"]
    assert filters["roadwork4d_clean_500"] <= filters["roadwork4d_clean"]
    assert filters["roadwork4d_clean_50"] <= filters["roadwork4d_clean_500"]
    assert filters["roadwork4d_clean_train"] == filters["roadwork4d_train_17city"]
    assert filters["roadwork4d_train_17city"].isdisjoint(filters["roadwork4d_clean_500"])
    assert filters["roadwork4d_train_17city"] | filters["roadwork4d_clean_500"] == filters["roadwork4d_clean"]
    assert len(filters["roadwork4d_all"] - filters["roadwork4d_clean_500"]) == 3732
    assert len(filters["roadwork4d_all"] - filters["roadwork4d_clean"]) == 2043
    for n in ("1city", "3city", "5city", "10city", "17city"):
        assert filters[f"roadwork4d_train_{n}"] <= filters["roadwork4d_train_17city"]
    assert filters["roadwork4d_train_debug10"] <= filters["roadwork4d_all"]
    snippets = (code / "snippets.txt").read_text().splitlines()
    assert len(snippets) == 4244 and set(snippets) == filters["roadwork4d_all"]
    toml = tomllib.loads((code / "pyproject.toml").read_text())
    assert toml["project"]["name"] == "roadwork4d" and toml["project"]["version"] == "1.0.0"
    assert "MIT" in str(toml["project"]["license"])
    assert "numpy>=1.23" in toml["project"]["dependencies"] and "scipy>=1.10" in toml["project"]["dependencies"]
    assert "anuragxel/roadwork4d-dataset" in toml["project"]["urls"]["Dataset"]
    readme = (code / "README.md").read_text()
    assert "ODC-By 1.0" in readme and "MIT" in readme and "4,244" in readme and "2,201" in readme
    assert "3,732" in readme and "2,043" in readme and "512" in readme and "1,689" in readme
    assert "anuragxel/roadwork4d-dataset" in readme
    sys.path.insert(0, str(code))
    import conventions as C
    import reader
    assert len(C.CATEGORIES) == 11
    assert C.category_id("cone") == 2 and C.category_id("Person") == 1
    assert C.category_name(10) == "temporary traffic control message board"
    assert C.SOURCE_FPS == 5 and C.EGO_TRAJECTORY_FPS == 10 and C.VIDEO_FPS == 30
    assert C.IMAGE_W == 1920 and C.IMAGE_H == 1080 and C.EGO_CAMERA_HEIGHT_M == 1.5
    K = C.K_matrix()
    assert K.shape == (3, 3) and np.all(np.isfinite(K)) and K[0, 0] > 0
    q = np.array([0.1, 0.2, 0.3, 0.4]); q = q / np.linalg.norm(q)
    assert np.allclose(C.quat_wxyz_to_xyzw(C.quat_xyzw_to_wxyz(q)), q)
    parsed = reader.parse_snippet_name("san_antonio_0dcb23fcd9c643bc9b41ec533abf0959_000001_09690_snippet")
    assert parsed.city == "San Antonio" and parsed.segment == 1 and parsed.offset == 9690
    assert reader.snippet_city("los_angeles_1338eb5829f44445b966d56add63feb9_000000_06090_snippet") == "Los Angeles"
    for method in ["future_xy", "past_xy", "future_poses", "ego_state_at", "boxes_at", "lanes", "buildings", "depth", "sfm_points3D", "tracking_2d", "osm"]:
        assert callable(getattr(reader.Snippet, method)), method
    assert not any("torch" in p.read_text(errors="ignore") for p in py)

    print("OK: ROADWork4D / Dash2Sim paper/HTML/curated dataset-tools GitHub code contract check (CPU only).")
    print("  arXiv 2606.07366 v1 2026-06-05 / v2 2026-11-30 (cs.CV, no comments/journal ref, HTML v2 15 numbered tables/32 figures, PDF not downloaded, paper arXiv nonexclusive-distrib 1.0; 7 authors CMU/NEC Labs America/MIT/UC San Diego; project page cs.cmu.edu/~dash2sim)")
    print("  repo anuragxel/roadwork4d-dataset main commit 3a532b5a7427cf7d35e789e7968773b52bf30e46 (2026-12-07T22:15:10Z; created 2026-09-24; API size 113,369KB; 23 stars/4 forks; Code MIT; tree 48 entries/44 blobs/32,880,296B raw; curated snapshot 6 root files + code/ 43 files/1,510,111B (25 Python/6,649 lines; 11 YAML scenario_filters; 1 YML/1 TOML/1 MD/2 TXT/2 no-ext=LICENSE+.gitignore) excluding 1 GIF blob/31,370,185B assets/roadwork4d-banner.gif; dataset HF anuragxel/roadwork4d-dataset not downloaded/verified; data ODC-By 1.0 per README)")
    print("  method/data: metric geo-referenced 4D logs from monocular dashcam video via geo-anchored SfM with Street View imagery; 4,244 scenes from 4,375 ROADWork videos across 17 US cities (131 SfM failures), 724.5km, 35.2h, 633,404 frames@5Hz, 276.3M SfM points, 142,863 tracks (65.0k/77.9k), 2.74M boxes, 11 categories; ROADWork4D-CL 2,201 verified by non-reactive log replay in nuPlan interface + OSM map + IDM agents; E2E 4,244=3,732 train+512 held-out; CL 2,201=1,689 train+512; E2E-Only 2,043; reader/filters/scripts/viz snapshot (no model code)")
    print("  results (paper/README, 未实测): Table4 closed-loop CLS-NR/CLS-R PlanTF 17.7/18.0, Diffusion Planner 24.0/31.3, Pluto 32.7/40.3, PDM-Closed 53.0/53.7, Pluto Hybrid 57.5/59.7; Table5 channel-sensitive vs insensitive Pluto Hybrid 57.5/17.8 vs 68.8/1.2; Table6 OneVL Answer-Only ADE 1.390->0.808/FDE 3.326->2.034, Latent-CoT .804/2.028, CL .827/2.090, E2E-Only .847/2.146, E2E .808/2.034; lateral error .31->.11m (-65%); Table2 street imagery recon 43%->100% scale 1.5708->1.0024; Table3 Dash2Sim depth AbsRel .072/RMSE 5.83/delta1 93.71; Table7 OmniRe+Ours cFID 18.5->14.9 (-19%), LPIPS .269->.232 (-14%)")
    print("  CPU checks: 25 Python AST pass; 12 YAML safe_load pass; pyproject tomllib pass; conventions/reader import pass; scenario filter token counts (4,244/2,201/1,689/512/50/371/880/1,159/1,524/1,689/10), subset/disjoint/union relations, E2E train 3,732/E2E-only 2,043, snippets.txt 4,244 tokens; 11 categories/fps 5-10-30/quaternion roundtrip/snippet parsing pass; no dataset/nuPlan/ffmpeg/GPU/CARLA run; no __pycache__/.pyc")
    print("  caveats: single forward-facing monocular dashcam, nuPlan-specific privileged closed-loop with OSM SD maps/IDM reactive agents not CARLA/B2D, no traffic lights/EKF tracks/real-world validation, no fixed-rig 6V/LiDAR/radar/S5 runtime/LEAD; dataset not downloaded; paper arXiv nonexclusive-distrib 1.0 vs repo MIT code + README ODC-By 1.0 data; S5 work-zone environment/dataset/metadata watchlist; does not change AlignDrive->SparseDriveV2->HiP-AD order, SafeDriveVLA fallback, or S5 LEAD/CaRL teacher route; 未实测")


if __name__ == "__main__":
    main()
