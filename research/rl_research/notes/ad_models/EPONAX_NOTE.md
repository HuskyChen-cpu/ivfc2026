# EponaX：Horizon 真实车部署配方；Qwen3-VL-2B + 非对称 6 相机 token（512+640）+ 结构化导航 + TrajLoop；NAVSIM 92.5/91.8/48.3；上海 240km 10Hz；repo 仅项目页无 code/weights/LICENSE

更新：2026-12-15  
来源：arXiv **2611.35081v1**（2026-11-25，Technical Report 31 页/15 图/12 表；cs.CV；paper license **CC BY 4.0**；arXiv metadata 无会议/venue；project page `garlicba.github.io/EponaX`）、论文 PDF、GitHub `GarlicBa/EponaX` commit `2918617e` 项目页文件/元数据检查。只读/CPU；**无 model code/weights/checkpoint 可下载，HF API 超时未核；未跑 GPU/CARLA/模型**。  
结论先行：EponaX 是 Horizon Robotics 的**真实车部署 world-action model 技术报告**：以 **Qwen3-VL 2B** 语言 transformer 为 28 层共享 backbone（总 **3.1B**，评测/部署保留 **2.4B**，去掉辅助预测头），输入 **3 帧历史（T0~T-2）× 6 相机** + **结构化导航**；**非对称 tokenization**：前视 DINO-Tok 2048 tokens 经 2×2 shuffle 压为 **512**，5 路 calibrated surround views 经 **MVTok** 从 10,240 压到 **640** tokens（16×；semantic+detail 双分支 + 几何/射线嵌入 + RoPE cross-view attention；编码器冻结）；导航 9 tokens（1 waypoint + 4 link + 1 speed + 3 separators）；每帧序列 **N=1163**；训练期额外 RGB/depth/semantics 未来预测头（562M/109.4M/58M，Depth Anything 3 / SAM3 伪标签，采样 horizon 1–20s）只在训练监督、部署关闭；**~35K 小时**真实驾驶视频，**1024×NVIDIA H20** 预训练；规划用冻结 **WALT trajectory autoencoder** latent + **TrajDiT**（R=5 Euler steps）+ **TrajLoop**（28 个轨迹块读取 28 层 backbone 的 latest-frame hidden，随 flow step 更新 block-local condition）；NAVSIM SFT + **Flow-GRPO**（只训 TrajDiT，G=8/R=5，4×8 GPU，batch32 scenes，reward (5p+2c)/7·exp(-d_demo)）。论文结果：**NAVSIM v1 PDMS 91.9 SFT→92.5 GRPO**；**v2 navtest EPDMS 91.1→91.8**；**v2 navhard combined 48.3**（Stage1/2 分列）；单条轨迹/场景，NAVSIM 单 RTX4090 推理；zero-shot **nuScenes L2 0.85m/col 0.05%**，**Bench2Drive 仅开环 transfer L2 1.18m/col 1.33%（非闭环 DS/SR）**。真实车：上海 4 条路线×3 laps≈240km，**双 RTX5090 并行 replica 维持 10Hz**；64 次总干预（R1 18/R2 16/R3 18/R4 12），~80% 规则相关，**24/570 红绿灯 encounter 干预（4.2%）**，导航遵循 ~98%；**12 次 safety-related 干预/240km（pooled ~5/100km；但 R1 10.3/100km，R2/R3 3.4，R4 3.3）**。消融：部署策略**不用当前 ego action**（从相机历史推断运动），真实车 R1 起步成功率 13.3→91.5%、制动避让 3.4→48.0%、干预 63→8（NAVSIM v1 90.7→90.2 / navhard EPDMS 39.1→40.8）；全 28 层 vs 仅末层：NAVSIM 相近（90.3 vs 90.2 PDMS）但 R1 干预 9 vs 76、起步/制动 89.9/76.3% vs 20.4/0.0%；长 horizon 1–20s 提升合规/降干预。**仓库只是静态项目页（React/Vite，485 blobs/1.03GiB，702.5MB media），无 model code/weights/config/LICENSE；无 LICENSE/NOTICE；HF 未核**；地图/视频 asset 有 Gaode Maps + OSM ODbL 归属但 repo 无许可文件；6 相机 onboard rig 与 S7 fixed-rig 不同（front wide/narrow/side/rear/fisheye FOV/分辨率/标定嵌入），无 LiDAR/radar，无 CARLA/B2D 闭环 agent、无 work-zone/S5；只进**非对称 6V tokenization + structured nav + training-only future supervision + layer-wise TrajLoop + 10Hz onboard 配方**工程 watchlist，非 S7 可部署。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **EponaX: Recipes for Training and Deploying World-Action Models in the Real World**（PDF 抽取标题行因 logo/字体缺 EponaX，arXiv abs 标题完整） |
| arXiv/状态 | **2611.35081v1**（Submitted 2026-11-25；**Technical Report** 31 页/15 图/12 表；cs.CV）；无会议/venue；project page `https://garlicba.github.io/EponaX` |
| 许可 | paper **CC BY 4.0**；repo root **无 LICENSE（GitHub null）**；无 code/weights license；project page 打包视频/地图/遥测 asset（paper Fig S1：Gaode Maps 底图 + OpenStreetMap ODbL 路网几何） |
| 作者/单位 | Mingxiao Li*, Zhijian Shu*, Wei Yin*, Jiawei Xu*, Mingkai Jia*, Alan Liang*, Zhizhou Zhong*, Shiyao Li, Dongyue Lu, Liang Yue, Zeyuan Xu, Kaicheng Zhang, Xiao-Xiao Long, Lingdong Kong, Qian Zhang（project leader）；Horizon Robotics、南邮、LogicOrigin、南开、港科大、上海创智学院、IP Paris、NUS、南京大学、湖南大学、Anyverse |
| 代码/仓库 | repo `GarlicBa/EponaX` commit `2918617e5196b3e7f7014a229e3ea9a2b9ad6a5b`（2026-12-05 “Add a copyable BibTeX citation below benchmarks”），1,085,050KB（~1.03GiB）/19 stars/0 forks/485 blobs；**仅静态项目页**（React 19.2.6 + Vite 6.4.1；app/ 77 files ~0.7MB，public/ 400 files ~702.5MB 视频/海报/遥测/地图），**无 model/training/eval code、无 config、无 checkpoint** |
| 权重点 | 未找到任何官方权重/checkpoint；project page resources 仅 Paper + Hugging Face Papers 链接；HF API 超时**未核验/未下载**；无 weight license/hash |

