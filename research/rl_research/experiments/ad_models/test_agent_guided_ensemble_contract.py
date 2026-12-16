#!/usr/bin/env python3
"""CPU-only Agent-Guided Ensemble Planning paper + repo-placeholder metadata check."""
from __future__ import annotations
import json
import sys

sys.dont_write_bytecode = True
from pathlib import Path

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/agent_guided_ensemble")


def main() -> None:
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()

    assert d["model"] == "Agent-Guided Ensemble Planning (AgenticDrive)" and d["arxiv"] == "2612.24279"
    assert "v1" in d["version"] and "2026-12-15" in d["version"] and "cs.RO" in d["version"] and "cs.CV" in d["version"]
    assert "NeurIPS 2026 Workshop" in d["version"] and "1st place" in d["version"]
    assert "8 pages" in d["version"] and "3 figures" in d["version"] and "11 tables" in d["version"]
    assert "nonexclusive-distrib 1.0" in d["version"]
    assert "nonexclusive-distrib 1.0" in d["license"]["paper"]
    assert "NO root LICENSE" in d["license"]["repo"] and "no source code" in d["license"]["repo"]
    assert "Alpamayo 1.5 10B" in d["license"]["deps"] and "GPT-6.1-sol" in d["license"]["deps"]
    assert len(d["authors"]) == 8 and d["authors"][0] == "Weicheng Zheng" and d["authors"][-1] == "Hang Zhao"
    assert any("Tsinghua University" in a for a in d["affiliations"])
    assert any("Shanghai Qi Zhi Institute" in a for a in d["affiliations"])
    assert d["code"]["available"] is False and d["code"]["verified"] is True
    assert d["code"]["repo"] == "https://github.com/Tsinghua-MARS-Lab/AgenticDrive"
    assert d["code"]["commit"] == "58350cf422abf26889eef80d613d2915960b8031"
    assert "report-only placeholder" in d["code"]["release_scope"] and "8 entries" in d["code"]["release_scope"]
    assert "no root LICENSE" in d["code"]["release_scope"] and "no source code/weights/checkpoints" in d["code"]["release_scope"]
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    assert audit["repo_verified"] is True and audit["commit"] == "58350cf422abf26889eef80d613d2915960b8031"
    assert audit["paper_pages"] == 8 and audit["paper_tables"] == 11 and audit["paper_figures"] == 3
    assert "nonexclusive-distrib 1.0" in audit["paper_license"]
    assert "NO root LICENSE" in audit["repo_license"] and "report-only placeholder" in audit["repo_license"]
    assert "2612.24279v1" in source and "58350cf422abf26889eef80d613d2915960b8031" in source and "未实测" in source
    assert "does not change" in abstract and "未实测" in abstract and "watchlist" in abstract.lower()

    mr = d["metrics_results"]
    assert "MARS Lab (ours) 0.8312/0.8292/0.8373" in mr["table2_leaderboard"]
    assert "HKUST VIL x DeepRoute.ai 0.8302/0.8286/0.8350" in mr["table2_leaderboard"]
    assert "Baseline nuVLA planning + Qwen3.5-4B reasoning SFT 0.6952/0.7294/0.5923" in mr["table2_leaderboard"]
    assert "Joint greedy decoding 0.7845" in mr["table3_test_planning"]
    assert "Joint mean of 64 samples 0.8014" in mr["table3_test_planning"]
    assert "+ agent selection on top 480 clips 0.8292" in mr["table3_test_planning"]
    assert "equal type quotas 167,660 training QA -> 0.7007" in mr["table4_test_reasoning"]
    assert "further expanded weak types 1,024,611 -> 0.8373" in mr["table4_test_reasoning"]
    assert "Averaging 64 samples beats greedy by +0.016/+0.017" in mr["sample_averaging_and_diversity"]
    assert "3.6% of validation clips" in mr["geometry_splits_and_agent"]
    assert "0.698 vs best group 0.841" in mr["geometry_splits_and_agent"]
    assert "trails mean by 0.057 on top480" in mr["geometry_splits_and_agent"]
    assert "choosing among VLA modes gains +0.005 on top120" in mr["geometry_splits_and_agent"]
    assert "Open-loop nuReasoning Challenge" in mr["limits"] and "report-only placeholder" in mr["limits"]
    assert "no source code/checkpoints" in mr["limits"]
    assert "??" not in json.dumps(d, ensure_ascii=False)

    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False and comp["carla_eval"] is False
    assert comp["work_zone"] is False and comp["code_available"] is False and comp["s7_candidate"] is False
    assert comp["vla_ensemble_planning"] is True and comp["agentic_mode_selection"] is True and comp["test_time_compute"] is True
    assert "watchlist" in comp["s7_role"] and "does not change" in comp["s7_role"]
    assert "no S5" in comp["s5_relation"]
    assert "未实测" in d["notes"][-1]

    files = sorted(p.name for p in REPO.iterdir() if p.is_file())
    assert files == ["ABSTRACT.md", "FACTS.json", "SOURCE.md", "repo_audit.json"], files
    assert not (REPO / "code").exists()

    print("OK: Agent-Guided Ensemble Planning paper + repo-placeholder metadata/license contract check (CPU only).")
    print("  arXiv 2612.24279v1 (2026-12-15, cs.RO/cs.CV; NeurIPS 2026 Workshop on World Models in Physical AI; nuReasoning Challenge 2026 1st place; abs comments 8 pages/3 figures; HTML 11 tables/3 figures; arXiv nonexclusive-distrib 1.0; Tsinghua/Shanghai Qi Zhi/Tongji/GAC)")
    print("  repo Tsinghua-MARS-Lab/AgenticDrive commit 58350cf422abf26889eef80d613d2915960b8031 (2026-12-11); NO root LICENSE; report-only placeholder tree 8 entries README+4 image assets+technical report PDF (~4.2MB); README roadmap [x] report/demo [ ] full paper [ ] open-source codebase & checkpoints; snapshot 4 metadata files; no code/weights/data/GPU/CARLA")
    print("  method: five diverse Alpamayo1.5 10B DriveMA VLA members x64 samples (Joint/AD-Pretrain/Object LoRA weight2/RL GRPO leave-one-out/WOD-init) on 3 front cameras t-0.3..0s + nav/speed/acc/past1.5s ego/route -> 5s plan; pointwise mean within mode; label-free split delta=min_k 1/5 sum||s_k-pbar||; candidates mean/clusters/left-straight-right groups; coding agent GPT-6.1-sol Codex CLI sandbox 8 cameras 10Hz ~10s+ego/route/candidates with Python shell/drawing library+image viewer picks mode; VQA 1,024,611 QA pairs/43 types/9,888 clips expanded weak types")
    print("  results (paper): Table2 leaderboard MARS Lab .8312/.8292/.8373 (1st) vs HKUST VILxDeepRoute .8302/.8286/.8350/ZSD .8258/.8227/.8350/SimForge .8233/.8224/.8260/baseline .6952/.7294/.5923; Table3 test planning Joint greedy .7845 -> mean64 .8014 -> +AD-Pretrain .8164/+RL .8175/+Object+WOD-init .8199 -> Object double weight .8228 -> agent top120 .8259 -> top480 .8292; Table4 reasoning equal quotas .7007/expanded weak .8217/further expanded 1,024,611+WOD-E2E .8373; averaging64 >greedy +.016/+.017 >one sample +.052; two-model 64+64 >128 one +.005; direction splits3.6% val mean.698 vs best.841; δ top480 32/36 splits/75% oracle headroom; agent own plan -.057 top480; mode choice +.005 top120 (oracle+.023) keeps mean2/3 helps twice as many; test NPS peaks480")
    print("  caveats open-loop nuReasoning Challenge not CARLA0.9.16/B2D/fixed-rig6V/S5; report-only repo no code/weights/checkpoints/no LICENSE; 10B Alpamayo1.5/challenge data/proprietary GPT-6.1-sol sandbox; agent plans worse; selection gains limited; VLA ensemble/agentic mode-selection watchlist; not S7/S5; 未实测")


if __name__ == "__main__":
    main()
