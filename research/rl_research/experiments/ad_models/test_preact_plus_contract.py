#!/usr/bin/env python3
"""CPU-only PRE-ACT+ paper/repo/risk-target/metrics contract check."""
from __future__ import annotations
import ast
import json
import math
import re
import sys

sys.dont_write_bytecode = True
from pathlib import Path

import numpy as np

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/preact_plus")
CODE = REPO / "code"


def _extract_func(source: str, name: str):
    tree = ast.parse(source)
    for node in tree.body:
        if isinstance(node, ast.FunctionDef) and node.name == name:
            node.decorator_list = []
            mod = ast.Module(body=[node], type_ignores=[])
            ns: dict = {"math": math}
            exec(compile(mod, "<risk_targets>", "exec"), ns)
            return ns[name]
    raise AssertionError(f"function {name} not found")


def main() -> None:
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()

    assert d["model"] == "PRE-ACT+" and d["arxiv"] == "2612.22654"
    assert "v1" in d["version"] and "2026-12-14" in d["version"]
    assert "21 pages" in d["version"] and "6 figures" in d["version"] and "14 tables" in d["version"]
    assert "cs.CV" in d["version"]
    assert "no venue" in d["venue"].lower()
    assert len(d["authors"]) == 4 and d["authors"][0] == "Samet Hicsonmez" and d["authors"][-1] == "Fatma Güney"
    assert any("Koç University" in a for a in d["affiliations"]) and any("Valeo.ai" in a for a in d["affiliations"])
    assert "nonexclusive-distrib 1.0" in d["license"]["paper"]
    assert "NO LICENSE" in d["license"]["repo"] and "license null" in d["license"]["repo"]
    code = d["code"]
    assert code["available"] is True and code["repo"] == "https://github.com/giddyyupp/PRE-ACT-plus"
    assert code["commit"] == audit["commit"] == "ebc225666b6790f3a6aac91f7be8f37c37b0d68a"
    assert code["files"] == audit["repo_files"] == 45 and code["verified"] is True
    assert "NO LICENSE" in audit["repo_license"]
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    assert "0.501" in abstract and "0.485" in abstract and "0.918" in abstract and "0.773" in abstract
    assert "0.734" in abstract and "0.747" in abstract and "TOA" in abstract
    assert "Metric implementation gap" in abstract and "NO LICENSE" in abstract
    assert "does not change" in abstract and "未实测" in abstract
    assert "2612.22654v1" in source and "ebc2256" in source and "no license" in source.lower()
    assert "0.924142" in source and "TOA" in source and "sigma_pre" in source
    assert "does not change" in source and "未实测" in source

    mr = d["metrics_results"]
    cap = mr["MM_AU_CAP_Table3"]
    assert "0.501" in cap["PRE_ACT_plus_TOP"] and "1.164" in cap["PRE_ACT_plus_TOP"]
    assert "0.584" in cap["PRE_ACT_plus_RiskProp_protocol"] and "1.254" in cap["PRE_ACT_plus_RiskProp_protocol"]
    dada = mr["MM_AU_DADA_Table3"]
    assert "0.485" in dada["PRE_ACT_plus_TOP"] and "1.125" in dada["PRE_ACT_plus_TOP"]
    assert "0.531" in dada["PRE_ACT_plus_RiskProp_protocol"] and "1.152" in dada["PRE_ACT_plus_RiskProp_protocol"]
    nx = mr["Nexar_Table4"]
    assert "0.918" in nx["PRE_ACT_plus"] and "0.620" in nx["PRE_ACT_plus"] and "0.656" in nx["PRE_ACT_plus"]
    dad = mr["DAD_Table5"]
    assert "0.773" in dad["PRE_ACT_plus"] and "4.10" in dad["PRE_ACT_plus"] and "1.809" in dad["PRE_ACT_plus"]
    seq = mr["sequence_level_Table14"]
    assert "0.285" in seq["CAP"] and "0.734" in seq["CAP"] and "0.907" in seq["CAP"]
    assert "0.204" in seq["DADA"] and "0.747" in seq["DADA"] and "0.875" in seq["DADA"]
    assert "constant0/1" in seq["CAP"].lower() or "constant" in seq["CAP"].lower()
    bb = mr["backbones_FPS_Table13"]
    assert "306M14.44FPS" in bb["TOP_protocol"] and "6.1M108.8FPS" in bb["TOP_protocol"]
    assert "0.496" in bb["matched_RiskProp_protocol"] and "0.483" in bb["matched_RiskProp_protocol"]
    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False
    assert comp["carla_eval"] is False and comp["work_zone"] is False
    assert comp["code_available"] is True and comp["risk_monitor"] is True and comp["license_declared"] is False
    assert "watchlist" in comp["s7_role"] and "no s5" in comp["s5_relation"].lower()
    assert any("TOA" in b and "separation" in b.lower() for b in comp["blockers"])
    assert "未实测" in d["notes"][-1]

    # Snapshot static checks (no torch/GPU/weights/data)
    all_files = sorted(p for p in CODE.rglob("*") if p.is_file())
    assert len(all_files) == 45, len(all_files)
    py_files = sorted(CODE.rglob("*.py"))
    assert len(py_files) == 31, len(py_files)
    for p in py_files:
        ast.parse(p.read_text())
    assert not any(p.name.upper().startswith("LICENSE") for p in all_files)
    assert not any(p.suffix.lower() in {".pt", ".pth", ".ckpt", ".safetensors", ".pkl"} for p in all_files)
    assert len((REPO / "repo_tree.txt").read_text().splitlines()) == 45
    ann_counts = {p.name: len(json.loads(p.read_text())) for p in sorted((CODE / "annotations").glob("*.json"))}
    assert ann_counts == {"dad_anno.json": 466, "dad_anno_real.json": 466,
                          "mm_au_cap_anno.json": 9768, "mm_au_dada_anno.json": 1962,
                          "nexar_anno.json": 1344}, ann_counts
    req = (CODE / "requirements.txt").read_text()
    assert "torch==2.9.1" in req and "torchvision==0.24.1" in req and "transformers==4.56.1" in req
    readme = (CODE / "README.md").read_text()
    for pin in ["--lambda-bce 0.0", "--lambda-prog 10.0", "--lambda-pref 0.0",
                '--custom_risk_mode "exp_above"', "--progress-alpha 5.0",
                "--anticipation-horizon-sec 2.0", "--epochs 30", "--nproc_per_node=4",
                "https://huggingface.co/samethi/PRE-ACT-plus"]:
        assert pin in readme, pin
    train_py = (CODE / "train_autoencoder_anticipation_ddp.py").read_text()
    assert 'default="mild"' in train_py and 'default=1.0' in train_py and 'default=1.0' in train_py
    assert "--lambda-bce" in train_py and "--lambda-prog" in train_py and "--lambda-pref" in train_py

    # Released risk target formula extracted from AST (module imports torch at top; function is pure math)
    rt_src = (CODE / "engine/risk_targets.py").read_text()
    exp_above_linear = _extract_func(rt_src, "exp_above_linear")
    assert exp_above_linear(20, 5.0) == 0.0
    assert exp_above_linear(0, 5.0) == 1.0
    assert abs(exp_above_linear(10, 5.0) - 0.924142) < 1e-5
    vals = [exp_above_linear(ttc, 5.0) for ttc in range(20, -1, -1)]
    assert all(vals[i] <= vals[i + 1] for i in range(len(vals) - 1))
    for ttc in (0, 2, 5, 10, 15, 18, 20):
        tau = (20 - ttc) / 20.0
        expected = 0.0 if ttc >= 20 else (1.0 if ttc <= 0 else (1 - math.exp(-5 * tau)) / (1 - math.exp(-5)))
        assert abs(exp_above_linear(ttc, 5.0) - expected) < 1e-9

    # Released evaluation primitives (numpy/sklearn only; no torch)
    sys.path.insert(0, str(CODE))
    try:
        from evaluation.metrics import (  # noqa: PLC0415
            auc_lambda, compute_far_for_threshold, compute_interval_metrics, compute_mtta_top_style,
        )
        assert abs(auc_lambda([0, 0, 1, 1], [0.1, 0.2, 0.8, 0.9], 0.1) - 1.0) < 1e-9
        assert abs(auc_lambda([0, 0, 1, 1], [0.4, 0.1, 0.8, 0.3], 0.1) - 0.5) < 1e-9
        vps = [
            {"scores": [0.1, 0.2, 0.8, 0.9, 0.95], "t_ai": 3, "t_co": 5, "fps": 10.0},
            {"scores": [0.1, 0.2, 0.1], "t_ai": -1, "t_co": -1, "fps": 10.0},
        ]
        assert compute_far_for_threshold(vps, 0.5) == 0.0
        top = compute_mtta_top_style(vps, fpr_targets=(0.1,), num_thresholds=20)
        assert "mTTA@0.10" in top and abs(top["mTTA@0.10"] - 0.2) < 1e-5
        interval = compute_interval_metrics([np.array([0.1, 0.2, 0.8, 0.9])], [1], [2], [3])
        assert abs(interval["separation_score"] - 1.5333333) < 1e-5
    finally:
        sys.path.pop(0)

    # Audit: paper Table14 TOA/sigma_pre/new Separation Score not implemented; repo keeps old separation_score
    hits = []
    pat = re.compile(r"\bTOA\b|\btoa\b|temporal_order|sigma_pre|\bspre\b|\bspost\b")
    for p in py_files:
        if pat.search(p.read_text()):
            hits.append(str(p.relative_to(CODE)))
    assert hits == [], hits
    m_src = (CODE / "evaluation/metrics.py").read_text()
    assert 'results["separation_score"] = float((1.0 - np.mean(pre_vals)) + np.mean(post_vals))' in m_src
    assert "TOA" not in readme or "Temporal Ordering Accuracy (TOA)" in readme
    for p in py_files:
        assert "TOA" not in p.read_text()

    print("OK: PRE-ACT+ paper/repo/risk-target/metrics contract check (CPU only).")
    print("  arXiv 2612.22654v1 (2026-12-14, 21 pages/6 figures/14 tables, cs.CV; arXiv nonexclusive-distrib 1.0; no venue; KUIS/Koç/Valeo.ai)")
    print("  repo giddyyupp/PRE-ACT-plus commit ebc2256 (2026-12-15, 45 files, NO LICENSE/GitHub API null); snapshot full code/31 Python AST-parsed, 5 annotation JSON parsed")
    print("  method 5-frame clip VideoMAE-L(306M/54M trainable) -> 2-layer MLP continuous risk; Eq1 exp_above α5 H2s target verified via AST extraction (ttc20->0,ttc10->0.924142,ttc0->1)")
    print("  results: CAP mAUC0.1 0.501/mTTA1.164; DADA0.485/1.125; Nexar mAP0.918/mAUC0.1 0.620; DAD mAP0.773; Table14 s0.734/0.747,TOA0.907/0.875")
    print("  caveat: repo has NO TOA/sigma_pre/new Separation Score implementation; existing separation_score is old (1-pre_auc)+post_auc formula; README epochs30 vs paper10; default mild/alpha1 vs exp_above/alpha5")
    print("  not CARLA/planner/fixed-rig6V/S5; checkpoints HF/datasets not downloaded; no torch/GPU run; safety-monitor/risk-curve watchlist; 未实测")


if __name__ == "__main__":
    main()
