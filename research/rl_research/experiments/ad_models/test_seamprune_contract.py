#!/usr/bin/env python3
"""CPU-only SeamPrune paper/HTML v1/project-page/curated GitHub code contract check."""
from __future__ import annotations

import ast
import collections
import json
import os
import subprocess
import sys
import warnings

sys.dont_write_bytecode = True
from pathlib import Path

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/seamprune")
COMMIT = "a2571934e101c9b4867c6c3523d7a8c6b01225c5"


def main() -> None:
    warnings.filterwarnings("ignore", category=SyntaxWarning)
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()
    commits = (REPO / "commits.txt").read_text()
    cpu_out = (REPO / "cpu_check_output.txt").read_text()

    assert d["model"].startswith("SeamPrune")
    assert d["title"] == "SeamPrune: One Visual-Token Pruner for Any Driving VLA"
    assert d["arxiv"] == "2612.25979"
    assert "v1" in d["version"] and "2026-12-16" in d["version"] and "cs.CV" in d["version"] and "cs.AI" in d["version"]
    assert "Project page and code" in d["version"] and "HTML 5 figures/4 tables" in d["version"]
    assert "PDF not downloaded" in d["version"] and "arXiv nonexclusive-distrib 1.0" in d["version"]
    assert "MIT LICENSE 1,244B" in d["version"] and "Other/NOASSERTION" in d["version"]
    assert len(d["authors"]) == 5 and d["authors"] == ["Jiayan Deng", "Zhengnan Deng", "Peng Xu", "Pei Long", "Shaohua Wan"]
    assert any("University of Electronic Science and Technology of China" in a for a in d["affiliations"])
    assert d["project_page"].startswith("https://yanyeoo.github.io/") and "no checkpoint/weights link" in d["project_page"]
    assert "arXiv nonexclusive-distrib 1.0" in d["license"]["paper"]
    lic = d["license"]["repo"]
    assert "MIT LICENSE 1,244B" in lic and "Other/NOASSERTION" in lic and "not distributed" in lic.lower()
    deps = d["license"]["deps"]
    assert "torch>=2.4" in deps and "numpy>=1.26" in deps and "pandas>=2.0" in deps and "Pillow>=10.0" in deps
    assert "ReCogDrive" in deps and "NAVSIM" in deps and "torch missing" in deps
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    w = d["weights"]["available"]
    assert "No weights/checkpoints/data in repo" in w and "18,561-parameter" in w and "90KB" in w
    assert "does not ship trained scorers" in w and "training-free selectors" in w
    assert d["code"]["available"] is True and d["code"]["verified"] is True
    assert d["code"]["repo"] == "https://github.com/Yanyeoo/SeamPrune" and d["code"]["commit"] == COMMIT
    rs = d["code"]["release_scope"]
    assert COMMIT in rs and "2026-12-17T06:10:24Z" in rs and "created 2026-12-07T02:55:25Z" in rs
    assert "pushed 2026-12-17T06:10:26Z" in rs and "API size 357KB" in rs and "1 star/0 forks" in rs
    assert "5 commits" in rs and "0 releases" in rs and "tree 34 entries/25 blobs/396,900B raw" in rs
    assert "curated snapshot 6 root files + code/ 21 files/52,815B" in rs and "10 Python/690 lines" in rs
    assert "excluded 4 docs images/SVG 344,085B" in rs and "teaser.png 329,446B" in rs
    cc = d["code"]["cpu_check"]
    assert "10 Python AST (690 lines), 3 SH bash -n" in cc
    assert "RELEASE CHECK OK: no training artefacts, weights, data or internal paths" in cc
    assert "torch/training code/scorer checkpoint" in cc and "no GPU/NAVSIM/CARLA" in cc

    assert audit["arxiv"] == "2612.25979v1" and audit["paper_date"] == "2026-12-16"
    assert audit["paper_tables"] == 4 and audit["paper_figures"] == 5
    assert audit["paper_html_tables"] == 4 and audit["paper_html_figures"] == 5
    assert audit["paper_license"] == "arXiv nonexclusive-distrib 1.0"
    assert "Project page and code" in audit["paper_venue"] and audit["authors"] == d["authors"]
    assert audit["project_page"].startswith("https://yanyeoo.github.io/")
    assert audit["repo_link"] == d["code"]["repo"] and audit["repo_verified"] is True and audit["commit"] == COMMIT
    assert "MIT LICENSE 1,244B" in audit["repo_license"] and "no weights/data" in audit["repo_license"]
    assert audit["weights_verified"] is False and audit["weights_downloaded"] is False
    assert audit["dataset_verified"] is False and audit["dataset_downloaded"] is False
    lc = audit["local_code_check"]
    assert "21 files/52,815B" in lc and "10 Python/690 lines" in lc and "344,085B" in lc
    assert "torch missing" in lc and "no GPU/NAVSIM/CARLA" in lc
    assert "2612.25979v1" in source and "2612.25979" in abstract
    assert "未实测" in source and "未实测" in abstract and "未实测" in audit["notes"]
    assert d["unmeasured"] == "未实测" and any("未实测" in n for n in d["notes"])
    assert "does not change" in source.lower() and "does not change" in abstract.lower()
    assert COMMIT in commits and "MIT LICENSE 1,244B" in commits
    assert "34 entries / 25 blobs / 396,900 bytes raw" in commits
    assert "21 selected text/code files / 52,815 bytes" in commits
    assert commits.count("2026-12-17T06:10:24Z Label the paper link as arXiv") == 1
    assert "e80cede9f17183f843052fb15302857f9c806ff0 2026-12-07T02:00:22Z Initial SeamPrune inference and evaluation release" in commits

    pipe = d["method"]["pipeline"]
    assert "vision-language seam" in pipe and "14 width-free" in pipe and "11-d" in pipe
    assert "18,561 params" in pipe and "56->64->5" in pipe and "layer-12" in pipe
    assert "ListNet" in pipe and "strip compaction" in pipe and "(t,h,w)" in pipe
    assert "ReCogDrive-8B" in pipe and "AutoVLA-3B" in pipe and "Bench2Drive" in pipe

    mr = d["metrics_results"]
    assert "NAVSIM navtest all 11,576" in mr["dataset"] and "Bench2Drive" in mr["dataset"]
    assert "135 should-fire onsets +170 quiet" in mr["dataset"] and "no local GPU/CARLA" in mr["dataset"]
    assert "SeamPrune 14-d -0.06@50% / -0.05@70%" in mr["table2_main"]
    assert "469.4/483.9ms (1.27x)" in mr["table2_main"] and "411.1/439.3ms (1.45x)" in mr["table2_main"]
    assert "Random -5.08 / -10.34" in mr["table2_main"] and "FastV@L2 +0.07 / -0.11" in mr["table2_main"]
    assert "3B -0.62" in mr["table2_main"] and "2B -0.09" in mr["table2_main"]
    assert "driving Delta +8.5 [-10.2,+27.1]" in mr["table3_closed_loop"]
    assert "completion +39.4 [+4.3,+74.6]" in mr["table3_closed_loop"] and "penalty -0.05" in mr["table3_closed_loop"]
    assert "No pruning 83.0%" in mr["table4_games"] and "Driving 14-d 88.1%" in mr["table4_games"]
    assert "FastV@L2 coord kept 39.3%" in mr["table4_games"] and "23 vs 18 kills/round" in mr["table4_games"]
    lim = mr["limitations"]
    assert "0.06 PDMS loss not lossless" in lim and "fixed k=0.5" in lim and "budget head inert" in lim
    assert "40 pre-registered routes" in lim and "driving-score CI contains zero" in lim
    assert "training code/distillation targets/scoring-head fitting/model weights" in lim
    assert "no CARLA0.9.16/B2D0.0.4" in lim

    ca = d["code_audit"]
    assert "GitHub Yanyeoo/SeamPrune main commit" in ca["repo_check"] and "a2571934" in ca["repo_check"]
    assert "Snapshot 6 root files + code/ 21 files/52,815B" in ca["contents"] and "344,085B" in ca["contents"]
    assert "no weights/checkpoints/data" in ca["contents"] and "training/scorer" in ca["contents"]
    assert "prune_tokens" in ca["code_structure"] and "stprune_selector.py" in ca["code_structure"]
    assert "SEAM_HOOK.md" in ca["code_structure"] and "does not ship trained scorers" in ca["code_structure"]
    assert "REPRODUCIBILITY.md" in ca["code_structure"] and "not distributed" in ca["code_structure"]
    assert "tools/check_release.py" in ca["code_structure"] and "test_selectors.py" in ca["code_structure"]
    assert "10 Python AST (690 lines), 3 SH bash -n pass" in ca["tests_runtime"]
    assert "RELEASE CHECK OK" in ca["tests_runtime"] and "torch missing" in ca["tests_runtime"]
    assert "MIT LICENSE 1,244B" in ca["license_note"] and "Other/NOASSERTION" in ca["license_note"]

    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False and comp["b2d_eval"] is False
    assert comp["carla_eval"] is False and comp["work_zone"] is False and comp["code_available"] is True
    assert comp["weights_downloaded"] is False and comp["s5_relevant"] is False and comp["s7_candidate"] is False
    assert "No trained SeamPrune scorer checkpoint" in comp["blockers"][0]
    assert "not CARLA0.9.16/Bench2Drive0.0.4" in comp["blockers"][1]
    assert "fixed k=0.5 budget head inert" in comp["blockers"][2]
    assert "40 pre-registered routes" in comp["blockers"][3]
    assert "watchlist only" in comp["s7_role"].lower() and "does not change" in comp["s7_role"].lower()
    assert "watchlist only" in comp["s5_relation"].lower()

    root_files = sorted(p.name for p in REPO.iterdir() if p.is_file())
    assert root_files == ["ABSTRACT.md", "FACTS.json", "SOURCE.md", "commits.txt", "cpu_check_output.txt", "repo_audit.json"], root_files
    assert sorted(p.name for p in REPO.iterdir()) == sorted(root_files + ["code"])
    code = REPO / "code"
    files = sorted(p for p in code.rglob("*") if p.is_file())
    py = sorted(p for p in files if p.suffix == ".py")
    assert len(files) == 21 and len(py) == 10
    assert sum(p.stat().st_size for p in files) == 52815
    assert sum(len(p.read_text(encoding="utf-8", errors="ignore").splitlines()) for p in py) == 690
    ext = collections.Counter(p.suffix.lower() if p.suffix else p.name for p in files)
    assert ext[".py"] == 10 and ext[".md"] == 4 and ext[".sh"] == 3 and ext[".txt"] == 1
    assert ext[".example"] == 1 and ext[".gitignore"] == 1 and ext["LICENSE"] == 1
    forbidden = {".png", ".jpg", ".jpeg", ".gif", ".webp", ".svg", ".pdf", ".mp4", ".pt", ".pth", ".ckpt", ".safetensors", ".npy", ".npz", ".pkl", ".pickle", ".whl", ".pyc", ".bin", ".zip"}
    for p in files:
        assert p.suffix.lower() not in forbidden, p
        assert "__pycache__" not in str(p) and ".pytest_cache" not in str(p), p
        assert "docs" not in p.relative_to(code).parts, p
    for p in py:
        ast.parse(p.read_text(encoding="utf-8", errors="ignore"))
    shs = sorted(p for p in files if p.suffix == ".sh")
    assert len(shs) == 3
    for p in shs:
        subprocess.run(["bash", "-n", str(p)], check=True)
    readme = (code / "README.md").read_text(encoding="utf-8")
    assert "SeamPrune" in readme and "18,561-parameter" in readme and "14 width-free" in readme
    assert "What is NOT included" in readme
    assert "any training script or training configuration" in readme and "scorer / backbone" in readme
    hook = (code / "inference" / "SEAM_HOOK.md").read_text(encoding="utf-8")
    assert "after the vision projector, before decoder layer 1" in hook
    assert "does not ship trained scorers" in hook and "Strip compaction" in hook and "(t,h,w)" in hook
    repro = (code / "protocol" / "REPRODUCIBILITY.md").read_text(encoding="utf-8")
    assert "ReCogDrive-8B" in repro and "18,561 parameters" in repro and "22,534 parameters / 90 KB" in repro
    assert "not" in repro and "distributed" in repro and "Not reproducible from this repository" in repro
    paired = (code / "protocol" / "PAIRED_EVAL.md").read_text(encoding="utf-8")
    assert "This repository ships no trained scorer" in paired and "strip compaction" in paired.lower()
    assert "vlmpruner" in paired and "stprune" in paired and "seam-adapted" in paired.lower()
    lic_txt = (code / "LICENSE").read_text(encoding="utf-8")
    assert "MIT License" in lic_txt and "Copyright (c) 2026 The SeamPrune authors" in lic_txt
    assert "NOT distributed here" in lic_txt
    req = (code / "requirements.txt").read_text(encoding="utf-8")
    assert "torch>=2.4" in req and "numpy>=1.26" in req and "pandas>=2.0" in req and "Pillow>=10.0" in req
    seam_py = (code / "inference" / "seam_prune.py").read_text(encoding="utf-8")
    assert "def prune_tokens(" in seam_py and "keep_ratio: float = 0.5" in seam_py and 'selector: str = "divprune"' in seam_py
    assert '"divprune": divprune_select' in seam_py and '"otprune": otprune_select' in seam_py
    assert '"vlmpruner": vlmpruner_select' in seam_py and '"stprune": stprune_select' in seam_py
    assert "random" in seam_py and "torch.Generator().manual_seed(seed)" in seam_py
    stp = (code / "inference" / "selectors" / "stprune_selector.py").read_text(encoding="utf-8")
    assert "seam-adapted" in stp and "STPRUNE_VIEWS" in stp and "def stprune_select" in stp
    test_sel = (code / "tests" / "test_selectors.py").read_text(encoding="utf-8")
    assert "128, 32" in test_sel and "random" in test_sel and "divprune" in test_sel and "otprune" in test_sel and "vlmpruner" in test_sel and "stprune" in test_sel
    assert "for kr in (0.5, 0.25, 1.0)" in test_sel
    env_ex = (code / "configs" / "env.example").read_text(encoding="utf-8")
    assert "RECOGDRIVE_ROOT" in env_ex and "MODEL_ROOT" in env_ex and "METRIC_CACHE" in env_ex
    assert "NUPLAN_MAPS_ROOT" in env_ex and "OPENSCENE_DATA_ROOT" in env_ex
    eval_sh = (code / "eval" / "navsim" / "eval_rc_prune.sh").read_text(encoding="utf-8")
    assert 'KR=${KR:-0.5}' in eval_sh and 'SEL=${SEL:-random}' in eval_sh and 'PAD=${PAD:-strip}' in eval_sh
    assert "agent=recogdrive_prune_agent" in eval_sh and "agent.keep_ratio=$KR" in eval_sh
    recog = (code / "eval" / "navsim" / "eval_recogdrive.sh").read_text(encoding="utf-8")
    assert "ReCogDrive-VLM-8B" in recog and "ReCogDrive-8B-RL/ReCogDrive_Diffusion_Planner_8B_RL.ckpt" in recog
    assert "run_pdm_score_recogdrive.py" in recog and "agent.cam_type=single" in recog
    wave = (code / "eval" / "navsim" / "wave_rc_pair2.sh").read_text(encoding="utf-8")
    assert '"np|1.0|random|official|12"' in wave and '"dp50|0.5|divprune|strip|12"' in wave
    assert '"ot50|0.5|otprune|strip|12"' in wave and '"vlm50|0.5|vlmpruner|strip|12"' in wave and '"st50|0.5|stprune|strip|12"' in wave
    stats = (code / "eval" / "navsim" / "rc_pair_stats.py").read_text(encoding="utf-8")
    assert "se = diff.std(ddof=1) / np.sqrt(len(diff))" in stats and "ci95" in stats and 'if "np" not in arms' in stats
    check = subprocess.run([sys.executable, str(code / "tools" / "check_release.py")], capture_output=True, text=True, env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"})
    assert check.returncode == 0 and check.stdout.strip() == "RELEASE CHECK OK: no training artefacts, weights, data or internal paths", (check.returncode, check.stdout, check.stderr)

    lines = [
        "OK: SeamPrune paper/HTML v1/project-page/curated GitHub code contract check (CPU only).",
        "  arXiv 2612.25979v1 (2026-12-16, cs.CV+cs.AI, comments Project page and code, no journal ref, HTML 5 figures/4 tables, PDF not downloaded, paper arXiv nonexclusive-distrib 1.0; 5 authors Jiayan Deng/Zhengnan Deng/Peng Xu/Pei Long/Shaohua Wan; University of Electronic Science and Technology of China; project page https://yanyeoo.github.io/; code link https://github.com/Yanyeoo/SeamPrune)",
        "  repo Yanyeoo/SeamPrune main commit a2571934e101c9b4867c6c3523d7a8c6b01225c5 (2026-12-17T06:10:24Z 'Label the paper link as arXiv'; created 2026-12-07T02:55:25Z; pushed 2026-12-17T06:10:26Z; API 357KB; 1 star/0 forks; 5 commits; 0 releases; MIT LICENSE 1,244B + third-party note; GitHub API Other/NOASSERTION; tree 34 entries/25 blobs/396,900B raw; curated snapshot 6 root + code/ 21 files/52,815B (10 Python/690 lines; 4 MD; 3 SH; 1 TXT; 1 .example; .gitignore+LICENSE); excluded 4 docs images/SVG 344,085B; no trained scorer/checkpoint/training code/weights/data)",
        "  method: vision-language seam token pruning before decoder layer1; 14 width-free stats (layout/redundancy/distinctiveness; 11-d masked single-frame variant); 18,561-param 14->128->128->1 MLP (stored 22,534 params/90KB with inert 56->64->5 budget head) distilled from layer-12 attention; ListNet+top-half binary; strip compaction preserving (t,h,w) on mRoPE; fixed k=.5; ReCogDrive-8B/2B/AutoVLA-3B; Bench2Drive 40 routes; 3 first-person games",
        "  results (paper HTML v1, 未实测): Table2 NAVSIM 11,576 SeamPrune -0.06@50%/-0.05@70% CI include zero, 2B -0.09, 3B -0.62, latency 469.4/483.9ms 1.27x and 411.1/439.3ms 1.45x vs 597.9/630.8ms; random -5.08/-10.34, FastV@L2 +.07/-.11 p95 916/1043ms; Table3 Bench2Drive 40 routes driving +8.5 CI[-10.2,+27.1], completion +39.4 [+4.3,+74.6], penalty -0.05 [-.23,.12]; Table4 games driving 14-d 88.1% vs no-prune 83.0% vs FastV 39.3%, game-distilled 8.1%, 5x5-min CS2 23 vs 18 kills/round",
        "  CPU checks: 10 Python AST (690 lines), 3 SH bash -n, tools/check_release.py PASS 'RELEASE CHECK OK: no training artefacts, weights, data or internal paths'; no trained scorer/MLP code/checkpoint/training code in repo; torch missing so selector tests/NAVSIM eval not run; no GPU/NAVSIM/CARLA; no __pycache__/.pyc",
        "  caveats: paper/README 18,561-param MLP/90KB scorer not shipped; repo only training-free selectors (divprune/otprune/seam-adapted vlmpruner/stprune) + paired-eval harness; training code/distillation targets/scoring fits/weights/caches/game frames/videos/ledgers not distributed; external ReCogDrive-VLM/planner checkpoints, NAVSIM/NAVSIM-v2/OpenScene/nuPlan data not downloaded; fixed token layout/widths 1536-3584, 11-d single-frame, k=.5 budget head inert; closed-loop 40 routes zero-transfer low absolute score/driving CI includes zero; not CARLA0.9.16/B2D0.0.4/fixed-rig6V/LiDAR/radar/S5/LEAD; S7/S5 VLA token-pruning/evaluation-protocol watchlist; not deployable policy/teacher; does not change AlignDrive->SparseDriveV2->HiP-AD order, SafeDriveVLA fallback, or S5 LEAD/CaRL teacher route; 未实测",
    ]
    expected_out = "\n".join(lines) + "\n"
    print("\n".join(lines))
    assert cpu_out == expected_out, "cpu_check_output.txt must exactly match captured test stdout"


if __name__ == "__main__":
    main()
