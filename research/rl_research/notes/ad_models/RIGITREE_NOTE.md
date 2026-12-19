# RigiTree / Pose-Free 4D Reconstruction of Dynamic Urban Scenes from a Moving Camera Rig（arXiv 2612.27727v1；ETH Zurich/University of Ulm/Microsoft Research/TUM；仅用 calibrated moving camera rig 图像重建动态城市为 explicit 4D Gaussians：rig-aware SfM 共享 body trajectory + cross-camera track association + ego-motion-compensated scene-flow moving traffic test；提出 CARLA ReplayDrive benchmark；ReplayDrive matched PSNR 21.35/Valid 25.83/Dyn 18.68 vs OmniRe 20.83/24.51/17.27；off-path 20.59/17.31；Argoverse2 held-out frames Valid 26.77 vs 25.62；pose 2.11cm/0.055° vs 单目 29.72cm；moving mask IoU 25.2→82.2；15 页/7 图/11 表，paper arXiv nonexclusive-distrib 1.0；声明 GitHub code repo 404，GitHub 搜索 0，snapshot 4 metadata files only；S7/S5 动态城市场景 4D 重建/ReplayDrive benchmark watchlist）

更新：2026-12-19  
来源：arXiv **2612.27727v1**（提交 2026-12-17；cs.CV 主类 + cs.GR；comments **15 pages, 7 figures, 11 tables, including supplementary material**；无 journal ref；HTML **11 表/7 图**（main Tables 1–5/Figures 1–4；supp Tables S1–S6/Figures S1–S3）；PDF 未下载、页数未本地核验；paper **arXiv nonexclusive-distrib 1.0**）；4 作者 Vladislav Lomtev（ETH Zurich）、Denys Nartsev（University of Ulm）、Marc Pollefeys（ETH Zurich；Microsoft Research）、Xi Wang（University of Ulm；TUM & MCML）；HTML 未打印邮箱；摘要声明 Code is available at `https://github.com/Irautak/Panoramic_rec4D`，但 2026-12-19 该 repo URL/API 返回 **HTTP 404**（不可访问/私有）；无自有项目页/数据集 URL；其他链接仅外部 COLMAP 与 DOI；2026-12-19 GitHub 精确标题/`RigiTree ReplayDrive` 搜索 **total_count 0**；snapshot **4 元数据文件**（`ABSTRACT.md`、`FACTS.json`、`SOURCE.md`、`repo_audit.json`；无 `code/`、`cpu_check_output.txt`、`commits.txt`）；无代码/权重/数据/PDF 下载。

