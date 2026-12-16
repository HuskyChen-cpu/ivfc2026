# BADAS-3-Edge：跑在行车记录仪上的驾驶世界模型（Empiric Earth；29.1M 学生蒸馏自 1.04B 教师；KV cache + 双相移流 8Hz/1GB NPU；CC BY 4.0；hosted model 无权重/代码；edge-world-model watchlist）

更新：2026-12-16  
来源：arXiv **2612.25011v1**（2026-12-15；cs.CV 主类 + cs.CL；PDF **23 页/32 表/7 图**；paper **CC BY 4.0**；abs 无 venue/comments）；作者 Roni Goldshmidt、Yossi Kindi、Hamish Scott、Lorenzo Niccolini（Empiric Earth）；**paper-only / hosted model**：abs/HTML/PDF 无代码/数据/项目 URL；GitHub 检索 BADAS-3-Edge 仅 1 个无关仓库（2026-12-16）；论文明确学生模型以 **hosted model** 提供、**权重未发布**；snapshot 仅 4 元数据文件；无权重/数据/NPU/GPU/CARLA 本地运行（**未实测**）。  
结论先行：BADAS-3-Edge 是**面向行车记录仪/1GB NPU 的紧凑因果视频 Transformer 驾驶世界模型学生**（非闭环 planner/CARLA 环境）：把 **1.04B BADAS-3.0** 教师的四类输出（碰撞风险、6 条候选轨迹 + 选择器、ego pose、速度）蒸馏到 **29.1M**（部署 29.13M = 28.25M trunk+heads +0.59M risk memory +0.29M selector；另加 CPU 2Hz 的 8.7M MotionStream，整栈 37.8M）；输入单张前视 **128×128**、8fps，`m=2` 帧 tubelet→64 个 16×16 patch→width 384；**12 层 causal ViT-S**（6 heads、RoPE、8 tubelet/512 token 窗口），主干由 **ViT-S Nexar World Model (NWM)**（20M dashcam 视频预训练）初始化。输出：risk head 注意力池化 trunk tokens 并带 8-tick memory；trajectory head 输出 6 条 64 点/6.4s 候选（给定速度下按 acceleration/curvature 控制 rollout），由 head 分类器与 **K-way selector**（读取 risk logit/readout）排序；pose head；speed head（主用 GPS/IMU 速度标量，camera speed 为 vision-only fallback）。蒸馏：教师 BADAS-3.0 1.04B 在 256px 上对 **221,572 训练流/5.84M ticks**（Nexar 166,238 原始 + NVIDIA PhysicalAI 39,049/196 reconstruction videos + 16,089 旧语料；5.84M training ticks）跑一次；risk loss `(1−λ)BCE(z,y)+λBCE(z,p_T)` λ=0.7；轨迹/控制/log-speed/backward pose 用 Huber；候选排序 KL 到教师；有 GT 时 GT 覆盖教师、教师置信错误处 mask；representation 用 `1−CKA` 对齐 trunk/block 2/5/8；约 **259,000 trunk steps**（representation→joint→refinement→deployed-regime）；部署态最后 3×3,000 步带 cache 序列训练，最终权重取末阶段 step-2500/3000 平均。流式：KV cache 保留 7 个旧 tubelet（448 token）+ 新 64 token，**2.35 GMACs/step**（全窗口 14.04 GMACs），cache 16-bit 8.3MB；两个相差 1 帧、共享权重的流 `r=P*f/m=2*8/2=8Hz`，每 125ms tick 一个输出；每流独立 cache/risk memory。评测：Kaggle BADAS 碰撞挑战 1,344 clips（672 正）；long-tail 884 clips/435 正/10 场景组；DAD/DoTA/DADA-2000；轨迹/pose/speed 用 nuScenes、Argoverse2 TbV、Waymo、PhysicalAI gold-eval-644/chunk99、Nexar、KITTI、NVIDIA-native；DCA-Bench 100 个重建真实 crash（4s 内 ≥0.3m 间距）；Euro NCAP 356 crash/no-crash twin pairs 由 CARLA 渲染；RV1126B Link dashcam（1GB NPU，RKNN fp16/int8）与 AGX Thor/Orin/Orin Nano TensorRT FP16；60 分钟持续运行。结果（论文，未实测）：**Table1 碰撞风险 student 整窗/缓存流** Kaggle mAP@TTA **0.933/0.901**、Kaggle AP 0.889/0.868、long-tail AP 0.981/0.975、mTTA 1.18s/0.88s、alert 0.88/0.77；teacher **0.949/0.898/0.995/1.51s/0.97**；Flash-Lite 22M 0.933/0.876/0.984/1.46/0.86；Cosmos-R2 2B tuned 0.889/0.778/0.941/1.10/0.49。**Table2 轨迹 6.4s minADE6/selected ADE (m)**：student gold-eval-644 **1.26/3.50**、nuScenes 1.14/2.92、AV2 1.22/3.03、Waymo 1.01/2.96；teacher 0.93/2.70、0.90/2.62、1.01/2.87、1.00/2.73；Alpamayo1.5 0.95/2.08 native、2.12/4.40 nuScenes；Alpamayo R1 1.03/2.30 native。**Table3 相机上开销**：12L cached two streams **80.1ms/8 outputs/s/fits/57.0+12.9MB NPU**；12L window recompute 185.4ms/5.39/no；Flash-Lite2.0 risk-only 256px 1601.3ms/0.62/no；teacher 无法在相机运行。**Table15 95% CI**：student whole window mAP .933 [.917,.948]、long-tail AP .981 [.974,.988]、mTTA 1.18 [1.11,1.25]；stream .901 [.879,.922]/.975 [.966,.983]/mTTA .88 [.82,.96]。**Table26 crash 基准**：DCA-Bench passes/NCAP score/false brake：K-way pick GPS/IMU **42/0.143/0.0**；camera speed K-way 45；head pick 40/0.146/0.0；teacher 54/0.296/0.0；Alpamayo R1 20.0/0.116；Alpamayo1.5 11.3/0.171/0.4；A2S 19.5/0.202/0.3；Qwen-Drive RL 12/0.005/41.3；SimWAM RL 11/0.030/59.6；full brake 98/1.000/100.0；recorded driver 45。**Table28 selector vs mean**：DCA passes/NCAP pairs 75/150/NCAP points/nuScenes corridor exit%：K-way pick **42/71/67/0.143/13.6**；mean of six **21/15/14/0.046/9.6**；random 26.3/31.0/28.3/0.074/17.5；slowest fixed 59/125/103/0.221/32.0（高制动代价）；oracle 60/130/143/0.221/0.0。**Table31 Jetson**：AGX Thor/Orin/Orin Nano student 8.3/15.0/24.9ms vs teacher 74.9/228.8/676.5ms（9.0×/15.3×/27.2×）。**Table32 int8**：cached tick fp16 81.2ms vs int8 54.5ms；12L window int8 153.1ms 全 >125ms。**60 分钟部署**：28,800 ticks 无 >125ms；median 80.79ms（重复 80.58/80.59）、p99 84.19ms、最差 112.65ms（冷启动）；MotionStream tick median 96.54ms；峰值 338MB resident；整板平均 2.92W、0.365J/output（高于 idle 0.155J）；risk logit 与 fp 参考 MAD 0.0144，27,526 个输出 alert 完全一致；360p ISP 后 frame-to-alert ≥约 86.5ms（不含 ISP capture）；持续运行使用预生成 patch tensor 125ms 时钟。局限：架构/初始化/loss 研究为 6,000 步 pilot（约 259,000 步 recipe 的 2%）、1–3 seeds；30k 初始化对照单 seed；depth 对照未在该预算重复；部署模型无 seed 方差；world model 用学生自身 tubelet/rotary 预训练，对照偏向它；representation 阶段未消融；pilot 无 teacher mask；DAD 仅 13 正例、DoTA/DADA 饱和；Kaggle 无速度通道故 BADAS DCA 行用 camera speed；planning 基准为开环（记录交通不反应、记录司机 DCA 近接触、Euro NCAP CARLA 渲染）；Alpamayo 对比非输入匹配；持续运行预生成 tensor 未含 ISP；单台相机无 ambient sensor；未做 quantization-aware training/per-config Jetson timing；hosted model 权重未发布；非闭环 planner/CARLA0.9.16/S7/B2D/S5。**S7/S5 edge-world-model / dashcam ADAS 效率 watchlist**（29.1M 蒸馏学生、KV cache+双相移流 8Hz/1GB NPU、80.1ms/tick、碰撞风险+6 候选轨迹+risk-aware selector+pose/speed；可借鉴 S7 延迟/VRAM/边缘部署与 selector-vs-mean 安全设计；非 S7 fixed-rig 可部署/S5 教师；不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线）。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **BADAS-3-Edge: A Driving World Model That Runs on the Dashcam** |
| arXiv/状态 | **2612.25011v1**（2026-12-15；cs.CV 主类+cs.CL；PDF **23 页/32 表/7 图**；paper **CC BY 4.0**；无 venue/comments） |
| 作者/单位 | Roni Goldshmidt、Yossi Kindi、Hamish Scott、Lorenzo Niccolini（Empiric Earth） |
| 代码/权重 | **paper-only / hosted model**：无代码/数据/项目 URL；GitHub 检索无匹配（1 个无关仓库，2026-12-16）；论文明确学生以 hosted model 提供、权重未发布；snapshot 4 元数据文件；外部 Nexar/NWM/NVIDIA PhysicalAI/Kaggle-BADAS/nuScenes/AV2/Waymo/KITTI/DCA-Bench/EuroNCAP-CARLA/Alpamayo/Qwen-Drive/SimWAM/Rockchip RV1126B/Jetson/TensorRT/RKNN 条款独立 |
| 运行/数据 | Link dashcam Rockchip RV1126B 1GB NPU（RKNN fp16/int8）；AGX Thor/Orin/Orin Nano TensorRT；teacher 221,572 streams/5.84M ticks；无本地 NPU/GPU/CARLA/权重/数据 |

