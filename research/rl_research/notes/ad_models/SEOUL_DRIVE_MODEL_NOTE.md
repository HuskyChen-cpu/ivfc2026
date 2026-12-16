# Seoul Drive Model (SDM)：把真实首尔街道变成可编程驾驶世界（KAIST AI/NAVER AI Lab/SNU AIIS；LLM 服务器/客户端 agent + 状态/街景条件 DiT + Consensus Cache；CC BY-NC-SA 4.0；repo 占位无 code/模型；programmable world-model watchlist）

更新：2026-12-16  
来源：arXiv **2612.11222v1**（2026-12-07；cs.CV；HTML 全文含 **16 表格标题/18 图标题**；paper **CC BY-NC-SA 4.0** 非商用；abs 无 venue/comments；项目页 `https://seoul-drive-model.github.io/`；PDF 31.2MB 未下载/解析，页数未本地核验）；作者 Hyunwook Choi*‡、Jungho Lee*、Hyunsung Kim、Dahun Chung、Geon Yeong Park、Seungryong Kim、Jin-Hwa Kim†、Dongyoon Han†、Sangdoo Yun†（KAIST AI；NAVER AI Lab；SNU AIIS；*共同一作，†通讯，‡在 NAVER AI Lab 实习期间完成）；GitHub **`naver-ai/seoul-drive-model`** commit **`c3960c3f899ca1abd4d56d4bce9fb680a6691cb3`**（2026-12-08，Demo video opening titles；main；**root LICENSE Apache-2.0**；**仅占位 repo**：tree 5 blobs/57.47MB = LICENSE 11,357B + README.md 3,188B + `assets/sdm_demo.mp4` 48,000,560B + `assets/sdm_preview.webp` 9,291,766B + `assets/sdm_demo_thumb.jpg` 164,017B；README 明确 **"Code and models: Coming soon. The code and models will be released in this repository."**；snapshot 仅 4 元数据文件，未下载资产/视频/权重；无 GPU/CARLA/代码模型本地运行（**未实测**）。  
结论先行：SDM 是**把真实城市（首尔）街道外观与交通行为同时 ground 的可编程驾驶世界模型**（非 planner/CARLA 环境）：**交通仿真** side 世界状态 `s_t=(G,σ_t,X_t)` 含静态车道级地图/建筑、C-ITS 信号状态、车辆/行人状态（3D box、速度、车道、文本描述）；场景可初始化自预定义 simulator scenario 或街景图（WildDet3D 检测车辆到车道 3D 位姿 + 按地点/时间交通测量初始化背景车流）；车辆遵循 IDM 跟车 + MOBIL 换道 + 信号/冲突规则；**LLM server agent（Claude Opus）** 把自然语言 what-if 请求转换为可执行 simulator 程序（只控制事件所需车辆），并基于仿真结果自反馈修正（SDM 最多 5 轮）；**client agents（Gemma-4-31B）** 仅根据局部观测（下一信号灯 + 附近车辆相对位置/速度/灯态）驾驶 ego 或事件附近车辆，产生未脚本化反应（让救护车、靠边、鸣笛等）；**video generation** side 以 **Cosmos3-Nano** DiT 初始化生成器（mixture-of-transformers，Qwen3-VL-8B 架构 understanding+generation towers 36 blocks、hidden 4096；Wan2.2 causal 3D VAE 48 latent channels、4× temporal/16× spatial 压缩，77 帧 10fps 1280×720 → 20 latent frames），条件包括像素对齐的 **abstract state video `A_q`**（OmniDreams 风格车道线/路缘/斑马线/3D boxes）和 SAM3 去动态物体、depth warp 的 **street-view video `W_q`**，以及 clean context **references `R_q`** 与可选 **history `H_q`**（Temporal RoPE/相机轨迹 action embedding；35 diffusion steps、guidance 7）；**Consensus Cache `C=({E_j},K)`**：box-guided object warping 在车辆首次可见时用 SAM3 分割、depth lift 至 3D 并按 3D box 调 scale/offset，存成 box 坐标彩色 3D 点 `E_j`，任意视角帧按 `(p_t^i)^-1 b_t^j x` splat 到 warped street video；scene frame `K`（起始街景图或上一段视频最后一帧）作为统一 RoPE 视觉锚点，使独立生成的任意车辆/任意时刻视角保持同一车辆/场景外观。训练：**29,222 段驾驶视频**（Seoul street-view 40%，nuScenes/Argoverse 2/Waymo 各 20%；77 帧 10fps 1280×720，Gemma-4-31B caption，HD map/3D box/abstract state）；20K iterations、batch 32、**16×NVIDIA H100**、lr 5e-5。评测：**nuScenes-Ref-Bench**（FID/FVD/PSNR/SSIM/LPIPS/RotErr/TransErr/LET-APL/LET-AP/LET-APH/F1/Cat.Acc./x-err/ReID-pair/ReID-vsGT）与 **Seoul-Request-Bench**（自然语言 what-if 视频的 D1 Event/D2 Causal/D3 Physical 通过率，按 L1/L2/L3 场景级别）。结果（论文/HTML，未实测）：**Table1 nuScenes-Ref-Bench** SDM **FID 19.38 / FVD 132.9 / PSNR 20.90 / SSIM .659 / LPIPS .285 / RotErr 1.39 / TransErr 3.9 / LET-APL .144 / LET-AP .232 / LET-APH .202 / F1 .683 / Cat.Acc. .853 / x-err .381 / ReID-pair .728 / ReID-vsGT .630** vs MagicDrive-V2 33.55/261.4/16.25/.565/.466/17.39/27.3、HorizonDrive 30.36/205.9/17.04/.562/.447/3.40/5.5、Seoul World Model 43.12/371.9/16.04/.555/.427、Lyra 2.0 40.57/307.0、AlayaWorld-DMD 40.95/346.0、OpenDWM 66.28/533.2、UniMLVG 47.34/291.3、OmniDreams 56.22/404.1、DreamForge-DiT 38.25/291.1。**Table2 消融** 生成器条件 full 19.38/132.9/20.90/.659/.285 vs w/o abstract state 24.25/170.6/20.02/.641/.314、w/o warp 19.62/141.8、w/o reference 24.51/168.5；Consensus Cache（不给首帧）full 23.68/174.5/18.85/.630/.327 vs w/o cache 31.10/251.2/15.88/.588/.391、w/o scene frame 31.05/243.3、w/o object warp 24.41/175.8。**Table3 Seoul-Request-Bench D1/D2/D3** SDM **.781/.762/.633** vs Cosmos3-Nano .529/.594/.383、Wan2.2-I2V-A14B .506/.489/.352、LTX-2.5 .457/.505/.293、CogVideoX1.5-5B-I2V .422/.389/.175。**Table4 消融** SDM full .781/.762/.633 vs Centralized LLM .656/.660/.509、w/o self-feedback .647/.644/.517、Rule-based .425/.473/.305。**Table5 按场景级别** L1/L2/L3 SDM D1 .909/.679/.752、D2 .846/.762/.604、D3 .890/.368/.637（Cosmos3-Nano L1 .647/.668/.631、L2 .417/.628/.123、L3 .527/.504/.395）。**Table6 cross-view object warping** mPSNR 17.00/mSSIM .502/mLPIPS .432 vs w/o object warp 16.39/.491/.452；**Table7 self-feedback 轮数** 0 .647/.644/.517 →1 .707/.700/.573→2 .738/.727/.601→3 .754/.744/.616→4 .764/.756/.631→**5 .781/.762/.633**→6 .778/.756/.629→9 .775/.748/.628（SDM 用 5 轮）。局限（F.1 Limitations）：需要城市专属车道级地图、信号数据、交通测量与附近街景图，才能同时 ground 街道与交通，并非每个城市/街道都有；部分生成视频出现没有 3D box 的车辆突然出现/消失（WildDet3D 检测漏检/假框进入训练数据）；社会影响：可生成视觉上逼真但从未发生的事件，可能被冒充实拍，应标注 simulated；Seoul 街景数据 faces/车牌已模糊。**代码/许可**：repo 仅占位（LICENSE Apache-2.0 + README + 3 个媒体资产 57.47MB），code/models **Coming soon**，无代码/权重/数据；paper **CC BY-NC-SA 4.0 非商用**；Seoul street-view dataset 来自 Seoul World Model 仅研究许可，公共首尔车道级地图/建筑/C-ITS 信号/交通测量、nuScenes/Argoverse2/Waymo/Cosmos3-Nano/Wan2.2/Gemma/Claude Opus 条款各自独立；训练 16×H100。**S7/S5 programmable world-model/challenge scenario watchlist**（LLM 可执行 what-if 程序 + client local-observation 反应 + abstract-state/street-view 条件 DiT + Consensus Cache 跨视角一致性可借鉴；非 planner/CARLA0.9.16/B2D/fixed-rig/S5 教师；不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线）。  

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **Seoul Drive Model: Turning Real-World Streets into Programmable Driving Worlds** |
| arXiv/状态 | **2612.11222v1**（2026-12-07；cs.CV；HTML 16 表格标题/18 图标题；paper **CC BY-NC-SA 4.0** 非商用；无 venue；项目页；PDF 31.2MB 未下载/解析，页数未本地核验） |
| 作者/单位 | Hyunwook Choi*‡、Jungho Lee*、Hyunsung Kim、Dahun Chung、Geon Yeong Park、Seungryong Kim、Jin-Hwa Kim†、Dongyoon Han†、Sangdoo Yun†（KAIST AI；NAVER AI Lab；SNU AIIS） |
| 仓库/许可 | `naver-ai/seoul-drive-model` commit `c3960c3...`（2026-12-08）；root Apache-2.0；**占位 repo only** 5 blobs/57.47MB（LICENSE 11,357B + README 3,188B + demo mp4 48MB + preview webp 9.3MB + thumb jpg 164KB）；README Code and models Coming soon；无代码/权重/数据；paper 非商用 |
| 依赖/数据 | Seoul lane-level maps/buildings/C-ITS signals/traffic measurements/street-view images；Cosmos3-Nano DiT + Wan2.2 VAE + SAM3 + depth + WildDet3D + OmniDreams；server agent Claude Opus、client agents Gemma-4-31B；29,222 视频（Seoul 40%+nuScenes/Argoverse2/Waymo 20% each）；16×H100；未本地运行 |

