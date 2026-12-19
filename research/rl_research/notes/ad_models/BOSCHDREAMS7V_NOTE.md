# BoschDreams-7V：可控环视长时域视频世界模型 + 3DGS fixer + AI-agent 失败工单闭环场景（Bosch XC World Model Team/Robert Bosch；7 相机状态解耦 3D 布局投影 + 28-block causal DiT + 4 阶段 teacher→causal student→Self-Forcing→Antiphon Forcing；600-scene 480p 1-step 10.85 FPS FVD80.19/ADE7.02m，720p 4-step 2.03 FPS FVD84.35/ADE4.90m；paper CC BY 4.0，无公开 code/weights/数据；S7/S5 生成式传感器仿真 watchlist）

更新：2026-12-17  
来源：arXiv **2611.36334v2**（v1 2026-11-26 / v2 2026-12-09；cs.CV primary + cs.AI；comments **Technical Reports Homepage**；no journal ref；HTML **15 编号表/16 图**；PDF 未下载、页数未本地核验；paper **CC BY 4.0**）；abs 标题 **BoschDreams-7V: Controllable Surround-View Video World Model for Long-Horizon Autonomous Driving**（HTML 短标题 "BoschDreams 7V: Controllable Video World Model for Long-Horizon Driving"）；5 作者 Chaokang Jiang、Yucai Bai、Wenbin He、Peng Zhou、Frank Zhang；项目页 `https://jiangchaokang.github.io/boschdreams-7v-report` 标注 affiliation **Robert Bosch (CN) XC-AS/ENG World Model Team**，BibTeX author **Bosch XC World Model Team** / institution **Robert Bosch GmbH**，HTML 标题块 **Bosch XC World Model Team** © 2026。**无公开 code/weights/数据**：论文/abs/项目页无 code/GitHub/weights/dataset 链接，项目页仅静态 technical-report/film/demo 站（mailto `Chaokang.JIANG@cn.bosch.com`），GitHub 精确标题搜索 0（2026-12-17）；专有 64,580-clip/664h 七相机语料未发布。Snapshot 4 元数据文件（`FACTS.json`、`repo_audit.json`、`ABSTRACT.md`、`SOURCE.md`），无 `code/`、无 `cpu_check_output.txt`，无权重/数据/PDF 下载。

