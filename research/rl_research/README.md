# IVFC RL / AD Research

独立研究目录，服务于 IVFC 项目的强化学习与智能驾驶策略探索。  
**不修改主 agent / 主训练 / 官方 SDK；不占用主训练 GPU，除非确认空闲并串行执行。**

## 目标

1. 从 0 调研可适配当前项目的 RL 算法、框架、CARLA 环境与自动驾驶模型；
2. 建立论文、开源代码、许可证、版本、关键结论的中文索引；
3. 评估与当前 IVFC fixed-rig / CARLA 0.9.16 / 1ch AutoMoT 输入输出的适配性；
4. 在隔离环境中做最小可行实验，不污染主项目；
5. 持续运行：每轮补充新资料/实验，直到形成可执行的 RL 路线建议。

## 目录

```text
rl_research/
  00_INDEX.md            # 总索引
  papers/                # 论文 PDF/链接/摘要
  repos/                 # 浅克隆的开源代码（gitignored）
  notes/                 # 中文翻译/技术笔记
  experiments/           # 隔离实验配置、日志、结果
  envs/                  # 隔离 venv/conda（gitignored）
  licenses/              # 许可证与合规记录
```

## 当前项目约束

- CARLA 0.9.16，fixed-rig-v1
- 前视 RGB 4 帧 + 1ch LiDAR occupancy BEV + target point/velocity
- 输出 decision token + 6×2 traj + 20×2 route
- 单卡 RTX 3090 24GB；主训练/闭环测试期间不得抢 GPU
- 场景 S1–S9，S5 暂缺成功专家；S4/S6/S9 数据少
- 已有 r14/r16 模仿学习权重与 r16 1ch 数据

## 评估维度

| 维度 | 说明 |
|---|---|
| 算法类型 | online / offline / model-based / residual / hierarchical |
| 观测/动作 | 是否吃图像+BEV；连续控制还是离散动作 |
| CARLA 版本 | 0.9.16 兼容性、ScenarioRunner/Leaderboard 依赖 |
| 数据需求 | 是否需要大量在线交互、专家数据、奖励函数 |
| 计算 | 单卡 24GB 是否可跑，训练时长 |
| 安全 | 是否有安全约束/恢复机制 |
| 许可证 | 是否可以用于项目研究/二次开发 |
| 适配结论 | 可直接用 / 需改 adapter / 不建议 |

## 候选方向（初始）

- RL 框架：CleanRL、Stable-Baselines3、Tianshou、RLlib、Acme、DreamerV3、TD-MPC2
- Offline RL：CQL、IQL、TD3+BC、AWAC、Cal-QL
- CARLA：Roach、CIRL、CARLA-Gym、Leaderboard、ScenarioRunner
- AD 模型/框架：TransFuser++、InterFuser、Think2Drive、LMDrive、Senna、Hydra-MDP、VAD、SparseDrive

## 规则

- 先记录 URL/commit/license，再 clone；大仓库用 `--depth 1`；
- 不直接运行不可信代码；隔离 venv；
- 论文关键部分翻成中文，保留原文链接；
- 实验失败也记录，不伪造指标；
- 主训练/采集优先，研究任务让出 GPU。
