# IVFC 2026 比赛开发仓库

本仓库用于 2026 中国智能车未来挑战赛（开放世界驾驶智能体与能力边界挑战）的本地开发、训练与闭环测试。

## 目录结构

```text
ivfc2026/
├── README.md
├── setup/                    # 安装/引导/systemd 单元
├── docs/                     # 官方手册、联调指南、远程 SSH、环境参考
├── research/                 # 研究文档与实验记录（见 research/README.md）
│   ├── project_docs/         # 训练报告、6ch 计划、Agent 审计、工作流 HTML、配置补丁
│   ├── rl_research/          # AD/RL 调研笔记、实验脚本、论文/license 记录
│   └── history/              # 历史看板、训练日志摘要、L2/兼容性分析
├── Open_Docker/              # 主开发目录（只保留代码/配置）
│   ├── controller.py         # 赛事测试管理工具
│   ├── sdk/                  # 官方 SDK + ivfc_agent
│   ├── autopilot_collect/    # 采集/闭环脚本与 case 清单
│   ├── running/              # systemd/预览运行配置
│   ├── tools/                # 当前工具脚本
│   └── third_party/          # 本地自定义训练脚本（AutoMoT symlink 不入库）
├── third_party/              # 官方 AutoMoT 源码参考（忽略，不入库）
├── tools/                    # cloudflared + ssh_config + 同步脚本（ssh_config/二进制不入库）
└── archive/                  # 本地清理归档（忽略，不推送）
```

本地运行数据、权重、环境、归档均移出仓库，放在同级目录
`/home/husky/IdeaProjects/ivfc2026_data/`（详见 `research/README.md`）。
历史旧产物另见 `/home/husky/IdeaProjects/ivfc2026_archive_20261213/`。

## 当前 Agent / 模型

- Agent：官方 IVFC SDK gRPC + `ivfc_agent.DrivingAgent`
- 当前主提交候选：1ch r16；6ch r20 为并行研究分支
- 模型服务：remote `POST /infer`，权重 `heads+lora+bev_adapter`（6ch）
- 安全：`SafetyLayer` + `ParkingEscape` + `safety_trace.jsonl`
- 正式 L2：1ch r16 本地 3/10（S7、S8、news8）；6ch r20 已通过 S1-0032、S7-0057（最新 10-case suite 运行中）

详细文档：

- `research/project_docs/agent_workflow.html`
- `research/project_docs/agent_code_walkthrough.html`
- `research/project_docs/r17_l2_suite_findings.md`
- `research/project_docs/TRAINING_DATA_RESEARCH.md`
- `Open_Docker/sdk/examples/ivfc_agent/README.md`

## 常用命令

```bash
cd /home/husky/IdeaProjects/ivfc2026/Open_Docker

# 场景/接口
python3 controller.py --list-cases
python3 controller.py --show-interface

# 接口自检
python3 controller.py --agent-image myteam/model:remote-v4-egohull \
  --agent-gpu none --check-only --view none

# 单 case（1ch）
IVFC_MODEL_ENDPOINT=http://<model-host>:50052/infer \
IVFC_BEV_MODE=1ch IVFC_CAMERA_IDS=front IVFC_SAFETY_LAYER=1 \
AGENT_IMAGE=myteam/model:remote-v4-egohull \
ENVIRONMENT_IMAGE=autopilot-eval-lean-v1:latest \
bash autopilot_collect/run_closed_loop.sh S1-0031 none

# r20 6ch 10-case 长任务（输出默认写仓库外 ivfc2026_data/runs）
bash tools/r20_6ch_10case_suite.sh
```

## 远程 SSH

```bash
ssh -F /home/husky/IdeaProjects/ivfc2026/tools/ssh_config ws-remote
```

`tools/ssh_config` 与 `tools/cloudflared` 仅本地保留，不纳入 Git；模板见
`docs/REMOTE_SSH_CLOUDFLARE.md`。

## Git

- `main`：GitHub 推送的干净快照分支
- 本地历史分支：`master`、`agent-clean-20261213`、`cleanup-20261213`

## 安装/环境

```bash
cd /home/husky/IdeaProjects/ivfc2026
bash setup/bootstrap-root.sh
bash setup/configure-mirror.sh
# 长任务
./setup/run-detached.sh <name> <command...>
```
