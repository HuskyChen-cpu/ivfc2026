# RadGB（arXiv 2612.05501v1；Technion/MIT/NVIDIA；单 SANA-Video 2B DiT 联合生成相机视频+3 BEV 雷达图（density/RCS/Doppler），ground-relative μ-law Doppler + AzRoPE + boxes/ego/text/frames 条件；TruckScenes 5,749 train/825 val clips；F1 0.341 vs 级联 0.177、Doppler MMD 0.179 vs 1.257、雷达检测 76% vs 32% real mAP、poor-visibility 77% 保持；FVD 131.8；paper arXiv nonexclusive-distrib 1.0；项目页 radgb.github.io HTTP 200；GitHub RadGB/RadGB Apache-2.0 commit 91f38bf...，28 code files/538,718B 快照，SANA 子模块缺失，HF 权重未核验/未下载；S7/S5 joint radar-RGB 生成/恶劣天气增强 watchlist）

更新：2026-12-18  
来源：arXiv **2612.05501v1**（提交 2026-12-03；cs.CV；comments **Project page: this https URL Code: this https URL**；无 journal ref；HTML **4 表/7 图**；PDF 未下载、页数未本地核验；paper **arXiv nonexclusive-distrib 1.0**）；4 作者 Merav Keidar^1*、Tzofi Klinghoffer^2*、Tomer Borreda^1、Or Litany^1,3（1 Technion、2 MIT、3 NVIDIA；* 共同一作；HTML 未打印邮箱）；项目页 **https://radgb.github.io** HTTP 200；官方 GitHub **https://github.com/RadGB/RadGB** main commit **91f38bf81c77381165d62199e84342b513ac7125**（2026-12-04T08:03:46Z；4 commits；0 releases/0 tags；Apache-2.0 LICENSE 11,358B + NOTICE 446B）；README 指向 HF **https://huggingface.co/RadGB/RadGB**（`radgb.pt`；nuScenes checkpoint 将发布；HF API 2026-12-18 超时未核验、未下载）；snapshot 根 6 文件 + `code/` **28 文件/538,718B**（20 Python/2,483 行）；无 GPU/CUDA/SANA/权重/数据运行。

