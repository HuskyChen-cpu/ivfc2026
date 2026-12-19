# RoadSplat：用 Meshgrid Gaussian 做前馈道路表面重建（重庆大学/重庆长安汽车；VGGT 特征+轨迹引导参考网格+高度自适应柱采样/时序融合+BEV 语义，无逐场景优化；nuScenes 10 场景 518×280 PSNR 22.25/mIoU 0.56、9.36s/20s 序列；paper arXiv nonexclusive-distrib 1.0，项目页静态模板无 code/weights，GitHub 搜索 0；S7/S5 道路表面/3DGS 仿真资产 watchlist）

更新：2026-12-17  
来源：arXiv **2612.10383v1**（2026-12-07；cs.CV；comments **8 pages, 6 figures, 2 tables**；no journal ref；HTML **2 表/6 图**；PDF 未下载、页数未本地核验；paper **arXiv nonexclusive-distrib 1.0**）；作者 Dahang Huang（1,2）、Kangwei Liu（2,† project leader）、Bo Zheng（2）、Jianbin Chen（2）、Shaohua Qian（2）、Wang Chengliang（1,* corresponding author）、Fan Ren（2）、Yifeng Pan（2）、Ji Tao（2）；1 Chongqing University、2 Chongqing Chang'an Technology Co., Ltd.；项目页 `https://zackh2002.github.io/RoadSplat_HomePage/`（静态 academic-project-page 模板，含占位符 `YOUR_DOMAIN`/`CONFERENCE_OR_JOURNAL_NAME`/`YOUR_GITHUB_USERNAME`，无 code/GitHub/weights/dataset 链接；GitHub API repository search `RoadSplat` total_count 0，2026-12-17）。Snapshot 4 元数据文件（`FACTS.json`、`repo_audit.json`、`ABSTRACT.md`、`SOURCE.md`），无 `code/`、无 `cpu_check_output.txt`。

