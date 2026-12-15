# NAVSIMv2+：NAVSIM v2 的合成 LiDAR + 合成夜间扩展（navhard stage2 13,655 sweeps；配对 C vs C+L 证明 LiDAR 在 tight road/远界边界有用、夜间相机退化 >2×；FuseDrive 65M day/night 均值 92.1 PDMS/90.5 EPDMS）；代码/数据集未发、非 CARLA/6V/雷达/S5

更新：2026-12-15  
来源：arXiv **2612.18155v1**（2026-12-11，19 页；cs.CV；paper **arXiv nonexclusive-distrib 1.0**；无 venue/录用声明）、论文 PDF、项目页 `https://thatnn-jin.github.io/navsimv2plus/`（HTTP 200）审计。项目页按钮为 **Code soon / Dataset soon**，论文称 code 和 dataset 将在发表后发布；**无 NAVSIMv2+ GitHub/HF 代码/数据链接**；无本地 NAVSIM/GPU/CARLA/数据运行，结果均为论文报告（**未实测**）。  
结论先行：NAVSIMv2+ 是对 **NAVSIM v2 benchmark/environment** 的传感器条件扩展（不是新 planner 模型），保留原场景/标注/metrics/两阶段协议不变，补上两个空白：① **navhard stage 2 合成 LiDAR**：用 SplatAD 从 76 条 navhard logs 重建 225 个 segments（覆盖全部 **5,462** 个 stage-2 scenes；8 相机 2Hz + LiDAR 10Hz、每 segment 70–75 sweeps、30k optimization steps），在 stage-2 ego poses 按原始 sensor 格式（sensor index、ring）渲染 **13,655 sweeps / 193,792 vehicle boxes**（所有标注车辆含停放车为 rigid actor；stage-2 标注车框 z 项是 heading 不是高度，车高从 log pose 算；行人/骑行者/静态场景按静态处理），camera+LiDAR planner 可不改协议直接跑官方两阶段评测；SplatAD 渲染质量最佳（Chamfer 0.472m²/F-score 0.825/Ray MedAE 0.200m），DiffusionDrive 用真实 vs 合成 LiDAR 的 stage-1 结果仅差约 1 点（mIoU 50.6→49.6，EPDMS 73.7→72.4），stage-2 合成 mIoU 41.2/EPDMS 41.4。② **navtest/navhard 合成夜间**：零样本 Cosmos-Transfer2.5（Canny 边缘控制图 20/40 + 文本 prompt + 单张真实 nuScenes 夜间图作 style reference），仅转换当前帧 3 个前视相机 + 后视相机（1920×1080，20 denoising steps），侧视相机/历史帧/LiDAR/标注不变；前左/前右用 dense depth 在前视共享约 9° FOV 重叠区 warp，后视独立转换；检测红/绿信号灯并固定透镜区域；自动质量门（亮度/高光/结构/相邻相机 CIELAB 差/绿变红/SigLIP 车辆保留）+ 人工检查，保留 **10,982/12,146 navtest scenes（90.4%）** 和 **5,672/5,912 navhard scenes**，navhard 夜间在 **188/225** 对两 stage-1 场景均保留的 scene pairs 上计分；验证（10,684 night scenes 中 1,845 抽样）FID **87.0** vs 光学压暗 −4EV 98.8/day 120.8，edge F1 **0.923** vs 0.639；所有 planner 仅用真实日间数据训练，合成夜间下 camera-only planner 掉 **5.4–6.2 PDMS/EPDMS 点**，camera+LiDAR 只掉 **1.9–2.9 点**（退化 >2×）。③ **配对 C vs C+L 评测（同架构/同训练配方，仅 LiDAR 输入不同）**：DiffusionDrive C→C+L 日间 navtest +1.4 PDMS/+1.3 EPDMS，navhard +3.8 EPDMS（S1 +2.8/S2 +3.4）；合成夜间 navtest **+4.7 PDMS/+4.4 EPDMS**，navhard +3.6 EPDMS（S1 +10.0/S2 +0.0）；TransFuser 日间 navtest +0.6/+0.8、navhard +0.0，夜间 +3.7/+3.8 与 +1.5 EPDMS；LiDAR 只有在 architecture 真正使用它时有效，DiffusionDrive 在 navtest 上增益主要来自 **drivable-area compliance（DAC）**：最窄 1/5 场景 **+3.1 EPDMS**（DAC 88.9→91.9%），宽路 −0.1（DAC 100% 不变）；28–32m 远界边界误差 **1.42→1.05m（−0.37m）**，近处 0–4m 0.59→0.64m（+0.05m）。④ **FuseDrive**（基于 DAOcc+DiffusionDrive 的 camera+LiDAR planner，65.0M 参数/56.0M 感知；3 前视相机 704×256 + 当前 LiDAR sweep + 3 past sweeps + ego velocity/accel + command；无 route/map/past images；BEV ±54m；64 proposals×8 poses；critic 预测 PDM 子分数选最优；训练两阶段：感知 10 epochs + 联合 30 epochs（batch96/8 GPUs, AdamW lr2e-4）；推理不用 simulator；navhard 用 DrivoR 选择权重+TOAD 5 iters/64 samples/8 elites）：日间 navtest **PDMS 93.2/EPDMS 91.4**、navhard **S1 82.2/S2 62.5/EPDMS 51.2**；合成夜间 navtest **PDMS 90.9/EPDMS 89.6**、navhard **S1 79.2/S2 59.6/EPDMS 47.9**；day+night 均值 navtest **PDMS 92.1/EPDMS 90.5**（所有被评测 planner 最高，夜间 navtest 最高）；但 navhard 日间仍落后使用额外 SimScale 合成数据的 DrivoR†（94.6/54.6 EPDMS）与 FPD-Drive†（94.8/54.6），夜间 FPD-Drive† 48.8 vs FuseDrive 47.9，作者声明 FuseDrive 是非 SimScale 训练中最佳；消融去掉 LiDAR（特征换 learned constant 重训相机-only）navtest 92.5→91.9 PDMS / 91.1→90.2 EPDMS / EP 93.0→91.2 / DAC fail 210→227（损失主要在 ego progress，作者称 LiDAR 对其 critic 更多是 EP 而非 DAC）。**审计/边界**：**代码/数据集尚未发布**（Code soon/Dataset soon；项目页称页面图像/派生合成 LiDAR/night 数据为 CC BY-NC-SA 4.0；论文 arXiv nonexclusive-distrib 1.0；上游 NAVSIM/OpenScene/nuPlan/SplatAD/Cosmos-Transfer2.5 各自条款）；该工作是 **NAVSIM v2 非反应式开环 benchmark + pseudo-simulation**，**无 CARLA/Bench2Drive 闭环**；FuseDrive 输入 **3 前视相机+LiDAR（C+L）**，非 S7 fixed-rig 6V 1600×900+LiDAR/radar，无 radar；合成 LiDAR/night 是生成数据（虽经真实 LiDAR/夜间图像验证，stage-2 渲染相机细节较少、夜间 90.4% navtest 场景/188/225 navhard pairs、无侧视/历史帧夜间转换）；无 inference latency/3090 数据；无 S5 work-zone/教师证据；**sensor-modality benchmark/评测设计 watchlist**（对 S7 6V+LiDAR 传感器价值论证和配对消融有参考，但不改 S7 6V 顺序/SafeDriveVLA fallback）。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **NAVSIMv2+: When Does LiDAR Help End-to-End Driving?** |
| arXiv/状态 | **2612.18155v1**（2026-12-11；19 页；cs.CV）；paper **arXiv nonexclusive-distrib 1.0**；无 venue/录用声明 |
| 作者/单位 | Youngwan Jin, Junyong Lee, Daehan Kim, Seokhyeon Yoon, Yagiz Nalcakan；Hyundai Rotem, Korea / Yonsei University, Korea |
| 项目/代码/数据 | 项目页 `https://thatnn-jin.github.io/navsimv2plus/` HTTP 200；按钮 **Code soon / Dataset soon**，论文称 code 和 dataset 发表后发布；**无 NAVSIMv2+ GitHub/HF 链接**（页面仅链上游 NAVSIM/OpenScene/MTGS/SplatAD/Cosmos-Transfer2.5 与 NAVSIM challenge HF spaces）；无 repo/数据/权重下载或运行 |
| 许可 | 论文 arXiv nonexclusive-distrib 1.0；无 repo LICENSE 可审计；项目页称页面中 nuPlan 相机图像/派生 LiDAR（合成 night/LiDAR）按 **CC BY-NC-SA 4.0** 共享；logo 改编自 NAVSIM（Apache-2.0）；上游数据/模型/simulator 条款独立 |

