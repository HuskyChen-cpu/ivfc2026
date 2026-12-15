#!/usr/bin/env python3
"""CPU-only CarDreamer repo/environment/action-mapping contract check."""
from __future__ import annotations
import ast
import json
import sys
import types

sys.dont_write_bytecode = True
from pathlib import Path

import numpy as np
import yaml

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/cardreamer")
CODE = REPO / "code"


def _extract_method(source: str, class_name: str, func_name: str):
    tree = ast.parse(source)
    for node in tree.body:
        if isinstance(node, ast.ClassDef) and node.name == class_name:
            for item in node.body:
                if isinstance(item, ast.FunctionDef) and item.name == func_name:
                    mod = ast.Module(body=[item], type_ignores=[])
                    return mod
    raise AssertionError(f"{class_name}.{func_name} not found")


def main() -> None:
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()

    assert d["model"] == "CarDreamer" and d["arxiv"] == "2405.09111"
    assert "v2" in d["version"] and "2024-07-25" in d["version"] and "2405.09111" in d["arxiv"]
    assert "IEEE Internet of Things Journal" in d["venue"] and "10.1109/JIOT.2024.3479088" in d["venue"]
    assert len(d["authors"]) == 6 and d["authors"][0] == "Dechen Gao" and d["authors"][-1] == "Junshan Zhang"
    assert "CC BY-NC-SA 4.0" in d["license"]["paper"]
    assert "NONCOMMERCIAL" in d["license"]["repo"] and "Regents" in d["license"]["repo"]
    code = d["code"]
    assert code["available"] is True and code["repo"] == "https://github.com/ucd-dare/CarDreamer"
    assert code["commit"] == audit["commit"] == "160132436aeda1de54956f9910e56f3970a565aa"
    assert code["files"] == audit["repo_files"] == 179 and code["verified"] is True
    assert "NOASSERTION" in audit["repo_license"]
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    assert "CARLA **0.9.15**" in abstract or "CARLA0.9.15" in abstract
    assert "128×128" in abstract and "15 actions" in abstract and "NONCOMMERCIAL" in abstract
    assert "does not change" in abstract and "未实测" in abstract
    assert "2405.09111v2" in source and "1601324" in source and "noncommercial" in source.lower()
    assert "does not change" in source

    mr = d["metrics_results"]
    assert "15 concrete tasks" in mr["task_suite"] and "Town03/Town04" in mr["task_suite"]
    assert "10–20GB" in mr["platform_facts"] and "3GB" in mr["platform_facts"]
    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False
    assert comp["carla_eval"] is False and comp["carla_version"] == "0.9.15"
    assert comp["work_zone"] is False and comp["code_available"] is True
    assert comp["world_model_rl_platform"] is True and comp["license_commercial_ok"] is False
    assert "watchlist" in comp["s7_role"] and "No S5" in comp["s5_relation"]
    assert "未实测" in d["notes"][-1]

    # Snapshot / license / Python AST checks
    files = sorted(p for p in CODE.rglob("*") if p.is_file())
    assert len(files) == 179, len(files)
    py_files = sorted(CODE.rglob("*.py"))
    assert len(py_files) == 147, len(py_files)
    for p in py_files:
        ast.parse(p.read_text())
    assert len((REPO / "repo_tree.txt").read_text().splitlines()) == 179
    assert not any(p.suffix.lower() in {".pt", ".pth", ".ckpt", ".safetensors", ".pkl", ".npz"} for p in files)
    lic = (CODE / "LICENSE").read_text()
    assert "The Regents of the University of California" in lic
    assert "nonprofit educational or research institutions for noncommercial use only" in lic
    d3_lic = (CODE / "dreamerv3/LICENSE").read_text()
    assert "MIT License" in d3_lic and "CuriousReplay" in d3_lic
    d2_lic = (CODE / "dreamerv2/LICENSE").read_text()
    assert "Copyright (c) 2020 Danijar Hafner" in d2_lic and "Permission is hereby granted" in d2_lic
    pyproject = (CODE / "pyproject.toml").read_text()
    for pin in ["carla==0.9.15", "gym==0.12.5", "numpy==1.24.3", "flit_core", "flask==3.0.3"]:
        assert pin in pyproject, pin
    readme = (CODE / "README.md").read_text()
    assert "CARLA release" in readme and "0.9.15" in readme and "python=3.10" in readme
    assert "10GB-20GB" in readme and "3GB reserved for CARLA" in readme
    assert "ucd-dare/CarDreamer" in readme and "DreamerV3" in readme

    # YAML config checks
    common = yaml.safe_load((CODE / "car_dreamer/configs/common.yaml").read_text())
    env = common["env"]
    assert env["world"]["town"] == "Town04" and env["world"]["fixed_delta_seconds"] == 0.1
    obs = env["observation"]
    assert set(["camera", "lidar", "collision", "spectator", "birdeye_wpt"]) <= set(obs.keys())
    assert "radar" not in obs and "radar" not in str(commons := obs).lower()
    assert obs["camera"]["shape"] == [128, 128, 3] and obs["camera"]["attributes"]["fov"] == 120.0
    assert obs["lidar"]["attributes"]["channels"] == 32 and obs["lidar"]["attributes"]["range"] == 32
    assert obs["birdeye_wpt"]["shape"] == [128, 128, 3] and obs["birdeye_wpt"]["obs_range"] == 32
    act = env["action"]
    assert act["discrete"] is True
    assert act["discrete_acc"] == [-2.0, 0.0, 2.0]
    assert act["discrete_steer"] == [-0.6, -0.2, 0.0, 0.2, 0.6]
    assert act["continuous_acc"] == [-3.0, 3.0] and act["continuous_steer"] == [-1.0, 1.0]
    tasks = yaml.safe_load((CODE / "car_dreamer/configs/tasks.yaml").read_text())
    expected_tasks = {"carla_wpt", "carla_navigation", "carla_four_lane", "carla_overtake",
                      "carla_right_turn_simple", "carla_right_turn_medium", "carla_right_turn_hard",
                      "carla_right_turn_random", "carla_left_turn_simple", "carla_left_turn_medium",
                      "carla_left_turn_hard", "carla_roundabout", "carla_lane_merge",
                      "carla_traffic_lights", "carla_stop_sign", "carla_follow"}
    assert set(tasks.keys()) == expected_tasks and len(tasks) == 16
    assert tasks["carla_right_turn_simple"]["env"]["world"]["town"] == "Town03"
    assert tasks["carla_lane_merge"]["env"]["world"]["town"] == "Town04"
    assert not any("work" in k.lower() or "construction" in k.lower() for k in tasks)
    assert tasks["carla_wpt"]["terminal"]["time_limit"] == 500

    # Action mapping test with stubbed carla.VehicleControl (no carla/GPU)
    mod = _extract_method((CODE / "car_dreamer/carla_base_env.py").read_text(), "CarlaBaseEnv", "get_vehicle_control")
    class FakeControl:
        def __init__(self, throttle=0.0, steer=0.0, brake=0.0):
            self.throttle, self.steer, self.brake = float(throttle), float(steer), float(brake)
    fake_carla = types.SimpleNamespace(VehicleControl=FakeControl)
    ns = {"np": np, "carla": fake_carla}
    exec(compile(mod, "<carla_base_env>", "exec"), ns)
    fn = ns["get_vehicle_control"]
    class Dummy:
        pass
    dself = Dummy(); dself.n_steer = 5
    dself._config = types.SimpleNamespace(action=types.SimpleNamespace(
        discrete=True, discrete_acc=[-2.0, 0.0, 2.0], discrete_steer=[-0.6, -0.2, 0.0, 0.2, 0.6]))
    c0 = fn(dself, 0)
    assert abs(c0.throttle - 0.0) < 1e-9 and abs(c0.brake - 2/3) < 1e-9 and abs(c0.steer - 0.6) < 1e-9
    c14 = fn(dself, 14)
    assert abs(c14.throttle - 2/3) < 1e-9 and abs(c14.brake - 0.0) < 1e-9 and abs(c14.steer + 0.6) < 1e-9
    dself._config.action.discrete = False
    cpos = fn(dself, [3.0, 1.0])
    assert cpos.throttle == 1.0 and cpos.brake == 0.0 and cpos.steer == -1.0
    cneg = fn(dself, [-3.0, -1.0])
    assert cneg.throttle == 0.0 and cneg.brake == 1.0 and cneg.steer == 1.0

    print("OK: CarDreamer repo/environment/action-mapping contract check (CPU only).")
    print("  arXiv 2405.09111v2 (2024-07-25; IEEE IoT J DOI 10.1109/JIOT.2024.3479088; paper CC BY-NC-SA 4.0; UC Davis/Tsinghua)")
    print("  repo ucd-dare/CarDreamer commit 1601324 (2025-12-12, 179 files/1.3MB, 147 Python AST-parsed; NOASSERTION custom UC Regents NONCOMMERCIAL license; vendored DreamerV2/V3 MIT)")
    print("  env CARLA0.9.15 Python3.10/Gym0.12.5/flit; BEV128x128x3+camera128x128 FOV120+LiDAR32ch->128x128 3ch+collision/spectator/messages; no radar")
    print("  tasks 16 YAML blocks=base carla_wpt+15 concrete (turns/roundabout/lane_merge/overtake/navigation/four_lane/traffic_lights/stop_sign/follow) Town03/Town04; dt0.1 500-step limits; no work-zone")
    print("  action default discrete 3 acc x5 steer=15 actions / continuous acc[-3,3] steer[-1,1]; stub-tested mapping throttle=clip(acc/3)/brake, steer sign inverted")
    print("  checkpoints HF not downloaded; no CARLA/GPU/weights/data; noncommercial license; not S7 fixed-rig6V/6x2 waypoint/S5 teacher; world-model RL env watchlist; 未实测")


if __name__ == "__main__":
    main()
