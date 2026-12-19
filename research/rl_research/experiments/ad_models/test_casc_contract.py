#!/usr/bin/env python3
"""CPU-only CASC paper/HTML/project-site metadata/license contract check."""
from __future__ import annotations

import json
import sys

sys.dont_write_bytecode = True
from pathlib import Path

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/casc")


def main() -> None:
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()

    assert d["model"] == "CASC (Cross-Attention Safety Critic)"
    assert d["title"] == "CASC: Cross-Attention Safety Critic for Failure Prediction and Mitigation"
    assert d["arxiv"] == "2612.04466"
    assert "v1" in d["version"] and "2026-12-02" in d["version"] and "cs.RO primary + cs.AI" in d["version"]
    assert "no comments/journal reference" in d["version"]
    assert "2 numbered tables/14 figures" in d["version"]
    assert "PDF not downloaded" in d["version"]
    assert "paper CC BY 4.0" in d["version"] and "project-site repo only" in d["version"]
    assert "no venue/journal reference/acceptance" in d["venue"]
    assert len(d["authors"]) == 11 and d["authors"][0] == "William Sharpless" and d["authors"][-1] == "Marco Pavone"
    for aff in ["NVIDIA", "University of California, San Diego", "University of Washington", "Princeton University", "Stanford University"]:
        assert aff in d["affiliations"]
    assert "CC BY 4.0" in d["license"]["paper"]
    assert "project site GitHub willsharpless/casc-site" in d["license"]["repo"]
    assert "NO root LICENSE" in d["license"]["repo"]
    assert "no ML code/weights/data" in d["license"]["repo"]
    assert "Cross-Attention Safety Critic (CASC) readout on frozen VLM K/V cache" in d["license"]["deps"]
    assert "27 queries = 9 safety targets at 1/3/6s" in d["license"]["deps"]
    assert "8 code-as-evaluator predicates" in d["license"]["deps"]
    assert "3,988-scene medium corpus x100 A2 draws" in d["license"]["deps"]
    assert "280,402 failure-enriched scenes x6 draws" in d["license"]["deps"]
    assert d["code"]["available"] is False and d["code"]["verified"] is False
    assert d["code"]["repo"] is None and d["code"]["commit"] is None
    assert "project-site repo only" in d["code"]["release_scope"]
    assert "snapshot metadata-only 4 files" in d["code"]["release_scope"]
    assert "no implementation code to execute" in d["code"]["cpu_check"]
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    assert "no public implementation code/weights/checkpoints found" in d["weights"]["available"]
    assert audit["repo_verified"] is True and audit["commit"] == "9413df23779555ea6b24cf260aefb6a24c6c8731"
    assert audit["paper_tables"] == 2 and audit["paper_figures"] == 14
    assert audit["paper_license"] == "CC BY 4.0"
    assert "NO root LICENSE" in audit["repo_license"] and "no ML code/weights/data" in audit["repo_license"]
    assert audit["project_page"] == "https://willsharpless.github.io/casc-site/"
    assert audit["weights_verified"] is False and audit["weights_downloaded"] is False
    assert "2612.04466v1" in source and "9413df23779555ea6b24cf260aefb6a24c6c8731" in source
    assert "2 numbered tables/14 figures" in source and "CC BY 4.0" in abstract
    assert "未实测" in source and "未实测" in abstract
    assert "does not change" in abstract and "does not change" in source
    assert "watchlist" in abstract.lower() and "watchlist" in source.lower()
    assert "??" not in json.dumps(d, ensure_ascii=False)

    mr = d["metrics_results"]
    assert "joint failed draws 24.763%" in mr["corpus_table1_2"]
    assert "joint failed draws 30.448%, mean v|v<0 -0.532, any fail 141,621" in mr["corpus_table1_2"]
    assert "Table 2 failure-enriched corpus 280,402 scenes x6 A2 draws" in mr["corpus_table1_2"]
    assert "strongest failure prediction vs zero-shot frontier VLMs" in mr["failure_prediction"]
    assert "15-25 F1 points; CASC catches 25% more mean failures than A2 VLM" in mr["failure_prediction"]
    assert "multi-predicate training improves collision/lateral/rear-end/joint F1 by 3-35 points" in mr["failure_prediction"]
    assert "pedestrian F1 drops 19.2->12.2" in mr["failure_prediction"]
    assert "with K=6 AE samples, joint failures reduced by up to 25%" in mr["failure_mitigation"]
    assert "per-predicate reductions 15% pedestrian to 40% fast off-road; 803 failures prevented" in mr["failure_mitigation"]
    assert "with only K=2 samples (one additional candidate draw), overall failures reduced by 15%, preventing 499 failures" in mr["failure_mitigation"]
    assert "direct candidate safety from K/V without scene-distribution prediction reduces failure reduction by 15%" in mr["failure_mitigation"]
    assert "CASC requires substantial data and quantitative safety specifications" in mr["limits"]
    assert "targets estimated from non-reactive simulations" in mr["limits"]
    assert "evaluation limited to autonomous driving" in mr["limits"]
    assert "no public implementation code/weights/data" in mr["limits"]

    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False
    assert comp["b2d_eval"] is False and comp["carla_eval"] is False and comp["work_zone"] is False
    assert comp["code_available"] is False and comp["safety_critic"] is True
    assert comp["vla_failure_prediction"] is True and comp["candidate_trajectory_selection"] is True
    assert comp["uses_frozen_vlm_kv_cache"] is True and comp["s7_candidate"] is False
    assert "Safety critic/readout for VLA" in comp["blockers"][0]
    assert "Paper-only/project-site only" in comp["blockers"][1]
    assert "Requires substantial failure-enriched data" in comp["blockers"][2]
    assert "Evaluation limited to autonomous-driving" in comp["blockers"][3]
    assert "VLA safety monitoring/mitigation watchlist" in comp["s7_role"]
    assert "does not change" in comp["s7_role"] and "no S5" in comp["s5_relation"]
    assert "未实测" in d["notes"][-1]

    files = sorted(p.name for p in REPO.iterdir() if p.is_file())
    assert files == ["ABSTRACT.md", "FACTS.json", "SOURCE.md", "repo_audit.json"], files
    assert not (REPO / "code").exists()

    print("OK: CASC paper/HTML/project-site metadata/license contract check (CPU only).")
    print("  arXiv 2612.04466v1 (2026-12-02, cs.RO/cs.AI, no comments/journal ref; HTML 2 numbered tables/14 figures; PDF not downloaded; paper CC BY 4.0; NVIDIA/UCSD/UW/Princeton/Stanford; 11 authors)")
    print("  project-site only: https://willsharpless.github.io/casc-site/; GitHub willsharpless/casc-site commit 9413df23779555ea6b24cf260aefb6a24c6c8731 (2026-12-02T17:07:22Z; NO root LICENSE; tree 108 entries/92 blobs/304,711,226B raw; static site assets/paper.pdf 49.6MB; no ML code/weights/data); snapshot 4 metadata files; no GPU/model/closed-loop run")
    print("  method: Cross-Attention Safety Critic readout on frozen VLM K/V cache for MoT-VLAs (A2/A2E/QwenDrive): safety queries per predicate x horizon (A2 27 queries = 9 targets x1/3/6s), query+cached K/V attention, quantile/violation prob/mean min-margin; 8 code-as-evaluator predicates + joint; corpus 3,988 scenes x100 A2 draws and 280,402 failure-enriched scenes x6 draws")
    print("  results (paper HTML, 未实测): Tables 1/2 joint failed draws 24.763%/30.448%, any fail 2,572/141,621; CASC strongest failure prediction vs zero-shot Astra/Opus, K/V MLP probes, SFT/LoRA VLM (SFT 15-25 F1 worse; catches 25% more mean failures than A2 VLM); multi-predicate gains 3-35 F1, pedestrian 19.2->12.2 (1.4% scenes); A2/A2E self-prediction +5-20 F1, QwenDrive little; selection K=2 overall failures -15% (499 fewer), K=6 joint up to -25% (803 prevented; per-predicate 15% pedestrian-40% fast off-road), lowers ADE; direct candidate safety w/o scene distribution reduces failure reduction by 15%")
    print("  caveats: requires substantial data/quantitative safety specs; non-reactive simulation labels may miss closed-loop interactions; AD-only domain; rare predicates weak; no implementation code/weights/data (project site only, NO root LICENSE); no CARLA0.9.16/B2D0.0.4/fixed-rig6V/S7/S5/LEAD; VLA safety critic/mitigation watchlist; not S7/S5; 未实测")


if __name__ == "__main__":
    main()