结论先行：闭环验证需要环视多相机视频在重叠视角间保持 3D 几何一致、可稳定 rollout 数分钟、忠实响应反事实机动并达到实时传感器帧率。**BoschDreams-7V** 把**显式 3D 物理状态演化**与**神经传感器合成**解耦：10Hz kinematic bicycle + IDM 显式模拟器推进交通并把 HDMap 向量与 oriented 3D boxes 投到 7 个标定相机；28-block causal DiT（D=2048/16 heads/d_k=128）在稀疏 physical-rig 邻接图（7 无向边/14 有向边，较 dense 少 66.7% cross-camera pairs）上做 cross-view attention，权重经 adaptive layer norm 在 7 相机共享。四阶段课程：I 环视 teacher（1V DiT→7V DiT，双向 24 latents/9.3s，35 步 CFG5）→ II causal student（2-latent block-causal mask，6-latent/2.4s KV，35 步 CFG5）→ III Self-Forcing DMD/DMD2 rollout（1–4 步 CFG1）→ IV **Antiphon Forcing**（Layout-Aware Kernel Score：DINOv3/V-JEPA2/color 分支权重 4/1/0.1 + 5-class HDMap/agent probe λctrl=3.0；rank-32 writer/denoiser LoRA；decoder VJP memory backprop H=2；48-latent/18.9s + FIFO replay；anchor .30/.05；32 GPUs/pop128/AdamW peak1e-5/EMA .97；decoder-VJP 每 GPU 峰值 36.2GiB）。流式运行时：chunk L=2 latents = 8 帧/camera@10Hz（800ms tick）、6-latent 滑窗、σ_write=.13、CFG1、async LightTAE decode、原位精确 RoPE rebasing（Tmax=128）、compiled zero-sync FP8 attention。**600-scene benchmark**：480p 1-step（compile+FP8）**10.85 FPS/camera**（超过 10Hz）、7V FVD **80.19**（FW 74.93）、ADE **7.02m**、late-window FVD **119.53**（比 Stage III −68.0%）；720p 4-step **2.03 FPS**、7V FVD **84.35**、ADE **4.90m**、cross-view LoFTR Match **380.50**。Cosmos-Transfer 2.5 7V FVD 106.99/ADE 14.50 且 late-window FVD 飙至 430.91（4.03×）。3DGS flow-bridge fixer 对退化 3DGS 渲染平均 +1.26dB PSNR（最高 +2.12dB）、FID 降 29.6%（最高 38.0%）、FVD 降 34.7%（最高 45.7%）、FBD 降 17.5%（最高 25.6%）。AI agent 把 fleet failure ticket 转为反事实 7 相机闭环场景，但仅定性/无公开代码或闭环 planner DS/SR 指标。限制：语料/模型/权重/代码未发布；训练 32 GPUs/36.2GiB per GPU；720p 4-step 非实时；480p 1-step 实时依赖编译 FP8 且 Table 1 仅写 GPU/DCU（具体 GPU 型号未给，支持 T-Head PPU/Hygon DCU shims）；专有 7 相机 rig（含前/后 30° tele）不是 fixed-rig 6V（FOV≈64–89 + 5 radar），仅 RGB 视频无 LiDAR/radar 合成；600-scene 子集/跨分辨率评分；**S7/S5 环视生成式传感器仿真/反事实场景编排 watchlist**，不是可部署策略/教师。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **BoschDreams-7V: Controllable Surround-View Video World Model for Long-Horizon Autonomous Driving**（HTML 短标题 "BoschDreams 7V: Controllable Video World Model for Long-Horizon Driving"） |
| arXiv/状态 | **2611.36334v2**（v1 2026-11-26 / v2 2026-12-09；cs.CV primary + cs.AI；comments Technical Reports Homepage；no journal ref；HTML **15 编号表/16 图**；PDF 未下载；paper **CC BY 4.0**；Technical Report v1.0, November 2026） |
| 作者/单位 | Chaokang Jiang、Yucai Bai、Wenbin He、Peng Zhou、Frank Zhang；项目页 affiliation **Robert Bosch (CN) XC-AS/ENG World Model Team**；BibTeX author **Bosch XC World Model Team**，institution **Robert Bosch GmbH**；HTML 标题块 **Bosch XC World Model Team** © 2026 |
| 代码/许可 | **无公开 code/weights/data**：abs/HTML/项目页无 code/GitHub/weights/dataset 链接，项目页 `https://jiangchaokang.github.io/boschdreams-7v-report` 仅静态 technical-report/film/demo 站（arXiv/paper 链接、mailto 联系、静态 JS/媒体）；GitHub 精确标题搜索 0（2026-12-17）。Paper **CC BY 4.0**；专有同步七相机驾驶语料（64,580 clips/664h/23.9M surround frames/167.4M images）与模型未发布；外部基线（Cosmos-Transfer 2.5/Cosmos 2.5 1V/OmniDreams/Wan2.2 等）各自条款未下载。Snapshot 4 元数据文件，无 `code/`、无 `cpu_check_output.txt` |
| 方法/评测 | 状态解耦 7 相机世界模型：10Hz kinematic bicycle+IDM 3D 模拟器投影 HDMap+3D boxes 到 7 相机；causal 3D VAE 16ch 8×space/4×time；28-block causal DiT D2048/16 heads/d_k128 + 7 无向/14 有向边 rig-graph cross-view attention；四阶段课程 + Antiphon Forcing；chunk 2 latents/8 frames@10Hz；600-scene held-out benchmark frames 1–100@10Hz（统一 832×480 评分，720p native 1280×704 downsampled）；另 3DGS fixer 与 AI-agent 闭环场景 |

---

## 2. 方法/结果（论文 HTML，未实测）

