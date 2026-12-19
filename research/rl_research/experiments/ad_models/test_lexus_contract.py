#!/usr/bin/env python3
"""CPU-only LExUS paper/HTML v1/GitHub code snapshot contract check."""
from __future__ import annotations

import json
import sys
import warnings

sys.dont_write_bytecode = True
from pathlib import Path

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/lexus")


def main() -> None:
    warnings.filterwarnings("ignore", category=SyntaxWarning)
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()
    commits = (REPO / "commits.txt").read_text()
    cpu = (REPO / "cpu_check_output.txt").read_text()

    assert d["model"].startswith("LExUS (LiDAR Outlier Exposure for 3D Unknown Segmentation in Autonomous Driving")
    assert d["title"] == "LExUS: LiDAR Outlier Exposure for 3D Unknown Segmentation in Autonomous Driving"
    assert d["arxiv"] == "2612.07716"
    ver = d["version"]
    assert "v1" in ver and "2026-12-04" in ver and "cs.CV" in ver and "no comments field" in ver
    assert "DOI 10.1109/LRA.2026.3756298" in ver and "HTML 7 tables/5 figures" in ver
    assert "IEEE Robotics and Automation Letters" in ver and "November 2026" in ver
    assert "arXiv nonexclusive-distrib 1.0" in ver and "PDF not downloaded" in ver
    assert d["authors"] == ["Alessandro Marinai", "Shyam Nandan Rai", "Carlo Masone", "Tatiana Tommasi"]
    aff = " ".join(d["affiliations"])
    assert "Politecnico di Torino, Turin, Italy" in aff and "first.last@polito.it" in aff
    pp = d["project_page"]
    assert "No standalone project page" in pp and "https://github.com/vandal-lab/LExUS" in pp
    assert "https://huggingface.co/amarinai/LExUS" in pp and "HF API timed out" in pp
    assert "arXiv nonexclusive-distrib 1.0" in d["license"]["paper"] and "DOI 10.1109/LRA.2026.3756298" in d["license"]["paper"]
    lic = d["license"]["repo"]
    assert "Apache-2.0" in lic and "LICENSE 11,357B" in lic and "MASK4FORMER_MIT_LICENSE 1,069B" in lic and "STU_MIT_LICENSE 1,072B" in lic
    assert "CODa and ShapeNet non-commercial" in lic and "not downloaded" in lic
    deps = d["license"]["deps"]
    assert "Ubuntu 22.04, Python 3.8, CUDA 11.8, GCC 11" in deps
    assert "torch==1.13.0+cu117" in deps and "MinkowskiEngine commit 02fc608" in deps and "PyTorch3D v0.7.5" in deps
    assert "requirements.txt 16 pinned entries" in deps and "pytorch-lightning==1.7.2" in deps and "tensorboard==2.13.0" in deps
    assert "local host Python 3.14.6" in deps and "lacks torch/pytorch-lightning/torchmetrics/hydra/omegaconf/MinkowskiEngine/pytorch3d/trimesh/volumentations/loguru/natsort/fire/tensorboard" in deps
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    w = d["weights"]["available"]
    assert "mask4former_inliers.ckpt 476,261,075B" in w and "lexus_stu.ckpt 158,818,437B" in w
    assert "lexus_kitti_other_vehicle.ckpt 158,825,621B" in w and "https://huggingface.co/amarinai/LExUS" in w and "not downloaded" in w
    assert d["code"]["available"] is True and d["code"]["verified"] is True
    assert d["code"]["repo"] == "https://github.com/vandal-lab/LExUS"
    assert d["code"]["commit"] == "273aeff307300e0659281fea53424a7954807e69"
    rs = d["code"]["release_scope"]
    assert "vandal-lab/LExUS main commit 273aeff307300e0659281fea53424a7954807e69" in rs
    assert "1 release tag weights with 3 ckpt assets not downloaded" in rs
    assert "Apache-2.0 LICENSE 11,357B + MASK4FORMER_MIT 1,069B + STU_MIT 1,072B" in rs
    assert "code/ 53 files/1,821,200B" in rs and "36 Python/4,880 lines; 3 shell; 5 YAML" in rs
    assert "tools/coda_objects_index.csv 1,596,701B" in rs and "HF link unverified" in rs
    cc = d["code"]["cpu_check"]
    assert "36/36 Python AST OK" in cc and "3/3 shell bash -n OK" in cc and "5/5 YAML safe_load OK" in cc
    assert "save_labels/load_labels semantic+instance bitpack roundtrip PASS" in cc
    assert "no torch/MinkowskiEngine/PyTorch3D/GPU/STU/SemanticKITTI/ShapeNet/CODa/weights run" in cc
    assert "no __pycache__/.pyc/.pytest_cache" in cc

    assert audit["arxiv"] == "2612.07716v1" and audit["paper_date"] == "2026-12-04"
    assert audit["paper_tables"] == 7 and audit["paper_figures"] == 5
    assert audit["paper_html_tables"] == 7 and audit["paper_html_figures"] == 5
    assert audit["paper_license"] == "arXiv nonexclusive-distrib 1.0 + HTML IEEE (c) 2026 personal-use notice"
    assert "arXiv meta DOI 10.1109/LRA.2026.3756298" in audit["paper_comments"]
    assert "IEEE Robotics and Automation Letters" in audit["paper_venue"] and "10.1109/LRA.2026.3756298" in audit["paper_venue"]
    assert audit["authors"] == d["authors"] and "Politecnico di Torino" in " ".join(audit["affiliations"])
    assert audit["repo_link"] == "https://github.com/vandal-lab/LExUS" and audit["repo_verified"] is True
    assert audit["commit"] == "273aeff307300e0659281fea53424a7954807e69"
    assert "Apache-2.0" in audit["repo_license"] and "MASK4FORMER_MIT 1,069B" in audit["repo_license"] and "CODa/ShapeNet non-commercial" in audit["repo_license"]
    assert audit["weights_verified"] is False and audit["weights_downloaded"] is False
    assert audit["dataset_verified"] is False and audit["dataset_downloaded"] is False
    lc = audit["local_code_check"]
    assert "36/36 Python AST" in lc and "bash -n 3/3" in lc and "YAML safe_load 5/5" in lc
    assert "label bitpack roundtrip PASS" in lc and "53 code files/1,821,200B" in lc and "test_lexus_contract.py passes" in lc
    assert "2612.07716v1" in source and "2612.07716" in abstract
    assert "未实测" in source and "未实测" in abstract and "未实测" in audit["notes"]
    assert d["unmeasured"] == "未实测" and any("未实测" in n for n in d["notes"])
    assert "does not change" in source.lower() and "does not change" in abstract.lower()
    assert "Release LExUS code" in commits and "Update README with publication info" in commits and "weights" in commits
    assert "code snapshot: 53 files, 1821200 bytes; 36 Python/4880 lines; 3 shell; 5 YAML" in cpu
    assert "AST parse: 36/36 OK" in cpu and "bash -n: 3/3 OK; YAML safe_load: 5/5 OK" in cpu
    assert "save_labels/load_labels semantic+instance bitpack roundtrip PASS" in cpu
    assert "not run: torch/pytorch_lightning/MinkowskiEngine/pytorch3d model" in cpu and "no __pycache__/.pyc/.pytest_cache" in cpu

    pipe = d["method"]["pipeline"]
    assert "open-set 3D panoptic segmentation" in pipe and "unknown class" in pipe
    assert "UT Campus Dataset" in pipe and "CODa small split" in pipe and "data-source/naming difference" in pipe
    assert "part augmentation" in pipe and "distance augmentation" in pipe and "epsilon" in pipe
    assert "Occupancy-aware insertion" in pipe and "rotate the anomaly by a small random angle around LiDAR Z" in pipe and "0.5 m radius" in pipe
    assert "Scene-based intensity assignment" in pipe and "k=8 kNN graphs" in pipe and "Dijkstra" in pipe
    assert "alpha_min=1, alpha_max=2, d_max=50 m" in pipe and "linear_end=55.0 m" in pipe
    assert "OHEM" in pipe and "beta=0.3" in pipe and "ohem_min_k=512" in pipe and "weight_contrastive=15.0" in pipe
    assert "12 epochs, AdamW lr 1e-4, batch 6 on 2xRTX4090 (~23 h)" in pipe
    assert "optimizer.lr=5e-5" in pipe and "trainer.max_epochs=42" in pipe
    ev = d["method"]["evaluation"]
    assert "STU benchmark" in ev and "Ouster OS1-128" in ev and "SemanticKITTI" in ev and "Velodyne HDL-64E" in ev
    assert "Deep Ensemble" in ev and "MaxEnergy" in ev and "LiON" in ev and "Ryzen 9 7950X + 2xRTX4090" in ev

    mr = d["metrics_results"]
    assert "Ouster OS1-128" in mr["dataset"] and "UT Campus" in mr["dataset"] and "CODa small split" in mr["dataset"]
    assert "12 epochs on 2xRTX4090 ~23h" in mr["dataset"] and "未实测" in mr["dataset"]
    t1 = mr["table1_stu"]
    assert "LExUS UT+ShapeNet 99.85/0.08/89.07/77.03/78.98/33.60/60.84/26.54" in t1
    assert "LiON ShapeNet M4F 97.02/21.45/40.12/52.15/75.89/3.47/44.23/2.63" in t1
    assert "MaxEnergy 90.83/51.09/2.88/8.87/82.72/0.52/7.34/0.43" in t1
    assert "LExUS ShapeNet 98.90/0.55/77.31/66.88/76.72/8.10/49.97/6.21" in t1
    assert "LExUS UT 99.82/0.13/86.38/71.10/76.80/22.69/54.61/17.43" in t1
    t2 = mr["table2_semantickitti"]
    assert "LExUS UT+ShapeNet 47.94/97.48" in t2 and "LiON M4F 44.99/95.28" in t2 and "MSP 7.51/72.53" in t2
    t3 = mr["table3_scorers"]
    assert "MSP 99.82/0.13/86.38/71.10/76.80/22.69/54.61/17.43" in t3
    assert "MaxEnergy 99.38/0.65/74.51/65.04/75.37/8.54/49.02/6.44" in t3
    t4 = mr["table4_lion_components"]
    assert "LiON pasting + LiON loss 97.02/21.45/40.12/52.15/75.89/3.47/44.23/2.63" in t4
    assert "LExUS pasting + LExUS loss 98.90/0.55/77.31/66.88/76.72/8.10/49.97/6.21" in t4
    t5 = mr["table5_injection_ablation"]
    assert "full 99.82/0.13/86.38/71.10/76.80/22.69/54.61/17.43" in t5
    assert "no O (occupancy) 97.91/5.29/45.63/61.93/75.84/2.44/46.97/1.85" in t5
    assert "Gaussian intensity 99.20/0.40/79.58/70.75/76.09/12.45/53.83/9.48" in t5
    t6 = mr["table6_loss_ablation"]
    assert "no dist/no OHEM 99.44/0.67/81.28/70.56/76.38/6.33/53.66/4.83" in t6
    assert "beta0.3 99.82/0.13/86.38/71.10/76.80/22.69/54.61/17.43" in t6
    t7 = mr["table7_latency"]
    assert "offline occupancy precompute 15.1±1.3 ms" in t7 and "train pasting total ~84.7 ms" in t7
    assert "train network ~787.2 ms" in t7 and "inference ~158.6 ms" in t7 and "MSP overhead 0.12±0.00" in t7
    lim = mr["limitations"]
    assert "reduce Segmentation Quality (SQ)" in lim and "UT Campus Dataset while repo README/code uses CODa small split" in lim
    assert "lr 5e-5 and distance_weight_linear_end 55m vs paper 1e-4 and d_max 50m" in lim
    assert "no CARLA/camera/radar/planning/real-world/fixed-rig6V/S5/LEAD" in lim and "未实测" in lim

    ca = d["code_audit"]
    assert "Verified public GitHub repo vandal-lab/LExUS" in ca["repo_check"]
    assert "1 release tag weights with 3 ckpt assets not downloaded" in ca["repo_check"]
    assert "CODa small split while paper describes UT Campus Dataset" in ca["repo_check"]
    assert "code/ 53 files/1,821,200B" in ca["contents"] and "tools/coda_objects_index.csv 1,596,701B" in ca["contents"]
    assert "eval.common save_labels/load_labels bitpack roundtrip PASS" in ca["tests_runtime"]
    assert "no __pycache__/.pyc/.pytest_cache" in ca["tests_runtime"]
    assert "repo Apache-2.0 + bundled Mask4Former/STU MIT texts" in ca["license_note"]

    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False and comp["b2d_eval"] is False
    assert comp["carla_eval"] is False and comp["work_zone"] is False and comp["code_available"] is True
    assert comp["weights_downloaded"] is False and comp["s5_relevant"] is False and comp["s7_candidate"] is False
    assert "mask4former_inliers/lexus_stu/lexus_kitti_other_vehicle 3 GitHub release assets" in comp["blockers"][0]
    assert "Python 3.8/CUDA 11.8/GCC 11" in comp["blockers"][1] and "MinkowskiEngine --force_cuda" in comp["blockers"][1]
    assert "Only LiDAR point-cloud OOD/unknown segmentation on STU/SemanticKITTI" in comp["blockers"][2]
    assert "Data mismatch (paper UT Campus vs repo CODa small split)" in comp["blockers"][3]
    assert "all results 未实测" in comp["blockers"][3]
    assert "watchlist only" in comp["s7_role"].lower() and "does not change" in comp["s7_role"].lower()
    assert "AlignDrive→SparseDriveV2→HiP-AD order" in comp["s7_role"] and "SafeDriveVLA fallback" in comp["s7_role"]
    assert "S5 LEAD/CaRL teacher route" in comp["s7_role"]
    assert "watchlist only" in comp["s5_relation"].lower()

    root_files = sorted(p.name for p in REPO.iterdir() if p.is_file())
    assert root_files == ["ABSTRACT.md", "FACTS.json", "SOURCE.md", "commits.txt", "cpu_check_output.txt", "repo_audit.json"], root_files
    root_entries = sorted(p.name for p in REPO.iterdir())
    assert root_entries == sorted(root_files + ["code"]), root_entries
    code = REPO / "code"
    code_files = sorted(p for p in code.rglob("*") if p.is_file())
    assert len(code_files) == 53 and sum(p.stat().st_size for p in code_files) == 1821200
    assert (code / "LICENSE").stat().st_size == 11357
    assert (code / "licenses" / "MASK4FORMER_MIT_LICENSE").stat().st_size == 1069
    assert (code / "licenses" / "STU_MIT_LICENSE").stat().st_size == 1072
    assert (code / "conf" / "lexus_stu.yaml").exists() and (code / "tools" / "coda_objects_index.csv").stat().st_size == 1596701
    assert (code / "models" / "criterion.py").exists() and (code / "datasets" / "pasting.py").exists()
    assert not any(REPO.rglob("__pycache__")) and not any(REPO.rglob("*.pyc")) and not any(REPO.rglob(".pytest_cache"))

    print("OK: LExUS paper/HTML v1/GitHub code snapshot contract check (CPU only).")
    print("  arXiv 2612.07716v1 (2026-12-04, cs.CV, no comments field, arXiv meta DOI 10.1109/LRA.2026.3756298, HTML 7 tables/5 figures, IEEE RA-L November 2026 (c) 2026 IEEE personal-use notice, PDF not downloaded, paper arXiv nonexclusive-distrib 1.0; 4 authors Politecnico di Torino; GitHub https://github.com/vandal-lab/LExUS)")
    print("  repo vandal-lab/LExUS main commit 273aeff307300e0659281fea53424a7954807e69 (2026-12-10T14:22:11Z; 4 commits; 1 release tag weights with 3 ckpt assets not downloaded; created 2026-11-06T14:16:51Z; pushed 2026-12-10T14:22:11Z; API 259KB; 6 stars/0 forks; Apache-2.0 LICENSE 11,357B + MASK4FORMER_MIT 1,069B + STU_MIT 1,072B); snapshot root 6 + code/ 53 files/1,821,200B (36 Python/4,880 lines; 3 shell; 5 YAML; CSV 1,596,701B)")
    print("  method/paper (未实测): LiDAR open-set panoptic unknown segmentation via sparse point-cloud Outlier Exposure; auxiliary outliers ShapeNet CAD + real LiDAR (paper UT Campus Dataset, repo CODa small split); part+distance augmentation; occupancy-aware insertion (ground bins free if road/no other inlier, rotate around Z retry, 0.5 m ground, remove occluded); scene intensity k=8 kNN + Dijkstra transfer; fine-tune Mask4Former3D with L_M4F + weighted CE on sigmoid OOD score (MSP default), 1/|I|, distance alpha 1-2 (paper dmax 50m/config 55m), OHEM beta 0.3 min_k512, weight 15.0; paper 12 epochs lr 1e-4 batch 6 2xRTX4090 ~23 h (config lr 5e-5/max_epochs 42)")
    print("  results (paper HTML v1, 未实测): Table I STU LExUS UT+ShapeNet 99.85/0.08/89.07/77.03/78.98/33.60/60.84/26.54 vs LiON M4F 97.02/21.45/40.12/52.15/75.89/3.47/44.23/2.63 and MaxEnergy 90.83/51.09/2.88/8.87/82.72/0.52/7.34/0.43; Table II SemanticKITTI AUPRC/AUROC 47.94/97.48 vs LiON M4F 44.99/95.28; Table V no occupancy AP 45.63/PQ 1.85 vs full 86.38/17.43; Table VI OHEM beta 0.3 best; Table VII inference 158.6ms (MSP 0.12ms), occupancy 15.1ms, pasting 84.7ms, network 787.2ms")
    print("  CPU/dispatch: 36/36 Python AST; bash -n 3/3; YAML safe_load 5/5; eval.common label bitpack roundtrip PASS; convert_to_builtin_types PASS; local missing torch/pytorch-lightning/torchmetrics/hydra/omegaconf/MinkowskiEngine/pytorch3d/trimesh/volumentations/loguru/natsort/fire/tensorboard; no GPU/data/weights run; no caches; test_lexus_contract.py passes")
    print("  caveats: SQ drop for OE; paper UT Campus vs repo CODa small split; config lr 5e-5 vs 1e-4, dmax 55m vs 50m; Python 3.8/CUDA 11.8/MinkowskiEngine/PyTorch3D; checkpoints/HF unverified and not downloaded; CODa/ShapeNet non-commercial; only STU/SemanticKITTI LiDAR OOD segmentation, not CARLA/fixed-rig6V/S5/LEAD; S7/S5 LiDAR OE/unknown segmentation watchlist; not policy/teacher; does not change AlignDrive→SparseDriveV2→HiP-AD order, SafeDriveVLA fallback, or S5 LEAD/CaRL teacher route; 未实测")


if __name__ == "__main__":
    main()