结论先行：精确 3D 道路重建对自动驾驶很重要；3DGS 渲染保真但需要耗时的逐场景优化；feed-forward 3DGS 预测无约束 primitives，在缺乏纹理的沥青路面上出现严重几何碎片。**RoadSplat** 提出优化无关的 feed-forward 3DGS 道路表面重建框架：① VGGT 风格 backbone（DINO 预训练 ViT + alternating attention + DPT head）联合提取透视图（PV）feature 与 depth prior；② dynamic BEV alignment 把多视角 feature 映射到统一结构化 BEV 空间；③ **trajectory-guided reference meshgrid** 将 Gaussian primitives 锚定到轨迹引导参考网格并施加固定地面高度先验（0.05 m BEV grid），缓解无纹理沥青碎片；④ **height-adaptive coarse-to-fine pillar sampling**（默认 11 点、±0.4 m）+ temporal fusion 解决高程歧义；⑤ parallel MLP heads 解码 surfel-like Gaussian 物理属性（scale/rotation/opacity/color）与 semantic representation；⑥ differentiable rendering 多任务监督（RGB/depth/Mask2Former SwinL 2D 语义伪标签），单次前向输出连续道路 RGB 与 BEV 语义。nuScenes 850 场景（20s@2Hz）、700 train/150 val，标准分辨率 518×280，在 10 个 diverse validation scenes 上量化：**RoadSplat feed-forward 2Hz 9.36 s/sequence（≈0.23 s/frame，≈4.3 FPS）、PSNR 22.25 dB、mIoU 0.56**；RoGS optimization 2Hz 2 epochs 8.61 s/PSNR 17.61/mIoU 0.56（略快但 PSNR 崩塌），RoGS 12Hz 2 epochs 22.61 s/PSNR 21.78/mIoU 0.55（比 RoadSplat 慢 >2.4× 且 PSNR 更低）。Table II 消融：w/o depth 21.87/0.55、w/o temporal fusion 19.19/0.51、w/o pillar sampling 22.00/0.55、full 22.25/0.56；pillar 1pt ±0.4 21.29/0.55、11pts ±0.2 22.00/0.55、21pts ±0.2 21.96/0.55、full 11pts ±0.4 22.25/0.56。限制/未来：无公开 code/weights/data；项目页静态模板占位符；仅 nuScenes 10 个验证场景的量化子集、518×280/2Hz；无原生 surround-view（multi-camera）360° BEV 支持（未来工作）；无 radar/sparse LiDAR 融合或 adverse-weather 鲁棒性（未来工作）；无 noisy odometry 的 joint pose-geometry 优化（未来工作）；Mask2Former 伪标签噪声上限（mIoU≈0.56 饱和）；无 CARLA0.9.16/B2D0.0.4/fixed-rig6V/S5 runtime/LEAD。**S7/S5 道路表面重建/meshgrid Gaussian/BEV 语义仿真资产 watchlist**，不是部署策略/教师。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **RoadSplat: Feed-forward Road Surface Reconstruction with Meshgrid Gaussian** |
| arXiv/状态 | **2612.10383v1**（2026-12-07；cs.CV；comments 8 pages, 6 figures, 2 tables；no journal ref；HTML 2 表/6 图；PDF 未下载；paper **arXiv nonexclusive-distrib 1.0**） |
| 作者/单位 | Dahang Huang（1,2）、Kangwei Liu（2,† project leader）、Bo Zheng（2）、Jianbin Chen（2）、Shaohua Qian（2）、Wang Chengliang（1,* corresponding author）、Fan Ren（2）、Yifeng Pan（2）、Ji Tao（2）；Chongqing University / Chongqing Chang'an Technology Co., Ltd. |
| 代码/许可 | **无公开 code/weights/checkpoints/data**：arXiv abs 只给项目页；项目页 `https://zackh2002.github.io/RoadSplat_HomePage/` 是静态 academic-project-page 模板，含占位符 `YOUR_DOMAIN`/`CONFERENCE_OR_JOURNAL_NAME`/`YOUR_GITHUB_USERNAME`，无 code/GitHub/权重/数据链接（仅 arXiv 链接/模板 credit/CDN/fonts）；GitHub API repository search `RoadSplat` total_count 0（2026-12-17）；paper arXiv nonexclusive-distrib 1.0；页面模板 JSON-LD/footer 的 CC 许可只覆盖模板网站，不等于 paper/code/data 许可。Snapshot 4 元数据文件，无 `code/`、无 `cpu_check_output.txt`；nuScenes/VGGT/Mask2Former/RoGS/AnySplat 外部资产未下载 |
| 方法/评测 | feed-forward 3DGS 道路表面重建：VGGT backbone（DINO ViT+alternating attention+DPT）→ PV features+depth prior；dynamic BEV alignment；trajectory-guided reference meshgrid+ground-height prior（0.05m BEV grid）；height-adaptive pillar sampling（默认 11 点 ±0.4m）+ temporal fusion；parallel MLP surfel-like Gaussian 属性+语义；differentiable rendering 多任务监督；Mask2Former SwinL 语义伪标签；nuScenes 850 场景/700 train/150 val，518×280，10 个验证场景量化；Tables I–II |

---

## 2. 方法/结果（论文 HTML，未实测）

- **背景/问题**：道路表面缺乏纹理，SfM/MVS 依赖光度一致性失败；NeRF 慢；3DGS 保真但逐场景优化耗时；feed-forward 3DGS 预测无约束 primitives，在广阔路面坍缩为碎片点云。RoadSplat 将 Gaussian 参数锚定到几何先验参考平面/网格，分离平坦道路几何与复杂外观。
- **架构**：① **Joint Feature and Depth Extraction**：统一 VGGT backbone 编码多视角图像（DINO-pretrained ViT + alternating attention 捕获长程多视角依赖），DPT head 解码 dense PV feature maps 与 depth prior；② **Dynamic BEV Alignment**：把 PV features 按动态对齐提升到统一 BEV 空间；③ **Meshgrid Gaussians + Height-Adaptive Coarse-to-Fine Alignment**：沿相机轨迹初始化均匀空间网格并受固定地面高度先验约束（0.05 m BEV grid）；height-adaptive pillar sampling 沿每个 grid vertex 垂直轴聚合多视角特征（默认 11 点 ±0.4 m）并 temporal fusion，解决 elevation ambiguity/路缘等细粒度高度变化；④ **Gaussian & Semantic Multi-Head Prediction**：并行 MLP heads 从结构对齐 feature 解码 thin-layer/surfel-like 3D Gaussian 物理属性（scale/rotation/opacity/color）和语义表示；⑤ **Differentiable Rendering & Multi-Task Supervision**：end-to-end 多任务监督（RGB/depth/semantic）。
- **数据/评测协议**：nuScenes 850 城市场景（20s 片段@2Hz 标注）；标准 **700 train/150 val**；原始数据无 dense pixel-wise road semantic labels，用 **Mask2Former + SwinL** 生成语义伪标签作为语义渲染监督。标准分辨率 **518×280**；定量评估在 **10 个 diverse nuScenes validation scenes** 的标准化子集上。基线与排除：RoGS optimization（2 Hz 2 epochs；12 Hz 2 epochs；text 提 extended convergence 2 Hz 12 epochs，但 HTML Table I 仅 3 行，未含该行）；AnySplat feed-forward 仅定性（无显式道路语义/无物理约束，排除定量表）；BEV-GS 等单帧模型缺跨帧时序建模、轨迹漂移，排除。指标：新视角渲染 PSNR、语义 mIoU（因 LiDAR 稀疏/噪声/掠射角，Chamfer 等点云指标对薄路面不可靠，多视角 PSNR + mIoU 作为几何-语义代理）；定性评估 BEV 连续性与精度。