- **数据**：专有同步七相机语料 **64,580 clips**（18–40s）= **664h**、**23.9M surround frames**、**167.4M camera images**；从原生 FW/FT 1920×1080 与 side/rear 1280×720 下采样到 1280×720@10Hz；每帧含 LiDAR-fused 3D tracklets、dense HDMap vectors、SLAM ego poses、VLM captions。按时间戳时序切分：最近 1,000 held-out test clips + 976 val clips；62,604 train clips = 44,242 pre-training/teacher-student I–II + 18,362 post-training III–IV。主评测为 held-out test 的固定 **600-scene** 子集，frames 1–100@10Hz，统一 832×480 评分（720p native 1280×704 下采样）。注：项目页文案另称 "19,900 captioned drives"，与论文 64,580 clips 口径不一致，按论文为准。
- **3D 布局/状态解耦**：显式 kinematic bicycle + IDM 10Hz 模拟器推进交通；HDMap vectors 与 oriented 3D boxes 投影到 7 个标定相机；Table 9 rig：**FW 120°/−0.3°、FT 30°/+0.1°、CL 120°/+49.9°、CR 120°/−49.8°、RL 70°/+129.9°、RR 70°/−129.5°、RT 30°/+180.0°**。Causal 3D VAE（Wan2.1，16ch，8×空间/4×时间）编码每相机；layout frames 经同 VAE 编码后与 noisy video latents 在 patchify 前 channel-concat（不增 token）。28-block causal DiT（width 2048/16 heads/d_k128）在 7 无向边（14 有向边）rig 图 cross-view attention（比 dense 少 66.7% cross-camera pairs）；权重经 adaptive layer norm 7 相机共享。480p 480×832→**1,560 tokens/camera**（7 相机 24-latent clip 262,080 tokens）；720p 704×1280→**3,520 tokens/camera**（591,360 tokens/clip）。
- **四阶段课程**：I Surround Teacher（1V DiT→7V DiT；双向 24 latents/9.3s；35 步 CFG5；0.14 FPS；FVD 82.12/ADE 7.56）；II Causal Student（2-latent block-causal mask；6-latent/2.4s KV；35 步 CFG5；0.16 FPS；FVD 135.61/ADE 16.41）；III Self-Forcing（rollout DMD/DMD2 on self-generated KV；1–4 步 CFG1；6-latent KV；480p 4-step compile+FP8 6.63 FPS；FVD 128.44/ADE 10.27）；IV **Antiphon Forcing**（LAK=DINOv3+V-JEPA2+color 分支权重 4/1/0.1 + 校准 5-class HDMap/agent probe λctrl=3.0；rank-32 writer/denoiser LoRA；decoder vector-Jacobian memory backprop H=2；48-latent/18.9s + FIFO replay；anchor .30/.05；AdamW peak LR1e-5/clip1.0/pop128，**32 GPUs**，decoder-VJP 每 GPU 峰值 **36.2GiB**，analytic vs finite-diff 梯度相对误差 0.26%–0.73%；EMA .97）。Stage IV LAK-only 480p 4-step FVD 80.97/ADE 5.39；完整 Antiphon 480p 4-step FVD 92.02/FW 83.59/ADE 5.17，720p 4-step FVD 84.35/FW 83.12/ADE 4.90。
- **流式运行时**：chunk L=2 latents = **8 display frames/camera@10Hz**（800ms tick）；6-latent（2.4s）sliding KV window；σ_write=.13；CFG1；async LightTAE decode；原位精确 rotary position rebasing（Tmax=128）；compiled zero-sync FP8 attention。KV cache 14.0GiB total（2.0GiB/GPU）480p / 31.6GiB（4.5GiB/GPU）720p。Table 11：480p 4-step eager 1577ms/5.07 FPS/aggregate 35.51/1.00×；FP8 attn 1467/5.45/38.17/1.07×；torch.compile 1438/5.56/38.94/1.10×；compile+FP8 **1206ms/6.63/46.43/1.31×**；2-step compile+FP8 **928ms/8.62/60.34/1.70×**；1-step compile+FP8 **737ms/10.85/75.98/2.14×**。720p 4-step eager 4500ms/1.78/12.44/1.00×；compile 4166/1.92/13.44/1.08×；FP8 3945/2.03/14.20/1.14×。480p 1-step 首 chunk 渲染延迟约 737ms + queueing；闭环 ego 控制每 800ms chunk 边界更新（1.25Hz），内部 10Hz 模拟；连续环视 rollout 文本称超过 209s 光度稳定（2,093 frames/camera，14,651 camera images）。
- **3DGS fixer 与闭环 AI-agent**：3DGS fixer 为 stochastic flow-bridge paired fixer，condition 在退化 3DGS 渲染 + GT latents（σ_src=.3，8 Euler steps；7 cameras×87 frames）。CPU-side AI agent：解析 fleet failure ticket → 检索匹配 base drives → 编辑 3D vector world 合成反事实交通分支（遮挡行人 jaywalking、激进 cut-in、多分支汇入）→ 运动学可行性检查 → 渲染 7 相机流用于 planner 重训/闭环 pass-fail 回归，零人工标注（论文仅定性/描述，无代码或 planner DS/SR 结果）。

