#!/usr/bin/env python3
"""CPU-only PCLA-Bridge paper/code/license/contract check.

Loads the real pcla_bridge.py snapshot against stub carla/PCLA modules and a
fake sensor-only agent. No CARLA server, no model inference, no weights.
"""
from __future__ import annotations

import importlib.util
import json
import math
import sys
import tempfile
import types
from pathlib import Path

import numpy as np

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/pcla_bridge")


def install_stubs(fake_agent_path: Path):
    carla = types.ModuleType("carla")

    class Location:
        def __init__(self, x=0.0, y=0.0, z=0.0):
            self.x, self.y, self.z = x, y, z

    class Transform:
        def __init__(self, location):
            self.location = location

    class VehicleControl:
        def __init__(self):
            self.throttle = 0.0
            self.steer = 0.0
            self.brake = 0.0
            self.hand_brake = False
            self.reverse = False
            self.manual_gear_shift = True

    carla.Location = Location
    carla.Transform = Transform
    carla.VehicleControl = VehicleControl

    pcla_functions = types.ModuleType("pcla_functions")

    def give_path(agent_name, pcla_dir, routePath=None):
        conf = {
            "agent_name": agent_name,
            "with_radar": agent_name.startswith("tfv6"),
            "auto_zero_radar": ("noradar" in agent_name) or ("visiononly" in agent_name),
        }
        return str(fake_agent_path), conf

    pcla_functions.give_path = give_path
    pcla_functions.clear_agent_modules = lambda module_key: None

    leaderboard_codes = types.ModuleType("leaderboard_codes")
    leaderboard_codes.__path__ = []
    timer = types.ModuleType("leaderboard_codes.timer")

    class GameTime:
        frame = 0
        elapsed_seconds = 0.0

        @classmethod
        def restart(cls):
            cls.frame = 0
            cls.elapsed_seconds = 0.0

        @classmethod
        def on_carla_tick(cls, ts):
            cls.frame = ts.frame
            cls.elapsed_seconds = ts.elapsed_seconds

        @classmethod
        def get_time(cls):
            return cls.elapsed_seconds

    timer.GameTime = GameTime

    route_mod = types.ModuleType("leaderboard_codes.route_manipulation")

    class RoadOption:
        VOID = -1
        LEFT = 1
        RIGHT = 2
        STRAIGHT = 3
        LANEFOLLOW = 4
        CHANGELANELEFT = 5
        CHANGELANERIGHT = 6

    route_mod.RoadOption = RoadOption

    sys.modules["carla"] = carla
    sys.modules["pcla_functions"] = pcla_functions
    sys.modules["leaderboard_codes"] = leaderboard_codes
    sys.modules["leaderboard_codes.timer"] = timer
    sys.modules["leaderboard_codes.route_manipulation"] = route_mod


