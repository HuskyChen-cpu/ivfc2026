#!/usr/bin/env python3
"""CPU-only FIDAGENT paper-only metadata/license contract check."""
from __future__ import annotations
import json
import sys

sys.dont_write_bytecode = True
from pathlib import Path

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/fidagent")


def main() -> None:
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()

    assert d["model"].startswith("FIDAGENT") and d["arxiv"] == "2612.19864"
    assert "v1" in d["version"] and "2026-12-12" in d["version"] and "cs.SE" in d["version"]
    assert "12 pages" in d["version"] and "6 figures" in d["version"] and "6 tables" in d["version"]
    assert "CC BY 4.0" in d["version"]
    assert d["license"]["paper"] == "CC BY 4.0"
    assert "no GitHub repo" in d["license"]["repo"] and "anonymous.4open.science" in d["license"]["repo"]
    assert "NOT downloaded" in d["license"]["repo"]
    assert len(d["authors"]) == 4 and d["authors"][0] == "Md Wasiul Haque" and d["authors"][-1] == "Md Rayhanur Rahman"
    assert any("University of Alabama" in a for a in d["affiliations"])
    assert d["code"]["available"] is False and d["code"]["verified"] is False and d["code"]["repo"] is None and d["code"]["commit"] is None
    assert "anonymous.4open.science" in d["code"]["release_scope"]
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    assert audit["repo_verified"] is False and audit["repo_link"] is None and audit["commit"] is None
    assert audit["paper_pages"] == 12 and audit["paper_tables"] == 6 and audit["paper_figures"] == 6
    assert audit["paper_license"] == "CC BY 4.0"
    assert "2612.19864v1" in source and "anonymous.4open.science" in source and "未实测" in source
    assert "does not change" in abstract and "未实测" in abstract and "watchlist" in abstract.lower()

    mr = d["metrics_results"]
    assert "701 compile" in mr["rq1_first_shot"] and "2,259 fail" in mr["rq1_first_shot"]
    assert "237 of 473" in mr["rq1_first_shot"] and "69->236" in mr["rq1_first_shot"]
    assert "701 -> 1,575" in mr["rq2_repair"] and "654 of these artifacts are empty" in mr["rq2_repair"]
    assert "72% local-definition rate" in mr["rq2_repair"]
    assert "652 linked LLM harnesses" in mr["rq3_target_fidelity"]
    assert "only two of 652" in mr["rq3_target_fidelity"] and "only one executes target-file code" in mr["rq3_target_fidelity"]
    assert "Phi=1/652 ~0.15%" in mr["rq3_target_fidelity"]
    assert "289 linked static-context" in mr["rq3_target_fidelity"]
    assert "615 linked harnesses crash-free" in mr["rq3_target_fidelity"]
    assert "37 original crashes, 57 re-execution" in mr["rq3_target_fidelity"]
    assert "none contains Autoware frame" in mr["rq3_target_fidelity"]
    assert "single Autoware revision" in mr["threats_limits"] and "two local models" in mr["threats_limits"]
    assert "4,096-token budget" in mr["threats_limits"] and "linking excludes Autoware libraries" in mr["threats_limits"]
    assert "no statistical claims" in mr["threats_limits"]
    assert d["compatibility"]["code_available"] is False
    assert d["compatibility"]["ad_software_testing_assurance"] is True
    assert d["compatibility"]["autoware_fuzz_harness_audit"] is True
    assert "watchlist" in d["compatibility"]["s7_role"] and "does not change" in d["compatibility"]["s7_role"]
    assert "no S5" in d["compatibility"]["s5_relation"]
    assert "未实测" in d["notes"][-1]

    files = sorted(p.name for p in REPO.iterdir() if p.is_file())
    assert files == ["ABSTRACT.md", "FACTS.json", "SOURCE.md", "repo_audit.json"], files
    assert not (REPO / "code").exists()

    print("OK: FIDAGENT paper-only metadata/license contract check (CPU only).")
    print("  arXiv 2612.19864v1 (2026-12-12, cs.SE/cs.AI, 12 pages/6 figures/6 tables; CC BY 4.0; University of Alabama; no venue)")
    print("  paper-only: no GitHub repo; anonymous.4open.science replication package URL not downloaded/verified; snapshot 4 files; no code/weights/data; no GPU/CARLA")
    print("  method: FIDAGENT target-fidelity-centered evaluation of LLM fuzz harness generation+compiler-guided repair on Autoware ROS2 Humble; static analysis185 pkgs/1,857 files/786 ROS interfaces/2,749 conditional sites ->740 targets in34 pkgs/107 files; codestral:22b+gpt-oss:20b × static-context/no-ctx + deterministic baseline =3,700 artifact sets (2,960 LLM); R=3 repair rounds/4,096-token budget; clang++14 ASan+UBSan libFuzzer60s; linking excludes Autoware libs; six gates G1-G6 (completeness/compile/link/DWARF target-file presence/runtime target-file execution/sanitizer crash attribution), L1-L3")
    print("  results (paper): first-shot 701/2,960 compile/2,259 fail; 237/473 reasoning static-context successes empty from truncation; repair raises compiling 701→1,575 but654 empty vacuous success; stub convergence72% local-definition before linking; 652 linked LLM harnesses only two contain target-file code, one executes it Phi=1/652~0.15%; reasoning289 linked static-context none contains Autoware code (188 coverage features avg); 615 crash-free disconfirmations unsubstantiated; 166 empty logs/168 reexec startup failures; 37 original/57 reexec crashes none has Autoware frame; threats single revision/two models/specific prompts/4,096 tokens/3 rounds/linking excludes libs/descriptive no statistical claims")
    print("  caveats AD software assurance/agentic testing on Autoware ROS2 stack, not AD planner/CARLA environment/fixed-rig6V/6x2/B2D0.0.4/S5 work-zone/LEAD; no code repo; anonymous replication not downloaded; watchlist; not S7/S5; 未实测")


if __name__ == "__main__":
    main()