| 结果（论文 HTML，未实测） | 数值/内容 | 说明 |
|---|---|---|
| Table 4 600-scene 主结果 | BoschDreams 7V **480p 1-step（10.85 FPS）**：Obj.q .8510 / Subj.q .4937 / V-cons .8494 / 7V FVD **80.19**（FW 74.93）/ A-cons .6820 / A-pres .6505 / **ADE 7.02m** / DTW 411.6 / FTD 65.39 / Match 307.78 / Conf 126.10；**720p 4-step（2.03 FPS）**：.9001/.5645/.8894 / FVD **84.35** / A-cons .7359 / A-pres .6887 / **ADE 4.90m** / DTW 284.8 / FTD 55.48 / Match **380.50** / Conf 183.25 | 基线：Cosmos-Transfer 2.5 7V FVD 106.99/ADE 14.50/Match 415.67/Conf 209.69；最佳 single surround view FVD 100.04（单视角 Match 不可与跨视比较）；Cosmos 2.5 1V FVD 260.97/ADE 20.13；OmniDreams-1V FVD 199.23/ADE 13.49；Wan2.2 FVD 713.69 且仅 1/600 有效 SLAM 场景（99.8% 失败）；GT measured reference Obj.q .7624/Subj.q .5402/V-cons .8851/A-cons .7794/A-pres .6669/Match 500.62/Conf 272.84 |
| Table 5 长时域稳定性（early/late 各 100 帧） | Cosmos-Transfer 2.5 FVD **106.99→430.91**（4.03× 飙升，无 causal KV）；Stage III Self-Forcing 128.44→373.58；Stage IV LAK 80.97→124.91；BoschDreams 480p 1-step **80.19→119.53**（比 Stage III late-window FVD **−68.0%**）、480p 4-step 92.02→102.17、720p 4-step **84.35→99.67**、V-cons 720p .89→.88、Match 380.50→330.71 | Wan2.2 V-cons .81→.76/FVD 713.69→726.24；Cosmos 2.5 1V 260.97→338.06；LingBot-World 389.25→463.91；OmniDreams-1V 199.23→229.42；文本称连续 surround rollout 超 209s 稳定 |
| Table 3 3DGS fixer | 7 cameras×87 frames，8 Euler steps，σ_src=.3：chunk seams PSNR 21.97→24.09（**+2.12dB**），LPIPS .4201→.2961，FID 5.13→3.18，FVD 280.3→152.1，FBD 340.6→261.5；under-fitting 21.95→23.76（+1.81）、missing background 23.28→24.35（+1.07）、foreground noise 24.78→25.46（+.68）、road noise 24.94→25.56（+.62）；**mean PSNR 23.38→24.64（+1.26dB）**，LPIPS .3466→.2748，**FID 4.37→3.08（−29.6%）**，**FVD 257.1→167.9（−34.7%）**，**FBD 317.5→262.0（−17.5%）** | 摘要：最高 +2.12dB、FID 最高 −38.0%、FVD 最高 −45.7%、FBD 最高 −25.6% |
| Table 6 消融/步数-分辨率权衡 | 480p 4-step 阶段：I teacher 0.14 FPS/FVD 82.12/ADE 7.56；II causal 0.16/135.61/16.41；III Self-Forcing 6.63/128.44/10.27；+LAK（shared LoRA 无 mem VJP）6.63/80.97/5.39；+Antiphon（LAK+Dual-LoRA+Mem VJP）6.63/92.02/5.17。推理：480p **1-step 10.85 FPS/FVD 80.19/FW 74.93/ADE 7.02**（有效 SLAM 544/600）；2-step 8.62/80.93/5.66（552/600）；4-step 6.63/92.02/5.17（571/600）；720p 4-step 2.03/84.35/4.90 | 480p 1-step FVD 最佳但 ADE/几何差于 4-step/720p；速度-几何权衡明确 |
| 局限 | 专有 64,580-clip/664h 语料与模型/权重/代码未发布；无公开 code/weights/dataset；训练 32 GPUs/pop128/36.2GiB per-GPU VJP；720p 4-step 仅 2.03 FPS 非实时；480p 1-step 10.85 FPS 依赖 compiled FP8 且 **Table 1 仅写 GPU / DCU**（具体 GPU/DCU 型号未说明；支持 T-Head PPU/Hygon DCU 兼容 shims）；专有 7 相机 rig（30° 前后 tele、120° wide、70° rear）≠ fixed-rig 6V FOV≈64–89+5 radar，仅合成 RGB 视频无 LiDAR/radar；600-scene 子集/统一 832×480/cross-resolution caveat；AI-agent 闭环仅定性无 planner DS/SR；无 CARLA0.9.16/B2D0.0.4/fixed-rig6V/S5 runtime/LEAD | 项目页/论文未给可下载 checkpoint、代码或数据 |

