# Dash3R：野外行车记录仪视觉里程计与 Dash3R-Bench 评测（Wayve/Simon Fraser University；24M 无标签 dashcam + 有位姿车队联合训练；DINOv3 潜动作世界建模；TRE 无标签代理指标；CC BY-NC-ND 4.0；project-site 无代码；VO/ego-motion watchlist）

更新：2026-12-16  
来源：arXiv **2612.18840v1**（2026-12-11；cs.CV；无 comments/journal reference；paper **CC BY-NC-ND 4.0**；PDF content-length 16,634,306B 未完整下载，HTML 部分未完整解析，页数/表图数未本地核验）；作者 Pujith Kachana、Samuel Li、Juan Jose Tarrio、Zhengqing Wang、Flavian Pegado、Jiezhi Yang、Thomas Kollar、Prajwal Chidananda、Saurabh Nair、Yasutaka Furukawa、Matthew Brown（Wayve；Simon Fraser University）；项目页 `https://dash3r-vo.github.io/`；GitHub **`dash3r-vo/dash3r-vo.github.io`** commit **`5f021a5d50482d2a9c0e4d7c0f78acb0e3dad136`**（2026-12-14；main；**无根 LICENSE**（GitHub API null）；**仅项目网站 repo**：tree 87 entries/83 blobs/185,870,878B（~177MB；repo API size 289,573KB），含 77 个媒体视频/poster + README.md 450B + index.html 14,692B + assets/results.js 7,425B/style.css/trechart.js/video.js；无模型代码/权重/benchmark 数据/eval code；项目页按钮 **Dash3R-Bench soon**；页面页脚 **CC BY-SA 4.0**（与 paper CC BY-NC-ND 4.0 不一致）；snapshot 仅 4 元数据文件，未复制视频/图片/PDF）；无本地模型/权重/benchmark/GPU/CARLA 运行（**未实测**）。  
结论先行：Dash3R 是**野外行车记录仪（in-the-wild dashcam）度量视觉里程计模型 + Dash3R-Bench 基准**（感知/ego-motion 研究，非 planner/CARLA 环境）：**Dash3R** 将 16 帧 clip 映射为度量相对位姿与 clip 尺度（scale）；在**有位姿标签的车队驾驶数据 + 24M 无标签 dashcam clips** 上联合训练；采用 **DINOv3 特征上的 latent-action world modeling**：世界模型从每个 pose token 读出小 latent action 并预测下一帧冻结 DINOv3 特征，从而无位姿标签的自监督只塑造 pose 表示；推理时只运行 encoder、aggregator、pose head 和 scale head（丢弃 world model）。**Dash3R-Bench** 面向无仪器化车队的野外 ego-motion 评测：**2,000 段 30s clips**，两个互补 split：**GT split** 1,000 段带 RTK/INS 度量真值的车队 clips；**Dashcam split** 1,000 段在线 dashcam clips，无 GT，用无标签 **Track Reprojection Error (TRE)** 代理评分；GT split 提供 GT 轨迹/标定、预计算静态点 tracks 与评测代码（摘要称已 release；项目页按钮写 Dash3R-Bench soon，未验证公开下载 URL）；GT clips 中人脸/车牌模糊。TRE：用预测相机运动三角化静态跟踪点、再投影回每帧；错误运动导致 reprojection miss，miss 越大分数越高；在 1,000 段 GT clips 上 TRE 与 GT 轨迹误差相关（**Pearson r=0.926、Spearman ρ=0.786**），GT 轨迹自身 TRE **1.441%**，但 TRE 看不到 metric scale（GT split 衡量尺度）。结果（论文/项目页/results.js，未实测）：**Dash3R-Bench GT split（1,000 车队 clips）S-ATE m / RPE° / RTE m / scale err %**：**Dash3R 0.957 / 0.224 / 0.233 / 1.708** vs LA-Pose 6.648/0.870/1.650/34.464、OpenVO 12.037/0.939/2.133/17.011、Depth Anything 3 13.211/1.135/1.969/17.442、VGGT-Ω 10.087/1.058/–、Rig3R 13.433/1.094/–、ViPE 17.059/0.526/3.191/43.811、MegaSaM 32.694/2.051/3.686/41.600（**S-ATE 比最强基线低约 6.9×**，scale 误差 **<2%**）。**NVIDIA PhysicalAI AV**：Dash3R 0.568/0.206/0.209/1.802 vs LA-Pose 5.261/0.623/1.158/44.510、OpenVO 7.288/0.494/1.043/20.606、ViPE 9.554/0.330/1.578/44.531。**KITTI zero-shot**：Dash3R 1.171/0.189/0.243/8.987 vs OpenVO 1.272/0.221/0.220/11.216、LA-Pose 3.499/0.821/2.022/103.385。**TRE %**：Dash3R-Bench dashcam split **1.146（最低）** vs 次优 ViPE 1.371、VGGT-Ω 1.449、DA3 1.597、Rig3R 2.384、LA-Pose 2.983、MegaSaM 3.564、OpenVO 3.649；GT split Dash3R 1.455、LA-Pose 1.998、GT 轨迹自身 1.441、MegaSaM 7.248；**Nexar 100 个真实 crash/near-collision dashcam clips**：Dash3R **1.379** vs VGGT 1.873、LA-Pose 3.122、OpenVO 3.024、MegaSaM 12.355。**消融（GT S-ATE m / dashcam TRE %，75k steps）**：baseline supervision 2.236/1.917 → +dashcam augmentation 2.436/1.790 → **+world modeling (Dash3R) 2.239/1.699**；Training data Fleet only 2.096/1.857、Fleet+dashcam 2.208/1.800、Fleet+synthetic 2.092/1.720、All (Dash3R) 2.239/1.699；Initialization DINOv2 5.288/2.708、DINOv3 4.436/2.276、VideoMAE 3.738/2.015、V-JEPA2.1 (Dash3R) 2.239/1.699。**审计/边界**：paper/project-site only；项目页 repo 仅网站媒体（77 videos/posters，~177MB blobs；无根 LICENSE；页脚 CC BY-SA 4.0 vs paper CC BY-NC-ND 4.0，repo API license null），无模型代码/权重/benchmark 数据/eval code；abstract 称 release Dash3R-Bench 但页面按钮写 **Dash3R-Bench soon**，无公开下载/eval code 链接可核验；PDF 16.6MB/HTML 未完整下载，页数/表图数未本地核验，未复制任何视频/媒体；无本地数据/权重/GPU/CARLA。局限：dashcam 视频无 GT ego-motion；TRE 无标签代理不可见 metric scale，仅与 GT 误差相关 r=.926/ρ=.786；GT split 是 RTK/INS 仪器化车队而非消费 dashcam 分布；24M unlabeled dashcam + Wayve 私有车队数据；依赖 DINOv3/V-JEPA2.1/VideoMAE 与 NVIDIA/KITTI/Nexar/Dash3R-Bench 数据；人脸/车牌模糊；非 planner/控制/CARLA0.9.16 闭环/B2D/fixed-rig6V/S5 work-zone/LEAD。**S7/S5 视觉里程计/ego-motion 评测 watchlist**（无标签 dashcam 自监督潜动作世界建模、TRE 代理指标与 GT 相关性、单相机/dashcam 域鲁棒性/评测集思路；非 S7 fixed-rig 可部署/S5 教师；不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线）。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **Dash3R: Learning and Evaluating In-the-wild Dashcam Odometry** |
| arXiv/状态 | **2612.18840v1**（2026-12-11；cs.CV；无 comments/journal reference；PDF 16,634,306B 未完整下载；paper **CC BY-NC-ND 4.0**；页数/表图数未本地核验） |
| 作者/单位 | Pujith Kachana、Samuel Li、Juan Jose Tarrio、Zhengqing Wang、Flavian Pegado、Jiezhi Yang、Thomas Kollar、Prajwal Chidananda、Saurabh Nair、Yasutaka Furukawa、Matthew Brown（Wayve；Simon Fraser University） |
| 项目页/仓库 | `https://dash3r-vo.github.io/`；GitHub `dash3r-vo/dash3r-vo.github.io` commit `5f021a5d50482d2a9c0e4d7c0f78acb0e3dad136`（2026-12-14；main；**无根 LICENSE**；页脚 **CC BY-SA 4.0**；tree 87 entries/83 blobs/185,870,878B，77 媒体 videos/posters；仅网站，无模型代码/权重/benchmark/eval code）；snapshot 4 元数据文件 |
| 运行/数据 | 16 帧 clip → 度量相对位姿+尺度；有位姿车队数据+24M 无标签 dashcam；冻结 DINOv3 潜动作世界模型（推理丢弃）；Dash3R-Bench 2,000×30s clips（1,000 RTK/INS GT +1,000 online dashcam，TRE）；无本地数据/权重/GPU/CARLA |

