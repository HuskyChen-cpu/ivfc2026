# PaDO：稀疏检测与稠密占据的 3D 全景观驾驶场景理解（AAAI 2027；官方 repo 仅 README 占位/无 LICENSE；相机占据感知 watchlist）

更新：2026-12-16  
来源：arXiv **2612.16394v1**（2026-12-10；20 页含补充；cs.CV；**AAAI 2027 accepted**；paper **arXiv nonexclusive-distrib 1.0**）；作者 Hanyoung An*、Sungwoo Park*（University of Seoul, School of Electrical and Computer Engineering）、Suhyeon Lee†（Intelligent Semiconductor Device Research Center, Korea Electronics Technology Institute）、Hongje Seong†（University of Seoul），*共同一作，†通讯；**官方 repo `cvlab-uos/PaDO` 经 GitHub API 核验仅含 README.md（7 字节 `# PaDO` 占位），无 LICENSE（license null），无代码/权重/数据发布**（commit `b200709c186819a913bfab7d6733b2e1969f64d8`，2026-12-12 first commit）；无本地运行（**未实测**）。  
结论先行：PaDO 是**相机 3D 全景/语义占据 + 3D 检测的驾驶场景理解感知模型**（非规划器/控制器/CARLA 闭环环境）。方法：**检测查询与占据查询在统一 decoder 中通过 query-level interaction 联合更新**，可学习 **interaction tokens** 聚合共享检测-占据上下文并在每层回馈/细化图像特征；**occupancy-detection alignment loss**（类感知 Hungarian 匹配 + 特征级/语义 KL 对齐）减少体素级与物体级监督不一致；推理时由语义占据（scene-class 体素保留标签、object-class 暂时抑制）与检测 box 的软体素 mask（box 局部坐标 sigmoid、置信度加权 winner-take-all、overlap/lower 阈值过滤）组合全景占据并分配唯一实例 ID。Backbone ResNet-50+FPN，输入 8 帧×6 相机 256×704；Medium 版 2400 occupancy queries + 644 detection queries + 50 interaction tokens（6 层 decoder、width 644；Tiny/Small/Medium/Large 600/1200/2400/3600 occ queries，det 300/300/644/644）；4×RTX 4090 训练（24 epochs 2天1小时、48 epochs 4天6小时）。论文结果（未实测）：**Occ3D-nuScenes panoptic Table1** PaDO 24 epochs **21.8 RayPQ**（RayPQ1/2/4m 15.7/22.5/27.2），超过前最佳 HyGE-Occ 17.5 达 **+4.3 点（+24.6%）**，Panoptic-FlashOcc 16.0、InstanceBEV 15.3、SparseOcc 14.1、OffsetOcc 9.4；48 epochs **23.5 RayPQ**（17.5/24.3/28.6）；**语义占据 Table2（48 epochs Medium）** **37.1 mIoU / 37.5/44.2/48.3 RayIoU@1/2/4m / 43.3 RayIoU / 8.3 FPS**（加 panoptic composition 4.9 FPS），与无 LiDAR 深度监督最强方法 ALOcc-3D 38.0/43.7、SuperOcc 37.4/43.6 相差 0.9 mIoU/0.4 RayIoU；FB-OCC 39.1/33.5、StreamOcc 41.9/41.1 使用 LiDAR 深度监督/visibility masks；**nuScenes val 3D 检测 Table3（24 epochs）** **42.2 mAP / 50.4 NDS**（256×704）vs GUIDE 41.0/51.8（mAP 更高、NDS 更低）、BEVFormer 44.5/53.5、PETR 31.3/38.1、DETR3D 30.3/37.4；消融：平行 21.5/35.9/40.1/49.6 → Occ→Det 21.5/36.0/40.2/49.4、Det→Occ 21.1/35.6/40.5/48.6、full PaDO **21.8/36.3/42.2/50.4**（RayPQ/mIoU/mAP/NDS）；component joint baseline 21.3/35.6/40.6/49.6 → +Alignment 21.3/35.8/40.2/49.5 → +Token 21.6/35.7/41.6/50.3 → full 21.8/36.3/42.2/50.4；object recall Det 64.84→68.71%、Occ 40.86→40.99%、both 36.83→38.17%；token 数 10/25/50/100 → 21.6/22.0/21.8/21.1 RayPQ（选 50 平衡）；panoptic composition 83.1 ms/帧（占推理 40.7%）；**PanoBench-CarlaOcc**：zero-shot Occ3D checkpoints 在 12,000 val frames 上 PaDO mIoU/mean RayPQ 最高（部分 CarlaOcc 类在 Occ3D 合并无法区分）；in-domain PaDO-M（20 epochs，192×640 8帧6相机）**79.97 IoU / 46.54 mIoU** 语义，全景较 SparseOcc 在 1/2/4m 高 **+6.9/+8.1/+7.9 RayPQ**。局限：检测分支/token 特征更新/顺序阈值 panoptic composition 带来额外计算（直接 cross-attention 在 24GB GPU OOM，故用 token 聚合；83.1 ms/帧 composition），实时部署需更轻交互模块/并行或学习式组合；无代码/权重/许可；感知-only、非规划器/CARLA 闭环、非 fixed-rig6V 传感器契约、非 S5 work-zone/LEAD。**S7/S5 相机 3D 全景/语义占据感知 watchlist**（不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线）。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **PaDO: Bridging Sparse Detection and Dense Occupancy for 3D Panoptic Driving Scene Understanding** |
| arXiv/状态 | **2612.16394v1**（2026-12-10；20页含补充；cs.CV；paper **arXiv nonexclusive-distrib 1.0**；**AAAI 2027 accepted**） |
| 作者/单位 | Hanyoung An*、Sungwoo Park*（University of Seoul, School of Electrical and Computer Engineering）、Suhyeon Lee†（Intelligent Semiconductor Device Research Center, Korea Electronics Technology Institute）、Hongje Seong†（University of Seoul） |
| 代码/数据 | 官方 repo `cvlab-uos/PaDO`（GitHub API 核验）：**仅 README.md 7 字节 `# PaDO` 占位，无 LICENSE（license null），无代码/权重/数据**；commit `b200709c186819a913bfab7d6733b2e1969f64d8`（2026-12-12 first commit）；snapshot 仅 4 元数据文件；Occ3D-nuScenes/SurroundOcc/nuScenes/PanoBench-CarlaOcc 数据未下载 |
| 依赖 | 相机 6 视角×8 帧 256×704，ResNet-50+FPN；训练 4×RTX 4090；无本地环境/权重 |

