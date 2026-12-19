#!/usr/bin/env python3
"""CPU-only FlowRDM paper/HTML/curated GitHub code contract check."""
from __future__ import annotations

import ast
import collections
import json
import subprocess
import sys
import tomllib
import warnings

sys.dont_write_bytecode = True
from pathlib import Path

import yaml

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/flowrdm")
COMMIT = "e3b5f20bef570bd142594725505ea40cab39e4c3"


def main() -> None:
    warnings.filterwarnings("ignore", category=SyntaxWarning)
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()
    commits = (REPO / "commits.txt").read_text()
    cpu_out = (REPO / "cpu_check_output.txt").read_text()

    assert d["model"].startswith("FlowRDM")
    assert d["title"] == "Flow Model Post-Training as Representation Distribution Matching"
    assert d["arxiv"] == "2612.16508"
    assert "v1" in d["version"] and "2026-12-10" in d["version"] and "cs.CV" in d["version"]
    assert "23 pages, 8 figures, 11 tables" in d["version"]
    assert "HTML 11 numbered tables/7 figure captions" in d["version"] and "PDF not downloaded" in d["version"]
    assert "arXiv nonexclusive-distrib 1.0" in d["version"] and "repo Apache-2.0" in d["version"]
    assert len(d["authors"]) == 12 and d["authors"][0] == "Lan Feng" and d["authors"][-1] == "Marco Pavone"
    assert "EPFL" in d["affiliations"] and "NVIDIA" in d["affiliations"] and "Stanford University" in d["affiliations"]
    assert "nonexclusive-distrib 1.0" in d["license"]["paper"]
    assert "Apache-2.0" in d["license"]["repo"] and "robot/NOTICE" in d["license"]["repo"]
    assert "epfl-vita/flowrdm-weights" in d["license"]["repo"] and "Alpamayo2-Edge" in d["license"]["repo"]
    assert "torch>=2.1" in d["license"]["deps"] and "AlpaSim" in d["license"]["deps"]
    assert d["code"]["available"] is True and d["code"]["verified"] is True
    assert d["code"]["repo"] == "https://github.com/vita-epfl/FlowRDM" and d["code"]["commit"] == COMMIT
    rs = d["code"]["release_scope"]
    assert COMMIT in rs and "2026-12-11T16:29:24Z" in rs and "782 entries/722 blobs/41,504,807B" in rs
    assert "99 selected project/core files/690,821B" in rs and "62 Python/8,495 lines" in rs
    assert "visual/ 614 files/35,111,748B" in rs and "assets/ 9 files/5,702,238B" in rs
    assert "62 Python AST pass" in d["code"]["cpu_check"] and "ModuleNotFoundError torch" in d["code"]["cpu_check"]
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    assert "epfl-vita/flowrdm-weights" in d["weights"]["available"]
    assert audit["repo_verified"] is True and audit["commit"] == COMMIT
    assert audit["paper_tables"] == 11 and audit["paper_figures"] == 8
    assert audit["paper_html_tables"] == 11 and audit["paper_html_figures"] == 7
    assert audit["paper_date"] == "2026-12-10" and audit["paper_license"] == "arXiv nonexclusive-distrib 1.0"
    assert "Apache-2.0" in audit["repo_license"]
    assert audit["weights_verified"] is False and audit["weights_downloaded"] is False
    assert "2612.16508v1" in source and COMMIT in source
    assert "11 numbered tables/7 figure captions" in source and "未实测" in source and "未实测" in abstract
    assert "does not change" in source.lower() and "does not change" in abstract.lower()
    assert COMMIT in commits and "2026-12-11T16:29:24Z" in commits
    assert "722 blobs / 41,504,807" in commits and "99 selected project/core files / 690,821" in commits
    assert "Apache-2.0" in commits and "epfl-vita/flowrdm-weights" in commits

    mr = d["metrics_results"]
    assert "0.840/1.89/30/15/23" in mr["driving_table4"]
    assert "0.879/2.75/25/7/25" in mr["driving_table4"] and "+45.5%" in mr["driving_table4"]
    assert "0.839/2.00" in mr["driving_table10"] and "0.577/0.53" in mr["driving_table10"]
    assert "0.9216/12.33" in mr["public_alpamayo2_edge"] and "0.9527/17.60" in mr["public_alpamayo2_edge"]
    assert "2.803->3.198 (+14.1%" in mr["other_tasks"] and "0.637" in mr["other_tasks"]
    assert "proprietary" in mr["limits"] and "AlpaSim" in mr["limits"] and "no fixed-rig" in mr["limits"]

    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False and comp["b2d_eval"] is False
    assert comp["carla_eval"] is False and comp["work_zone"] is False and comp["code_available"] is True
    assert comp["weights_downloaded"] is False and comp["s5_relevant"] is False and comp["s7_candidate"] is False
    assert "Flow-model post-training" in comp["blockers"][0]
    assert "proprietary" in comp["blockers"][1] and "AlpaSim" in comp["blockers"][1]
    assert "does not change" in comp["s7_role"] and "watchlist/reference only" in comp["s5_relation"]
    assert "未实测" in d["notes"][-1] and cpu_out.startswith("OK:")

    root_files = sorted(p.name for p in REPO.iterdir() if p.is_file())
    assert root_files == ["ABSTRACT.md", "FACTS.json", "SOURCE.md", "commits.txt", "cpu_check_output.txt", "repo_audit.json"], root_files
    code = REPO / "code"
    files = sorted(p for p in code.rglob("*") if p.is_file())
    py = sorted(p for p in files if p.suffix == ".py")
    assert len(files) == 99, len(files)
    assert len(py) == 62, len(py)
    assert sum(p.stat().st_size for p in files) == 690821
    assert sum(len(p.read_text(encoding="utf-8-sig", errors="ignore").splitlines()) for p in py) == 8495
    ext = collections.Counter(p.suffix.lower() for p in files)
    assert ext[".py"] == 62 and ext[".md"] == 12 and ext[".yaml"] == 9 and ext[".sh"] == 7
    assert ext[".txt"] == 3 and ext[".json"] == 2 and ext[".toml"] == 1 and ext[""] == 3
    forbidden = {".pt", ".pth", ".ckpt", ".safetensors", ".npy", ".npz", ".pdf", ".png", ".jpg", ".jpeg", ".gif", ".mp4", ".whl", ".pyc"}
    for p in files:
        assert p.suffix.lower() not in forbidden, p
        assert "__pycache__" not in str(p) and ".pytest_cache" not in str(p), p
    assert not (code / "visual").exists() and not (code / "assets").exists()
    for p in py:
        ast.parse(p.read_text(encoding="utf-8-sig"))
    yml = sorted(p for p in files if p.suffix.lower() in {".yaml", ".yml"})
    assert len(yml) == 9
    for p in yml:
        yaml.safe_load(p.read_text())
    jss = sorted(p for p in files if p.suffix.lower() == ".json")
    assert len(jss) == 2
    for p in jss:
        json.loads(p.read_text())
    shs = sorted(p for p in files if p.suffix.lower() == ".sh")
    assert len(shs) == 7
    for p in shs:
        subprocess.run(["bash", "-n", str(p)], check=True)
    toml = tomllib.loads((code / "pyproject.toml").read_text())
    assert toml["project"]["name"] == "flowrdm" and "torch>=2.1" in toml["project"]["dependencies"][0]
    assert "Apache License" in (code / "LICENSE").read_text()
    readme = (code / "README.md").read_text()
    assert "FlowRDM" in readme and "pytest tests driving/tests robot/tests" in readme
    driving_readme = (code / "driving/README.md").read_text()
    assert "441 held-out" in driving_readme and "25,662 scored plans" in driving_readme
    assert "0.840" in driving_readme and "0.879" in driving_readme and "2.75" in driving_readme
    recipe = yaml.safe_load((code / "driving/recipes/flowrdm.yaml").read_text())
    assert recipe["method"] == "flowrdm" and recipe["updates"] == 101 and recipe["rows_per_update"] == 256
    assert recipe["learning_rate"] == 4.0e-4 and recipe["step_size"] == 1.0
    assert "frenet" in (code / "driving/flowrdm_driving/frenet.py").read_text().lower()
    assert "flowrdm_loss" in (code / "driving/flowrdm_driving/losses.py").read_text()
    assert "class ExpertPolicy" in (code / "driving/flowrdm_driving/policy.py").read_text() or "ExpertPolicy" in (code / "driving/flowrdm_driving/policy.py").read_text()
    assert (code / "tests/test_method.py").stat().st_size > 1000
    assert "IsaacLab" in (code / "robot/NOTICE").read_text() or "Isaac" in (code / "robot/NOTICE").read_text()
    assert "BSD" in (code / "robot/licenses/IsaacLab-BSD-3-Clause.txt").read_text()
    assert "MIT" in (code / "robot/licenses/whole_body_tracking-MIT.txt").read_text()

    print("OK: FlowRDM paper/HTML/curated GitHub code contract check (CPU only).")
    print("  arXiv 2612.16508v1 (2026-12-10, cs.CV/cs.LG/cs.RO, comments 23 pages/8 figures/11 tables, project page, no journal ref, HTML 11 numbered tables/7 figure captions, PDF not downloaded, paper arXiv nonexclusive-distrib 1.0; 12 authors EPFL/NVIDIA/KE:SAI/Stanford)")
    print("  repo vita-epfl/FlowRDM main commit e3b5f20bef570bd142594725505ea40cab39e4c3 (2026-12-11T16:29:24Z; created 2026-12-10; API size 36,519KB; Apache-2.0; tree 782 entries/722 blobs/41,504,807B raw; curated snapshot 6 root files + code/ 99 files/690,821B (62 Python/8,495 lines; 12 MD/9 YAML/7 SH/3 TXT/2 JSON/1 TOML/3 no-ext=LICENSE+.gitignore+robot/NOTICE) excluding 623 blobs/40,813,986B = visual/ 614 files/35,111,748B incl decord/hpsv2 wheels 13,580,705B/9,017,341B + assets/ 9 files/5,702,238B incl FlowRDM_arxiv.pdf 3,337,728B; HF epfl-vita/flowrdm-weights and nvidia/Alpamayo2-Edge not downloaded/verified; base 2B policy proprietary)")
    print("  method: flow-model post-training as representation distribution matching: group K samples per prompt/condition/state -> reward-weighted target -> fixed features phi(x) -> MMD witness gradient d -> pull back J_phi^T d -> regress velocity v_old-eta*g; driving Frenet 8 horizons linear kernel per pre-failure state; Alpamayo-like 2B VLA frozen VLM + 199M flow expert (28 layers width512, 64 accel/curvature steps@10Hz); 1,788 pre-failure states/920 train scenarios disjoint from 441 held-out AlpaSim scenarios; 25,662 scored plans; 101 updates of 256 plans; two seeds; ~40min 8 GPUs")
    print("  results (paper/project/README, 未实测): Table4 driving score/kmAF: base 2B .840/1.89, Flow-GRPO .832/1.80, FPO++ .836/1.98, DiffusionNFT .832/1.75, Alpamayo1.5 10B .794/1.59, FlowRDM .879/2.75 (+45.5%, collisions 15->7); variants Gaussian .845/2.21, rewards-as-witness .850/2.12, Cartesian .854/2.35, passing-only .857/2.27; Table10 pre-failure .879/2.75, recorded .839/2.00, no-failure .841/1.91, recorded-target .577/.53; public Alpamayo2-Edge suite 875 scenarios base .9216/12.33+-2.41/41 vs FlowRDM .9474/16.87+-1.69/30 and .9527/17.60+-1.97/29, held-out .9344/17.55+-3.46/29; FLUX 2.803->3.198 (+14.1%), SD3.5 2.014->3.215 (+59.7%), Wan2.2 judge 78%, Cosmos3 Physics-IQ 67.8/63.7, manipulation Square .637, humanoid 197M steps")
    print("  CPU checks: 62 Python AST pass (3 invalid-escape SyntaxWarnings), 9 YAML safe_load, 2 JSON, pyproject tomllib, 7 SH bash -n; static README/driving protocol/recipes/tests/VERIFICATION/robot+video docs/licenses; torch missing so flowrdm import fails/pytest/toy_2d not run; no GPU/CUDA/weights/data/rollouts; no __pycache__/.pyc")
    print("  caveats: 2B base policy/data/code proprietary/not public; AlpaSim 441 scenarios/2 seeds not CARLA0.9.16/B2D0.0.4; 199M expert only post-trained; paper nonexclusive license vs repo Apache-2.0 + nested licenses; visual/ excluded (35.1MB); HF weights not downloaded; no fixed-rig 6V/LiDAR/radar/S5 runtime/LEAD; S7/S5 post-training/reward optimization watchlist; not deployable policy/teacher; does not change AlignDrive->SparseDriveV2->HiP-AD order, SafeDriveVLA fallback, or S5 LEAD/CaRL teacher route; 未实测")


if __name__ == "__main__":
    main()