---

## 2. 方法/结果（论文/项目页/results.js，未实测）

- **方法/协议**：见上（metric VO、DINOv3 latent-action world modeling、16 帧 clip、GT/TRE 双 split、TRE 无标签代理与相关性、结果与消融）。
- **结果表**：

| 结果（论文/项目页/results.js，未实测） | 数值/内容 | 说明 |
|---|---|---|
| Dash3R-Bench GT 1,000 clips | **Dash3R 0.957/.224/.233/1.708**（S-ATE m/RPE°/RTE m/scale%）vs LA-Pose 6.648/.870/1.650/34.464、OpenVO 12.037/.939/2.133/17.011、DA3 13.211/1.135/1.969/17.442、VGGT 10.087/1.058、Rig3R 13.433/1.094、ViPE 17.059/.526/3.191/43.811、MegaSaM 32.694/2.051/3.686/41.600 | 6.9× S-ATE，<2% scale；TRE-GT 误差相关 r=.926/ρ=.786，GT 自身 TRE1.441% |
| NVIDIA/KITTI | NVIDIA AV Dash3R 0.568/.206/.209/1.802；KITTI zero-shot Dash3R1.171/.189/.243/8.987 vs OpenVO1.272/.221/.220/11.216 | 跨数据集迁移 |
| TRE % | Dashcam split Dash3R **1.146** vs ViPE1.371/VGGT1.449/DA3 1.597；GT split 1.455 vs GT1.441；Nexar 100 crash clips Dash3R **1.379** vs VGGT1.873 | 无 GT 的 dashcam 指标 |
| 消融/局限 | world modeling TRE1.699 vs baseline1.917；all data1.699 vs fleet-only1.857；init DINOv2 5.288/2.708 vs DINOv3 4.436/2.276/VideoMAE3.738/2.015/JEPA2.1 2.239/1.699；TRE 无 metric scale/GD split仪器化车队/24M+Wayve 私有数据/无公开代码权重 benchmark（Dash3R-Bench soon）；paper CC BY-NC-ND vs page CC BY-SA | 未实测 |

