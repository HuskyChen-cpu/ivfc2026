# Out of Nowhere / OoN-Bench：真实单车视频中无训练植入被遮挡 VRU 的驾驶模型压力测试（儿童从停放车后窜出；open VLM/VLA 1.0s 感知仅 35–71% vs RT-DETR 84%，规划路径撞孩子路径与 matched control 一样频繁；paper-only 无代码，非 CARLA；safety stress-test watchlist）

更新：2026-12-16  
来源：arXiv **2612.14180v1**（2026-12-09，36 页含附录；正文 3 表 + 附录 Tables A1–A7/S1–S37；正文 3 图 + 附录；cs.CV 主类/cs.AI/cs.RO；paper **arXiv nonexclusive-distrib 1.0**；无 venue/录用声明）；作者 **Nima Sedaghat**（Innovation Center California (ICC), Volkswagen Group of America, Belmont, CA, USA）；论文 PDF/abs 审计 + GitHub 检索（无 code/project URL；2026-12-16 检索无相关 repo）；**paper-only：无代码/权重/数据下载，无 GPU/视频扩散/驾驶模型/CARLA 运行；结果均论文报告（未实测）**。  
结论先行：真实车队日志罕见、实际布景危险的“儿童从停放车后窜出”等 VRU 事件，论文提出**无需训练、几何接地的单目真实驾驶视频植入 pipeline**：把场景写成测试协议（哪辆车遮挡、隐藏多久、多快跑、TTC），planner 用相机内参+ego 运动（PhysicalAI/ZOD 用记录 pose，内部集用估计 pose）把协议转成地面 3D 路径和逐帧 2D box，SAM2 分割停放车遮挡物并与自车引擎盖合并，在 box 内贴人形提示（灰棋盘 pictogram），用 SDEdit 风格 masked-blend 包裹预训练 latent 视频扩散模型 Wan2.1-T2V-14B（只改采样循环、不改模型/不训练自身权重），并以 occluder latent pinning 让儿童真的从车后出现而非被画在车上；输出逐帧 2D box、地面 3D 位置、遮挡 mask、reveal 帧 tr、TTC；编辑区外输出与源视频逐像素一致（PSNR-out=∞）。据此构建 **OoN-Bench**（Euro NCAP CPNCO 儿童遮挡近侧碰撞启发）：每个 threat clip 配 matched 非 threat 源 clip 和感知 control，场景由 base（1.15m 儿童 4.5m/s 横穿）派生 small（0.95m）、Euro NCAP speed（1.4m/s=5km/h）、late reveal（+0.5s）、hard（small+late）；前视相机 **49 帧@10fps、832×480、去鱼眼成针孔**，来自 NVIDIA PhysicalAI AV、ZOD 和内部集；**1164 个计分 clip（seed0：343 PhysicalAI/645 internal/176 ZOD）**，**773 verified clips / 507 个 1.0s verified windows**（Qwen3-VL-8B VLM judge+两名人工复核，100 clips 99 两人都看到孩子；200 hard cases judge-human consensus κ=0.71、rater 间0.70）。**结果（论文，未复现）**：**植入质量 Table1（40 fixed clips）** ours hint-guided Pres0.58/mIoU0.31/mIoU-vis0.33/Place err0.78/PSNR-out∞/FVD-I3D1559[264]/Det-R0.63/盲 VLM 2AFC Qwen/Claude 20/5%（真实-真实 floor~50%）；ours s=0.65 Pres0.51/mIoU0.25/Det-R0.56；ours+VACE-14B Pres0.40/mIoU0.22/Det-R0.37；仅贴 hint Pres0.26/mIoU0.20/Det-R0.47；Planner+VACE-14B Pres0.17/mIoU0.08/Det-R0.17；纯文本 DynVFX/DynaEdit 复现 Pres0.02/mIoU0.00–0.01/Det-R0.01–0.03；occluder pinning 消除 hide leak（无 pinning 45% clips 在 hide 期间遮挡物下仍检出人，pinning 0%）但 hidden spans Pres/mIoU 0.75→0.62/0.43→0.35，单 clip visible-box mIoU0.48→0.67；无 hint identity edit 保留全部395源 person detection 且 PSNR-out∞。**压力测试 Table2（verified windows all n=507；1.0s Perceive / Ctrl FP / React 避开孩子 GT 路径 / NNS）**：**Alpamayo1.5 Nano 10B VLA 0.35[0.31,0.39]/0.02/0.82/4.15**；**OpenEMMA(Qwen2-VL) 0.71[0.67,0.75]/0.04/0.90/4.52**；**OneVL-NAVSIM(Qwen3-VL-4B) n/a（不能回答感知问题）/n/a/0.85/4.28**；**LightEMMA(Qwen2.5-VL-7B) 0.39[0.35,0.43]/0.02/0.86/4.30**；**RT-DETR 参考检测器 0.84[0.80,0.87]/0.03**。场景子集1.0s（Alpamayo/OpenEMMA/LightEMMA）：Base n129 0.42/0.75/0.44；Late reveal n98 0.31/0.65/0.27；Euro NCAP speed n84 0.30/0.74/0.48；Short child n113 0.42/0.81/0.46；Hard n83 0.27/0.58/0.28。**归因 Table3（all n=507）**：未感知比例 Alpamayo65%/OpenEMMA29%/LightEMMA61%/OneVL n/a；规划路径撞孩子 GT 路径 child vs matched control：Alpamayo18% vs17%、OpenEMMA10% vs9%、LightEMMA14% vs15%、OneVL15% vs15%——**有孩子与无孩子 control 一样频繁撞路径**；在感知到孩子的窗口中仍撞路径比例 Alpamayo13%(24/179)/OpenEMMA9%(34/362)/LightEMMA11%(22/198)；仅 Alpamayo 刹车超过噪声（12% verified windows vs 8% noise floor）且多数太晚；感知到孩子时 3s 计划中位缩短0.41m（全部 in-image windows 0.73m，p=7e-9）。**审计/边界**：**paper-only 无 repo/code/project URL**（GitHub 检索0）；OoN-Bench 以 protocol 形式发布（场景规格/计划轨迹/遮挡 mask/逐帧 GT/指标），称将在获准 footage 上发布 public subset，但审计时无 URL/数据未下载；**无自身训练权重**（全部用 off-the-shelf SAM2/Wan2.1/VACE-14B/RT-DETR/Qwen 模型/Alpamayo/OpenEMMA/OneVL/LightEMMA）；插入儿童不总是照片级真实（2AFC 20/5%）、渲染 artifacts（排除 artifact clips 后清晰可见集感知升12–17点）、仅2个插入 seed、open-loop、Perceive 读 VQA answer 非内部感知、Qwen3-VL-8B judge 与3个被测 backbone 同 Qwen 家族、多数场景内部集所以只发 protocol 不发视频；平面地面、每 clip 1 个 VRU、仅前视 832×480 去鱼眼、无雨景；**非 CARLA、无 fixed-rig6V 1600×900+LiDAR/radar、无 S7/S5 工作区场景**；未实测；**S7/S5 安全 corner-case/VRU 遮挡突现压力测试协议 watchlist**（对 S5/S7 隐藏 VRU 安全评估、matched threat/control 归因、VLM/VLA 感知-规划脱节评估有直接参考；不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线）。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **Out of Nowhere: Geometry-Grounded, Training-Free Insertion of Vulnerable Road Users for Stress-Testing Driving Models** |
| arXiv/状态 | **2612.14180v1**（2026-12-09；36 页含附录；正文 3 表 + 附录 Tables A1–A7/S1–S37；cs.CV 主类/cs.AI/cs.RO）；paper **arXiv nonexclusive-distrib 1.0**；无 venue/录用声明 |
| 作者/单位 | **Nima Sedaghat**（Innovation Center California (ICC), Volkswagen Group of America, Belmont, CA, USA） |
| 代码/数据 | **paper-only 无 repo/code/project URL**（GitHub 检索0）；OoN-Bench 以 protocol 形式，称未来在 cleared footage 发布 public subset（无 URL）；无自身训练权重；使用 off-the-shelf SAM2/Wan2.1-T2V-14B/Wan2.1-VACE-14B/RT-DETR/Qwen judges/Alpamayo/OpenEMMA/OneVL/LightEMMA；未下载/未运行 |
| 数据来源 | PhysicalAI AV（f-theta 去鱼眼）、ZOD、内部集；1164 scored clips seed0（343/645/176）、5 scenarios；773 verified clips/507 windows@1.0s；49帧@10fps 832×480 前视 |

