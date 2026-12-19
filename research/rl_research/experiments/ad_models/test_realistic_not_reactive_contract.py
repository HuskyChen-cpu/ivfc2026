#!/usr/bin/env python3
"""CPU-only Realistic but Not Reactive? paper/HTML/GitHub code contract check."""
from __future__ import annotations

import ast
import json
import sys
import tomllib

sys.dont_write_bytecode = True
from pathlib import Path

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/realistic_not_reactive")
COMMIT = "edfa27b66a21c98151a6111bb183285751719d5c"


def main() -> None:
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()
    commits = (REPO / "commits.txt").read_text()
    cpu_out = (REPO / "cpu_check_output.txt").read_text()

    assert d["model"] == "Reaction-fidelity decomposition (Realistic but Not Reactive? / RFID)"
    assert d["title"] == "Realistic but Not Reactive? Decomposing How Learned World Models Predict the Effects of an Agent's Actions on Other Actors"
    assert d["arxiv"] == "2612.11367"
    assert "v1" in d["version"] and "2026-12-07" in d["version"] and "cs.LG only" in d["version"]
    assert "no comments/journal reference" in d["version"]
    assert "7 numbered tables/6 figures" in d["version"]
    assert "PDF not downloaded" in d["version"]
    assert "paper CC BY 4.0" in d["version"] and "code repo MIT available" in d["version"]
    assert "no venue/journal reference/acceptance" in d["venue"]
    assert d["authors"] == ["John Donaghy"] and d["affiliations"] == ["Gensyn"]
    assert "CC BY 4.0" in d["license"]["paper"]
    assert "MIT License" in d["license"]["repo"] and "Copyright (c) 2026 Gensyn" in d["license"]["repo"]
    assert COMMIT in d["license"]["repo"]
    assert "three branches" in d["license"]["deps"] and "T=F-N" in d["license"]["deps"]
    assert "Arena" in d["license"]["deps"] and "Market" in d["license"]["deps"] and "Traffic" in d["license"]["deps"]
    assert "1107 models" in d["license"]["deps"] and "host torch MISSING" in d["license"]["deps"]
    assert d["code"]["available"] is True and d["code"]["verified"] is True
    assert d["code"]["repo"] == "https://github.com/gensyn-ai/realistic-not-reactive"
    assert d["code"]["commit"] == COMMIT
    assert "tree 1763 entries/1750 blobs/21,657,218 bytes raw" in d["code"]["release_scope"]
    assert "snapshot code/ 39 selected text/code files/344,774 bytes" in d["code"]["release_scope"]
    assert "33 Python/6,622 lines" in d["code"]["release_scope"]
    assert "excluding results/ 1,711 blobs" in d["code"]["release_scope"]
    assert "no weights/checkpoints/datasets copied" in d["code"]["release_scope"]
    assert "33 Python/6,622 lines AST-parse pass" in d["code"]["cpu_check"]
    assert "tests/test_rfid_analyze.py 8 passed in 8.48s" in d["code"]["cpu_check"]
    assert "5 other test files import torch and were NOT run" in d["code"]["cpu_check"]
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    assert audit["repo_verified"] is True and audit["repo_link"] == "https://github.com/gensyn-ai/realistic-not-reactive"
    assert audit["commit"] == COMMIT and audit["paper_tables"] == 7 and audit["paper_figures"] == 6
    assert audit["paper_license"] == "CC BY 4.0" and "MIT License" in audit["repo_license"]
    assert audit["project_page"] is None and audit["weights_verified"] is False and audit["weights_downloaded"] is False
    assert "2612.11367v1" in source and COMMIT in source
    assert "7 numbered tables/6 figures" in source and "CC BY 4.0" in abstract
    assert "未实测" in source and "未实测" in abstract
    assert "does not change" in abstract and "does not change" in source
    assert "watchlist" in abstract.lower() and "watchlist" in source.lower()
    assert COMMIT in commits and "2026-12-07T15:54:15Z" in commits
    assert "21,657,218 bytes raw" in commits and "results/ 1,711 blobs" in commits
    assert "??" not in json.dumps(d, ensure_ascii=False)

    mr = d["metrics_results"]
    assert "Traffic react 0.25/0.5/1" in mr["effect_energy_table1"]
    assert "||R||^2/||T||^2 0.75/0.83/0.90" in mr["effect_energy_table1"]
    assert "arena 0.05 [0.01,0.10], market 0.40 [0.37,0.46], traffic 0.29 [0.27,0.32]" in mr["realism_vs_reaction_table2_4"]
    assert "0.07 [-0.03,0.16] arena, 0.42 [0.34,0.49] market, 0.30 [0.19,0.39] traffic" in mr["realism_vs_reaction_table2_4"]
    assert "residual error tau arena -0.17" in mr["realism_vs_reaction_table2_4"]
    assert "Det .54/.36/3.86/1.49/1.24/.30/.50" in mr["family_capture_table5"]
    assert "RSSM .00/.00/2.54/1.02/.02/.44/.17" in mr["family_capture_table5"]
    assert "Det .57/.33/1.00/.84/.45/.15/.55" in mr["family_capture_table5"]
    assert "168/189 arena, 185/189 market, 128/189 traffic" in mr["prereg_tests_table6"]
    assert "mean alpha-beta over seeds 0.128 [0.121,0.134], 0.076 [0.066,0.087], 0.093 [0.089,0.098]" in mr["prereg_tests_table6"]
    assert "reactions dominate total-effect energy (75%-90%)" in mr["discussion_limits"]
    assert "no real-world multi-agent driving dataset/CARLA/B2D/fixed-rig6V/S5/LEAD" in mr["discussion_limits"]

    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False and comp["b2d_eval"] is False
    assert comp["carla_eval"] is False and comp["work_zone"] is False and comp["code_available"] is True
    assert comp["world_model_evaluation"] is True and comp["direct_reaction_decomposition"] is True
    assert comp["traffic_simulator"] is True and comp["reproducible_runs"] is True
    assert comp["s7_candidate"] is False
    assert "World-model evaluation methodology" in comp["blockers"][0]
    assert "Synthetic hand-written decision rules/sims" in comp["blockers"][1]
    assert "host torch missing" in comp["blockers"][2]
    assert "No CARLA/B2D/fixed-rig6V/S5/LEAD" in comp["blockers"][3]
    assert "world-model evaluation/safety watchlist" in comp["s7_role"] and "does not change" in comp["s7_role"]
    assert "no S5" in comp["s5_relation"]
    assert "未实测" in d["notes"][-1]
    assert cpu_out.strip()

    # Snapshot structure and code hygiene
    root_files = sorted(p.name for p in REPO.iterdir() if p.is_file())
    assert root_files == ["ABSTRACT.md", "FACTS.json", "SOURCE.md", "commits.txt", "cpu_check_output.txt", "repo_audit.json"], root_files
    code = REPO / "code"
    assert code.is_dir()
    assert not (code / "results").exists()
    files = sorted(p for p in code.rglob("*") if p.is_file())
    py = sorted(p for p in files if p.suffix == ".py")
    assert len(files) == 39, len(files)
    assert len(py) == 33, len(py)
    assert sum(p.stat().st_size for p in files) == 344774
    py_lines = sum(len(p.read_text(errors="ignore").splitlines()) for p in py)
    assert py_lines == 6622, py_lines
    forbidden = {".png", ".jpg", ".jpeg", ".gif", ".webp", ".mp4", ".pdf", ".npy", ".npz", ".ckpt", ".pth", ".pt", ".bin", ".safetensors", ".pyc"}
    for p in files:
        assert p.suffix.lower() not in forbidden, p
        assert "__pycache__" not in str(p) and ".pytest_cache" not in str(p), p
    for p in py:
        ast.parse(p.read_text(errors="ignore"))
    assert sorted(p.name for p in (code / "tests").glob("*.py")) == [
        "test_rfid_analyze.py", "test_rfid_arena.py", "test_rfid_harness.py",
        "test_rfid_market.py", "test_rfid_models.py", "test_rfid_traffic.py",
    ]
    assert "MIT License" in (code / "LICENSE").read_text() and "Copyright (c) 2026 Gensyn" in (code / "LICENSE").read_text()
    pp = tomllib.loads((code / "pyproject.toml").read_text())
    assert pp["project"]["name"] == "realistic-not-reactive" and pp["project"]["requires-python"] == ">=3.10"
    assert "torch>=2.8" in pp["project"]["dependencies"] and "numpy" in pp["project"]["dependencies"]
    branches = (code / "rfid/branches.py").read_text()
    assert "T = traj_f - traj_n[:, None]" in branches and "def make_branch_set" in branches and "def effect_shares" in branches
    ev = (code / "rfid/eval.py").read_text()
    assert "def effect_metrics" in ev and "def fact_nmse" in ev and "def ade" in ev and "def dist_w1" in ev
    analyze = (code / "rfid/analyze.py").read_text()
    assert 'FAMILIES = ["det", "ar", "diff", "rssm", "jepa", "jepa_idm", "ebm"]' in analyze
    assert 'DOMAINS = ["arena", "market", "traffic"]' in analyze
    assert 'REALISM = ["fact_nmse", "ade_8", "dist_w1"]' in analyze
    for fam in ["det", "ar", "diff", "rssm", "jepa", "ebm"]:
        assert (code / f"rfid/models/{fam}.py").exists()
    assert "class Arena" in (code / "mactor/env.py").read_text()
    assert (code / "DESIGN.md").stat().st_size == 11227 and (code / "PREREG.md").stat().st_size == 8862

    print("OK: Realistic but Not Reactive? paper/HTML/GitHub code contract check (CPU only).")
    print("  arXiv 2612.11367v1 (2026-12-07, cs.LG, no comments/journal ref; HTML 7 numbered tables/6 figures; PDF not downloaded; paper CC BY 4.0; John Donaghy/Gensyn)")
    print("  repo gensyn-ai/realistic-not-reactive main commit edfa27b66a21c98151a6111bb183285751719d5c (2026-12-07T15:54:15Z; MIT License Copyright (c) 2026 Gensyn); tree 1763 entries/1750 blobs/21,657,218B raw; snapshot code/ 39 selected files/344,774B (33 Python/6,622 lines) + 6 root files; results/ 1,711 blobs excluded; no weights/data")
    print("  method: three shared-noise branches F(a)/N/Z(a); T=F-N total, D=Z-N direct, R=T-D reaction; domains Arena(16 actors)/Market(10-level book)/Traffic(24 vehicles 3 lanes IDM+MOBIL); 7 families Det/AR/Diffusion/RSSM/JEPA/JEPA+IDM/EBM on entity-token transformer; 1107 models total, main grid 567 (189/domain), 256 test states, 8 plans P=4 H=16 16 samples")
    print("  results (paper HTML, 未实测): reaction share 30%-90%; Kendall tau realism vs reaction NMSE arena 0.07 [-0.03,0.16] main/0.05 pooled, market 0.42 [0.34,0.49]/0.40, traffic 0.30 [0.19,0.39]/0.29; residual tau arena -0.17/traffic -0.49; alpha>beta 168/189 arena,185/189 market,128/189 traffic; mean alpha-beta .128/.076/.093; Table 5 Arena Det .54/.36, RSSM .00/.00, EBM .11/.06, Traffic Det .57/.33; no family beats zero baseline over 16 steps in arena")
    print("  CPU checks: 33 Python/6,622 lines AST-pass; pyproject parsed; pure tests/test_rfid_analyze.py 8 passed; 5 torch-dependent test files not run (torch missing); static branch/eval/analyze/model checks pass; no GPU/model training/CARLA/data")
    print("  caveats: synthetic hand-written rules/sims; average total-effect identification only; single noise draw/state; 3 fixed domains/realism metrics; no real-world driving/CARLA/B2D/S7/S5/LEAD; world-model evaluation/safety watchlist; not S7/S5; 未实测")


if __name__ == "__main__":
    main()
