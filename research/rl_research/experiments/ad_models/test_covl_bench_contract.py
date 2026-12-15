#!/usr/bin/env python3
"""CPU-only CoVL-Bench / CoVL-Drive paper + placeholder-repo contract check."""
from __future__ import annotations
import json
import sys

sys.dont_write_bytecode = True
from pathlib import Path

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/covl_bench")
CODE = REPO / "code"


def main() -> None:
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()

    assert d["model"] == "CoVL-Bench / CoVL-Drive" and d["arxiv"] == "2612.14725"
    assert "v1" in d["version"] and "2026-12-09" in d["version"]
    assert "15 pages" in d["version"] and "AAAI 2027" in d["version"]
    assert "cs.AI" in d["version"] and "cs.RO" in d["version"]
    assert "AAAI 2027" in d["venue"]
    assert len(d["authors"]) == 7 and d["authors"][0] == "Ying Yuan" and d["authors"][-1] == "Zhanwen Liu"
    assert any("Beihang University" in a for a in d["affiliations"])
    assert "CC BY 4.0" in d["license"]["paper"]
    assert "NO LICENSE" in d["license"]["repo"] and "Coming Soon" in d["license"]["repo"]
    code = d["code"]
    assert code["available"] is False and code["repo_exists"] is True
    assert code["repo"] == "https://github.com/buaa-linx/CoVL-Bench"
    assert code["commit"] == audit["commit"] == "eedb97ec21fd3bef144d613301b60b39624c4d6c"
    assert code["files"] == audit["repo_files"] == 1 and code["verified"] is True
    assert "no LICENSE" in audit["repo_license"]
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    assert "164K" in abstract and "10K" in abstract and "60.10" in abstract and "0.40" in abstract and "0.86" in abstract
    assert "35.8" in abstract and "95.0" in abstract and "Coming Soon" in abstract
    assert "does not change" in abstract and "未实测" in abstract
    assert "2612.14725v1" in source and "eedb97e" in source and "placeholder" in source.lower()
    assert "CC BY 4.0" in source and "does not change" in source and "未实测" in source

    mr = d["metrics_results"]
    qa = mr["QA_reasoning_Table2"]
    assert "60.10/31.65/30.04/58.07" in qa and "84.72" in qa and "GLM4.1-9B" in qa
    pl = mr["trajectory_planning_Table3"]
    assert "0.14/0.36/0.71" in pl and "avg0.40m" in pl and "avg0.86m" in pl
    assert "1.34m/col0.20%" in pl and "35.8%" in pl and "95.0%" in pl
    ab = mr["ablations"]
    assert "60.10/31.65/30.04/58.07" in ab and "0.40/0.00" in ab and "0.46/0.06" in ab
    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False
    assert comp["carla_eval"] is False and comp["work_zone"] is False
    assert comp["code_available"] is False and comp["placeholder_repo"] is True and comp["cooperative_v2x_benchmark"] is True
    assert "watchlist" in comp["s7_role"] and "no S5" in comp["s5_relation"]
    assert "未实测" in d["notes"][-1]

    # Placeholder repo audit: only README, no LICENSE, no code/data/weights
    files = sorted(p for p in CODE.rglob("*") if p.is_file())
    assert len(files) == 1 and files[0].name == "README.md", files
    assert not any(p.name.upper().startswith("LICENSE") for p in files)
    assert not any(p.suffix.lower() in {".py", ".sh", ".json", ".yaml", ".yml", ".pt", ".pth", ".safetensors", ".csv", ".pkl"}
                   for p in files)
    assert len((REPO / "repo_tree.txt").read_text().splitlines()) == 1
    readme = (CODE / "README.md").read_text()
    assert "AAAI 2027" in readme and "Coming Soon!" in readme
    assert "The official implementation and benchmark resources will be released soon." in readme
    assert "CoVL-QA" in readme and "164K" in readme
    assert not (REPO / "code" / "LICENSE").exists()

    print("OK: CoVL-Bench / CoVL-Drive paper + placeholder-repo contract check (CPU only).")
    print("  arXiv 2612.14725v1 (2026-12-09, PDF 15 pages incl. appendix, 5+4 figures/tables, cs.AI/cs.RO; CC BY 4.0; AAAI 2027 per repo/PDF copyright; 7 authors Beihang/NTU/Tsinghua/BJUT/Chang'an)")
    print("  repo buaa-linx/CoVL-Bench commit eedb97e (2026-12-08, 1 file README.md, NO LICENSE/GitHub API null); README 'Dataset Coming Soon! official implementation and benchmark resources will be released soon'")
    print("  benchmark/method CoVL-QA real V2X-Seq V2I >10K descriptions/164K QA (45 train/21 val scenes; Gemini-3+human annotation); CoVL-Drive CVG(BGCA+VAGRF)+AIM+BevFormer+Qwen3-VL")
    print("  results Q&A avg 60.10/31.65/30.04/58.07 GPT84.72; planning ST-P3 0.40m/0.00% & UniAD0.86m/0.01%; -35.8% avg L2/-95.0% collision vs UniMM-V2X")
    print("  no code/data/checkpoints released; V2X/V2I cooperative not CARLA/single-vehicle/S7 fixed-rig6V/S5 teacher; cooperative VLM benchmark watchlist; 未实测")


if __name__ == "__main__":
    main()
