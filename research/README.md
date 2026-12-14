# 研究文档与实验记录

本目录集中存放 IVFC 2026 的研究、训练、Agent 审计与模型调研资料。
代码目录保留在 `Open_Docker/`、`setup/` 等，运行数据/权重/环境均放在仓库外
`/home/husky/IdeaProjects/ivfc2026_data/`。

## 目录

| 目录 | 内容 |
|---|---|
| `project_docs/` | 原 `Open_Docker/docs/`：训练报告、6ch 计划、数据审计、Agent 审计、安全层评审、工作流 HTML、配置补丁 |
| `rl_research/` | 原 `Open_Docker/rl_research/` 的文档与实验脚本：`notes/`（AD 模型调研、RL 算法调研）、`experiments/`、`papers/`、`licenses/` |
| `history/` | 原根目录 `docs/` 中的历史研究日志/看板/分析：任务看板、训练日志摘要、兼容审计、阶段计划、L2 分析等 |

## 已移出仓库的运行数据

`/home/husky/IdeaProjects/ivfc2026_data/` 保存本地数据/权重/运行输出，
不进入 Git：

```text
ivfc2026_data/
├── datasets/open_docker_data/       # 原 Open_Docker/data（SFT、precomputed 索引等）
├── weights/open_docker_weights/     # 原 Open_Docker/weights
├── runs/                            # closed_loop_runs、running_output、rl_d3rlpy_logs
├── envs/rl_research_envs/           # RL 调研 conda 环境
├── reference/                       # PCLA 教师代码、RL 调研下载仓库
└── artifacts/dist/                  # 原 Open_Docker/dist
```

`research/rl_research/` 中的实验 `.log`、`.d3`、`.npz` 等大产物已压缩到
仓库根目录 `archive/artifacts/rl_research_outputs_20261215.tar.gz`（`archive/`
仅本地保留，不推送）。旧的清洗日志/历史遗留代码在 `archive/old_logs/`、
`archive/legacy_code/`。
