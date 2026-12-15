# RCGOcc：尺度自适应 Gaussian Splatting 的雷达-相机 3D 占用预测（OmniHD-Scenes 38.4 SC IoU/25.8 mIoU，+4.4/+4.0 over Doracamom；Occ3D-nuScenes mIoU 47.0/IoU 76.5；AAAI 2027；无代码/权重；5/6 radar 超 S7≤4 限制）

更新：2026-12-15  
来源：arXiv **2612.21626v1**（2026-12-14，15 页；cs.CV；paper **arXiv nonexclusive-distrib 1.0**；arXiv abs comment **accepted at AAAI 2027**）、论文 PDF/abs 审计。**无公开 repo/代码/权重/项目链接**（arXiv/PDF 未发现）；未下载 OmniHD-Scenes/Occ3D-nuScenes 数据；无本地 GPU/CARLA 运行，结果均为论文报告（**未实测**）。  
结论先行：RCGOcc 是**雷达-相机 3D 语义占用预测**框架（perception-only，非规划器）：针对现有 radar-camera occupancy 方法按 occupied volume 分配表示容量、时序融合未对齐运动物体/只保留部分场景的问题，提出三个组件：① **SGS（Scale-aware Gaussian Splitting）**：每 decoder 层将 Gaussian 特征 splat 到 voxel grid 预测 occupancy，按 object scale 将 occupied voxels 分为 small foreground/large foreground/background，并对选中的前景 Gaussian 分裂为随尺度变化的多个 child primitives（Ks≥Kl；child 继承父速度、尺度 sj/√K 使协方差缩小 K 倍），按尺度分配表示容量；② **MSS（Multi-Scale Splatting）**：在 decoder 各层逐步使用更细 voxel 分辨率（voxel sizes [4,2,1,1]m；Kl=[2,3,5,5]，Ks=[2,4,6,6]）迭代应用 SGS，并用 sparse 3D convolution + lightweight head 融合跨尺度特征；③ **GTM（Group-wise Temporal Merging）**：用 ego motion + 预测速度将历史 Gaussian 对齐到当前帧，按 object-scale group 用 cosine 特征相似度 + 空间重叠（Bhattacharyya）合并冗余 Gaussian 为紧凑集合（opacity-weighted mean/covariance 分解），FIFO 队列保留最近 8 帧，经 auxiliary reconstruction loss 细化后作为各层 temporal cross-attention 的 compact memory。训练 24 epochs OmniHD-Scenes / 36 epochs Occ3D-nuScenes（消融 16 epochs），ResNet-50 544×960（OmniHD）/256×704（Occ3D）。数据/结果（论文，未复现）：**OmniHD-Scenes**（6 surround cameras + 6 4D imaging radars，11 类 occupancy，240×160×16 grid @0.5m）：multi-frame **RCGOcc 38.4 SC IoU / 25.8 mIoU，7.4 FPS**（RTX 4090），较之前最佳 radar-camera **Doracamom +4.4 SC IoU/+4.0 mIoU**；single-frame **RCGOcc-S 35.1 SC IoU/23.0 mIoU，8.5 FPS**（+3.6/+3.5 over Doracamom-S）；**夜间/雨天**（Table 7）RCGOcc **35.7 SC IoU/24.1 mIoU**（+3.5/+3.8 mIoU over MetaOcc/Doracamom）；**Occ3D-nuScenes**（6 cameras + 5 conventional radars，17 类 occupancy，200×200×16 @0.4m）：multi-frame **mIoU 47.0 / IoU 76.5**（+1.5/+1.7 mIoU over ALOcc/REOcc）；消融：相对 ViewFormer+radar baseline，SGS +1.9 mIoU、MSS +0.6、GTM +1.9（共 +4.4 mIoU）；foreground-only splitting +0.5 mIoU 且降延迟 8.3ms；SGS 用少 14.3% Gaussian、−2.8ms 换 +0.3 mIoU；GTM 合并减少 79.0% Gaussian、group-agnostic +0.5 mIoU，velocity motion compensation +1.8 mIoU，reconstruction loss +1.0 SC IoU/+0.3 mIoU 无推理开销。**审计/边界**：**paper-only，无代码/权重/项目 URL**；**5/6 radar 数量超 S7 官方评测 radar≤4 限制**（S7 5-radar rig 本身已超 challenge max4；Occ3D-nuScenes 用 5 conventional radars、OmniHD-Scenes 用 6 个 4D radars），需减 radar/重训/适配；无 S7 fixed-rig 1600×900 相机标定/FOV 或 CARLA 0.9.x 传感器契约；**仅 3D occupancy 感知，无规划/控制/轨迹输出**；在 OmniHD-Scenes/Occ3D-nuScenes 离线 benchmark 评测，**非 CARLA/Bench2Drive 闭式**；单 RTX 4090 7.4 FPS（multi-frame）/8.5 FPS（single-frame），低于 10Hz，无 3090/onboard 延迟/显存测量；无 S5 work-zone/LEAD 语义/教师；**radar-camera perception 研究 watchlist**（SGS/MSS/GTM 尺度自适应 Gaussian occupancy、速度补偿紧凑时序记忆、夜间/雨天鲁棒性可参考 S7 radar+camera 感知方向；但 radar 数量超限、无代码权重、非 CARLA/6V/planner，不改 S7 6V 顺序或 SafeDriveVLA fallback）。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **RCGOcc: Scale-Adaptive Gaussian Splatting for Radar-Camera 3D Occupancy Prediction** |
| arXiv/状态 | **2612.21626v1**（2026-12-14；15 页；cs.CV）；paper **arXiv nonexclusive-distrib 1.0**；**accepted at AAAI 2027** |
| 作者/单位 | Geunju Baek*, Geonho Bang*, Dongyoung Lee, Eunho Lee, Wonjun Jeong, Jun Won Choi†；**Seoul National University**，韩国首尔（* 共同一作，† 通讯） |
| 代码/权重 | **无公开 repo/代码/权重/项目链接**（arXiv abs/PDF 均未发现）；paper-only 审计；未下载数据集/权重；无本地运行 |
| 许可 | 论文 arXiv nonexclusive-distrib 1.0；无代码/权重许可可审计；OmniHD-Scenes/Occ3D-nuScenes 上游条款独立 |

