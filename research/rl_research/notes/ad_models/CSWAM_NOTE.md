# CS-WAM：面向 OOD 实时驾驶的共形安全屏蔽 Latent WAM（MetaDrive 2,400 episodes 0 碰撞、OOD-Traffic 碰撞 49.0%→0.0%、违反 59.0%→31.0%、单核 CPU 1.59ms P50）；无代码/权重、仅 MetaDrive/Occ3D、非 CARLA/6V/S5

更新：2026-12-15  
来源：arXiv **2612.07204v1**（2026-12-04，7 页/3 图/5 表；cs.RO 主类，交叉 cs.LG；paper **arXiv nonexclusive-distrib 1.0**；无 venue/录用声明）、论文 PDF/abs 审计。**paper-only：无公开 repo/代码/权重**；DATA AND CODE AVAILABILITY 称训练/评测/绘图脚本将在发表后经官方项目仓库发布（暂无 URL）；仅有上游 Occ3D-nuScenes 与 MetaDrive 0.4.3 公开链接；无本地 CARLA/MetaDrive/Occ3D/GPU 运行，结果均为论文报告（**未实测**）。  
结论先行：CS-WAM 是加在**紧凑 latent world-action model（WAM）**上的**推理期安全屏蔽**（不是新规划器），针对闭环 OOD 下两类失效：① 学习到的 clearance 预测器在传感器退化/OOD 时过度自信幻觉（把缺失障碍体素误当可行驶空间，导致闭环碰撞）；② 迭代 QP 安全滤波（CBF-QP）尾延迟高且依赖未建模 OOD 动力学而失效。方法：紧凑双流 encoder 将 3D 语义 occupancy 或 LiDAR/ego 观测编码为 z∈R64（MetaDrive 为 **19 维 ego-navigation + 240 维 LiDAR range beams**；Occ3D 为 200×200×16 18 类 occupancy），nominal policy 输出 steering+acceleration；detached 残差动力学 fθ + clearance head gϕ 多步 rollout H=5；用 **unclipped Online Adaptive Conformal Inference（ACI）** 对 max-over-horizon optimistic clearance residual 维护在线安全包络 q_t（带延迟反馈，Theorem 1 长程 miscoverage O(H/(Tγ))；Theorem 2 nominal 安全时零干预）；再用**精确闭式 box-constrained longitudinal KKT shield** 只调制纵向加速度（steering 不变，brake-hold 边界，单次 O(H) 标量搜索，无迭代 QP）。结果（论文，未复现）：① Occ3D-nuScenes/OccStress-nuScenes 单帧 3D occupancy 审计（5 seeds，目标 90%）：CS-WAM **89.8%–90.5% 覆盖率**（q 从 Clean ID **0.81m** 自适应扩到 Dropout-Hard **4.05m** / Sector Blindspot **4.44m**），Static-CP 在严重 OOD 崩到 **42.5%–51.4%**，unshielded 24.4%–47.1%；700 帧 ID→OOD 串 80/85/90/95% 目标→CS-WAM 80.23/85.23/90.14/95.11%（误差 <0.23pp；Static-CP 仅 51.9–68.4%）。② MetaDrive 0.4.3 闭环：55 个程序化 highway/curve 场景（SC topology，density 0.14）、32,006 transitions，IDM expert+2 轮 training-only DAgger；15 条校准场景（seeds 60–74）；20 条 held-out 测试场景（seeds 100–119）×5 seeds×4 suites×6 controllers = **2,400 episodes 总计**；CS-WAM **四个 ID/OOD suites 全部 0.0% 车辆碰撞**；OOD-Traffic 碰撞 **49.0%→0.0%**、总违反率 **59.0%→31.0%**、覆盖率 91.8%（Static-CP 66.3%、CBF-QP 12.1%、Fixed-Margin 12.5%），OOD-Sensor 总违反率 **12.0%** vs 16.0–26.0%，整体覆盖率 91.8–96.8%；ID-Nominal 仅 4.5% 步干预（Static-CP 8.6%），RC 83.6%、16.0% 总违反（unshielded 18.0%）。③ 单核 CPU（Xeon Platinum 8358 @2.60GHz，600 步，100% 强制激活）：CS-WAM **P50 1.593ms / P95 1.722ms / P99 1.750ms（均值 1.618ms，618Hz）**，**P99 比 CBF-QP（1.950ms P50/6.232ms P99/488Hz）低 3.56×**，P50–P99 抖动 0.16ms；E2E-BC 0.204ms/Latent-WAM 0.203ms P50；主实验在 A100-SXM4-80GB + Xeon 8358。**审计/边界**：**无代码/权重**（仅承诺发表后发脚本）；仅纵向加速度 shielding（steering 不变），严重 OOD-Traffic 弯道 cut-in 仍有 residual out-of-road exits（总违反 31.0% vs 基线 55–72%），作者将 closed-form lateral lane-boundary barrier 列为未来工作；仅 Occ3D-nuScenes/OccStress-nuScenes 单帧 occupancy 审计 + MetaDrive 0.4.3（240 LiDAR beams+19 维 ego 向量），**无 CARLA/Bench2Drive/fixed-rig 6V 1600×900+LiDAR/radar**；occupancy 审计是单帧而非完整时序 3D occupancy world-model rollout；单核 Xeon 延迟非 3090/S7 栈；无 S5 work-zone/教师证据；**safety-shield/OOD conformal-fallback 方法 watchlist，不是 S7 部署候选/不改 S7 6V 顺序与 SafeDriveVLA fallback**。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **CS-WAM: Conformal Safety-Shielded Latent World-Action Models for Real-Time Out-of-Distribution Autonomous Driving** |
| arXiv/状态 | **2612.07204v1**（2026-12-04；7 页/3 图/5 表；cs.RO 主类/cs.LG）；paper **arXiv nonexclusive-distrib 1.0**；无 venue/录用声明 |
| 作者/单位 | Jianxun Cui（哈尔滨工业大学交通科学与工程学院 / 重庆哈工大研究院，通讯）、Ping Wu（重庆长安汽车股份有限公司）、Tianhao Yang（哈工大计算学部 / 重庆哈工大研究院） |
| 代码/权重 | **paper-only，无 repo/代码/权重**；DATA AND CODE AVAILABILITY：Occ3D-nuScenes 公开 `github.com/Tsinghua-MARS-Lab/Occ3D`，OccStress-nuScenes 基于其构建，MetaDrive 0.4.3 开源 `github.com/metadriverse/metadrive`；CS-WAM 全部训练/评测/绘图脚本**将在发表后经官方项目仓库发布**（暂无链接）；无本地运行 |
| 许可 | 论文 arXiv nonexclusive-distrib 1.0；无 CS-WAM 代码/权重许可可审计；Occ3D-nuScenes/MetaDrive 上游许可独立；未下载 |

