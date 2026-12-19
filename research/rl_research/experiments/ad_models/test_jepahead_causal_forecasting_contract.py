#!/usr/bin/env python3
"""CPU-only JEPAhead paper/HTML v2 contract check."""
from __future__ import annotations

import json
import sys

sys.dont_write_bytecode = True
from pathlib import Path

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/jepahead_causal_forecasting")


def main() -> None:
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()

    assert d["model"].startswith("JEPAhead: From Inpainting to Causal Forecasting for Urban Driving")
    assert d["title"] == "JEPAhead: From Inpainting to Causal Forecasting for Urban Driving"
    assert d["arxiv"] == "2611.08657"
    ver = d["version"]
    assert "v2" in ver and "2026-11-05T20:06:13Z" in ver and "2026-11-25T14:02:55Z" in ver
    assert "cs.CV primary+cs.AI" in ver and "7 pages, 2 figures" in ver and "no journal ref/DOI" in ver
    assert "2 numbered figures (Fig. 1–2)/3 numbered tables (Tables 1–3)" in ver
    assert "CC BY 4.0" in ver and "no project page/code/data/weights URL" in ver
    assert d["authors"] == ["Daniel G. P. Petrini", "Davi Pincinato", "Fabio Grassiotto", "Pedro L. F. Prado", "Alexandre F. S. Osorio", "Raphael V. Ramos", "Felipe Pamboukian"]
    aff = " ".join(d["affiliations"])
    assert "Eldorado Research Institute" in aff and "University of Campinas" in aff and "daniel.petrini@eldorado.org.br" in aff
    assert "total_count 0" in d["project_page"] and "N/A" in d["project_page"]
    assert "CC BY 4.0" in d["license"]["paper"] and "No public repo/LICENSE" in d["license"]["repo"]
    assert "CARLA Town12" in d["license"]["deps"] and "PDM-Lite" in d["license"]["deps"]
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    c = d["code"]
    assert c["available"] is False and c["verified"] is False and c["commit"] is None
    assert "No public repo found" in c["repo"] and "total_count 0" in c["repo"]
    assert "paper-only; snapshot root 4 metadata files only" in c["release_scope"]
    cc = c["cpu_check"]
    assert "No code to execute" in cc and "2 numbered figures/3 numbered tables" in cc
    assert "no public repo/data/weights" in cc and "no caches" in cc and "test_jepahead_causal_forecasting_contract.py passes" in cc

    pipe = d["method"]["pipeline"]
    assert "pretrained V-JEPA1 predictor" in pipe and "keeping V-JEPA ViT-L/16 encoder frozen" in pipe
    assert "24 blocks, embedding 1024, 16 heads" in pipe and "16 temporal groups" in pipe and "196 spatial tokens =3136 tokens" in pipe
    assert "12 blocks, embedding 384, 16 heads, 23.9M params" in pipe and "1568 tokens" in pipe and "4704 tokens" in pipe
    assert "group-granularity additive causal attention mask" in pipe and "memory-efficient attention" in pipe
    assert "K+H=24 groups" in pipe and "s_y = s_x[K-1] + Δ" in pipe
    assert "3.97M params (6.0× fewer)" in pipe and "6.97M params" in pipe and "2.76M training only" in pipe
    assert "1.0 L_cos + 0.5 L_sl1 + 0.5 L_delta + 0.2 L_deltadir + 0.1 L_accel" in pipe
    assert "peak lr 6e-4" in pipe and "1.5e-3" in pipe
    ev = d["method"]["evaluation"]
    assert "1218/174/348 train/val/test routes" in ev and "6368/931/1773 samples" in ev
    assert "591 samples from 301 routes" in ev
    assert "original cos 0.8478, top25 0.7113, top10 0.6508, retrieval@1 0.6904, retrieval@5 0.8479, std ratio 0.984, Fréchet 5.95" in ev
    assert "compact 0.8421/0.7021/0.6414/0.5882/0.7728/0.934/5.28" in ev
    assert "persistence 0.7814/0.5309/0.4249/0.5529/0.7418/1.018/2.52" in ev
    assert "69.0% vs compact 58.8%/persistence 55.3%" in ev
    assert "2AFC within-route temporal discrimination" in ev and "91.9% vs persistence 87.4%" in ev
    assert "original 0.914/0.829/0.739/0.709/0.638/0.602/0.579/0.513" in ev
    assert "ratio o/p 1.07/1.16/1.19/1.26/1.30/1.45/1.45/1.43" in ev
    assert "original L1 0.0612, top10% L1 0.1594, PSNR 21.01, LPIPS 0.2926, LPIPS top10% 0.3784" in ev
    assert "oracle 0.0443/0.0869/23.51/0.2269/0.2711" in ev
    assert "0.16 mIoU" in ev and "0.13 persistence" in ev and "15 percentage points" in ev
    assert "All numbers 未实测." in ev
    en = d["method"]["evaluation_note"]
    assert "Action-free latent forecasting/representation analysis on CARLA Town12" in en
    assert "not a driving policy/planner" in en and "未实测" in en

    mr = d["metrics_results"]
    assert "CARLA Town12" in mr["dataset"] and "591-candidate" in mr["dataset"] and "all numbers 未实测" in mr["dataset"]
    assert "original cos 0.8478" in mr["results"] and "Table 2 horizon retrieval ratio o/p 1.07@h1→1.43@h8" in mr["results"]
    assert "Table 3 L1 0.0612" in mr["results"] and "all numbers 未实测" in mr["results"]
    lim = mr["limitations"]
    assert "No dedicated Limitations section" in lim and "downstream driving task utility not established" in lim
    assert "persistence is a strong baseline" in lim and "CARLA Town12 single simulator/PDM-Lite expert" in lim
    assert "no public code/weights/data" in lim and "未实测" in lim

    ca = d["code_audit"]
    assert "No public repo/project page found" in ca["repo_check"] and "total_count 0" in ca["repo_check"]
    assert "Root 4 metadata files only" in ca["contents"] and "no code/" in ca["contents"] and "weights/datasets" in ca["contents"]
    tr = ca["tests_runtime"]
    assert "no code to execute" in tr and "2 numbered figures/3 numbered tables" in tr and "no caches" in tr
    assert "Paper CC BY 4.0" in ca["license_note"] and "no public repo/LICENSE" in ca["license_note"]

    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False and comp["b2d_eval"] is False
    assert comp["carla_eval"] is False and comp["work_zone"] is False
    assert comp["code_available"] is False and comp["weights_downloaded"] is False
    assert comp["s5_relevant"] is False and comp["s7_candidate"] is False
    assert "Frozen V-JEPA latent action-free causal forecasting/representation analysis" in comp["blockers"][0]
    assert "No public repo/code/data/weights" in comp["blockers"][1]
    assert "Offline representation retrieval/pixel metrics only" in comp["blockers"][2] and "未实测" in comp["blockers"][2]
    assert "watchlist only" in comp["s7_role"].lower() and "CARLA world-model/latent forecasting representation analysis" in comp["s7_role"]
    assert "does not change" in comp["s7_role"].lower() and "AlignDrive→SparseDriveV2→HiP-AD order" in comp["s7_role"]
    assert "SafeDriveVLA fallback" in comp["s7_role"] and "S5 LEAD/CaRL teacher route" in comp["s7_role"]
    assert "watchlist only" in comp["s5_relation"].lower()
    assert d["unmeasured"] == "未实测" and any("未实测" in n for n in d["notes"])

    assert audit["arxiv"] == "2611.08657v2" and audit["paper_date"] == "2026-11-25"
    assert audit["paper_tables"] == 3 and audit["paper_figures"] == 2
    assert audit["paper_html_tables"] == 3 and audit["paper_html_figures"] == 2
    assert audit["paper_main_tables"] == 3 and audit["paper_supp_tables"] == 0
    assert audit["paper_main_figures"] == 2 and audit["paper_supp_figures"] == 0
    assert audit["paper_license"] == "CC BY 4.0"
    assert "7 pages, 2 figures" in audit["paper_comments"] and "2 numbered figures" in audit["paper_comments"]
    assert "cs.CV/cs.AI" in audit["paper_venue"] and "no journal ref/DOI" in audit["paper_venue"]
    assert audit["authors"] == d["authors"]
    aa = " ".join(audit["affiliations"])
    assert "Eldorado Research Institute" in aa and "University of Campinas" in aa
    assert "total_count 0" in audit["project_page"]
    assert audit["repo_link"] is None and audit["repo_verified"] is False and audit["commit"] is None
    rs2 = audit["repo_status"]
    assert "No public repo/code/data/weights" in rs2 and "total_count 0" in rs2 and "root 4 metadata files only" in rs2
    assert "CC BY 4.0" in audit["repo_license"] and "No public repo/LICENSE" in audit["repo_license"]
    assert audit["weights_verified"] is False and audit["weights_downloaded"] is False
    assert audit["dataset_verified"] is False and audit["dataset_downloaded"] is False
    lc = audit["local_code_check"]
    assert "No code released/executable" in lc and "2 numbered figures/3 numbered tables" in lc
    assert "test_jepahead_causal_forecasting_contract.py passes" in lc
    assert "2611.08657v2" in abstract and "2611.08657v2" in source
    assert "CC BY 4.0" in abstract and "CC BY 4.0" in source
    assert "未实测" in abstract and "未实测" in source and "未实测" in audit["notes"]
    assert "does not change" in abstract.lower() and "does not change" in source.lower()
    assert "root 4 metadata files only" in abstract and "root 4 metadata files only" in source

    root_files = sorted(p.name for p in REPO.iterdir() if p.is_file())
    assert root_files == ["ABSTRACT.md", "FACTS.json", "SOURCE.md", "repo_audit.json"], root_files
    assert sorted(p.name for p in REPO.iterdir()) == ["ABSTRACT.md", "FACTS.json", "SOURCE.md", "repo_audit.json"]
    assert not (REPO / "code").exists()
    assert not (REPO / "commits.txt").exists() and not (REPO / "cpu_check_output.txt").exists()
    assert not any(REPO.rglob("__pycache__")) and not any(REPO.rglob("*.pyc")) and not any(REPO.rglob(".pytest_cache"))

    print("OK: JEPAhead paper/HTML v2 contract check (CPU only).")
    print("  arXiv 2611.08657v2 (v1 2026-11-05/v2 2026-11-25, cs.CV+cs.AI, 7 pages/2 figures, HTML 3 numbered tables/2 numbered figures, paper CC BY 4.0; Eldorado Research Institute/Unicamp); no public repo/code/data/weights; snapshot root 4 metadata files only")
    print("  study (未实测): frozen V-JEPA ViT-L/16 + causal predictor (23.9M params; 32-frame context/16 groups -> 8 future groups/16 frames; 4704 tokens; group causal attention; residual); CARLA Town12 PDM-Lite 1218/174/348 routes; 591-candidate retrieval top-1 69.0% vs persistence 55.3%; cos 0.8478; L1 0.0612 vs 0.0636; oracle 0.0443; horizon ratio 1.07->1.43; linear-probe 0.16 vs 0.13 mIoU")
    print("  CPU-only audit: no code to execute; no GPU/CUDA/CARLA/data/weights; no caches; no S7 fixed-rig6V/B2D/S5/LEAD; watchlist only for CARLA world-model/latent forecasting representation analysis; not policy/teacher; does not change AlignDrive→SparseDriveV2→HiP-AD order, SafeDriveVLA fallback, or S5 LEAD/CaRL teacher route; 未实测")


if __name__ == "__main__":
    main()