---

## 2. 方法/结果（论文/HTML，未实测）

- **方法/协议**：见上（世界状态/LLM server-client agents/IDM+MOBIL；Cosmos3-Nano DiT 条件 A_q/W_q/R_q/H_q；Wan2.2 VAE；Consensus Cache box-guided object warp + scene frame K；训练 29,222 视频 16×H100；nuScenes-Ref-Bench/Seoul-Request-Bench）。
- **结果表**：

| 结果（论文/HTML，未实测） | 数值/内容 | 说明 |
|---|---|---|
| Table1 nuScenes-Ref-Bench | **SDM 19.38/132.9/20.90/.659/.285/1.39/3.9/.144/.232/.202/.683/.853/.381/.728/.630**（FID/FVD/PSNR/SSIM/LPIPS/RotErr/TransErr/LET-APL/AP/PH/F1/CatAcc/x-err/ReID-pair/ReID-vsGT）vs MagicDrive-V2 33.55/261.4/16.25；HorizonDrive 30.36/205.9/17.04；Seoul World Model 43.12/371.9 | 视觉保真/几何/let-there-be/身份一致性 |
| Table2 消融 | w/o abstract state 24.25/170.6/20.02（vs full 19.38/132.9/20.90）；w/o warp 19.62/141.8；w/o reference 24.51/168.5；cache 无首帧 full 23.68/174.5 vs w/o cache 31.10/251.2、w/o scene frame 31.05/243.3 | abstract state/warp/reference/cache 均有贡献 |
| Table3 Seoul-Request-Bench | **SDM D1/D2/D3 .781/.762/.633** vs Cosmos3-Nano .529/.594/.383、Wan2.2 .506/.489/.352、LTX2.5 .457/.505/.293、CogVideoX1.5-5B .422/.389/.175 | 请求事件/因果/物理三维通过率 |
| Table4/5/6/7 消融/级别 | Centralized LLM .656/.660/.509；w/o self-feedback .647/.644/.517；Rule-based .425/.473/.305；L1/L2/L3 D1 .909/.679/.752、D2 .846/.762/.604、D3 .890/.368/.637；object warp mPSNR 17.00 vs16.39；feedback 0→5 .647/.644/.517→.781/.762/.633 | 5 轮 feedback 最佳；L2/L3 仍低 |
| 局限/仓库 | 依赖首尔城市级地图/信号/交通/街景；非每城可得；WildDet3D 漏/假 3D box 可致车辆突兀出现/消失；逼真合成视频滥用风险；repo 占位 code/models Coming soon，无代码/权重/数据；非 planner/CARLA0.9.16/B2D/fixed-rig/S5 | 未实测 |

