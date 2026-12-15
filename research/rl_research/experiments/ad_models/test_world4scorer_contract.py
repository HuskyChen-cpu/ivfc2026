#!/usr/bin/env python3
"""CPU-only World4Scorer paper/code/license/contract check.

Reads local snapshot of World4Scorer/World4Scorer commit 1014600b.
No model import, no weights, no GPU/CARLA.
"""
from __future__ import annotations

import json
from pathlib import Path

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/world4scorer")


def main() -> None:
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()
    readme = (REPO / "README.md").read_text()
    license_text = (REPO / "LICENSE").read_text()
    notice = (REPO / "NOTICE").read_text()
    setup_py = (REPO / "setup.py").read_text()
    agent = (REPO / "bench2drive/b2d_agent/world4scorer_agent.py").read_text()
    agent_cfg = json.loads((REPO / "bench2drive/b2d_agent/config.json").read_text())
    model_cfg = (REPO / "bench2drive/model_config.py").read_text()
    route_target = (REPO / "bench2drive/route_target.py").read_text()
    eval_sh = (REPO / "bench2drive/run_b2d_eval.sh").read_text()
    train_sh = (REPO / "bench2drive/train_b2d.sh").read_text()
    metrics_labels = (REPO / "bench2drive/b2d_metric_labels.py").read_text()
    dataset_py = (REPO / "bench2drive/b2d_dataset.py").read_text()
    drivor_yaml = (REPO / "navsim/planning/script/config/common/agent/drivoR.yaml").read_text()
    model_py = (REPO / "navsim/agents/drivoR/drivor_model.py").read_text()
    predictor_py = (REPO / "navsim/agents/drivoR/shared_future_predictor.py").read_text()
    rerank_py = (REPO / "tools/inertial_reranking/rerank.py").read_text()
    verify_py = (REPO / "tools/verify_release.py").read_text()

    assert d["model"] == "World4Scorer" and d["arxiv"] == "2609.36438"
    assert "v1 (2026-09-29" in d["version"]
    assert "arXiv preprint" in d["venue"]
    assert len(d["authors"]) == 15 and d["authors"][0] == "Jieyuan Pei"
    assert any("Tsinghua" in a for a in d["affiliations"])
    assert d["license"]["paper"] == "CC BY-NC-ND 4.0"
    assert d["license"]["repo"].startswith("Apache-2.0")
    assert license_text.lstrip().startswith("Apache License")
    assert "DrivoR" in notice and "NAVSIM" in notice and "LeWM" in notice
    assert "not downloaded" in source.lower()
    assert "We will release the code upon publication" in source
    assert "paper PDF says code will be released" in d["license"]["paper_vs_code"]
    assert "already contains code" in d["license"]["paper_vs_code"]
    assert "CC BY-NC-ND 4.0" in source
    assert "CC BY-NC-ND 4.0" in abstract

    assert "License :: Free for non-commercial use" in setup_py
    assert 'license="apache-2.0"' in setup_py
    assert "setup_classifier_conflict" in d["license"]
    assert audit["github_license"] == "Apache-2.0"
    assert audit["commit"].startswith("1014600b")
    assert d["code"]["commit"].startswith("1014600b")
    assert audit["repo_size_kb"] == 107885 and audit["stargazers"] == 20

    # Weights.
    w = d["weights"]
    assert w["available"] is True and w["downloaded"] is False and w["hf_metadata_verified"] is False
    assert "pei2333/World4Scorer" in w["repo"] and "pei2333/World4Scorer" in readme
    assert w["navsim_ckpt_params"] == 35520926
    assert "w4s_navsim_ep23.ckpt" in readme and "w4s_b2d_route_tp_ep14.ckpt" in readme
    assert "w4s_b2d_route_blind_ep14.ckpt" in readme
    assert "realized_future_emb_navtrain_f7_camf0.pt" in readme
    assert all(len(v) == 64 for v in w["sha256_prefixes"].values())
    assert "35520926" in verify_py or "35,520,926" in verify_py or "verify" in verify_py.lower()
    assert "hf download pei2333/World4Scorer" in readme

    # Architecture/model config.
    a = d["architecture"]
    assert a["model_size"] == {
        "params": 35520926, "tf_d_model": 256, "tf_d_ffn": 1024,
        "num_scene_tokens": 16, "proposal_num": 64, "num_poses": 8,
        "ref_num": 4, "scorer_ref_num": 4,
    }
    assert a["selection_weights"]["navsim_v1"] == [1, 1, 0, 5, 5, 2]
    assert a["selection_weights"]["navsim_v2"] == [10, 13, 6, 14, 15, 2.1]
    assert a["trajectory_sampling"] == {"time_horizon_s": 4.0, "interval_length_s": 0.5, "num_poses": 8}
    assert a["runtime"]["a100_fp32_ms"] == 106.5 and a["runtime"]["a100_fp16_ms"] == 23
    assert a["runtime"]["a30_24gb_batch32_fps"] == 2.6 and a["runtime"]["a30_peak_gib"] == 14.0
    assert '"cam_f0": [3]' in model_cfg and '"cam_l0": [3]' in model_cfg
    assert '"cam_r0": [3]' in model_cfg and '"cam_b0": [3]' in model_cfg
    assert '"lidar_pc": []' in model_cfg
    assert '"image_size": [1148, 672]' in model_cfg
    assert '"proposal_num": 64' in model_cfg and '"num_poses": 8' in model_cfg
    assert '"ref_num": 4' in model_cfg and '"scorer_ref_num": 4' in model_cfg
    assert "timm/vit_small_patch14_reg4_dinov2.lvd142m" in model_cfg
    assert '"use_lora": True' in model_cfg and '"lora_rank": 32' in model_cfg
    assert '"noc": 1.0, "dac": 1.0, "ddc": 0.0' in model_cfg
    assert '"ttc": 5.0, "ep": 5.0, "comfort": 2.0' in model_cfg
    assert "ego_status_dim" in model_cfg and "11 + TARGET_DIM" in agent
    assert "output[\"proposals\"]" in model_py and "output[\"pdm_score\"]" in model_py
    assert "torch.argmax(pdm_score, dim=1)" in model_py
    assert "SharedFuturePredictor" in model_py and "class SharedFuturePredictor" in predictor_py
    assert "cam_f0" in drivor_yaml and "lidar_pc: []" in drivor_yaml
    assert "1148, 672" in drivor_yaml or "[1148, 672]" in drivor_yaml

    # Inertial re-ranking and verify tool.
    assert "inertial" in rerank_py.lower() or "rerank" in rerank_py.lower()
    assert "log" in rerank_py.lower()
    assert d["results"]["navsim_v1_navtest_pdms"] == 94.0
    assert d["results"]["navsim_v2_navtest_epdms"] == 91.4
    assert d["results"]["navsim_v2_navtest_epdms_inertial_rerank"] == 93.0
    assert d["results"]["ablation"]["inertial_rerank_epdms_gain"] == 1.6
    assert d["results"]["ablation"]["inertial_rerank_ec"] == {"off": 77.0, "on": 92.8}
    assert d["results"]["ablation"]["realized_future_pdms"] == 93.96
    assert d["results"]["ablation"]["no_aux_pdms"] == 93.01
    assert d["results"]["comparisons"]["DrivoR"] == {"pdms": 93.7, "epdms": 90.7}
    assert d["results"]["comparisons"]["Drive-JEPA"] == {"pdms": 93.7, "epdms": 90.8}

    # Bench2Drive agent contract (4 cameras, 1600x900, old 220).
    b = d["bench2drive_contract"]
    assert b["route_xml"].startswith("bench2drive220.xml")
    assert b["camera_order"] == ["rgb_front", "rgb_back", "rgb_front_left", "rgb_front_right"]
    assert set(b["cameras"]) == {"rgb_front", "rgb_back", "rgb_front_left", "rgb_front_right"}
    assert b["cameras"]["rgb_front"]["fov"] == 70
    assert b["cameras"]["rgb_back"]["fov"] == 110
    assert b["cameras"]["rgb_front"]["x"] == 0.80
    assert b["cameras"]["rgb_front_left"]["y"] == -0.55
    assert b["cameras"]["rgb_front_right"]["y"] == 0.55
    assert b["cameras"]["rgb_back"]["x"] == -2.0
    assert all(v["width"] == 1600 and v["height"] == 900 for v in b["cameras"].values())
    assert b["lidar_radar"] is False
    assert b["ego_state"].startswith("CARLA hero_actor ground-truth")
    assert "20m" in b["ego_state"] or "20 m" in b["ego_state"]
    assert b["result"]["ds"] == 73.27 and b["result"]["sr_pct"] == 46.36
    assert d["results"]["b2d"]["ds"] == 73.27 and d["results"]["b2d"]["sr_pct"] == 46.36
    assert d["results"]["b2d"]["xml"] == "bench2drive220.xml old 220"
    assert "old 220" in d["results"]["b2d"]["xml"]

    assert "B2D_CAMS = {" in agent
    assert '"rgb_front":       dict(x=0.80, y=0.00, z=1.60, yaw=0.0,   fov=70.0)' in agent
    assert '"rgb_back":        dict(x=-2.00, y=0.00, z=1.60, yaw=180.0, fov=110.0)' in agent
    assert '"rgb_front_left":  dict(x=0.27, y=-0.55, z=1.60, yaw=-55.0, fov=70.0)' in agent
    assert '"rgb_front_right": dict(x=0.27, y=0.55, z=1.60, yaw=55.0,  fov=70.0)' in agent
    assert 'B2D_W, B2D_H = 1600, 900' in agent
    assert 'MODEL_W, MODEL_H = 1148, 672' in agent
    assert 'REPLAN_TICKS = 10' in agent and 'DT = 0.05' in agent
    assert '[:, :, [2, 1, 0]]' in agent
    assert 'size=(MODEL_H, MODEL_W), mode="bicubic"' in agent
    assert 'self.hero_actor.get_transform()' in agent
    assert 'self.hero_actor.get_velocity()' in agent
    assert 'self.hero_actor.get_acceleration()' in agent
    assert 'ROUTE_ALIGN, ROUTE_ALIGN_H = 4.0, 30.0' in agent
    assert 'CREEP_AFTER, CREEP_THROTTLE = 12.0, 0.4' in agent
    assert 'route_target(self._tp_route' in agent
    assert 'target_pt=self._route_tp(pose)' in agent
    assert 'if self.tick % REPLAN_TICKS == 0 or self.plan is None:' in agent
    assert 'ctrl.steer = steer' in agent and 'ctrl.brake = 1.0 if brake else 0.0' in agent
    assert 'carla.VehicleControl()' in agent
    assert 'weights_only=False' in agent and 'strict=True' in agent
    assert 'TARGET_DIST = 20.0' in route_target and 'TARGET_DIM = 2' in route_target
    assert 'TARGET_DIST=20.0' in d["bench2drive_contract"]["route_target"]
    assert 'carla.VehicleControl' in d["bench2drive_contract"]["control"] or 'VehicleControl' in d["bench2drive_contract"]["control"]
    assert "ego_status_dim=11 + TARGET_DIM" in agent
    assert '"ckpt": "weights/w4s_b2d_route_tp_ep14.ckpt"' in json.dumps(agent_cfg)
    assert "bench2drive220.xml" in readme
    assert "CARLA 0.9.15" in readme and "CARLA 0.9.15" in eval_sh
    assert "official 1000-clip" in readme or "1000-clip" in readme
    assert "--bs 24" in train_sh and "--epochs 15" in train_sh
    assert "CARLA 0.9.15" in train_sh and "CARLA 0.9.15" in source
    assert "old 220" in d["results"]["b2d"]["xml"] or "old 220" in d["s7_compatibility"]["blockers"][2]
    assert "hero_actor" in d["bench2drive_contract"]["ego_state"]
    assert "route re-ranking" in d["bench2drive_contract"]["deployment_rules"][0]
    assert "command retention" in d["bench2drive_contract"]["deployment_rules"][1]
    assert "creep" in d["bench2drive_contract"]["deployment_rules"][2]
    assert "0.5" in d["bench2drive_contract"]["control"] and "PID" in d["bench2drive_contract"]["control"]

    # License / S7 / source facts.
    c = d["s7_compatibility"]
    assert c["s7_direct_dropin"] is False and c["fixed_rig_6v"] is False
    assert c["carla_runtime_tested"] is False
    assert any("paper CC BY-NC-ND 4.0" in x for x in c["blockers"])
    assert any("4 cameras" in x for x in c["blockers"])
    assert any("old 220" in x for x in c["blockers"])
    assert "no work-zone/S5 eval" in c["s5_relation"]
    assert "generate-and-select" in d["notes"][0]
    assert "no local gpu/carla" in d["notes"][-1].lower()
    assert "2609.36438v1" in source and "Apache-2.0" in source
    assert "CC BY-NC-ND 4.0" in source
    assert "setup.py" in source and "Free for non-commercial" in source

    print("OK: World4Scorer paper/code/license/contract check (CPU only).")
    print("  arXiv 2609.36438v1 (CC BY-NC-ND 4.0); repo Apache-2.0 commit 1014600b; setup classifier conflict; HF weights unverified")
    print("  NAVSIM-v1 PDMS 94.0 / v2 EPDMS 91.4 -> 93.0 inertial reranking; 35.52M params; A100 fp32 106.5ms")
    print("  4-cam 1600x900 FOV70/110 B2D agent old-220 DS 73.27/SR 46.36%; hero_actor ground truth + 20m route point")
    print("  route re-ranking/command retention/creep; replan 0.5s PID; 4 cams not 6V; paper CC BY-NC-ND vs code Apache")
    print("  no local weights/GPU/CARLA; not S7 fixed-rig deployable; method watchlist")


if __name__ == "__main__":
    main()