---

## 2. 方法/设置/结果

- **方法**：多视角图像特征 + pillar radar encoder BEV → lifted 3D voxel features；可学习 3D Gaussian 集合经 L=4 层 decoder 迭代细化；SGS/MSS/GTM 如上；loss 含 occupancy focal+CE+Lovász + Gaussian splatting/scale-group/velocity/temporal reconstruction 辅助项；OmniHD-Scenes 24 epochs、Occ3D-nuScenes 36 epochs（消融 16 epochs）；latency 单张 RTX 4090。
- **数据/结果（论文，未复现）**：

| 基准 | 结果 | 对比/备注 |
|---|---|---|
| OmniHD-Scenes test（6 cameras+6 4D radars） | **38.4 SC IoU / 25.8 mIoU，7.4 FPS** | +4.4 SC IoU/+4.0 mIoU over Doracamom |
| OmniHD-Scenes single-frame RCGOcc-S | **35.1 SC IoU / 23.0 mIoU，8.5 FPS** | +3.6/+3.5 over Doracamom-S |
| OmniHD-Scenes 夜间/雨天（Table 7） | **35.7 SC IoU / 24.1 mIoU** | +3.5/+3.8 mIoU over MetaOcc/Doracamom |
| Occ3D-nuScenes（6 cameras+5 conventional radars） | **mIoU 47.0 / IoU 76.5** | +1.5/+1.7 mIoU over ALOcc/REOcc |

- 消融：相对 ViewFormer+radar baseline，SGS +1.9 mIoU、MSS +0.6、GTM +1.9（共 +4.4 mIoU）；foreground-only splitting +0.5 mIoU、延迟降 8.3ms；SGS 少 14.3% Gaussians、−2.8ms 且 +0.3 mIoU；GTM 减少 79.0% Gaussians、+0.5 mIoU over group-agnostic、velocity compensation +1.8 mIoU、reconstruction loss +1.0 SC IoU/+0.3 mIoU 无推理开销；latency 单 RTX 4090，7.4 FPS multi-frame（~135ms）/8.5 FPS single-frame。

---

## 3. 代码/许可/审计