---

## 2. 方法/结果（论文，未实测）

- **方法/协议**：见上（29.1M causal ViT-S + KV cache/双相移流 + BADAS-3.0 1.04B 蒸馏 + 8.7M MotionStream；四类输出；开环 crash/轨迹/pose/speed 与边端延迟评测）。
- **结果表**：

| 结果（论文，未实测） | 数值/内容 | 说明 |
|---|---|---|
| Table1/15 碰撞风险 whole/stream | Kaggle mAP@TTA .933 [.917,.948] / .901 [.879,.922]；AP .889/.868；long-tail AP .981/.975；mTTA 1.18s/.88s；alert .88/.77；teacher .949/.898/.995/1.51s/.97 | student 整窗=Flash-Lite，流式仍近；alert lead time 损失主要来自 cache/小模型 |
| Table2/20 轨迹与 Table24 | gold/nuScenes/AV2/Waymo selected ADE 3.50/2.92/3.03/2.96m（minADE6 1.26/1.14/1.22/1.01）；teacher 2.70/2.62/2.87/2.73；Alpamayo1.5 2.08 native、4.40 nuScenes；speed MAE .945/.924/1.906/3.726 (nuScenes/AV2/Waymo/KITTI)，pose SE(3) .134/.115/.158/.190m | 单前视 128px+速度标量；camera-speed fallback 明显更差（selected 5.33 gold） |
| Table3/31/32/60min 部署 | RV1126B cached 80.1ms/8 outputs/s/fits 57.0+12.9MB；window 185.4ms/5.39/no；Flash-Lite 1601.3ms/0.62/no；Jetson 8.3/15.0/24.9ms vs teacher 74.9/228.8/676.5ms；cached int8 54.5ms；60min 28,800 ticks median 80.79ms p99 84.19 worst 112.65，峰值 338MB，2.92W，0.365J/output | 1GB NPU 全栈可跑；通过 cache 训练恢复流式轨迹能力；预生成 patch tensor |
| Table26/28 crash/selector | DCA passes 42 vs mean 21/random 26.3；NCAP points .143 vs mean .046/random .074；pairs75/67 vs mean15/14；slowest fixed 59/.221 但 corridor exit32.0%；recorded driver45；full brake98/1.0 | 选择 6 候选单条而非平均显著更安全；最慢静止候选有高误刹/走廊退出代价 |
| 局限 | 6,000 步 pilot（~2% recipe）/1–3 seeds；DAD13正例、DoTA/DADA饱和；Kaggle无速度通道；planning 开环、记录交通非反应、Euro NCAP CARLA 渲染；单台相机/预生成 tensor；hosted 权重未发布；非闭环/S7/S5 | 未实测 |

