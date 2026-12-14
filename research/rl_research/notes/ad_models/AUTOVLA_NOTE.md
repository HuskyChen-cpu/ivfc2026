# AutoVLA：Qwen2.5-VL-3B + action codebook + CoT/RFT

更新：2026-12-12  
来源：arXiv **2506.13757**、NeurIPS 2025、`ucla-mobility/AutoVLA` README/LICENSE、SafeDriveVLA B2D 对比表。只读；未下载权重、未跑 CARLA/GPU。  
结论先行：AutoVLA 是 3B Qwen2.5-VL VLA，核心是 **action codebook + CoT fast/slow + GRPO RFT**；B2D 报告 **DS 78.84 / SR 57.73**，低于 SafeDriveVLA/Orion-Lite/MindDrive。**License 是 UCLA Academic Software License**（仅学术/非营利、禁止转让/再分发），且当前仓库快照**没有 CARLA/team_code/B2D 评测代码**。因此不作为 S7 首选，只作 action tokenization/CoT/RFT 参考。

---

## 1. 基本信息

- 论文：AutoVLA: A Vision-Language-Action Model for End-to-End Autonomous Driving with Adaptive Reasoning and Reinforcement Fine-Tuning，arXiv **2506.13757**，NeurIPS 2025。
- 作者/机构：Zewei Zhou、Tianhui Cai、Seth Z. Zhao、Yun Zhang、Zhiyu Huang、Bolei Zhou、Jiaqi Ma（UCLA）。
- 代码：<https://github.com/ucla-mobility/AutoVLA>。
- 权重：HF `Zewei-Zhou/AutoVLA`（2026/05 发布）。
- 本地快照：`Open_Docker/rl_research/repos/ad_models/autovla/`（仅 README/LICENSE）。

---

## 2. 架构

- VLM：**Qwen2.5-VL-3B-Instruct**（CoT 标注用 72B，模型本身 3B）。
- **action codebook**：把连续轨迹离散成有限 vocabulary，自回归预测 action tokens。
- 双思考模式：
  - fast thinking：只出轨迹；
  - slow thinking：CoT reasoning + 轨迹。
- **RFT / GRPO**：用轨迹级 reward 做 reinforcement fine-tuning，减少简单场景的冗余 reasoning。
- 输入：raw visual input（nuPlan/nuScenes/Waymo/CARLA）；具体 CARLA agent 不在当前仓库快照里。

---

## 3. B2D 结果

SafeDriveVLA 对比表（外部报告，未在本机复现）：

| 方法 | DS | SR (%) | Efficiency | Comfort |
|---|---:|---:|---:|---:|
| ORION | 77.74 | 54.62 | 151.48 | 17.38 |
| MindDrive | 78.04 | 55.09 | — | — |
| **AutoVLA** | **78.84** | **57.73** | 146.93 | 39.33 |
| SafeDriveVLA CMD | 87.29 | 68.18 | 263.51 | 31.34 |
| Orion-Lite | 80.6 | 55.5 | 157.7 | 10.3 |

AutoVLA 的 Comfort 39.33 较高，但 DS/SR 低于 SafeDriveVLA/Orion-Lite；3B VLM + CoT 可能延迟不低。

---

## 4. License / 可用性（硬 blocker）

`LICENSE` 是 **Academic Software License**：

- 仅 academic/nonprofit researchers 可用；
- 禁止 further transferring/再分发（包括 derivative works）；
- commercial 需联系 UCLA Mobility Lab；
- 不是 Apache/MIT，不能作为提交镜像的再分发资产。

此外，当前仓库快照：

- 没有 `team_code/`、CARLA agent、B2D evaluation 代码；
- README 只提 CARLA 实验，B2D 结果来自外部对比/论文；
- 因此 **B2D 78.84/57.73 不能从该快照直接复现**。

---

## 5. 对 S7/S5 的影响

- **不是 S7 首选**：B2D 分数低于 SafeDriveVLA/Orion-Lite，且 license 限制再分发；无 CARLA agent 需自行移植。
- **不是 S5 教师**：没有 S5 锥桶/护栏场景语义。
- 可借鉴：
  - action codebook / action-token vocabulary；
  - fast/slow CoT 与 GRPO RFT 的训练思路；
  - 3B Qwen2.5-VL 作为 VLA backbone 的预算参考。
- 如果只做学术研究、不提交镜像，可作为 S7 的 3B 对照；但优先级低于 SafeDriveVLA/Orion-Lite/MindDrive。

---

## 6. CPU-only 校验

`experiments/ad_models/test_autovla_contract.py`：

```text
OK: AutoVLA contract/license (CPU only).
  NeurIPS 2025, arXiv 2506.13757; Qwen2.5-VL-3B
  action codebook + CoT fast/slow + GRPO RFT
  license: Academic Software License (academic/nonprofit only; no transfer)
  no CARLA/team_code/B2D eval code in this snapshot
  B2D 78.84/57.73 is external comparison, not reproduced
```

---

## 7. 参考

- 论文：<https://arxiv.org/abs/2506.13757>
- 代码：<https://github.com/ucla-mobility/AutoVLA>
- 权重：<https://huggingface.co/Zewei-Zhou/AutoVLA>
- 本地快照：`Open_Docker/rl_research/repos/ad_models/autovla/`
- `experiments/ad_models/test_autovla_contract.py`
- `SAFEDRIVEVLA_NOTE.md`（B2D 对比表与新增首选）
- `MINDDRIVE_COMPAT.md`、`ORION_SIMLINGO_COMPAT.md`