---

## 2. 方法/设置/结果

- **扩展协议**：保持 NAVSIM v2 scenes/annotations/metrics/two-stage protocol 不变，新增 navhard stage2 合成 LiDAR 与 navtest/navhard 合成 night。
- **合成 LiDAR 管线**：76 navhard logs → 225 segments 覆盖全部 5,462 stage-2 scenes（8 相机 2Hz + LiDAR 10Hz，每 segment 70–75 sweeps，30k optimization steps，SplatAD）；阶段2 ego pose 渲染（sensor index、ring 与原始传感器格式对齐，现有 C+L planner 免改协议）；13,655 sweeps、193,792 vehicle boxes；所有标注车辆含停放车用 rigid actor；阶段2 车框 z 是 heading，不是高度，故高度由 log pose 计算；行人/骑行者/静态场景随静态物体。
- **合成夜间管线**：Cosmos-Transfer2.5 零样本，Canny 边缘控制图（20/40）+文本 prompt+每场景单张真实 nuScenes night 图 style ref；转换当前帧 3 前视+后视相机，1920×1080，20 denoising steps；侧视/历史帧/LiDAR/标注不变；前左/前右利用前视 dense depth warp 共享约 9° FOV，后视独立；红/绿信号灯 lens 检测/粘贴固定 disc；自动 gates（亮度>25 L*、高光>3% L*>85、细节相关<−0.35、相邻相机 CIELAB >9、绿转红、3–40m 移动/ego 路径车辆 SigLIP 保留）+ 人工检查；保留数量与配对数见上。
- **验证**：SplatAD vs GS-LiDAR/RealEngine/ray-casting/MTGS depth（8 场景）Chamfer 0.472/0.813/2.173/1.084/2.164 m²，F-score 0.825/0.755/0.724/0.730/0.610，Ray MedAE 0.200/0.220/0.264/0.355/0.478 m；DiffusionDrive navhard stage1 真实 LiDAR mIoU 50.6/EPDMS 73.7 vs 合成 LiDAR 49.6/72.4，合成 stage2 41.2/41.4。
- **配对评测 Table 3**：