---

## 3. 代码级审计/许可/边界

1. **可用性/许可**：arXiv abs/HTML/PDF 无代码/数据/项目 URL；GitHub 检索 BADAS-3-Edge 仅 1 个无关仓库（2026-12-16）；论文明确 student 为 **hosted model**、权重未发布；snapshot 仅 4 元数据文件；`test_badas_3_edge_contract.py` 通过；paper **CC BY 4.0**；外部 Nexar/NWM/NVIDIA PhysicalAI/Kaggle-BADAS/nuScenes/AV2/Waymo/KITTI/DCA-Bench/EuroNCAP-CARLA/Alpamayo/Qwen-Drive/SimWAM/Rockchip/Jetson/TensorRT/RKNN 条款独立；无权重/数据/代码/本地运行。
2. **代码级边界**：无代码可 AST/执行/复现；Table1–32/轨迹/碰撞/延迟/功耗仅论文报告；无法把 hosted model 接入 S7/S5 本地评测。
3. **边界**：面向 dashcam 单前视 128px + 速度标量的边缘世界模型/ADAS 输出（碰撞风险/轨迹候选/pose/speed），非闭环 planner/控制/6×2/CARLA0.9.16 闭环/B2D/fixed-rig6V/S5 work-zone；开环 planning/crash 基准；Euro NCAP 使用 CARLA 渲染但非 CARLA 闭环；hosted 权重不公开。