def load_bridge_module():
    path = REPO / "pcla_bridge/pcla_bridge.py"
    spec = importlib.util.spec_from_file_location("pcla_bridge_snapshot", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def main() -> None:
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()
    license_text = (REPO / "LICENSE").read_text()
    readme = (REPO / "pcla_bridge/README.md").read_text()
    bridge_src = (REPO / "pcla_bridge/pcla_bridge.py").read_text()
    sample_src = (REPO / "pcla_bridge/bridge_sample.py").read_text()
    agents = json.loads((REPO / "agents.json").read_text())
    orion_manifest = json.loads((REPO / "samples/sensor_packs/orion_minddrive_manifest.json").read_text())
    simlingo_manifest = json.loads((REPO / "samples/sensor_packs/simlingo_manifest.json").read_text())

    # Paper/repo/license facts.
    assert d["model"] == "PCLA-Bridge" and d["arxiv"] == "2610.28696"
    assert "v1 (2026-10-20" in d["version"]
    assert "arXiv preprint" in d["venue"] and "ASE 2026" in d["venue"]
    assert len(d["authors"]) == 3 and d["authors"][0] == "Masoud Jamshidiyan Tehrani"
    assert "Svizzera italiana" in d["affiliations"][0]
    assert d["license"]["paper"] == "CC BY 4.0"
    assert "CC BY 4.0" in abstract
    assert audit["github_license"] == "Apache-2.0"
    assert license_text.lstrip().startswith("Apache License")
    assert audit["commit"].startswith("da66f8f7")
    assert d["code"]["commit"].startswith("da66f8f7")
    assert d["code"]["standalone_package"] is False
    assert d["code"]["files"]["pcla_bridge.py"] == 22144
    assert d["weights"]["available"] is False
    assert d["artifacts"]["downloaded"] is False
    assert "pcla-bridge-evaluations" in source
    assert "pcla_bridge" in source and "not a standalone pip package" in source
    assert "PCLA-Bridge" in abstract and "without an active CARLA server" in abstract

    # agents.json / manifests contracts relevant to S7.
    assert set(agents) >= {"orion", "minddrive", "simlingo", "tt", "tfv6", "carl", "plant2", "autoware"}
    assert set(agents["carl"]) >= {"carl", "carlv11", "roach", "plant"}
    by_id = dict(orion_manifest["sensors"])
    assert set(orion_manifest["agents_using_this_rig"]) == {"minddrive_05b", "minddrive_3b", "orion_base"}
    assert set(by_id) >= {"CAM_FRONT", "CAM_FRONT_LEFT", "CAM_FRONT_RIGHT", "CAM_BACK", "CAM_BACK_LEFT", "CAM_BACK_RIGHT", "IMU", "GPS", "SPEED"}
    assert by_id["CAM_FRONT"]["spec"]["width"] == 1600 and by_id["CAM_FRONT"]["spec"]["height"] == 900
    assert by_id["CAM_FRONT"]["spec"]["fov"] == 70 and by_id["CAM_BACK"]["spec"]["fov"] == 110
    assert not any(k in by_id["CAM_FRONT"]["spec"] for k in ["K", "intrinsics", "camera_matrix", "calib"])
    sim_spec = simlingo_manifest["sensors"]["rgb_0"]["spec"]
    assert sim_spec["width"] == 1024 and sim_spec["height"] == 512 and sim_spec["fov"] == 110
    assert not any(k in sim_spec for k in ["K", "intrinsics", "camera_matrix", "calib"])

    # Static code facts.
    assert "import carla" in bridge_src and "PRIVILEGED_AGENTS" in bridge_src
    assert 'PRIVILEGED_AGENTS = {"plant", "plant2", "carl"}' in bridge_src
    assert 'UNSUPPORTED_AGENTS = {"autoware"}' in bridge_src
    assert 'OPTIONAL_SENSOR_TYPES = ("sensor.opendrive_map", "sensor.collision")' in bridge_src
    assert "def set_route(self, gps_waypoints, commands=None)" in bridge_src
    assert "def step(self, sensors, dt=0.05)" in bridge_src
    assert "control = self.agent.run_step(input_data, timestamp, vehicle=None)" in bridge_src
    assert "control.manual_gear_shift = False" in bridge_src
    assert "no server, no world" in bridge_src
    assert "RGB, convert to BGR" in bridge_src
    assert "without carla" in readme.lower()
    assert "privileged" in readme.lower() and "autoware" in readme.lower()
    assert "sensor-only agents" in readme.lower()
    # bridge_sample is only a front-video placeholder/zero-LiDAR demo.
    assert "np.zeros((1, 4), dtype=np.float32)" in sample_src
    assert "reusing the front frame as a placeholder" in sample_src
    assert "video.mp4" in sample_src and "telemetry.jsonl" in sample_src

    # Paper route coverage table parsed into FACTS.
    coverage = d["paper_experiments"]["route_coverage_m_scene_A_B"]
    assert coverage["tfv4_lav"]["MetaDrive"] == [195, 197]
    assert coverage["simlingo"]["AWSIM"] == [0, 11]
    assert coverage["neat"]["AlpaSim"] == [26, 38]
    assert set(d["paper_experiments"]["agents_evaluated"]) == {
        "tfv4_lav", "tfv4_aim", "tt", "if", "tfv5", "simlingo", "lbc", "neat"
    }
    assert d["s7_compatibility"]["supports_s7_6v_calibration"] is False
    assert d["s7_compatibility"]["blocks_privileged_s5_teachers"] is True

    # Runtime stub check of the actual bridge code.
    tmp = Path(tempfile.mkdtemp(prefix="pcla_bridge_check_", dir="/tmp/opencode"))
    agent_path = tmp / "fake_agent.py"
    agent_path.write_text(
        """
class _Cfg:
    def __init__(self, use_radar):
        self.use_radar_detection = use_radar

class FakeControl:
    def __init__(self):
        self.throttle = 0.0
        self.steer = 0.0
        self.brake = 0.0
        self.manual_gear_shift = True

class FakeAgent:
    def __init__(self, conf):
        self.conf = conf
        self.calls = []
        self.gps = None
        self.world = None
        self.training_config = _Cfg(not conf.get('auto_zero_radar', False))

    def sensors(self):
        specs = [
            {'type': 'sensor.camera.rgb', 'id': 'CAM_FRONT', 'x': 0.8, 'y': 0.0, 'z': 1.6,
             'roll': 0.0, 'pitch': 0.0, 'yaw': 0.0, 'width': 4, 'height': 3, 'fov': 70},
            {'type': 'sensor.camera.rgb', 'id': 'CAM_FRONT_LEFT', 'x': 0.27, 'y': -0.55, 'z': 1.6,
             'roll': 0.0, 'pitch': 0.0, 'yaw': -55.0, 'width': 4, 'height': 3, 'fov': 70},
            {'type': 'sensor.camera.rgb', 'id': 'bev', 'x': 0.0, 'y': 0.0, 'z': 3.0,
             'roll': 0.0, 'pitch': -90.0, 'yaw': 0.0, 'width': 2, 'height': 2, 'fov': 110},
            {'type': 'sensor.lidar.ray_cast', 'id': 'LIDAR'},
            {'type': 'sensor.other.gnss', 'id': 'GPS'},
            {'type': 'sensor.other.imu', 'id': 'IMU'},
            {'type': 'sensor.speedometer', 'id': 'SPEED'},
        ]
        if self.conf.get('with_radar'):
            specs.append({'type': 'sensor.other.radar', 'id': 'radar1'})
            specs.append({'type': 'sensor.other.radar', 'id': 'radar2'})
        return specs

    def set_global_plan(self, gps, world):
        self.gps = gps
        self.world = world

    def run_step(self, input_data, timestamp, vehicle=None):
        self.calls.append({'input_data': input_data, 'timestamp': timestamp, 'vehicle': vehicle})
        return FakeControl()

def get_entry_point():
    return 'FakeAgent'
"""
    )
    install_stubs(agent_path)
    mod = load_bridge_module()

    # Blocked/unsupported agents rejected before loading.
    for name in ["carl_roach_0", "carl_carl_0", "plant2_plant2_0"]:
        try:
            mod.PCLAAgentBridge(name, pcla_dir=tmp)
            raise AssertionError(f"expected privileged rejection for {name}")
        except ValueError as exc:
            assert "privileged" in str(exc).lower()
    try:
        mod.PCLAAgentBridge("autoware_v1", pcla_dir=tmp)
        raise AssertionError("expected unsupported rejection")
    except ValueError as exc:
        assert "not a sensor-in" in str(exc) or "autoware" in str(exc).lower()

    # Sensor-only agent load, sensor_layout, step-before-route guard.
    bridge = mod.PCLAAgentBridge("orion_base", pcla_dir=tmp)
    layout = bridge.sensor_layout()
    assert set(layout) == {"CAM_FRONT", "CAM_FRONT_LEFT", "bev", "LIDAR", "GPS", "IMU", "SPEED"}
    assert layout["CAM_FRONT"]["width"] == 4 and layout["CAM_FRONT"]["height"] == 3
    full_sensors = {
        "CAM_FRONT": np.full((3, 4, 3), [10, 20, 30], dtype=np.uint8),
        "CAM_FRONT_LEFT": np.zeros((3, 4, 4), dtype=np.uint8),
        "LIDAR": np.array([[1.0, 2.0, 3.0, 0.5], [4.0, 5.0, 6.0, 1.0]], dtype=np.float64),
        "GPS": [52.52, 13.404, 0.0],
        "IMU": [0.0, 0.0, 9.81, 0.0, 0.0, 0.0, 0.0],
        "SPEED": 5.5,
    }
    try:
        bridge.step(full_sensors)
        raise AssertionError("step before set_route should fail")
    except RuntimeError as exc:
        assert "set_route" in str(exc)

    # Route defaults and projection.
    route = [(52.52, 13.404), (52.52045, 13.404), (52.5209, 13.4043)]
    bridge.set_route(route)
    assert len(bridge.agent.gps) == 3 and len(bridge.agent.world) == 3
    assert bridge.agent.gps[0][0] == {"lat": 52.52, "lon": 13.404, "z": 0.0}
    assert bridge.agent.gps[0][1] == mod.sys.modules["leaderboard_codes.route_manipulation"].RoadOption.LANEFOLLOW
    lat0 = route[0][0]
    m_per_deg_lat = 6378137.0 * math.pi / 180.0
    m_per_deg_lon = m_per_deg_lat * math.cos(math.radians(lat0))
    assert abs(bridge.agent.world[1][0].location.y - 0.00045 * m_per_deg_lat) < 0.1
    assert abs(bridge.agent.world[2][0].location.x - 0.0003 * m_per_deg_lon) < 0.1
    # Explicit commands preserved.
    RoadOption = mod.sys.modules["leaderboard_codes.route_manipulation"].RoadOption
    bridge.set_route(route, commands=[RoadOption.RIGHT, RoadOption.LEFT, RoadOption.LANEFOLLOW])
    assert bridge.agent.gps[0][1] == RoadOption.RIGHT and bridge.agent.gps[1][1] == RoadOption.LEFT

    # Missing required vs optional bev.
    missing_sensors = dict(full_sensors)
    del missing_sensors["IMU"]
    try:
        bridge.step(missing_sensors)
        raise AssertionError("missing IMU should fail")
    except KeyError as exc:
        assert "IMU" in str(exc)
    # bev omitted is allowed; extra sensor ignored.
    extra_sensors = dict(full_sensors)
    extra_sensors["EXTRA"] = 123
    ctrl = bridge.step(extra_sensors, dt=0.1)
    assert ctrl.manual_gear_shift is False
    call = bridge.agent.calls[-1]
    assert call["vehicle"] is None and call["timestamp"] == 0.1
    data = call["input_data"]
    assert "EXTRA" not in data and "bev" not in data
    frame, img = data["CAM_FRONT"]
    assert frame == 0 and img.shape == (3, 4, 4) and img.dtype == np.uint8
    assert img[0, 0, 0] == 10 and img[0, 0, 1] == 20 and img[0, 0, 2] == 30 and img[0, 0, 3] == 255
    assert data["CAM_FRONT_LEFT"][1].shape == (3, 4, 4)
    assert data["LIDAR"][1].shape == (2, 4) and data["LIDAR"][1].dtype == np.float32
    assert data["GPS"][1].dtype == np.float64 and data["GPS"][1][0] == 52.52
    assert data["IMU"][1].dtype == np.float64 and data["IMU"][1].shape == (7,)
    speed_val = data["SPEED"][1]["speed"]
    assert isinstance(speed_val, np.float64) and speed_val.item() == 5.5
    assert bridge.step(full_sensors, dt=0.1) is not None
    assert bridge.agent.calls[-1]["timestamp"] == 0.2
    assert bridge.agent.calls[-1]["input_data"]["CAM_FRONT"][0] == 1

    # Camera channel validation / no RGB conversion.
    img3 = np.zeros((2, 2, 3), dtype=np.uint8)
    img3[0, 0] = [1, 2, 3]
    out = mod.PCLAAgentBridge._to_carla_image(img3)
    assert out.shape == (2, 2, 4) and list(out[0, 0]) == [1, 2, 3, 255]
    try:
        mod.PCLAAgentBridge._to_carla_image(np.zeros((2, 2, 2), dtype=np.uint8))
        raise AssertionError("2-channel image should fail")
    except ValueError:
        pass

    # tfv6 auto-zero radar vs strict radar.
    br_nr = mod.PCLAAgentBridge("tfv6_noradar", pcla_dir=tmp)
    assert "radar1" in br_nr.sensor_layout()
    br_nr.set_route(route)
    nr_sensors = {k: v for k, v in full_sensors.items()}
    # include full camera/lidar/gps/imu/speed already in full_sensors; radar omitted
    br_nr.step(nr_sensors)
    nr_data = br_nr.agent.calls[-1]["input_data"]
    assert nr_data["radar1"][1].shape == (0, 4) and nr_data["radar1"][1].dtype == np.float32
    assert nr_data["radar2"][1].shape == (0, 4)
    # provided radar is preserved (setdefault)
    supplied = dict(full_sensors)
    supplied["radar1"] = np.array([[5.0, 0.0, 0.0, -1.0]], dtype=np.float32)
    supplied["radar2"] = np.zeros((0, 4), dtype=np.float32)
    br_nr.step(supplied)
    assert br_nr.agent.calls[-1]["input_data"]["radar1"][1].shape == (1, 4)

    br_strict = mod.PCLAAgentBridge("tfv6_regnet", pcla_dir=tmp)
    br_strict.set_route(route)
    try:
        br_strict.step(full_sensors)
        raise AssertionError("radar-using tfv6 should require radar")
    except KeyError as exc:
        assert "radar1" in str(exc)

    # Constraints: real PCLA agent variants include 6V ORION/MindDrive and 1V SimLingo;
    # bridge spec carries no K/intrinsics and no resize.
    assert "CAM_FRONT_LEFT" in orion_manifest["sensors"] and "CAM_BACK_RIGHT" in orion_manifest["sensors"]
    assert "resize" not in bridge_src.lower().split("_to_carla_image")[0].split("def _marshal")[-1]
    assert "If your camera is RGB, convert to BGR" in bridge_src and "BEFORE calling" in bridge_src

    print("OK: PCLA-Bridge paper/code/license/contract check (CPU only).")
    print("  arXiv 2610.28696v1 (CC BY 4.0); PCLA repo Apache-2.0 commit da66f8f7; pcla_bridge/ subdirectory")
    print("  runs sensor-only agents without CARLA server; needs carla types + PCLA root + agent env")
    print("  camera BGR/BGRA -> BGRA uint8, no RGB conversion/resize/FOV check; lidar/gnss/imu/speed marshalled")
    print("  blocks privileged plant/plant2/carl(roach) and autoware; tfv6 noradar auto-zero radar")
    print("  sample script reuses front video + zero LiDAR; not 6V; no K/extrinsics; not S7 calibration adapter")


if __name__ == "__main__":
    main()