---

## 2. 方法

- **Backbone**：**Qwen3-VL 2B** language transformer，**28 layers**（论文写 hidden width 2048），causal attention + native positional encoding；总参数 **3.1B**，移除辅助预测头后评测/部署保留 **2.4B**。
- **输入**：部署策略用 **3 帧历史观测 T0~T-2 × 6 相机** + **结构化导航**；**不使用当前 ego action 输入**（从连续相机观测推断自车运动，包括速度变化；消融显示 real-car 更好）；未提 LiDAR/radar；NAVSIM eval 用 4 帧@2Hz、512×1024 图像、单 RTX4090。
- **非对称视觉 tokenization**：
  - frozen **DINO-Tok** encoder；front view `Nf=2048` tokens，经 2×2 token shuffle 压至 **512** tokens；
  - **MVTok** 压缩 5 路 calibrated surround views：语义分支 strided conv + 细节分支 pixel unshuffle，view/calibration/ray embedding + RoPE cross-view global attention；输入每帧 5×2048=10,240 → **640 spatial tokens（16× reduction）**；编码器 67.7M（含 geometry embeddings），训练模型 104.4M（含 decoder/aux semantic head）；训练后 frozen；
  - 相机标定 embedding 编码 intrinsics 与 ego-relative extrinsics；onboard 6 相机 spec（Fig.7）：front 3840×2160@40fps、side 1920×1536@40fps、rear 1920×1536@30fps、fisheye 1920×1536@40fps；FOV（H×V）：front wide 120.3×65.2°、front narrow 30×17°、side 101.2×80°、rear 60.2×47°、fisheye 207×171.6°；模型输入 6 路具体映射见论文图/project page。