---

## 2. 方法/结果（论文，未实测）

- **方法**：见上（检测-占据 query interaction + learnable interaction tokens 回馈图像特征 + occupancy-detection alignment loss；推理 panoptic composition）。训练：AdamW lr 2e-4/backbone 2e-5、weight decay 0.01、batch 8、cosine annealing+500 iter warmup；Occ3D 24/48 epochs、SurroundOcc 24、CarlaOcc in-domain 20 epochs；Medium 默认 2400 occ +644 det +50 tokens。
- **结果表**：

| 结果（论文，未实测） | 数值 | 说明 |
|---|---|---|
| Occ3D-nuScenes panoptic Table 1 | PaDO 24ep **21.8 / 15.7 / 22.5 / 27.2**（RayPQ / @1m / @2m / @4m）；48ep **23.5 / 17.5 / 24.3 / 28.6** | 24ep 超过前最佳 HyGE-Occ 17.5 达 +4.3 点（+24.6%）；Panoptic-FlashOcc 16.0、InstanceBEV 15.3、SparseOcc 14.1、OffsetOcc 9.4；R50 8×256×704 |
| Occ3D-nuScenes semantic Table 2（48ep） | **37.1 mIoU / 37.5 / 44.2 / 48.3 RayIoU@1/2/4m / 43.3 RayIoU / 8.3 FPS**（panoptic composition 4.9 FPS） | 无 LiDAR 深度监督最强 ALOcc-3D 38.0/43.7、SuperOcc 37.4/43.6（差 0.9 mIoU/0.4 RayIoU）；FB-OCC 39.1 mIoU/33.5 RayIoU、StreamOcc 41.9/41.1 用 LiDAR 深度监督/visibility masks；panoptic composition 83.1 ms/frame（40.7% 推理） |
| nuScenes val 3D detection Table 3（24ep） | **42.2 mAP / 50.4 NDS** | vs GUIDE 41.0/51.8（mAP 更高、NDS 更低）、BEVFormer 44.5/53.5、PETR 31.3/38.1、DETR3D 30.3/37.4；256×704 |
| 消融 Table 4–6 | Interaction direction：Parallel 21.5/35.9/40.1/49.6；Occ→Det 21.5/36.0/40.2/49.4；Det→Occ 21.1/35.6/40.5/48.6；PaDO **21.8/36.3/42.2/50.4**（RayPQ/mIoU/mAP/NDS）。Components：joint baseline 21.3/35.6/40.6/49.6；+Alignment 21.3/35.8/40.2/49.5；+Token 21.6/35.7/41.6/50.3；full 21.8/36.3/42.2/50.4 | Object recall Det 64.84→68.71%、Occ 40.86→40.99%、both 36.83→38.17%；tokens 10/25/50/100 → 21.6/22.0/21.8/21.1 RayPQ；直接 cross-attention 在 24GB GPU OOM，故用 50 tokens |
| PanoBench-CarlaOcc | Zero-shot Occ3D checkpoint 在 12,000 val frames 上 PaDO mIoU/mean RayPQ 最高（部分 CarlaOcc 类在 Occ3D 合并无法区分）；in-domain PaDO-M 20ep 192×640 8帧6相机 **79.97 IoU / 46.54 mIoU** 语义；全景较 SparseOcc 1/2/4m **+6.9/+8.1/+7.9 RayPQ** | 模拟 CARLA 数据集验证，但非 CARLA 闭环；Occ3D checkpoint 直接迁移有类别映射差异 |
| 训练成本 | 4×RTX 4090：Medium 24 epochs **2天1小时**，48 epochs **4天6小时**（含验证） | 论文未发布代码/权重；训练重 |

