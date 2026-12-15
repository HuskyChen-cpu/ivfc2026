# MomWorld：arXiv 2609.33737v2 Under Review；动量感知 latent world model + MoFlow；NAVSIM v1 90.2/navhard 42.8，B2D 附录 74.07/50.00%（main 非 paper-final，checkpoint 未发布）

更新：2026-12-15  
来源：arXiv **2609.33737v2**（v1 2026-09-27，v2 2026-09-30；稿件页眉 **Under Review，非录用**）、论文 PDF、GitHub `modaxiansheng/MomWorld` commit `71c9bdf8` snapshot（含 `navsim/` overlay README/RESULTS/RELEASE_MANIFEST、agent/config/features/scripts 及 `open_loop/` selected files）。只读/CPU；**未下载 checkpoint/数据集、未跑 CARLA/GPU/模型**。  
结论先行：MomWorld 在 **MomAD** 之上提出 **MoLWM**（从历史到当前观测初始化 latent 场景配置 + momentum，联合 rollout 未来 config 与 momentum；学习型 persistence、scene-conditioned momentum update、scene-adaptive reset gate；生成 Future World Memory，未来观测只训练期监督）+ **MoFlow**（momentum-conditioned flow matching 残差精修 + horizon-aware residual fusion，4 Euler steps；论文报告额外 8.4ms，总 138.9ms 含 base 130.5ms）。论文宣称 nuScenes 6s avg L2 **1.17m**（MomAD 1.42）、collision **0.79%**（0.90%）、TPC 1.19m，NAVSIM v1 **90.2 PDMS**、v2 navtest **90.1 EPDMS**、navhard **42.8 EPDMS**，B2D 220 附录 **DS 74.07 / SR 50.00%**（低于 HiP-AD/SparseDriveV2）。但代码/证据边界很关键：**main 分支明确不是 paper-final 实现**（缺显式 paired state-momentum dynamics、SMED/FWM/完整 MoFlow）；`navsim/` 只是 **filtered overlay**（不 vendor 完整 NAVSIM devkit），**checkpoint 未包含**（仅发布 SHA256，`momworld_gtrs_all_navtrain_98fb9bb.ckpt` 4201d129…e8592），数据集/tokens/caches/raw CSV 全部排除；NAVSIM 输入是 **2 帧相机 2048×512 + 4 帧 LiDAR sweep**（不是 S7 fixed-rig 6V），20 epochs/Adam 2e-4/batch2，40 LWR steps dt0.1s，16,384 轨迹词表。root MIT（继承 MomAD），`navsim` overlay Apache-2.0，paper CC BY 4.0；checkpoint 未发布；无 B2D 代码；无 work-zone/S5。只进高范围长时域 latent world model 方法 watchlist。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **MomWorld: Momentum-Aware Latent World Model for Long-Horizon Autonomous Driving** |
| arXiv / 状态 | **2609.33737v2**（v1 2026-09-27，v2 2026-09-30）；稿件页眉 **Under Review（非录用）**；paper license **CC BY 4.0** |
| 作者/单位 | Ziying Song, Shengkai Zhang, Lei Yang, Haozhuang Chi, Yuchen Liu, Jiangtao Su, Lin Liu, Ziyang Liu, Chen Lv；南洋理工、北京交通大学、中北大学、大连理工、清华 |
| 代码 | `modaxiansheng/MomWorld`，root **MIT**（Copyright (c) 2024 swc-17，继承 MomAD），commit `71c9bdf8d0a65a109174a13171fe8a5f19c7e5c2`（2026-10-07T06:31:28Z，“Merge verified nuScenes current-ego update”），repo ~2,191KB / 4 stars |
| 许可 | root MIT；`navsim/` overlay **Apache-2.0**（`navsim/LICENSE` + THIRD_PARTY_LICENSES）；paper CC BY 4.0；NAVSIM/OpenScene/nuPlan/maps 等各自许可 |
| 发布状态 | **main branch = 6s nuScenes prototype，README 明说 not yet exact paper-final implementation**（缺 paired state-momentum dynamics、Scene-Adaptive Momentum Dynamics、Future World Memory、完整 MoFlow）；**navsim/ 是 audited filtered overlay**（不 vendor 完整 NAVSIM devkit，要求 overlay 到兼容 NAVSIM checkout）；**checkpoint 未包含/未下载**，仅 manifest 给 SHA256 `4201d129bfb3a5e00025a12d7921d3280d298c301a5b99f4bcfbd466521e8592`；datasets/token lists/metric caches/trajectories/raw CSV/per-scene 值均排除；manifest 称 27 focused regressions passed |