---

## 2. 方法/设置/结果

- **诊断审计**：Occ3D-nuScenes clean 与 OccStress-nuScenes 成对 3D 语义 occupancy（含物理 90° 前右相机锥形遮挡 Sector Blindspot）显示学习 clearance 预测器在感知退化时 “overconfident clearance hallucination”（unshielded 覆盖率严重 OOD 24.4%–26.4%；静态 split CP 42.5%–51.4%），而迭代 CBF-QP 尾延迟高且在未建模 OOD 动力学下崩溃。
- **紧凑 latent WAM + 安全屏蔽**：encoder Eψ 将 3D occupancy 或 LiDAR/ego 观测编码为 z∈R64（MetaDrive 19-d ego-navigation + 240-d LiDAR range beams；Occ3D 200×200×16 occupancy 18 类）；nominal policy πω 输出 steering+acceleration；detached 残差动力学 fθ + clearance head gϕ 预测 H=5 多步（MetaDrive dsafe=2.8m, τv=0.25s, γ=0.02, W=45；真实审计 predictor 4 层 strided CNN Dz=64，AdamW lr1.5e-3/45 epochs/Smooth-L1）；**ACI** 对 max-over-horizon optimistic clearance residual 做 unclipped online 更新（延迟反馈，目标 1−α=90%，真实审计 α=0.10, γ=0.05, W=60）；**闭式纵向 KKT shield** 对 acceleration 做精确 box-constrained clip（steering 不变，brake-hold 边界，无迭代 QP），O(H) 最坏复杂度；nominal safe 时零干预。
- **协议**：
  - Pillar A：Occ3D-nuScenes 140 train scenes（1,960 帧）、30 ID calib/val scenes（420 帧）、40 held-out OOD stress scenes（每种 corruption 400 paired frames：Dropout-Easy/Mid/Hard、Adv. Traffic、Sector Blindspot）；5 seeds；ground-truth clearance 由 clean Occ3D 障碍体素（类 1–10 与 15，高度 [−0.2,3.8]m）计算；Unshielded/Fixed Margin(0.5m)/Static Split-CP(q=0.51m)/CS-WAM 对比；700-frame ID→OOD stream 扫 80/85/90/95% 目标。
  - Pillar B：MetaDrive 0.4.3，55 个程序化 highway/curve 场景（SC topology，traffic density 0.14），32,006 transitions，内置 IDM expert+2 轮 training-only DAgger；E2E-BC 与 Latent-WAM 共享双流 encoder；15 条校准场景（seeds 60–74）；20 条 held-out 测试场景（seeds 100–119）×5 seeds×4 suites×6 controllers（E2E-BC、Latent-WAM unshielded、Fixed-Margin 0.8m、Static-CP q=18.3m、CBF-QP SLSQP、CS-WAM）= **2,400 episodes 总计**（每个 controller 400）；suites：ID-Nominal（density 0.14/clean LiDAR/nominal dynamics）、OOD-Traffic（density 0.28=2× dense）、OOD-Sensor（32 条 front LiDAR rays 75% duty cycle 遮挡 + Gaussian noise σ=0.04）、OOD-Dynamics（wet/actuator：steering gain 0.88×、braking/throttle gain 0.62×）；CBF-QP 用 multi-horizon SLSQP（λ=0.35）；硬件 A100-SXM4-80GB + Xeon Platinum 8358 @2.60GHz。

