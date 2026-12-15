#!/usr/bin/env python3
"""CPU-only RELACS / COCA paper/repo/license/contract check."""
from __future__ import annotations
import json
from pathlib import Path

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/relacs")


def main() -> None:
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()
    readme = (REPO / "README.md").read_text()
    license_text = (REPO / "LICENSE").read_text()
    setup = (REPO / "docs/SETUP.md").read_text()
    dataset = (REPO / "docs/DATASET.md").read_text()
    training = (REPO / "docs/TRAINING.md").read_text()
    evaluation = (REPO / "docs/EVALUATION.md").read_text()
    reqs = (REPO / "requirements.txt").read_text()
    model = (REPO / "src/model.py").read_text()
    eval_py = (REPO / "evaluate.py").read_text()
    download = (REPO / "download_pretrained_checkpoints.py").read_text()
    dl_sh = (REPO / "scripts/download_dataset.sh").read_text()

    assert d["model"] == "RELACS / COCA" and d["arxiv"] == "2612.10382"
    assert "v1" in d["version"] and "18 pages" in d["version"]
    assert "ACCV 2026" in d["venue"]
    assert len(d["authors"]) == 6 and d["authors"][0] == "Eray Çakar"
    assert "Koç University" in d["affiliations"] and "Hong Kong" in d["affiliations"][2]
    assert "CC BY 4.0" in d["license"]["paper"] and "MIT" in d["license"]["repo"]
    assert "NVIDIA Open Model License" in d["license"]["weights"]
    assert "10,367" in abstract and "0.33" in abstract and "0.43" in abstract
    assert audit["repo"] == "eraycakar/relacs"
    assert audit["commit"] == "20a3c0ee2f92418a70f835bae5b37386bf0afdea"
    assert d["code"]["commit"] == audit["commit"] and audit["tree_files"] == 36
    assert "MIT License" in license_text and "Eray Çakar" in license_text
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    assert "ACCV 2026" in readme and "MIT" in readme and "NVIDIA Open Model License" in readme
    assert "relacsdataset/COCA" in readme and "eraycakar/RELACS" in readme
    assert "Python 3.10" in setup and "PyTorch 2.5.1" in setup and "CUDA 12.4" in setup
    assert "Cosmos-0.1-Tokenizer-CV8x16x16" in setup and "NVIDIA Open Model License" in setup
    assert "10,367" not in dataset  # dataset docs describe format/HF download, not paper counts
    assert "relacsdataset/COCA" in dl_sh and "train_tars" in dl_sh and "test.tar.xz" in dl_sh
    assert "train.json" in dataset and "test.json" in dataset and "STATE_VALUE" not in dataset
    assert "48-frame window" in training and "stride of 8" in training and "50 epochs" in training
    assert "paper" in evaluation and "windows" in evaluation and "state_value" in evaluation
    assert "torch==2.5.1" in reqs and "transformers==4.47.0" in reqs and "einops==0.7.0" in reqs
    assert "CausalVideoTokenizer" in model and "GPT2Config(n_positions=4096, n_embd=64, n_layer=12, n_head=8)" in model
    assert "weights_only=False" in model and "model_state_dict" in model
    assert "np.abs(pred - gt).mean()" in eval_py and "kendalltau" in eval_py and "spearmanr" in eval_py
    assert "Cosmos-0.1-Tokenizer-CV8x16x16" in download and "snapshot_download" in download
    assert not list(REPO.rglob("*.pt")) and not list(REPO.rglob("*.pth")) and not list(REPO.rglob("*.safetensors"))

    m = d["metrics"]
    assert m["zero_shot_real_nexar"]["RELACS_rho"] == 0.33 and m["zero_shot_real_nexar"]["RELACS_delta_r"] == 0.51
    assert m["zero_shot_real_mm_au"]["RELACS_rho"] == 0.43 and m["zero_shot_real_mm_au"]["RELACS_delta_r"] == 0.76
    assert m["coca_dataset"]["clips"] == 10367 and m["coca_dataset"]["fps"] == 4
    assert m["coca_dataset"]["rollouts_per_route"] == 5 and m["coca_dataset"]["carla_version"] == "0.9.15"
    assert m["encoder_runtime_s"]["Cosmos_video"] == 0.07 and m["encoder_runtime_s"]["DINOv2_per_image"] == 0.12
    assert "top 50%" in m["data_curation"] or "top 50%" in m["data_curation"].lower()
    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False
    assert comp["carla_b2d_code"] is False and comp["work_zone"] is False and comp["dataset_and_reward_only"] is True
    assert "watchlist" in comp["s7_role"] and "no s5" in comp["s5_relation"].lower() or "no work-zone" in comp["s5_relation"].lower()
    assert "未实测" in d["notes"][-1]
    assert "COCA" in source and "10,367" in source and "0.07" in source

    print("OK: RELACS/COCA paper/repo/license/contract check (CPU only).")
    print("  arXiv 2612.10382v1 (2026-12-07, 18 pages, CC BY 4.0; ACCV 2026 per README; Koç/KUIS AI/HKU/CUHK)")
    print("  repo eraycakar/relacs 20a3c0ee MIT, 36 files; cosmos_tokenizer Apache-2.0; COCA dataset MIT; checkpoint NVIDIA Open Model License")
    print("  COCA: CARLA 0.9.15 Town13 CarlaGarage, 10,367 clips, 24-120 frames @4FPS, 50 routes/type, 5 rollouts (PDM-Lite + 4 interventions)")
    print("  RELACS: Cosmos CV8x16x16 -> GPT-2 12L/64/8h -> distance/penalty/state_value/6 infractions; 2x L40S training; 0.07s/segment")
    print("  zero-shot Nexar rho0.33/tau0.27/Dr0.51, MM-AU 0.43/0.35/0.76; RELACS top50% data curation preserves Bench2Drive BC; watchlist")


if __name__ == "__main__":
    main()
