# PACR：可直接插到 planner 的物理约束 loss + Bench2Drive-PACR（4 车 ×220，参考 3090）

更新：2026-12-14  
来源：arXiv **2612.03194**（2026-12-02）、`lensfa-lzd/PACR`、`lensfa-lzd/Bench2Drive-PACR`、HF `lensfa/PACR`。只读/CPU；未下载权重、未跑 CARLA/GPU。  
结论先行：PACR 是目前最“可落地”的新增项之一：**Apache-2.0 code + 4.37GB 权重**，loss 即插即用（`[...,P,2]` waypoints，P≥4），不改造推理；配套 **Bench2Drive-PACR** 在官方 220 路由上跑 **4 种车 ×5 种天气/摩擦 = 880 episodes/model**，参考 GPU 正是 **RTX 3090 24GB**、CARLA **0.9.15**。它直接针对 S7 的 planning-to-execution gap（轨迹可行/执行器饱和），可接到 AlignDrive/SparseDriveV2/HiP-AD 的微调里；但本地未跑，Bench2Drive-PACR 分数不能与官方单平台 B2D 220 直接横比。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **PACR: Physics-Aware Constraint Regularization for Bridging the Planning-to-Execution Gap in End-to-End Autonomous Driving** |
| arXiv | **2612.03194**（2026-12-02，cs.RO） |
| 单位 | University of Macau；Afari Intelligent Drive |
| 作者 | Zhuding Liang, Tianyi Yan, Xingtai Gui, Jikai Wang, Jiahao Gong, Feiyang Tan, Cheng-zhong Xu, Jianbing Shen |
| PACR code | `lensfa-lzd/PACR`（**Apache-2.0**） |
| Benchmark | `lensfa-lzd/Bench2Drive-PACR`（**Apache-2.0**） |
| 权重 | HF `lensfa/PACR`（**Apache-2.0**，**4.37 GB**） |
| 参考环境 | Python 3.8.20；torch 2.4.1+cu118；CARLA 0.9.15；**RTX 3090 24GB** |

---

## 2. PACR loss（代码级）

```python
from pacr import pacr_loss

regularizer = pacr_loss(
    xy,                 # [..., P, 2], P >= 4, ego-frame meters
    vehicle="passenger",
    road="dry",
    first_t=0.5,
    dt=0.5,
)
regularizer.mean().backward()
```

契约：

- 输入 future ego-frame positions，`[..., P, 2]`，**P ≥ 4**，等间隔，**不含当前 pose**；
- 输出 per-trajectory loss，保留 leading dimensions；
- CPU/GPU 都可跑；
- DiffAD 把它加到 **6 个 future waypoints** 上，weight 1.0；原 FM/MSE 仍保留；
- 不改变推理 pipeline。

物理含义：

- 解析重建加速度、jerk、steering angle、steering rate 需求；
- 与车辆/路面 capability 比，归一化到统一 feasibility boundary `rho = 1`；
- 只惩罚局部 `rho > 1`，不整体压制运动；
- 支持 vehicle profile 和 road friction。

---

## 3. Bench2Drive-PACR

| 项 | 事实 |
|---|---|
| 基础 | Bench2Drive 0.0.4，官方 220 routes，CARLA **0.9.15** |
| 车辆 | **micro**（Microlino）、**passenger**（Lincoln MKZ）、**performance**（Mercedes Coupe）、**van**（Mercedes Sprinter） |
| episodes | **880/model = 220 ×4** |
| 天气/摩擦 | 5 种；friction **1.00 / 0.75 / 0.55 / 0.35** |
| 传感器 | 每种车体挂 **6 RGB cameras** + GNSS/IMU（标准 B2D agent 接口） |
| 指标 | DS、SR + **PVR**（Physical Violation Rate）、**CSR**（Controller Saturation Rate）、**PTR**（Plan Tracking Residual） |

关键：

- **6 RGB cameras** 与 S7 fixed-rig 6V 的相机数一致，但安装位置/车辆平台不同；
- 4 种车 + 摩擦变化直接对应 IVFC 的车辆动力学/执行器约束；
- 880 episodes 是 **Bench2Drive-PACR 扩展**，不是官方单平台 220 排行榜；
- 不能把表里的 DS/SR 直接与官方 B2D 0.0.4 220 分数横比。

---

## 4. 结果（DiffAD）