---

## 3. 代码/项目页审计/边界

1. **可用性/许可**：**无公开 code/weights/data**。arXiv abs v2 comments "Technical Reports Homepage: this https URL"；HTML/abs 无 code/GitHub/weights/dataset 链接；项目页 `https://jiangchaokang.github.io/boschdreams-7v-report` 为静态 technical-report/film/demo 站点，链接仅 arXiv PDF、mailto `Chaokang.JIANG@cn.bosch.com`、静态 JS/CSS/媒体，**没有 code/GitHub/weights/dataset 端点**；GitHub 精确标题搜索 0（2026-12-17）。Paper **CC BY 4.0**；语料/模型/权重专有未发布；外部基线模型/数据各自条款未下载。
2. **审核内容**：2026-12-17 CPU-only 解析 arXiv 2611.36334v2 abs/HTML 与项目页：v1 2026-11-26 / v2 2026-12-09；cs.CV+cs.AI；comments Technical Reports Homepage；no journal ref；HTML **15 编号表/16 图**；PDF 未下载；CC BY 4.0；5 作者；项目页 affiliation Robert Bosch (CN) XC-AS/ENG World Model Team、BibTeX Bosch XC World Model Team/Robert Bosch GmbH、HTML 标题块 Bosch XC World Model Team © 2026；项目页无 code/权重/数据链接、GitHub 精确标题 0；无代码执行/GPU/权重/数据/CARLA、无 PDF。
3. **边界**：BoschDreams-7V 是**生成式 7 相机视频世界模型/闭环传感器仿真器**（加 3DGS fixer 与 AI-agent 场景编排），不是 planner/动作策略，也不是 CARLA 环境；论文评估在专有七相机 driving corpus 的 held-out 600-scene 子集，统一 832×480 评分；7 相机 rig（FW/FT/CL/CR/RL/RR/RT）与 S7 fixed-rig 6V 1600×900（6 相机 + 5 radar，FOV≈64–89）不同，输出仅 RGB 视频，无 LiDAR/radar 生成；训练 32 GPUs、36.2GiB per-GPU VJP 内存，流式实时档 480p 1-step 10.85 FPS 依赖 compiled FP8 且具体 GPU/DCU 型号未写；720p 4-step 仅 2.03 FPS；AI-agent 失败工单→反事实场景管线定性描述，无公开代码/闭环 planner DS/SR 量化结果；无 CARLA0.9.16/Bench2Drive0.0.4/S5 work-zone/`active_scenarios`/LEAD 集成；非策略/教师。