---

## 3. 代码级审计/许可/边界

1. **可用性/许可**：GitHub `naver-ai/seoul-drive-model` commit `c3960c3...`（2026-12-08）root Apache-2.0；但 repo **仅占位**：5 blobs/57.47MB = LICENSE + README + demo mp4（48MB）+ preview webp（9.3MB）+ thumb jpg（164KB）；README 明确 “Code and models: Coming soon. The code and models will be released in this repository.”；无代码/权重/数据；snapshot 仅 4 元数据文件，未下载视频/资产；`test_seoul_drive_model_contract.py` 通过；paper **CC BY-NC-SA 4.0 非商用**；Seoul street-view 数据研究许可 + 首尔公共地图/信号/交通数据 + nuScenes/Argoverse2/Waymo/OmniDreams/Cosmos3-Nano/Wan2.2/Gemma/Claude 条款独立；无 GPU/CARLA 本地运行。
2. **代码级边界**：无论文代码/模型权重/仿真数据可运行；无法 AST/执行/复现 Table1–7；PDF 31.2MB 未下载；仅 HTML/项目页/GitHub API 审计。
3. **边界**：programmable real-city traffic simulation + video-generation world model，非 planner/控制/6×2/CARLA0.9.16 闭环/B2D/fixed-rig6V/S5 work-zone；依赖首尔专属数据/专有 Claude Opus 与 Gemma agent；生成视频可能被冒充实拍；未发布代码/权重；训练 16×H100。