- **结构化导航**：waypoint（最多 64 点）→ 1 waypoint token；ordered road links（4 slots，含 start/displacement/distance/direction、primary/auxiliary maneuver、road type；每 link 8 lane slots 汇总 lane action/recommendation）→ 4 link tokens；discretized speed limit → 1 token；3 separators；共 **9 navigation tokens/frame**；导航 encoder+projector 17.0M（含 field decoder 20.7M）；用 frozen Qwen3-VL 2B + offline **Qwen3.6 35B** teacher 改写导航文本做 alignment（6 nodes×8 GPUs，选中 lane-guidance step 678,000 的 encoder/projector 并冻结）；alignment 后 frozen。
- **每帧序列**：`[9 nav, 2 learned boundary, 512 front, 640 surround]` = **N=1163 positions**；3 帧历史构成 chronological sequence。
- **训练期 world supervision**（部署关闭）：
  - 共享 backbone+TrajLoop+3 prediction heads 在 **~35K 小时**真实驾驶视频上联合预训练（**1,024 NVIDIA H20 GPUs**；视觉/导航 encoder、WALT trajectory AE、teachers frozen；速度大多 <60km/h，长尾 >90km/h）；
  - **Visual head 562.0M**：future RGB appearance，latent flow matching（frozen DINO-Tok front+surround features）；
  - **Depth head 109.4M**：frozen Depth Anything 3 pseudo-labels，confidence-weighted log-depth + spatial gradient matching（current+future front-view）；
  - **Semantic head 58.0M**：SAM3 prompt soft targets，CE+reverse KL+contrastive；
  - 采样 future horizon **Δt∈{1..20}s** + pose displacement/time embedding；当前帧监督也加入（current-frame supervision 消融：PDMS 91.0→91.3、navhard 44.0→44.5、R1 干预 13→8）。
- **规划器**：
  - frozen **WALT trajectory autoencoder** latent（NAVSIM 4 latent tokens 编码 8 poses/4s；onboard **Ntraj=10 latent tokens → P=60 poses/6s**）；
  - **TrajDiT** conditional flow matching，**R=5 Euler steps**（Gaussian noise 起点），28 个 TrajDiT block 对应 28 层 backbone；
  - **TrajLoop**：每个 block i 读取 **第 i 层 backbone 的 latest-frame hidden sequence** 初始化 condition `c_i`，在 flow step 间由 joint attention 更新 block-local condition（trajectory tokens 在 block 间传递；condition 输出留在同 block 供下一 flow step）；固定 condition baseline 不做更新；
  - 部署仅跑 visual/nav encoders + backbone + TrajLoop + frozen decoder，aux heads 关闭。
- **NAVSIM 适配**：先在 navtrain 4-frame clips 上用 native navigation 做 SFT；再对 **TrajDiT only** 做 **Flow-GRPO**：G=8 candidates、R=5 stochastic transitions（standardized WALT latent drift-corrected flow，noise scale a=0.01）、reward `q=(5p+2c)/7·exp(-d_demo)`（progress/comfort/demo L1）、advantage center/std+1e-4、`L_GRPO=L_RL+0.8 L_IL`、γ=0.6、lr 5e-5/wd 1e-2、4 nodes×8 GPUs、effective batch 32 scenes、grad clip 1.0；每场景只评估 1 条轨迹。
- **真实车部署**：**两块 NVIDIA RTX5090 上两个并行 inference replica**，经 visual tokenization/backbone/trajectory decode 持续 **10Hz** control update；使用 3 帧历史 6 相机 + structured navigation；不需要生成未来视频/深度/语义。

---

## 3. 结果（论文报告，未复现）

