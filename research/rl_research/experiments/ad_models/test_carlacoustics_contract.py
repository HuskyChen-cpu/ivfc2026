#!/usr/bin/env python3
"""CPU-only CARLAcoustics paper/repo/code-level compatibility check."""
from __future__ import annotations
import importlib.util
import json
import math
from pathlib import Path

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/carlacoustics")


def main() -> None:
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()
    readme = (REPO / "README.md").read_text()
    license_txt = (REPO / "LICENSE").read_text()
    sounds_license = (REPO / "sounds/SOUNDS_LICENSE.md").read_text()
    reqs = (REPO / "requirements.txt").read_text()
    ci = (REPO / ".gitlab-ci.yml").read_text()
    soundengine = (REPO / "sound_engine/soundengine.py").read_text()
    tree = [x for x in (REPO / "repo_tree.txt").read_text().splitlines() if x.strip()]
    commit = (REPO / "commit.txt").read_text().strip()

    assert d["model"] == "CARLAcoustics" and d["arxiv"] == "2612.14923"
    assert "v1" in d["version"] and "28 pages" in d["version"] and "cs.SD" in d["version"]
    assert "no venue" in d["venue"].lower()
    assert len(d["authors"]) == 4 and d["authors"][0] == "Patrick Rebling"
    assert "Karlsruhe University of Applied Sciences" in d["affiliations"][0]
    assert "nonexclusive" in d["license"]["paper"]
    assert d["license"]["repo"].startswith("MIT License")
    assert "CC BY-NC 3.0" in d["license"]["repo"] and "Pixabay" in d["license"]["repo"]
    assert d["code"]["available"] is True
    assert d["code"]["repo"] == "https://git.ieem-ka.de/simulator-environments/carlaverse/carlacoustics"
    assert d["code"]["commit"] == "395b35094c815f5ee1a72d6cd9b1b4ef1b71fc67"
    assert d["code"]["commit"] == audit["commit"]
    assert d["code"]["paper_pinned_commit"].startswith("0e0192a")
    assert d["code"]["tree_entries"] == 100 and len(tree) == 100
    assert d["code"]["test_modules"] == 15
    assert d["weights"]["downloaded"] is False and d["weights"]["verified"] is False
    assert audit["repo_verified"] is True and audit["repo_tree_entries"] == 100
    assert audit["repo_license"].startswith("MIT")
    assert commit == "395b35094c815f5ee1a72d6cd9b1b4ef1b71fc67|2026-12-10T14:44:16Z|docs: add nico sander as contributor"
    assert "MIT License" in license_txt and "Institute of Energy Efficient Mobility" in license_txt
    assert "CC BY-NC 3.0" in sounds_license and "Pixabay Content License" in sounds_license
    assert "Python 3.12" in readme and "CARLA 0.9.16" in readme and "Windows and Linux" in readme
    assert "carla" in reqs and "pyopenal" in reqs and "carlaverse-tools.git" in reqs
    assert "python:3.12-slim" in ci and "ALSOFT_DRIVERS" in ci and "SDL_AUDIODRIVER" in ci
    assert "carla.Client" in soundengine and "world.on_tick" in soundengine
    assert "sensor.other.collision" in soundengine and "GhostInputs" in soundengine
    assert "CARLAcoustics" in abstract and "3.52 dB" in abstract and "N = 52" in abstract
    assert "audio-only" in source.lower() or "audio-only" in abstract.lower()
    assert "no camera/LiDAR/radar" in source and "Python 3.8 + CARLA 0.9.15" in source
    assert "未实测" in abstract or "not reproduced" in abstract

    # Pure-Python code-level check of the audited coordinate mapping module (no carla/openal import needed).
    spec = importlib.util.spec_from_file_location("ca_coords", REPO / "sound_engine/coords.py")
    coords = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(coords)
    assert coords.carla_to_openal_coords(1.0, 2.0, 3.0) == (2.0, 3.0, -1.0)
    class V:
        def __init__(self, x, y, z):
            self.x, self.y, self.z = x, y, z
    assert coords.carla_to_openal_vec(V(1.0, 2.0, 3.0)) == (2.0, 3.0, -1.0)
    assert coords.carla_to_openal_orientation((1.0, 0.0, 0.0), (0.0, 0.0, 1.0)) == (0.0, 0.0, -1.0, 0.0, 1.0, 0.0)
    a = coords.carla_to_openal_coords(3.0, 4.0, 0.0)
    b = coords.carla_to_openal_coords(0.0, 0.0, 0.0)
    assert math.isclose(math.dist(a, b), 5.0)

    m = d["metrics"]
    assert m["cabin_calibration"]["RMSE_100Hz_16kHz_dB"] == 3.52
    assert m["cabin_calibration"]["one_to_two_stage_40Hz_16kHz_RMSE_dB"] == {"one_stage": 4.65, "two_stage": 4.08}
    rt = m["runtime_windows11_rtx3070_maxq"]
    assert rt["max_spawned_vehicles"] == 50 and rt["render_cap_vehicles"] == 10
    assert rt["traffic_state_refresh_Hz"] == 14.2
    assert rt["client_main_loop_median_ms"] == 5.13 and rt["client_main_loop_p95_ms"] == 6.91
    assert rt["perspective_switch_enter_cabin_median_ms"] == 1.27
    assert rt["perspective_switch_exit_outside_median_ms"] == 6.85
    st = m["perception_study_N52"]
    assert st["participants"] == 52 and "+96.2 pp" in st["out_of_view_hazard_ID_gain"]
    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["s7_6v_sensor_stack"] is False
    assert comp["s7_common_env_match"] is False and comp["client_side_only"] is True
    assert comp["carla_server_source_modification_required"] is False
    assert comp["work_zone"] is False and comp["planner_or_sensor_model"] is False
    assert "audio tooling watchlist" in comp["s7_role"] and "no s5" in comp["s5_relation"].lower()
    assert "未实测" in d["notes"][-1]

    print("OK: CARLAcoustics paper/repo/code-level compatibility check (CPU only).")
    print("  arXiv 2612.14923v1 (2026-12-09, 28 pages, cs.SD; arXiv nonexclusive-distrib 1.0; no venue; IEEM Karlsruhe UAS)")
    print("  GitLab repo commit 395b350... (2026-12-10; 100 tree entries; paper pinned 0e0192a); code MIT, assets mixed incl CC BY-NC 3.0/Pixabay")
    print("  client-side Python/OpenAL/FFmpeg spatial audio for stock CARLA 0.9.16; no server modification; coords T(x,y,z)=(y,z,-x) verified CPU-only")
    print("  config: localhost:2000, update_rate100Hz, render80m/100m, 10-vehicle cap, spectator modes, UDP ghost_feed 8771, collision sensor")
    print("  runtime paper: 5.13ms median/6.91ms p95 main-loop at N=50 (not end-to-end audio), 14.2Hz refresh, cabin 3.52dB RMSE; N=52 perception")
    print("  S7 stack Python3.8+CARLA0.9.15 vs README/test Python3.12+CARLA0.9.16 Windows-only-tested; audio-only/no CARLA/6V/S5/planner; env tooling watchlist")


if __name__ == "__main__":
    main()