结论先行：现有驾驶生成模拟器多为相机视频或从相机/LiDAR 派生雷达，在夜间/眩光/雾等相机退化场景下无法直接指定安全关键事件（如前方 50m 卡车急刹）。**RadGB** 用**单个视频扩散模型（SANA-Video 2B 480p）联合生成前左相机视频与雷达序列**：雷达每帧为 **3 张 BEV 图（density、RCS、Doppler）**，与相机共用冻结 Wan2.1 VAE；条件可任意组合 3D boxes（含类别/轨迹）、ego 轨迹、文本、首帧/完整视频（含无相机模式）。关键设计：① **ground-relative Doppler**：用传感器速度在视线上的投影补偿 ego 运动使静态结构为 0；有标注时修正整周期速度模糊；μ-law（μ=20，±60m/s）提高低速精度；② **AzRoPE**：用标定将雷达 BEV token 地面中心投影到相机列，作为共享水平 RoPE（±80°/15% 边缘裁剪），雷达行置于相机行下；③ 四流 channel-wise 拼接 + box-conditioning latent + stream one-hot，2×2 patch，跨流线性注意力、逐流卷积 FFN，flow matching（速度 `ε−x0`，每 clip 共享 σ，流间等权）+ condition dropout（camera_to_radar .15/frame0 .15/box/ego/text 各 .10）；④ 推理 Euler 50 steps、shift 8.0、CFG 6.0，VAE 解码 + density 稀疏反卷积（IRL1-FISTA）恢复雷达点/RCS/Doppler。数据：MAN TruckScenes 主集（前左相机+其 FOV 内 ≤50m 雷达；17 帧@10Hz→5 latent 帧；5,749 clips/523 scenes 训练，825 clips/75 scenes 验证；nuScenes 次集）；80k updates，有效 batch 16，README 约 74h on 8×H200（SANA Python 3.11/CUDA 12.8，H200/L40）。结果（论文 HTML v1，**未实测**）：**Table 1 联合生成（首帧给定）RadGB CD-Loc 1.378/IoU@1m 0.405/F1 0.341/hit 0.932/density sim 0.639/RCS MMD 0.091/Doppler MMD 0.179/Static 0.089/Moving 0.126/Temporal 0.129/FID 11.4/FVD 131.8** vs 最强级联 S→RG† 1.656/0.329/0.175/0.872/0.594/0.174/1.338/0.604/0.515/0.815/11.1/122.8（F1 翻倍、Doppler 7×/Temporal 6× 低）；无图像 RadGB 2.112/0.282/0.227/0.924/0.628/0.242/0.259/0.077/0.197/0.127/25.5/282.7 vs S→RG† 2.121/0.246/0.122/0.865/0.586/0.253/1.433/0.619/0.525/0.838/33.3/385.1。**Table 2 下游冻结 BEVFusion 检测（% real mAP；R/C/F/A）**：首帧 RadGB **76/71/74/68** vs S→RG† 32/67/40/43；无图像 **71/46/65/41** vs 26/31/29/21；真实视频+boxes+text camera-to-radar RadGB **75/–/80/85** vs RG† 34/–/49/54；仅完整视频 RG(4cam) 26/–/34/63、RG 14/–/24/37、RadGB 8/–/15/22。**Table 3/4**：camera-to-radar 真实视频+boxes+text RadGB F1 0.341/Doppler 0.186/Temporal 0.130 vs RG† 0.185/1.284/0.796；无 boxes 时 AzRoPE 提升 hit 0.567→0.614（poor visibility 0.542→0.610）；raw Doppler MMD 0.455 vs 0.162；no μ-law 0.331；雷达-only 预训练初始化 Doppler MMD 0.218 vs 随机 0.450（检测 64% vs 53% real）。**恶劣天气/应用**：联合生成雷达检测在 good/poor visibility 保持 77% real，而级联 36%→24%；fusion 76%→70% vs 45%→29%；camera-to-radar（视频+boxes+text）75% vs RG† 39%→27%；仅视频两者下降（10%→5% vs 18%→10%）；150 编辑 clips 加车检测 59% vs 1%、刹车车 80% vs 1%、删车 0% vs 69%、未改车 72% vs 74%；10% real+生成数据训练雷达 mAP 26.4→30.9%、fusion 28.3→31.9%；nuScenes Doppler MMD 0.658 vs 4.061 best cascade、雷达检测 72% vs 33%（除 density sim 外全改善）。局限：单相机+其 FOV 雷达（BEV 无 elevation，≤50m）；仅相机无 boxes 比 RadarGen（预训练深度/语义）找到更少物体；未来多相机/更长片段闭环/带 elevation 雷达；无 CARLA/闭环/实车；**未实测**。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **RadGB: Joint Radar-RGB Driving Video Generation, Rain or Shine** |
| arXiv/状态 | **2612.05501v1**（2026-12-03；cs.CV；无 journal ref；HTML **4 表/7 图**；paper arXiv nonexclusive-distrib 1.0；comments 指项目页/代码；PDF 未下载） |
| 作者/单位 | Merav Keidar^1*、Tzofi Klinghoffer^2*、Tomer Borreda^1、Or Litany^1,3；1 Technion、2 MIT、3 NVIDIA；* 共同一作；HTML 未打印邮箱 |
| 项目/代码/许可 | 项目页 https://radgb.github.io HTTP 200；GitHub RadGB/RadGB Apache-2.0（LICENSE 11,358B/NOTICE 446B）commit 91f38bf81c77381165d62199e84342b513ac7125；4 commits/0 releases；SANA 子模块 https://github.com/NVlabs/Sana.git commit f9178744... 在 tarball/snapshot 为空目录（无代码）；HF checkpoint https://huggingface.co/RadGB/RadGB API 超时未核验/未下载；paper arXiv nonexclusive-distrib 1.0；外部 TruckScenes/nuScenes/SANA-Video 2B/Wan2.1 VAE/RadarGen/I3D 各自条款；snapshot 6 root+code/ 28 文件/538,718B |
| 方法/评测 | SANA-Video 2B 480p（RadGB_2000M_P2_D20: depth 20/hidden 2240/20 heads/patch (1,2,2)）+ 4 latent streams（rgb/density/RCS/Doppler，60×104，冻结 Wan2.1 VAE 16ch）+ AzRoPE + ground-relative μ-law Doppler（±60m/s，μ=20）+ 条件 boxes/ego/text/frames；17 帧@10Hz；TruckScenes 5,749 train/825 val clips；80k updates/8×H200 约 74h；Euler 50 steps；无实测 |

---

## 2. 方法/结果（论文 HTML v1，**未实测**）