| 项 | 结果 |
|---|---|
| NAVSIM v1 navtest（6C，单轨迹） | SFT **91.9 PDMS**（NC99.3/DAC98.5/EP85.0/TTC97.4/C100）；Flow-GRPO **92.5 PDMS**（99.3/98.9/85.7/97.6/100） |
| NAVSIM v2 navtest（单阶段，含 human penalty） | SFT **91.1 EPDMS**（NC99.2/DAC98.4/DDC99.8/TLC99.9/EP87.4/TTC98.9/LK98.5/HC98.3/EC81.4）；Flow-GRPO **91.8 EPDMS**（99.3/98.6/99.8/99.9/88.0/99.0/98.6/98.4/83.1） |
| NAVSIM v2 navhard（两阶段 combined） | **48.3 EPDMS**；Stage1 98.4/93.6/99.6/100/84.8/98.4/97.8/97.8/72.9；Stage2 85.9/79.6/89.2/98.7/85.7/81.8/50.7/96.4/65.3（GRPO ckpt） |
| Zero-shot nuScenes val（150 scenes） | **L2 0.85 m / collision 0.05%**（1/2/3s：0.47/0.81/1.26 m；0.02/0.02/0.10%） |
| Zero-shot Bench2Drive（CARLA） | **仅开环 transfer**：L2 **1.18 m / collision 1.33%**（1/2/3s：0.57/1.13/1.83 m；1.09/1.19/1.69%）；**不是闭环 DS/SR**，无 target-domain fine-tune |
| 真实车上海 4 路线×3 laps≈240km | R1 19.47km/R2 19.35km/R3 19.63km/R4 20.33km；总干预 **64**（R1 18/R2 16/R3 18/R4 12）；~80% 规则相关（红绿灯/导航偏离等）；红绿灯 **24/570 encounters（4.2%）**；导航遵循 **~98.0%**；**safety-related 12 次/240km（~5/100km pooled）**，但路线异质：R2/R3 3.4、R4 3.3、**R1 10.3 per 100km**；摘要写平均 3–5/100km |
| 消融（NAVSIM v1 PDMS / v2 navhard EPDMS / R1 单圈） | ego action 输入：With 90.7/39.1，起动 13.3%、制动避让 3.4%、干预 63；**Without（部署）90.2/40.8，起动 91.5%、制动 48.0%、干预 8**；block-wise 28 层 vs 末层：90.3/40.3 起动89.9% 制动76.3% 干预9 vs 90.2/39.8 起动20.4% 制动0.0% 干预76；current-frame sup 无 91.0/44.0/干预13 vs 有 91.3/44.5/8；long-horizon Fixed 1s/1–10s/1–20s：导航遵循 86/94/96%、红绿灯 76.2/85.7/95.2%、干预 23/9/5；TrajDiT→+TrajLoop→+TrajAE PDMS 91.1→91.4→91.9 |
| 参数/计算/部署 | 总 3.1B / 部署 2.4B；MVTok 67.7M encoder（104.4M training）；nav 17.0M/20.7M；visual 562M/depth 109.4M/semantic 58M；预训练 1024×H20，~35K h；GRPO 4 nodes×8 GPUs；导航对齐 6 nodes×8 GPUs；NAVSIM 单 RTX4090 推理（未报 ms/VRAM）；onboard 2×RTX5090 replicas 10Hz（未报每阶段 ms/VRAM） |

---

## 4. 代码级/仓库/许可发现