---

## 4. 对 S7/S5 的判断

**S7/S5：programmable traffic-world-model / what-if scenario-rendering watchlist，不是部署候选/教师。**
- 可借鉴：① LLM server agent 将自然语言 what-if 转为可执行 simulator program 并 self-feedback 修正（0→5 轮 D1 .647→.781）；② client agents 仅凭局部观测产生未脚本化交通反应（救护车让行/靠边等）；③ abstract state（OmniDreams 风格）+ SAM3-masked warped street-view video + references/history 的 DiT 条件组合；④ Consensus Cache 的 box-guided object warp + scene frame K 跨视角/跨时间车辆与场景外观一致性；⑤ nuScenes-Ref-Bench/Seoul-Request-Bench 评测与城市数据依赖/检测漏框 caveat。
- 不可直接用于 S7/S5：无代码/权重/数据（repo 占位 Coming soon）；首尔专属地图/信号/街景/交通数据与 Claude/Gemma 依赖；非 planner/6×2/CARLA0.9.16/B2D/fixed-rig6V/S5 work-zone；论文非商用；16×H100 训练；**不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线**。

---

## 5. CPU-only 校验

`experiments/ad_models/test_seoul_drive_model_contract.py` 已运行通过（CPU-only 读 snapshot/论文 HTML/仓库元数据，无代码/GPU/资产/视频/CARLA）：

