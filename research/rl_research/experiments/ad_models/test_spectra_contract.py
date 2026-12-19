#!/usr/bin/env python3
"""CPU-only SPECTRA paper/HTML v1/project-page/curated GitHub toolkit contract check."""
from __future__ import annotations

import ast
import collections
import importlib.util
import json
import sys
import warnings

sys.dont_write_bytecode = True
from pathlib import Path

import numpy as np
import yaml

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/spectra")
COMMIT = "44e1bb00dd684c8d3c44d19251416ce189bf97d5"


def main() -> None:
    warnings.filterwarnings("ignore", category=SyntaxWarning)
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()
    commits = (REPO / "commits.txt").read_text()
    cpu_out = (REPO / "cpu_check_output.txt").read_text()

    assert d["model"].startswith("SPECTRA")
    assert d["title"] == "SPECTRA: A Stereo Event Camera Driving Dataset for Multimodal Perception"
    assert d["arxiv"] == "2612.26043"
    assert "v1" in d["version"] and "2026-12-16" in d["version"] and "cs.CV" in d["version"] and "cs.RO" in d["version"]
    assert "14 pages, 8 figures, 9 tables" in d["version"] and "Data paper" in d["version"]
    assert "HTML 8 figures/9 tables" in d["version"] and "PDF not downloaded" in d["version"]
    assert "CC BY 4.0" in d["version"] and "BSD-3-Clause" in d["version"] and "CC BY-NC-SA 4.0" in d["version"]
    assert len(d["authors"]) == 7 and d["authors"][0] == "Jihed Dachraoui" and d["authors"][-1] == "Rémi Boutteau"
    aff = " ".join(d["affiliations"])
    assert "LITIS UR 4108" in aff and "Sorbonne Université" in aff and "ISIR UMR 7222" in aff
    assert d["project_page"].startswith("https://litis-spectra.univ-rouen.fr/") and "367.3GB external" in d["project_page"]
    assert "CC BY 4.0" in d["license"]["paper"]
    lic = d["license"]["repo"]
    assert "BSD 3-Clause" in lic and "1,501B" in lic and "CC BY-NC-SA 4.0" in lic
    deps = d["license"]["deps"]
    assert "Python 3.8+" in deps and "numpy" in deps and "hdf5plugin" in deps and "rosbag" in deps
    assert "hdf5plugin/rosbags/rosbag and no SPECTRA data" in deps
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    assert "No learned weights/checkpoints in repo" in d["weights"]["available"]
    assert "367.3GB external" in d["weights"]["available"] and "not included" in d["weights"]["available"]
    assert d["code"]["available"] is True and d["code"]["verified"] is True
    assert d["code"]["repo"] == "https://github.com/jiheddachraoui/Spectra" and d["code"]["commit"] == COMMIT
    rs = d["code"]["release_scope"]
    assert COMMIT in rs and "2026-12-17T07:26:54Z" in rs and "created 2024-11-25T10:53:10Z" in rs
    assert "pushed 2026-12-17T07:29:46Z" in rs and "API size 118,978KB" in rs and "2 stars/0 forks" in rs
    assert "113 commits" in rs and "0 releases" in rs and "tree 43 entries/37 blobs/42,814,453B raw" in rs
    assert "6 root files + code/ 23 files/98,178B" in rs and "13 Python/1,039 lines" in rs
    assert "excluded 14 docs/media files/42,716,275B" in rs and "3 GIF, 3 JPG, 5 PNG, 2 PDF, 1 MP4" in rs
    cc = d["code"]["cpu_check"]
    assert "13 Python AST (1,039 lines) pass" in cc and "1 YAML safe_load" in cc and "no test suite" in cc
    assert "hdf5plugin/rosbags/rosbag missing" in cc and "no GPU/CUDA/CARLA" in cc

    assert audit["arxiv"] == "2612.26043v1" and audit["paper_date"] == "2026-12-16"
    assert audit["paper_tables"] == 9 and audit["paper_figures"] == 8
    assert audit["paper_html_tables"] == 9 and audit["paper_html_figures"] == 8
    assert audit["paper_license"] == "CC BY 4.0"
    assert audit["authors"] == d["authors"] and audit["project_page"].startswith("https://litis-spectra.univ-rouen.fr/")
    assert audit["repo_link"] == d["code"]["repo"] and audit["repo_verified"] is True and audit["commit"] == COMMIT
    assert "BSD-3-Clause" in audit["repo_license"] and "CC BY-NC-SA 4.0" in audit["repo_license"]
    assert audit["weights_verified"] is False and audit["weights_downloaded"] is False
    assert audit["dataset_verified"] is False and audit["dataset_downloaded"] is False
    lc = audit["local_code_check"]
    assert "23 files/98,178B" in lc and "13 Python/1,039 lines" in lc and "14 docs/media files/42,716,275B" in lc
    assert "hdf5plugin/rosbags/rosbag missing" in lc and "no GPU/CUDA/CARLA" in lc
    assert "2612.26043v1" in source and "2612.26043" in abstract
    assert "未实测" in source and "未实测" in abstract and "未实测" in audit["notes"]
    assert d["unmeasured"] == "未实测" and any("未实测" in n for n in d["notes"])
    assert "does not change" in source.lower() and "does not change" in abstract.lower()
    assert COMMIT in commits and "BSD-3-Clause" in commits and "CC BY-NC-SA 4.0" in commits
    assert "43 entries / 37 blobs / 42,814,453 bytes raw" in commits
    assert "6 root files + code/ 23 selected text/code files / 98,178 bytes" in commits
    assert "113 total" in commits

    pipe = d["method"]["pipeline"]
    assert "2 Prophesee EVK4" in pipe and "2 FLIR Blackfly S" in pipe and "Ouster OS1-32" in pipe
    assert "iXblue Atlans A7" in pipe and "1280x720" in pipe and "40cm baseline" in pipe
    assert "26 curated sequences" in pipe and "24.8min" in pipe and "10.2km" in pipe and "29,553 stereo RGB pairs" in pipe
    assert "27,648 depth frames" in pipe and "25.7 billion events" in pipe and "367.3GB" in pipe
    assert "segmentation-guided" in pipe and "disparity" in pipe and "Depth Anything 3" in pipe

    mr = d["metrics_results"]
    assert "26 sequences" in mr["dataset"] and "367.3GB" in mr["dataset"] and "no CARLA0.9.16/B2D0.0.4" in mr["dataset"]
    assert "SPECTRA 2x1280x720 stereo 40cm" in mr["table1_dataset_comparison"]
    assert "2024-10-24 dawn 2/1.2/.51/1,495/1,480/0.68" in mr["table4_sequences"]
    assert "total 26/24.8/10.2/29,553/27,648/25.7" in mr["table4_sequences"]
    assert "withheld pixels δ10 .999/filled .924/AbsRel .033/RMSE4.30" in mr["table4_sequences"]
    assert "All 1,099 .221/11.1/.844" in mr["table7_monocular_depth"]
    assert "Night 50 .284/8.4/.587" in mr["table7_monocular_depth"]
    assert "KISS2.10/5.0%/1.65° vs Faster-LIO.59/1.0%/.65°" in mr["table8_odometry"]
    assert "Tunnel 2 seq 3.03km KISS29.83" in mr["table8_odometry"]
    assert "All432: SGM41%,6.32,66.1%,.727" in mr["table9_stereo_event_depth"]
    assert "fine2.60,55.9%,.847" in mr["table9_stereo_event_depth"]
    lim = mr["limitations"]
    assert "one city (Rouen)" in lim and "one night sequence and two tunnel sequences" in lim
    assert "5.9%" in lim and "3.6-22ms" in lim and "semantic segmentation/object detection" in lim
    assert "367.3GB not downloaded" in lim and "no CARLA0.9.16/B2D0.0.4" in lim

    ca = d["code_audit"]
    assert "GitHub jiheddachraoui/Spectra" in ca["repo_check"] and "44e1bb00" in ca["repo_check"]
    assert "113 commits" in ca["repo_check"] and "BSD-3-Clause" in ca["repo_check"] and "42,814,453B raw" in ca["repo_check"]
    assert "Snapshot 6 root files + code/ 23 files/98,178B" in ca["contents"]
    assert "excluded docs/media 14 assets 42,716,275B" in ca["contents"]
    assert "toolkit/spectra 7 Python" in ca["contents"] and "stereo_labels.py 166" in ca["contents"]
    assert "13 Python AST (1,039 lines) pass" in ca["tests_runtime"] and "no test suite" in ca["tests_runtime"]
    assert "hdf5plugin/rosbags/rosbag missing" in ca["tests_runtime"]
    assert "BSD 3-Clause LICENSE 1,501B" in ca["license_note"] and "CC BY-NC-SA 4.0" in ca["license_note"]

    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False and comp["b2d_eval"] is False
    assert comp["carla_eval"] is False and comp["work_zone"] is False and comp["code_available"] is True
    assert comp["weights_downloaded"] is False and comp["s5_relevant"] is False and comp["s7_candidate"] is False
    assert "367.3GB external SPECTRA release not downloaded" in comp["blockers"][0]
    assert "forward stereo event cameras" in comp["blockers"][1] and "not S7 fixed-rig 6V" in comp["blockers"][1]
    assert "24.8min one city" in comp["blockers"][2] and "CC BY-NC-SA 4.0 non-commercial" in comp["blockers"][2]
    assert "No action/policy/teacher output" in comp["blockers"][3]
    assert "watchlist only" in comp["s7_role"].lower() and "does not change" in comp["s7_role"].lower()
    assert "watchlist only" in comp["s5_relation"].lower()

    root_files = sorted(p.name for p in REPO.iterdir() if p.is_file())
    assert root_files == ["ABSTRACT.md", "FACTS.json", "SOURCE.md", "commits.txt", "cpu_check_output.txt", "repo_audit.json"], root_files
    assert sorted(p.name for p in REPO.iterdir()) == sorted(root_files + ["code"])
    code = REPO / "code"
    files = sorted(p for p in code.rglob("*") if p.is_file())
    py = sorted(p for p in files if p.suffix == ".py")
    assert len(files) == 23 and len(py) == 13
    assert sum(p.stat().st_size for p in files) == 98178
    assert sum(len(p.read_text(encoding="utf-8", errors="ignore").splitlines()) for p in py) == 1039
    ext = collections.Counter(p.suffix.lower() if p.suffix else p.name for p in files)
    assert ext[".py"] == 13 and ext[".md"] == 4 and ext[".launch"] == 1 and ext[".yaml"] == 1 and ext[".txt"] == 1
    assert ext[".gitignore"] == 2 and ext["LICENSE"] == 1
    forbidden = {".png", ".jpg", ".jpeg", ".gif", ".webp", ".svg", ".pdf", ".mp4", ".pt", ".pth", ".ckpt", ".safetensors", ".npy", ".npz", ".pkl", ".pickle", ".whl", ".pyc", ".bin", ".zip", ".bag"}
    for p in files:
        assert p.suffix.lower() not in forbidden, p
        assert "__pycache__" not in str(p) and ".pytest_cache" not in str(p), p
        assert "docs/media" not in p.relative_to(code).as_posix(), p
    for p in py:
        ast.parse(p.read_text(encoding="utf-8", errors="ignore"))
    yml = yaml.safe_load((code / "toolkit" / "faster_lio" / "ouster32.yaml").read_text())
    assert yml["common"]["lid_topic"] == "/ouster/points" and yml["preprocess"]["scan_line"] == 32
    assert yml["preprocess"]["lidar_type"] == 3 and yml["mapping"]["det_range"] == 150.0
    readme = (code / "README.md").read_text()
    assert "SPECTRA" in readme and "367 GB" in readme and "26" in readme and "29,553" in readme
    assert "27,648" in readme and "25.7 billion" in readme and "litis-spectra.univ-rouen.fr" in readme
    assert "BSD 3-Clause" in readme and "CC BY-NC-SA 4.0" in readme
    lic_txt = (code / "LICENSE").read_text()
    assert "BSD 3-Clause License" in lic_txt and "Copyright (c) 2024, jiheddachraoui" in lic_txt
    notes = (code / "docs" / "DATA_NOTES.md").read_text()
    assert "3.6 ms to 22 ms" in notes and "5.9 %" in notes and "Not part of v1.0" in notes
    fmt = (code / "docs" / "DATA_FORMAT.md").read_text()
    assert "calib.yaml" in fmt and "events/left.h5" in fmt
    treq = (code / "toolkit" / "requirements.txt").read_text()
    assert "numpy" in treq and "opencv-python" in treq and "h5py" in treq and "hdf5plugin" in treq and "pyyaml" in treq
    ds = (code / "toolkit" / "spectra" / "dataset.py").read_text()
    assert "class Sequence" in ds and "def sequence_ids" in ds
    ev = (code / "toolkit" / "spectra" / "events.py").read_text()
    assert "import hdf5plugin" in ev and "class EventFile" in ev and "def render" in ev
    sl = (code / "toolkit" / "spectra" / "stereo_labels.py").read_text()
    assert "def label_right" in sl and "def complete_disparity" in sl and "def warp_to_right" in sl
    toolreadme = (code / "toolkit" / "README.md").read_text()
    assert "Python 3.8 or newer" in toolreadme and "SPECTRA v1.0 has no labels of its own yet" in toolreadme
    # Pure CPU smoke on helper modules without importing package __init__ (hdf5plugin missing).
    spec = importlib.util.spec_from_file_location("spectra_depth", code / "toolkit" / "spectra" / "depth.py")
    depth_mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(depth_mod)
    flat = np.ones((16, 16), np.float32)
    assert not depth_mod.edge_band(flat, radius=1).any()
    step = np.ones((16, 16), np.float32); step[:, 8:] = 2.0
    band = depth_mod.edge_band(step, radius=1)
    assert band.any() and not band[:, 0].any()
    spec2 = importlib.util.spec_from_file_location("spectra_semantic", code / "toolkit" / "spectra" / "semantic.py")
    sem = importlib.util.module_from_spec(spec2)
    spec2.loader.exec_module(sem)
    ids = np.arange(len(sem.CLASSES), dtype=np.uint8)[None, :]
    colours = sem.ids_to_colours(ids)
    assert np.array_equal(sem.colours_to_ids(colours), ids)
    assert sem.VOID == 255 and sem.CLASS_ID["road"] == 0 and len(sem.CLASSES) == 19

    lines = [
        "OK: SPECTRA paper/HTML v1/project-page/curated GitHub toolkit contract check (CPU only).",
        "  arXiv 2612.26043v1 (2026-12-16, cs.CV primary+cs.RO, comments 14 pages/8 figures/9 tables Data paper Dataset URL, no journal ref, HTML 8 figures/9 tables, PDF not downloaded, paper CC BY 4.0; 7 authors Jihed Dachraoui/Anass El Moudni/Elsa Planterose/Sébastien Kramm/Hind Laghmara/Fabio Morbidi/Rémi Boutteau; Universite Rouen Normandie/INSA Rouen Normandie/Universite Le Havre Normandie LITIS UR 4108 + Sorbonne Universite ISIR UMR 7222; project page https://litis-spectra.univ-rouen.fr/)",
        "  repo jiheddachraoui/Spectra main commit 44e1bb00dd684c8d3c44d19251416ce189bf97d5 (2026-12-17T07:26:54Z; created 2024-11-25T10:53:10Z; pushed 07:29:46Z; API 118,978KB; 2 stars/0 forks; BSD-3-Clause LICENSE 1,501B code; data CC BY-NC-SA 4.0; 113 commits; 0 releases; tree 43 entries/37 blobs/42,814,453B raw; snapshot 6 root + code/ 23 files/98,178B (13 Python/1,039 lines; 4 MD; 1 .launch; 1 YAML; 1 TXT; 2 .gitignore; LICENSE); excluded 14 docs/media/42,716,275B (3 GIF/3 JPG/5 PNG/2 PDF/1 MP4); no weights/checkpoints/data/PDF)",
        "  dataset: 26 sequences, 24.8min, 10.2km, 4 days, 29,553 stereo RGB pairs, 27,648 depth frames, 25.7B events, 367.3GB external not downloaded; rig 2 Prophesee EVK4 1280x720 40cm GPS-aligned 20Hz trigger + 2 FLIR Blackfly S 1280x720 46cm + Ouster OS1-32 32ch 1024x20Hz + iXblue Atlans A7 RTK GNSS/INS 200Hz; per-sequence calibration; dense depth up to50m from LiDAR+segmentation fill + sparse/support/moving/disparity layers; semantic/object labels and split planned not v1.0; toolkit Sequence/EventFile/StereoRig/label_right/raw_bag scripts, requirements numpy/cv2/PIL/yaml/h5py/hdf5plugin + rosbag/rosbags",
        "  results (paper HTML v1, 未实测): dense labels agree raw LiDAR 91% pixels (97.8% excluding 3px band), trajectory within0.13m withheld INS, fine-tuned SE-CFF -33% disparity error unseen; Table7 Depth Anything3 zero-shot metric All 1,099 .221/11.1/.844 (Night .284/8.4/.587; median-scaled .189/.876); Table8 KISS-ICP ATE2.10/RPE5.0%/Rot1.65° vs Faster-LIO .59/1.0%/.65° overall, tunnel KISS29.83 vs Faster-LIO5.62; Table9 stereo event depth all432 SGM MAE6.32/1PE66.1%/δ1.727, SE-CFF zero3.89/63.2%/.809, fine2.60/55.9%/.847 (night .499/.720/.740)",
        "  CPU checks: 13 Python AST (1,039 lines), 1 YAML safe_load, static README/LICENSE/docs/toolkit/requirements/source pass; pure CPU smoke edge_band constant/step and semantic colour-id roundtrip pass; no tests in repo; local hdf5plugin/rosbags/rosbag missing and 367.3GB data not downloaded so toolkit import/scripts/event HDF5/ROS bag/eval not run; no GPU/CUDA/CARLA; no __pycache__/.pyc",
        "  caveats: 24.8min one city Rouen, one night + two tunnel sequences, OS1-32 sparse thin structures, map-image alignment at edges, 5.9% empty depth frames, clocks not merged, 2025 RGB exposure 3.6-22ms apart, semantic/object labels and split planned not v1.0, rain/fog/snow future, data CC BY-NC-SA 4.0 noncommercial not downloaded, forward stereo pair not fixed-rig6V+5 radar/LiDAR, no planner/control/closed-loop/CARLA0.9.16/B2D0.0.4/S5 runtime/LEAD; S7/S5 stereo event-camera dataset/toolkit/sensor-fusion watchlist; not deployable policy/teacher; does not change AlignDrive->SparseDriveV2->HiP-AD order, SafeDriveVLA fallback, or S5 LEAD/CaRL teacher route; 未实测",
    ]
    expected_out = "\n".join(lines) + "\n"
    print("\n".join(lines))
    assert cpu_out == expected_out, "cpu_check_output.txt must exactly match captured test stdout"


if __name__ == "__main__":
    main()