| 结果（论文 HTML，未实测） | 数值/内容 | 说明 |
|---|---|---|
| Table I 主结果（10 nuScenes val scenes） | RoGS Optimization 2 Hz 2 epochs：**8.61 s，PSNR 17.61，mIoU 0.56**；RoGS Optimization 12 Hz 2 epochs：**22.61 s，PSNR 21.78，mIoU 0.55**；RoadSplat Feed-forward 2 Hz：**9.36 s，PSNR 22.25，mIoU 0.56** | text：9.36 s per 20s（40 frames@2Hz）序列≈0.23 s/frame、≈4.3 FPS；+4.64 dB vs 2Hz RoGS，+0.47 dB vs 12Hz RoGS；2Hz 2ep RoGS 8.61s 略快于 RoadSplat 9.36s 但 PSNR 17.61 崩塌；12Hz RoGS 22.61s 比 RoadSplat 慢 >2.4× 且 mIoU 0.55 更低；论文称比 fully converged fitting 快 orders of magnitude（HTML Table I 未列 extended 2Hz 12ep 行） |
| Table IIa 消融 | w/o Depth Supervision：PSNR **21.87**，mIoU **0.55**；w/o Temporal Fusion：**19.19 / 0.51**；w/o Pillar Sampling：**22.00 / 0.55**；Full RoadSplat：**22.25 / 0.56** | depth supervision、temporal fusion、pillar sampling 均重要；temporal fusion 去掉掉 3.06 dB |
| Table IIb Pillar 配置 | 1 pt, ±0.4 m：**21.29 / 0.55**；11 pts, ±0.2 m：**22.00 / 0.55**；21 pts, ±0.2 m：**21.96 / 0.55**；Full Model 11 pts, ±0.4 m：**22.25 / 0.56** | 1pt 退化为近平面；限制搜索范围 ±0.2m 损失路缘等细高程；>11 pts 饱和；默认 11 pts ±0.4m 平衡 |
| 定性/基线 | RoGS 稀疏 2Hz 有 visible floaters/sinkholes；AnySplat 远处/离轨迹区域 floaters、模糊语义边界、patchy geometry；RoadSplat 保留 crisp road details、连续 curbs/dashed lane lines，RGB+语义更好 | mIoU≈0.56 饱和源于 Mask2Former 伪标签噪声上限（非 BEV 分辨率限制，0.05m grid）；RoadSplat 单前向匹配该监督上限 |
| 局限/未来 | 无公开 code/weights/data；项目页静态模板占位符；仅 nuScenes 700/150 场景与 10-scene 量化子集、518×280/2Hz；仅道路表面 feed-forward 3DGS（无 planner/control/world model）；无原生 surround-view multi-camera 360° BEV（未来工作）；无 radar/sparse LiDAR 融合或 adverse weather 鲁棒性（未来工作）；无 noisy odometry joint pose-geometry 优化（未来工作）；Mask2Former 伪标签噪声上限；无 CARLA0.9.16/Bench2Drive0.0.4/fixed-rig6V/S5 runtime/LEAD | 未实测 |

---

## 3. 代码/项目页审计/边界

