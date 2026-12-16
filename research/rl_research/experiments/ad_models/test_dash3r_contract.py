#!/usr/bin/env python3
"""CPU-only Dash3R paper + project-site audit metadata/license contract check."""
from __future__ import annotations
import json
import sys

sys.dont_write_bytecode = True
from pathlib import Path

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/dash3r")


def main() -> None:
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()

    assert d["model"] == "Dash3R" and d["arxiv"] == "2612.18840"
    assert "v1" in d["version"] and "2026-12-11" in d["version"] and "cs.CV" in d["version"]
    assert "16,634,306B" in d["version"] and "not locally verified" in d["version"]
    assert "CC BY-NC-ND 4.0" in d["version"] and "results.js parsed" in d["version"]
    assert "CC BY-NC-ND 4.0" in d["license"]["paper"]
    assert "CC BY-SA 4.0" in d["license"]["repo"] and "NO root LICENSE" in d["license"]["repo"]
    assert "no model code/weights/benchmark" in d["license"]["repo"]
    assert len(d["authors"]) == 11 and d["authors"][0] == "Pujith Kachana" and d["authors"][-1] == "Matthew Brown"
    assert "Wayve" in d["affiliations"] and "Simon Fraser University" in d["affiliations"]
    assert d["code"]["available"] is False and d["code"]["verified"] is True
    assert d["code"]["repo"] == "https://github.com/dash3r-vo/dash3r-vo.github.io"
    assert d["code"]["commit"] == "5f021a5d50482d2a9c0e4d7c0f78acb0e3dad136"
    assert "project-website repo only" in d["code"]["release_scope"] and "87 entries" in d["code"]["release_scope"]
    assert "185,870,878B" in d["code"]["release_scope"] and "no model source code/weights" in d["code"]["release_scope"]
    assert "Dash3R-Bench soon" in d["code"]["release_scope"]
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    assert audit["repo_verified"] is True and audit["commit"] == "5f021a5d50482d2a9c0e4d7c0f78acb0e3dad136"
    assert audit["paper_pages"] is None and audit["paper_tables"] is None and audit["paper_figures"] is None
    assert audit["paper_license"] == "CC BY-NC-ND 4.0"
    assert "NO root LICENSE" in audit["repo_license"] and "CC BY-SA 4.0" in audit["repo_license"]
    assert "2612.18840v1" in source and "5f021a5d50482d2a9c0e4d7c0f78acb0e3dad136" in source and "未实测" in source
    assert "does not change" in abstract and "未实测" in abstract and "watchlist" in abstract.lower()

    mr = d["metrics_results"]
    assert "Dash3R 0.957 / 0.224 / 0.233 / 1.708" in mr["dash3r_bench_gt_1000"]
    assert "LA-Pose 6.648 / 0.870 / 1.650 / 34.464" in mr["dash3r_bench_gt_1000"]
    assert "6.9x lower S-ATE" in mr["dash3r_bench_gt_1000"] and "<2% metric scale error" in mr["dash3r_bench_gt_1000"]
    assert "Dash3R 0.568/0.206/0.209/1.802" in mr["nvidia_av_kitti"]
    assert "Dash3R 1.171/0.189/0.243/8.987" in mr["nvidia_av_kitti"]
    assert "Dash3R 1.146 vs ViPE 1.371" in mr["tre_dashcam_gt_nexar"]
    assert "GT trajectories themselves 1.441" in mr["tre_dashcam_gt_nexar"]
    assert "Nexar 100 real crash/near-collision dashcam clips: Dash3R 1.379" in mr["tre_dashcam_gt_nexar"]
    assert "2.239/1.699" in mr["ablations_results_js"] and "5.288/2.708" in mr["ablations_results_js"]
    assert "open weights/code/benchmark not found" in d["metrics_results"]["limits"] and "Dash3R-Bench 'soon'" in d["metrics_results"]["limits"]
    assert "Pearson r=0.926, Spearman rho=0.786" in d["method"]["pipeline"]
    assert "??" not in json.dumps(d, ensure_ascii=False)

    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False and comp["carla_eval"] is False
    assert comp["work_zone"] is False and comp["code_available"] is False and comp["s7_candidate"] is False
    assert comp["visual_odometry"] is True and comp["dashcam_benchmark"] is True and comp["label_free_tre_metric"] is True
    assert "watchlist" in comp["s7_role"] and "does not change" in comp["s7_role"]
    assert "no S5" in comp["s5_relation"]
    assert "未实测" in d["notes"][-1]

    files = sorted(p.name for p in REPO.iterdir() if p.is_file())
    assert files == ["ABSTRACT.md", "FACTS.json", "SOURCE.md", "repo_audit.json"], files
    assert not (REPO / "code").exists()

    print("OK: Dash3R paper + project-site metadata/license contract check (CPU only).")
    print("  arXiv 2612.18840v1 (2026-12-11, cs.CV; no comments/journal ref; paper CC BY-NC-ND 4.0; PDF 16.6MB/HTML not fully downloaded; Wayve/Simon Fraser University; project page)")
    print("  GitHub dash3r-vo/dash3r-vo.github.io commit 5f021a5d50482d2a9c0e4d7c0f78acb0e3dad136 (2026-12-14); project website only: 87 entries/83 blobs/185,870,878B (77 media videos/posters+README/index/JS/CSS), repo NO root LICENSE, project page footer CC BY-SA 4.0; no model code/weights/benchmark data/eval code; Dash3R-Bench soon; snapshot 4 metadata files")
    print("  method: metric visual odometry maps 16-frame clip -> metric relative poses+clip scale; jointly trained pose-labeled fleet data +24M unlabeled dashcam clips; latent-action world modeling over DINOv3 features (predict next frame DINOv3 from pose-token latent action); inference only encoder/aggregator/pose/scale heads; Dash3R-Bench 2,000 30s clips (1,000 RTK/INS fleet GT +1,000 online dashcam), label-free TRE triangulate/reproject static tracks; TRE-GT error Pearson .926/Spearman .786, GT TRE1.441%")
    print("  results (paper/project/results.js): Dash3R-Bench GT 1,000 fleet [S-ATE/RPE/RTE/scale%] Dash3R0.957/.224/.233/1.708 vs LA-Pose6.648/.870/1.650/34.464/OpenVO12.037/.939/2.133/17.011/DA3 13.211/1.135/1.969/17.442/VGGT10.087/1.058/Rig3R13.433/1.094/ViPE17.059/.526/3.191/43.811/MegaSaM32.694/2.051/3.686/41.600 (6.9x S-ATE, <2% scale); NVIDIA AV0.568/.206/.209/1.802; KITTI zero-shot1.171/.189/.243/8.987; Dashcam TRE1.146 vs ViPE1.371 next best; GT split TRE1.455 vs GT1.441; Nexar100 crashes TRE1.379 vs VGGT1.873; ablation world modeling TRE1.699 vs baseline1.917, all data1.699 vs fleet-only1.857, init DINOv2 5.288/2.708 vs DINOv3 4.436/2.276/VideoMAE3.738/2.015/JEPA2.1 2.239/1.699")
    print("  caveats TRE label-free no metric scale; GT split instrumented fleet not consumer dashcam; proprietary 24M dashcam+Wayve fleet; no public model code/weights/benchmark/eval code verified (Dash3R-Bench soon; repo site-only no LICENSE); paper CC BY-NC-ND4.0 vs page CC BY-SA4.0 mismatch; not planner/CARLA0.9.16/B2D/fixed-rig6V/S5; visual odometry/ego-motion eval watchlist; not S7/S5; 未实测")


if __name__ == "__main__":
    main()