结论先行：动态城市 4D 重建通常需要外部 poses、LiDAR 或 box 标注；已有方法忽略多相机 rig 的共享运动约束。**RigiTree** 仅用 **calibrated moving camera rig 的图像**将动态城市重建为 **explicit 4D Gaussians**（per-scene optimisation，无需新架构/训练）：① **rig-aware SfM**（COLMAP incremental/GLOMAP 将整个 rig 当单一 body：每瞬间共享一个 pose + 固定外参 + per-camera timestamp，所有相机必须一致）；② **cross-camera track association**（训练无关 tracklet stitching，将跨视角/时间的同一运动物体连为一个 track）；③ **ego-motion-compensated scene-flow test** 替代 epipolar test，能检测沿自车运动方向行驶的车辆；label-free **seeding mask** 与 **fit mask** 控制动态 densify/Gaussian。提出 **ReplayDrive**：CARLA 中跟随 360° camera 穿过城镇交通，提供精确 pose/depth/instance segmentation/actor trajectories，并可沿新 ego 路径**回放原交通**以给出训练轨迹外的 GT（5 sequences×200 frames、2 towns、199 vehicle actors；每 8 帧留 1 front-face 帧→775 train/25 test views；off-path 横向偏移至 1.2m，200 views/seq）。另测真实 **Argoverse 2** 7 相机 surround rig（NeuRAD 10 sequences）。结果（论文 HTML v1，**未实测**）：**Table 1** ReplayDrive matched Metric3D depth（PSNR/SSIM/Valid/Dyn）：OmniRe 20.83/0.781/24.51/17.27、Street Gaussians 20.84/0.781/24.53/17.21、PVG 20.54/0.751/23.83/17.84、Deformable-GS 20.77/0.772/24.15/16.21、**Ours 21.35/0.831/25.83/18.68**（对手用 GT poses/boxes 仍领先 +1.3dB valid/+0.8dB dyn）；native simulator depth：Ours **21.90/0.856/26.83/19.85** vs OmniRe 21.59/0.822/26.47/18.11。**Table 2** off-path：Ours **20.59/17.31** vs OmniRe 20.43/16.97。**Table 3** Argoverse2：held-out frames **Ours 26.77/20.68**（OmniRe 25.62/21.09）；held-out cameras 18.51/16.58（OmniRe 18.77/17.40）。**Table 4** pose（trans cm/rot deg）：full rig GLOMAP **2.11/0.055** vs 单目 DROID-SLAM 36.88/0.556、COLMAP GLOMAP 29.72/0.506；Argoverse2 rig constraint **5.19/0.156** vs independent 327.98/5.100（63×）。**Table 5** moving masks：scene-flow 将 seeding IoU 10.9→**38.7**、fit IoU 25.2→**82.2**（OneFormer 90.8 但需语义标注、分不清停放/行驶）。局限：360° 设置仅仿真（双镜头共享中心近似、拼接缝/曝光未测）；真实数据仅 Argoverse2 surround rig；optimisation-based，内存/迭代随帧数增长且整段在内存，rig n 相机约 n 倍更早触顶；长序列需滑窗拼接（未实现）；未来真实全景采集/与全景系统集成。声明代码 repo 404；无代码/权重/数据；无 CARLA/ReplayDrive/Argoverse2/GPU 运行；**未实测**。**S7/S5 相机 rig 无 pose 动态 4D 重建/ReplayDrive benchmark/off-path 新视角合成 watchlist；非策略/教师；不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线**。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **RigiTree: Pose-Free 4D Reconstruction of Dynamic Urban Scenes from a Moving Camera Rig** |
| arXiv/状态 | **2612.27727v1**（2026-12-17；cs.CV 主类+cs.GR；comments 15 pages/7 figures/11 tables incl supplementary；无 journal ref；HTML **11 表/7 图**；PDF 未下载；paper **arXiv nonexclusive-distrib 1.0**） |
| 作者/单位 | Vladislav Lomtev（ETH Zurich）、Denys Nartsev（University of Ulm）、Marc Pollefeys（ETH Zurich/Microsoft Research）、Xi Wang（University of Ulm/TUM & MCML）；HTML 未打印邮箱 |
| 项目/代码/许可 | 摘要称 Code 在 `https://github.com/Irautak/Panoramic_rec4D`，但 2026-12-19 repo URL/API **HTTP 404**；无自有项目页/数据集 URL；GitHub 精确标题搜索 0；snapshot 4 metadata files only；paper arXiv nonexclusive-distrib 1.0；外部 CARLA/ReplayDrive/Argoverse2/COLMAP/Metric3D/OmniRe/Street Gaussians/PVG/Deformable-GS/DROID-SLAM/OneFormer/NeuRAD 各自条款未下载 |
| 方法/评测 | 仅 rig 图像的 explicit 4D Gaussians；rig-aware SfM（共享 body pose/固定外参/per-camera timestamps）+ cross-camera track association + ego-motion-compensated scene-flow moving test；提出 CARLA ReplayDrive（5×200 帧/2 镇/199 actors/775 train 25 test views/off-path 1.2m）+ Argoverse2（10 sequences）；**未实测** |

---

## 2. 方法/结果（论文 HTML v1，**未实测**）

- **RigiTree**：在 monocular dynamic reconstruction（WorldTree/MoSca 谱系）上利用 rig 约束，无需外部 pose/LiDAR/boxes/labels：
  - **Rig-aware SfM**：COLMAP incremental / GLOMAP global mapper 将 rig 建模为单一 body（每瞬间一个共享 pose + 固定 extrinsics + per-camera timestamps）；跨相机匹配 + 共享 pose 防止错误 cross-camera links 拉偏；避免 naive multi-camera MoSca 退化。
  - **Cross-camera association**：训练无关 tracklet stitching，将跨相机/时间同一运动物体保持为一个 track（即使视角几乎/完全不重叠）。
  - **Scene-flow test**：ego-motion-compensated scene-flow residual 替代 epipolar test，检测沿 epipolar/自车运动方向移动的车辆；输出 label-free seeding mask（dynamic tracks densify 位置）和 fit mask（约束 dynamic Gaussians）。