---

## 2. 方法

- **MoLWM（Momentum-Aware Latent World Modeling）**：
  - 从历史→当前多视角观测提取 latent scene **configuration** 与 **momentum**；在预测未来 horizon 中联合传播 config 和 momentum；
  - **Scene-Adaptive Momentum Dynamics (SMD)**：学习型 momentum persistence（初始化 0.9）+ scene-conditioned momentum update + scene-adaptive reset gate（accel threshold 3.0）抑制突变时的 stale momentum；
  - 产生 **Future World Memory (FWM)** 供候选规划/评分；未来观测编码成 detached Scene Queries 仅在训练期监督 latent rollout；推理只用历史/当前 + 模型生成的未来状态（causal）。
- **MoFlow（Momentum-Conditioned Flow Matching）**：
  - 对选中的 base trajectory 做 momentum-guided residual flow（MGRF），4 个 Euler steps + midpoint-time conditioning；
  - **Horizon-Aware Residual Fusion (HARF)**：残差 clip（2.0）、horizon factor、learned global gate（init -4.0），近时域保持稳定、远时域允许有限修正；paper 最优 4 steps，flow 8.4ms、总 138.9ms（其中 base 130.5ms；GPU 型号未在表内注明）。
- **NAVSIM 实现**：GTRS-Dense + **V-99-eSE VoVNet**，D=256 latent；输入 **2 相机帧（2048×512）+ 4 LiDAR sweeps**；**40 LWR steps @dt=0.1s（4s）**；固定 **16,384 轨迹词表**；训练 20 epochs、Adam lr2e-4、per-device batch2、mixed precision、grad clip5.0；rule selector/gates 仅 NAVTRAIN 训练；`rule_enabled` 默认 False、`rule_protocol="v2"`；checkpoint 未发布。
- **nuScenes 6s prototype（main/open_loop）**：camera-only 3s/6s 设置；可选 **10D current-ego conditioning**（ego 系 accel xyz / angular rate xyz / velocity xyz / steering angle），默认 `use_current_ego_status=False`，输出投影零初始化，**无 adapter-trained checkpoint**；CAN converter 为 nearest-timestamp（不保证严格 past-only），缺 CAN 补零。

---

## 3. 结果

### 论文报告

| Benchmark | 结果 |
|---|---|
| nuScenes 6s val | Avg L2 **1.17m** vs MomAD 1.42（−17.6%）；avg collision **0.79%** vs 0.90%；TPC 4–6s **1.19m** vs 1.42；**7.2 FPS on RTX4090**（manuscript-reported，非当前 evaluator 实测；MomAD 7.8 FPS） |
| NAVSIM v1 navtest | **PDMS 90.2**（12,146；NC 98.6 / DAC 98.2 / TTC 93.9 / Comf 100 / EP 85.7） |
| NAVSIM v2 navtest | **EPDMS 90.1**（11,989；+0.8 over Latent-WAM） |
| NAVSIM v2 navhard | **EPDMS 42.8**（Stage2 LK 55.3 / EP 81.7 / EC 54.7；Stage1 .7337） |
| Bench2Drive 220（Appendix Table 10） | **DS 74.07 / SR 50.00%**，Efficiency 198.87，Comfort 20.43，multi-ability mean 55.07（低于 HiP-AD 86.77/69.09、SparseDriveV2 89.15/70.00；同表 SimLingo 86.02/67.27） |
| 鲁棒性 | Turning-nuScenes L2 0.72m / col 0.26%；Adv-nuSc avg 0.733%；nuScenes-C snow/rain/fog 最佳/并列 |
| 消融 | MoLWM 全开/逐步 FWM-LWR-SMD-MGRF-HARF：navhard 41.7→42.8；nuScenes 6s L2@6 2.45→2.31；MoFlow 4 步最优，8.4ms flow latency |

### 仓库实际发布的 NAVSIM 严格结果（`navsim/RESULTS.md`）

同一 frozen unified checkpoint（NAVTRAIN-only，SHA256 `4201d129…e8592`）：