```text
OK: Seoul Drive Model paper + repo-placeholder metadata/license contract check (CPU only).
  arXiv 2612.11222v1 (2026-12-07, cs.CV; HTML 16 table captions/18 figure captions; paper CC BY-NC-SA 4.0; PDF 31.2MB not downloaded; KAIST AI/NAVER AI Lab/SNU AIIS; no venue; project page)
  repo naver-ai/seoul-drive-model commit c3960c3f899ca1abd4d56d4bce9fb680a6691cb3 (2026-12-08) root Apache-2.0 placeholder only: tree 5 blobs/57.47MB LICENSE+README+assets sdm_demo.mp4(48MB)+sdm_preview.webp(9.3MB)+sdm_demo_thumb.jpg; README Code and models Coming soon; snapshot 4 metadata files; no code/weights/data/video downloaded
  method: programmable real-city Seoul traffic simulation + LLM server agent Claude Opus executable what-if programs with self-feedback(5 rounds) + client agents Gemma-4-31B local-observation reactions; Cosmos3-Nano DiT generator conditioned on OmniDreams-style abstract state + SAM3-masked depth-warped street-view video + references/history; Wan2.2 VAE 77 frames 10fps 1280x720; Consensus Cache box-guided object warping + scene frame K; 29,222 videos; 20K iters batch32 16xH100
  results (paper/HTML): nuScenes-Ref-Bench SDM FID19.38/FVD132.9/PSNR20.90/SSIM.659/LPIPS.285/RotErr1.39/TransErr3.9/LET-APL.144/F1.683/CatAcc.853 vs MagicDrive-V2 33.55/261.4, HorizonDrive30.36/205.9; ablations w/o abstract state FID24.25, w/o cache31.10, w/o scene frame31.05; Seoul-Request-Bench D1/D2/D3 SDM .781/.762/.633 vs Cosmos3-Nano .529/.594/.383, Wan2.2 .506/.489/.352; centralized LLM .656/.660/.509, w/o self-feedback .647/.644/.517, rule-based .425/.473/.305; feedback0->5 .647/.644/.517->.781/.762/.633
  caveats requires Seoul lane-level maps/signals/traffic measurements/street-view data; missed WildDet3D boxes can cause abrupt vehicle appearance; realistic synthetic-video misuse risk; repo placeholder code/models coming soon; paper CC BY-NC-SA noncommercial; 16 H100; not planner/CARLA0.9.16/B2D/fixed-rig6V/S5; programmable world-model watchlist; not S7/S5; 未实测
```

事实文件：`repos/ad_models/seoul_drive_model/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md}`。

---

## 6. 证明了什么 / 没证明什么

### 证明

- arXiv 2612.11222v1、cs.CV、HTML 16 表格/18 图、paper CC BY-NC-SA 4.0、作者/单位/项目页；PDF 31.2MB 未下载；
- GitHub commit `c3960c3...` root Apache-2.0 **占位 repo**（README+LICENSE+3 媒体资产，无代码/权重/数据，Code and models Coming soon）；
- 论文/HTML Table1–7 结果、局限与无代码/模型/非 CARLA0.9.16/B2D/fixed-rig/S5 边界。

### 没证明

- code/models 发布（Coming soon）、Seoul 地图/信号/交通/街景数据与 nuScenes/AV2/Waymo 下载、生成器/agent 仿真/视频生成复现、16×H100 训练、Claude Opus/Gemma 运行、S7/S5 迁移；未实测。

---

## 7. 参考

- <https://arxiv.org/abs/2612.11222>
- <https://seoul-drive-model.github.io/>
- <https://github.com/naver-ai/seoul-drive-model>
- `repos/ad_models/seoul_drive_model/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md}`
- `experiments/ad_models/test_seoul_drive_model_contract.py`
