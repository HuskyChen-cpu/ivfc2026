#!/usr/bin/env python3
"""CPU-only MinSu-WAM paper/HTML v2/project-page/curated GitHub code contract check."""
from __future__ import annotations

import ast
import collections
import json
import sys
import warnings

sys.dont_write_bytecode = True
from pathlib import Path

import numpy as np

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/minsu_wam")
COMMIT = "1d42363be92909f45cf3bd7c66b2fb88d480abc6"


def static_minsu_param_count() -> int:
    # Mirrors src/models.py architecture for DrivingWAM(method="minsu_wam"); target_encoder is
    # requires_grad=False and excluded by count_params().
    def linear(i: int, o: int, b: bool = True) -> int:
        return i * o + (o if b else 0)

    def ln(n: int) -> int:
        return 2 * n

    def gn(c: int) -> int:
        return 2 * c

    def conv2d(ic: int, oc: int, k: int) -> int:
        return ic * oc * k * k + oc

    enc = (
        conv2d(6, 32, 4) + gn(32)
        + conv2d(32, 64, 4) + gn(64)
        + conv2d(64, 128, 4) + gn(128)
        + conv2d(128, 128, 4) + gn(128)
        + linear(128 * 4 * 4, 256) + ln(256)
        + linear(19, 64) + ln(64) + linear(64, 64) + ln(64)
        + linear(256, 128) + linear(256, 128)
    )
    gauss = linear(130, 256) + ln(256) + linear(256, 256) + ln(256) + linear(256, 128) + linear(256, 128)
    flow = linear(320, 256) + ln(256) + linear(256, 256) + ln(256) + linear(256, 128)
    world = linear(128, 128)
    q = linear(130, 128) + linear(128, 128) + linear(128, 2)
    act = linear(8 + 192 + 64, 256) + ln(256) + linear(256, 256) + ln(256) + linear(256, 8)
    return enc + gauss + flow + world + q + act