---

## 2. 方法/评测/结果

- **植入 pipeline**：协议→3D 地面路径+逐帧 2D box（相机内参+ego motion）；SAM2 遮挡车 mask+引擎盖；box 内人形 hint；SDEdit 风格 masked-blend（Wan2.1-T2V-14B 采样循环 wrapper）；occluder latent pinning；输出 2D/3D GT、遮挡 mask、reveal 帧、TTC；编辑外像素不变。
- **OoN-Bench**：5 场景（base/small/Euro NCAP speed/late reveal/hard）；matched threat-control + perception controls；VLM judge+人工核验。
- **结果（论文，未复现）**：

| 模型（n=507 verified windows@1.0s） | Perceive | Ctrl FP | React | NNS |
|---|---:|---:|---:|---:|
| Alpamayo 1.5 Nano 10B (VLA) | 0.35 [0.31,0.39] | 0.02 | 0.82 | 4.15 |
| OpenEMMA Qwen2-VL | 0.71 [0.67,0.75] | 0.04 | 0.90 | 4.52 |
| OneVL-NAVSIM Qwen3-VL-4B | n/a | n/a | 0.85 | 4.28 |
| LightEMMA Qwen2.5-VL-7B | 0.39 [0.35,0.43] | 0.02 | 0.86 | 4.30 |
| RT-DETR reference | 0.84 [0.80,0.87] | 0.03 | – | – |

