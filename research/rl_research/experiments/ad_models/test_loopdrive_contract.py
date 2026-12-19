#!/usr/bin/env python3
"""CPU-only LoopDrive paper/HTML/curated GitHub code contract check."""
from __future__ import annotations

import ast
import collections
import json
import subprocess
import sys
import warnings

sys.dont_write_bytecode = True
from pathlib import Path

import yaml

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/loopdrive")
COMMIT = "2626255371cb87053c79132b44a6f7cb38551e4d"


def literal_assignment(path: Path, name: str):
    tree = ast.parse(path.read_text(encoding="utf-8-sig"))
    for node in tree.body:
        if isinstance(node, ast.Assign):
            for target in node.targets:
                if isinstance(target, ast.Name) and target.id == name:
                    return ast.literal_eval(node.value)
    raise AssertionError(f"assignment {name} not found in {path}")


def main() -> None:
    warnings.filterwarnings("ignore", category=SyntaxWarning)
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()
    commits = (REPO / "commits.txt").read_text()
    cpu_out = (REPO / "cpu_check_output.txt").read_text()

    assert d["model"].startswith("LoopDrive")
    assert d["title"] == "LoopDrive: Compact End-to-End Autonomous Driving with Selectively Looped Transformers"
    assert d["arxiv"] == "2612.06316"
    assert "v1" in d["version"] and "2026-12-03" in d["version"] and "cs.CV" in d["version"]
    assert "15 numbered tables/7 figures" in d["version"] and "PDF not downloaded" in d["version"]
    assert "arXiv nonexclusive-distrib 1.0" in d["version"] and "repo Apache-2.0" in d["version"]
    assert len(d["authors"]) == 9
    assert d["authors"][0] == "Haodi Weng" and d["authors"][-1] == "Hao Zhao"
    assert "The Hong Kong Polytechnic University" in d["affiliations"]
    assert "Shanghai Jiao Tong University" in d["affiliations"]
    assert "Afari Intelligent Drive" in d["affiliations"] and "Tsinghua University" in d["affiliations"]
    assert "nonexclusive-distrib 1.0" in d["license"]["paper"]
    assert "Apache-2.0" in d["license"]["repo"] and "11,357B" in d["license"]["repo"]
    assert "AFARI-Research/LoopDrive" in d["license"]["repo"] and "ModelScope" in d["license"]["repo"]
    assert "torch==2.5.1" in d["license"]["deps"] and "Python 3.10" in d["license"]["deps"]
    assert "HUGSIM_garage" in d["license"]["deps"] and "NAVSIM navtest" in d["license"]["deps"]
    assert d["code"]["available"] is True and d["code"]["verified"] is True
    assert d["code"]["repo"] == "https://github.com/AFARI-Research/LoopDrive" and d["code"]["commit"] == COMMIT
    rs = d["code"]["release_scope"]
    assert COMMIT in rs and "2026-12-07T13:13:30Z" in rs and "104 entries/87 blobs/18,894,224B raw" in rs
    assert "73 selected text/code files/269,899B" in rs and "35 Python/5,294 lines" in rs
    assert "14 blobs/18,624,325B" in rs and "assets/README.md 135B retained" in rs
    assert "35 Python AST pass" in d["code"]["cpu_check"] and "8 YAML safe_load pass" in d["code"]["cpu_check"]
    assert "torch missing" in d["code"]["cpu_check"] and "7 SH bash -n pass" in d["code"]["cpu_check"]
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    assert "AFARI-Research/LoopDrive" in d["weights"]["available"] and "ModelScope" in d["weights"]["available"]
    assert audit["repo_verified"] is True and audit["commit"] == COMMIT
    assert audit["paper_tables"] == 15 and audit["paper_figures"] == 7
    assert audit["paper_html_tables"] == 15 and audit["paper_html_figures"] == 7
    assert audit["paper_date"] == "2026-12-03" and audit["paper_license"] == "arXiv nonexclusive-distrib 1.0"
    assert "Apache-2.0" in audit["repo_license"]
    assert audit["weights_verified"] is False and audit["weights_downloaded"] is False
    assert "2612.06316v1" in source and COMMIT in source
    assert "15 numbered tables/7 figures" in source and "未实测" in source and "未实测" in abstract
    assert "does not change" in source.lower() and "does not change" in abstract.lower()
    assert COMMIT in commits and "2026-12-07T13:13:30Z" in commits
    assert "87 blobs / 18,894,224" in commits and "73 selected text/code files / 269,899" in commits
    assert "Apache-2.0" in commits and "AFARI-Research/LoopDrive" in commits

    mr = d["metrics_results"]
    assert "93.8" in mr["navsim_v1"] and "93.7" in mr["navsim_v1"]
    assert "48% fewer params" in mr["navsim_v1"] and "16.5% fewer GFLOPs" in mr["navsim_v1"]
    assert "51.3" in mr["hugsim"] and "37.3" in mr["hugsim"] and "345" in mr["hugsim"]
    assert "49.8" in mr["hugsim"] and "35.7" in mr["hugsim"]
    assert "48.6" in mr["navsim_v2"] and "52.8" in mr["navsim_v2"] and "54.0" in mr["navsim_v2"]
    assert "48.3" in mr["navsim_v2"] and "54.6" in mr["navsim_v2"]
    assert "21M params/292 GFLOPs" in mr["efficiency"] and "112.5ms" in mr["efficiency"] and "403MiB" in mr["efficiency"]
    assert "single PPU" in mr["efficiency"] and "not identified as RTX 3090" in mr["efficiency"]
    assert "91.5" in mr["ablations"] and "90.9" in mr["ablations"] and "87.5" in mr["ablations"]
    assert "86.3" in mr["ablations"] and "89.5" in mr["ablations"]
    assert "no CARLA 0.9.16" in mr["limits"] and "4 cameras" in mr["limits"]
    assert "weights HF/ModelScope not downloaded" in mr["limits"]

    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False and comp["b2d_eval"] is False
    assert comp["carla_eval"] is False and comp["work_zone"] is False and comp["code_available"] is True
    assert comp["weights_downloaded"] is False and comp["s5_relevant"] is False and comp["s7_candidate"] is False
    assert "NAVSIM" in comp["blockers"][0] and "not CARLA 0.9.16" in comp["blockers"][0]
    assert "4 NAVSIM cameras" in comp["blockers"][1] and "no LiDAR" in comp["blockers"][1]
    assert "torch missing" in comp["blockers"][2] and "not downloaded/verified" in comp["blockers"][2]
    assert "watchlist" in comp["s7_role"] and "does not change" in comp["s7_role"].lower()
    assert "watchlist only" in comp["s5_relation"] and "no s5" in comp["s5_relation"].lower()
    assert "未实测" in d["notes"][-1] and cpu_out.startswith("OK:")

    root_files = sorted(p.name for p in REPO.iterdir() if p.is_file())
    assert root_files == ["ABSTRACT.md", "FACTS.json", "SOURCE.md", "commits.txt", "cpu_check_output.txt", "repo_audit.json"], root_files
    code = REPO / "code"
    files = sorted(p for p in code.rglob("*") if p.is_file())
    py = sorted(p for p in files if p.suffix == ".py")
    assert len(files) == 73, len(files)
    assert len(py) == 35, len(py)
    assert sum(p.stat().st_size for p in files) == 269899
    assert sum(len(p.read_text(encoding="utf-8").splitlines()) for p in py) == 5294
    ext = collections.Counter(p.suffix.lower() for p in files)
    assert ext[".py"] == 35 and ext[".md"] == 18 and ext[".yaml"] == 7 and ext[".yml"] == 1
    assert ext[".sh"] == 7 and ext[".lock"] == 1 and ext[""] == 4
    forbidden = {".pt", ".pth", ".ckpt", ".safetensors", ".npy", ".npz", ".pdf", ".png", ".jpg", ".jpeg", ".gif", ".mp4", ".whl", ".pyc", ".pkl", ".h5"}
    for p in files:
        assert p.suffix.lower() not in forbidden, p
        assert "__pycache__" not in str(p) and ".pytest_cache" not in str(p), p
    asset_files = sorted(str(p.relative_to(code)) for p in (code / "assets").rglob("*") if p.is_file())
    assert asset_files == ["assets/README.md"], asset_files
    for p in py:
        ast.parse(p.read_text(encoding="utf-8-sig"))
    yml = sorted(p for p in files if p.suffix.lower() in {".yaml", ".yml"})
    assert len(yml) == 8
    loaded = {}
    for p in yml:
        loaded[str(p.relative_to(code))] = yaml.safe_load(p.read_text())
    shs = sorted(p for p in files if p.suffix.lower() == ".sh")
    assert len(shs) == 7
    for p in shs:
        subprocess.run(["bash", "-n", str(p)], check=True)
    assert "Apache License" in (code / "LICENSE").read_text()
    assert "Apache License" in (code / "navsim/agents/drivoR/LICENSE").read_text()
    readme = (code / "README.md").read_text()
    assert "48% fewer parameters and 16.5% less compute" in readme
    assert "93.8" in readme and "48.6" in readme and "52.8" in readme and "54.0" in readme
    assert "HUGSIM" in readme and "prechallenge345" in (code / "hugsim/README.md").read_text()
    assert "AFARI-Research/LoopDrive" in readme and "ModelScope" in readme
    assert "navtest-trainval-best.ckpt" in readme and "prechallenge345" in (code / "hugsim/README.md").read_text()
    navtest = loaded["configs/navtest.yaml"]
    assert navtest["benchmark"] == "navtest" and navtest["encoder_count"] == 10 and navtest["trajectory_count"] == 8
    assert navtest["evaluation_scenes"] == 12146
    assert navtest["recipes"]["trainval"]["scenes"] == 103288 and navtest["recipes"]["trainval"]["epochs"] == 25
    assert navtest["recipes"]["simscale_134k"]["gpus"] == 8 and navtest["recipes"]["simscale_134k"]["scenes"] == 238020
    navhard = loaded["configs/navhard.yaml"]
    assert navhard["benchmark"] == "navhard_two_stage" and navhard["evaluation_scenes"] == 5912
    assert navhard["recipes"]["navtrain"]["epochs"] == 20 and navhard["recipes"]["simscale_134k"]["epochs"] == 60
    hugsim = loaded["configs/hugsim.yaml"]
    assert hugsim["scenario_set"] == "prechallenge345" and hugsim["evaluation_scenarios"] == 345
    imagenet = loaded["configs/imagenet.yaml"]
    assert imagenet["epochs"] == 20 and imagenet["batch_per_gpu"] == 8 and imagenet["learning_rate"] == 1e-4
    planner = loaded["navsim/agents/loopdrive/planner.yaml"]["config"]
    assert planner["proposal_num"] == 64 and planner["image_size"] == [1148, 672]
    assert planner["cam_f0"] == [3] and planner["cam_l0"] == [3] and planner["cam_r0"] == [3] and planner["cam_b0"] == [3]
    assert planner["cam_l1"] == [] and planner["cam_l2"] == [] and planner["lidar_pc"] == []
    assert planner["trajectory_sampling"]["time_horizon"] == 4 and planner["trajectory_sampling"]["interval_length"] == 0.5
    assert planner["image_backbone"]["lora_rank"] == 32 and planner["image_backbone"]["use_lora"] is True
    assert "torch==2.5.1" in " ".join(loaded["environment.yml"]["dependencies"][-1]["pip"])
    lock = yaml.safe_load((code / "upstream.lock").read_text())
    assert lock["drivor_source"]["commit"].startswith("fc6e5aa")
    assert lock["navsim"]["navtest_commit"].startswith("0811876")
    assert lock["hugsim_garage"]["commit"].startswith("c18814c")
    model_py = (code / "navsim/agents/loopdrive/model.py").read_text()
    for variant in ["main", "loop-trajectory", "loop-encoder", "loop-all", "no-distill", "frozen-encoder", "full-finetune", "fixed-counts", "no-interval-cond"]:
        assert f'"{variant}"' in model_py, variant
    assert literal_assignment(code / "navsim/agents/loopdrive/model.py", "TRAJECTORY_COUNTS") == (2, 8)
    assert literal_assignment(code / "navsim/agents/loopdrive/encoder.py", "LAYERS") == (1, 3, 6, 10, 12)
    assert literal_assignment(code / "navsim/agents/loopdrive/encoder.py", "COUNT_RANGES") == ((1, 1), (2, 4), (2, 5), (2, 4), (1, 1))
    assert literal_assignment(code / "navsim/agents/loopdrive/encoder.py", "EVAL_COUNTS") == {
        8: (1, 2, 2, 2, 1), 10: (1, 2, 4, 2, 1), 12: (1, 3, 4, 3, 1), 15: (1, 4, 5, 4, 1)
    }
    agent_sensors = literal_assignment(code / "navsim/agents/loopdrive/agent.py", "SENSORS")
    assert "cam_f0" in agent_sensors and "cam_l0" in agent_sensors and "cam_r0" in agent_sensors and "cam_b0" in agent_sensors
    assert "lidar_pc" in agent_sensors
    assert (code / "navsim/agents/loopdrive/agent.py").read_text().count("strict=True") >= 1

    print("OK: LoopDrive paper/HTML/curated GitHub code contract check (CPU only).")
    print("  arXiv 2612.06316v1 (2026-12-03, cs.CV, comments Project page + Code, no journal ref, HTML 15 numbered tables/7 figures, PDF not downloaded, paper arXiv nonexclusive-distrib 1.0; 9 authors HK PolyU/SJTU/Tongji/CUC/BIT/Afari/Tsinghua)")
    print("  repo AFARI-Research/LoopDrive main commit 2626255371cb87053c79132b44a6f7cb38551e4d (2026-12-07T13:13:30Z; created 2026-12-02; API size 18,075KB; 65 stars/5 forks; Apache-2.0; tree 104 entries/87 blobs/18,894,224B raw; curated snapshot 6 root files + code/ 73 files/269,899B (35 Python/5,294 lines; 18 MD/7 YAML/1 YML/7 SH/1 lock/4 no-ext=LICENSE+.gitignore+.gitattributes+navsim/agents/drivoR/LICENSE) excluding 14 image blobs/18,624,325B (assets images; assets/README.md retained); HF AFARI-Research/LoopDrive + ModelScope weights not downloaded/verified; NAVSIM/HUGSIM/SimScale data not downloaded)")
    print("  method: DrivoR-based generate-then-select camera-only planner; 4 NAVSIM cameras cam_f0/cam_l0/cam_r0/cam_b0 with 3-frame history + ego status, no LiDAR; 64 candidates x 8 poses over 4s@0.5s; looped perception encoder (5 segments distilled from DINOv2 ViT-S, default 10 block applications, selectable 8/10/12/15) + looped trajectory decoder (8 applications, interval-conditioned gates), scorer untied; two-stage ImageNet distillation (20 epochs, batch8/gpu, lr1e-4) then LoRA rank32 driving adaptation; random loop counts; 21M params/292 GFLOPs vs DrivoR 41M/350 (-48% params/-16.5% GFLOPs)")
    print("  results (paper/README, 未实测): NAVSIM-v1 navtest PDMS 93.8 trainval (94.2 +65k SimScale, 94.4 +134k; navtrain 93.0) vs DrivoR 93.7; NAVSIM-v2 navhard EPDMS 48.6/52.8/54.0 vs DrivoR 48.3/52.3/54.6; HUGSIM zero-shot 345 scenarios RC 51.3/HD 37.3 vs DrivoR 49.8/35.7; Table4 21M/292 GFLOPs/112.5ms/403MiB fp32 single unnamed PPU; ablations navval main 91.5, loop-all 90.9, no-distill 87.5, frozen-encoder 86.3, full-finetune 89.5")
    print("  CPU checks: 35 Python AST pass; 8 YAML safe_load pass; 7 SH bash -n pass; static README/configs/planner.yaml/LoopDriveModel variants/EVAL_COUNTS/COUNT_RANGES/upstream.lock/license checks; torch missing so LoopDriveAgent import/NAVSIM/HUGSIM/training/eval not run; no GPU/CUDA/weights/data/rollouts; no __pycache__/.pyc")
    print("  caveats: NAVSIM/HUGSIM only (HUGSIM 3DGS not CARLA); 4V camera-only no LiDAR; no CARLA0.9.16/B2D0.0.4/fixed-rig6V/S5 runtime/LEAD; weights HF/ModelScope + datasets not downloaded/verified; weight license unverified; paper arXiv nonexclusive-distrib 1.0 vs repo Apache-2.0; training configs 4-8 GPUs; S7/S5 compact-looped-Transformer architecture/efficiency watchlist; does not change AlignDrive->SparseDriveV2->HiP-AD order, SafeDriveVLA fallback, or S5 LEAD/CaRL teacher route; 未实测")


if __name__ == "__main__":
    main()