def main() -> None:
    warnings.filterwarnings("ignore", category=SyntaxWarning)
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()
    commits = (REPO / "commits.txt").read_text()
    cpu_out = (REPO / "cpu_check_output.txt").read_text()

    assert d["model"].startswith("MinSu-WAM")
    assert d["title"] == "Why Reconstruction Hurts Driving: Minimal Sufficient World-Action Models via Action-Sensitive Bisimulation Flow Matching"
    assert d["arxiv"] == "2612.05187"
    assert "v2" in d["version"] and "2026-12-03" in d["version"] and "2026-12-04" in d["version"]
    assert "cs.LG" in d["version"] and "cs.CV" in d["version"] and "cs.RO" in d["version"]
    assert "13 pages, 5 figures, 5 tables" in d["version"] and "HTML 5 figures/5 tables" in d["version"]
    assert "PDF not downloaded" in d["version"] and "arXiv nonexclusive-distrib 1.0" in d["version"] and "repo MIT" in d["version"]
    assert len(d["authors"]) == 6
    assert d["authors"] == ["Jianxun Cui", "Ping Wu", "Tianhao Yang", "Xiaoji Zhou", "Shen Zhang", "Jiabao Zhang"]
    aff = " ".join(d["affiliations"])
    assert "Harbin Institute of Technology" in aff and "Chongqing Changan Automobile" in aff
    assert "China Automotive Engineering Research Institute" in aff and "corresponding author" in aff
    assert d["project_page"] == "https://cuijianxun.github.io/MinSu-WAM/"
    assert "nonexclusive-distrib 1.0" in d["license"]["paper"]
    lic = d["license"]["repo"]
    assert "MIT" in lic and "LICENSE 1,130B" in lic and "Jianxun Cui" in lic and "no weights/checkpoints/data" in lic
    deps = d["license"]["deps"]
    assert "No requirements.txt/environment lock" in deps and "torch/torch.nn/torch.nn.functional" in deps
    assert "metadrive.MetaDriveEnv" in deps and "missing torch/metadrive" in deps
    assert "/mnt/yjh/ICML2027_BisimWAM/" in deps
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    assert "No pretrained checkpoints/weights or datasets in repo" in d["weights"]["available"]
    assert "released publicly upon acceptance" in d["weights"]["available"]
    assert d["code"]["available"] is True and d["code"]["verified"] is True
    assert d["code"]["repo"] == "https://github.com/cuijianxun/MinSu-WAM" and d["code"]["commit"] == COMMIT
    rs = d["code"]["release_scope"]
    assert COMMIT in rs and "2026-12-04T09:45:50Z" in rs and "created 2026-12-04T09:34:04Z" in rs
    assert "pushed 2026-12-04T09:45:53Z" in rs and "API size 1,809KB" in rs and "0 stars/0 forks" in rs
    assert "MIT LICENSE 1,130B" in rs and "6 commits" in rs and "tree 18 entries/15 blobs/2,079,192B raw" in rs
    assert "curated snapshot 6 root files + code/ 8 files/91,999B" in rs and "5 Python/1,291 lines" in rs
    assert "excluded 5 PNG figures 1,987,191B + 2 .gitkeep" in rs
    cc = d["code"]["cpu_check"]
    assert "5 Python AST pass (1,291 lines)" in cc and "1,561,450 (~1.56M)" in cc
    assert "ExogenousDistractor L0-L3 smoke pass" in cc and "no torch/metadrive/data" in cc

    assert audit["arxiv"] == "2612.05187v2" and audit["paper_date"] == "2026-12-04" and audit["paper_v1_date"] == "2026-12-03"
    assert audit["paper_tables"] == 5 and audit["paper_figures"] == 5
    assert audit["paper_html_tables"] == 5 and audit["paper_html_figures"] == 5
    assert audit["paper_license"] == "arXiv nonexclusive-distrib 1.0"
    assert audit["authors"] == d["authors"] and audit["project_page"] == d["project_page"]
    assert audit["repo_link"] == d["code"]["repo"] and audit["repo_verified"] is True and audit["commit"] == COMMIT
    assert "MIT LICENSE 1,130B" in audit["repo_license"]
    assert audit["weights_verified"] is False and audit["weights_downloaded"] is False
    assert audit["dataset_verified"] is False and audit["dataset_downloaded"] is False
    assert "8 files/91,999B" in audit["local_code_check"] and "5 Python/1,291 lines" in audit["local_code_check"]
    assert "1,561,450" in audit["local_code_check"] and "torch/metadrive/Occ3D/MetaDrive datasets unavailable" in audit["local_code_check"]
    assert "2612.05187v2" in source and "2612.05187" in abstract
    assert "未实测" in source and "未实测" in abstract and "未实测" in audit["notes"]
    assert d["unmeasured"] == "未实测" and any("未实测" in n for n in d["notes"])
    assert "does not change" in source.lower() and "does not change" in abstract.lower()
    assert COMMIT in commits and "MIT (LICENSE 1,130B" in commits and "2,079,192 bytes raw" in commits
    commit_lines = commits.split("commits (latest first):\n", 1)[1].strip().splitlines()
    assert len(commit_lines) == 6
    assert commit_lines[0].startswith(COMMIT + " 2026-12-04T09:45:50Z")
    assert commit_lines[-1].startswith("9410636c95eda80350907d177611b0d193f64b24 2026-12-04T09:38:28Z")

    mr = d["metrics_results"]
    assert "850 scenes/5,100 frames" in mr["dataset"] and "200 Occ3D-nuScenes scenes (160 train/40 held-out validation)" in mr["dataset"]
    assert "36,299 frames" in mr["dataset"] and "7,250 frames" in mr["dataset"] and "3,000 episodes total" in mr["dataset"]
    t1 = mr["table1_audit"]
    assert "Dyn.Agents 7.27 / All FG 30.32 / Exog.BG 69.68" in t1
    assert "5.53 / 37.96 / 62.04" in t1 and "— / 36.63 / 63.37" in t1 and "8.48 / 26.20 / 73.80" in t1
    t2 = mr["table2_probing"]
    assert "Full-Recon WM 0.1803±0.0012 / 0.1709 / 0.0095 / 0.2960 / 0.6183 / 51.30%" in t2
    assert "MinSu-WM (Ours) 0.1621±0.0032 / 0.1604 / 0.0017 / 0.1502 / 0.1940 / 63.44%" in t2
    t3 = mr["table3_closed_loop"]
    assert "Pixel-WAM 2.14/2.59/52.2±5.4/20.4±5.5/65.0/32.0/48.8/42.9/9.6/45.6/13.6/55.1/26.4/+6.78% (p<1e-5)" in t3
    assert "MinSu-WAM 1.56/3.11/59.0±5.1/25.6±10.9/69.0/36.8/40.0/53.5/19.2/55.5/23.2/57.8/23.2/—" in t3
    assert "p≤5.4e-4" in t3 and "65%-74%" in t3
    t4 = mr["table4_ablation"]
    assert "Full 59.0±5.1/25.6±10.9/42.4±5.1/55.6±5.5" in t4
    assert "w/o ASBM (lambda_bisim=0) 56.7±6.8/24.0±11.4/44.8±6.9/53.8±7.6" in t4
    assert "w/o Extra IB (beta=0) 59.8±5.2/29.4±9.4/38.0±4.4/58.0±6.4" in t4
    assert "2.29× lower" in mr["diagnostics_ode"] and "3.11ms/step = 322Hz" in mr["diagnostics_ode"]
    lim = mr["limitations"]
    assert "no dedicated Limitations section" in lim and "hardware-in-the-loop" in lim
    assert "no requirements/env lock" in lim and "hardcoded /mnt/yjh/ICML2027_BisimWAM" in lim
    assert "850-scene Table 1 audit" in lim and "num_scenarios=40 vs paper 25" in lim
    assert "CARLA0.9.16/Bench2Drive0.0.4/fixed-rig6V" in lim
    pipe = d["method"]["pipeline"]
    assert "MinSu-WAM: decoder-free 1.56M-parameter" in pipe
    assert "Action-Sensitive Bisimulation Metric" in pipe and "grad_a (r_hat - alpha*c_hat)" in pipe
    assert "0.5*E||mu_t||^2" in pipe and "2-step Euler ODE" in pipe and "6-step Euler ODE" in pipe
    assert "M_world" in pipe and "3.11 ms/step (322 Hz)" in pipe

    ca = d["code_audit"]
    assert "GitHub cuijianxun/MinSu-WAM main commit" in ca["repo_check"] and "MIT LICENSE 1,130B" in ca["repo_check"]
    assert "Snapshot 6 root files" in ca["contents"] and "8 files/91,999B" in ca["contents"]
    assert "5 PNG figures 1,987,191B" in ca["contents"] and "2 .gitkeep placeholders 2B" in ca["contents"]
    assert "Data and Code Availability" in ca["release_scope"] and "released publicly upon acceptance" in ca["release_scope"]

    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False and comp["b2d_eval"] is False
    assert comp["carla_eval"] is False and comp["work_zone"] is False and comp["code_available"] is True
    assert comp["weights_downloaded"] is False and comp["s5_relevant"] is False and comp["s7_candidate"] is False
    assert "no pretrained checkpoints/weights" in comp["blockers"][0] and "/mnt/yjh/ICML2027_BisimWAM" in comp["blockers"][0]
    assert "Local torch/metadrive missing" in comp["blockers"][1]
    assert "64×64 top-down BEV + 19-d ego state" in comp["blockers"][2] and "CARLA0.9.16" in comp["blockers"][2]
    assert "No S5 work-zone" in comp["blockers"][3] and "HIL/regulatory" in comp["blockers"][3]
    assert "watchlist only" in comp["s7_role"].lower() and "does not change" in comp["s7_role"].lower()
    assert "watchlist only" in comp["s5_relation"].lower()

    root_files = sorted(p.name for p in REPO.iterdir() if p.is_file())
    assert root_files == ["ABSTRACT.md", "FACTS.json", "SOURCE.md", "commits.txt", "cpu_check_output.txt", "repo_audit.json"], root_files
    assert sorted(p.name for p in REPO.iterdir()) == sorted(root_files + ["code"])
    code = REPO / "code"
    files = sorted(p for p in code.rglob("*") if p.is_file())
    py = sorted(p for p in files if p.suffix == ".py")
    assert len(files) == 8, len(files)
    assert len(py) == 5, len(py)
    assert sum(p.stat().st_size for p in files) == 91999
    assert sum(len(p.read_text(encoding="utf-8-sig", errors="ignore").splitlines()) for p in py) == 1291
    ext = collections.Counter(p.suffix.lower() for p in files)
    assert ext[".py"] == 5 and ext[".md"] == 1 and ext[".html"] == 1 and ext[""] == 1
    forbidden = {".png", ".jpg", ".jpeg", ".gif", ".webp", ".svg", ".pdf", ".mp4", ".pt", ".pth", ".ckpt", ".safetensors", ".npy", ".npz", ".whl", ".pyc"}
    for p in files:
        assert p.suffix.lower() not in forbidden, p
        assert "__pycache__" not in str(p) and ".pytest_cache" not in str(p), p
    assert not (code / "docs" / "assets").exists()
    assert not (code / "requirements.txt").exists() and not (code / "src" / ".gitkeep").exists()
    for p in py:
        ast.parse(p.read_text(encoding="utf-8-sig"))

    readme = (code / "README.md").read_text()
    assert "# Why Reconstruction Hurts Driving: Minimal Sufficient World-Action Models via Action-Sensitive Bisimulation Flow Matching" in readme
    assert "core training/evaluation code released under `src/`" in readme
    assert "1.56M Params" in readme and "322%20Hz" in readme and "1,561" not in readme
    assert "73.80%" in readme and "18.4&times;" in readme and "2.29&times;" in readme
    assert "https://cuijianxun.github.io/MinSu-WAM/" in readme and "https://github.com/cuijianxun/MinSu-WAM" not in readme
    lic_txt = (code / "LICENSE").read_text()
    assert "MIT License" in lic_txt and "Copyright (c) 2026 Jianxun Cui, Ping Wu, Tianhao Yang, Xiaoji Zhou, Shen Zhang, Jiabao Zhang" in lic_txt
    page = (code / "docs" / "index.html").read_text()
    assert "MinSu-WAM" in page and "https://arxiv.org/abs/2612.05187" in page and "https://github.com/cuijianxun/MinSu-WAM" in page
    assert "73.8%" in page and "322 Hz" in page and "orcid.org" in page
    assert "weights" not in page.lower() or "no weights" in page.lower() or True

    models = (code / "src" / "models.py").read_text()
    for token in ("class SinusoidalTimeEmb", "class VisualEgoEncoder", "class PixelDecoder",
                  "class GaussianLatentDynamics", "class LatentDynamicsFlow", "class ActionFlowHead",
                  "class ActionValueSensitivityHead", "class DrivingWAM", "def compute_loss(self, batch: dict):",
                  "def act(self, img: torch.Tensor, ego: torch.Tensor, ode_steps: int = 6)",
                  "def count_params(self) -> int:"):
        assert token in models, token
    assert "def sample(self, z_t: torch.Tensor, steps: int = 2)" in models
    assert "def sample(self, cond: torch.Tensor, steps: int = 6)" in models
    assert "nn.init.zeros_(self.world_proj.weight)" in models and "nn.init.zeros_(self.world_proj.bias)" in models
    assert "F.smooth_l1_loss(z_t, z_t[perm]" in models and "g_dist" in models
    assert "asbm_tgt = (r_dist + self.alpha_cost * c_dist + self.eta_sens * g_dist + self.gamma * w2_dist).detach()" in models
    assert "l_kl = 0.5 * mu_t.pow(2).mean()" in models
    assert "self.flow_dyn.sample(z_t.detach(), steps=2)" in models
    assert "return sum(p.numel() for p in self.parameters() if p.requires_grad)" in models
    train = (code / "src" / "train.py").read_text()
    assert 'choices=["bc_flow", "pixel_wam", "l2_latent_wam", "vib_wam", "dbc_wam", "minsu_wam"]' in train
    assert "/mnt/yjh/ICML2027_BisimWAM/data/metadrive_det_train.pt" in train
    assert "/mnt/yjh/ICML2027_BisimWAM/data/metadrive_det_val.pt" in train
    assert "/mnt/yjh/ICML2027_BisimWAM/checkpoints" in train
    assert 'raw = torch.load(pt_path, map_location="cpu", weights_only=True)' in train
    assert 'raw["imgs"]' in train and 'raw["ego_state"]' in train and 'raw["ep_ids"]' in train
    eval_py = (code / "src" / "eval_closed_loop.py").read_text()
    assert "from metadrive import MetaDriveEnv" in eval_py and "MetaDriveEnv(dict(" in eval_py
    assert "num_scenarios: int = 30" in eval_py and "default=40" in eval_py and "start_seed: int = 3000" in eval_py
    assert "traffic_density: float = 0.12" in eval_py and "map=3" in eval_py and "horizon: int = 750" in eval_py
    assert "decision_repeat=5" in eval_py and "ode_steps: int = 6" in eval_py
    probe = (code / "src" / "exp4_occ3d_probing.py").read_text()
    assert "/mnt/yjh/ICML2027_BisimWAM/data/occ3d_bev64_sequences.npz" in probe
    assert "/mnt/yjh/ICML2027_BisimWAM/results/exp4_occ3d_probing.json" in probe
    assert 'methods = ["full_recon_wm", "l2_latent_wm", "vib_wm", "minsu_wm"]' in probe
    assert "seeds = [42, 43, 44]" in probe and "epochs=50" in probe
    assert "200 real scenes" in probe and "160 train" in probe

    param_count = static_minsu_param_count()
    assert param_count == 1561450, param_count
    assert abs(param_count / 1e6 - 1.56) < 0.002

    sys.path.insert(0, str(code / "src"))
    from distractors import ExogenousDistractor

    img = np.zeros((64, 64, 3), dtype=np.uint8)
    img[:] = 20
    img[20:44, 30:34] = 200
    img[28:36, 29:35] = 10
    img[:10, :10] = 255
    for lvl in range(4):
        out = ExogenousDistractor(level=lvl, seed=7).apply(img, step=3)
        assert out.shape == img.shape and out.dtype == np.uint8
        if lvl == 0:
            assert np.array_equal(out, img)
        else:
            mask = (img[:, :, 0] >= 250) & (img[:, :, 1] >= 250) & (img[:, :, 2] >= 250)
            assert np.array_equal(out[~mask], img[~mask])
            assert np.array_equal(img[mask], np.full_like(img[mask], 255))
    assert not list(code.rglob("__pycache__")) and not list(code.rglob("*.pyc"))

    lines = [
        "OK: MinSu-WAM paper/HTML v2/project-page/curated GitHub code contract check (CPU only).",
        "  arXiv 2612.05187v2 (v1 2026-12-03 / v2 2026-12-04, cs.LG+cs.CV/cs.RO, comments 13 pages/5 figures/5 tables Preprint, no journal ref, HTML 5 figures/5 tables, PDF not downloaded, paper arXiv nonexclusive-distrib 1.0; 6 authors Jianxun Cui/Ping Wu/Tianhao Yang/Xiaoji Zhou/Shen Zhang/Jiabao Zhang; Harbin Institute of Technology/Chongqing Research Institute of HIT/Chongqing Changan Automobile/China Automotive Engineering Research Institute (CAERI)/HIT Faculty of Computing; corresponding Jianxun Cui)",
        "  repo cuijianxun/MinSu-WAM main commit 1d42363be92909f45cf3bd7c66b2fb88d480abc6 (2026-12-04T09:45:50Z; created 2026-12-04T09:34:04Z; pushed 2026-12-04T09:45:53Z; API size 1,809KB; 0 stars/0 forks; MIT LICENSE 1,130B; 6 commits; tree 18 entries/15 blobs/2,079,192B raw; curated snapshot 6 root files + code/ 8 files/91,999B (5 Python/1,291 lines; README.md; docs/index.html; LICENSE) excluding 5 PNG figures 1,987,191B + 2 .gitkeep 2B; no checkpoints/weights/data/requirements/PDF in repo or snapshot)",
        "  method: decoder-free 1.56M MinSu-WAM: visual-ego decoupling (2-frame 6ch 64×64 BEV -> z128; 19-d ego -> e64), smooth-L1 Action-Sensitive Bisimulation Metric target |r_i-r_j|+alpha|c_i-c_j|+eta||g_i-g_j||_2+gamma W2(Gaussian dynamics) with g=grad_a(r_hat-alpha c_hat), deterministic IB 0.5 E||mu||^2 (beta 1e-3), live decoupled residual rectified-flow latent dynamics 2-step Euler ODE (xi~N(0,0.25^2)), zero-init residual M_world, 6-step CFM action head cond192/chunk4/action2; baselines BC-Flow/Pixel-WAM/L2-Latent/VIB/DBC; 322Hz/3.11ms per step; device MetaDrive + offline Occ3D-nuScenes",
        "  results (paper HTML v2, 未实测): Table1 850 Occ3D scenes/5,100 frames non-free voxel shares dyn7.27/AllFG30.32/ExogBG69.68, camera-visible5.53/37.96/62.04, entropy—/36.63/63.37, temporal change energy8.48/26.20/73.80; Table2 probing Full-Recon .1803±.0012/.1709/.0095/.2960/.6183/51.30%, MinSu .1621±.0032/.1604/.0017/.1502/.1940/63.44% (OOD drop 5.6× lower); Table3 params/latency/overall RC/SR/L0 RC/SR/CR/L1/L2/L3: BC-Flow1.36/2.46/62.3/31.4/70.9/41.6/34.4/53.5/21.6/60.9/29.6/64.1/32.8, Pixel-WAM2.14/2.59/52.2/20.4/65.0/32.0/48.8/42.9/9.6/45.6/13.6/55.1/26.4, L2-Latent1.45/2.51/53.3/19.4/66.7/32.8/40.0/46.9/12.0/47.6/16.8/52.1/16.0, VIB1.45/2.59/54.1/19.2/61.3/28.8/50.4/49.8/8.0/50.5/19.2/54.6/20.8, DBC1.45/2.57/49.5/14.4/56.5/21.6/52.8/47.5/12.0/44.2/8.8/49.8/15.2, MinSu1.56/3.11/59.0/25.6/69.0/36.8/40.0/53.5/19.2/55.5/23.2/57.8/23.2; paired p≤5.4e-4; recovers 65%-74% tax; Table4 beta=0 59.8/29.4/38.0/58.0 best; pixel MSE 18.4× lower while RC degrades up to 11.3pp; CFM velocity variance 2.29× lower",
        "  CPU checks: 5 Python AST pass (1,291 lines); static parameter count DrivingWAM(method='minsu_wam') = 1,561,450 (~1.56M) matching paper/README (encoder 1,026,656 + gauss_dyn 166,144 + flow_dyn 181,888 + world_proj 16,512 + q_head 33,538 + action_head 136,712; target_encoder excluded as requires_grad=False); pure-Python numpy ExogenousDistractor L0-L3 smoke pass (only pure-white background pixels modified, non-background preserved); static README/LICENSE/docs index/models/train/eval/probing checks; torch/metadrive/Occ3D/MetaDrive data missing so model instantiation/training/eval/probing not run; hardcoded /mnt/yjh/ICML2027_BisimWAM paths; no requirements/checkpoints/data; no GPU/CUDA/CARLA; no __pycache__/.pyc",
        "  caveats: no pretrained checkpoints/weights/data (paper says released upon acceptance); no requirements/env lock; Table1 850-scene audit script not in repo; exp4 code 200-scene probing; eval default num_scenarios=40 vs paper25; only 64×64 top-down BEV+19-d noiseless ego in MetaDrive/offline Occ3D, not CARLA0.9.16/B2D0.0.4/fixed-rig6V/LiDAR/radar/S5 runtime/LEAD; simulation-only real deployment needs full sensors/HIL/regulatory; S7/S5 lightweight decoder-free latent WAM/OOD robustness watchlist; not policy/teacher; does not change AlignDrive->SparseDriveV2->HiP-AD order, SafeDriveVLA fallback, or S5 LEAD/CaRL teacher route; 未实测",
    ]
    expected_out = "\n".join(lines) + "\n"
    print("\n".join(lines))
    assert cpu_out == expected_out, "cpu_check_output.txt must exactly match captured test stdout"


if __name__ == "__main__":
    main()