1. **可用性/许可**：**无公开 code/weights/data**。arXiv abs 仅评论 "8 pages, 6 figures, 2 tables" 和 project page 链接；项目页为静态 academic-project-page 模板（来自 Nerfies 模板，页脚网站 CC BY-SA 4.0，JSON-LD 仍写占位符 `CONFERENCE_OR_JOURNAL_NAME`/`YOUR_DOMAIN`/`YOUR_GITHUB_USERNAME`，模板许可不等同于论文/代码/数据许可）；页面无 code/GitHub/权重/数据集链接；GitHub API repository search `RoadSplat` total_count 0（2026-12-17）；paper license arXiv nonexclusive-distrib 1.0。外部 nuScenes、VGGT、Mask2Former、RoGS、AnySplat 各自条款未下载。
2. **审核内容**：2026-12-17 CPU-only 解析 arXiv 2612.10383v1 abs/HTML 与项目页：2026-12-07；cs.CV；comments 8 pages/6 figures/2 tables；no journal ref；HTML 2 表/6 图；PDF 未下载；paper arXiv nonexclusive-distrib 1.0；9 作者/2 单位；项目页静态模板占位符/无 code 链接；GitHub API 搜索 0；Tables I–II、方法/定性/未来工作；无代码执行/GPU/权重/数据/CARLA、无 PDF；snapshot 4 元数据文件。
3. **边界**：RoadSplat 是**前馈道路表面 3DGS/BEV 语义重建方法**，不是 planner/策略/世界模型/CARLA 环境；评测仅 nuScenes 10 个验证场景、518×280/2Hz、单前向道路表面重建；无原生 surround-view multi-camera 360° BEV 支持，无 radar/sparse LiDAR 融合/恶劣天气鲁棒性，无 noisy odometry 联合位姿-几何优化；无代码/权重/数据；无 fixed-rig 6V/LiDAR/radar/S5 work-zone/LEAD 集成；非策略/教师。

---

## 4. 对 S7/S5 的判断

**S7/S5：道路表面重建 / Meshgrid Gaussian / BEV 语义仿真资产 watchlist，不是部署候选/教师。**
- 可借鉴：① **trajectory-guided reference meshgrid + ground-height prior** 解决无纹理沥青上的 3DGS 几何碎片，可用于 S5/S7 路面/施工区几何重建的 primitives 参数化；② **height-adaptive pillar sampling + temporal fusion** 在 BEV 中恢复路缘/高程等细结构；③ **VGGT 特征+depth prior 与 BEV 语义并行解码**，单次前向无需逐场景优化/无需 SfM；④ **Mask2Former 伪标签噪声上限提醒**：mIoU≈0.56 饱和，做 S7/S5 道路语义评测时需审计伪标签质量；⑤ 可作为 S7/S5 仿真场景/路面资产重建与评估的方法参考（若未来 code/weights 发布）。
- 不可直接用于 S7/S5：无公开 code/weights/data；项目页静态模板占位符且无 code 链接；仅 nuScenes 10-scene 量化子集、518×280/2Hz，无原生长程/环视多相机 360° BEV；无 radar/sparse LiDAR/adverse weather；无 joint pose-geometry/noisy odometry；无 CARLA0.9.16/B2D0.0.4/fixed-rig6V/S5 runtime/LEAD；无 planner/控制；**不改变 S7 AlignDrive→SparseDriveV2→HiP-AD 顺序、SafeDriveVLA fallback 或 S5 LEAD/CaRL 教师路线。**

---

## 5. 校验

`experiments/ad_models/test_roadsplat_contract.py` 已运行通过（CPU-only 论文/HTML/项目页元数据检查，无 GPU/权重/数据/模型）：
- 快照仅 4 个元数据文件（`FACTS.json`、`repo_audit.json`、`ABSTRACT.md`、`SOURCE.md`）；无 `code/`、无 `cpu_check_output.txt`；无 `__pycache__`/`.pyc`。
- 事实文件：`repos/ad_models/roadsplat/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md}`。

---

## 6. 证明了什么 / 没证明什么

### 证明

- arXiv 2612.10383v1、2026-12-07、cs.CV、8 pages/6 figures/2 tables comments、HTML 2 表/6 图、arXiv nonexclusive-distrib 1.0、9 作者/2 单位；
- 项目页静态模板含占位符、无 code/GitHub/weights/data 链接、GitHub API 搜索 total_count 0、无公开 code/weights/data、snapshot 4 元数据文件；
- 方法（VGGT/动态 BEV 对齐/meshgrid/pillar sampling/temporal fusion/语义伪标签）、Table I/II 数值、定性、未来工作/局限与保守边界；未实测。

### 没证明

- RoadSplat 代码/权重/重建场景、nuScenes 数据、Tables I–II 复现、9.36s/sequence 与 22.25 dB/0.56 mIoU 复现、VGGT/RoGS/AnySplat/Mask2Former 运行、GPU/显存/速度、CARLA0.9.16/B2D0.0.4/fixed-rig6V/S5/LEAD 迁移；**未实测**。
