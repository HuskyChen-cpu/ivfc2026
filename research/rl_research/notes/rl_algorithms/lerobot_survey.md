# 框架 survey：LeRobot（HuggingFace）

更新：2026-12-12  
用途：评估 LeRobot 作为 IVFC 的 **模仿学习/动作头框架**备选，而不是替代 residual RL。  
范围：只读 GitHub/PyPI/README；**未安装、未跑 smoke**。

## 1. 基本信息

| 项 | 值 |
|---|---|
| 仓库 | https://github.com/huggingface/lerobot |
| 文档 | https://huggingface.co/docs/lerobot |
| 版本 | PyPI `lerobot 0.7.1`（2026-12-12 查询） |
| 许可证 | Apache-2.0 |
| Python | `>=3.12`（PyPI 0.7.1） |
| 维护 | 活跃：main commit `09227cf`（2026-12-10），pushed 2026-12-11；~29k stars |
| 定位 | 真实机器人 PyTorch 库：数据集、策略、训练/评估/部署工具 |

## 2. 它提供什么

- **LeRobotDataset**：Parquet + MP4（或图片）格式，状态/动作与视频同步；支持 HF Hub 流式加载、切分/合并/删除 episode；
- **硬件抽象**：统一 `Robot` 接口，支持 SO101/OpenARM/LeKiwi/Koch 等；可自定义机器人；
- **策略**（README 当前列表）：
  - 模仿学习：ACT、Diffusion Policy、VQ-BeT、Multitask DiT；
  - RL：HIL-SERL、TDMPC（QC-FQL 即将）；
  - VLA/world model/reward model 也有大量实现；
- **CLI**：`lerobot-train --policy.type=act ...`、`lerobot-eval`、`lerobot-rollout`；
- **仿真 benchmark**：LIBERO、MetaWorld 等；
- **第三方策略插件**：`lerobot_policy_*` 自动发现。

## 3. 对 IVFC 的价值

1. **ACT/Diffusion 参考实现**：上一轮动作头 survey 只读论文；LeRobot 提供可读的纯 PyTorch 实现、训练脚本和数据格式，适合对照 AutoMoT 的 token/traj 头。
2. **数据集格式**：r16 专家轨迹可以适配成 LeRobotDataset-like 结构（视频/特征 + state/action），用于离线 action loss/延迟对比。
3. **部署工具**：`lerobot-rollout` 展示了策略部署接口，可借鉴 observation/action 契约，但不直接适配 CARLA。
4. **CPU 可行性**：小 ACT/Diffusion 策略可在 CPU 跑通训练/推理，但 README 的完整策略/训练默认面向 GPU；CARLA 10Hz 仍需实测延迟。

## 4. 不适用/风险

1. **不是 CARLA/AD 框架**：没有 CARLA 环境、驾驶传感器、throttle/brake/steer 契约；需要自建 adapter。
2. **不是 RL 主路线**：ACT/Diffusion 是模仿学习；HIL-SERL 需要人类干预，不适合当前无人的 CARLA 闭环。
3. **依赖重**：Python>=3.12、视频解码、HF Hub、机器人硬件 extras；与本项目 Python 3.10 smoke venv 不一致，需单独环境。
4. **GPU 训练预期**：完整 VLA/世界模型很大；小 ACT 可 CPU，但不能按 README 的 SOTA 配置估计。
5. **数据格式转换成本**：r16 是 JSONL/特征，不是 LeRobotDataset；需要写转换、对齐视频/状态/动作。
6. **安全/奖励缺失**：没有 collision cost/SafetyMonitor；仍需 residual RL + shield。

## 5. 建议

- **不作为第一版主框架**；主路线仍是 SB3 residual RL + d3rlpy 离线 Q。
- 若要做 ACT/Diffusion 动作头对照：
  1. 先只读 LeRobot 的 ACT/Diffusion 实现和 dataset 格式；
  2. 用 r16 专家轨迹构造小型 chunk 数据集；
  3. 在独立 Python 3.12 环境安装 `lerobot[training]`，CPU 训练 tiny ACT；
  4. 比较 val action loss + CPU/目标 GPU 延迟，再决定是否进 CARLA；
- 不把 LeRobot 的机器人操作结果外推到 IVFC/CARLA。

## 6. 结论

LeRobot 是目前最完整的开源机器人模仿学习/策略工具链之一，ACT/Diffusion 实现和数据集格式对 IVFC 有参考价值；但它是机器人操作框架，不是自动驾驶 RL 框架，也不是 CARLA adapter。当前只做只读 survey，不安装、不训练、不接 CARLA。
