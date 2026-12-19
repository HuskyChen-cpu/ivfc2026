#!/usr/bin/env python3
"""CPU-only Trailblazer paper/HTML/curated GitHub code contract check."""
from __future__ import annotations

import ast
import collections
import json
import subprocess
import sys
import warnings

sys.dont_write_bytecode = True
from pathlib import Path

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/trailblazer")
COMMIT = "4aaa5d00ee7f8cbc0a1e6f854b9afb110093003a"


def main() -> None:
    warnings.filterwarnings("ignore", category=SyntaxWarning)
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()
    commits = (REPO / "commits.txt").read_text()
    cpu_out = (REPO / "cpu_check_output.txt").read_text()

    assert d["model"].startswith("Trailblazer")
    assert d["title"] == "Trailblazer: Speculative Trajectory Decoding for Faster Autoregressive Driving VLAs"
    assert d["arxiv"] == "2612.01806"
    assert "v1" in d["version"] and "2026-12-01" in d["version"] and "cs.RO" in d["version"]
    assert "7 pages" in d["version"] and "HTML 4 numbered tables/6 figures" in d["version"]
    assert "PDF not downloaded" in d["version"] and "arXiv nonexclusive-distrib 1.0" in d["version"]
    assert "repo NO root LICENSE" in d["version"]
    assert len(d["authors"]) == 4 and d["authors"][0] == "Haibo Hu" and d["authors"][-1] == "Chun Jason Xue"
    assert "City University of Hong Kong" in d["affiliations"]
    assert any("Mohamed bin Zayed University" in a for a in d["affiliations"])
    assert "nonexclusive-distrib 1.0" in d["license"]["paper"]
    assert "NO root LICENSE" in d["license"]["repo"] and "GitHub API None" in d["license"]["repo"]
    assert "OpenDriveVLA/OpenDriveVLA-0.5B" in d["license"]["repo"]
    assert "stanfordasl/nuscenes-waypoints-model" in d["license"]["repo"]
    assert "torch 2.5" in d["license"]["deps"] and "transformers 4.57" in d["license"]["deps"]
    assert "transformers >=5" in d["license"]["deps"] and "NVIDIA L20" in d["license"]["deps"]
    assert d["code"]["available"] is True and d["code"]["verified"] is True
    assert d["code"]["repo"] == "https://github.com/DanileHaibo/Trailblazer-AD"
    assert d["code"]["commit"] == COMMIT
    rs = d["code"]["release_scope"]
    assert COMMIT in rs and "2026-11-25T15:24:14Z" in rs and "14 commits" in rs
    assert "141 entries/128 blobs/41,437,383B" in rs
    assert "118 selected text/code files/1,137,531B" in rs and "63 Python/12,315 lines" in rs
    assert "excluded 10 blobs/40,299,852B" in rs
    assert "draft_opendrive_nusc.pt 3,139,812B" in rs and "draft_waypoints_nusc.pt 7,412,964B" in rs
    assert "27,804,310B" in rs and "teacher weights/nuScenes data not downloaded" in rs
    assert "63 Python AST pass" in d["code"]["cpu_check"]
    assert "33 JSON parse pass" in d["code"]["cpu_check"] and "3 SH bash -n pass" in d["code"]["cpu_check"]
    assert "torch missing" in d["code"]["cpu_check"] and "tests (test_accept/test_sd_baselines/test_seam)" in d["code"]["cpu_check"]
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    assert "draft_opendrive_nusc.pt" in d["weights"]["available"]
    assert "4.33/6" in d["weights"]["available"] and "4.59/6" in d["weights"]["available"]
    assert "not downloaded" in d["weights"]["available"]
    assert audit["repo_verified"] is True and audit["commit"] == COMMIT
    assert audit["paper_tables"] == 4 and audit["paper_figures"] == 6
    assert audit["paper_html_tables"] == 4 and audit["paper_html_figures"] == 6
    assert audit["paper_date"] == "2026-12-01" and audit["paper_license"] == "arXiv nonexclusive-distrib 1.0"
    assert "NO root LICENSE" in audit["repo_license"] and "GitHub API None" in audit["repo_license"]
    assert audit["weights_verified"] is False and audit["weights_downloaded"] is False
    assert audit["dataset_verified"] is False and audit["dataset_downloaded"] is False
    assert "118 files/1,137,531B" in audit["local_code_check"] and "torch missing" in audit["local_code_check"]
    assert "2612.01806v1" in source and COMMIT in source
    assert "118 selected text/code files/1,137,531B" in source
    assert "未实测" in source and "未实测" in abstract
    assert "does not change" in source.lower() and "does not change" in abstract.lower()
    assert "2026-12-01" in abstract and "nonexclusive-distrib 1.0" in abstract
    assert COMMIT in commits and "NO root LICENSE" in commits
    commit_lines = commits.split("commits (latest first):\n", 1)[1].strip().splitlines()
    assert len(commit_lines) == 14, len(commit_lines)
    assert commit_lines[0].startswith(COMMIT + " 2026-11-25T15:24:14Z")
    assert commit_lines[-1].endswith("Initial commit")

    mr = d["metrics_results"]
    assert "39.75ms" in mr["table1_cost"] and "0.83ms" in mr["table1_cost"] and "1.25ms" in mr["table1_cost"]
    assert "22.70ms" in mr["table1_cost"] and "0.05ms" in mr["table1_cost"] and "0.99ms" in mr["table1_cost"]
    assert "OpenDriveVLA .15/.32/.57/.35" in mr["table2_planning"]
    assert "1.64x E2E/2.27x decode" in mr["table2_planning"] and "draft 0.78M" in mr["table2_planning"]
    assert "R&B+Trailblazer .26/.48/.83/.53" in mr["table2_planning"]
    assert "2.73x E2E/2.89x decode" in mr["table2_planning"] and "draft 1.85M" in mr["table2_planning"]
    assert "2.17x/2.89x decoding" in mr["table2_planning"] and "2.17 vs Table II 2.27 discrepancy" in mr["table2_planning"]
    assert "Draft only .21/.70/1.04" in mr["table3_ablation"] and ".11/.277/.58" in mr["table3_ablation"]
    assert "R&B-EnCoRe Target only .23/.46/.81" in mr["table3_ablation"]
    assert "prefill 446.00" in mr["table4_breakdown"] and "total 995.66" in mr["table4_breakdown"]
    assert "prefill 74.16" in mr["table4_breakdown"] and "total 861.94" in mr["table4_breakdown"]
    assert "6015 frames" in mr["repo_live"] and "4.42/6" in mr["repo_live"] and "speedup 1.82x" in mr["repo_live"]
    assert "6017 frames" in mr["repo_live"] and "4.14/6" in mr["repo_live"] and "speedup 2.70x" in mr["repo_live"]
    assert "OD speedup 1.821" in mr["repo_live"] and "official 1610.79ms" in mr["repo_live"] and "spec 884.68ms" in mr["repo_live"]
    assert "RNB speedup 2.703" in mr["repo_live"] and "official 2385.27ms" in mr["repo_live"] and "spec 882.48ms" in mr["repo_live"]
    assert "NVIDIA L20" in mr["unified_accel"] and "TrajSpecDec (ours) 957ms/1.71x/.692" in mr["unified_accel"]
    assert "AR greedy E2E 1639ms/1.00x/ADE .691" in mr["unified_accel"]
    assert "NO root LICENSE" in mr["limits"] and "CARLA0.9.16/Bench2Drive0.0.4" in mr["limits"]
    assert "AcceptConfig dataclass defaults lon_m=0.35m/lat_m=0.20m" in d["method"]["pipeline"]
    assert "0.50m/0.30m" in d["method"]["pipeline"] and "optional heading .15rad" in d["method"]["pipeline"]
    assert "2.17x" in d["method"]["verification_note"] and "2.27x" in d["method"]["verification_note"]

    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False and comp["b2d_eval"] is False
    assert comp["carla_eval"] is False and comp["work_zone"] is False and comp["code_available"] is True
    assert comp["weights_downloaded"] is False and comp["s5_relevant"] is False and comp["s7_candidate"] is False
    assert "not CARLA0.9.16" in comp["blockers"][0]
    assert "NO root LICENSE" in comp["blockers"][1] and "no fixed-rig 6V" in comp["blockers"][1]
    assert "torch missing" in comp["blockers"][2] and "2.17x vs 2.27x" in comp["blockers"][2]
    assert "watchlist" in comp["s7_role"] and "does not change" in comp["s7_role"].lower()
    assert "watchlist only" in comp["s5_relation"].lower()
    assert "未实测" in d["notes"][-1] and "未实测" in audit["notes"]

    root_files = sorted(p.name for p in REPO.iterdir() if p.is_file())
    assert root_files == ["ABSTRACT.md", "FACTS.json", "SOURCE.md", "commits.txt", "cpu_check_output.txt", "repo_audit.json"], root_files
    code = REPO / "code"
    files = sorted(p for p in code.rglob("*") if p.is_file())
    py = sorted(p for p in files if p.suffix == ".py")
    assert len(files) == 118, len(files)
    assert len(py) == 63, len(py)
    assert sum(p.stat().st_size for p in files) == 1137531
    assert sum(len(p.read_text(encoding="utf-8-sig", errors="ignore").splitlines()) for p in files if p.suffix == ".md") > 0
    assert sum(len(p.read_text(encoding="utf-8-sig", errors="ignore").splitlines()) for p in py) == 12315
    ext = collections.Counter(p.suffix.lower() for p in files)
    assert ext[".py"] == 63 and ext[".json"] == 33 and ext[".md"] == 12
    assert ext[".tex"] == 3 and ext[".html"] == 3 and ext[".sh"] == 3 and ext[""] == 1
    forbidden = {".pt", ".pth", ".ckpt", ".safetensors", ".npy", ".npz", ".pdf", ".png", ".jpg", ".jpeg", ".gif", ".mp4", ".whl", ".pyc"}
    for p in files:
        assert p.suffix.lower() not in forbidden, p
        assert "__pycache__" not in str(p) and ".pytest_cache" not in str(p), p
    for name in ("results/live_specdec_opendrive_full_6019.json",
                 "results/live_waypoints_rnb_full_6019.json",
                 "results/live_waypoints_rnb_full_6019_rerun.json"):
        assert not (code / name).exists(), name
    assert not (code / "docs/figures").exists()
    assert [p.name for p in (code / "weights").iterdir() if p.is_file()] == ["README.md"]
    assert not list(code.rglob("LICENSE*"))
    for p in py:
        ast.parse(p.read_text(encoding="utf-8-sig"))
    jss = sorted(p for p in files if p.suffix.lower() == ".json")
    assert len(jss) == 33
    for p in jss:
        json.loads(p.read_text())
    shs = sorted(p for p in files if p.suffix.lower() == ".sh")
    assert len(shs) == 3
    for p in shs:
        subprocess.run(["bash", "-n", str(p)], check=True)

    readme = (code / "README.md").read_text()
    assert "# Trailblazer-AD" in readme and "live CUDA-sync" in readme
    assert "| 6015 | 6017 |" in readme and "| 4.42 | 4.14 |" in readme
    assert "| 1611 ms | 2385 ms |" in readme and "| 885 ms | 882 ms |" in readme
    assert "**1.82×**" in readme and "**2.70×**" in readme
    assert "draft_opendrive_nusc.pt" in readme and "draft_waypoints_nusc.pt" in readme
    assert "Use an **exclusive** free GPU for latency numbers." in readme
    assert "torch 2.5 + transformers 4.57 + llava/mmengine" in readme and "transformers >= 5" in readme
    transfer = (code / "TRANSFER_OD_RNB.md").read_text()
    assert "OpenDriveVLA-0.5B + UniAD" in transfer and "R&B-EnCoRe (Qwen3-VL-4B)" in transfer
    assert "Teacher HF weights (~1.4 GB + ~9 GB)" in transfer and "Default accept: lon 0.5 m / lat 0.3 m." in transfer
    assert "Spec L2 matches official generate by design" in transfer
    wreadme = (code / "weights/README.md").read_text()
    assert "supervised on **teacher** trajectories (never ground truth)" in wreadme
    assert "4.33 / 6 (4.11 on holdout)" in wreadme and "4.59 / 6 (3.81 on holdout)" in wreadme
    assert "Teacher HF weights are **not** in this folder" in wreadme
    accept_py = (code / "trajspec/accept.py").read_text()
    assert "class AcceptConfig" in accept_py and "lon_m: float = 0.35" in accept_py
    assert "lat_m: float = 0.20" in accept_py and "heading_rad: float = 0.15" in accept_py
    assert "use_heading: bool = False" in accept_py and "def longest_prefix_accept" in accept_py
    head_py = (code / "trajspec/draft_head.py").read_text()
    assert "EXTRA_SIZE = 16" in head_py and "class DraftHead(nn.Module)" in head_py
    assert "def bicycle_waypoints" in head_py and "horizon: int = 6" in head_py and "dt: float = 0.5" in head_py
    loop_py = (code / "trajspec/spec_loop.py").read_text()
    assert "class ARTeacher(Protocol)" in loop_py and "def speculative_trajectory" in loop_py
    assert "teacher_waypoints" in loop_py and "continue_decode" in loop_py and "seam_blend" in loop_py
    assert "baseline_decode_steps=H" in loop_py and "spec_decode_steps=spec_steps" in loop_py
    assert "test_longest_prefix_partial" in (code / "tests/test_accept.py").read_text()
    assert "test_kerv_no_serial" in (code / "tests/test_sd_baselines.py").read_text()
    assert "pytest.mark.parametrize" in (code / "tests/test_seam.py").read_text()
    for tf in ("tests/test_accept.py", "tests/test_sd_baselines.py", "tests/test_seam.py"):
        assert "import torch" in (code / tf).read_text()
    assert "refuse dual launch" in (code / "scripts/run_od_full_2gpu.sh").read_text()
    assert "OpenDriveVLA/OpenDriveVLA-0.5B" in (code / "scripts/download_teacher_weights.sh").read_text()
    assert "stanfordasl/nuscenes-waypoints-model" in (code / "scripts/download_teacher_weights.sh").read_text()
    od = json.loads((code / "results/live_od_full_6019_masked.json").read_text())
    assert od["n"] == 6015 and od["speedup"] == 1.821 and od["mean_n_accept"] == 4.416
    assert od["official_generate_ms"] == 1610.79 and od["spec_e2e_ms"] == 884.68
    assert od["teacher_l2_masked"]["l2_1s"] == 0.5848 and od["spec_l2_masked"]["l2_3s"] == 0.9782
    rnb = json.loads((code / "results/live_rnb_full_6019_masked.json").read_text())
    assert rnb["n"] == 6017 and rnb["speedup"] == 2.703 and rnb["mean_n_accept"] == 4.144
    assert rnb["official_generate_ms"] == 2385.27 and rnb["spec_e2e_ms"] == 882.48
    assert rnb["teacher_l2_masked"]["l2_1s"] == 0.2421 and rnb["spec_l2_masked"]["l2_3s"] == 0.9054
    unified = json.loads((code / "results/unified_accel_table.json").read_text())
    assert unified["device"] == "NVIDIA L20" and unified["n"] == 40 and unified["start_index"] == 1500
    assert unified["accept"] == {"lon_m": 0.5, "lat_m": 0.3}
    assert list(unified["methods"]) == ["AR greedy", "Spec-VLA (exact)", "Spec-VLA (pose-relax)",
                                       "PD-VLA (parallel)", "Pruning (oracle 25%)", "TrajSpecDec (ours)"]
    assert unified["methods"]["AR greedy"]["e2e_ms"] == 1639.06
    assert unified["methods"]["TrajSpecDec (ours)"]["e2e_ms"] == 956.69
    assert unified["methods"]["TrajSpecDec (ours)"]["speedup_e2e"] == 1.713
    assert "Vision tower runs ONCE per frame" in unified["protocol"]
    micro = json.loads((code / "results/decode_microbench.json").read_text())
    assert micro["device"] == "NVIDIA L20" and micro["prompt_len"] == 620
    assert micro["results"]["compiled_bf16"]["one_token_ms"] == 1.676
    assert "未实测" in d["notes"][-1] and cpu_out.startswith("OK:")

    print("OK: Trailblazer paper/HTML/curated GitHub code contract check (CPU only).")
    print("  arXiv 2612.01806v1 (2026-12-01, cs.RO, comments 7 pages, no journal ref, HTML 4 numbered tables/6 figures, PDF not downloaded, paper arXiv nonexclusive-distrib 1.0; 4 authors Haibo Hu/Lianming Huang/Qiao Li/Chun Jason Xue; City University of Hong Kong/MBZUAI)")
    print("  repo DanileHaibo/Trailblazer-AD main commit 4aaa5d00ee7f8cbc0a1e6f854b9afb110093003a (2026-11-25T15:24:14Z; created 2026-11-17; API size 34,250KB; 0 stars/0 forks; NO root LICENSE/GitHub API None; tree 141 entries/128 blobs/41,437,383B raw; curated snapshot 6 root files + code/ 118 files/1,137,531B (63 Python/12,315 lines; 33 JSON/12 MD/3 TEX/3 HTML/3 SH/1 no-ext=.gitignore) excluding 10 blobs/40,299,852B = 2 draft-head .pt weights 10,552,776B + 1 PNG 1,171,126B + 4 JPG 771,640B + 3 huge live JSON 27,804,310B; teacher HF weights/nuScenes data not downloaded)")
    print("  method: frozen autoregressive driving VLA + residual-MLP draft head reusing multimodal prefill + 16-d ego features + bicycle prior emits 6 waypoints (3s/0.5s); supervised on frozen target top-1 token trajectories; one parallel teacher-forced verify pass + metric-waypoint geometric prefix acceptance (AcceptConfig code defaults lon .35m/lat .20m, paper/live default .50m/.30m, optional heading .15rad) + target AR suffix continuation; shared prefill; evaluated OpenDriveVLA-0.5B (Qwen2.5-0.5B+UniAD) and R&B-EnCoRe trajectory-only (Qwen3-VL-4B) on nuScenes val")
    print("  results (paper/repo, 未实测): Table I parallel forward 39.75/22.70ms + conversion .83/.05ms vs one-shot MLP 1.25/.99ms; Table II OpenDrive .15/.32/.57/.35 -> .18/.34/.58/.37 L2, col .12->.14%, E2E 1640->996ms/decode 1194->525ms, 1.64x/2.27x, draft .78M; R&B .25/.47/.83/.52 -> .26/.48/.83/.53, col .23->.24%, E2E 2349->862ms/decode 2275->788ms, 2.73x/2.89x, draft 1.85M; abstract 2.17x/2.89x decode & 1.65x/2.73x E2E (2.17 vs Table II 2.27 discrepancy); Table IV prefill unchanged 446/74.16ms, AR/tail dominant; repo README live CUDA-sync OpenDrive 6015 frames accept 4.42/6 1611->885ms 1.82x masked L2 .58/.82/.96 vs .61/.84/.98, R&B 6017 frames 4.14/6 2385->882ms 2.70x .24/.49/.84 vs .27/.53/.91; unified L20 n40 TrajSpecDec 957ms/1.71x/ADE .692 vs AR 1639ms/1.00/.691")
    print("  CPU checks: 63 Python AST pass, 33 JSON parse pass, 3 SH bash -n pass; static README/TRANSFER/weights README/trajspec AcceptConfig/DraftHead/spec_loop/tests/scripts/results masked+unified JSON checks; torch missing (pytest installed, tests require torch) so test_accept/test_sd_baselines/test_seam and trajspec imports not run; no GPU/CUDA/teacher weights/nuScenes data/CARLA; no __pycache__/.pyc")
    print("  caveats: nuScenes val open-loop 6-waypoint 3s on two frozen textual-waypoint drivers only; NO root LICENSE (GitHub API None; draft .pt weights excluded/not downloaded, teacher weights gated ~10GB); prefill unchanged and target continuation dominate residual cost; slight L2/collision regression; paper abstract/table discrepancy and repo live numbers differ; CUDA-sync exclusive GPU latency (unified L20) not 3090; no CARLA0.9.16/B2D0.0.4/fixed-rig6V/LiDAR/radar/S5 runtime/LEAD; S7/S5 VLA inference-latency watchlist; not deployable policy/teacher; does not change AlignDrive->SparseDriveV2->HiP-AD order, SafeDriveVLA fallback, or S5 LEAD/CaRL teacher route; 未实测")


if __name__ == "__main__":
    main()
