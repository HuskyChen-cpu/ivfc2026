#!/usr/bin/env python3
"""长时间任务动态规划表：只读探测本机状态，写 JSON 供资源监控页读取。"""
from __future__ import annotations

import glob
import json
import os
import subprocess
import time
from pathlib import Path

OUT = Path("/home/root1/桌面/autocar/Open_Docker/tools/task_plan.json")
WS = "/home/root1/桌面/autocar/Open_Docker"
DATA = "/media/root1/3b683efe-17ed-4ba0-86a6-7e4e1bbe8e71/tmp/datasets"


def run(cmd: str) -> str:
    try:
        return subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=8).stdout.strip()
    except Exception:
        return ""


def image_exists(tag: str) -> bool:
    return bool(run("docker image inspect %s --format '{{.Id}}'" % tag))


def tasks() -> list:
    rows = []

    def add(name, status, detail):
        rows.append(dict(name=name, status=status, detail=detail))

    # 官方要求为主线：环境构建 -> SDK/Agent -> 权重 -> 入口自检 -> 模型效果测试 -> 导出提交
    add("① Docker 环境构建（Python/CUDA/PyTorch/依赖）",
        "done" if image_exists("myteam/model-runtime:ivfc-r12") else "running",
        "Debian12 + Python3.10 + torch2.7.1/cu128 + AutoMoT 推理依赖")
    add("② 官方 SDK / Agent 入镜像",
        "done" if image_exists("myteam/model-agent:ivfc-r12") else "running",
        "sdk/ + agent.py + ivfc_agent + Automot/；入口 python -m sdk.server")
    add("③ r12 权重装入最终镜像（13GB）",
        "done" if image_exists("myteam/model:automot-r12") else "running",
        "自动态规划；目标镜像 myteam/model:automot-r12")
    p = run("pgrep -f '[m]odel_service_offline.py' | head -1")
    add("④ 显存准备（停遗留 50052）", "done" if not p else "running",
        "已释放" if not p else "PID %s 仍占显存" % p)
    checks = sorted(glob.glob(DATA + "/closed_loop_results/r12_official_check_*/session.json"))
    status, detail = "pending", "等待官方 --check-only（含模型真实加载）"
    if checks:
        try:
            st = (json.load(open(checks[-1])).get("status"))
            if st in ("completed", "passed"):
                status, detail = "done", "官方接口/模型加载自检通过"
            elif st in ("failed", "error"):
                status, detail = "blocked", "官方自检失败：%s" % st
            else:
                status, detail = "running", "自检进行中：%s" % st
        except Exception:
            status, detail = "running", "结果解析中"
    add("⑤ 官方 check-only 接口 + 模型加载测试", status, detail)
    result_files = sorted(
        p for p in glob.glob(DATA + "/closed_loop_results/r12_model_effect_*/results.jsonl")
        if os.path.isfile(os.path.join(os.path.dirname(p), "VALID"))
    )
    n = 0
    last = None
    if result_files:
        try:
            lines = [json.loads(x) for x in open(result_files[-1]) if x.strip()]
            n = len(lines)
            last = lines[-1] if lines else None
        except Exception:
            pass
    if n >= 18:
        estatus = "done"
    elif n > 0:
        estatus = "running"
    else:
        estatus = "pending"
    edetail = "%d/18 case 已评分" % n
    if last:
        crit = last.get("criteria") or {}
        edetail += "；最近 %s success=%s route=%s collision=%s" % (
            last.get("case"), last.get("success"),
            crit.get("RouteCompletionTest"), crit.get("CollisionTest"))
    add("⑥ 模型效果测试（官方 RouteScenario 评分）", estatus, edetail)
    mfiles = sorted(
        p for p in glob.glob(DATA + "/closed_loop_results/r12_marathon3_*/results.jsonl")
        if os.path.isfile(os.path.join(os.path.dirname(p), "VALID"))
    )
    mrows = []
    if mfiles:
        try:
            mrows = [json.loads(x) for x in open(mfiles[-1]) if x.strip()]
        except Exception:
            pass
    if len(mrows) >= 3:
        mstatus = "done"
    elif mrows:
        mstatus = "running"
    else:
        mstatus = "pending"
    mdetail = "%d/3 case 已完成" % len(mrows)
    if mrows:
        c = mrows[-1].get("criteria") or {}
        mdetail += "；最近 %s route=%s success=%s" % (
            mrows[-1].get("case"), c.get("RouteCompletionTest"), mrows[-1].get("success"))
    add("⑥b 长路段马拉松（S3-0151/S8-0001/S6-0001）", mstatus, mdetail)
    exports = glob.glob(WS + "/release/r12-submit-v1/r12-submit-v1.tar")
    add("⑦ 最终镜像导出 + SHA256 复测", "done" if exports else "pending",
        exports[0] if exports else "docker save + sha256sum -c")
    add("⑧ 推送官方 registry", "pending", "需组委会账号；docker login + tag + push")
    return rows


def main():
    while True:
        try:
            payload = dict(updated_at=time.strftime("%F %T"), tasks=tasks())
            tmp = OUT.with_suffix(".json.tmp")
            tmp.write_text(json.dumps(payload, ensure_ascii=False, indent=2))
            tmp.replace(OUT)
        except Exception:
            pass
        time.sleep(20)


if __name__ == "__main__":
    main()