1. **paper-only**：无代码/权重/项目链接；无 repo/commit/LICENSE/checkpoint；无本地运行/数据下载。
2. **S7 兼容性**：**radar 数量超限**：Occ3D-nuScenes 5 conventional radars、OmniHD-Scenes 6 4D radars；S7 官方评测要求 radar≤4（S7 当前 5 radar 已超，Round 170 S7_SENSOR_LIMITS_CROSS_EVAL），需减少 radar/重训/适配；无 S7 fixed-rig 1600×900 相机内参/外参/FOV 或 CARLA 0.9.x 传感器契约；仅输出 3D occupancy，无规划/控制/轨迹，非 CARLA 闭式；7.4 FPS RTX4090 <10Hz，无 3090/onboard 测量；无 S5 work-zone/LEAD 语义/教师。
3. **许可**：论文 arXiv nonexclusive-distrib 1.0；无代码/权重许可；OmniHD-Scenes/Occ3D-nuScenes 各自条款；未下载。

---

## 4. 对 S7/S5 的判断

**S7：radar-camera perception 研究 watchlist，不是部署候选/非 planner。**
- 可借鉴：SGS/MSS 的 object-scale 自适应 Gaussian 分配、GTM 的速度补偿 + 分组紧凑时序记忆、对夜间/雨天鲁棒性（OmniHD-Scenes 35.7 SC IoU/24.1 mIoU），可参考 S7 radar+camera 3D occupancy/感知方向；也再次印证 S7 radar 数量需 ≤4 的硬约束。
- 不可直接用于 S7：无代码/权重；5/6 radar 超 S7≤4；非 fixed-rig 6V/1600×900/CARLA 0.9.x；perception-only 无 planner/control；离线 benchmark、7.4 FPS RTX4090 低于 10Hz；无 S5；**不改 AlignDrive→SparseDriveV2→HiP-AD 顺序或 SafeDriveVLA fallback**。
- **S5**：无 S5 work-zone/LEAD 场景语义/教师证据。

---

## 5. CPU-only 校验

`experiments/ad_models/test_rcgocc_contract.py` 已运行通过（读 snapshot/论文事实，CPU only，无 GPU/CARLA/数据/权重）：

```text
OK: RCGOcc paper/license/contract check (CPU only).
  arXiv 2612.21626v1 (2026-12-14, 15 pages, cs.CV; arXiv nonexclusive-distrib 1.0; accepted AAAI 2027; Seoul National University)
  paper-only: no code/weights/project URL found; OmniHD-Scenes/Occ3D-nuScenes not downloaded; no local GPU/CARLA
  SGS scale-aware Gaussian splitting + MSS multi-scale splatting ([4,2,1,1]m; Ks=[2,4,6,6]/Kl=[2,3,5,5]) + GTM velocity-aligned group-wise temporal merge (past 8 frames)
  OmniHD-Scenes test (6 cameras+6 4D radars): 38.4 SC IoU/25.8 mIoU @7.4 FPS RTX4090 (+4.4/+4.0 over Doracamom); single-frame 35.1/23.0 @8.5 FPS
  night/rain OmniHD 35.7 SC IoU/24.1 mIoU (+3.5/+3.8 over MetaOcc/Doracamom); Occ3D-nuScenes (6cam+5 radars) mIoU47.0/IoU76.5 (+1.7 over strongest)
  5/6 radars exceed S7 official radar<=4 limit; perception-only 3D occupancy not planner; no CARLA fixed-rig 6V/S5; radar-camera perception watchlist
```

事实文件：`repos/ad_models/rcgocc/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md}`。

---

## 6. 证明了什么 / 没证明什么

### 证明

- arXiv 2612.21626v1、15 页、6 作者/首尔大学、AAAI 2027 accepted、paper arXiv nonexclusive-distrib 1.0；
- 无代码/权重/项目链接；
- SGS/MSS/GTM 方法、OmniHD-Scenes/Occ3D-nuScenes 结果/消融/夜间雨天/RTX4090 7.4 FPS 与 5/6 radar 设置；
- 5/6 radar 超 S7≤4、perception-only、非 CARLA/fixed-rig 6V/radar/planner/S5、未实测的边界。

### 没证明

- 代码/权重/数据复现与许可；S7 radar≤4 裁剪/重训后的效果；3090/onboard 延迟/显存；CARLA 0.9.x/6V 夜间雨天闭式感知或规划收益；S5 施工区/教师能力；未实测。

---

## 7. 参考

- <https://arxiv.org/abs/2612.21626>
- <https://arxiv.org/pdf/2612.21626>
- `repos/ad_models/rcgocc/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md}`
- `experiments/ad_models/test_rcgocc_contract.py`
