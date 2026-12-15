#!/usr/bin/env python3
"""CPU-only OpenCDA-MARL code-level/metadata/license contract check."""
from __future__ import annotations
import ast
import importlib.util
import json
import sys

sys.dont_write_bytecode = True
from pathlib import Path

import yaml

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/opencda_marl")
CODE = REPO / "code"


def main() -> None:
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()

    assert d["model"] == "OpenCDA-MARL" and d["arxiv"] == "2612.11749"
    assert "v1" in d["version"] and "2026-10-30" in d["version"]
    assert "8 pages" in d["version"] and "Robotics and Automation Letters" in d["version"]
    assert "10.1109/LRA.2026.3664656" in d["version"]
    assert d["authors"] == ["Lihao Guo", "Louis Liu", "Jiahao Tang", "Bo Liu", "Siyang Cao"]
    assert any("University of Arizona" in a for a in d["affiliations"])
    assert d["code"]["available"] is True and d["code"]["verified"] is True
    assert d["code"]["commit"] == "4304580415eaab40fb54500686f98a26f2a87884"
    assert d["weights"]["downloaded"] is False and d["weights"]["verified"] is False
    assert "Apache-2.0" in d["license"]["repo"] and "UCLA Academic Software License" in d["license"]["repo"]
    assert "academic/nonprofit" in d["license"]["repo"] or "academic and nonprofit" in d["license"]["repo"]
    assert "UCLA Academic Software License" in audit["repo_license"]
    assert "4304580415eaab40fb54500686f98a26f2a87884" in audit["commit"]
    assert "75.0/25.0/2847" in d["metrics_results"]["RAL_TableIII"]
    assert "71.7/28.3/2723" in d["metrics_results"]["RAL_TableIII"]
    assert "55.8/44.2/2031" in d["metrics_results"]["RAL_TableIII"]
    assert "does not change" in abstract and "未实测" in abstract and "watchlist" in abstract.lower()
    assert "2612.11749v1" in source and "4304580415eaab40fb54500686f98a26f2a87884" in source and "does not change" in source

    # CPU code-level checks on the sparse snapshot (no torch/CARLA/SUMO imports)
    py_files = sorted(CODE.rglob("*.py"))
    assert len(py_files) == 440, len(py_files)
    total_lines = 0
    for p in py_files:
        src = p.read_text(errors="ignore")
        total_lines += src.count("\n") + 1
        ast.parse(src, filename=str(p))
    assert total_lines == 86782, total_lines

    cfg_files = sorted((CODE / "opencda_marl/_bundled/configs").rglob("*.yaml"))
    assert len(cfg_files) == 52, len(cfg_files)
    for p in cfg_files:
        parsed = yaml.safe_load(p.read_text())
        assert parsed is not None, p

    # Released pure-Python action-space contract resolver
    ap = CODE / "opencda_marl/_kernel/policy/action_space.py"
    spec = importlib.util.spec_from_file_location("oc_action_space_contract", ap)
    mod = importlib.util.module_from_spec(spec)
    sys.modules["oc_action_space_contract"] = mod
    spec.loader.exec_module(mod)
    c1 = mod.resolve_action_space_config({"action_space": {"mode": "speed_only"}})
    assert c1.mode == "speed_only" and c1.path.selector == "keep_current" and c1.path.provider == "tao_fixed"
    assert c1.uses_path is False and c1.uses_learned_path is False
    c2 = mod.resolve_action_space_config({"action_space": {"mode": "path_speed", "path": {"selector": "learned"}}})
    assert c2.mode == "path_speed" and c2.path.selector == "learned" and c2.path.provider == "marl" and c2.path.num_actions == 4
    c3 = mod.resolve_action_space_config({"action_space": {"mode": "path_speed", "path": {"selector": "rule_based", "decision_zone": {"trigger": "approach", "distance_m": 30}}}})
    assert c3.path.provider == "rule_based_path" and c3.path.decision_trigger == "approach" and c3.path.decision_distance_m == 30.0
    for bad in ({}, {"action_space": {"mode": "bogus"}}, {"intent_policy": "x"},
                {"action_space": {"mode": "path_speed", "path": {"selector": "learned", "interface": "vector"}}}):
        try:
            mod.resolve_action_space_config(bad)
            raise AssertionError(f"expected ValueError for {bad}")
        except ValueError:
            pass
    assert mod.with_baseline_default({"algorithm": None})["action_space"] == {"mode": "speed_only"}

    # Key source/config facts
    default_cfg = yaml.safe_load((CODE / "opencda_marl/_bundled/configs/marl/default.yaml").read_text())
    assert default_cfg["world"]["fixed_delta_seconds"] == 0.05
    assert default_cfg["agents"]["vehicle"]["sensing"]["perception"]["activate"] is False
    assert default_cfg["agents"]["vehicle"]["v2x"]["enabled"] is False
    base_cfg = yaml.safe_load((CODE / "opencda_marl/_bundled/configs/marl/intersection/base.yaml").read_text())
    assert base_cfg["scenario"]["simulation"]["max_steps"] == 2400
    td3 = yaml.safe_load((CODE / "opencda_marl/_bundled/configs/marl/intersection/td3_43d.yaml").read_text())
    assert td3["MARL"]["state_dim"] == 43 and td3["MARL"]["action_dim"] == 1
    assert td3["MARL"]["matd3"]["nearby_vehicle_config"]["max_vehicles"] == 5
    assert td3["MARL"]["matd3"]["nearby_vehicle_config"]["features_per_vehicle"] == 7
    assert td3["MARL"]["matd3"]["nearby_vehicle_config"]["include_ttc"] is True
    dqn = yaml.safe_load((CODE / "opencda_marl/_bundled/configs/marl/intersection/dqn.yaml").read_text())
    assert dqn["MARL"]["dqn"]["speed_actions"] == [15, 30, 45, 60]
    phys = (CODE / "opencda_marl/_kernel/adapter/_nearby/nearby.py").read_text()
    assert "collision_radius = 4.0" in phys and "DEFAULT_MAX_TTC = 10.0" in phys
    algos = (CODE / "opencda_marl/builtin/algorithms/__init__.py").read_text()
    for name in ("matd3", "pcmatd3", "masac", "pcmasac", "mappo", "pcmappo", "dqn", "q_learning"):
        assert f'"{name}"' in algos, name
    ver = (CODE / "docs/carla-version-support.md").read_text()
    assert "0.9.16" in ver and "0.9.15" in ver and "0.10.0" in ver and "training-validated" in ver
    assert "academic and nonprofit" in (CODE / "NOTICE").read_text()
    assert "Academic Software License" in (CODE / "THIRD_PARTY_NOTICES.md").read_text()
    assert "Apache License" in (CODE / "LICENSE").read_text()
    assert "Tomato" not in d["title"]
    assert "eclipse-sumo" in (CODE / "pyproject.toml").read_text()

    # Excluded binary assets/checkpoints must not be in the snapshot
    for pat in ("*.pth", "*.whl", "*.fbx"):
        assert not list(REPO.rglob(pat)), pat
    assert not (CODE / "opencda_marl/_bundled/checkpoints").exists()
    assert not (CODE / "dependencies/whl/carla-0.9.16-cp310-cp310-manylinux_2_31_x86_64.whl").exists()

    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False and comp["s7_candidate"] is False
    assert comp["carla_eval"] is True and comp["work_zone"] is False and comp["code_available"] is True
    assert comp["license_declared"] is True and comp["intersection_marl_env"] is True
    assert "watchlist" in comp["s7_role"] and "does not change" in comp["s7_role"]
    assert "no S5" in comp["s5_relation"]
    assert "未实测" in d["notes"][-1]

    print("OK: OpenCDA-MARL code-level/metadata/license contract check (CPU only).")
    print("  arXiv 2612.11749v1 (2026-10-30, 8 pages/4 figures/3 tables, cs.LG/cs.MA/cs.RO; IEEE RA-L 2026 DOI 10.1109/LRA.2026.3664656; arXiv nonexclusive-distrib 1.0; Univ Arizona)")
    print("  repo radar-lab/OpenCDA-MARL commit 4304580415eaab40fb54500686f98a26f2a87884 v2.2.1 (2026-10-29); own code Apache-2.0; vendored OpenCDA core UCLA Academic Software License (academic/nonprofit only, no further transfer); CARLA MIT; map CC-BY")
    print("  CPU checks: 440 Python files/86,782 lines AST-pass; 52 bundled config YAML PyYAML-pass; pure-Python action_space resolver contract cases pass (speed_only/path_speed/rule_based/decision zone/invalid configs); snapshot excludes .pth/.whl/.fbx (bundled RAL checkpoints 7 files 22.03MB not downloaded)")
    print("  env facts: CARLA0.9.16 Linux cp310 training-validated / 0.9.15 fallback / 0.10.0 experimental; SUMO backend; 43D TTC obs (8 ego + 5x7 nearby; TTC radius4m max10s); 1D speed [10,65] (MASAC0-65; DQN discrete15/30/45/60); optional 4 semantic path actions; 20Hz dt0.05 max2400; custom 4-way intersection; no camera/LiDAR perception in policy")
    print("  paper results: 300vph MASAC 75%/25%/2847 veh/h vs rule-based55.8%/44.2%/2031; MATD3-43D 71.7%/28.3%/2723; 100vph MASAC/MATD3 100%/0%; collisions remain25-36.7% at300vph")
    print("  caveats: not S7 fixed-rig6V planner (low-dim state, 1D speed/semantic path, custom intersection, no 6x2/B2D/S5 work-zone); full repo/CARLA includes UCLA academic-only core; no local CARLA/SUMO/GPU/torch run; CARLA+SUMO MARL environment watchlist; 未实测")


if __name__ == "__main__":
    main()