---

## 3. 代码级审计/许可/边界

1. **可用性/许可**：arXiv abs 链接 license `creativecommons.org/licenses/by-nc-nd/4.0/`（**CC BY-NC-ND 4.0** 非商用/禁衍生）；项目页 `https://dash3r-vo.github.io/` 页脚 **CC BY-SA 4.0**；GitHub `dash3r-vo/dash3r-vo.github.io` commit `5f021a5d50482d2a9c0e4d7c0f78acb0e3dad136`（2026-12-14）**无根 LICENSE**（GitHub API null）；**仅项目网站 repo**：tree 87 entries/83 blobs/185,870,878B（77 媒体 videos/posters + README.md 450B + index.html 14,692B + assets/results.js 7,425B/style.css/trechart.js/video.js），repo API size 289,573KB；无模型源码/权重/benchmark 数据/eval code；项目页按钮 **Dash3R-Bench soon**，abstract 称 release 但无公开下载/eval code 链接可核验；snapshot 仅 4 元数据文件（未复制任何视频/媒体/PDF）；`test_dash3r_contract.py` 通过；外部 DINOv3/V-JEPA2.1/VideoMAE/Wayve fleet/NVIDIA PhysicalAI/KITTI/Nexar/Dash3R-Bench 条款独立；PDF 16.6MB/HTML 未完整下载，页数/表图数未本地核验；无本地模型/权重/benchmark/GPU/CARLA。
2. **代码级边界**：无模型源码/训练/评测代码可 AST/执行/复现；Dash3R 模型/Odometry 结果/消融/TRE 相关性仅论文/项目页/results.js 报告；无法验证 Dash3R-Bench clips/GT tracks/eval code/隐私处理。
3. **边界**：野外 dashcam 单目视觉里程计 + benchmark（非 planner/控制/CARLA0.9.16 闭环/B2D/fixed-rig6V/S5 work-zone）；TRE 无 metric scale；GT split 为 RTK/INS 仪器化车队而非消费 dashcam；依赖私有 24M dashcam+Wayve 车队数据与 DINOv3 等骨干；非 S7/S5 部署。

---

## 4. 对 S7/S5 的判断

**S7/S5：视觉里程计/ego-motion 评测 watchlist，不是部署候选/教师。**
- 可借鉴：① 在无位姿标签的 24M 野外 dashcam clips 上通过冻结 DINOv3 特征的潜动作世界模型自监督塑造 pose token，推理时丢弃 world model；② 在 RTK/INS 仪器化车队 GT split 与无 GT 在线 dashcam split 上分别度量 metric scale/绝对轨迹与无标签 TRE 代理，显式报告 TRE 与 GT 误差相关性（r=.926/ρ=.786）及 GT 自身上限 1.441%；③ TRE 三角化-重投影机制适合作为无 GT 单相机 ego-motion/标定质量监控思路；④ 明确 TRE 看不到 metric scale、仪器化车队 vs 真实 dashcam 分布差异、隐私模糊、数据/模型未发布等 caveat。
- 不可直接用于 S7/S5：无代码/权重/benchmark（项目页 Dash3R-Bench soon；site-only repo 77 媒体视频），论文 CC BY-NC-ND 4.0 非商用/禁衍生，24M dashcam+Wayve 车队数据私有；仅单目 dashcam VO，非 6V/LiDAR/radar fixed-rig planner/CARLA0.9.16/B2D/S5 work-zone；非 S7 planner/S5 教师；**不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线**。