- **数据/rig**：CARLA 360° cubemap（四水平面共享光心；90/95/100° FOV 消融）；Argoverse 2 七相机 surround rig（resample 到共同 pinhole，per-camera timestamps）。matched-input 所有方法用 Metric3D v2 depth；native 用 simulator depth。
- **ReplayDrive**：5 sequences×200 frames、two towns、199 vehicle actors；每 8 帧留 1 front-face 帧→775 train/25 test views/seq；off-path 横向偏移 ≤1.2m（25m 周期）、每 seq 200 views，同交通回放，仅视点变化。
- **Argoverse 2**：NeuRAD 选 10 sequences；留出 front-left/front-right 每 8 帧，及单独两侧相机（训练未见）；GT poses 用 vehicle localization。
- **Baselines**：mono（front face only）、rig base（无 association）；OmniRe（无 body model）、Street Gaussians、PVG、Deformable-GS；ReplayDrive 对手给 GT poses（有 3D boxes 者给 boxes）；RigiTree 用估计 pose（Argoverse2 重建表用外部 pose）。
- **Table 1 ReplayDrive held-out**（PSNR/SSIM/Valid/Dyn）：matched Metric3D depth：OmniRe 20.83/0.781/24.51/17.27；Street Gaussians 20.84/0.781/24.53/17.21；PVG 20.54/0.751/23.83/17.84；Deformable-GS 20.77/0.772/24.15/16.21；**Ours 21.35/0.831/25.83/18.68**。Native simulator depth：OmniRe 21.59/0.822/26.47/18.11；Street Gaussians 21.49/0.822/26.34/18.12；PVG 21.23/0.803/25.79/18.58；Deformable-GS 21.26/0.812/25.84/15.74；**Ours 21.90/0.856/26.83/19.85**。
- **Table 2 off-path**（on/off path PSNR,Dyn）：OmniRe 21.59/18.11、20.43/16.97；Street Gaussians 21.49/18.12、20.37/16.78；PVG 21.23/18.58、19.56/15.50；Deformable-GS 21.26/15.74、20.23/13.98；**Ours 21.90/19.85、20.59/17.31**。
- **Table 3 Argoverse2**（held-out frames Valid/Dyn；held-out cameras Valid/Dyn）：OmniRe 25.62/21.09、18.77/17.40；Street Gaussians 25.50/20.50、18.87/16.91；PVG 25.13/19.54、17.40/16.34；Deformable-GS 25.10/18.04、18.55/16.38；**Ours 26.77/20.68、18.51/16.58**。
- **Table 4 pose error**（trans cm/rot deg）：单目 front DROID-SLAM 36.88/0.556；COLMAP incremental 36.80/0.714；COLMAP GLOMAP 29.72/0.506；full rig incremental independent 22.05/0.504→+rig matching 7.31/0.155→+rig constraint 2.50/0.064；full rig GLOMAP independent 14.46/0.188→**full rig 2.11/0.055**；Argoverse2 independent 327.98/5.100→rig matching 395.07/5.445（不稳）→**rig constraint 5.19/0.156**（63×）。估计 poses 对 fit mask 影响 <2 点。
- **Table 5 moving masks**（seeding/fit P/R/IoU %）：rig epipolar 18.2/21.5/10.9、26.1/88.1/25.2；rig OneFormer fit 93.7/96.8/90.8（需语义标注，分不清停放/行驶）；mono 55.3/51.8/36.5、62.1/94.6/59.9；rig base fit 85.9/93.5/81.1；rig GT poses 72.4/45.4/38.7、85.9/95.9/82.2；rig estimated poses fit 85.7/93.8/81.1；scene-flow 提升 IoU 10.9→**38.7**（seed）/25.2→**82.2**（fit）。
- **Supp S1–S6**：95° GLOMAP 1.284cm/0.0328° vs 90° 2.112cm/0.0550°；depth median scaling AbsRel .077 vs .287（RMSE 4.40 vs 6.64m）；mono vs panorama off-path PSNR 20.31 vs 21.96；scale cap 1.0 PSNR 19.83→20.81/Valid 20.99→22.00/+position LR 20.85/22.19；densification mask IoU +.23 mono/+.42 rig。
- **局限**：360° 仅仿真（双镜头共享中心近似、拼接缝/曝光未测）；真实数据仅 Argoverse2 surround rig；单 360° 相机与 off-path GT 仅 ReplayDrive；optimisation memory/iterations 随帧数增长、整段 clip 在内存，rig n 相机约 n 倍更早达单目极限；长序列需滑窗拼接（未实现）；未来真实全景采集/集成全景系统；**未实测**。