| Planner | Day navtest PDMS/EPDMS | Night navtest PDMS/EPDMS | Day navhard S1/S2/EPDMS | Night navhard S1/S2/EPDMS |
|---|---:|---:|---:|---:|
| LTF (C) | 83.3 / 83.6 | 77.4 / 78.1 | 67.3 / 36.9 / 25.0 | 62.0 / 40.4 / 26.1 |
| TransFuser (C+L) | 83.9 / 84.4 | 81.1 / 81.9 | 66.8 / 36.4 / 25.0 | 65.9 / 40.9 / 27.6 |
| DiffusionDrive (C) | 86.6 / 86.9 | 81.0 / 81.9 | 70.9 / 38.0 / 26.9 | 64.9 / 42.5 / 28.0 |
| DiffusionDrive (C+L) | **88.0 / 88.2** | **85.7 / 86.3** | **73.7 / 41.4 / 30.7** | **74.9 / 42.5 / 31.6** |

- **LiDAR 增益来源（DiffusionDrive pair navtest）**：tightest fifth +3.1 EPDMS（DAC 88.9→91.9%），wide −0.1（DAC 100→100%）；远界 28–32m 边界误差 1.42→1.05m（−0.37m），近 0–4m 0.59→0.64m（+0.05m）。
- **FuseDrive 结果（Table 5）**：day navtest 93.2/91.4，night navtest 90.9/89.6，mean 92.1/90.5；day navhard S1 82.2/S2 62.5/EPDMS 51.2，night 79.2/59.6/47.9。对比 ZTRS mean 84.8/82.8、GTRS-Dense 85.5/82.2、SparseDriveV2 91.0/89.5、DrivoR 91.7/88.9、TransFuser 82.5/83.1、DiffusionDrive 86.9/87.2；DrivoR† day 94.6/90.2/navhard 54.6、FPD-Drive† day 94.8/89.0/navhard 54.6（night navhard 48.8）、不带 SimScale 的 FuseDrive navhard day/night 51.2/47.9（night navhard 第二）；消融 w/o LiDAR 92.5→91.9 PDMS/91.1→90.2 EPDMS/EP 93.0→91.2/DAC fail 210→227。
- **局限/未来工作**：合成数据非真实；stage2 渲染相机细节较少、夜间只转当前帧前3+后视（保留 90.4% navtest、188/225 navhard pairs）；FuseDrive 在 navhard day 落后 SimScale 训练 planner、一个夜间也落后；无 latency/3090；未来将合成 LiDAR 扩展到 SimScale 训练数据。

---

## 3. 代码/许可/审计