| 车辆 | Baseline DS/SR | + PACR DS/SR | PVR (base→PACR) |
|---|---:|---:|---:|
| Micro | 68.09 / 38.6 | **70.36 / 42.3** | 95.3 → 75.6 |
| Passenger | 64.08 / 29.5 | **64.99 / 31.4** | 90.0 → 58.0 |
| Performance | 61.72 / 25.0 | **62.25 / 29.5** | 75.5 → 36.0 |
| Van | 38.11 / 8.2 | **43.33 / 16.4** | 98.8 → 81.6 |

论文报告的最大增益：

- VAD Micro **+10.80 DS**；
- Van Clear **+8.1 DS / 2.3× SR**；
- PVR 最多降 **56%**；
- CSR/PTR 也下降。

注意：

- 这些是 **Bench2Drive-PACR** 结果，不是官方 B2D 220；
- DiffAD 权重有 `diffad-fm.pt` 和 `diffad-fm-pacr.pt` 两个，各约 2.185GB；
- 3090 是参考 GPU，但本地未跑。

---

## 5. 对 S7/S5 的判断

**S7：高优先级、可落地的 planner 正则化候选。**

- loss 可直接加到 AlignDrive/SparseDriveV2/HiP-AD 的微调目标；
- 输入就是 waypoint `[...,P,2]`，S7 的 6×2 轨迹满足 P=6；
- 不改推理、不改模型结构，适合现有 6V 模型；
- 参考环境是 CARLA 0.9.15 + RTX 3090，和 S7 目标一致；
- 但需要重新训练/微调 planner，loss 权重、vehicle/road profile 要匹配 IVFC 车辆；
- **未在 fixed-rig 6V 上验证**；Bench2Drive-PACR 的 6 相机安装位置也不是 IVFC rig；
- 代码/权重 Apache-2.0，可先在 3090 上做单路 loss smoke，再跑短闭环。

**S5：间接相关。**

- 不处理施工区语义；
- 但施工区窄道/绕行/湿滑路面的轨迹可行性，PACR 的物理约束直接有用；
- 可作为 S5 执行层的 safety/feasibility regularizer。

---

## 6. License/可用性

- PACR repo：**Apache-2.0**；
- Bench2Drive-PACR repo：**Apache-2.0**；
- HF 权重：**Apache-2.0**；
- 第三方组件（CARLA/Bench2Drive/DiffAD 等）看 `THIRD_PARTY_NOTICES.md`；
- 权重 4.37GB，未下载；
- 代码可用，适合先做 CPU/单 GPU loss smoke。

---

## 7. CPU-only 校验

```text
OK: PACR code/benchmark contract (CPU only).
  Apache-2.0 loss + Bench2Drive-PACR; 880 episodes = 220 x 4 vehicles
  pacr_loss: [...,P,2], P>=4; 6 waypoints in DiffAD; CPU/GPU
  CARLA 0.9.15; Python 3.8.20; torch 2.4.1+cu118; RTX 3090
  DiffAD Van 38.11/8.2 -> 43.33/16.4; no CARLA/GPU run
```

事实文件：`repos/ad_models/pacr/FACTS.json`。  
测试：`experiments/ad_models/test_pacr_contract.py`。

---

## 8. 证明了什么 / 没证明什么

### 证明

- arXiv 2612.03194、University of Macau/Afari；
- PACR repo + Bench2Drive-PACR repo + HF 权重均 Apache-2.0；
- `pacr_loss` 签名/形状/P≥4/CPU-GPU 契约；
- Bench2Drive-PACR 220×4=880、4 车、5 天气、friction 1.00→0.35；
- CARLA 0.9.15、Python 3.8.20、torch 2.4.1+cu118、RTX 3090；
- DiffAD 结果与权重大小；
- 未下载权重、未跑 CARLA/GPU。

### 没证明

- 本地 loss 数值/训练收敛；
- 3090 实际训练/推理延迟；
- fixed-rig 6V 适配；
- 与 AlignDrive/SparseDriveV2/HiP-AD 的兼容性；
- Bench2Drive-PACR 与官方 B2D 220 的可比性；
- 权重/第三方组件的完整 license 兼容。

---

## 9. 参考

- <https://arxiv.org/abs/2612.03194>
- <https://github.com/lensfa-lzd/PACR>
- <https://github.com/lensfa-lzd/Bench2Drive-PACR>
- <https://huggingface.co/lensfa/PACR>
- `repos/ad_models/pacr/{FACTS.json,SOURCE.md,ABSTRACT.md,README.md,Bench2Drive-PACR_README.md,pacr_loss.py,hf_model_metadata.json}`
- `experiments/ad_models/test_pacr_contract.py`
