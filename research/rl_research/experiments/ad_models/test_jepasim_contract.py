#!/usr/bin/env python3
"""CPU-only JEPA-SIM paper/HTML v1/project page/curated GitHub code snapshot contract check."""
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

import yaml

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/jepasim")
COMMIT = "80dcdcc03077604d7f3d98b7ba94f93237de5e53"


def main() -> None:
    warnings.filterwarnings("ignore", category=SyntaxWarning)
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()
    commits = (REPO / "commits.txt").read_text()
    cpu_out = (REPO / "cpu_check_output.txt").read_text()

    assert d["model"].startswith("JEPA-SIM (Render-Free Closed-Loop Driving Simulation")
    assert d["title"] == "JEPA-SIM: Render-Free Closed-Loop Driving Simulation"
    assert d["arxiv"] == "2612.27831"
    ver = d["version"]
    assert "v1" in ver and "2026-12-17" in ver and "cs.CV" in ver
    assert "25 pages including appendix" in ver and "no journal ref" in ver
    assert "HTML 12 tables/14 figures" in ver and "PDF not downloaded" in ver
    assert "arXiv nonexclusive-distrib 1.0" in ver and "no top-level license selected" in ver
    assert d["authors"] == ["Linqi Yang", "Shengyi Chen", "Mantang Guo", "Xiaozhi Chen"]
    assert "No affiliations printed" in " ".join(d["affiliations"])
    pp = d["project_page"]
    assert "https://zyt-aim.github.io/jepa-sim/" in pp and "HTTP 200" in pp
    assert "10x faster" in pp and "18x faster" in pp and "6/7" in pp and "~8x faster" in pp
    assert "does not include" not in pp and "exclude downstream planning/control" in pp
    assert "arXiv nonexclusive-distrib 1.0" in d["license"]["paper"]
    lic = d["license"]["repo"]
    assert "No top-level LICENSE file" in lic and "license None" in lic
    assert "No license for the original project code has been selected" in lic
    assert "UniAD-Apache-2.0.txt" in lic and "V-JEPA2-MIT.txt" in lic and "THIRD_PARTY_NOTICES.md" in lic
    assert "FlowSim" in lic and "NAVSIM" in lic and "nuScenes" in lic and "OpenScene" in lic
    deps = d["license"]["deps"]
    assert "requirements-core.txt" in deps and "MMDetection3D" in deps and "FlowSim" in deps
    assert "128 accelerators" in deps and "8 accelerators" in deps and "no datasets/weights downloaded" in deps
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    w = d["weights"]["available"]
    assert "No pretrained weights/checkpoints in repo" in w and "jepasim-models-v1.0.0.zip" in w
    assert "step 6,000" in w and "45,495" in w and "not in repo and not downloaded" in w
    assert d["code"]["available"] is True and d["code"]["verified"] is True
    assert d["code"]["repo"] == "https://github.com/ZYT-AIM/jepa-sim" and d["code"]["commit"] == COMMIT
    rs = d["code"]["release_scope"]
    assert COMMIT in rs and "2026-12-18T02:26:05Z" in rs and "4 commits" in rs and "0 releases" in rs
    assert "created 2026-12-16T03:08:26Z" in rs and "pushed 2026-12-18T02:26:10Z" in rs
    assert "API 14,378KB" in rs and "1 star/0 forks" in rs and "license None" in rs
    assert "tree 198 entries/167 blobs/31 trees/2,212,242B raw" in rs
    assert "6 root files + code/ 157 regular files/1,349,290B" in rs
    assert "137 Python/24,223 lines" in rs and "6 MD" in rs and "4 JS" in rs and "2 CSS" in rs
    assert "1 HTML" in rs and "1 JSON" in rs and "1 YAML" in rs and "3 TXT" in rs
    assert "excluded 10 media files (9 PNG + 1 SVG, 862,952B)" in rs and "no symlinks" in rs
    cc = d["code"]["cpu_check"]
    assert "137 Python AST (24,223 lines) pass" in cc and "1 YAML safe_load pass" in cc and "1 JSON models/manifest.json parse pass" in cc
    assert "tools/check_release.py pass" in cc and "jepa_layout_renderer.py self-check PASS" in cc
    assert "64 passed, 1 deselected" in cc and "6 of 13 documented CPU smoke test files" in cc
    assert "missing torch/torchvision" in cc and "no GPU/CUDA/CARLA" in cc and "no __pycache__/.pyc/.pytest_cache" in cc

    assert audit["arxiv"] == "2612.27831v1" and audit["paper_date"] == "2026-12-17"
    assert audit["paper_pages"] == 25 and audit["paper_tables"] == 12 and audit["paper_figures"] == 14
    assert audit["paper_html_tables"] == 12 and audit["paper_html_figures"] == 14
    assert audit["paper_license"] == "arXiv nonexclusive-distrib 1.0"
    assert audit["authors"] == d["authors"] and "No affiliations printed" in audit["affiliations"][0]
    assert "https://zyt-aim.github.io/jepa-sim/" in audit["project_page"]
    assert audit["repo_link"] == d["code"]["repo"] and audit["repo_verified"] is True and audit["commit"] == COMMIT
    assert "No top-level LICENSE" in audit["repo_license"] and "No license for original project code" in audit["repo_license"]
    assert audit["weights_verified"] is False and audit["weights_downloaded"] is False
    assert audit["dataset_verified"] is False and audit["dataset_downloaded"] is False
    lc = audit["local_code_check"]
    assert "157 files/1,349,290B" in lc and "137 Python/24,223 lines" in lc
    assert "64 passed, 1 deselected" in lc and "missing torch/torchvision" in lc and "no caches" in lc
    assert "2612.27831v1" in source and "2612.27831" in abstract
    assert "未实测" in source and "未实测" in abstract and "未实测" in audit["notes"]
    assert d["unmeasured"] == "未实测" and any("未实测" in n for n in d["notes"])
    assert "does not change" in source.lower() and "does not change" in abstract.lower()
    assert COMMIT in commits and "4 total" in commits and "68c11d04b92bda18c3a9298b077c0e10f7970211" in commits

    pipe = d["method"]["pipeline"]
    assert "f_theta" in pipe and "executed ego motion" in pipe and "agent boxes" in pipe and "map polylines" in pipe
    assert "teacher-forced" in pipe and "stop-gradient" in pipe and "8 frame-causal blocks" in pipe
    assert "width 384" in pipe and "6 heads" in pipe and "DINOv3 ViT-S/16+" in pipe and "7 cameras" in pipe
    assert "4,626 visual tokens" in pipe and "9,000 tokens/frame" in pipe and "[B,512,8,8]" in pipe
    assert "15M clips" in pipe and "700 train scenes/28,130 keyframes" in pipe and "96,031" in pipe
    assert "128 accelerators" in pipe and "8 accelerators" in pipe and "step 6,000" in pipe and "45,495" in pipe
    ev = d["method"]["evaluation"]
    assert "150 val scenes" in ev and "3,878 matched targets" in ev and "11,774 targets" in ev
    assert "60 scenes" in ev and "60 takeover clips" in ev and "11,454 calls" in ev and "PPU-ZW810E" in ev

    mr = d["metrics_results"]
    ds = mr["dataset"]
    assert "nuScenes/UniAD 2.0" in ds and "OpenScene/NAVSIM" in ds and "60 closed-loop scenes" in ds
    assert "15M clip corpus" in ds and "no CARLA0.9.16/B2D0.0.4/fixed-rig6V/S5/LEAD" in ds
    t1 = mr["table1_nuscenes"]
    assert "JEPA-SIM 0.165/0.340,0.279/0.582,0.362/0.759,0.454/0.977 (28ms" in t1
    assert "SplatAD 0.310/0.640" in t1 and "OmniRe 0.274/0.575" in t1 and "FlowSim VH 0.530/0.970" in t1
    assert "10.0x faster than SplatAD" in t1 and "29.2%/26.5%" in t1 and "84.7% lower ADE than BEV warp" in t1
    t2 = mr["table2_openscene"]
    assert "JEPA-SIM 0.293/0.743,0.364/0.924,0.421/1.073 (14ms" in t2
    assert "SplatAD 0.807/1.938" in t2 and "OmniRe 0.614/1.606" in t2 and "FlowSim VH 0.490/1.310" in t2
    assert "14.14 vs 72.24ms" in t2 and "22.9%" in t2 and "17.5%/22.2%" in t2
    t3 = mr["table3_inhouse_closed_loop"]
    assert "JEPA-SIM 0.848/2.545/1.037/0.244/0.721/3.51/1.77/45ms" in t3
    assert "3DGS-in-house 0.964/2.945" in t3 and "3DGS+defloater 0.914/2.734" in t3 and "6/7 metrics" in t3
    assert "12.0%" in t3 and "13.6%" in t3 and "102.3x" in t3 and "defloater lower lateral 0.230" in t3
    t4 = mr["table4_feature_fidelity"]
    assert "JEPA-SIM L1 2.038/2.273/2.374/2.461, cos 0.789/0.735/0.710/0.687" in t4
    assert "SplatAD constant L1 2.970/cos 0.563" in t4 and "omits passing vehicle" in t4
    t5 = mr["table5_ablations"]
    assert "w/o visual features 0.374/0.774" in t5 and "w/o layout 0.192/0.388" in t5
    assert "direct BEV prediction 0.459/0.851" in t5 and "TF-only 0.164/0.340" in t5
    assert "Full rollout 0.165/0.340" in t5 and "-14.3%/-14.4%" in t5 and "78.0%/+73.8%" in t5
    sup = mr["supplement"]
    assert "2x2 patch embedding" in sup and "Table S2" in sup and "Table S4" in sup
    assert "Table S5" in sup and "0.743/0.083/0.312/0.736" in sup and "gap to real 0.030m" in sup
    assert "11,454 calls/model" in sup and "GPT-6 Astra via OpenAI Codex" in sup
    lim = mr["limitations"]
    assert "encoder interface" in lim and "recorded tracks" in lim and "no direct RGB inspection" in lim
    assert "counterfactual physical fidelity" in lim and "60 scenes" in lim
    assert "no top-level license selected" in lim and "no CARLA0.9.16/B2D0.0.4" in lim

    ca = d["code_audit"]
    assert "GitHub ZYT-AIM/jepa-sim" in ca["repo_check"] and COMMIT in ca["repo_check"]
    assert "MatlabChen/JEPA-SIM" in ca["repo_check"] and "not treated as official" in ca["repo_check"]
    assert "157 regular files/1,349,290B" in ca["contents"] and "excluded 10 media files" in ca["contents"]
    assert "no symlinks/weights/checkpoints/datasets/videos/PDFs" in ca["contents"]
    tr = ca["tests_runtime"]
    assert "137 Python AST (24,223 lines) pass" in tr and "64 passed, 1 deselected" in tr and "missing torch/torchvision" in tr
    ln = ca["license_note"]
    assert "arXiv nonexclusive-distrib 1.0" in ln and "no top-level LICENSE" in ln and "V-JEPA 2 MIT" in ln

    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False and comp["b2d_eval"] is False
    assert comp["carla_eval"] is False and comp["work_zone"] is False and comp["code_available"] is True
    assert comp["weights_downloaded"] is False and comp["s5_relevant"] is False and comp["s7_candidate"] is False
    assert "No top-level license selected" in comp["blockers"][0] and "v1.0.0 bundle separate/not downloaded" in comp["blockers"][0]
    assert "MMDetection3D" in comp["blockers"][1] and "not a driving policy" in comp["blockers"][1]
    assert "Not CARLA0.9.16/B2D0.0.4" in comp["blockers"][2] and "recorded agent tracks" in comp["blockers"][2]
    assert "未实测" in comp["blockers"][3]
    assert "watchlist only" in comp["s7_role"].lower() and "does not change" in comp["s7_role"].lower()
    assert "watchlist only" in comp["s5_relation"].lower()

    root_files = sorted(p.name for p in REPO.iterdir() if p.is_file())
    assert root_files == ["ABSTRACT.md", "FACTS.json", "SOURCE.md", "commits.txt", "cpu_check_output.txt", "repo_audit.json"], root_files
    assert sorted(p.name for p in REPO.iterdir()) == sorted(root_files + ["code"])
    code = REPO / "code"
    files = sorted(p for p in code.rglob("*") if p.is_file() or p.is_symlink())
    assert len(files) == 157 and not any(p.is_symlink() for p in files)
    py = sorted(p for p in files if p.suffix == ".py")
    yml = sorted(p for p in files if p.suffix in (".yaml", ".yml"))
    jsn = sorted(p for p in files if p.suffix == ".json")
    assert len(py) == 137 and len(yml) == 1 and len(jsn) == 1
    assert sum(p.stat().st_size for p in files) == 1349290
    assert sum(len(p.read_text(encoding="utf-8", errors="ignore").splitlines()) for p in py) == 24223
    ext = collections.Counter(p.suffix.lower() if p.suffix else p.name for p in files)
    assert ext[".py"] == 137 and ext[".md"] == 6 and ext[".js"] == 4 and ext[".css"] == 2
    assert ext[".html"] == 1 and ext[".json"] == 1 and ext[".yaml"] == 1 and ext[".txt"] == 3
    assert ext[".gitattributes"] == 1 and ext[".gitignore"] == 1
    forbidden = {".png", ".jpg", ".jpeg", ".gif", ".webp", ".svg", ".pdf", ".mp4", ".mov", ".avi", ".pt", ".pth", ".ckpt", ".safetensors", ".npy", ".npz", ".pkl", ".pickle", ".whl", ".pyc", ".bin", ".zip", ".bag", ".gz", ".tar"}
    for p in files:
        assert p.suffix.lower() not in forbidden, p
        assert "__pycache__" not in str(p) and ".pytest_cache" not in str(p) and ".git" not in p.parts, p
    assert not any(p.is_file() and p.name.upper().startswith(("LICENSE", "COPYING")) for p in code.iterdir())
    assert (code / "licenses" / "UniAD-Apache-2.0.txt").is_file()
    assert (code / "licenses" / "V-JEPA2-MIT.txt").is_file()
    for p in py:
        ast.parse(p.read_text(encoding="utf-8", errors="ignore"))
    for p in yml:
        yaml.safe_load(p.read_text(encoding="utf-8", errors="ignore"))
    for p in jsn:
        json.loads(p.read_text(encoding="utf-8", errors="ignore"))

    readme = (code / "README.md").read_text()
    assert "10× faster" in readme and "≈18× faster" in readme and "10–18× faster" in readme
    assert "150 validation scenes and 3,878" in readme and "11,774 targets in 131" in readme
    assert "This repository does not include pretrained JEPA-SIM weights" in readme
    assert "No license for the original project code has been selected" in readme
    repro = (code / "docs" / "README_REPRODUCTION.md").read_text()
    assert "python -B -m pytest -q -p no:cacheprovider" in repro and "tools/test_release.py" in repro
    assert "tools/check_release.py" in repro
    assert "They do not assert that a newly trained model reaches a particular score" in repro
    manifest = json.loads((code / "models" / "manifest.json").read_text())["models"]
    assert set(manifest) == {"uniad", "navsim"}
    assert manifest["uniad"]["filename"] == "uniad.pt" and manifest["uniad"]["parameters"] == 35938784
    assert manifest["navsim"]["filename"] == "navsim.pt" and manifest["navsim"]["parameters"] == 19426560
    assert manifest["uniad"]["normalization"]["filename"] == "level_stats_1x_hf.pt"
    assert not list(code.rglob("*.pt")) and not list(code.rglob("*.zip"))
    mreadme = (code / "models" / "README.md").read_text()
    assert "This repository contains no pretrained weights" in mreadme
    assert "jepasim-models-v1.0.0.zip" in mreadme and "UniAD rollout step 6,000" in mreadme and "LTF teacher-forced step 45,495" in mreadme
    notices = (code / "THIRD_PARTY_NOTICES.md").read_text()
    assert "UniAD" in notices and "V-JEPA 2" in notices and "FlowSim" in notices and "NAVSIM" in notices
    assert "Apache License" in (code / "licenses" / "UniAD-Apache-2.0.txt").read_text()
    assert "Version 2.0" in (code / "licenses" / "UniAD-Apache-2.0.txt").read_text()
    mit = (code / "licenses" / "V-JEPA2-MIT.txt").read_text()
    assert "MIT License" in mit and "Meta Platforms" in mit

    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
    r = subprocess.run([sys.executable, "-B", "tools/check_release.py", "--root", "."], cwd=code, env=env, capture_output=True, text=True)
    assert r.returncode == 0, r.stderr + r.stdout
    assert '"status": "pass"' in r.stdout and '"files": 157' in r.stdout and '"python_files": 137' in r.stdout and '"findings": []' in r.stdout
    env["PYTHONPATH"] = ":".join(str(code / x) for x in ["uniad", "uniad/feat", "uniad/a_table", "uniad/agreement", "navsim", "navsim/core", "tools"])
    r = subprocess.run(
        [sys.executable, "-B", "-m", "pytest", "-q", "-p", "no:cacheprovider",
         "tools/test_release.py", "navsim/core/test_protocol.py",
         "uniad/a_table/test_aggregation.py", "uniad/a_table/test_merge.py",
         "uniad/agreement/test_agreement.py", "uniad/c_table/test_cost.py",
         "-k", "not test_reviewed_images_are_bound_to_path_and_content"],
        cwd=code, env=env, capture_output=True, text=True,
    )
    assert r.returncode == 0, r.stderr + r.stdout
    assert "64 passed" in r.stdout and "1 deselected" in r.stdout, r.stdout
    r = subprocess.run([sys.executable, "-B", "uniad/jepa_deps/jepa_layout_renderer.py"], cwd=code, env=env, capture_output=True, text=True)
    assert r.returncode == 0 and "PASS" in r.stdout, r.stderr + r.stdout
    assert not list(code.rglob("__pycache__")) and not list(code.rglob(".pytest_cache")) and not list(code.rglob("*.pyc"))
    assert len([p for p in code.rglob("*") if p.is_file()]) == 157

    lines = [
        "OK: JEPA-SIM paper/HTML v1/project page/curated GitHub code snapshot contract check (CPU only).",
        "  arXiv 2612.27831v1 (2026-12-17, cs.CV, comments 25 pages including appendix, no journal ref, HTML 12 tables/14 figures (Tables 1-5 + S1-S7; Figures 1-6 + S1-S8), PDF not downloaded, paper arXiv nonexclusive-distrib 1.0; 4 authors Linqi Yang/Shengyi Chen/Mantang Guo/Xiaozhi Chen, no affiliations printed; project page https://zyt-aim.github.io/jepa-sim/ HTTP 200 links official repo)",
        "  repo ZYT-AIM/jepa-sim main commit 80dcdcc03077604d7f3d98b7ba94f93237de5e53 (2026-12-18T02:26:05Z; 4 commits; 0 releases/0 tags; created 2026-12-16T03:08:26Z; pushed 2026-12-18T02:26:10Z; API 14,378KB; 1 star/0 forks; license None; tree 198 entries/167 blobs/31 trees/2,212,242B raw; snapshot 6 root + code/ 157 regular files/1,349,290B: 137 Python/24,223 lines, 6 MD, 4 JS, 2 CSS, 1 HTML, 1 JSON manifest, 1 YAML, 3 TXT, .gitattributes/.gitignore; excluded 10 media files (9 PNG + 1 SVG, 862,952B); no symlinks/weights/data/videos/PDFs; MatlabChen/JEPA-SIM 75,311KB not linked/official)",
        "  license/weights: NO top-level LICENSE (GitHub API license None); README states 'No license for the original project code has been selected. Third-party components retain their own terms.'; bundled UniAD Apache-2.0 + V-JEPA2 MIT texts + THIRD_PARTY_NOTICES.md; external FlowSim/NAVSIM/nuPlan/nuScenes/MMDetection3D/SplatAD/OmniRe/StreetGaussians/Difix/timm/host checkpoints own terms; no pretrained weights in repo; models/manifest.json only SHA-256 metadata for separately distributed jepasim-models-v1.0.0.zip (UniAD rollout step 6,000, LTF TF step 45,495, normalization; not downloaded)",
        "  method/paper (未实测): render-free JEPA predictor f_theta predicts frozen driving model features from history + executed ego motion + projected agent boxes/map polylines; E and downstream H frozen; L1 teacher-forced then rollout fine-tuning with stop-gradient (Eq 3-7); 8 frame-causal blocks/width384/6heads/RoPE; DINOv3 ViT-S/16+ 7 cameras 4,626 tokens/frame; UniAD 6-camera 4-level FPN 9,000 tokens/frame K=4; LTF fused BEV [B,512,8,8] 64 tokens/frame; 15M in-house clips/128 accelerators, 700 nuScenes scenes/28,130 keyframes, 96,031 OpenScene windows/1,190 logs/152,431 cached BEVs; 8 accelerators public adaptations; checkpoints 6,000 / 45,495 / 40,000",
        "  results (paper HTML v1, 未实测): Table 1 nuScenes JEPA-SIM 0.165/0.340, 0.279/0.582, 0.362/0.759, 0.454/0.977 at 0.5/1.5/2.5/4.0s (28ms) vs SplatAD 0.310/0.640...0.789/1.483 (280ms), OmniRe 0.274/0.575...0.641/1.329 (379ms), FlowSim VH 0.530/0.970...0.660/1.230 (40ms); 10.0x faster than SplatAD, 4s ADE/FDE -29.2%/-26.5% vs OmniRe; Table 2 OpenScene JEPA-SIM 0.293/0.743, 0.364/0.924, 0.421/1.073 (14ms) vs SplatAD 0.807/1.938 (112ms), OmniRe 0.614/1.606 (248ms), FlowSim VH 0.490/1.310...0.510/1.380 (72ms); 14.14 vs 72.24ms (5.1x); Table 3 in-house 60 closed-loop scenes JEPA-SIM 0.848/2.545/1.037/0.244/0.721/3.51/1.77/45ms vs 3DGS 0.964/2.945 (6/7 metrics, ~8.1x faster) and defloater 4,563ms; Table 4 L1/cos 2.038/0.789@0.5s->2.461/0.687@4.0s vs SplatAD 2.970/0.563; Table 5 rollout -14.3%/-14.4% ADE/FDE at 4s, direct BEV +78.0%/+73.8%, layout removal +20.0% ADE at 4s",
        "  CPU checks: 137 Python AST (24,223 lines), 1 YAML safe_load, 1 JSON parse, tools/check_release.py pass (167 full checkout and 157 curated files, 0 findings), jepa_layout_renderer.py self-check PASS; 6/13 documented CPU smoke test files full checkout 65 passed; curated 157-file snapshot 64 passed, 1 deselected (image-digest test needs excluded PNGs); remaining 7 test files blocked on missing torch/torchvision (ModuleNotFoundError; navsim/test_parallel_helpers 6 passed/5 failed); layout_adapter.py blocked on torch; no GPU/CUDA/MMDetection3D/FlowSim/NAVSIM/nuScenes/OpenScene/DINOv3/UniAD/LTF/CARLA; no __pycache__/.pyc/.pytest_cache; cpu_check_output.txt matches stdout",
        "  caveats: source-only repo, no top-level license selected, no weights/data; depends on frozen model encoder interface + privileged scene layouts; surrounding agents follow recorded tracks (non-reactive), features lack direct RGB inspection, rollout errors accumulate; consistency with same model's recorded execution is not counterfactual physical fidelity or real-world safety; in-house only 60 scenes; no CARLA0.9.16/B2D0.0.4/fixed-rig6V/S5/LEAD; S7/S5 render-free closed-loop evaluation watchlist; not policy/teacher; does not change AlignDrive->SparseDriveV2->HiP-AD order, SafeDriveVLA fallback, or S5 LEAD/CaRL teacher route; 未实测",
    ]
    expected_out = "\n".join(lines) + "\n"
    print("\n".join(lines))
    assert cpu_out == expected_out, "cpu_check_output.txt must exactly match captured test stdout"


if __name__ == "__main__":
    main()
