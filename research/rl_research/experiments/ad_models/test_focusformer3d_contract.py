#!/usr/bin/env python3
"""CPU-only FocusFormer3D paper/HTML v1/project page/GitHub search metadata contract check."""
from __future__ import annotations

import json
import sys
import warnings

sys.dont_write_bytecode = True
from pathlib import Path

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/focusformer3d")


def main() -> None:
    warnings.filterwarnings("ignore", category=SyntaxWarning)
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()

    assert d["model"].startswith("FocusFormer3D (Objectness-Guided Adaptive Patch Tokenization")
    assert d["title"] == "Objectness-Guided Adaptive Patch Tokenization for Efficient 3D Object Detection and Tracking"
    assert d["arxiv"] == "2612.28607"
    ver = d["version"]
    assert "v1" in ver and "2026-12-17" in ver and "cs.CV + cs.RO" in ver
    assert "no comments field" in ver and "no journal ref" in ver
    assert "full HTML 855,343 bytes, 12 tables/8 figures" in ver
    assert "paper arXiv nonexclusive-distrib 1.0" in ver
    assert "Code (soon), no GitHub/HF repo link" in ver
    assert "GitHub exact-title/FocusFormer3D searches total_count 0" in ver
    assert "snapshot 4 metadata files only" in ver
    assert d["authors"] == ["Theo Zimmermann", "Markus Käppeler", "Abhinav Valada"]
    assert "University of Freiburg" in d["affiliations"][0] and "equal contribution" in d["affiliations"][0]
    pp = d["project_page"]
    assert "https://focusformer3d.cs.uni-freiburg.de" in pp and "HTTP 200" in pp
    assert "Code (soon)" in pp and "no GitHub/Hugging Face link" in pp
    assert "GitHub exact-title/FocusFormer3D searches total_count 0" in pp
    assert "arXiv nonexclusive-distrib 1.0" in d["license"]["paper"]
    lic = d["license"]["repo"]
    assert "No public FocusFormer3D code/weights repo or LICENSE found" in lic
    assert "EVA-02" in lic and "nuScenes/Argoverse 2" in lic
    deps = d["license"]["deps"]
    assert "No FocusFormer3D code/requirements/weights released" in deps
    assert "EVA-02 ViT-L" in deps and "single RTX 3090" in deps and "local host lacks GPU/CUDA" in deps
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    w = d["weights"]["available"]
    assert "No public FocusFormer3D checkpoints/weights or code found" in w and "Code (soon)" in w
    assert "not downloaded" in w
    assert d["code"]["available"] is False and d["code"]["verified"] is False
    assert d["code"]["repo"] is None and d["code"]["commit"] is None
    rs = d["code"]["release_scope"]
    assert "No public FocusFormer3D code/weights repo found" in rs and "Code (soon)" in rs
    assert "total_count 0" in rs and "snapshot 4 metadata files only" in rs
    assert "no code/, no cpu_check_output.txt, no commits.txt" in rs
    cc = d["code"]["cpu_check"]
    assert "4 metadata files only" in cc and "no code available to run" in cc
    assert "no FocusFormer3D/EVA-02/Sparse4Dv3/nuScenes/Argoverse 2/GPU/CUDA/CARLA run" in cc
    assert "no __pycache__/.pyc/.pytest_cache" in cc

    assert audit["arxiv"] == "2612.28607v1" and audit["paper_date"] == "2026-12-17"
    assert audit["paper_tables"] == 12 and audit["paper_figures"] == 8
    assert audit["paper_html_tables"] == 12 and audit["paper_html_figures"] == 8
    assert audit["paper_license"] == "arXiv nonexclusive-distrib 1.0"
    assert "No comments field" in audit["paper_comments"] and "855,343 bytes" in audit["paper_comments"]
    assert "cs.CV + cs.RO" in audit["paper_venue"]
    assert audit["authors"] == d["authors"] and "Freiburg" in " ".join(audit["affiliations"])
    assert audit["repo_link"] is None and audit["repo_verified"] is False and audit["commit"] is None
    assert "No public FocusFormer3D code/weights repo found" in audit["repo_status"]
    assert "Code (soon)" in audit["repo_status"] and "total_count 0" in audit["repo_status"]
    assert "arXiv nonexclusive-distrib 1.0" in audit["repo_license"] and "nuScenes/Argoverse2/EVA-02" in audit["repo_license"]
    assert audit["weights_verified"] is False and audit["weights_downloaded"] is False
    assert audit["dataset_verified"] is False and audit["dataset_downloaded"] is False
    lc = audit["local_code_check"]
    assert "Snapshot 4 metadata files only" in lc and "no code/ or cpu_check_output.txt/commits.txt" in lc
    assert "no caches" in lc and "test_focusformer3d_contract.py passes" in lc
    assert "2612.28607v1" in source and "2612.28607" in abstract
    assert "未实测" in source and "未实测" in abstract and "未实测" in audit["notes"]
    assert d["unmeasured"] == "未实测" and any("未实测" in n for n in d["notes"])
    assert "does not change" in source.lower() and "does not change" in abstract.lower()

    pipe = d["method"]["pipeline"]
    assert "camera-only efficient ViT-based 3D object detection and tracking" in pipe
    assert "class-agnostic depth-weighted objectness heatmap" in pipe
    assert "H=2*sigma(delta*d_bar)-1" in pipe and "delta=0.1" in pipe
    assert "quadtree" in pipe and "hard token budget T per camera image" in pipe
    assert "EVA-02 ViT-L" in pipe and "block-diagonal attention mask" in pipe
    assert "continuous leaf positions" in pipe and "Token Neck" in pipe
    assert "59.9% lower neck latency" in pipe and "Sparse4Dv3" in pipe and "StreamPETR" in pipe
    assert "100 epochs nuScenes/80 epochs Argoverse 2 at 2Hz" in pipe
    assert "1024x2048 L=6 T=2048" in pipe
    ev = d["method"]["evaluation"]
    assert "nuScenes validation detection" in ev and "Argoverse 2 validation long-range 150 m" in ev
    assert "single RTX 3090 batch 1 FP32" in ev
    assert "Table 2 protocol TF32 disabled + profiler attached" in ev

    mr = d["metrics_results"]
    assert "nuScenes validation" in mr["dataset"] and "no CARLA/closed-loop" in mr["dataset"]
    assert "未实测" in mr["dataset"]
    hl = mr["headline"]
    assert "tokens 3072->376 (8.2x fewer)" in hl and "inference 756->224 ms (3.4x speedup)" in hl
    assert "NDS 66.5->65.8 (-0.7)" in hl and "mAP 58.5->57.3" in hl
    t1 = mr["table1_nuscenes_detection"]
    assert "Sparse4Dv3 384x768 64.2/54.6" in t1 and "FocusFormer3D 62.9/52.4" in t1
    assert "107.4 [-67.6%]/65.0 [-77.3%]/165.0 [-51.1%]" in t1
    assert "Sparse4Dv3 512x1536 66.5/58.5" in t1 and "FocusFormer3D 65.8/57.3" in t1
    assert "223.6 [-70.4%]/173.1 [-75.3%]/357.5 [-53.8%]" in t1
    assert "StreamPETR 384x768 59.6/50.9" in t1 and "FocusFormer3D(StreamPETR) 61.0/51.7" in t1
    assert "127.6 [-63.8%]/82.7 [-74.2%]/180.2 [-49.7%]" in t1
    assert "StreamPETR 512x1536 62.5/54.8" in t1 and "FocusFormer3D(StreamPETR) 62.5/53.9" in t1
    t2 = mr["table2_store3d_protocol"]
    assert "Sparse4Dv3 384x768 64.2/54.6/2.1/516.6" in t2
    assert "FocusFormer3D 62.9/52.4/5.5 (+160.7%)/197.1 (-61.9%)" in t2
    assert "Sparse4Dv3 512x1536 66.5/58.5/0.9/1134.5" in t2
    assert "FocusFormer3D 65.8/57.3/3.1 (+240.8%)/453.2 (-60.0%)" in t2
    t3 = mr["table3_nuscenes_tracking"]
    assert "Sparse4Dv3 384x768 0.608/0.962/0.688/0.785/0.541/0.569" in t3
    assert "FocusFormer3D 0.582/0.997/0.664/0.762/0.512/0.583" in t3
    assert "Sparse4Dv3 512x1536 0.657/0.880/0.725/0.812/0.591/0.558" in t3
    assert "FocusFormer3D 0.605/0.991/0.683/0.782/0.535/0.612" in t3
    t4 = mr["table4_argoverse2"]
    assert "Sparse4Dv3 512x1024 24.1/31.8" in t4 and "FocusFormer3D 22.4/29.7" in t4
    assert "230.2 [-74.4%]/162.3 [-80.4%]/310.2 [-68.2%]" in t4
    assert "Far3D 1536x1536 23.9/31.6" in t4 and "FocusFormer3D far-range 1024x2048 24.8/32.9" in t4
    assert "525.3/442.3/753.7" in t4 and "~8.9x faster" in t4
    t5 = mr["table5_ablations"]
    assert "FocusFormer3D 65.82/57.33/0.653/223.6" in t5
    assert "entropy-driven split 59.12 (-6.70)/47.63 (-9.70)/0.488 (-0.165)/190.9 (-14.6%)" in t5
    assert "token pruning 65.20 (-0.62)/56.20 (-1.13)/0.647 (-0.006)/215.5 (-3.6%)" in t5
    assert "oracle heatmap 70.54 (+4.72)/65.39 (+8.06)/0.718 (+0.065)" in t5
    assert "binary targets 63.30 (-2.52)/53.01 (-4.32)/0.593 (-0.060)/221.4 (-1.0%)" in t5
    t6 = mr["table6_reconstruction"]
    assert "51.4 ms neck / 254.8 ms E2E" in t6 and "20.6 ms (-59.9%) / 223.6 ms (-12.2%)" in t6
    t7 = mr["table7_compute_memory"]
    assert "Sparse4Dv3 384x768 336.7/5144/4779/301/1934" in t7
    assert "FocusFormer3D 338.6/942 (-81.7%)/690 (-85.6%)/189/1791 (-7.4%)" in t7
    assert "Sparse4Dv3 512x1536 336.7/12954/12087/803/4006" in t7
    assert "FocusFormer3D 338.6/2638 (-79.6%)/2070 (-82.9%)/504/2658 (-33.6%)" in t7
    t8 = mr["table8_component_latency"]
    assert "Sparse4Dv3 E2E 757.9 vs FocusFormer3D 230.4 (3.3x)" in t8
    assert "heatmap net 28.2/encoder 18.1/decoder 10.0" in t8
    t11 = mr["table11_range"]
    assert "512x1024 FocusFormer3D <50m 46.7/36.0 vs Sparse4Dv3 49.2/38.4" in t11
    assert "far-range 1024x2048 <50m 49.1/38.1, 50-150m 11.9/8.3, full 32.9/24.8" in t11
    t12 = mr["table12_weather_illumination"]
    assert "rain 70.5/63.6/0.700 vs FocusFormer3D 70.8/63.1/0.705" in t12
    assert "night 40.7/33.9/0.569 vs 40.5/35.0/0.547" in t12
    assert "Class-wise mean AP 57.3 vs 58.5" in t12
    lim = mr["limitations"]
    assert "heatmap supervision designed for 3D object detection" in lim
    assert "online vectorized HD mapping and 3D occupancy prediction" in lim
    assert "oracle GT-box heatmap surpasses dense Sparse4Dv3" in lim
    assert "no CARLA/closed-loop/real-vehicle evaluation" in lim
    assert "code/weights still Code (soon)/no repo" in lim and "未实测" in lim

    ca = d["code_audit"]
    assert "No public FocusFormer3D code/weights repo found" in ca["repo_check"]
    assert "Code (soon)" in ca["repo_check"] and "total_count 0" in ca["repo_check"]
    assert ca["contents"].startswith("Snapshot 4 metadata files only")
    assert "no code/, no cpu_check_output.txt, no commits.txt" in ca["contents"]
    tr = ca["tests_runtime"]
    assert "4 metadata files only" in tr and "no code available to run" in tr
    assert "no FocusFormer3D/EVA-02/Sparse4Dv3/nuScenes/Argoverse2/GPU/CUDA/CARLA run" in tr
    assert "no __pycache__/.pyc/.pytest_cache" in tr
    ln = ca["license_note"]
    assert "Paper arXiv nonexclusive-distrib 1.0" in ln and "no public FocusFormer3D code/weights repo or LICENSE" in ln
    assert "nuScenes/Argoverse2/EVA-02/Sparse4Dv3/StreamPETR" in ln

    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False and comp["b2d_eval"] is False
    assert comp["carla_eval"] is False and comp["work_zone"] is False
    assert comp["code_available"] is False and comp["weights_downloaded"] is False
    assert comp["s5_relevant"] is False and comp["s7_candidate"] is False
    assert "No public FocusFormer3D code/weights repo or LICENSE" in comp["blockers"][0]
    assert "Offline camera-only 3D detection/tracking on nuScenes/Argoverse 2" in comp["blockers"][1]
    assert "Requires EVA-02 ViT-L pretrained weights" in comp["blockers"][2]
    assert "no code/weights/data locally; all results 未实测" in comp["blockers"][2]
    assert "class-wise/range/night gaps" in comp["blockers"][3]
    assert "watchlist only" in comp["s7_role"].lower() and "does not change" in comp["s7_role"].lower()
    assert "AlignDrive→SparseDriveV2→HiP-AD order" in comp["s7_role"]
    assert "SafeDriveVLA fallback" in comp["s7_role"] and "S5 LEAD/CaRL teacher route" in comp["s7_role"]
    assert "watchlist only" in comp["s5_relation"].lower()

    root_files = sorted(p.name for p in REPO.iterdir() if p.is_file())
    assert root_files == ["ABSTRACT.md", "FACTS.json", "SOURCE.md", "repo_audit.json"], root_files
    assert sorted(p.name for p in REPO.iterdir()) == root_files
    assert not (REPO / "code").exists() and not (REPO / "cpu_check_output.txt").exists() and not (REPO / "commits.txt").exists()
    assert not any(REPO.rglob("__pycache__")) and not any(REPO.rglob("*.pyc")) and not any(REPO.rglob(".pytest_cache"))

    print("OK: FocusFormer3D paper/HTML v1/project page/GitHub search metadata contract check (CPU only).")
    print("  arXiv 2612.28607v1 (2026-12-17, cs.CV+cs.RO, full HTML 855,343B, 12 tables/8 figures, paper arXiv nonexclusive-distrib 1.0; 3 authors Freiburg, equal contribution; project page HTTP 200 Code (soon), GitHub search total_count 0; snapshot 4 metadata files only)")
    print("  method: frozen objectness heatmap-guided quadtree adaptive patch sizes + hard token budget + packed variable-length EVA-02 ViT-L (interpolated abs pos emb + continuous RoPE, block-diagonal cross-view mask) + per-token SimFPN-equivalent neck + Sparse4Dv3/StreamPETR heads; nuScenes/Argoverse 2; RTX3090 batch1 FP32")
    print("  results (未实测): 512x1536 Sparse4Dv3 66.5/58.5 NDS/mAP 755.9 ms -> FocusFormer3D 65.8/57.3 223.6 ms (756->224 ms 3.4x, 3072->376 tokens 8.2x); 384x768 64.2/54.6 -> 62.9/52.4 (107.4 ms -67.6%, p99 165.0 -51.1%); Argoverse 2 far-range 1024x2048 24.8 CDS/32.9 mAP vs Far3D 23.9/31.6; neck 51.4->20.6 ms -59.9%; GFLOPs 5144->942 -81.7%")
    print("  caveats: no code/weights/data (Code soon, no repo), no CARLA/closed-loop/real-world; class/range/night gaps; S7/S5 camera-only 3D detection/tracking tokenization/quadtree/far-range efficiency watchlist; not policy/teacher; does not change AlignDrive→SparseDriveV2→HiP-AD order, SafeDriveVLA fallback, or S5 LEAD/CaRL teacher route; 未实测")


if __name__ == "__main__":
    main()