- **局限**：额外计算（检测分支、检测-占据- token 交互、token 图像特征更新）；panoptic composition 为顺序阈值 box-to-voxel 分配（83.1 ms/frame），实时需轻量交互/学习式或并行组合；直接交叉注意力在 24GB GPU OOM；未提供代码/权重/数据；Occ3D 分辨率 256×704 与 6 相机 8 帧，非 S7 1600×900/LiDAR/radar；无 S5 work-zone/LEAD。

---

## 3. 代码级审计/许可/边界

1. **可用性**：官方 repo `cvlab-uos/PaDO` 经 GitHub API 核验仅有 README.md（7 字节 `# PaDO\n`）、无 LICENSE（license null）、commit `b200709c186819a913bfab7d6733b2e1969f64d8`（2026-12-12 first commit）；无法执行代码/加载权重；snapshot 仅 4 元数据文件；`test_pado_contract.py` 静态检查通过；无 GPU/CARLA/数据。
2. **许可**：paper arXiv nonexclusive-distrib 1.0；**repo 无 LICENSE**；Occ3D/nuScenes/SurroundOcc/PanoBench-CarlaOcc 与基线/骨干上游条款独立且未下载；AAAI 2027 accepted 为论文状态，不改变代码缺失。
3. **边界**：感知模型（相机 3D 全景观/语义占据 + 3D 检测），非规划器/动作策略/CARLA 闭环；无 6×2 waypoint/route；无 S7 fixed-rig6V/S5 work-zone/LEAD；非可部署模型或教师。