| Benchmark | 严格值 | 场景数 |
|---|---:|---:|
| NAVSIM v1 NavTest PDMS | **0.9020463636307717** | 12,146 |
| NAVSIM v2 NavTest EPDMS | **0.9010545135192526** | 11,989 |
| NAVSIM v2 NavHard combined（paper result1 / Table 5） | **0.4277559497825215**（stage1 .7337023 / stage2 .5679657） | 5,912 |
| NAVSIM v2 NavHard post-paper optimized | **0.4281794504595703**（同 checkpoint + label-free fixed 10% temporal consistency policy；stage2 .5682663） | 5,912 |

- 两个 NavHard 结果均 round 到 42.8，但 CSV SHA/Stage-2 子分不同；post-paper 优化不是论文 Table 5 的 artifact；checkpoint、数据集、token lists、caches、raw CSV 不在 repo。
- 27 个 focused regressions 在 manifest 标记通过（本地未运行）。

---

## 4. 对 S7/S5 的判断

**S7：长时域 latent world model 方法 watchlist，不是可部署候选。**

- NAVSIM 输入为 **2 相机 2048×512 + 4 LiDAR sweeps**，不是 S7 fixed-rig 6V；无 6V/FOV/K 标定；nuScenes 是 camera-only 6s，B2D 只有论文附录表；
- B2D 220 分数 **74.07/50.00%** 低于 HiP-AD/SparseDriveV2，且 **无 B2D 代码/权重**；
- **main branch 不是 paper-final**（缺关键 momentum/FWM/MoFlow 模块），checkpoint 未发布（仅 hash），NAVSIM overlay 需完整 NAVSIM devkit + 数据/maps/caches；不能直接复现论文 90.2；
- 10D current-ego adapter 默认关、零初始化、无训练后 checkpoint；CAN 对齐非严格因果；无本地 GPU/CARLA；
- 可借鉴：latent momentum rollout + Future World Memory + MoFlow 4-step 残差精修 + horizon-aware fusion；不替代 S7 6V 主候选。

**S5：方法参考。**

- 长时域 latent rollout/动量建模/残差融合可用于 S5 规划器或多步预测改进；
- 无 work-zone/S5 评测，无本地 CARLA/GPU；不改变 S5 LEAD/PDM-Lite 路线。

---

## 5. CPU-only 校验

`test_momworld_contract.py` 已运行通过（读 snapshot + 论文/源码/manifest 事实，CPU only）：

```text
OK: MomWorld paper/code/license/contract check (CPU only).
  arXiv 2609.33737v2 (Under Review, CC BY 4.0); repo MIT root commit 71c9bdf8; navsim overlay Apache-2.0
  main branch 6s nuScenes prototype NOT paper-final; checkpoint withheld (sha published); no B2D code
  NAVSIM: 2 cams 2048x512 + 4 LiDAR sweeps, 40 steps @0.1s, 16384 vocab, MoFlow 4 Euler steps
  results: v1 0.902046 PDMS, v2 navtest 0.901055 EPDMS, navhard 0.427756/0.428179; paper B2D 74.07/50.00
  fixed-rig 6V incompatible; no local weights/GPU/CARLA; method watchlist
```

事实文件：`repos/ad_models/momworld/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md,...}`。

---

## 6. 证明了什么 / 没证明什么

### 证明

- arXiv 2609.33737v2、Under Review 非录用、CC BY 4.0、作者/单位；
- repo commit `71c9bdf8`、root MIT/navsim overlay Apache-2.0、main branch 非 paper-final、overlay 边界、checkpoint hash 但未包含、27 tests manifest、manifest source revision；
- 方法/配置：2 camera frames 2048×512 + 4 LiDAR sweeps、40 steps dt0.1、16,384 vocab、MoFlow 4 steps、persistence 0.9、reset threshold 3.0、optional 10D current-ego default false/zero-init；
- 论文报告与 overlay 严格 NAVSIM 数值、B2D 附录 74.07/50.00；
- 无本地权重/GPU/CARLA。

### 没证明

- checkpoint/NAVSIM 数据运行、真实 CARLA 0.9.15/B2D 复现、论文 90.2/42.8 在未发布 paper-final 模块下的可复现性；
- B2D 220 的代码/ckpt 复现；
- S7 fixed-rig 6V 适配、真实传感器/延迟；
- S5 work-zone。

---

## 7. 参考

- <https://arxiv.org/abs/2609.33737>
- <https://github.com/modaxiansheng/MomWorld>（commit `71c9bdf8`）
- `repos/ad_models/momworld/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md,README.md,navsim/,open_loop/}`
- `experiments/ad_models/test_momworld_contract.py`
