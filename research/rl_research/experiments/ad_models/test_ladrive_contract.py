#!/usr/bin/env python3
"""CPU-only LaDrive paper/HTML v1/claimed-repo metadata contract check."""
from __future__ import annotations

import json
import sys
import warnings

sys.dont_write_bytecode = True
from pathlib import Path

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/ladrive")


def main() -> None:
    warnings.filterwarnings("ignore", category=SyntaxWarning)
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()

    assert d["model"].startswith("LaDrive")
    assert d["title"] == "LaDrive: End-to-End Driving Can Be Simpler Than You Think with World-Action Models"
    assert d["arxiv"] == "2612.25437"
    assert "v1" in d["version"] and "2026-12-15" in d["version"] and "cs.CV" in d["version"]
    assert "no comments/journal ref" in d["version"] and "HTML 18 tables/9 figures" in d["version"]
    assert "PDF not downloaded" in d["version"] and "paper CC BY 4.0" in d["version"]
    assert "HTTP 404" in d["version"] and "snapshot 4 metadata files only" in d["version"]
    assert len(d["authors"]) == 7 and d["authors"][0] == "Efstathios Karypidis" and d["authors"][-1] == "Spyros Gidaris"
    aff = " ".join(d["affiliations"])
    assert "valeo.ai" in aff and "Archimedes" in aff and "Tsinghua" not in aff
    assert "Sorbonne" in aff and "National Technical University of Athens" in aff
    assert "404" in d["project_page"] and "Sta8is/LaDrive" in d["project_page"]
    assert "CC BY 4.0" in d["license"]["paper"]
    assert "HTTP 404 on 2026-12-18" in d["license"]["repo"] and "total_count 0" in d["license"]["repo"]
    assert "DINOv2" in d["license"]["deps"] and "NAVSIM" in d["license"]["deps"] and "no code/requirements/weights released" in d["license"]["deps"]
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    assert "HTTP 404 on 2026-12-18" in d["weights"]["available"] and "no LaDrive repo" in d["weights"]["available"]
    assert d["code"]["available"] is False and d["code"]["verified"] is False
    assert "Sta8is/LaDrive" in d["code"]["repo"] and "404" in d["code"]["repo"]
    assert "snapshot 4 metadata files only" in d["code"]["release_scope"]
    assert "no code/ or cpu_check_output.txt" in d["code"]["release_scope"]
    assert "4 metadata files only" in d["code"]["cpu_check"] and "no GPU/CUDA/CARLA" in d["code"]["cpu_check"]

    assert audit["arxiv"] == "2612.25437v1" and audit["paper_date"] == "2026-12-15"
    assert audit["paper_tables"] == 18 and audit["paper_figures"] == 9
    assert audit["paper_license"] == "CC BY 4.0"
    assert audit["authors"] == d["authors"] and audit["project_page"].startswith("none separate")
    assert audit["repo_verified"] is False and "HTTP 404" in audit["repo_status"]
    assert "15 public repos" in audit["repo_status"] and "total_count 0" in audit["repo_status"]
    assert audit["commit"] == "none (repo 404)" and "No accessible code/weights license" in audit["repo_license"]
    assert audit["weights_verified"] is False and audit["weights_downloaded"] is False
    assert audit["dataset_verified"] is False and audit["dataset_downloaded"] is False
    assert "Snapshot 4 metadata files only" in audit["local_code_check"]
    assert "2612.25437v1" in source and "2612.25437" in abstract
    assert "未实测" in source and "未实测" in abstract and "未实测" in audit["notes"]
    assert d["unmeasured"] == "未实测" and any("未实测" in n for n in d["notes"])
    assert "does not change" in source.lower() and "does not change" in abstract.lower()

    pipe = d["method"]["pipeline"]
    assert "frozen" in pipe.lower() and "DINOv2" in pipe and "V-JEPA 2.1" in pipe
    assert "tokenizer" in pipe.lower() and "12 blocks" in pipe and "0.4B" in pipe
    assert "flow matching" in pipe.lower() and "L = L_rec + L_fm^z + L_fm^a" in pipe
    assert "Nc=4,Np=8" in pipe and "readout mask" in pipe

    mr = d["metrics_results"]
    assert "NAVSIM" in mr["dataset"] and "HUGSIM" in mr["dataset"] and "AlpaSim" in mr["dataset"] and "Odyssey" in mr["dataset"]
    assert "No CARLA0.9.16/Bench2Drive0.0.4/fixed-rig6V/S5/LEAD" in mr["dataset"]
    t1 = mr["table1_navsim"]
    assert "LaDrive (DINOv2-B) PDMS 91.1±0.1" in t1 and "91.3±0.1" in t1 and "37.4±0.3" in t1
    assert "LaDrive (V-JEPA 2.1-L) 91.1±0.1 / 91.3±0.1 / 37.0±1.5" in t1
    assert "LaDrive+ (V-JEPA 2.1-L) 91.3 / 91.4 / 36.0±0.2" in t1
    assert "WA-JEPA (4 cam) 91.8/91.7/36.2±2.6" in t1 and "DrivoR 93.1/48.3" in t1
    t2 = mr["table2_closed_loop"]
    assert "48.5±0.9/58.3±1.1" in t2 and "48.6±1.2/58.0±1.0" in t2 and "54.3/63.1" in t2
    assert "94.4±0.2/0.85±0.11" in t2 and "61.8/0.71" in t2
    t3 = mr["table3_representation_ablation"]
    assert "raw 4-layer 89.8/41.6/92.1" in t3 and "joint tokenizer (ours) 91.0/45.7/93.4" in t3
    assert "joint 91.0/47.4/94.6" in t3 and "-3.2 PDMS/-16.5 HD/-5.7 AlpaSim" in t3
    t4 = mr["table4_backbone"]
    assert "V-JEPA 2.1-B 90.9/48.8/94.1" in t4 and "V-JEPA 2.1-L 91.0/47.4/94.6" in t4
    t56 = mr["table5_6_frozen_attention"]
    assert "frozen 91.0/45.7/93.4 vs full fine-tune 90.5/42.6/92.2" in t56
    assert "severed 89.4/38.0/93.2" in t56 and "93.72 PDMS vs 91.26" in t56
    lim = mr["limitations"]
    assert "single front camera" in lim and "planning-score supervision on navhard" in lim
    assert "limited field of view" in lim and "404 on 2026-12-18" in lim
    assert "CARLA0.9.16/B2D0.0.4/fixed-rig6V/S5/LEAD" in lim

    ca = d["code_audit"]
    assert "Sta8is/LaDrive" in ca["repo_check"] and "HTTP 404 on 2026-12-18" in ca["repo_check"]
    assert "15 public repos" in ca["repo_check"] and "total_count 0" in ca["repo_check"]
    assert ca["contents"].startswith("Snapshot 4 metadata files only")
    assert "no weights/data/PDF downloaded" in ca["contents"]
    assert "repo 404" in ca["license_note"]

    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False and comp["b2d_eval"] is False
    assert comp["carla_eval"] is False and comp["work_zone"] is False and comp["code_available"] is False
    assert comp["weights_downloaded"] is False and comp["s5_relevant"] is False and comp["s7_candidate"] is False
    assert "HTTP 404 on 2026-12-18" in comp["blockers"][0]
    assert "external frozen VFMs" in comp["blockers"][1] and "Single front camera" in comp["blockers"][2]
    assert "best-of-10 oracle" in comp["blockers"][3]
    assert "watchlist only" in comp["s7_role"].lower() and "does not change" in comp["s7_role"].lower()
    assert "watchlist only" in comp["s5_relation"].lower()

    root_files = sorted(p.name for p in REPO.iterdir() if p.is_file())
    assert root_files == ["ABSTRACT.md", "FACTS.json", "SOURCE.md", "repo_audit.json"], root_files
    assert sorted(p.name for p in REPO.iterdir()) == root_files
    assert not (REPO / "code").exists() and not (REPO / "cpu_check_output.txt").exists()

    print("OK: LaDrive paper/HTML v1/claimed-repo metadata contract check (CPU only).")
    print("  arXiv 2612.25437v1 (2026-12-15, cs.CV, no comments/journal ref, HTML 18 tables/9 figures, PDF not downloaded, paper CC BY 4.0; 7 authors Efstathios Karypidis/Eloi Zablocki/Alexandre Boulch/Andrei Bursuc/Nikos Komodakis/Matthieu Cord/Spyros Gidaris; Archimedes Athena RC/valeo.ai/NTUA/Sorbonne CNRS ISIR/University of Crete IACM-FORTH; claimed code/weights https://github.com/Sta8is/LaDrive returned HTTP 404 on 2026-12-18; user Sta8is has 15 public repos none LaDrive; GitHub search LaDrive world-action total_count 0; snapshot 4 metadata files only; no code/ or cpu_check_output.txt)")
    print("  method: frozen VFM (DINOv2/DINOv3 image 2Hz or V-JEPA 2.1 video 1Hz; 4 layers) + tokenizer E_phi/D_psi C=256 + single 12-block spatiotemporal DiT ~0.4B; unified scene-action tokens; 2s context+4s future (Nc=4,Np=8 image; Nc=2,Np=4 V-JEPA); asymmetric action->visual readout mask; joint flow matching scene latents+actions (x-pred), stop-grad future latents, L=L_rec(MSE+cosine)+L_fm^z+L_fm^a; one forward pass")
    print("  results (paper HTML v1, 未实测): Table 1 NAVSIM: LaDrive DINOv2-B 91.1±0.1 PDMS/91.3±0.1 v2 navtest EPDMS/37.4±0.3 navhard EPDMS; V-JEPA 2.1-L 91.1±0.1/91.3±0.1/37.0±1.5; LaDrive+ 91.3/91.4/36.0±0.2; comparisons WA-JEPA 91.8/91.7/36.2, DrivoR 93.1/48.3, Drive-JEPA 93.7/87.8; Table 2 closed-loop: DINOv2-B HUGSIM 48.5±0.9/58.3±1.1, Odyssey 36.2/40.0, AlpaSim nuPlan 92.7±0.3/0.56, PAI 47.8±1.8/0.67; V-JEPA-L 48.6±1.2/58.0±1.0, 38.9/40.7, 94.4±0.2/0.85, 52.4±1.0/0.62; LaDrive+ 54.3/63.1, 39.8/50.1, 94.5/0.71, 61.8/0.71; ablations joint tokenizer 91.0/45.7/93.4 vs raw 4-layer 89.8/41.6/92.1; frozen VFM 91.0/45.7/93.4 vs fine-tune 90.5/42.6/92.2; best-of-10 oracle 93.72 vs 91.26")
    print("  caveats: no code/weights repo (404 on 2026-12-18), no license verifiable; external VFMs/benchmarks/data; single front camera/command/imitation, limited FOV, behind planning-score supervision on navhard, single-sample main results, preliminary route conditioning; no LiDAR/radar/6V; no CARLA0.9.16/B2D0.0.4/fixed-rig6V/S5/LEAD; S7/S5 frozen-VFM latent WAM watchlist; not policy/teacher; does not change AlignDrive->SparseDriveV2->HiP-AD order, SafeDriveVLA fallback, or S5 LEAD/CaRL teacher route; 未实测")


if __name__ == "__main__":
    main()
