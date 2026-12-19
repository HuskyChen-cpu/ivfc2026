#!/usr/bin/env python3
"""CPU-only AGT paper/HTML/curated GitHub code contract check."""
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

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/agt")
COMMIT = "59fd994ed80d0ba5da33a77216e207e6cf414fa2"


def main() -> None:
    warnings.filterwarnings("ignore", category=SyntaxWarning)
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()
    commits = (REPO / "commits.txt").read_text()
    cpu_out = (REPO / "cpu_check_output.txt").read_text()

    assert d["model"].startswith("AGT")
    assert d["title"] == "AGT: Amodal 4D Reconstruction from Obstructed Driving Videos"
    assert d["arxiv"] == "2612.12136"
    assert "v1" in d["version"] and "2026-12-07" in d["version"] and "cs.CV" in d["version"]
    assert "Project page" in d["version"] and "HTML 11 numbered tables/15 figures" in d["version"]
    assert "PDF not downloaded" in d["version"] and "arXiv nonexclusive-distrib 1.0" in d["version"]
    assert "repo Apache-2.0" in d["version"] and "weights/dataset CC BY-NC 4.0" in d["version"]
    assert len(d["authors"]) == 8 and d["authors"][0] == "Bodong Bi" and d["authors"][-1] == "Zhiwen Fan"
    aff = " ".join(d["affiliations"])
    assert "University of Michigan" in aff and "Texas A&M University" in aff and "General Motors" in aff and "University of Liverpool" in aff
    assert "equal contribution" in aff and "corresponding author" in aff
    assert d["project_page"] == "https://agt4d.github.io/"
    assert "nonexclusive-distrib 1.0" in d["license"]["paper"]
    lic = d["license"]["repo"]
    assert "Code Apache-2.0" in lic and "NOTICE 575B" in lic
    assert "cotracker CC BY-NC 4.0" in lic and "pointops2 MIT" in lic and "TAPIP3D Apache-2.0" in lic
    assert "MRBSTUDIO/AGT" in lic and "4.9GB" in lic and "0.7GB" in lic and "MRBSTUDIO/AmodalDrive" in lic
    assert "not downloaded" in lic
    deps = d["license"]["deps"]
    assert "torch2.4.1" in deps and "torchvision0.19.1" in deps and "cu121" in deps
    assert "Python3.12" in deps and "torch2.9.1" in deps and "cu128" in deps
    assert "gsplat1.5.3" in deps and "Qwen/Qwen3.5-35B-A3B" in deps and "vllm0.34.0" in deps
    assert d["code"]["available"] is True and d["code"]["verified"] is True
    assert d["code"]["repo"] == "https://github.com/phai-lab/AGT" and d["code"]["commit"] == COMMIT
    rs = d["code"]["release_scope"]
    assert COMMIT in rs and "2026-12-09T04:48:51Z" in rs and "5 commits" in rs
    assert "245 entries/191 blobs/1,547,816B" in rs
    assert "189 files/998,734B" in rs and "131 Python/19,125 lines" in rs
    assert "excluded 2 webp assets/549,082B" in rs and "pipeline.webp 305,878B" in rs and "teaser.webp 243,204B" in rs
    assert "131 Python AST pass" in d["code"]["cpu_check"] and "8 JSON parse pass" in d["code"]["cpu_check"]
    assert "3 YAML safe_load pass" in d["code"]["cpu_check"] and "torch missing" in d["code"]["cpu_check"]
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    assert "agt_reconstruction.safetensors 4.9GB" in d["weights"]["available"]
    assert "agt_completion_lora.safetensors 0.7GB" in d["weights"]["available"]
    assert "CC BY-NC 4.0" in d["weights"]["available"] and "not downloaded" in d["weights"]["available"]
    assert audit["repo_verified"] is True and audit["commit"] == COMMIT
    assert audit["paper_tables"] == 11 and audit["paper_figures"] == 15
    assert audit["paper_html_tables"] == 11 and audit["paper_html_figures"] == 15
    assert audit["paper_date"] == "2026-12-07" and audit["paper_license"] == "arXiv nonexclusive-distrib 1.0"
    assert "Apache-2.0" in audit["repo_license"] and "CC BY-NC 4.0" in audit["repo_license"]
    assert audit["weights_verified"] is False and audit["weights_downloaded"] is False
    assert audit["dataset_verified"] is False and audit["dataset_downloaded"] is False
    assert "189 files/998,734B" in audit["local_code_check"] and "torch" in audit["local_code_check"]
    assert "2612.12136v1" in source and COMMIT in source
    assert "189 files/998,734B" in source and "未实测" in source and "未实测" in abstract
    assert "does not change" in source.lower() and "does not change" in abstract.lower()
    assert "2026-12-07" in abstract and "arXiv nonexclusive-distrib 1.0" in abstract
    assert COMMIT in commits and "Code Apache-2.0" in commits and "CC BY-NC 4.0" in commits
    commit_lines = commits.split("commits (latest first):\n", 1)[1].strip().splitlines()
    assert len(commit_lines) == 5 and commit_lines[0].startswith(COMMIT + " 2026-12-09T04:48:51Z")
    assert commit_lines[-1].endswith("Initial commit")

    mr = d["metrics_results"]
    assert "1,030 used (855 train/25 val/150 test" in mr["dataset"]
    assert "4,121 input videos -> 1,178 occluder layers" in mr["dataset"]
    assert "9,768 MM-AU" in mr["dataset"] and "1,303 clips" in mr["dataset"] and "49 frame-drop" in mr["dataset"]
    assert "nuScenes 150 scenes/1,206 clips" in mr["dataset"] and "Argoverse2 150 scenes/1,083 clips" in mr["dataset"]
    assert "1/6/11/16" in mr["dataset"] and "12 held-out" in mr["dataset"] and "MM-AU and BDD100K" in mr["dataset"]
    t1 = mr["table1_main"]
    assert "DGGT 18.52/.594/.275" in t1 and "13.63/.621/.359" in t1 and ".177/5.63" in t1
    assert "AGT w/o completion 21.87/.679/.182" in t1 and "19.52/.400/.288" in t1 and ".122/4.89" in t1
    assert "AGT full 22.46/.681/.172" in t1 and "22.65/.699/.129" in t1 and "22.90/.318/.267" in t1 and ".114/4.83" in t1
    assert "+3.94dB full" in t1 and "+9.27dB unobserved" in t1
    t2 = mr["table2_zeroshot"]
    assert "DGGT 17.30/.584/.326/.209" in t2 and "16.72/.571/.303/.201" in t2
    assert "AGT 19.94/.674/.216/.170, 20.40/.655/.197/.168" in t2
    assert "20.31/.694/.162" in t2 and "19.39/.394/.286" in t2 and "20.80/.673/.148" in t2
    t3 = mr["table3_ablation"]
    assert "Random Masks 21.16/.668/.151, 11.50/.616/.351" in t3
    assert "+Real Opaque Occluders 21.86/.694/.136, 18.48/.413/.293" in t3
    assert "+Translucent Reflections 22.65/.701/.128, 19.52/.400/.288" in t3
    assert "Baseline+AmodalDrive 22.33/.682/.178, 21.57/.428/.311" in t3
    assert "+Observ. Recon. & Gen. Comp. 22.65/.699/.129, 22.90/.318/.267" in t3
    assert "full-frame supervision 22.46/.687/.138" in t3 and "21.36/.368/.291" in t3
    t4 = mr["table4_occlusion"]
    assert "DGGT 20.58/.656/.215/.109" in t4 and "18.86/.596/.260/.167" in t4 and "17.02/.555/.323/.225" in t4
    assert "AGT 23.25/.708/.138/.095 (+2.67)" in t4 and "+4.93" in t4 and "1.30dB" in t4
    t5 = mr["table5_closed_loop"]
    assert "AlpaSim closed-loop 150 scenes" in t5 and "single front camera 1280x720" in t5 and "reference world NuRec" in t5
    assert "DGGT 5.2/10.4/10.0, .30/.14/.92" in t5 and "AGT 2.1/5.7/2.4, .90/.34/.99" in t5
    assert "VaVAM 31.0/32.6/57.3 vs 28.6/29.8/58.4" in t5 and "Curious-VLA 18.0/22.4/77.4 vs 16.8/36.9/71.7" in t5
    t10 = mr["table10_inpaint"]
    assert "LaMa+DGGT 20.98/.659/.210" in t10 and "FLUX.1 Fill+DGGT 19.74/.623/.239" in t10
    assert "AGT 22.46/.681/.172, 22.90/.318/.267, .114/4.83" in t10
    assert "night scenes" in mr["limits"].lower() and "dynamic objects" in mr["limits"].lower()
    assert "CC BY-NC 4.0" in mr["limits"] and "CARLA0.9.16/Bench2Drive0.0.4" in mr["limits"]
    assert "OccluderKeyMask sets -inf keys" in d["method"]["pipeline"]
    assert "FLUX.1 Fill dev" in d["method"]["pipeline"] and "rank-64 LoRA" in d["method"]["pipeline"]
    assert "1,030 used" in d["method"]["verification_note"] and "1,178 layers" in d["method"]["verification_note"]

    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False and comp["b2d_eval"] is False
    assert comp["carla_eval"] is False and comp["work_zone"] is False and comp["code_available"] is True
    assert comp["weights_downloaded"] is False and comp["s5_relevant"] is False and comp["s7_candidate"] is False
    assert "single-front-camera" in comp["blockers"][0] and "AlpaSim" in comp["blockers"][0]
    assert "CC BY-NC 4.0" in comp["blockers"][1] and "cotracker" in comp["blockers"][1]
    assert "fixed-rig6V/5 radar/LiDAR" in comp["blockers"][2]
    assert "watchlist" in comp["s7_role"] and "does not change" in comp["s7_role"].lower()
    assert "watchlist only" in comp["s5_relation"].lower()
    assert "未实测" in d["notes"][-1] and "未实测" in audit["notes"]

    root_files = sorted(p.name for p in REPO.iterdir() if p.is_file())
    assert root_files == ["ABSTRACT.md", "FACTS.json", "SOURCE.md", "commits.txt", "cpu_check_output.txt", "repo_audit.json"], root_files
    code = REPO / "code"
    files = sorted(p for p in code.rglob("*") if p.is_file())
    py = sorted(p for p in files if p.suffix == ".py")
    assert len(files) == 189, len(files)
    assert len(py) == 131, len(py)
    assert sum(p.stat().st_size for p in files) == 998734
    assert sum(len(p.read_text(encoding="utf-8-sig", errors="ignore").splitlines()) for p in py) == 19125
    ext = collections.Counter(p.suffix.lower() for p in files)
    assert ext[".py"] == 131 and ext[".cpp"] == 11 and ext[".h"] == 11 and ext[".cu"] == 10
    assert ext[".json"] == 8 and ext[".md"] == 4 and ext[".txt"] == 4 and ext[".yaml"] == 3 and ext[""] == 6 and ext[".patch"] == 1
    forbidden = {".pt", ".pth", ".ckpt", ".safetensors", ".npy", ".npz", ".pdf", ".png", ".jpg", ".jpeg", ".gif", ".mp4", ".webp", ".whl", ".pyc"}
    for p in files:
        assert p.suffix.lower() not in forbidden, p
        assert "__pycache__" not in str(p) and ".pytest_cache" not in str(p), p
    assert not (code / "assets").exists()
    for p in py:
        ast.parse(p.read_text(encoding="utf-8-sig"))
    jss = sorted(p for p in files if p.suffix.lower() == ".json")
    assert len(jss) == 8
    for p in jss:
        json.loads(p.read_text())
    ymls = sorted(p for p in files if p.suffix.lower() in {".yaml", ".yml"})
    assert len(ymls) == 3
    for p in ymls:
        yaml.safe_load(p.read_text())

    readme = (code / "README.md").read_text()
    assert "# AGT: Amodal 4D Reconstruction from Obstructed Driving Videos" in readme
    assert "MRBSTUDIO/AGT" in readme and "MRBSTUDIO/AmodalDrive" in readme
    assert "agt_reconstruction.safetensors" in readme and "4.9 GB" in readme
    assert "agt_completion_lora.safetensors" in readme and "0.7 GB" in readme
    assert "torch==2.4.1 torchvision==0.19.1" in readme and "cu121" in readme
    assert "gsplat==1.5.3" in readme and "pointops2" in readme
    assert "torch==2.9.1" in readme and "cu128" in readme
    assert "Qwen/Qwen3.5-35B-A3B" in readme and "SAM 3" in readme and "FLUX.1-Fill" in readme
    assert "518x294" in readme and "Code**: Apache License 2.0" in readme and "Weights and dataset**: CC BY-NC 4.0" in readme
    lic_txt = (code / "LICENSE").read_text()
    assert "Apache License" in lic_txt and "Version 2.0" in lic_txt
    notice = (code / "NOTICE").read_text()
    assert "Copyright 2026 The AGT Authors" in notice
    assert "DGGT" in notice and "Apache License, Version 2.0" in notice and "third_party/dggt/" in notice
    assert "Attribution-NonCommercial 4.0" in (code / "third_party/dggt/third_party/cotracker/LICENSE.md").read_text()
    assert "MIT License" in (code / "third_party/dggt/third_party/pointops2/LICENSE.md").read_text()
    assert "Apache License" in (code / "third_party/dggt/third_party/TAPIP3D/LICENSE").read_text()
    assert "Xiaomi Corporation and Tsinghua University" in (code / "third_party/dggt/LICENSE").read_text()
    assert "VGGT-1B" in (code / "third_party/dggt/NOTICE").read_text()

    model_cfg = json.loads((code / "configs/model.json").read_text())
    assert model_cfg["img_size"] == 518 and model_cfg["patch_size"] == 14 and model_cfg["embed_dim"] == 1024
    assert model_cfg["removed_heads"] == ["point_head", "semantic_head"]
    assert model_cfg["visibility_gating"] is True and model_cfg["visibility_depth_tolerance"] == 0.05 and model_cfg["scale_cap"] == 0.3
    assert model_cfg["checkpoint"] == "checkpoints/agt_reconstruction.safetensors"
    comp_cfg = json.loads((code / "configs/completion.json").read_text())
    assert comp_cfg["base_model"] == "black-forest-labs/FLUX.1-Fill-dev"
    assert comp_cfg["base_revision"] == "358293da0354175698b67ec8299acf928313a78a"
    assert comp_cfg["dtype"] == "bfloat16" and comp_cfg["sampling"]["steps"] == 50 and comp_cfg["sampling"]["guidance_scale"] == 30.0
    assert comp_cfg["sampling"]["max_sequence_length"] == 512 and comp_cfg["sampling"]["seed"] == 0
    ref_cfg = json.loads((code / "configs/refinement.json").read_text())["optimizer"]
    assert ref_cfg["name"] == "Adam" and ref_cfg["eps"] == 1e-15 and ref_cfg["steps"] == 300
    assert ref_cfg["lr_opacity"] == 0.05 and ref_cfg["lr_color"] == 0.007 and ref_cfg["opacity_init"] == 0.1 and ref_cfg["w_lpips"] == 0.2
    ev_test = json.loads((code / "configs/eval/test_waymo.json").read_text())
    ev_val = json.loads((code / "configs/eval/val_waymo.json").read_text())
    assert ev_test["split"] == "test" and ev_test["protocol"] == "full"
    assert ev_val["split"] == "val" and ev_val["protocol"] == "partial"
    for ev in (ev_test, ev_val):
        assert ev["source"] == "waymo" and ev["map_version"] == "v2" and ev["visibility"] == "gt_visibility_v2"
        assert ev["boundary_width"] == 3 and ev["min_pixels"] == 49 and ev["depth_alpha_eps"] == 0.001 and ev["device"] == "cuda"
    mask_cfg = yaml.safe_load((code / "configs/masks/occluder_v1.yaml").read_text())
    assert mask_cfg["sam3"]["confidence_threshold"] == 0.1
    assert mask_cfg["verify"]["model"] == "Qwen/Qwen3.5-35B-A3B" and mask_cfg["verify"]["maximum_retries"] == 2
    assert mask_cfg["vote"]["min_votes"] == 3 and len(mask_cfg["sam3"]["vocabulary"]) == 25
    schema = json.loads((code / "configs/masks/verify_schema.json").read_text())
    assert schema["properties"]["schema_version"]["const"] == "candidate_verify_v1"
    assert schema["properties"]["verdicts"]["items"]["properties"]["opaque_hard"]["enum"] == ["yes", "no", "uncertain"]

    vis = (code / "agt/model/visibility.py").read_text()
    assert "H, W = 294, 518" in vis and "Z_TOL, A_TOL = 0.05, 0.1" in vis
    assert "def visibility(" in vis and "def visibility_camera(" in vis and "need 1-8 distinct sources" in vis
    mask_att = (code / "agt/model/mask_attention.py").read_text()
    assert "class OccluderKeyMask" in mask_att and "patch_start_idx == 5" in mask_att
    assert "float('-inf')" in mask_att and "def install(" in mask_att and "def mask_context(" in mask_att
    build = (code / "agt/model/build.py").read_text()
    assert "from safetensors.torch import load_file" in build and "load_state_dict(state, strict=True)" in build
    assert "model.cuda().eval().requires_grad_(False)" in build and "install(model)" in build
    gating = (code / "agt/model/gating.py").read_text()
    assert "def mask_for_images(" in gating and "def gate_predictions(" in gating and "def cap_scales(" in gating
    proto_txt = (code / "agt/data/protocol.py").read_text()
    assert "GRID_518x294" in proto_txt and "window_s: float = 2.0" in proto_txt and "sample_hz: float = 10.0" in proto_txt
    assert "context_s: tuple = (0.0, 0.5, 1.0, 1.5)" in proto_txt
    scorer = (code / "agt/eval/scorer.py").read_text()
    assert "DEFAULTS = dict(protocol='partial'" in scorer and "scoring_mask='ground_truth'" in scorer
    assert "visibility='gt_visibility_v2'" in scorer and "boundary_width=3" in scorer and "min_pixels=49" in scorer
    summary = (code / "agt/eval/summary.py").read_text()
    for m in ("full_psnr", "full_ssim", "full_lpips", "observed_psnr", "unobserved_psnr", "unobserved_dists", "depth_absrel", "depth_rmse"):
        assert m in summary, m
    qwen = (code / "agt/masks/verifiers/qwen.py").read_text()
    assert 'DEFAULT_MODEL = "Qwen/Qwen3.5-35B-A3B"' in qwen and "class QwenVerifier" in qwen and "validate_verdicts(answer" in qwen
    proposals = (code / "agt/masks/proposals.py").read_text()
    assert 'ROLES = {"dashboard", "hood", "pillar", "object"}' in proposals and "def filter_proposals(" in proposals
    verify = (code / "agt/masks/verify.py").read_text()
    assert "Draft202012Validator" in verify and "def validate_verdicts(" in verify
    waymo = (code / "agt/dataset/waymo.py").read_text()
    assert 'SOURCE_ID = "waymo"' in waymo and "NATIVE_SIZE = (1920, 1280)" in waymo
    assert "CROP_TOP, CROP_BOTTOM = 100, 100" in waymo and "NOMINAL_FPS = 10" in waymo and "AXES_WAYMO_FROM_OPENCV" in waymo
    infer = (code / "inference.py").read_text()
    for token in ("agt.recon.reconstruct", "agt.completion.flux_fill", "agt.refine.capture", "agt.refine.refine"):
        assert token in infer, token
    assert "--reconstruction-only" in infer and "--completion-python" in infer and "write_pngs(final, out / 'frames')" in infer
    assert "numpy==1.26.4" in (code / "requirements.txt").read_text()
    assert "transformers==5.2.0" in (code / "requirements-completion.txt").read_text()
    assert "vllm==0.34.0" in (code / "requirements-masks.txt").read_text()
    assert "av==18.1.0" in (code / "requirements-rebuild.txt").read_text()

    # Pure-Python/AST-safe imports (no torch): protocol + proposal filter smoke.
    sys.path.insert(0, str(code))
    from agt.data.protocol import ClipProtocol, GRID_518x294
    from agt.masks.proposals import filter_proposals
    import numpy as np

    full = ClipProtocol.load("full"); part = ClipProtocol.load("partial")
    assert full.n_samples() == 20 and full.window_s == 2.0 and full.sample_hz == 10.0
    assert full.context_us() == (0, 500000, 1000000, 1500000)
    assert full.frame_set_positions("interp") == list(range(1, 5)) + list(range(6, 10)) + list(range(11, 15))
    assert len(full.frame_set_positions("interp")) == 12
    assert full.roles().count("context") == 4 and full.roles().count("interp") == 12
    assert GRID_518x294["width"] == 518 and GRID_518x294["height"] == 294 and GRID_518x294["mask_threshold"] == 0.5
    assert full.protocol_id != part.protocol_id and len(full.protocol_id) == 64
    masks = np.zeros((2, 16, 16), dtype=bool)
    masks[0, 0:10, 0:10] = True
    masks[1, 0:9, 0:9] = True
    cands = [{"index": 0, "phrase": "a", "role": "object", "score": 0.8},
             {"index": 1, "phrase": "b", "role": "object", "score": 0.9}]
    settings = {"min_score_by_role": None, "max_candidates_by_role": {"dashboard": 1, "hood": 1, "pillar": 1, "object": 2},
                "panel_bottom_reach_fraction": None, "hood_min_width_fraction": None}
    decisions, summary_json = filter_proposals(masks, cands, settings)
    assert summary_json["kept"] == 2 and summary_json["raw_candidates"] == 2
    assert len(decisions) == 2 and all(d["kept"] for d in decisions)

    assert "未实测" in d["notes"][-1] and cpu_out.startswith("OK:")

    print("OK: AGT paper/HTML/curated GitHub code contract check (CPU only).")
    print("  arXiv 2612.12136v1 (2026-12-07, cs.CV, comments Project page, no journal ref, HTML 11 numbered tables/15 figures, PDF not downloaded, paper arXiv nonexclusive-distrib 1.0; 8 authors Bodong Bi/Nuo Chen/Hongyu Xu/Xiaoqiang Kong/Baoru Huang/Anh Nguyen/Yang Zhou/Zhiwen Fan; University of Michigan/Texas A&M/General Motors/University of Liverpool)")
    print("  repo phai-lab/AGT main commit 59fd994ed80d0ba5da33a77216e207e6cf414fa2 (2026-12-09T04:48:51Z; created 2026-11-30; API size 833KB; 3 stars/0 forks; root LICENSE Apache-2.0; NOTICE 575B; 5 commits; tree 245 entries/191 blobs/1,547,816B raw; curated snapshot 6 root files + code/ 189 files/998,734B (131 Python/19,125 lines; 11 C++/11 h/10 cu; 8 JSON/4 MD/4 TXT/3 YAML/6 no-ext/1 patch) excluding 2 webp assets/549,082B; vendored cotracker CC BY-NC 4.0, DGGT/TAPIP3D Apache-2.0, pointops2 MIT; weights/dataset CC BY-NC 4.0 not downloaded)")
    print("  method: AmodalDrive (9,768 MM-AU videos -> 4,121 input -> 1,178 layers QC -> 1,030 used: 855/25/150 train/val/test; 1,303 Waymo test clips + 1,206 nuScenes/1,083 Argoverse2 zero-shot clips) + feed-forward DGGT/VGGT amodal 4DGS: occluder tokens masked in global attention (-inf key masks) + clean-input distillation; observability propagation (Z_TOL .05/A_TOL .1, 1-8 source frames); observed appearance only; FLUX.1 Fill dev + rank64 LoRA (8,781 pairs/2,500 steps) + 300-step Gaussian refinement; 518x294, 2s@10Hz protocol context 0/.5/1/1.5s (4 input+12 heldout); AlpaSim 150-scene/5-policy/NuRec closed-loop validation")
    print("  results (paper/README, 未实测): Table 1 AGT full PSNR22.46/SSIM.681/LPIPS.172 vs DGGT18.52/.594/.275 (+3.94dB); observed22.65/.699/.129; unobserved22.90/.318/.267/DISTS.267 vs DGGT13.63/.621/.359; depth AbsRel.114/D-RMSE4.83 vs .177/5.63; w/o completion21.87/.679/.182, unobs19.52/.400/.288. Table 2 zero-shot nuScenes19.94/Argoverse2 20.40 vs DGGT17.30/16.72. Table 4 occlusion <=10/10-20/>20 AGT PSNR23.25/22.52/21.95 vs DGGT20.58/18.86/17.02 (+2.67/+3.66/+4.93dB). Table 5 AlpaSim AGT deviation collision/off-road/progress 2.1/5.7/2.4 corr .90/.34/.99 vs DGGT 5.2/10.4/10.0 corr .30/.14/.92. Table 10 AGT22.46 vs LaMa+DGGT20.98/FLUX+DGGT19.74")
    print("  CPU checks: 131 Python AST pass, 8 JSON parse pass, 3 YAML safe_load pass; pure-Python ClipProtocol full/partial roles/20 samples/12 interp/518x294 + filter_proposals smoke pass; static README/configs/model/completion/refinement/eval/mask schema/proposals/verify/qwen verifier/visibility/mask_attention/build/gating/scorer/metrics/inference/NOTICE/license checks; torch/vllm/gsplat/pointops2/FLUX/SAM3/Qwen3.5/weights/dataset unavailable so model/inference/scoring not run; no GPU/CUDA/CARLA; no __pycache__/.pyc")
    print("  caveats: night scenes and dynamic-object tracking under occluders remain limitations; close partly hidden safety-critical participants need reliable motion recovery (future work); real MM-AU/BDD100K videos qualitative only; trained only Waymo; heavy external FLUX/SegFormer/VGGT/TAPIP3D/SAM3/Qwen3.5-35B-A3B and 4.9GB+0.7GB weights/data NC; code Apache-2.0 vs weights/data & vendored cotracker CC BY-NC 4.0; no local torch/CUDA/GPU; no CARLA0.9.16/B2D0.0.4/fixed-rig6V/S5 runtime/LEAD; S7/S5 obstructed-dashcam amodal 4D reconstruction/data-curation/simulation-asset watchlist; not deployable policy/teacher; does not change AlignDrive->SparseDriveV2->HiP-AD order, SafeDriveVLA fallback, or S5 LEAD/CaRL teacher route; 未实测")


if __name__ == "__main__":
    main()