1. **repo 只是静态项目页，无模型代码/权重/License**：`GarlicBa/EponaX` 485 blobs / 1.03GiB；`app/` 77 files（React 19.2.6 + Vite 6.4.1，组件/样式/导航地图/benchmark data），`public/` 400 files ~702.5MB（demo 视频/海报/遥测/地图）；无 `.py`/训练/推理脚本/config/checkpoint；GitHub license null，repo 无 LICENSE/NOTICE。README 说明离线静态页构建与 gh-pages 部署。
2. **项目页数据与论文一致（已核对）**：`app/benchmark-data.ts` 包含 v1/v2/navhard 与 transfer 表，数值与论文 Table 5/6/7/8 一致（v1 EponaX 91.9/92.5；v2 91.1/91.8；navhard 48.3；nuScenes L2 0.85/col 0.05%；Bench2Drive open-loop L2 1.18/col 1.33%）；`app/publication.ts` 15 作者/11 单位，resources 只有 Paper 与 Hugging Face paper 链接（无 code/weights 链接）；`app/demo-manifest.json` 41 条 demo（city/glare/highway/night，city_10 仅 poster 无 duration/video/data）。
3. **权重点未发布/未核**：无 checkpoint/hash/license；HF API 超时；project page 只说 Hugging Face Papers，不提供权重；论文训练依赖约 35K 小时未公开真实驾驶视频与 1024 H20，部署依赖 2×RTX5090 并行 replica；无法复现/审计推理实现、checkpoint 严格加载、标定 embedding、数据 consent/privacy。
4. **许可/第三方 asset 风险**：paper **CC BY 4.0**，但 repo 无 LICENSE/NOTICE；project page 打包大量视频/遥测/地图资产；paper Fig S1 标明地图影像来自 **Gaode Maps**、路网几何来自 **OpenStreetMap contributors under ODbL**；README 说 author/map attribution links 可点击，但 repo 未附第三方许可文本；再分发/复用视频、地图或潜在权重需作者/第三方澄清。
5. **传感器/部署契约与 S7 不同**：EponaX 是自有真实车 6 相机 rig（front wide 120.3×65.2°/3840×2160@40fps、front narrow 30×17°、side 101.2×80°、rear 60.2×47°@30fps、fisheye 207×171.6°），带 calibration embeddings（intrinsics/extrinsics），不是 S7 fixed-rig 6V（不同 FOV/分辨率/布局/标定）；**3 帧历史 T0~T-2**（非 10Hz 4 帧），**不用当前 ego action**；无 LiDAR/radar；无 CARLA/B2D 闭环 agent（Bench2Drive 只是 NAVSIM 训练模型的开环 transfer L2/collision）；无 work-zone/S5。
6. **真实车测试 caveat**：240km = 4 路线×3 laps（估计单圈 19.35–20.33km，总和约 236km，论文称 ~240km）；总 64 次干预中 ~80% 规则相关，safety-related 12 次；R1 safety-related 率 10.3/100km 明显高于 R2/R3 3.4、R4 3.3；摘要写“averaging 3–5 per 100km”与 pooled ~5/100km/R1 10.3 需区分；消融为 R1 单圈每 variant，traffic varies by lap，不能当严格配对；乘员/安全员干预定义和非配对单圈限制需注意；无 CARLA/B2D closed-loop DS/SR。

---

## 5. 对 S7/S5 的判断

**S7：工程/方法 watchlist，不是可部署候选。**

- 无 model code/weights/checkpoint；repo 仅项目页无 LICENSE；无法本地复现或做 6V 适配；
- 6 相机真实车 rig FOV/分辨率与 S7 fixed-rig 不同；3 帧历史、无 LiDAR/radar、当前 ego action 省略；10Hz 依赖 **2×RTX5090**（比 3090 更强）且未报分阶段延迟/VRAM；3.1B/2.4B 参数 + Qwen3-VL-2B 底座；35K h ×1024 H20 不可复现；
- 仅 NAVSIM 开环 + 上海真实车路线；Bench2Drive 只有开环 L2/col 1.18m/1.33%，无 CARLA 闭环 DS/SR；
- 可借鉴的工程 recipe：**前视高分辨率 512 tokens + 5 路 surround 压到 640 tokens 的非对称 6V tokenization**、**结构化导航 9 tokens（waypoints/links/lanes/speed limit）**、**训练期 RGB/depth/semantics world heads 部署全关**、**TrajLoop 让每层规划块读取对应 backbone 层并跨 flow step 更新 condition**、**真实车消融显示离线 NAVSIM 分数相近但闭环干预差异巨大（全 28 层 vs 末层 9 vs 76）**、**current ego action 输入反而伤害真实车响应**；不替代 AlignDrive/SparseDriveV2/HiP-AD。

**S5：无关系。**

- 无 work-zone/S5 评测/场景，无 CARLA 控制/教师接口；不改变 LEAD/CaRL 教师路线。

---

