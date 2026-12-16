#!/usr/bin/env python3
"""CPU-only OmniSpec-World paper/HTML/GitHub code/doc/manifest static contract check."""
from __future__ import annotations

import ast
import json
import os
import re
import subprocess
import sys

sys.dont_write_bytecode = True
from pathlib import Path

import numpy as np
import yaml

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/omnispec_world")
COMMIT = "2f3dfbaba46c6080253fc42a3858a8b78512dbb7"


def main() -> None:
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()
    commits = (REPO / "commits.txt").read_text()
    cpu_out = (REPO / "cpu_check_output.txt").read_text()

    assert d["model"] == "OmniSpec-World"
    assert d["title"] == "World Models for Visual Fusion: Persistent Scene Estimation under Sensor Degradation"
    assert d["arxiv"] == "2612.24587"
    assert "v1" in d["version"] and "2026-12-15" in d["version"] and "cs.CV" in d["version"]
    assert "comments 22 pages/11 figures" in d["version"]
    assert "18 numbered tables (1-18)/11 figures" in d["version"]
    assert "PDF 17,898KB not downloaded" in d["version"]
    assert "arXiv nonexclusive-distrib 1.0" in d["version"]
    assert "code/benchmark tools Apache-2.0" in d["version"]
    assert "weights Scheme B declared ~130MB, not included/downloaded" in d["version"]
    assert "no venue/journal reference/acceptance" in d["venue"]
    assert len(d["authors"]) == 2 and d["authors"] == ["Xilai Li", "Lei Zhu"]
    assert any("Hong Kong University of Science and Technology (Guangzhou)" in a for a in d["affiliations"])
    assert "nonexclusive-distrib 1.0" in d["license"]["paper"]
    assert "short-form Apache-2.0 notice" in d["license"]["repo"] and "783B" in d["license"]["repo"]
    assert "NOASSERTION" in d["license"]["repo"] and "DATA_LICENSES.md" in d["license"]["repo"]
    assert "Wan-AI/Wan2.2-TI2V-5B" in d["license"]["repo"]
    assert "2.54B 3D block-causal visual fusion world model" in d["license"]["deps"]
    assert "20-block Wan2.2-TI2V-5B prefix" in d["license"]["deps"]
    assert "22,591,360" in d["license"]["deps"] and "705,804,588" in d["license"]["deps"]
    assert "15,180 GPUReliabilityNet" in d["license"]["deps"]
    assert "9,515,461 Stage-2 restoration cascade" in d["license"]["deps"]
    assert "no LiDAR/radar" in d["license"]["deps"] and "no local GPU/weights/CARLA" in d["license"]["deps"]
    assert d["code"]["available"] is True and d["code"]["verified"] is True
    assert d["code"]["repo"] == "https://github.com/ixilai/OmniSpec-World"
    assert d["code"]["commit"] == COMMIT
    assert "snapshot code/ 50 selected text/code files/191,652B" in d["code"]["release_scope"]
    assert "29 Python/3,280 lines" in d["code"]["release_scope"]
    assert "excluding project-page/" in d["code"]["release_scope"]
    assert "no weights/checkpoints/datasets copied" in d["code"]["release_scope"]
    assert "29 Python/3,280 lines AST-parse pass" in d["code"]["cpu_check"]
    assert "5 YAML safe_load pass" in d["code"]["cpu_check"]
    assert "verify_ledger.py PASS" in d["code"]["cpu_check"]
    assert "2,370,551" in d["code"]["cpu_check"]
    assert "5 pytest suites require torch>=2.2 and were NOT run" in d["code"]["cpu_check"]
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    assert "130MB" in d["weights"]["available"]
    assert "omnispec_world_w6_cnbdf_lora_3200.safetensors" in d["weights"]["available"]
    assert "scripts/download_weights.sh only attempts 'huggingface-cli download Wan-AI/Wan2.2-TI2V-5B'" in d["weights"]["available"]
    assert "no weights downloaded/verified" in d["weights"]["available"]
    assert "??" not in json.dumps(d, ensure_ascii=False)

    assert audit["repo_verified"] is True and audit["commit"] == COMMIT
    assert audit["repo_link"] == "https://github.com/ixilai/OmniSpec-World"
    assert audit["paper_tables"] == 18 and audit["paper_figures"] == 11
    assert audit["paper_license"] == "arXiv nonexclusive-distrib 1.0"
    assert "LICENSE short-form Apache-2.0 notice" in audit["repo_license"]
    assert "NOASSERTION" in audit["repo_license"] and "weights not downloaded" in audit["repo_license"]
    assert audit["weights_verified"] is False and audit["weights_downloaded"] is False
    assert "50 selected text/code files/191,652B" in audit["local_code_check"]
    assert "2,370,551" in audit["local_code_check"]
    assert "2612.24587v1" in source and COMMIT in source
    assert "18 numbered tables (1–18)/11 figures" in source
    assert "未实测" in source and "未实测" in abstract and "未实测" in d["notes"][-1]
    assert "does not change" in abstract and "does not change" in source
    assert "watchlist" in abstract.lower() and "watchlist" in source.lower()
    assert COMMIT in commits and "2026-12-16T06:47:08Z" in commits
    assert "9b328db2ecab2829c1efe2550c494953d79cdb5f" in commits
    assert "dcf7c6b06fc2784b8aac0a550cc5b5d71dfa8c0c" in commits
    assert "weights_not_downloaded:" in commits and "no adapter URL/SHA digest values found" in commits
    assert cpu_out.strip()

    mr = d["metrics_results"]
    assert "PSNRmax25.36, SSIM0.6338, SSIMmax0.8556, MS-SSIM0.8947" in mr["omnideg_table1_9"]
    assert "Nabf0.1072, Q_M0.6855, Q_CV506.6" in mr["omnideg_table1_9"]
    assert "PSNRmax31.12/SSIM0.7036/MI4.633/Qabf0.6483/Nabf0.0893" in mr["clean_weather_video_tables2_3"]
    assert "RefRT 31 videos 26.63/0.742/Nabf0.050" in mr["clean_weather_video_tables2_3"]
    assert "Track B 2,105 weather pairs mean PSNRmax18.52/SSIM0.6529/Nabf0.1469" in mr["clean_weather_video_tables2_3"]
    assert "SegFormer-B0 mIoU: OmniSpec-World 31.58% vs Visible RGB 23.13%" in mr["downstream_table4_10"]
    assert "M3FD YOLOX AP: OmniSpec-World 0.3027 vs Visible RGB 0.2309" in mr["downstream_table4_10"]
    assert "+5.00 dB over No-World-Prior (19.40 vs 14.40 dB" in mr["world_controls_table4b"]
    assert "cut long-horizon rollout MSE 78.2%" in mr["world_controls_table4b"] or "cuts long-horizon rollout MSE 78.2%" in mr["world_controls_table4b"]
    assert "Full still clean bypass 266.1ms, 3.76FPS, 8.75GiB" in mr["runtime_model_card_table11"]
    assert "165.1ms/frame, 6.06FPS" in mr["runtime_model_card_table11"]
    assert "2,370,551 paired forward passes" in mr["dataset_ledger_table5"]
    assert "NOT calibrated physical temperature measurements" in mr["limits"]
    assert "dual-sensor blackouts accumulate uncertainty indefinitely" in mr["limits"]
    assert "no public adapter weights downloaded/verified" in mr["limits"]

    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False
    assert comp["b2d_eval"] is False and comp["carla_eval"] is False and comp["work_zone"] is False
    assert comp["code_available"] is True and comp["visual_ir_fusion"] is True
    assert comp["sensor_blackout_world_model"] is True and comp["streaming_causal_video"] is True
    assert comp["registered_inputs_required"] is True and comp["s7_candidate"] is False
    assert "Registered visible+LWIR image/video fusion world model" in comp["blockers"][0]
    assert "Weights are not in repo" in comp["blockers"][1]
    assert "Requires spatially co-registered RGB/LWIR" in comp["blockers"][2]
    assert "2.54B active DiT needs ~12GB still/16GB streaming GPU" in comp["blockers"][3]
    assert "multispectral perception robustness / degraded-sensor world-state estimation watchlist" in comp["s7_role"]
    assert "does not change" in comp["s7_role"]
    assert "no S5" in comp["s5_relation"]

    # Snapshot structure and code snapshot hygiene
    root_files = sorted(p.name for p in REPO.iterdir() if p.is_file())
    assert root_files == ["ABSTRACT.md", "FACTS.json", "SOURCE.md", "commits.txt", "cpu_check_output.txt", "repo_audit.json"], root_files
    code = REPO / "code"
    assert code.is_dir()
    for forbidden in ("project-page", "examples", "checkpoints", "data", "weights"):
        assert not (code / forbidden).exists(), forbidden
    files = sorted(p for p in code.rglob("*") if p.is_file())
    py = sorted(p for p in files if p.suffix == ".py")
    total_bytes = sum(p.stat().st_size for p in files)
    py_lines = sum(len(p.read_text(errors="ignore").splitlines()) for p in py)
    assert len(files) == 50, len(files)
    assert len(py) == 29, len(py)
    assert total_bytes == 191652, total_bytes
    assert py_lines == 3280, py_lines
    forbidden_suffix = {".png", ".jpg", ".jpeg", ".gif", ".webp", ".mp4", ".pdf", ".npy", ".npz", ".ckpt", ".pth", ".pt", ".bin", ".safetensors", ".pyc"}
    for p in files:
        assert p.suffix.lower() not in forbidden_suffix, p
        assert "__pycache__" not in str(p), p
        assert p.stat().st_size < 100_000, (p, p.stat().st_size)
    assert len(list((code / "configs").glob("*.yaml"))) == 5
    assert sorted(p.name for p in (code / "tests").glob("*.py")) == [
        "test_band_bound.py", "test_causality.py", "test_cn_bdf.py", "test_streaming_cache.py", "test_zero_phase_bypass.py",
    ]
    for p in py:
        ast.parse(p.read_text(errors="ignore"))

    # YAML configs
    world = yaml.safe_load((code / "configs/world_2p54b_w6.yaml").read_text())
    readout = yaml.safe_load((code / "configs/readout_omnispec.yaml").read_text())
    video = yaml.safe_load((code / "configs/inference_video_8f.yaml").read_text())
    image = yaml.safe_load((code / "configs/inference_image.yaml").read_text())
    bench = yaml.safe_load((code / "configs/tempworld_bench.yaml").read_text())
    assert isinstance(world, dict) and isinstance(readout, dict) and isinstance(video, dict) and isinstance(image, dict) and isinstance(bench, dict)
    b = world["backbone"]
    assert b["pretrained_id"] == "Wan-AI/Wan2.2-TI2V-5B"
    assert b["prefix_blocks"] == 20 and b["hidden_dim"] == 3072 and b["ffn_dim"] == 14336 and b["num_heads"] == 24
    assert b["latent_channels"] == 48 and b["reference_grid"] == [384, 512]
    assert b["rolling_kv_window"] == 6 and b["inference_trajectories"] == 8
    assert b["inference_noise_floor_k0"] == 0.0
    lora = world["lora_adaptation"]
    assert lora["rank"] == 16 and lora["trainable_parameters"] == 22591360
    assert lora["unmerged_dit_parameters"] == 2540852096 and lora["merged_active_dit_parameters"] == 2521846656
    assert lora["batch_size"] == 256 and lora["updates"] == 3200
    cn = world["cnbdf"]
    assert cn["dead_zone_condition"] == "2 * delta <= v -> phi = 0"
    assert cn["ridge_lambda"] == 12.0 and cn["companion_bridge_blend"] == 0.35
    assert cn["innovation_variance_floor"] == 0.025 and cn["innovation_variance_scale"] == 0.25
    rc = readout["restoration_cascade"]
    assert rc["widths"] == [48, 96, 192, 256] and rc["depths"] == [2, 2, 3, 4]
    assert rc["stage_a1_in_channels"] == 20 and rc["stage_a2_in_channels"] == 37
    assert rc["film_context_dim"] == 34 and rc["exposure_beta_threshold"] == 0.05
    assert rc["residual_bound"] == 1.15 and rc["parameters"] == 9484229
    sbr = readout["signed_band_readout"]
    assert sbr["gaussian_kernel_1d"] == [0.0625, 0.25, 0.375, 0.25, 0.0625]
    assert sbr["fine_band_temperature"] == 12.0 and sbr["structural_band_temperature"] == 9.0
    assert sbr["gain_upper_bound"] == 1.15 and sbr["envelope_epsilon"] == 0.0001
    assert sbr["total_readout_parameters"] == 9515461
    opt = readout["optimization"]
    assert opt["source_isolated_frames"] == 4392 and opt["batch_size"] == 32 and opt["updates"] == 2400
    assert opt["lr_restoration"] == 2.5e-5 and opt["lr_readout"] == 2.2e-4
    assert opt["weight_decay"] == 1.0e-4 and opt["warmup_steps"] == 150 and opt["ema_decay"] == [0.992, 0.998]
    assert video["mode"] == "causal_video" and video["chunk_size"] == 8
    assert video["tail_padding"] == "4n+1_causal_repeat_then_native_crop"
    assert video["rolling_kv_window"] == 6 and video["future_frames_accessed"] == 0
    assert video["particles"] == 8 and video["recommended_vram_gb"] == 16
    assert image["mode"] == "still" and image["exposure_beta"] == 0.0 and image["recommended_vram_gb"] == 12
    assert bench["protocol_version"] == "1.0" and bench["chunk_stride"] == 8
    assert bench["regimes"]["four_way_counterfactual_outage"]["blackout_window"] == [9, 24]
    assert bench["regimes"]["four_way_counterfactual_outage"]["vtmot_blackout_gt_boxes"] == 1780

    # Static code/doc/license contracts
    cnbdf_src = (code / "omnispec_world/models/cnbdf.py").read_text()
    assert "def cnbdf_phase_fraction" in cnbdf_src
    assert "excess = (2.0 * delta.float() - variance.float()).clamp_min(0.0)" in cnbdf_src
    assert "return excess / (1.0 + excess)" in cnbdf_src
    assert "class RankAdapter" in cnbdf_src and "def merge_into_base" in cnbdf_src
    reliability_src = (code / "omnispec_world/models/reliability.py").read_text()
    assert "class GPUReliabilityNet" in reliability_src and "class RidgeEnergyProjector" in reliability_src
    assert "nn.LayerNorm(96)" in reliability_src and "lam: float = 12.0" in reliability_src
    assert "num_mechanisms: int = 6" in reliability_src and "torch.sigmoid(self.mech_head" in reliability_src
    world_src = (code / "omnispec_world/models/world_dit.py").read_text()
    assert "class CausalWorldDiT" in world_src and "depth: int = 20" in world_src and "window: int = 6" in world_src
    assert "deque(maxlen=self.window)" in world_src and "from safetensors import safe_open" in world_src
    assert "model.load_state_dict(loaded, strict=False)" in world_src
    assert "def merge_lora_weights" in world_src and "def posterior" in world_src
    readout_src = (code / "omnispec_world/models/readout.py").read_text()
    assert "READOUT_FEAT_CH = 20" in readout_src and "READOUT_CTX_DIM = 34" in readout_src
    assert "widths=(48, 96, 192, 256), depths=(2, 2, 3, 4)" in readout_src
    assert "sigmoid(12.0" in readout_src and "sigmoid(9.0" in readout_src
    assert "+ 1e-4" in readout_src and "1.15 * torch.sigmoid" in readout_src
    assert "def restore_cascade" in readout_src and "def compute_bounded_bands" in readout_src
    runner_src = (code / "omnispec_world/streaming/causal_runner.py").read_text()
    assert "def pad_temporal_4n_plus_1" in runner_src and "pad_len = 4 - rem" in runner_src
    assert "frames[:, :, -1:, :, :].expand" in runner_src
    assert "def iter_causal_chunks" in runner_src and "iter_causal_chunks(total_t, self.chunk_size)" in runner_src
    assert "never future frames" in runner_src and "Strictly causal prefix slice" in runner_src
    vae_src = (code / "omnispec_world/models/vae_codec.py").read_text()
    assert "class CausalThermalEncoder" in vae_src and "class LowRankConvWeight" in vae_src and "class SharedMultispectralCodec" in vae_src
    cli_img = (code / "omnispec_world/cli/infer_image.py").read_text()
    assert "OmniSpecWorldReadout" in cli_img and "from omnispec_world.models.readout import OmniSpecWorldReadout" in cli_img
    license_src = (code / "LICENSE").read_text()
    assert "Apache License" in license_src and "Version 2.0" in license_src
    assert "Copyright 2026 Xilai Li and Lei Zhu" in license_src
    assert (code / "LICENSE").stat().st_size == 783
    data_lic = (code / "DATA_LICENSES.md").read_text()
    assert "does not redistribute third-party raw images, videos, or restricted annotations" in data_lic
    model_card = (code / "MODEL_CARD.md").read_text()
    assert "Scheme B" in model_card and "~130 MB" in model_card
    assert "22,591,360" in model_card and "15,180" in model_card and "9,515,461" in model_card
    assert "omnispec_world_w6_cnbdf_lora_3200.safetensors" in model_card
    assert "omnispec_reliability_v3_calibrated.safetensors" in model_card
    assert "omnispec_world_readout_ema_2400.safetensors" in model_card
    assert not re.search(r"\b[0-9a-fA-F]{64}\b", model_card)
    assert not re.search(r"\b[0-9a-fA-F]{64}\b", (code / "README.md").read_text())
    readme_txt = (code / "README.md").read_text()
    assert "Model Weights (Clean Adapter Release" in readme_txt
    assert "SHA-256 records" in readme_txt
    dl = (code / "scripts/download_weights.sh").read_text()
    assert "huggingface-cli download Wan-AI/Wan2.2-TI2V-5B" in dl
    assert "Place released adapter safetensors" in dl
    assert "https://" not in dl or "huggingface" in dl
    assert not (code / "scripts/download_weights.sh").stat().st_size > 2000
    repro = (code / "REPRODUCIBILITY.md").read_text()
    assert "705.8M" in repro and "BoundedFiLMUNet" in repro and "3,200" in repro
    pyproject = (code / "pyproject.toml").read_text()
    assert 'license = {text = "Apache-2.0"}' in pyproject
    assert "torch>=2.2" in pyproject and "safetensors>=0.4" in pyproject
    assert "omnispec-image" in pyproject and "omnispec-video" in pyproject

    # Manifest JSON + real CPU-only ledger verifier
    manifest = json.loads((code / "benchmark/splits_manifest.json").read_text())
    assert manifest["manifest_version"] == "1.0.0" and manifest["project"] == "OmniSpec-World"
    assert manifest["training_and_calibration"]["stage1_world_adaptation"]["video_sequences"]["total_sequences"] == 225
    assert manifest["training_and_calibration"]["stage1_world_adaptation"]["static_image_pairs"]["total_static_pairs"] == 16658
    assert manifest["training_and_calibration"]["stage2_readout_training"]["source_isolated_frames"] == 4392
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
    proc = subprocess.run(
        [sys.executable, str(code / "benchmark/verify_ledger.py")],
        capture_output=True, text=True, env=env, timeout=30,
    )
    assert proc.returncode == 0, proc.stderr
    assert "2,370,551" in proc.stdout and "[PASS]" in proc.stdout
    assert "225 sequences" in proc.stdout and "16,658 static pairs" in proc.stdout
    assert "149 full videos" in proc.stdout and "176 unique sequences" in proc.stdout

    # Pure NumPy/OpenCV corruption/blackout/AGC smoke (no torch)
    sys.path.insert(0, str(code))
    from omnispec_world.degradations import corruptions as C

    assert C.MECH_NAMES == ("atmos", "particle", "vis_noise", "ir_noise", "illum", "temporal")
    assert len(C.OMNIDEG_CONDITIONS) == 9
    rng = np.random.default_rng(27)
    vi = np.full((32, 32, 3), 100, dtype=np.uint8)
    ir = np.full((32, 32), 50, dtype=np.uint8)
    for name, fn, arr in [
        ("vis_noise", C.apply_vis_random_noise, vi),
        ("ir_noise", C.apply_ir_random_noise, ir),
        ("ir_stripe", C.apply_ir_stripe_noise, ir),
        ("ir_low_contrast", C.apply_ir_low_contrast, ir),
        ("low_light", C.apply_extreme_low_light, vi),
        ("overexposure", C.apply_overexposure_glare, vi),
    ]:
        out = fn(arr, rng)
        assert out.shape == arr.shape and out.dtype == np.uint8, name
    vi_seq = [vi.copy() for _ in range(3)]
    ir_seq = [ir.copy() for _ in range(3)]
    obs_vi, obs_ir, avail = C.apply_modality_blackout(vi_seq, ir_seq, mode="ir_blackout", outage_start=1, outage_len=1, seed=27)
    assert len(obs_vi) == 3 and len(obs_ir) == 3
    assert np.asarray(avail).shape == (3, 2)
    assert int(avail[1, 1]) == 0 and int(avail[0, 1]) == 1 and int(avail[2, 1]) == 1
    assert obs_ir[1].mean() < 30 and obs_ir[0].mean() == 50
    _, agc_ir, gains = C.apply_agc_temporal_flicker(vi_seq, ir_seq, modality="both", seed=27)
    assert np.asarray(gains).shape == (3, 2) and len(agc_ir) == 3
    # Snapshot must remain free of bytecode generated by this check
    assert not list(code.rglob("__pycache__"))
    assert not list(code.rglob("*.pyc"))

    print("OK: OmniSpec-World paper/HTML/GitHub code/doc/license/manifest static contract check (CPU only).")
    print("  arXiv 2612.24587v1 (2026-12-15, cs.CV, comments 22 pages/11 figures + project page; HTML 18 numbered tables/11 figures; PDF 17,898KB not downloaded; paper arXiv nonexclusive-distrib 1.0; HKUST Guangzhou Xilai Li/Lei Zhu)")
    print("  repo ixilai/OmniSpec-World commit 2f3dfbaba46c6080253fc42a3858a8b78512dbb7 (2026-12-16T06:47:08Z; main); root LICENSE 783B short-form Apache-2.0 notice (Copyright 2026 Xilai Li and Lei Zhu, HKUST Guangzhou; GitHub API NOASSERTION); pyproject/README/MODEL_CARD declare Apache-2.0 for code/TempWorld-Bench tools; DATA_LICENSES raw datasets not redistributed; tree 120 entries/96 blobs/44,138,624B raw incl project-page assets + 27 example PNGs + uv.lock; snapshot 6 root files + code/ 50 selected text/code files/191,652B (29 Python/3,280 lines, 5 YAML, 5 pytest suites, 8 scripts) excluding images/PDF/uv.lock; no weights/datasets")
    print("  weights NOT in repo/not downloaded: MODEL_CARD/README declare Scheme B ~130MB adapters/readout (22,591,360 Stage-1 LoRA+CN-BDF AdaLN; 15,180 GPUReliabilityNet; 9,515,461 Stage-2 EMA readout; Track E readouts) paired with Wan-AI/Wan2.2-TI2V-5B Apache-2.0; scripts/download_weights.sh only tries base via huggingface-cli if present and prints manual adapter placement/SHA-256 verification; MODEL_CARD (48 lines) has no 64-hex SHA digest despite README 'SHA-256 records' claim")
    print("  method: 2.54B (2.522B active merged) 3D block-causal visual-fusion world model: 20-block Wan2.2-TI2V-5B prefix + rank-16 LoRA/CN-BDF AdaLN; frozen 705.8M Wan2.2-VAE + rank-4 causal thermal encoder LoRA; 96-D GPUReliabilityNet/Ridge (FFT phase correlation+quantiles; lambda12 on [1,z,|z|,z^2]+6 mechanism heads); CN-BDF phi=e/(1+e), dead zone 2delta<=v; W=6 rolling clean-endpoint KV; K=8 Welford posterior; modality-asymmetric zero-phase cascade (BoundedFiLMUNet widths48/96/192/256 depths2/2/3/4, 34-D FiLM; bit-exact clean bypass); signed band-bounded readout (5x5 binomial bands, Sobel tau12, 7x7 std tau9, gain 1.15*sigma, envelope +1e-4, YCbCr); registered RGB+LWIR; causal 8-frame chunks 4n+1 tail pad/native crop, future_frames_accessed=0")
    print("  results (paper HTML/README/MODEL_CARD, 未实测): OmniDeg-Bench 216 pairs PSNRmax25.36/SSIM0.6338/SSIMmax0.8556/MSSSIM0.8947/VIF0.3122/MI3.694/FMI0.5400/Qabf0.4956/Nabf0.1072/QM0.6855/QCV506.6; clean stills PSNRmax31.12/SSIM0.7036/MI4.633/Qabf0.6483/Nabf0.0893; RefRT31 26.63/0.742/Nabf0.050; VT-MOT118 28.28/0.692/Nabf0.090; Track B mean18.52/0.6529/Nabf0.1469; FMB SegFormer-B0 mIoU31.58% vs VIS23.13/IR19.82/EvoFuse20.22; M3FD YOLOX AP0.3027 vs VIS0.2309/IR0.2007/EvoFuse0.2214; blackout +5.00dB over No-World-Prior (19.40 vs14.40; 19.85 EMA); LoRA adaptation cuts rollout MSE78.2%; H100 still266.1/269.0ms 8.75GiB, video165.1ms/frame 6.06FPS 13.39GiB (H200 6.60FPS), isolated readout76.2ms/13.13FPS/0.95GiB")
    print("  CPU checks: 29 Python/3,280 lines AST-pass; 5 YAML safe_load pass; manifest JSON + verify_ledger.py PASS (225 seq/16,658 pairs; 4,392 frames; 1,958 stills; 149 videos/131,475 frames; 2,105; 216; 2,265; 2,596; 205; 176 unique; 2,370,551 evals); NumPy/OpenCV corruption/blackout/AGC smoke pass (9 OmniDeg conditions; IR blackout availability=0 + dark-frame ~23/255; AGC gains [T,2]); torch>=2.2/safetensors/huggingface_hub absent so 5 pytest suites NOT run; no model/weights/datasets/GPU/CARLA")
    print("  caveats: registered RGB+LWIR only (no LiDAR/radar; S7 fixed-rig has no thermal camera); blackout outputs are non-radiometric learned visual estimates, dual blackout uncertainty grows; datasets external/noncommercial terms; weights unavailable/unverified; short-form LICENSE/API NOASSERTION; 2.54B needs ~12/16GB GPU; multispectral perception robustness/degraded-sensor world-state estimation watchlist; not S7/S5; 未实测")


if __name__ == "__main__":
    main()