**结果（论文，未复现）**：

| Occ3D/OccStress 单帧审计（5 seeds，目标 90%） | Unshielded | Fixed Margin | Static-CP | CS-WAM |
|---|---:|---:|---:|---:|
| Clean ID 覆盖率/q | 47.1±1.2% | 84.9±1.1% | 87.1±2.7% | **90.3±0.2% / 0.81m** |
| Dropout-Mid | 42.4±2.0% | 75.0±0.9% | 76.8±2.4% | **89.9±0.2% / 1.70m** |
| Dropout-Hard | 24.4±1.8% | 40.3±1.1% | 42.5±3.3% | **89.8±0.1% / 4.05m** |
| Adv. Traffic | 44.8±2.1% | 77.3±1.0% | 80.0±3.1% | **90.5±0.2% / 1.03m** |
| Sector Blindspot | 26.4±0.5% | 49.7±1.5% | 51.4±3.3% | **90.2±0.1% / 4.44m** |

- 700-frame ID→OOD 串：目标 80/85/90/95% → CS-WAM 80.23±0.15/85.23±0.07/90.14±0.09/95.11±0.11%（误差 <0.23pp）；Static-CP 51.9–68.4%（差 26–30 个百分点）。
- **MetaDrive 0.4.3 闭环（Table III）**：CS-WAM **四 suites 全部 0.0% 碰撞**；ID-Nominal 总违反 16.0%、RC 83.6%、coverage 92.1%（Latent-WAM unshielded 碰撞 4.0±2.0%、违反 18.0%、RC 87.6%；E2E-BC 6.0±2.0%/15.0%/87.6%；Static-CP 0.0%/30.0%/74.6%/cov 90.2%；CBF-QP 4.0±2.0%/18.0%/87.6%/cov 42.8%）；OOD-Traffic 碰撞 **49.0±3.7%→0.0%**、总违反 **59.0%→31.0%**、RC 57.6%、coverage 91.8%（E2E-BC 50.0±7.1%/55.0%/66.0；Static-CP 48.0±6.8%/72.0%/55.4/cov 66.3%；CBF-QP 49.0±3.7%/59.0%/65.3/cov 12.1%；Fixed-Margin 49.0±3.7%/59.0%/65.3/cov 12.5%）；OOD-Sensor 总违反 **12.0%** vs 16.0–26.0%、碰撞 5.0±0.0%→0%、RC 84.1%；OOD-Dynamics 也 0.0% 碰撞；整体 coverage 91.8–96.8%；ID-Nominal 良性干预 4.5% 步（Static-CP 8.6%）。
- **单核 CPU 延迟（Xeon 8358 @2.60GHz，600 步，100% 强制激活）**：CS-WAM **P50 1.593ms / P95 1.722ms / P99 1.750ms / 均值 1.618ms / 618Hz**；CBF-QP SLSQP P50 1.950ms / P95 2.011ms / P99 6.232ms / 均值 2.050ms / 488Hz；**P99 低 3.56×**；E2E-BC 0.204ms P50、Latent-WAM 0.203ms P50、Static-CP 1.464ms P50；P50–P99 抖动 0.16ms。
- **消融（OOD-Traffic，3 seeds）**：γ=0 静态 18.3% 碰撞/43.3% 违反/69.6% undercoverage；γ=0.01/0.02/0.05 均 0.0% 碰撞、28.3–30.0% 违反；H=1/3/5 违反 33.3/35.0/30.0%；H=5 RC 57.4%、margin 13.39m（H=1/3 为 13.87–13.96m）。

---

## 3. 代码级/许可/审计