---

## 4. 对 S7/S5 的判断

**S7/S5：edge-world-model / dashcam ADAS 效率与选择器安全 watchlist，不是部署候选/教师。**
- 可借鉴：① 29.1M 因果 ViT-S 学生从 1.04B 世界模型蒸馏，KV cache 只算 64 新 token、双相移流补足 8Hz，1GB NPU 80.1ms/tick/338MB/2.92W 的边端预算思路；② 同一次前向输出 risk + 6 候选轨迹 + risk-aware selector + pose/speed，selector 读取 risk logit 使计划随场景风险变保守；③ selector 选单条而非平均（DCA 42 vs 21、NCAP pairs 71/15）同时暴露最慢候选误刹/走廊退出代价；④ 明确部署缓存训练（streaming regime）与缓存导致 alert lead time 变短的 caveat；⑤ 6,000 步 pilot/seed/开环/输入不匹配等限制透明。
- 不可直接用于 S7/S5：单前视 128px + 速度标量、无固定 6V/LiDAR/radar；开环 crash/planning 非闭环控制；hosted model 权重未发布无代码/数据；非 CARLA0.9.16/B2D/S5 work-zone；**不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线**。

---

## 5. CPU-only 校验

`experiments/ad_models/test_badas_3_edge_contract.py` 已运行通过（CPU-only 读 snapshot/论文 PDF/HTML/元数据，无代码/模型/权重/NPU/GPU/CARLA）：

```text
OK: BADAS-3-Edge paper-only/hosted-model metadata/license contract check (CPU only).
  arXiv 2612.25011v1 (2026-12-15, cs.CV/cs.CL; PDF 23 pages/32 tables/7 figures; CC BY 4.0; Empiric Earth; no venue)
  paper-only/hosted model: no code/data/project URL; GitHub search no matching repo on 2026-12-16; weights not released; snapshot 4 metadata files; no weights/data/NPU/GPU/CARLA
  method: 29.1M causal ViT-S student distilled from 1.04B BADAS-3.0; single front 128x128 8fps + speed scalar; KV cache 448+64 tokens 2.35GMACs/step + two phase-shifted streams ->8Hz; outputs collision risk, 6 candidate trajectories/6.4s + risk-aware K-way selector, ego pose, speed; teacher 221,572 streams/5.84M ticks; ~259k trunk steps
  results (paper): Table1 whole/stream Kaggle mAP@TTA .933/.901 AP .889/.868 long-tail AP .981/.975 mTTA1.18/0.88s vs teacher .949/.898/.995/1.51s; Table2 selected path 3.50/2.92/3.03/2.96m native/nuScenes/AV2/Waymo (teacher2.70/2.62/2.87/2.73); Table3 RV1126B cached80.1ms/8 outputs/s/57.0+12.9MB vs window185.4ms/5.39/no; Table26 DCA42/NCAP.143/0% false brake vs mean-six21/NCAP.046; Table28 pick42 vs mean21/random26.3; Table31 Jetson8.3/15.0/24.9ms vs teacher74.9/228.8/676.5; hour28,800ticks median80.79ms p9984.19 worst112.65/peak338MB/2.92W/0.365J output
  caveats 6k-step pilots ~2% recipe/1-3 seeds; open-loop DCA/CARLA-rendered EuroNCAP; non-reactive recorded traffic; hosted weights not released; 128px single camera not fixed-rig6V; not planner/CARLA0.9.16 closed-loop/B2D/S5; edge-world-model/ADAS efficiency watchlist; not S7/S5; 未实测
```

事实文件：`repos/ad_models/badas_3_edge/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md}`。

---

## 6. 证明了什么 / 没证明什么

### 证明

- arXiv 2612.25011v1、cs.CV/cs.CL、PDF 23 页/32 表/7 图、CC BY 4.0、作者/单位、无 venue/comments；
- 无代码/数据/项目 URL，GitHub 检索无匹配，hosted model 权重未发布，snapshot 4 元数据文件，无权重/数据；
- 方法/结果/延迟/功耗/消融/限制与无 CARLA0.9.16/B2D/fixed-rig6V/S5 边界。

### 没证明

- 权重/代码/模型托管接口可用性、NPU/Jetson 运行、Table1–32/轨迹/碰撞/DCA/Euro NCAP/延迟/功耗复现、S7/S5 迁移；未实测。

---

## 7. 参考

- <https://arxiv.org/abs/2612.25011>
- `repos/ad_models/badas_3_edge/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md}`
- `experiments/ad_models/test_badas_3_edge_contract.py`