1. **代码/数据未发布**：项目页 Code soon/Dataset soon，论文称发表后发布；无 NAVSIMv2+ repo commit/LICENSE/checkpoint；无代码级可运行核验。
2. **许可**：论文 arXiv nonexclusive-distrib 1.0；项目页称 nuPlan/派生图像与合成 LiDAR/night 数据为 CC BY-NC-SA 4.0（非商用、禁衍生）；NAVSIM logo Apache 2.0；上游 NAVSIM/OpenScene/nuPlan/SplatAD/Cosmos-Transfer2.5 条款独立；未下载数据/权重。
3. **S7/S5 边界**：NAVSIM v2 是非反应式开环 benchmark（navtest/navhard 两阶段 EPDMS），无 CARLA/Bench2Drive 闭环；FuseDrive 3 前视相机 704×256+LiDAR sweeps（C+L）非 S7 fixed-rig 6V 1600×900+LiDAR/radar、无 radar；无 S5 work-zone/LEAD 语义/教师证据；未实测。

---

## 4. 对 S7/S5 的判断

**S7：sensor-modality benchmark/评测设计 watchlist，不是部署候选/非 planner 替换。**
- 可借鉴：① 配对 C vs C+L 同架构/同配方评测，用于论证 S7 6V+LiDAR 传感器套件价值；② 关键发现：LiDAR 帮助主要在 tight road 的远界边界与 drivable-area compliance（DAC），宽路无增益，且架构必须真正利用 LiDAR；③ 合成 night/传感器条件验证与退化测试思路（camera-only 夜间退化 >2×）。
- 不可直接用于 S7：代码/数据未发布（且页面派生数据 CC BY-NC-SA 4.0）、NAVSIM 非 CARLA 闭环、C+L 非 6V/radar、无 latency/3090、无 S5；**不改 AlignDrive→SparseDriveV2→HiP-AD 顺序或 SafeDriveVLA fallback**。
- **S5**：无 S5 work-zone/LEAD `ActiveScenario`/`InvadingTurn`/`ConstructionObstacle` 语义或教师证据。

---

## 5. CPU-only 校验

`experiments/ad_models/test_navsimv2plus_contract.py` 已运行通过（读 snapshot/论文/项目页事实，CPU only，无 GPU/CARLA/NAVSIM/数据）：

```text
OK: NAVSIMv2+ paper/project-page/license/contract check (CPU only).
  arXiv 2612.18155v1 (2026-12-11, 19 pages, cs.CV; arXiv nonexclusive-distrib 1.0; no venue; Hyundai Rotem/Yonsei)
  project page navsimv2plus says Code soon/Dataset soon; paper code+dataset released upon publication; images/synthetic data CC BY-NC-SA 4.0
  adds 13,655 synthetic LiDAR sweeps/193,792 vehicle boxes to navhard stage2 (76 logs/225 segs/5,462 scenes) + synthetic night
  night: 10,982/12,146 navtest (90.4%), 5,672/5,912 navhard, 188/225 pairs; FID 87.0 vs 98.8 optical; camera-only loss 5.4-6.2 vs C+L 1.9-2.9
  paired DD C->C+L day +1.4 PDMS/+1.3 EPDMS navtest & +3.8 navhard; night +4.7/+4.4 navtest; tight roads +3.1 EPDMS, far boundary 1.42->1.05m
  FuseDrive 65M C+L: day PDMS93.2/EPDMS91.4, night 90.9/89.6, mean 92.1/90.5; navhard day S1/S2/EPDMS 82.2/62.5/51.2, night 79.2/59.6/47.9
  w/o LiDAR ablation 92.5->91.9 PDMS (DAC fail 210->227); NAVSIM-only/non-CARLA/3C+LiDAR/not 6V/radar/S5; sensor-modality watchlist
```

事实文件：`repos/ad_models/navsimv2plus/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md}`。

---

## 6. 证明了什么 / 没证明什么

### 证明

- arXiv 2612.18155v1、19 页、5 作者/两机构、无 venue、paper arXiv nonexclusive-distrib 1.0；
- 项目页 Code soon/Dataset soon、无 NAVSIMv2+ 代码/数据链接、派生数据 CC BY-NC-SA 4.0 声明；
- 合成 LiDAR/night 生成/验证协议与数字、配对 C vs C+L 表、LiDAR 增益来源、FuseDrive 架构/训练/结果/消融及局限；
- 非 CARLA/non-6V/S5、代码数据未发布的边界。

### 没证明

- 代码/数据集/checkpoint 可复现性/可访问性/许可落地；NAVSIMv2+ 数据构建与 FuseDrive 训练复现；S7 6V/radar/CARLA 闭环或 S5 迁移；3090/latency；未实测。

---

## 7. 参考

- <https://arxiv.org/abs/2612.18155>
- <https://thatnn-jin.github.io/navsimv2plus/>
- <https://arxiv.org/pdf/2612.18155>
- `repos/ad_models/navsimv2plus/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md}`
- `experiments/ad_models/test_navsimv2plus_contract.py`