- **数据/条件**：MAN TruckScenes 前左相机+其 FOV 内 ≤50m 雷达；17 帧@10Hz（5 latent 帧）；5,749 训练 clips/523 scenes、825 验证 clips/75 scenes；nuScenes 次集。条件任意组合 3D boxes 时间序列（类别）、ego 轨迹、文本（场景类型/天气/时间/光照）、相机帧；标定（内参+相机/雷达位姿）；模式 joint/camera_free/camera_to_radar/radar_only；condition dropout：camera_to_radar .15、frame0 .15、box/ego/text 各 .10。
- **表示**：雷达每帧 3 BEV 图（density/RCS/Doppler）832×832 格 ±50m（前向半幅 416×832 px=52×104 latent；上下 4 latent 黑带→60×104 流）；RCS [-20,66] dBsm、Doppler ±60m/s；ground-relative Doppler（加回传感器速度视线投影，静态为 0），有标注时修正整周期模糊；μ-law μ=20 提高低速精度；相机 400×832（上下 32/48px 黑带→480×832→60×104）；四流共用冻结 Wan2.1 VAE（16ch）。
- **模型**：RadGB(SanaMSVideo) `RadGB_2000M_P2_D20`（depth 20/hidden 2240/20 heads/patch (1,2,2)）；四流 channel-wise 拼接 + box-conditioning latent（RGB 用相机视图、雷达用 BEV）+ stream one-hot；2×2 patch；线性注意力跨所有流/帧，卷积 FFN 仅流内；ego MLP+文本 cross-attention（空文本 null caption）；给定首帧/视频 cells timestep 0；flow matching `ε−x0`，每 clip 共享 σ，流间平均。**AzRoPE**：标定投影雷达 BEV token 地面中心到相机列（±80°/15% 边缘裁剪），雷达行在相机行下。
- **训练/推理**：80k updates（基线 S 10k、RG/RG† 3.75k）；有效 batch 16 clips；train.py 默认 AdamW lr 1e-4、1000 warm-up、0.3 cooldown、grad clip 0.1；README 约 74h/8×H200。推理 Euler 50 steps、shift 8.0、text CFG 6.0；README 约 50s 采样+100s 解码/点恢复 per clip（单 H200）；点恢复 density IRL1-FISTA（5 IRL1/3000 FISTA、sigma 3.25 cells、L1 weight .0018、min strength 2.0），RCS/Doppler 读图；无 elevation。
- **Table 1 联合生成（首帧给定；CD-Loc/IoU@1m/F1/hit/density/RCS/Doppler/Static/Moving/Temporal/FID/FVD）**：RadGB 1.378/0.405/0.341/0.932/0.639/0.091/0.179/0.089/0.126/0.129/11.4/131.8；S→RG 1.730/0.316/0.177/0.681/0.501/0.233/1.257/0.590/0.505/0.857/11.1/122.8；S→RG† 1.656/0.329/0.175/0.872/0.594/0.174/1.338/0.604/0.515/0.815/11.1/122.8。**无图像**：RadGB 2.112/0.282/0.227/0.924/0.628/0.242/0.259/0.077/0.197/0.127/25.5/282.7 vs S→RG 2.247/0.229/0.117/0.650/0.483/0.291/1.440/0.621/0.514/0.882/33.3/385.1、S→RG† 2.121/0.246/0.122/0.865/0.586/0.253/1.433/0.619/0.525/0.838/33.3/385.1。
- **Table 2 下游 BEVFusion（% real mAP；R/C/F/A；real=100=0.484/0.285/0.558/0.290；3 seeds）**：joint 首帧 S→RG 11/67/18/38、S→RG† 32/67/40/43、RadGB 76/71/74/68；无图像 S→RG 6/31/9/18、S→RG† 26/31/29/21、RadGB 71/46/65/41；camera-to-radar 视频+boxes+text RG† 34/–/49/54 vs RadGB 75/–/80/85；full video RG(4cam) 26/–/34/63、RG 14/–/24/37、RadGB 8/–/15/22。
- **Table 3 camera-to-radar 真实视频**：视频+boxes+text RadGB 1.384/0.405/0.341/0.932/0.636/0.088/0.186/0.089/0.126/0.130 vs RG† 1.575/0.346/0.185/0.884/0.595/0.164/1.284/0.603/0.519/0.796；full video RG(4cam) 1.482/0.370/0.234/0.761/0.552/0.140/0.956/0.537/0.542/0.565、RG 1.618/0.336/0.192/0.724/0.520/0.217/1.183/0.588/0.515/0.831、RadGB 1.557/0.351/0.303/0.604/0.474/0.090/0.205/0.041/0.276/0.115。
- **Table 4 消融（60k；CD-Loc/F1/hit/Doppler MMD）**：joint RadGB 1.420/0.333/0.928/0.162；w/o AzRoPE 1.421/0.332/0.935/0.155；raw Doppler 1.429/0.307/0.934/0.455；w/o μ-law 1.393/0.337/0.934/0.331；Ours as cascade 1.456*/0.326*/0.926/0.164；camera-to-radar Ours 1.586/0.301/0.614/0.184；w/o AzRoPE 1.606/0.298/0.567*/0.181；raw Doppler 1.600/0.268/0.610/0.485；w/o μ-law 1.562/0.302/0.619/0.362；radar-only pretrained 2.017/0.225/0.918/0.218 vs random 2.004/0.179/0.918/0.450。
- **poor-visibility/应用**：joint 雷达检测 77% real（good/poor 保持）vs cascade 36%→24%；fusion 76%→70% vs 45%→29%；camera-to-radar（视频+boxes+text）75% vs RG† 39%→27%；仅视频两者下降（10%→5% vs 18%→10%）。150 编辑 clips：加车 59% vs 1%、刹车车 80% vs 1%、删车 0% vs 69% before、未改车 72% vs 74%。10% real+生成数据：radar 26.4→30.9%、camera 7.0→8.6%、fusion 28.3→31.9%。nuScenes：Doppler MMD 0.658 vs 4.061；雷达检测 72% vs 33% real；除 density similarity 外全改善（supp）。
- **局限**：单相机+其 FOV 雷达、BEV 无 elevation、≤50m；仅相机无 boxes 比 RadarGen 少物体；未来多相机/更长片段闭环/带 elevation 雷达；无 CARLA/闭环/实车；**未实测**。

