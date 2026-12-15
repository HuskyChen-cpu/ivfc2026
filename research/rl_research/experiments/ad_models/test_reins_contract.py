#!/usr/bin/env python3
"""CPU-only Reins paper/repo/license/route/contract check.

Reads local snapshot of arXiv 2612.22840v1 and GitHub valeoai/Reins
commit 1b7b58b. No CARLA/GPU/API call, no weights.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/reins")


def noncomment_lines(path: Path) -> list[str]:
    return [x.strip() for x in path.read_text().splitlines() if x.strip() and not x.lstrip().startswith("#")]


def main() -> None:
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()
    readme = (REPO / "README.md").read_text()
    usage = (REPO / "docs/USAGE.md").read_text()
    agents = (REPO / "AGENTS.md").read_text()
    license_text = (REPO / "LICENSE").read_text()
    config = (REPO / "reins/config.yaml").read_text()
    agent = (REPO / "reins/agent.py").read_text()
    code_runner = (REPO / "reins/code_runner.py").read_text()
    setup_b2d = (REPO / "scripts/setup_bench2drive.sh").read_text()
    setup_f2d = (REPO / "scripts/setup_fail2drive.sh").read_text()
    setup_bev = (REPO / "scripts/setup_bev.sh").read_text()
    setup_perc = (REPO / "scripts/setup_perception.sh").read_text()
    fail2drive_md = (REPO / "benchmark/FAIL2DRIVE.md").read_text()
    vendored = (REPO / "third_party/fail2drive/VENDORED.md").read_text()
    f2d_license = (REPO / "third_party/fail2drive/LICENSE").read_text()
    tfv6 = (REPO / "reins/tfv6_server.py").read_text()

    # Paper/repo/license metadata.
    assert d["model"] == "Reins"
    assert d["arxiv"] == "2612.22840" and "v1" in d["version"] and "26 pages" in d["version"]
    assert "no venue" in d["venue"]
    assert len(d["authors"]) == 7 and d["authors"][0] == "Ellington Kirby"
    assert "valeo.ai" in d["affiliations"][0] and "Grenoble Alpes" in d["affiliations"][1]
    assert d["license"]["paper"] == "CC BY 4.0"
    assert "MIT" in d["license"]["repo"] and "fail2drive" in d["license"]["vendored_fail2drive"].lower()
    assert "Gemini 4 Neon" in abstract and "Fail2Drive" in abstract and "Bench2Drive" in abstract
    assert audit["repo"] == "valeoai/Reins"
    assert audit["commit"] == "1b7b58b36710f4139051a3e5cb48513fa1d93753"
    assert d["code"]["commit"] == audit["commit"]
    assert audit["github_license"] == "MIT" and audit["stargazers"] == 1 and audit["forks"] == 0
    assert audit["tree_blobs"] == 523 and audit["tree_blob_bytes"] == 13911218
    assert "MIT License" in license_text and "valeo.ai" in license_text
    assert "MIT License" in f2d_license and "Simon Gerstenecker" in f2d_license
    assert "bceb18afb7d62e06e990739e013e750d92ad7a88" in vendored
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    assert not list(REPO.rglob("*.pt")) and not list(REPO.rglob("*.pth")) and not list(REPO.rglob("*.ckpt"))

    # Harness/protocol/sensor contract.
    assert "Frontier agents drive competitively" in readme
    assert "Gemini 4 Neon" in readme and "94.52" in readme and "89.4" in readme
    assert "MCP server" in usage and "probe" in usage and "write_script" in usage and "run_script" in usage
    assert "NVIDIA GPU with ≥ 24 GB" in agents and "~40 GB of free disk" in agents
    opguide = (REPO / "prompts/operator_guide.md").read_text()
    assert "20 Hz" in opguide and "frozen" in opguide.lower() and "pauses" in opguide.lower()
    assert "simulation is frozen" in opguide.lower() or "frozen whenever" in opguide.lower()
    assert "applying" not in abstract.lower()
    # Config: default 4 cameras, TFv6 ring replaces FL/FR -> 8 total.
    cam_lines = [l for l in config.splitlines() if l.strip().startswith("- {id: CAM_")]
    assert len(cam_lines) == 4
    assert "CAM_FRONT" in config and "1024x512" in config or ("width: 1024, height: 512, fov: 110" in config)
    assert "fov: 110" in config and "fov: 90" in config
    assert "TFV6_CAMERAS" in agent and len(re.findall(r"TFV6_\d", agent)) >= 6 or "_TFV6_RING" in agent
    assert "_TFV6_RING" in agent and "at most 8 RGB cameras" not in agent  # comment wording may differ
    assert "FOV60" not in config  # ring FOV comes from agent.py TFV6 cameras
    assert "fov\": 60" in agent or '"fov": 60' in agent
    assert "No LiDAR/radar" in d["method"]["sensors_config"] or "no LiDAR/radar" in d["method"]["sensors_config"]
    assert "speedometer" in config and "IMU" in config and "GNSS" in config
    # Code sandbox/isolation.
    assert "_FORBIDDEN_IMPORTS" in code_runner and "subprocess" in code_runner and "network access" in code_runner
    driving_loop = (REPO / "prompts/driving_loop.md").read_text()
    assert "probe daemon" in driving_loop and "percept" in driving_loop and "apply_plan" in driving_loop
    assert "mcp" in usage.lower() and "isolation preflight" in usage.lower()
    # Setup/third-party pins & license boundaries.
    assert "B2D_COMMIT=\"7ec25d1c9f7522d923ce5f3420986cef1cb2d956\"" in setup_b2d
    assert "bench2drive220.xml" in setup_b2d and "bench2drive-0.0.4-probe.patch" in setup_b2d
    assert "CC BY-NC-ND" in setup_b2d
    assert "fail2drive_simulator.tar.gz" in setup_f2d and "12.8 GB" in setup_f2d and "speed_limits" in setup_f2d
    assert "730bc1a2f44d5f28312dd55f0ca958e94a24c038" in setup_bev
    assert "2b3173e7af78392d4472c53cf2e1c2b003b53105" in setup_bev
    assert "visiononly_resnet34" in setup_bev and "sha256sum" in setup_bev
    assert "research use only" in setup_perc and "facebook/sam3" in setup_perc and "torch==2.10.0" in setup_perc
    tfv6_norm = " ".join(tfv6.lower().split())
    assert "zeros((1, 1, 1, 1)" in tfv6 and "num_radar_sensors" in tfv6
    assert "planning outputs" in tfv6_norm and "never returned" in tfv6_norm
    assert "fixed dummies" in tfv6_norm

    # Route lists / F2D held-out / old-220 B2D finding in facts and docs.
    assert len(noncomment_lines(REPO / "benchmark/routes/dev10.txt")) == 10
    assert len(noncomment_lines(REPO / "benchmark/routes/f2d_full.txt")) == 200
    assert len(noncomment_lines(REPO / "benchmark/routes/f2d_pair.txt")) == 2
    assert len(noncomment_lines(REPO / "benchmark/routes/f2d_smoke.txt")) == 8
    assert len(noncomment_lines(REPO / "benchmark/routes/standard.txt")) == 1
    assert "100 route pairs" in fail2drive_md and "200 routes" in fail2drive_md or "200 route XMLs" in fail2drive_md or "vendored at" in fail2drive_md
    assert "held-out" in fail2drive_md.lower() and "Town13" in fail2drive_md
    assert "run_eval.sh" in fail2drive_md and not (REPO / "scripts/run_eval.sh").exists()
    assert "docs/HANDOFF.md" in fail2drive_md and not (REPO / "docs/HANDOFF.md").exists()
    assert "old 220" in d["code_audit_findings"]["b2d_route_set_mismatch"].lower()
    assert "2/220" in d["code_audit_findings"]["b2d_route_set_mismatch"]
    assert "2/220 overlap" in source or "2/220 overlap" in d["code_audit_findings"]["b2d_route_set_mismatch"] or "only 2/220" in source
    # Metric consistency.
    met = d["metrics"]
    b = met["bench2drive_220_paper_table1"]
    assert b["Reins_Gemini4Neon"]["DS"] == 94.52 and b["Reins_Gemini4Neon"]["SR_pct"] == 83.18
    assert b["Reins_GPT6.2Sol"]["DS"] == 87.10 and b["Reins_ClaudeOpus5.5"]["DS"] == 82.94
    assert b["MCL_VLA_best_VLA"]["DS"] == 92.59 and b["TFv6_camera_only"]["DS"] == 91.60
    f = met["fail2drive_paper_table2"]
    assert f["Reins_Gemini4Neon"]["in_HM"] == 88.2 and f["Reins_Gemini4Neon"]["gen_HM"] == 89.4
    assert f["Reins_Gemini4Neon"]["gen_HM_delta_pct"] == 1.4
    assert f["Reins_ClaudeOpus5.5"]["gen_HM"] == 73.3 and f["Reins_GPT6.2Sol"]["gen_HM"] == 72.3
    assert f["BridgeDrive_LiDAR"]["gen_HM"] == 78.3 and f["PDM_Lite_privileged"]["gen_HM"] == 94.6
    dev = met["dev10_ablations"]
    assert dev["guide_Sol"]["cam_full_guide"] == [79.8, 60.0]
    assert dev["guide_Sol"]["gt_full_guide"] == [99.7, 90.0]
    assert dev["scripted_fixed_rules_bev_DS"] == 61.8
    assert met["spending_paper_table4_dev10_depseg"]["GPT6.2Sol"]["mean_tokens_per_route_M"] == 2.4
    assert met["spending_paper_table4_dev10_depseg"]["Gemini4Neon"]["median_seconds_per_decision"] == 41
    # Compatibility/notes.
    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False
    assert comp["carla_b2d_code"] is True and comp["work_zone"] is False
    assert any("off-board" in x for x in comp["blockers"])
    assert any("old 220" in x or "old-220" in x for x in comp["blockers"])
    assert "not S7 deployable" in comp["s7_role"] or "not S7 deployment" in comp["s7_role"]
    assert "no S5" in comp["s5_relation"] or "no S5 work-zone" in comp["s5_relation"]
    assert "未实测" in d["notes"][-1]
    assert "old-220" in source and "8 camera" in source.lower() or "8 RGB camera" in source

    print("OK: Reins paper/repo/license/contract check (CPU only).")
    print("  arXiv 2612.22840v1 (2026-12-14, 26 pages, CC BY 4.0, valeo.ai/APTIKAL-LIG-UGA; no venue) MIT repo valeoai/Reins 1b7b58b, no weights")
    print("  Off-board frontier agent (Claude/Codex/Antigravity) + paused CARLA 0.9.15 probe/MCP/code sandbox; 4 default cams / 8 with TFv6 ring; no LiDAR/radar")
    print("  B2D old-220: Gemini 94.52/83.18, Sol 87.10/69.55, Opus 82.94/56.36; F2D gen HM 89.4 (+1.4%), BridgeDrive 78.3 (-16%), PDM-Lite 94.6")
    print("  Setup pins 0.0.4 repo commit but splits old bench2drive220.xml (2/220 overlap 0.0.4 val); F2D custom 12.8GB CARLA; 2-20M tokens/route; watchlist")


if __name__ == "__main__":
    main()
