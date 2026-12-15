#!/usr/bin/env python3
"""CPU-only SL-MAP paper + external SUBJ library static contract check."""
from __future__ import annotations
import ast
import json
import sys

sys.dont_write_bytecode = True
from pathlib import Path

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/sl_map")
SUBJ = REPO / "code_subj"


def main() -> None:
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()

    assert d["model"] == "SL-MAP" and d["arxiv"] == "2612.16599"
    assert "v1" in d["version"] and "2026-12-10" in d["version"]
    assert "8 pages" in d["version"] and "8 figures" in d["version"] and "no tables" in d["version"]
    assert "cs.RO" in d["version"] and "IEEE" in d["version"]
    assert "ITSC 2026" in d["venue"] and "Naples" in d["venue"]
    assert len(d["authors"]) == 5 and d["authors"][0] == "Stefan Orf" and d["authors"][-1] == "J. Marius Zöllner"
    assert any("FZI" in a for a in d["affiliations"]) and any("Karlsruhe Institute of Technology" in a for a in d["affiliations"])
    assert "nonexclusive-distrib 1.0" in d["license"]["paper"]
    assert "NO SL-MAP method repo" in d["license"]["repo"] and "SUBJ" in d["license"]["repo"] and "MIT" in d["license"]["repo"]
    code = d["code"]
    assert code["available"] is False and code["repo"] is None
    subj = code["external_subj"]
    assert subj["repo"] == "https://github.com/fzi-forschungszentrum-informatik/SUBJ"
    assert subj["commit"] == audit["external_dependency"]["commit"] == "6e36923cdf77f4a071ccbe81ac3a779e467b4c5c"
    assert subj["files"] == audit["external_dependency"]["files"] == 29 and subj["verified"] is True
    assert "MIT" in subj["license"] and "MIT" in audit["repo_license"]
    assert audit["repo_verified"] is False and audit["repo_link"] is None
    assert audit["external_dependency"]["repo"] == subj["repo"] and audit["external_dependency"]["built"] is False
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    assert "no official sl-map repo" in abstract.lower() and "SUBJ" in abstract
    assert "ITSC 2026" in abstract and "15,981" in abstract and "0.9207" in abstract
    assert "does not change" in abstract and "未实测" in abstract
    assert "2612.16599v1" in source and "6e36923" in source and "MIT" in source
    assert "no SL-MAP" in source.lower() or "no sl-map" in source.lower()
    assert "does not change" in source and "未实测" in source

    mr = d["metrics_results"]
    assert "27 unconnected" in mr["topological"] and "10 misconnections" in mr["topological"]
    assert "24 llets" in mr["topological"] and "6 misconnections" in mr["topological"] and "4 semiconnected" in mr["topological"]
    assert "uL=0.020" in mr["geometric"] and "overlap" in mr["geometric"]
    assert "0.9207" in mr["contextual"] and "0.9164" in mr["contextual"] and "0.9183" in mr["contextual"] and "0.6707" in mr["contextual"]
    assert "separated clusters" in mr["hierarchical"]
    m = d["method"]
    assert "dmax=2" in m["faults"] or "dmax=2m" in m["faults"].replace(" ", "")
    assert "alpha_max=30" in m["faults"] or "αmax=30" in m["faults"] or "α_max=30" in m["faults"]
    assert "W=2" in m["faults"].replace(" ", "") and "50 subsamples" in m["faults"]
    assert "0.85" in m["faults"] and "0.5" in m["faults"]
    assert "15,981" in m["datasets"] and "1,000" in m["datasets"] and "80%" in m["datasets"]
    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False
    assert comp["carla_eval"] is False and comp["work_zone"] is False
    assert comp["code_available"] is False and comp["external_subj_available"] is True and comp["hd_map_assessment"] is True
    assert "watchlist" in comp["s7_role"] and "no S5" in comp["s5_relation"]
    assert "未实测" in d["notes"][-1]

    # SUBJ snapshot static audit (external MIT library only; no SL-MAP code/data)
    files = sorted(p for p in SUBJ.rglob("*") if p.is_file())
    assert len(files) == 29, len(files)
    py_files = sorted(SUBJ.rglob("*.py"))
    assert len(py_files) == 2, len(py_files)
    for p in py_files:
        ast.parse(p.read_text())
    assert len((REPO / "repo_tree.txt").read_text().splitlines()) == 29
    assert not any(p.suffix.lower() in {".pt", ".pth", ".ckpt", ".safetensors", ".pkl", ".npz"} for p in files)
    lic = (SUBJ / "LICENSE").read_text()
    assert "Copyright 2025 FZI Forschungszentrum Informatik" in lic and "Permission is hereby granted" in lic
    pyproj = (SUBJ / "pyproject.toml").read_text()
    assert 'license = "MIT"' in pyproj and "pybind11" in pyproj and "scikit-build-core" in pyproj
    readme = (SUBJ / "README.md").read_text()
    assert "C++11" in readme and "CMake" in readme and "Eigen 3.3" in readme and "MIT license" in readme
    ops_h = (SUBJ / "include/subj/Operators.h").read_text()
    assert "normalMultiplication" in ops_h and "deduction" in ops_h
    bindings = (SUBJ / "src/SubjPythonBindings.cpp").read_text()
    assert '"normalMultiplication"' in bindings and '"deduction"' in bindings
    assert "BinomialOpinion" in bindings and "MultinomialOpinion" in bindings
    # check no SL-MAP implementation files accidentally present
    assert not any("sl_map" in p.name.lower() or "slmap" in p.name.lower() for p in files)
    # no official SL-MAP repo in snapshot code
    assert not (REPO / "code").exists()

    print("OK: SL-MAP paper + external SUBJ library static contract check (CPU only).")
    print("  arXiv 2612.16599v1 (2026-12-10, 8 pages/8 figures/no tables, cs.RO; arXiv nonexclusive-distrib 1.0 + IEEE © notice; ITSC 2026 accepted/presented; FZI/KIT)")
    print("  no official SL-MAP repo/code/data (GitHub search title 0); external SUBJ library subj commit 6e36923 (2025-06-01, 29 files/184KB, MIT) snapshot under code_subj/; 2 Python files AST-parsed")
    print("  method lanelet HD-map faults: 4 topological checks (dmax2m/αmax30°), geometric iForest100+LOFk30+logistic+bootstrap50 Beta/W2, contextual occupancy-grid RF (sb=sf+0.85so+0.5su)+bootstrap, normal multiplication+deduction hierarchy")
    print("  results local 27 unconnected/10 misconnections/24 invalid boundary counts; nuScenes 15,981 llets 6 misconnections/4 semiconnected; contextual accuracy0.9207/precision0.9164/recall0.9207/F1 0.9183/incorrect recall0.6707")
    print("  SUBJ Operators.h declares normalMultiplication/deduction & Python bindings bind both, but local Eigen3/pybind11/scikit-build absent -> not built; no SL-MAP code/data; not CARLA/planner/6V/S5; HD-map reliability watchlist; 未实测")


if __name__ == "__main__":
    main()
