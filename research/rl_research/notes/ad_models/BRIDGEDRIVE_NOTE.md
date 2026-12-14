# BridgeDrive：ICLR 2026 diffusion bridge，B2D LEAD 96.34/89.25，3V+LiDAR+4R

更新：2026-12-14  
来源：`ShuLiu-ETHZ/BridgeDrive` README/config、HF `liushu-ethz/BridgeDrive`、arXiv **2509.23589**。只读/CPU；未下载权重、未跑 CARLA/GPU。  
结论先行：BridgeDrive 是 ICLR 2026 的 **anchor-guided diffusion bridge** planner，code、training/eval、LEAD/DiffusionDrive/Fail2Drive 适配和两个 checkpoint 都已发布。B2D **PDM-Lite 87.99/74.99**、**LEAD 96.34±0.55/89.25±0.50**；LEAD 表是目前看到最高的 B2D 结果之一。但 LEAD 适配是 **3 相机 + LiDAR + 4 radar**，不是 fixed-rig 6V；FOV/相机数/雷达数都不同，不能 drop-in。它是强 planner 参考，不是 S7 现成方案。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 模型 | **BridgeDrive** |
| 会议 | **ICLR 2026** |
| arXiv | **2509.23589** |
| 代码 | `ShuLiu-ETHZ/BridgeDrive`（main） |
| 权重 | HF `liushu-ethz/BridgeDrive`（无 license card） |
| GitHub root LICENSE | **缺失/null** |
| 上游 | TransFuser / CARLA Garage / DiffusionDrive / LEAD（README 标 MIT） |
| 发布 | code、train/eval、LEAD + DiffusionDrive + Fail2Drive 适配、m1/m2 checkpoint |

---

## 2. 方法

- **Anchor-guided diffusion bridge**：把 coarse anchor trajectory 直接桥接到 refined plan；
- 保持 forward/reverse diffusion 的理论一致性，避免 DiffusionDrive 的 truncated process；
- 支持高效 ODE solver，面向实时部署；
- 输出 trajectory plan（B2D agent 转控制）。

---

## 3. Bench2Drive

| 训练专家 | DS | SR (%) | Effi | Comfort |
|---|---:|---:|---:|---:|
| PDM-Lite | **87.99** | **74.99** | 236.49 | 20.98 |
| **LEAD** | **96.34 ±0.55** | **89.25 ±0.50** | 202.92 | 23.24 |

- LEAD 表结果高于 PDM-Lite；
- 论文/README 只写 220 routes，**未 pin** old 220 vs 0.0.4 val；
- 不同 expert/data 的 87.99 与 96.34 不能当作同一训练条件；
- Fail2Drive 适配也已发布，可用于长尾泛化评测。

---

## 4. 传感器/适配

LEAD 适配：

- config target dataset 是 **`CARLA_LEADERBOARD2_3CAMERAS`**；
- `av_sensor_setup(lidar=True, radar=True, sensor_agent=True)`；
- `num_radar_sensors = 4`；
- 因此是 **3 相机 + LiDAR + 4 radar**，不是 fixed-rig 6V（6 相机 + 1 LiDAR + 5 radar）。

风险：

- 相机数 3 vs 6、FOV/K/位置不同；
- radar 数 4 vs 5；
- 不能只换标定；需要模型输入适配/重训；
- 3090 推理/显存未测。

---

## 5. Checkpoint/资产

| 文件 | 大小 |
|---|---:|
| `model_BridgeDrive_m1_k60_0030.pth` | **628,229,498 B** |
| `model_BridgeDrive_m2_k60_0030.pth` | **628,229,498 B** |
| HF total | **1,256,470,052 B / 1.17 GiB** |
| `config.json` | 7,724 B |

- 两个 checkpoint 各约 599 MiB；
- 比 AutoMoT（13.44GB）/ORION 7B 轻很多；
- 3090 权重容量不是问题，但输入/环境/延迟未测。

---

## 6. License 边界

- GitHub root **没有 LICENSE**；
- HF 权重 repo **没有 license card**（cardData None）；
- 上游 TransFuser/CARLA Garage/DiffusionDrive/LEAD 是 MIT，但**不自动覆盖 BridgeDrive 代码/权重**；
- 提交镜像/再分发前必须向作者确认；
- 只做研究/评测参考。

---

## 7. 对 S7/S5 的判断

- **不是 S7 drop-in**：3V+LiDAR+4R vs fixed-rig 6V+1L+5R；
- **不是 S5 教师**：没有施工场景语义/特权接口；
- **强 planner 参考**：code/weights 已发布、1.17GiB、LEAD 96.34/89.25，是 B2D 强基线；
- 若未来做 3V/前视+LiDAR 方案，BridgeDrive 值得优先评估；6V fixed-rig 仍需重训/输入适配；
- 当前只进 watchlist/reference，不改变 AlignDrive primary。

---

## 8. CPU-only 校验

```text
OK: BridgeDrive code/weight contract (CPU only).
  ICLR 2026; code + 2x 628 MB checkpoints + LEAD/Fail2Drive adaptations
  B2D PDM-Lite 87.99/74.99; LEAD 96.34/89.25
  LEAD config: 3 cameras + LiDAR + 4 radar; not fixed-rig 6V
  GitHub root LICENSE missing; HF weights no license card
  3090 inference/VRAM untested; no weights/CARLA/GPU
```

事实文件：`repos/ad_models/bridgedrive/FACTS.json`。  
测试：`experiments/ad_models/test_bridgedrive_contract.py`。

---

## 9. 证明了什么 / 没证明什么

### 证明

- ICLR 2026、arXiv 2509.23589、code/weights 已发布；
- B2D PDM-Lite 87.99/74.99、LEAD 96.34/89.25；
- LEAD 适配是 3 相机 + LiDAR + 4 radar；
- 2×628 MB checkpoint、HF total 1.17GiB；
- GitHub/HF license 缺失。

### 没证明

- 3090 推理/显存/延迟；
- fixed-rig 6V 适配成本；
- 0.0.4 val 表现；
- 训练复现；
- code/weight license 是否可再分发。

---

## 10. 参考

- <https://github.com/ShuLiu-ETHZ/BridgeDrive>
- <https://huggingface.co/liushu-ethz/BridgeDrive>
- <https://arxiv.org/abs/2509.23589>
- `repos/ad_models/bridgedrive/{README.md,config_training.py,hf_model_metadata.json,FACTS.json}`
- `experiments/ad_models/test_bridgedrive_contract.py`
- `AUTOMOT_NOTE.md`、`AGENTMOT_NOTE.md`、`BENCH2DRIVE_004_VAL.md`
