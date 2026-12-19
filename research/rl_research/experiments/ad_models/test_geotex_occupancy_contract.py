#!/usr/bin/env python3
"""CPU-only GeoTex paper/HTML v1 contract check."""
from __future__ import annotations

import json
import sys
import warnings

sys.dont_write_bytecode = True
from pathlib import Path

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/geotex_occupancy")


def main() -> None:
    warnings.filterwarnings("ignore", category=SyntaxWarning)
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()

    assert d["model"].startswith("GeoTex: Geometry-as-Texture Encoding and History-Grounded 4D Occupancy Forecasting")
    assert d["title"] == "GeoTex: Geometry-as-Texture Encoding and History-Grounded 4D Occupancy Forecasting"
    assert d["arxiv"] == "2611.33693"
    ver = d["version"]
    assert "v1" in ver and "2026-11-25T02:58:48Z" in ver and "cs.CV" in ver and "no comments/journal ref" in ver
    assert "7 numbered tables (Tables 1–5 + A1–A2)/9 numbered figures (Figures 1–5 + A1–A4)" in ver
    assert "arXiv nonexclusive-distrib 1.0" in ver and "code included in supplementary material only" in ver
    assert "no public repo/data/weights" in ver and "snapshot root 4 metadata files only" in ver
    assert d["authors"] == ["Shijun Guo", "Yaming Yang", "Haoran Xu", "Wei Zhao", "Ziyu Guan", "Cai Xu", "Peixi Peng"]
    aff = " ".join(d["affiliations"])
    assert "Xidian University" in aff and "Peking University" in aff and "ywzhao@mail.xidian.edu.cn" in aff
    assert "Code is included in the supplementary material" in d["project_page"]
    assert "total_count 0" in d["project_page"]
    assert "arXiv nonexclusive-distrib 1.0" in d["license"]["paper"]
    assert "No public repo/LICENSE" in d["license"]["repo"] and "code included in supplementary material only" in d["license"]["repo"]
    assert "No public code to run" in d["license"]["deps"] and "no local GPU/CUDA/CARLA run" in d["license"]["deps"]
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    assert "No weights/checkpoints/datasets in paper/snapshot" in d["weights"]["available"]
    c = d["code"]
    assert c["available"] is False and c["verified"] is False and c["commit"] is None
    assert "No public repo found" in c["repo"] and "code is included in supplementary material only" in c["repo"]
    assert "paper-only; snapshot root 4 metadata files only" in c["release_scope"]
    cc = c["cpu_check"]
    assert "No code to execute" in cc and "7 numbered tables/9 numbered figures" in cc
    assert "no public repo/data/weights" in cc and "no caches" in cc and "test_geotex_occupancy_contract.py passes" in cc

    pipe = d["method"]["pipeline"]
    assert "200x200x16 semantic voxel grid, K=18 classes incl empty, L=4 history frames, T=6 future frames default / T=12 for long-term" in pipe
    assert "within-column height patterns and cross-column spatial relations" in pipe
    assert "content-dependent height unfolding and geometric interaction" in pipe
    assert "fixed cross-observation relational memory" in pipe and "target-referenced historical residual updates" in pipe
    assert "decoder-only adaptation refits the decoder" in pipe and "grid-like semantic confusion/fragmented boundaries" in pipe
    ev = d["method"]["evaluation"]
    assert "GeoTex (Occ input) mIoU 54.54/45.99/39.76 Avg 46.76; IoU 62.59/57.79/53.54 Avg 57.97; FPS 47.28; params 2.33M" in ev
    assert "GenieDrive 50.47/41.47/35.83 Avg 42.59; IoU 56.87/51.46/47.08 Avg 51.80; FPS 41.38; params 3.47M" in ev
    assert "relative gains vs GenieDrive +9.79% mIoU and +11.91% IoU" in ev
    assert "Table 2 long-term 4s/5s/6s: GeoTex mIoU 35.83/32.14/28.86 Avg 32.28; IoU 49.94/46.61/43.35 Avg 46.63" in ev
    assert "GenieDrive 31.16/27.17/23.66 Avg 27.33; IoU 42.81/39.00/35.60 Avg 39.14" in ev
    assert "relative gains vs GenieDrive rise from 15.0% mIoU/16.7% IoU at 4s to 22.0%/21.8% at 6s" in ev
    assert "degradation 4s->6s GeoTex mIoU/IoU -19.45%/-13.20% vs GenieDrive -24.07%/-16.84%" in ev
    assert "Table 3 reconstruction: GeoTex mIoU 95.03/IoU 88.40/interface mIoU 96.71/interior 99.75" in ev
    assert "Table 4 representation ablations (Recon mIoU/IoU/interface/interior; Forecast mIoU/IoU): w/o explicit geometry 84.13/76.19/89.63/99.16/43.57/53.45" in ev
    assert "w/o joint geometric interaction 91.82/85.32/94.80/99.51/44.46/55.51; Full 95.03/88.40/96.71/99.75/46.76/57.97" in ev
    assert "Table 5 prediction component ablations (1s/2s/3s/Avg mIoU; IoU): w/o relational memory 52.00/43.47/37.34/44.27; 60.65/55.46/51.27/55.79" in ev
    assert "w/o historical residual update 50.68/42.68/36.53/43.30; 60.36/55.33/51.05/55.58" in ev
    assert "w/o decoder adaptation 47.72/38.87/32.85/39.81; 60.72/55.89/51.61/56.07; Full 54.54/45.99/39.76/46.76; 62.59/57.79/53.54/57.97" in ev
    assert "Table A2 decoder adaptation: I2-World original 39.73->adapted 41.65; GenieDrive 39.90->40.45; GeoTex 39.81->46.76 (IoU 56.07->57.97)" in ev
    assert "grid 200x200x16, K=18, L=4, T=6 (T=12 long-term)" in ev
    en = d["method"]["evaluation_note"]
    assert "AD 4D semantic occupancy forecasting/reconstruction on Occ3D-nuScenes" in en
    assert "not an autonomous-driving policy/planner" in en and "未实测" in en
    mr = d["metrics_results"]
    assert "Occ3D-nuScenes semantic occupancy 200x200x16/K=18 classes" in mr["dataset"] and "all numbers 未实测" in mr["dataset"]
    assert "Short-term 1s/2s/3s Avg mIoU 46.76, IoU 57.97, FPS 47.28, params 2.33M vs GenieDrive 42.59/51.80" in mr["results"]
    assert "long-term 4s/5s/6s Avg 32.28/46.63 vs GenieDrive 27.33/39.14" in mr["results"]
    lim = mr["limitations"]
    assert "No dedicated limitations section" in lim and "Appendix F Dynamic Future Ambiguity and Evaluation Limitations" in lim
    assert "code only in supplementary material, no public repo" in lim and "all numbers 未实测" in lim
    ca = d["code_audit"]
    assert "No public repo/project page found" in ca["repo_check"] and "total_count 0" in ca["repo_check"]
    assert "Code is included in the supplementary material" in ca["repo_check"]
    assert "root 4 metadata files" in ca["contents"] and "no code/" in ca["contents"] and "no weights/datasets" in ca["contents"]
    tr = ca["tests_runtime"]
    assert "no code to execute" in tr and "7 numbered tables/9 numbered figures" in tr and "no caches" in tr
    ln = ca["license_note"]
    assert "Paper arXiv nonexclusive-distrib 1.0" in ln and "no public repo/LICENSE" in ln and "code in supplementary material only" in ln
    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False and comp["b2d_eval"] is False
    assert comp["carla_eval"] is False and comp["work_zone"] is False
    assert comp["code_available"] is False and comp["weights_downloaded"] is False
    assert comp["s5_relevant"] is False and comp["s7_candidate"] is False
    assert "AD 4D semantic occupancy world model" in comp["blockers"][0]
    assert "No public repo/code/weights/data" in comp["blockers"][1]
    assert "Not CARLA0.9.15/0.9.16/B2D/fixed-rig6V/S5 work-zone evaluation" in comp["blockers"][2]
    assert "All numbers 未实测" in comp["blockers"][3]
    assert "watchlist only" in comp["s7_role"].lower() and "AD 4D occupancy world-model latent representation/forecasting" in comp["s7_role"]
    assert "does not change" in comp["s7_role"].lower() and "AlignDrive→SparseDriveV2→HiP-AD order" in comp["s7_role"]
    assert "SafeDriveVLA fallback" in comp["s7_role"] and "S5 LEAD/CaRL teacher route" in comp["s7_role"]
    assert "watchlist only" in comp["s5_relation"].lower()
    assert d["unmeasured"] == "未实测" and any("未实测" in n for n in d["notes"])

    assert audit["arxiv"] == "2611.33693v1" and audit["paper_date"] == "2026-11-25"
    assert audit["paper_tables"] == 7 and audit["paper_figures"] == 9
    assert audit["paper_html_tables"] == 7 and audit["paper_html_figures"] == 9
    assert audit["paper_main_tables"] == 5 and audit["paper_supp_tables"] == 2
    assert audit["paper_main_figures"] == 5 and audit["paper_supp_figures"] == 4
    assert audit["paper_license"] == "arXiv nonexclusive-distrib 1.0"
    assert "no comments/journal ref" in audit["paper_comments"] and "7 numbered tables" in audit["paper_comments"]
    assert "cs.CV" in audit["paper_venue"] and "no journal ref" in audit["paper_venue"]
    assert audit["authors"] == d["authors"]
    aa = " ".join(audit["affiliations"])
    assert "Xidian University" in aa and "Peking University" in aa and "ywzhao@mail.xidian.edu.cn" in aa
    assert "Code is included in the supplementary material" in audit["project_page"]
    assert audit["repo_link"] is None and audit["repo_verified"] is False and audit["commit"] is None
    rs2 = audit["repo_status"]
    assert "No public repo/code/weights/data" in rs2 and "total_count 0" in rs2 and "root 4 metadata files only" in rs2
    assert "No public repo/LICENSE" in audit["repo_license"]
    assert audit["weights_verified"] is False and audit["weights_downloaded"] is False
    assert audit["dataset_verified"] is False and audit["dataset_downloaded"] is False
    lc = audit["local_code_check"]
    assert "No code released/executable" in lc and "7 numbered tables/9 numbered figures" in lc
    assert "test_geotex_occupancy_contract.py passes" in lc
    assert "2611.33693v1" in abstract and "2611.33693v1" in source
    assert "未实测" in abstract and "未实测" in source and "未实测" in audit["notes"]
    assert "does not change" in abstract.lower() and "does not change" in source.lower()
    assert "root 4 metadata files only" in abstract and "root 4 metadata files only" in source

    root_files = sorted(p.name for p in REPO.iterdir() if p.is_file())
    assert root_files == ["ABSTRACT.md", "FACTS.json", "SOURCE.md", "repo_audit.json"], root_files
    assert sorted(p.name for p in REPO.iterdir()) == ["ABSTRACT.md", "FACTS.json", "SOURCE.md", "repo_audit.json"]
    assert not (REPO / "code").exists()
    assert not (REPO / "commits.txt").exists() and not (REPO / "cpu_check_output.txt").exists()
    assert not any(REPO.rglob("__pycache__")) and not any(REPO.rglob("*.pyc")) and not any(REPO.rglob(".pytest_cache"))

    print("OK: GeoTex paper/HTML v1 contract check (CPU only).")
    print("  arXiv 2611.33693v1 (2026-11-25, cs.CV, no comments/journal ref, HTML 7 numbered tables (Tables 1–5 + A1–A2)/9 numbered figures (Figures 1–5 + A1–A4), paper arXiv nonexclusive-distrib 1.0; Xidian University/Peking University); code in supplementary only, no public repo/code/weights/data; snapshot root 4 metadata files only")
    print("  study (未实测): GeoTex Representation geometry-as-texture + Prediction cross-observation relational memory/residual updates + prediction-domain decoder adaptation; Occ3D-nuScenes short-term Avg 46.76 mIoU/57.97 IoU (2.33M vs GenieDrive 3.47M; +9.79%/+11.91%); long-term 32.28/46.63; reconstruction 95.03/88.40; decoder adaptation 39.81->46.76; Appendix F dynamic future ambiguity/single-GT limitation")
    print("  CPU-only audit: no code to execute; no GPU/CUDA/CARLA/data/weights download; no caches; no CARLA/AD/fixed-rig6V/S5/LEAD; watchlist only for AD 4D occupancy world-model representation/forecasting; not policy/teacher; does not change AlignDrive→SparseDriveV2→HiP-AD order, SafeDriveVLA fallback, or S5 LEAD/CaRL teacher route; 未实测")


if __name__ == "__main__":
    main()