---

## 5. CPU-only 校验

`experiments/ad_models/test_dash3r_contract.py` 已运行通过（CPU-only 读 snapshot/论文 abs/项目页/results.js/repo 元数据，无模型/代码/视频/数据/GPU/CARLA）：

```text
OK: Dash3R paper + project-site metadata/license contract check (CPU only).
  arXiv 2612.18840v1 (2026-12-11, cs.CV; no comments/journal ref; paper CC BY-NC-ND 4.0; PDF 16.6MB/HTML not fully downloaded; Wayve/Simon Fraser University; project page)
  GitHub dash3r-vo/dash3r-vo.github.io commit 5f021a5d50482d2a9c0e4d7c0f78acb0e3dad136 (2026-12-14); project website only: 87 entries/83 blobs/185,870,878B (77 media videos/posters+README/index/JS/CSS), repo NO root LICENSE, project page footer CC BY-SA 4.0; no model code/weights/benchmark data/eval code; Dash3R-Bench soon; snapshot 4 metadata files
  method: metric visual odometry maps 16-frame clip -> metric relative poses+clip scale; jointly trained pose-labeled fleet data +24M unlabeled dashcam clips; latent-action world modeling over DINOv3 features (predict next frame DINOv3 from pose-token latent action); inference only encoder/aggregator/pose/scale heads; Dash3R-Bench 2,000 30s clips (1,000 RTK/INS fleet GT +1,000 online dashcam), label-free TRE triangulate/reproject static tracks; TRE-GT error Pearson .926/Spearman .786, GT TRE1.441%
  results (paper/project/results.js): Dash3R-Bench GT 1,000 fleet [S-ATE/RPE/RTE/scale%] Dash3R0.957/.224/.233/1.708 vs LA-Pose6.648/.870/1.650/34.464/OpenVO12.037/.939/2.133/17.011/DA3 13.211/1.135/1.969/17.442/VGGT10.087/1.058/Rig3R13.433/1.094/ViPE17.059/.526/3.191/43.811/MegaSaM32.694/2.051/3.686/41.600 (6.9x S-ATE, <2% scale); NVIDIA AV0.568/.206/.209/1.802; KITTI zero-shot1.171/.189/.243/8.987; Dashcam TRE1.146 vs ViPE1.371 next best; GT split TRE1.455 vs GT1.441; Nexar100 crashes TRE1.379 vs VGGT1.873; ablation world modeling TRE1.699 vs baseline1.917, all data1.699 vs fleet-only1.857, init DINOv2 5.288/2.708 vs DINOv3 4.436/2.276/VideoMAE3.738/2.015/JEPA2.1 2.239/1.699
  caveats TRE label-free no metric scale; GT split instrumented fleet not consumer dashcam; proprietary 24M dashcam+Wayve fleet; no public model code/weights/benchmark/eval code verified (Dash3R-Bench soon; repo site-only no LICENSE); paper CC BY-NC-ND4.0 vs page CC BY-SA4.0 mismatch; not planner/CARLA0.9.16/B2D/fixed-rig6V/S5; visual odometry/ego-motion eval watchlist; not S7/S5; 未实测
```

事实文件：`repos/ad_models/dash3r/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md}`。

---

## 6. 证明了什么 / 没证明什么

### 证明

- arXiv 2612.18840v1、cs.CV、2026-12-11、无 comments/journal、paper CC BY-NC-ND 4.0、Wayve/Simon Fraser、项目页/results.js；
- GitHub commit `5f021a5...`、repo 无根 LICENSE、site-only 87 entries/83 blobs/185.9MB（77 媒体视频/poster）、项目页 CC BY-SA 4.0、无代码/权重/benchmark/eval code、Dash3R-Bench soon；
- 方法/结果/消融/TRE 相关/局限与无 CARLA0.9.16/B2D/fixed-rig6V/S5 边界。

### 没证明

- 模型源码/权重/benchmark clips/GT tracks/eval code 可用性、24M dashcam/Wayve fleet/NVIDIA/KITTI/Nexar 数据、PDF/HTML 全量表格/图表、Dash3R/Table/图结果复现、S7/S5 迁移；未实测。

---

## 7. 参考

- <https://arxiv.org/abs/2612.18840>
- <https://dash3r-vo.github.io/>
- <https://github.com/dash3r-vo/dash3r-vo.github.io>
- `repos/ad_models/dash3r/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md}`
- `experiments/ad_models/test_dash3r_contract.py`