---

## 4. 对 S7/S5 的判断

**S7/S5：相机 3D 全景/语义占据感知 watchlist，不是部署候选/教师。**
- 可借鉴：① 检测 query 与 occupancy query 在统一 decoder 交互 + interaction tokens 回写图像特征，缓解稀疏检测与稠密占据目标不一致；② occupancy-detection alignment loss（类感知 Hungarian 匹配 + 特征/语义 KL）；③ 推理 panoptic composition 的置信度加权软 mask/winner-take-all/overlap 阈值流程；④ 在 Occ3D-nuScenes 与模拟 PanoBench-CarlaOcc 双域评测，关注 zero-shot 类映射与域间标定差异。
- 不可直接用于 S7/S5：无代码/权重/License；感知-only、非规划器/CARLA 闭环；Occ3D 6 相机 256×704 8 帧与 S7 fixed-rig 6V 1600×900+5radar/LiDAR 契约不同；4×4090 训练重、8.3/4.9 FPS；无 S5 work-zone/LEAD 语义；**不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线**。

---

## 5. CPU-only 校验

`experiments/ad_models/test_pado_contract.py` 已运行通过（读 snapshot/论文/元数据事实，CPU only，无 GPU/CARLA/nuScenes/Occ3D/权重/数据）：

```text
OK: PaDO paper/repo-placeholder contract check (CPU only).
  arXiv 2612.16394v1 (2026-12-10, 20 pages incl. supp, cs.CV; AAAI 2027 accepted; arXiv nonexclusive-distrib 1.0; Univ Seoul/KETI)
  repo cvlab-uos/PaDO placeholder only README.md 7 bytes '# PaDO', NO LICENSE (GitHub API null), commit b200709c186819a913bfab7d6733b2e1969f64d8; no code/weights/data; no GPU/CARLA
  method camera 3D panoptic occupancy: joint detection+occupancy queries, learnable interaction tokens refine image features, occupancy-detection alignment loss; R50 FPN 8x6cams 256x704, medium 2400 occ+644 det+50 tokens
  results Occ3D-nuScenes 24ep 21.8 RayPQ (+4.3/+24.6% vs HyGE-Occ), 48ep 23.5; semantic 48ep 37.1 mIoU/43.3 RayIoU/8.3 FPS (4.9 with composition); nuScenes val det 42.2 mAP/50.4 NDS (24ep); 4xRTX4090 24ep 2d1h/48ep 4d6h; PanoBench-CarlaOcc in-domain 79.97 IoU/46.54 mIoU
  caveats perception-only not planner/CARLA closed-loop/fixed-rig6V/S5 work-zone; repo placeholder no code/weights/LICENSE; Occ3D 6cam256x704 not S7 1600x900+radar/LiDAR; camera panoptic occupancy watchlist; 未实测
```

事实文件：`repos/ad_models/pado/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md}`。

---

## 6. 证明了什么 / 没证明什么

### 证明

- arXiv 2612.16394v1、20页含补充、AAAI 2027 accepted、arXiv nonexclusive-distrib 1.0、作者/单位；
- 官方 repo 仅 README.md 7 字节占位、无 LICENSE/代码/权重/数据、commit b200709c；
- 方法/数据集/Table 1–6 及补充 PanoBench-CarlaOcc 结果/训练成本/局限与无 CARLA/S7/S5 边界。

### 没证明

- PaDO 代码/权重复现、Occ3D/nuScenes/CarlaOcc 训练推理、FPS/显存、S7/S5 迁移；未实测。

---

## 7. 参考

- <https://arxiv.org/abs/2612.16394>
- <https://github.com/cvlab-uos/PaDO>
- `repos/ad_models/pado/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md}`
- `experiments/ad_models/test_pado_contract.py`