---

## 3. 代码/许可/审计/边界

1. **代码可用性**：项目页 radgb.github.io HTTP 200；官方 GitHub RadGB/RadGB main commit 91f38bf81c77381165d62199e84342b513ac7125（2026-12-04T08:03:46Z；4 commits；0 releases/0 tags；created 2026-12-01T10:27:14Z；pushed 2026-12-04T08:04:35Z；API 432KB；4 stars/0 forks）；snapshot `code/` 28 files/538,718B（20 Python/2,483 行；2 PNG 385,062B；LICENSE 11,358B/NOTICE 446B/README 7,671B/requirements 500B/.gitignore/.gitmodules）；`third_party/Sana` 子模块（NVlabs/Sana commit f9178744c096dcf2a2ea773da183e341bcbeb044）为空目录（无代码）；无 weights/data；HF checkpoint https://huggingface.co/RadGB/RadGB API 超时、未核验、未下载；nuScenes checkpoint 将发布。
2. **许可**：repo Apache-2.0（Copyright 2026 the RadGB authors；NOTICE）；SANA-Video submodule Apache-2.0；paper arXiv nonexclusive-distrib 1.0；外部 RadarGen/TruckScenes/nuScenes/SANA-Video 2B/Wan2.1 VAE/pytorch-fid/I3D/HF checkpoint 各自条款，未下载。
3. **CPU-only 审计（2026-12-18）**：20/20 Python AST 通过（本地 Python 3.14.6 parser；目标 3.11）；12 pinned requirements；本地缺 torch/diffusers/safetensors/pyrallis/pytorch-fid/truckscenes/nuscenes/pyquaternion/pypcd4；torch stub 纯 numpy smoke 通过（μ-law 往返 max_abs_err 3.553e-15；BEV 角点；刚体 invert/transform；in_frustum 近/后/外）；无 torch/SANA/GPU/TruckScenes/nuScenes/权重/数据运行；无 caches；`test_radgb_contract.py` 通过。
4. **边界**：1 前左相机+雷达 BEV 生成（17 帧/10Hz/≤50m/无 elevation），非 CARLA/规划/策略、非 S7 fixed-rig 6V+5radar/LiDAR/S5/LEAD；不改 S7/S5 路线。

---

## 4. 对 S7/S5 的判断

**S7/S5：joint camera-radar 视频生成、ground-relative Doppler/AzRoPE、恶劣天气/雷达增强与场景编辑 watchlist；不是部署策略/教师。**
- 可借鉴：单 DiT 联合去噪多传感器 latent、共享 VAE 与 token 级注意力；AzRoPE 用标定把雷达 BEV token 与相机列对齐；ground-relative Doppler+μ-law 处理 ego 运动与低速精度；无限定条件组合（boxes/ego/text/frames）+ condition dropout 支持场景编辑；poor-visibility 分桶评测、冻结检测器 % real mAP 与生成数据训练增益；generated data 增广限制真实数据。
- 不可直接用于 S7/S5：单相机+雷达 BEV（无 elevation，≤50m，17 帧 10Hz），非固定 5 radar/6V/LiDAR 配置；依赖 SANA-Video 2B/Wan2.1 VAE/SANA 子模块/Python 3.11/CUDA 12.8/H200；checkpoint 未下载且 HF 未核验、无数据；无 CARLA/闭环/S5/LEAD；无本地复现；**未实测**。
- **does not change AlignDrive→SparseDriveV2→HiP-AD order, SafeDriveVLA fallback, or S5 LEAD/CaRL teacher route.**

---

## 5. 校验

`experiments/ad_models/test_radgb_contract.py` 已运行通过（CPU-only；无 GPU/CUDA/SANA/权重/数据）：
- snapshot 根 6 文件（`ABSTRACT.md`、`FACTS.json`、`SOURCE.md`、`repo_audit.json`、`commits.txt`、`cpu_check_output.txt`）+ `code/` 28 文件/538,718B；无 caches。
- `cpu_check_output.txt` 与实跑 stdout 一致；关键事实/数值/未实测/S7-S5 路线断言通过。
