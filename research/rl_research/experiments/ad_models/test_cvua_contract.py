#!/usr/bin/env python3
"""CPU-only CVUA paper/HTML/GitHub code contract check."""
from __future__ import annotations

import ast
import json
import sys
import warnings

sys.dont_write_bytecode = True
from pathlib import Path

import yaml

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/cvua")
COMMIT = "33f1e86c57653004955cdf2bb3e16c1844b052ce"


def main() -> None:
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()
    commits = (REPO / "commits.txt").read_text()
    cpu_out = (REPO / "cpu_check_output.txt").read_text()

    assert d["model"] == "Cross-View Uncertainty Alignment (CVUA)"
    assert d["title"] == "Cross-View Predictive Uncertainty Alignment for Bird's-Eye-View Segmentation from Multi-Camera Images"
    assert d["arxiv"] == "2612.08529"
    assert "v1" in d["version"] and "2026-12-05" in d["version"] and "cs.CV primary + cs.LG" in d["version"]
    assert "comments 10 pages/3 figures/4 tables" in d["version"]
    assert "Accepted as regular paper IEEE BigData 2026" in d["version"]
    assert "4 numbered tables/3 figures" in d["version"]
    assert "PDF not downloaded" in d["version"]
    assert "arXiv nonexclusive-distrib 1.0" in d["version"]
    assert "no root LICENSE" in d["version"]
    assert "Accepted as a regular paper" in d["venue"] and "no journal reference" in d["venue"]
    assert len(d["authors"]) == 5 and d["authors"][0] == "Tianhao Wang" and d["authors"][-1] == "Feng Chen"
    assert any("Texas at Dallas" in a for a in d["affiliations"])
    assert any("California, Berkeley" in a for a in d["affiliations"])
    assert "nonexclusive-distrib 1.0" in d["license"]["paper"]
    assert "NO root LICENSE file" in d["license"]["repo"]
    assert "33f1e86c57653004955cdf2bb3e16c1844b052ce" in d["license"]["repo"]
    assert "git@git.sinomo.net:pdml/internimage.git" in d["license"]["repo"]
    assert "Architecture-agnostic training-time cross-view uncertainty alignment" in d["license"]["deps"]
    assert "DeepLabv3+ ResNet101" in d["license"]["deps"]
    assert "Delaunay triangulation" in d["license"]["deps"]
    assert "CARLA k=800 tau=0.90" in d["license"]["deps"] and "NuScenes k=50 tau=0.50" in d["license"]["deps"]
    assert "LSS, CVT, CycleBEV, SimpleBEV, GaussianLSS" in d["license"]["deps"]
    assert "host torch MISSING" in d["license"]["deps"]
    assert d["code"]["available"] is True and d["code"]["verified"] is True
    assert d["code"]["repo"] == "https://github.com/UTD-Autopilot/UncertaintyBEVMapping"
    assert d["code"]["commit"] == COMMIT
    assert "default branch topk2" in d["code"]["release_scope"]
    assert "tree 284 entries/230 blobs/44,918,161 bytes raw" in d["code"]["release_scope"]
    assert "snapshot code/ 221 selected text/code files/1,112,015 bytes" in d["code"]["release_scope"]
    assert "133 Python/23,327 lines" in d["code"]["release_scope"]
    assert "excluding notebooks/" in d["code"]["release_scope"] and "wheels/" in d["code"]["release_scope"]
    assert "133 Python/23,327 lines AST-parse pass" in d["code"]["cpu_check"]
    assert "51 YAML safe_load pass" in d["code"]["cpu_check"]
    assert "no torch/CUDA/data/GPU run" in d["code"]["cpu_check"]
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    assert "no pretrained checkpoints/weights downloaded or verified" in d["weights"]["available"]
    assert audit["repo_verified"] is True and audit["repo_link"] == "https://github.com/UTD-Autopilot/UncertaintyBEVMapping"
    assert audit["commit"] == COMMIT and audit["paper_tables"] == 4 and audit["paper_figures"] == 3
    assert audit["paper_license"] == "arXiv nonexclusive-distrib 1.0"
    assert "NO root LICENSE file" in audit["repo_license"]
    assert audit["project_page"] is None and audit["weights_verified"] is False and audit["weights_downloaded"] is False
    assert "2612.08529v1" in source and COMMIT in source
    assert "4 numbered tables/3 figures" in source and "arXiv nonexclusive-distrib 1.0" in abstract
    assert "未实测" in source and "未实测" in abstract
    assert "does not change" in abstract and "does not change" in source
    assert "watchlist" in abstract.lower() and "watchlist" in source.lower()
    assert COMMIT in commits and "2025-05-24T06:43:31Z" in commits
    assert "NO root LICENSE file" in commits and "44,918,161 bytes raw" in commits
    assert "??" not in json.dumps(d, ensure_ascii=False)

    mr = d["metrics_results"]
    assert "LSS CVUA .0697/.7025, .0583/.7211" in mr["table1_ood_detection"] or "CVUA .0697/.7025, .0583/.7211" in mr["table1_ood_detection"]
    assert "CVUA .0973/.8918, .1226/.8945" in mr["table1_ood_detection"]
    assert "CVUA .0866/.8327, .0908/.8331" in mr["table1_ood_detection"]
    assert "CVUA .1312/.8528, .1579/.8784" in mr["table1_ood_detection"]
    assert "CVUA .0629/.8055, .0580/.8183" in mr["table1_ood_detection"]
    assert "AUPR gains .0509-.1478 CARLA and .0197-.1326 NuScenes" in mr["table1_ood_detection"]
    assert "AUROC gains .0064-.1766 CARLA and .0190-.1909 NuScenes" in mr["table1_ood_detection"]
    assert "CVUA w/o Top-k gives smaller gains" in mr["ablations_tables3_4"]
    assert "predicted camera labels AUPR .05205/AUROC .6559 vs ground-truth camera labels .06200/.7589" in mr["ablations_tables3_4"]
    assert "random removal of 0-50% camera uncertainty pixels CARLA SimpleBEV AUPR .1312->.1280, AUROC .8528->.8401" in mr["ablations_tables3_4"]
    assert "k=60/55/50/45/40 AUPR .0560/.0562/.0554/.0552/.0561, AUROC .7199/.7210/.7039/.7035/.7062" in mr["ablations_tables3_4"]
    assert "binary vehicle/background" in mr["limitations"]
    assert "Delaunay reconstruction vehicle IoU .4796/OOD IoU .2432" in mr["limitations"]
    assert "no closed-loop planning/control" in mr["limitations"]
    assert "no code root LICENSE" in mr["limitations"]

    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False
    assert comp["b2d_eval"] is False and comp["carla_eval"] is True and comp["carla_ood_perception"] is True
    assert comp["work_zone"] is False and comp["code_available"] is True and comp["repo_license"] is False
    assert comp["bev_segmentation_uq"] is True and comp["multi_camera_bev"] is True
    assert comp["ood_detection"] is True and comp["training_only_alignment"] is True and comp["s7_candidate"] is False
    assert "Perception uncertainty/OOD detection" in comp["blockers"][0]
    assert "NO root LICENSE" in comp["blockers"][1]
    assert "Requires PyTorch/CUDA/DCNv3/mmcv/pointbev ops" in comp["blockers"][2]
    assert "mapping artifacts/Delaunay" in comp["blockers"][3]
    assert "multi-camera BEV perception reliability/OOD watchlist" in comp["s7_role"]
    assert "does not change" in comp["s7_role"] and "no S5" in comp["s5_relation"]
    assert "未实测" in d["notes"][-1]
    assert cpu_out.strip()

    # Snapshot structure and code hygiene
    root_files = sorted(p.name for p in REPO.iterdir() if p.is_file())
    assert root_files == ["ABSTRACT.md", "FACTS.json", "SOURCE.md", "commits.txt", "cpu_check_output.txt", "repo_audit.json"], root_files
    code = REPO / "code"
    assert code.is_dir()
    assert not (code / "notebooks").exists() and not (code / "wheels").exists()
    files = sorted(p for p in code.rglob("*") if p.is_file())
    py = sorted(p for p in files if p.suffix == ".py")
    yml = sorted(p for p in files if p.suffix in {".yaml", ".yml"})
    assert len(files) == 221, len(files)
    assert len(py) == 133, len(py)
    assert len(yml) == 51, len(yml)
    assert sum(p.stat().st_size for p in files) == 1112015
    py_lines = sum(len(p.read_text(errors="ignore").splitlines()) for p in py)
    assert py_lines == 23327, py_lines
    forbidden = {".so", ".egg", ".whl", ".ipynb", ".png", ".jpg", ".jpeg", ".gif", ".webp", ".mp4", ".pdf", ".npy", ".npz", ".ckpt", ".pth", ".pt", ".bin", ".safetensors", ".pyc"}
    for p in files:
        assert p.suffix.lower() not in forbidden, p
        assert "__pycache__" not in str(p), p
        assert p.stat().st_size < 60_000, p
    assert not any("licen" in p.name.lower() for p in files)
    assert not any("licen" in p.name.lower() for p in REPO.iterdir() if p.is_file())
    warnings.simplefilter("ignore", SyntaxWarning)
    for p in py:
        ast.parse(p.read_text(errors="ignore"))
    for p in yml:
        cfg = yaml.safe_load(p.read_text())
        assert isinstance(cfg, dict), p
    cfg = yaml.safe_load((code / "configs/topk2/nuscenes_lss_evidential_topk2_vehicle.yaml").read_text())
    assert cfg["type"] == "evidential_topk" and cfg["map_uncertainty"] is True
    assert cfg["backbone"] == "lss" and cfg["dataset"] == "nuscenes" and cfg["top_k"] == 50
    assert cfg["map_label_expand_size"] == 0 and cfg["num_epochs"] == 40 and cfg["learning_rate"] == 0.01
    cfg2 = yaml.safe_load((code / "configs/topk2/carla_lss_evidential_topk2_vehicle.yaml").read_text())
    assert cfg2["backbone"] == "lss" and cfg2["dataset"] == "carla" and cfg2["top_k"] == 800
    assert (code / "uncertainty_bev_mapping/bev_models/evidential_topk.py").read_text().count("class EvidentialTopK") == 1
    topk_src = (code / "uncertainty_bev_mapping/bev_models/evidential_topk.py").read_text()
    assert "def loss_ood" in topk_src and "torch.topk" in topk_src and "mapped_uncertainty == 1" in topk_src
    loss_src = (code / "uncertainty_bev_mapping/bev_models/loss.py").read_text()
    assert "def ood_reg_topk" in loss_src and "def entropy_reg" in loss_src
    unc_src = (code / "uncertainty_bev_mapping/bev_models/uncertainty.py").read_text()
    assert "def vacuity" in unc_src and "def dissonance" in unc_src
    map_src = (code / "uncertainty_bev_mapping/mapping.py").read_text()
    assert "from scipy.spatial import Delaunay" in map_src and "Delaunay(points).simplices" in map_src
    assert "def points_to_bev" in map_src and "def bev_map_frame" in map_src
    train_src = (code / "uncertainty_bev_mapping/train_bev_topk2_model.py").read_text()
    assert "top_k = config['top_k']" in train_src and "train_step_ood" in train_src and "top_k_loss" in train_src
    req = (code / "requirements.txt").read_text()
    assert "mmcv==1.6.2" in (code / "requirements_mim.txt").read_text()
    assert "spconv-cu126" in req and "nuscenes-devkit" in req and "torch" in req
    assert "requirments.txt" in (code / "README.md").read_text()
    assert "git@git.sinomo.net:pdml/internimage.git" in (code / ".gitmodules").read_text()
    assert (code / "run.py").stat().st_size == 0
    assert (code / "setup.py").stat().st_size == 124

    print("OK: CVUA paper/HTML/GitHub code contract check (CPU only).")
    print("  arXiv 2612.08529v1 (2026-12-05, cs.CV/cs.LG, comments 10 pages/3 figures/4 tables Accepted regular paper IEEE BigData 2026, Code link; HTML 4 numbered tables/3 figures; PDF not downloaded; paper arXiv nonexclusive-distrib 1.0; UT Dallas/UC Berkeley; 5 authors)")
    print("  repo UTD-Autopilot/UncertaintyBEVMapping branch topk2 commit 33f1e86c57653004955cdf2bb3e16c1844b052ce (2025-05-24T06:43:31Z; NO root LICENSE/GitHub API None; tree 284 entries/230 blobs/44,918,161B raw; snapshot code/ 221 files/1,112,015B (133 Python/23,327 lines, 51 YAML) + 6 root files; excluded notebooks/wheels/binaries; .gitmodules private InternImage URL; run.py 0 bytes; README typo requirments.txt; no tests/weights/data)")
    print("  method: training-time CVUA: camera-view epistemic uncertainty (DeepLabv3+ ResNet101) -> geometry-aware Delaunay mapping to BEV -> top-k uncertainty regularization aligning BEV Dirichlet vacuity uncertainty with mapped camera uncertainty (loss_ood: mapped mask + torch.topk + ood_reg; configs CARLA k=800/tau.90, NuScenes k=50/tau.50; beta 1e-3, gamma 1e-2, 40 epochs); inference uses only BEV backbone; 5 backbones LSS/CVT/CycleBEV/SimpleBEV/GaussianLSS; CARLA Wolf/Kangaroo, NuScenes Motorcycle/Barrier true OOD")
    print("  results (paper HTML, 未实测): Table I CARLA Wolf/Kangaroo AUPR/AUROC CVUA LSS .0697/.7025, .0583/.7211 (EDL-UFCE .0047/.6821, .0035/.7102); CVT .0973/.8918, .1226/.8945; CycleBEV .0866/.8327, .0908/.8331; SimpleBEV .1312/.8528, .1579/.8784; GaussianLSS .0629/.8055, .0580/.8183; gains over strongest non-CVUA AUPR .0509-.1478 CARLA/.0197-.1326 NuScenes, AUROC .0064-.1766/.0190-.1909; vehicle IoU change <=.0369; ablations: w/o Top-k smaller gains, camera cue predicted .05205/.6559 vs GT .06200/.7589, random pixel removal 0-50% small degradation, k40-60 AUPR .0010/AUROC .0175; map expansion degrades")
    print("  CPU checks: 133 Python/23,327 lines AST-pass (2 invalid \\s SyntaxWarnings); 51 YAML safe_load pass; static config/evidential_topk/loss/uncertainty/mapping/train checks pass; no tests; torch/CUDA/data/CARLA missing so no GPU/training run")
    print("  caveats: perception UQ/BEV OOD only; depth/calibration dependence; Delaunay mapping artifacts (reconstruction vehicle IoU .4796/OOD .2432); pseudo-OOD split; future uncertain geometry/dynamic env; no closed-loop planning/control; repo NO root LICENSE/private submodule/CUDA binaries/notebooks/empty run.py; no B2D0.0.4/fixed-rig6V/S7/S5/LEAD; multi-camera BEV reliability/OOD watchlist; not S7/S5; 未实测")


if __name__ == "__main__":
    main()