---

## 3. 代码/许可/审计/边界

1. **代码可用性**：摘要称 Code 在 `https://github.com/Irautak/Panoramic_rec4D`，但 2026-12-19 repo URL/API 返回 **HTTP 404**；无自有项目页/数据集 URL；GitHub 精确标题/`RigiTree ReplayDrive` 搜索 total_count 0；snapshot 4 metadata files only。
2. **许可**：paper **arXiv nonexclusive-distrib 1.0**；声明的 code repo 404（无 LICENSE 可查）；外部 CARLA/ReplayDrive/Argoverse2/COLMAP/Metric3D/OmniRe/Street Gaussians/PVG/Deformable-GS/DROID-SLAM/OneFormer/NeuRAD 各自条款未下载。
3. **CPU-only 审计（2026-12-19）**：arXiv v1 abs/HTML（11 表/7 图；comments 15 页/7 图/11 表含补充）+ 声明 repo 404 + GitHub 搜索 0；snapshot 4 metadata files only；无代码可执行；无 CARLA/ReplayDrive/Argoverse2/COLMAP/Metric3D/GPU/CUDA 运行；无 caches；`test_rigitree_contract.py` 通过。
4. **边界**：ReplayDrive（CARLA benchmark）/Argoverse2 离线 4D 重建研究；无 CARLA 闭环/B2D/fixed-rig6V/S5/LEAD；不改 S7/S5 路线。

---

## 4. 对 S7/S5 的判断

**S7/S5：camera rig 无 pose 动态城市 4D 重建、rig-aware 共享 body SfM、cross-camera track association、ego-motion-compensated scene-flow moving traffic mask、CARLA ReplayDrive benchmark/off-path 新视角合成 watchlist；不是部署策略/教师。**
- 可借鉴：多相机 rig 的共享 body trajectory 约束（共享 pose+固定外参与 per-camera timestamps）可把 pose 误差降到 2.11cm（单目 29.72cm）；cross-camera track association 保持跨视角动态物 track；scene-flow test 检测沿自车方向运动的车辆，fit mask IoU 25.2→82.2；ReplayDrive 沿新 ego 路径回放原交通以测 off-path GT；Argoverse2 留出未见相机视角评测；moving mask/pose/depth/FOV/scale-cap 系统消融。
- 不可直接用于 S7/S5：仅离线动态场景重建/新视角合成，非 CARLA 闭环驾驶策略/规划/教师；无固定 rig 6V+5 radar/S5 施工区/LEAD；360° 设置仅仿真、真实全景未测；optimisation 内存/序列长度受限（rig n 相机 n 倍更早触顶）；paper 声明 code repo 404、无权重/数据；无本地 CARLA/GPU 复现；**未实测**。
- **does not change AlignDrive→SparseDriveV2→HiP-AD order, SafeDriveVLA fallback, or S5 LEAD/CaRL teacher route.**

---

## 5. 校验

`experiments/ad_models/test_rigitree_contract.py` 已运行通过（CPU-only；无 GPU/CUDA/权重/数据/CARLA）：
- snapshot 仅 4 个元数据文件（`ABSTRACT.md`、`FACTS.json`、`SOURCE.md`、`repo_audit.json`）；无 `code/`、`cpu_check_output.txt`、`commits.txt`、`__pycache__`、`.pyc`、`.pytest_cache`。
- 关键事实、数值、未实测、S7/S5 路线断言通过。