---

## 4. 对 S7/S5 的判断

**S7/S5：环视生成式传感器仿真 / 反事实场景编排 watchlist，不是部署候选/教师。**
- 可借鉴：① **显式 3D 状态解耦 + HDMap/3D box 相机投影**，将几何一致性与神经渲染分离，适合 S7/S5 生成式传感器仿真/场景增广思路；② **稀疏 physical-rig 邻接图 cross-view attention**（7 无向/14 有向边，少 66.7% cross-camera pairs）与相机共享权重/adaLN，用于多相机环视一致性；③ **四阶段课程 + Antiphon Forcing**（LAK + role-decoupled LoRA + decoder VJP memory backprop）及 **原位精确 RoPE rebasing / compiled FP8 / 6-latent KV 窗**，对长时域因果视频流稳定性有方法参考；④ **3DGS flow-bridge fixer** 对退化 3DGS 渲染的修复指标可作为 S5/S7 场景渲染后处理参考；⑤ **fleet failure ticket → 检索/编辑 3D vector world → 物理检查 → 7 相机渲染** 的 AI-agent 场景编排概念，对 S5 罕见施工区/危险场景生成有启发（若未来有可用模型/数据）。
- 不可直接用于 S7/S5：**无公开 code/weights/dataset**，专有 64,580-clip/664h 语料与模型不发布；7 相机专有 rig（含 30° 前/后 tele）与 S7 fixed-rig 6V+5 radar 不同，不能 zero-shot 迁移；仅 RGB 视频无 LiDAR/radar；训练 32 GPUs/36.2GiB per-GPU，720p 4-step 2.03 FPS 非实时；480p 1-step 10.85 FPS 依赖编译 FP8 on GPU/DCU（具体型号未给）；600-scene 专有子集/跨分辨率评分；AI-agent 仅定性无闭环 planner DS/SR；无 CARLA/B2D/S5 work-zone/LEAD 集成；**不改变 S7 AlignDrive→SparseDriveV2→HiP-AD 顺序、SafeDriveVLA fallback 或 S5 LEAD/CaRL 教师路线。**

---

## 5. 校验

`experiments/ad_models/test_boschdreams7v_contract.py` 已运行通过（CPU-only 论文/HTML/项目页元数据检查，无 GPU/权重/数据/模型）：
- 快照仅 4 个元数据文件（`FACTS.json`、`repo_audit.json`、`ABSTRACT.md`、`SOURCE.md`）；无 `code/`、无 `cpu_check_output.txt`；无 `__pycache__`/`.pyc`。
- 事实文件：`repos/ad_models/boschdreams7v/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md}`。

---

## 6. 证明了什么 / 没证明什么

### 证明

- arXiv 2611.36334v2、v1 2026-11-26/v2 2026-12-09、cs.CV+cs.AI、Technical Reports Homepage comments、HTML 15 编号表/16 图、CC BY 4.0、5 作者/项目页 Robert Bosch (CN) XC-AS/ENG World Model Team/Bosch XC World Model Team；
- 项目页无 code/GitHub/weights/dataset 链接、GitHub 精确标题搜索 0、无公开 code/weights/data、snapshot 4 元数据文件；
- 方法（3D 状态解耦/7 相机 rig/28-block DiT/四阶段/Antiphon/流式/3DGS fixer/AI-agent）、Tables 2–6/9–11 关键数值、限制与保守边界；未实测。

### 没证明

- 专有 64,580-clip/664h 数据、模型/权重/代码、600-scene benchmark、Tables 2–6/9–11 复现、480p 1-step 10.85 FPS/720p 4-step 2.03 FPS 实际硬件延迟、32-GPU 训练/36.2GiB VJP 内存、3DGS fixer、AI-agent 闭环场景/1.25Hz 控制、CARLA0.9.16/B2D0.0.4/fixed-rig6V/S5/LEAD 迁移；**未实测**。