## 6. CPU-only 校验

`test_eponax_contract.py` 已运行通过（读 snapshot/论文/项目页数据，CPU only，无 torch/权重/GPU）：

```text
OK: EponaX paper/repo/license/contract check (CPU only).
  arXiv 2611.35081v1 Technical Report (31 pages, CC BY 4.0, no venue; Horizon Robotics + collaborators)
  Qwen3-VL-2B 28-layer backbone 3.1B total/2.4B deployed; 3 history frames x 6 cams + 9 nav tokens; front 512 + surround 640 tokens = 1163/frame
  Training 35K h video on 1024 H20 with future RGB/depth/semantics heads (off at deploy); WALT AE + TrajDiT 5 steps + TrajLoop 28 layers
  NAVSIM v1 91.9/92.5 PDMS, v2 navtest 91.1/91.8 EPDMS, navhard 48.3; nuScenes 0.85m/0.05%; Bench2Drive open-loop 1.18m/1.33% (not DS/SR)
  Onboard 2x RTX5090 10Hz ~240km Shanghai 4 routes, 64 interventions, 12 safety-related (~5/100km pooled; R1 10.3); repo static project page only, no LICENSE/code/weights; method watchlist
```

事实文件：`repos/ad_models/eponax/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md,README.md,package.json,app/benchmark-data.ts,app/publication.ts,app/demo-manifest.json}`。

---

## 7. 证明了什么 / 没证明什么

### 证明

- arXiv 2611.35081v1（2026-11-25，Technical Report 31 页/15 图/12 表，cs.CV，CC BY 4.0，无 venue），15 作者/11 单位，project page；repo `GarlicBa/EponaX` commit `2918617e` 仅静态项目页（React/Vite，485 blobs/1.03GiB，public 702.5MB media），**无 LICENSE/model code/weights**；
- 方法：Qwen3-VL-2B 28 层 backbone 3.1B total/2.4B retained；6 相机×3 帧 + 结构化导航；front 512+surround 640+nav 9+2 boundary=1163 tokens/frame；DINO-Tok + MVTok；训练期 RGB/depth/semantics heads（562M/109.4M/58M，horizon 1–20s）部署关闭；35K h/1024 H20 预训练；WALT AE + TrajDiT 5 steps + TrajLoop 28 layers；NAVSIM SFT+Flow-GRPO（4 nodes×8 GPUs、G8/R5、reward/IL）；
- 结果：NAVSIM v1 91.9/92.5 PDMS、v2 navtest 91.1/91.8 EPDMS、navhard 48.3 及分 stage 子指标；nuScenes zero-shot L2 0.85m/col 0.05%；Bench2Drive 开环 transfer L2 1.18m/col 1.33%（非闭环）；上海 4 路线×3 laps ~240km、64 干预、24/570 红绿灯、~98% 导航遵循、12 safety-related（pooled ~5/100km；R1 10.3，R2/R3 3.4，R4 3.3）；消融表 10–12；
- 项目页数据与论文一致；HF/权重未核；无 LICENSE/NOTICE、Gaode/OSM ODbL asset 归属但无许可文件；无 CARLA/B2D 闭环 agent/无 work-zone；6 相机 onboard rig 非 S7 fixed-rig；
- 未跑 GPU/CARLA、无权重。

### 没证明

- 官方 model code/weights/checkpoint 存在性/许可/可访问性；HF 页面内容；本地推理延迟/VRAM/3090 可运行性；NAVSIM/真实车/跨域数值复现；训练数据 consent/privacy；
- 对 S7 fixed-rig 6V/10Hz/B2D 闭环/work-zone 的直接可迁移性（FOV/布局/标定/历史帧/ego action 省略/无 LiDAR 不同）。

---

## 8. 参考

- <https://arxiv.org/abs/2611.35081>
- <https://garlicba.github.io/EponaX/>
- <https://github.com/GarlicBa/EponaX>（commit `2918617e`；项目页静态 repo）
- `repos/ad_models/eponax/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md,...}`
- `experiments/ad_models/test_eponax_contract.py`