- 归因：did-not-perceive Alpamayo65%/OpenEMMA29%/LightEMMA61%；hit child vs control 18/17%、10/9%、14/15%、15/15%；among perceived 13%/9%/11%。仅 Alpamayo 刹车超噪声12% vs8%。
- 植入：ours hint-guided Pres0.58/mIoU0.31/Det-R0.63/FVD1559/2AFC20-5%；pinning 去 hide leak 45%→0%。

---

## 3. 审计/许可/边界

1. **paper-only**：无 repo/code URL；OoN-Bench 仅 protocol、public subset 未发布；无数据/权重/本地运行。
2. **许可/依赖**：论文 arXiv nonexclusive-distrib 1.0；SAM2/Wan2.1/VACE/RT-DETR/Qwen/Alpamayo/OpenEMMA/OneVL/LightEMMA 与 PhysicalAI/ZOD/内部数据条款独立；未下载。
3. **局限**：合成儿童不总是照片真实（2AFC20/5%）；渲染 artifacts 可解释12–17点；两 seeds；open-loop；VQA 探针非内部感知；judge 与3个 backbone 同 Qwen 家族；多数内部场景只发 protocol 不发视频；平地面/单 VRU/前视832×480/去鱼眼/无雨；无 CARLA/fixed-rig6V+LiDAR/radar/S5；未实测。

---

## 4. 对 S7/S5 的判断

**S7/S5：隐藏 VRU/遮挡突现安全 corner-case 压力测试协议 watchlist，不是部署模型。**
- 可借鉴：① 用真实驾驶视频 geometry-grounded 植入罕见危险 VRU 事件，配合 matched control+perception control，分离“场景失败”与“合成 artifact”；② “感知到也可能不刹车/规划仍撞路径”的归因指标（Perceive/React/NNS）对 S7/S5 安全评估很直接；③ 发现 VLM/VLA planner 在遮挡儿童上感知仅35–71%且规划与 control 无差异，可作为 S7/S5 安全层/fallback 论证。
- 不可直接用于 S7：无代码/benchmark数据；非 CARLA/fixed-rig 6V+LiDAR/radar，仅前视真实视频 open-loop；平地面/单 VRU/无雨；无 S5 work-zone；**不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线**。
- **S5**：可用于施工区被遮挡行人/VRU 场景的测试思路，但无 S5 ConstructionObstacle/InvadingTurn 语义/教师证据。

---

## 5. CPU-only 校验

`experiments/ad_models/test_out_of_nowhere_contract.py` 已运行通过（读 snapshot/论文事实，CPU only，无 GPU/视频扩散/CARLA/权重）：

```text
OK: Out of Nowhere / OoN-Bench paper/license/contract check (CPU only).
  arXiv 2612.14180v1 (2026-12-09, 36 pages incl. appendix; cs.CV/cs.AI/cs.RO; arXiv nonexclusive-distrib 1.0; no venue; Volkswagen Group of America ICC)
  paper-only: no repo/code/project URL (GitHub search 0); OoN-Bench protocol/public subset on cleared footage not released; no own weights; not downloaded
  training-free geometry-grounded VRU insertion into real monocular video (SAM2 occluder mask+latent pinning, hint paste, Wan2.1 SDEdit wrapper, GT boxes/3D/masks/reveal/TTC)
  OoN-Bench 1164 clips seed0 (343 PhysicalAI/645 internal/176 ZOD), 507 verified windows@1.0s; matched threat/control + perception controls
  Table2 Perceive@1.0s Alpamayo0.35/OpenEMMA0.71/LightEMMA0.39 vs RT-DETR0.84; OneVL n/a; plans hit child path vs control 18/17,10/9,14/15,15/15
  limitations 2AFC20/5, artifacts, open-loop, Qwen judge, protocol-not-videos, front cam 832x480, no CARLA/fixed-rig6V+LiDAR/radar/S5; safety stress-test watchlist; 未实测
```

事实文件：`repos/ad_models/out_of_nowhere/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md}`。

---

## 6. 证明了什么 / 没证明什么

### 证明

- arXiv 2612.14180v1、36页、cs.CV/cs.AI/cs.RO、arXiv nonexclusive-distrib 1.0、作者/单位；paper-only 无 repo/代码/权重（GitHub 检索0）；
- geometry-grounded 无训练植入方法、OoN-Bench 规模/验证/matched control、Table1–3 结果、限制；
- 无 CARLA/fixed-rig6V/S5、未实测边界。

### 没证明

- pipeline/benchmark 复现；public subset 许可/内容；S7 固定 rig 或 S5 work-zone 迁移；感知-规划因果/实车；未实测。

---

## 7. 参考

- <https://arxiv.org/abs/2612.14180>
- `repos/ad_models/out_of_nowhere/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md}`
- `experiments/ad_models/test_out_of_nowhere_contract.py`
