# ReCogDrive：NAVSIM 90.8，B2D 71.36/45.45 但闭环管线未发布

更新：2026-12-13  
来源：`xiaomi-research/recogdrive`（main，commit `cdf669af`）、arXiv **2506.08052**、ICLR 2026、README/tree。只读/CPU 扫描；未跑 CARLA/GPU、未下载权重。  
结论先行：ReCogDrive（ICLR 2026，Apache-2.0）是 2B/8B VLM + 35M diffusion planner + DiffGRPO；NAVSIM RL **PDMS 90.8（2B）/ 90.4（8B）**，论文报告 Bench2Drive **DS 71.36 / SR 45.45**。但 README 明确：**“Bench2Drive training and closed-loop evaluation pipeline remains unreleased.”** 官方仓库只有 NAVSIM 代码/权重，没有 `bench2drive/`、`team_code/`、`carla/` 或 B2D checkpoint。B2D 数字不可复现；只进 watchlist，不是 S7/S5 候选。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | ReCogDrive: A Reinforced Cognitive Framework for End-to-End Autonomous Driving |
| 会议 | **ICLR 2026** |
| arXiv | **2506.08052** |
| 代码 | `xiaomi-research/recogdrive`，commit `cdf669af` |
| License | **Apache-2.0** |
| 模型 | 2B/8B VLM + 35M diffusion planner |
| 训练 | 三阶段：VLM SFT → IL → DiffGRPO |
| 权重 | HF `owl10/ReCogDrive-*`（NAVSIM） |
| NAVSIM | RL **PDMS 90.8（2B）** / 90.4（8B）；IL 86.5 |
| B2D（论文） | **DS 71.36 / SR 45.45**；Efficiency 138.18；Comfort 17.45 |

---

## 2. 方法

- VLM 学习驾驶认知/推理，输出 driving prior；
- diffusion planner 生成连续轨迹，避免语言空间动作的格式/可行性/慢推理问题；
- **DiffGRPO**：对 diffusion planner 做 group relative policy optimization，提升安全/舒适；
- 多阶段数据：generation → refinement → quality control。

---

## 3. 公开仓库实际内容

`tree_paths.txt` 只有：

```text
navsim/agents/recogdrive/...
navsim/planning/...
scripts/{training,evaluation}/...
```

**没有**：

```text
bench2drive/
team_code/
carla/
```

README 原文：

> The ReCogDrive Bench2Drive training and closed-loop evaluation pipeline remains unreleased. For a reference implementation, see the UniDriveVLA training configurations and CARLA evaluation commands.

即：

- NAVSIM code/weights 可用；
- B2D 训练/闭环代码未发布；
- B2D 71.36/45.45 是 **paper-only**；
- 不能从公开仓库直接跑 CARLA/B2D。

---

## 4. 对 S7/S5 的影响

- **不是 S7 候选**：没有 CARLA agent/传感器契约/B2D checkpoint；
- **不是 S5 教师**：没有施工场景语义；
- 若后续要复现 B2D，README 建议参考 UniDriveVLA 的 B2D 训练/CARLA 评测配置；那是另一套 6V + `bev` 管线，不是 drop-in；
- 2B/8B VLM + diffusion planner 的推理显存/延迟未知；8B 不适合 3090；
- 只进 watchlist。

---

## 5. CPU-only 校验

```text
OK: ReCogDrive contract (CPU only).
  ICLR 2026, Apache-2.0; 2B/8B VLM + diffusion planner + DiffGRPO
  NAVSIM RL PDMS 90.8 (2B) / 90.4 (8B); IL 86.5
  paper B2D DS 71.36 / SR 45.45, but B2D pipeline is unreleased
  no bench2drive/team_code/carla; only NAVSIM code/weights
  => watchlist only; not S7/S5
```

测试：`experiments/ad_models/test_recogdrive_contract.py`。

---

## 6. 限制

- 未下载/未加载 checkpoint；
- 未验证 NAVSIM 指标；
- B2D 数字只来自论文；
- 没有 CARLA/B2D 代码路径；
- 8B 模型显存/延迟未实测。

---

## 7. 参考

- <https://github.com/xiaomi-research/recogdrive>
- <https://arxiv.org/abs/2506.08052>
- 本地快照：`repos/ad_models/recogdrive/`
- `UNIDRIVEVLA_NOTE.md`、`DRIVESUPRIM_NOTE.md`