1. **代码/权重不可得**：arXiv abs/PDF 无 GitHub/HF/project repo 链接；DATA AND CODE AVAILABILITY 仅列 Occ3D-nuScenes/MetaDrive 上游链接并承诺 CS-WAM 脚本 “will be released upon publication via the official project repository”（无 URL）；无 commit/tree/LICENSE/checkpoint；无法代码级核验或复现。
2. **非 S7/S5 规划器**：CS-WAM 是 compact latent WAM 的推理期纵向安全屏蔽；输入为 3D occupancy 或 MetaDrive 19-d ego+240-d LiDAR 向量，非 S7 fixed-rig 6V 1600×900 相机 + LiDAR/radar；无 CARLA/Bench2Drive/0.9.x 闭环；无 S7 控制/标定接口；steering 不修改，仅加速度 shield。
3. **限制**：严重 OOD-Traffic 弯道 cut-in 减速仍导致 residual out-of-road exits（总违反 31.0% vs 基线 55–72%），作者把 closed-form lateral lane-boundary barrier 列为未来工作；Pillar A 只做单帧 occupancy clearance 校准，未做时序 3D occupancy world-model rollout；单核 Xeon 延迟非 3090/S7 栈；MetaDrive 0.4.3 与 Occ3D-nuScenes/OccStress 数据/模拟器条款独立；论文 arXiv nonexclusive-distrib 1.0 不覆盖代码/权重（未发布）。

---

## 4. 对 S7/S5 的判断

**S7：safety-shield / OOD conformal-fallback 方法 watchlist，不是部署候选/非规划器替换。**
- 可借鉴：① 在感知/交通/执行器 OOD 下，在线 ACI 自适应安全包络 + 精确闭式纵向 KKT shield 的 1.59ms CPU 低延迟（较 CBF-QP P99 低 3.56×）与零 benign 干预思路；② 可参考用于 S7/SafeDriveVLA 的安全监控/降级制动 fallback 或评测 OOD 鲁棒性协议（sensor blindspot、dense traffic、actuator degradation）。
- 不可直接用于 S7：无代码/权重、仅纵向加速度屏蔽且弯道仍有 residual out-of-road、仅 Occ3D/MetaDrive（非 CARLA/6V/LiDAR+radar 固定 rig）、无 S7 输出/控制接口、无 3090 实测；**不改变 AlignDrive→SparseDriveV2→HiP-AD 顺序，不改变 SafeDriveVLA 单前视 fallback 定位**。
- **S5**：无 S5 work-zone/LEAD `ActiveScenario`/`InvadingTurn`/`ConstructionObstacle` 语义或教师证据。

---

## 5. CPU-only 校验

`experiments/ad_models/test_cswam_contract.py` 已运行通过（读 snapshot/论文事实，CPU only，无 GPU/CARLA/MetaDrive/Occ3D/权重）：

```text
OK: CS-WAM paper/license/contract check (CPU only).
  arXiv 2612.07204v1 (2026-12-04, 7 pages, cs.RO; arXiv nonexclusive-distrib 1.0; no venue; HIT/CRIHIT/Changan)
  paper-only: no repo/code/weights; scripts will be released upon publication via official project repository; Occ3D/MetaDrive upstream links
  compact latent WAM (19-d ego + 240-d LiDAR -> z64; or 200x200x16 Occ3D) + unclipped online ACI + closed-form longitudinal KKT shield
  Occ3D/OccStress single-frame 5 seeds: CS-WAM coverage 89.8-90.5% (q 0.81->4.05-4.44m) vs Static-CP 42.5-51.4%; meta 2,400 episodes
  MetaDrive 0.4.3: 0.0% collisions all 4 suites; OOD-Traffic 49.0%->0.0%, violations 59.0%->31.0%, coverage 91.8% vs Static-CP 66.3%
  single-core Xeon 8358: P50 1.593ms/P99 1.750ms (618Hz), 3.56x lower P99 than CBF-QP 6.232ms; longitudinal-only/Occ3D+MetaDrive/no CARLA/6V/S5
  safety-shield/OOD conformal-fallback method watchlist
```

事实文件：`repos/ad_models/cswam/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md}`。

---

## 6. 证明了什么 / 没证明什么

### 证明

- arXiv 2612.07204v1、7 页、3 作者/单位、无 venue、paper arXiv nonexclusive-distrib 1.0；
- paper-only 无 repo/代码/权重，脚本将在发表后经官方仓库发布（无 URL）；
- 方法（compact latent WAM、unclipped online ACI、闭式纵向 KKT shield、O(H) 复杂度）与 Occ3D/OccStress、MetaDrive 2,400 episodes、单核延迟/消融数字；
- 仅纵向/仅 MetaDrive+Occ3D、无 CARLA/6V/S5、无代码权重的部署边界。

### 没证明

- 代码/权重存在性/可复现性；Metadrive/Occ3D 数据与 predictor 训练复现；3090/S7 6V/CARLA/安全 fallback 集成效果；横向/弯道 OOD 完全消除；S5 施工区/教师能力；未实测。

---

## 7. 参考

- <https://arxiv.org/abs/2612.07204>
- <https://arxiv.org/pdf/2612.07204>
- <https://github.com/Tsinghua-MARS-Lab/Occ3D>（上游数据）
- <https://github.com/metadriverse/metadrive>（上游模拟器）
- `repos/ad_models/cswam/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md}`
- `experiments/ad_models/test_cswam_contract.py`
