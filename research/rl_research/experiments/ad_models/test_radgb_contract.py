#!/usr/bin/env python3
"""CPU-only RadGB paper/HTML v1/project-page/GitHub code snapshot contract check."""
from __future__ import annotations

import json
import sys
import warnings

sys.dont_write_bytecode = True
from pathlib import Path

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/radgb")


def main() -> None:
    warnings.filterwarnings("ignore", category=SyntaxWarning)
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()
    commits = (REPO / "commits.txt").read_text()
    cpu = (REPO / "cpu_check_output.txt").read_text()

    assert d["model"].startswith("RadGB (Joint Radar-RGB Driving Video Generation, Rain or Shine")
    assert d["title"] == "RadGB: Joint Radar-RGB Driving Video Generation, Rain or Shine"
    assert d["arxiv"] == "2612.05501"
    ver = d["version"]
    assert "v1" in ver and "2026-12-03" in ver and "cs.CV" in ver
    assert "Project page: this https URL Code: this https URL" in ver
    assert "HTML 4 tables/7 figures" in ver and "PDF not downloaded" in ver
    assert "arXiv nonexclusive-distrib 1.0" in ver and "project page https://radgb.github.io HTTP 200" in ver
    assert "HF checkpoint link unverified/not downloaded" in ver
    assert d["authors"] == ["Merav Keidar", "Tzofi Klinghoffer", "Tomer Borreda", "Or Litany"]
    aff = " ".join(d["affiliations"])
    assert "1 Technion; 2 MIT; 3 NVIDIA" in aff and "equal contribution" in aff and "HTML does not print emails" in aff
    pp = d["project_page"]
    assert "https://radgb.github.io" in pp and "HTTP 200" in pp and "https://github.com/RadGB/RadGB" in pp
    assert "no weights download" in pp
    assert "arXiv nonexclusive-distrib 1.0" in d["license"]["paper"]
    lic = d["license"]["repo"]
    assert "Apache-2.0" in lic and "LICENSE 11,358B" in lic and "NOTICE 446B" in lic
    assert "SANA-Video git submodule Apache-2.0" in lic and "f9178744c096dcf2a2ea773da183e341bcbeb044" in lic
    assert "empty submodule dir, no files in tarball/snapshot" in lic and "RadarGen" in lic
    deps = d["license"]["deps"]
    assert "requirements.txt 12 pinned entries" in deps and "numpy==2.4.6" in deps and "pytorch-fid==0.3.0" in deps
    assert "Python 3.11" in deps and "CUDA 12.8" in deps and "H200/L40" in deps
    assert "third_party/Sana submodule missing" in deps and "local host Python 3.14.6" in deps
    assert "lacks torch/diffusers/safetensors/pyrallis/truckscenes/nuscenes/pyquaternion/pypcd4/pytorch_fid" in deps
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    w = d["weights"]["available"]
    assert "No weights in GitHub repo" in w and "https://huggingface.co/RadGB/RadGB" in w
    assert "nuScenes checkpoint will be released soon" in w and "HF API timed out" in w and "no weights downloaded" in w
    assert d["code"]["available"] is True and d["code"]["verified"] is True
    assert d["code"]["repo"] == "https://github.com/RadGB/RadGB"
    assert d["code"]["commit"] == "91f38bf81c77381165d62199e84342b513ac7125"
    rs = d["code"]["release_scope"]
    assert "RadGB/RadGB main commit 91f38bf81c77381165d62199e84342b513ac7125" in rs
    assert "4 commits; 0 releases/0 tags" in rs and "Apache-2.0 LICENSE 11,358B + NOTICE 446B" in rs
    assert "code/ 28 files/538,718B" in rs and "20 Python/2,483 lines" in rs and "2 PNG assets 385,062B" in rs
    assert "no third_party/Sana code" in rs and "no weights/data in repo" in rs
    cc = d["code"]["cpu_check"]
    assert "20/20 Python AST OK" in cc and "12 pinned requirements" in cc
    assert "mu-law encode/decode roundtrip max_abs_err=3.553e-15" in cc
    assert "no torch/SANA/GPU/TruckScenes/nuScenes/weights/data run" in cc
    assert "no __pycache__/.pyc/.pytest_cache" in cc

    assert audit["arxiv"] == "2612.05501v1" and audit["paper_date"] == "2026-12-03"
    assert audit["paper_tables"] == 4 and audit["paper_figures"] == 7
    assert audit["paper_html_tables"] == 4 and audit["paper_html_figures"] == 7
    assert audit["paper_license"] == "arXiv nonexclusive-distrib 1.0"
    assert "Project page" in audit["paper_comments"] and "Code" in audit["paper_comments"]
    assert audit["authors"] == d["authors"] and "Technion" in " ".join(audit["affiliations"])
    assert audit["repo_link"] == "https://github.com/RadGB/RadGB" and audit["repo_verified"] is True
    assert audit["commit"] == "91f38bf81c77381165d62199e84342b513ac7125"
    assert "Apache-2.0" in audit["repo_license"] and "SANA-Video submodule" in audit["repo_license"]
    assert audit["weights_verified"] is False and audit["weights_downloaded"] is False
    assert audit["dataset_verified"] is False and audit["dataset_downloaded"] is False
    lc = audit["local_code_check"]
    assert "20/20 Python AST" in lc and "mu-law roundtrip 3.553e-15" in lc and "28 code files/538,718B" in lc
    assert "test_radgb_contract.py passes" in lc
    assert "2612.05501v1" in source and "2612.05501" in abstract
    assert "未实测" in source and "未实测" in abstract and "未实测" in audit["notes"]
    assert d["unmeasured"] == "未实测" and any("未实测" in n for n in d["notes"])
    assert "does not change" in source.lower() and "does not change" in abstract.lower()
    assert "README: checkpoint link" in commits and "RadGB code" in commits and "0 releases/0 tags" in commits
    assert "third_party/Sana" in commits and "f9178744c096dcf2a2ea773da183e341bcbeb044" in commits
    assert "code snapshot: 28 files, 538718 bytes; 20 Python/2483 lines; 0 shell; 0 YAML" in cpu
    assert "AST parse: 20/20 OK" in cpu and "requirements: 12 pinned entries" in cpu
    assert "mu-law encode/decode roundtrip max_abs_err=3.553e-15 PASS" in cpu
    assert "not run: torch/diffusers/SANA-Video model" in cpu and "no __pycache__/.pyc/.pytest_cache" in cpu

    pipe = d["method"]["pipeline"]
    assert "single SANA-Video 2B 480p diffusion transformer" in pipe
    assert "three BEV maps (density, RCS, Doppler)" in pipe and "832x832" in pipe and "60x104 latent stream" in pipe
    assert "ground-relative Doppler" in pipe and "mu-law coding with mu=20" in pipe
    assert "Wan2.1 VAE" in pipe and "RadGB_2000M_P2_D20" in pipe and "depth 20, hidden 2240, 20 heads" in pipe
    assert "AzRoPE" in pipe and "linear attention across all streams/frames" in pipe
    assert "camera_to_radar prob 0.15" in pipe and "frame0 drop 0.15" in pipe
    assert "80k updates" in pipe and "effective batch 16 clips" in pipe and "~74 h on 8x NVIDIA H200" in pipe
    assert "Euler 50 steps, flow shift 8.0, text CFG 6.0" in pipe
    assert "5 IRL1 iterations, 3000 FISTA iterations" in pipe and "BEV without elevation" in pipe
    ev = d["method"]["evaluation"]
    assert "5,749 clips from 523 scenes" in ev and "825 clips from 75 scenes" in ev
    assert "17 frames at 10 Hz" in ev and "SANA-Video fine-tuned" in ev and "RadarGen" in ev
    assert "scene editing on 150 validation clips" in ev and "nuScenes supplement" in ev

    mr = d["metrics_results"]
    assert "8xH200 ~74 h training" in mr["dataset"] and "未实测" in mr["dataset"]
    t1 = mr["table1_joint"]
    assert "RadGB 1.378/0.405/0.341/0.932/0.639/0.091/0.179/0.089/0.126/0.129/11.4/131.8" in t1
    assert "S->RG+ 1.656/0.329/0.175/0.872/0.594/0.174/1.338/0.604/0.515/0.815/11.1/122.8" in t1
    assert "No images: RadGB 2.112/0.282/0.227/0.924/0.628/0.242/0.259/0.077/0.197/0.127/25.5/282.7" in t1
    assert "S->RG 2.247/0.229/0.117/0.650/0.483/0.291/1.440/0.621/0.514/0.882/33.3/385.1" in t1
    assert "21 of 24 comparisons" in t1
    t2 = mr["table2_downstream"]
    assert "Real=100 is 0.484 radar/0.285 camera/0.558 fusion/0.290 detection agreement" in t2
    assert "RadGB 76/71/74/68" in t2 and "RadGB 71/46/65/41" in t2 and "RadGB 75/--/80/85" in t2
    assert "RG(4 cameras) 26/--/34/63" in t2 and "RadGB 8/--/15/22" in t2
    t3 = mr["table3_camera_to_radar"]
    assert "RadGB 1.384/0.405/0.341/0.932/0.636/0.088/0.186/0.089/0.126/0.130" in t3
    assert "RG+ 1.575/0.346/0.185/0.884/0.595/0.164/1.284/0.603/0.519/0.796" in t3
    t4 = mr["table4_ablation"]
    assert "Ours 1.420/0.333/0.928/0.162" in t4 and "raw Doppler 1.429/0.307/0.934/0.455" in t4
    assert "w/o mu-law 1.393/0.337/0.934/0.331" in t4 and "Ours as cascade 1.456*/0.326*/0.926/0.164" in t4
    assert "Radar only: pretrained init 2.017/0.225/0.918/0.218 vs random init 2.004/0.179/0.918/0.450" in t4
    assert "0.567->0.614" in t4 and "0.542->0.610" in t4
    pv = mr["poor_visibility"]
    assert "77% of real" in pv and "36%->24%" in pv and "76%->70%" in pv and "45%->29%" in pv
    assert "RadGB 10%->5%, RG 18%->10%" in pv
    app = mr["applications"]
    assert "added car detected 59% of its boxes vs 1%" in app and "braking car at new position 80% vs 1%" in app
    assert "deleted car 0% after removal vs 69% before" in app and "radar mAP 26.4->30.9%" in app
    assert "Doppler MMD 0.658 vs 4.061" in app and "72% vs 33%" in app
    lim = mr["limitations"]
    assert "single front-left camera video and radar within its FOV" in lim and "BEV without measured elevation" in lim
    assert "fewer objects than RadarGen" in lim and "SANA submodule empty" in lim
    assert "HF checkpoint link API timed out/unverified" in lim and "no CARLA 0.9.15/0.9.16/Bench2Drive/fixed-rig 6V/S5/LEAD" in lim
    assert "未实测" in lim

    ca = d["code_audit"]
    assert "Verified public GitHub repo RadGB/RadGB" in ca["repo_check"] and "Apache-2.0 LICENSE 11,358B + NOTICE 446B" in ca["repo_check"]
    assert "4 commits; 0 releases/0 tags" in ca["repo_check"] and "HF checkpoint link" in ca["repo_check"]
    assert "code/ 28 files/538,718B" in ca["contents"] and "no third_party/Sana code" in ca["contents"]
    assert "pure-numpy radgb.radar smoke with torch stub PASS" in ca["tests_runtime"]
    assert "mu-law roundtrip max_abs_err=3.553e-15" in ca["tests_runtime"] and "no __pycache__/.pyc/.pytest_cache" in ca["tests_runtime"]
    assert "Paper arXiv nonexclusive-distrib 1.0; repo Apache-2.0 + NOTICE" in ca["license_note"]

    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False and comp["b2d_eval"] is False
    assert comp["carla_eval"] is False and comp["work_zone"] is False and comp["code_available"] is True
    assert comp["weights_downloaded"] is False and comp["s5_relevant"] is False and comp["s7_candidate"] is False
    assert "SANA-Video 2B submodule third_party/Sana empty" in comp["blockers"][0]
    assert "Python 3.11/CUDA 12.8" in comp["blockers"][0] and "H200/L40" in comp["blockers"][0]
    assert "HF checkpoint (radgb.pt) API timed out/unverified" in comp["blockers"][1]
    assert "one front-left camera 400x832 + three BEV radar maps" in comp["blockers"][2]
    assert "without elevation up to 50 m" in comp["blockers"][2] and "not S7 fixed-rig 6V+5 radar/LiDAR" in comp["blockers"][2]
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
    assert len(code_files) == 28 and sum(p.stat().st_size for p in code_files) == 538718
    assert (code / "LICENSE").stat().st_size == 11358 and (code / "NOTICE").stat().st_size == 446
    assert (code / "radgb" / "radar.py").exists() and (code / "radgb" / "model.py").exists() and (code / "eval" / "score.py").exists()
    assert (code / "third_party" / "Sana").is_dir() and not any((code / "third_party" / "Sana").iterdir())
    assert not (REPO / "cpu_check_output.txt").read_text().strip().endswith("never")
    assert not any(REPO.rglob("__pycache__")) and not any(REPO.rglob("*.pyc")) and not any(REPO.rglob(".pytest_cache"))

    print("OK: RadGB paper/HTML v1/project-page/GitHub code snapshot contract check (CPU only).")
    print("  arXiv 2612.05501v1 (2026-12-03, cs.CV, comments Project page/Code, no journal ref, HTML 4 tables/7 figures, PDF not downloaded, paper arXiv nonexclusive-distrib 1.0; 4 authors Merav Keidar/Tzofi Klinghoffer/Tomer Borreda/Or Litany, Technion/MIT/NVIDIA, equal contribution Keidar/Klinghoffer; project page https://radgb.github.io HTTP 200)")
    print("  repo RadGB/RadGB main commit 91f38bf81c77381165d62199e84342b513ac7125 (2026-12-04T08:03:46Z; 4 commits; 0 releases/0 tags; created 2026-12-01T10:27:14Z; pushed 2026-12-04T08:04:35Z; API 432KB; 4 stars/0 forks; Apache-2.0 LICENSE 11,358B + NOTICE 446B); snapshot root 6 + code/ 28 files/538,718B (20 Python/2,483 lines; 2 PNG assets 385,062B); third_party/Sana submodule pinned f9178744c096dcf2a2ea773da183e341bcb44 absent; HF checkpoint link https://huggingface.co/RadGB/RadGB API timed out/unverified, not downloaded")
    print("  method/paper (未实测): single SANA-Video 2B 480p DiT jointly generates front-left camera video + 3 BEV radar maps (density/RCS/Doppler; 832x832 grid +-50m; 60x104 latent stream; RCS [-20,66] dBsm; Doppler +-60m/s; ground-relative + mu-law mu=20; AzRoPE); modes joint/camera_free/camera_to_radar/radar_only; 3D boxes/ego/text/camera frames conditions; 17 frames@10Hz; 80k updates batch16 (README 74h on 8xH200); Euler 50 steps shift 8.0 CFG 6.0")
    print("  results (paper HTML v1, 未实测): Table 1 joint first-image RadGB 1.378/0.405/0.341/0.932/0.639/0.091/0.179/0.089/0.126/0.129/11.4/131.8 vs S->RG+ 1.656/0.329/0.175/0.872/0.594/0.174/1.338/0.604/0.515/0.815/11.1/122.8; no-image 2.112/0.282/0.227/0.924/0.628/0.242/0.259/0.077/0.197/0.127/25.5/282.7; Table 2 downstream R/C/F/A 76/71/74/68 vs 32/67/40/43 (first image), 71/46/65/41 (no image); camera-to-radar video+boxes+text 75/--/80/85 vs 34/--/49/54; poor-visibility radar detection 77% vs cascade 36->24%; editing 59/80/0%; generated-data radar mAP 26.4->30.9%; nuScenes Doppler MMD 0.658 vs 4.061")
    print("  CPU/dispatch: 20/20 Python AST; pure-numpy radgb.radar smoke with torch stub PASS (mu-law roundtrip 3.553e-15; BEV corners; rigid transform; frustum); 12 pinned deps; local missing torch/diffusers/safetensors/pyrallis/pytorch_fid/truckscenes/nuscenes/pyquaternion/pypcd4; no SANA/GPU/data/weights run; no caches; test_radgb_contract.py passes")
    print("  caveats: single front-left camera + radar BEV <=50m without elevation, fewer objects from video alone without boxes; SANA submodule missing, Python 3.11/CUDA 12.8/H200/L40, HF unverified; no CARLA0.9.15/0.9.16/B2D/fixed-rig6V/S5/LEAD; S7/S5 joint radar-RGB/poor-visibility augmentation watchlist; not policy/teacher; does not change AlignDrive→SparseDriveV2→HiP-AD order, SafeDriveVLA fallback, or S5 LEAD/CaRL teacher route; 未实测")


if __name__ == "__main__":
    main()
