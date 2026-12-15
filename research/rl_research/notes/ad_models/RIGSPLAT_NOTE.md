# RigSplat：动态 3DGS 多传感器驾驶模拟与共享 rig 精化（SplatAD 30 场景 PSNR +0.17/+0.59/+2.22 dB 全胜；LiDAR 检测器 +4.8–9.3 NDS；Radar F1 0.575 vs NeuRadar 0.554；CARLA 6 合成场景校准；paper-only 无代码/poses、非 CARLA 闭环/S5，multi-sensor sim/calibration watchlist）

更新：2026-12-16  
来源：arXiv **2612.17894v1**（2026-12-11，26 页含参考文献与 14 页附录；14 图/20 表；cs.CV 主类，交叉 cs.RO；paper **arXiv nonexclusive-distrib 1.0**；无 venue/录用声明）、论文 PDF/abs 审计。**paper-only：arXiv abs/PDF 未发现 repo/代码链接；论文称 “We will release our nuScenes poses and evaluation protocol”，但无 URL；GitHub 标题检索 0 匹配（2026-12-16）**；未下载数据集/权重；无本地 GPU/CARLA 运行；结果均为论文报告（**未实测**）。  
结论先行：论文指出公开驾驶数据集记录的车辆 poses 存在误差，导致异步 camera/lidar/radar 观测对齐与重建质量下降，且 prior per-image pose refinement 只能挽回部分损失；提出 **RigSplat**：动态 3DGS 驾驶模拟器，静态环境用 3D Gaussians、运动 actor 各自一组 Gaussians 并沿轨迹运动（用训练 lidar/radar 扩展 actor track completion），在刚性 rig 层面联合优化 **场景 + 所有传感器共享的 rig 运动修正（在参考 lidar 训练 sweep 时刻的 SE(3)，位置/旋转线性插值到各传感器 capture time 与 held-out query time）+ 常数 camera/lidar mounting 修正**（参考 lidar 为单位阵；radar 继承共享 rig 修正、M_s=I）；相机/lidar 渲染建模 rolling shutter、lidar intensity/ray drop；初始化用 **KISS-ICP** lidar odometry、对齐记录轨迹、nuScenes gravity tilt anchoring/backward-odometry warm-up/时间平滑，并在 nuScenes 上做 lidar bundle adjustment；camera–lidar 场景/rig 冻结后，再用 transformer **radar decoder** 拟合训练 scan（first+second surfaces、detection probability、count scale m=1 训练/1.375 评分、static radar map 贡献 0.033 F1；radar 仅在训练 scan 之间的 held-out scan 评分，新视角未测）。每个 scene 在 **单张 H100** 上训练 30k steps；每传感器隔帧 held-out；指标 camera PSNR/SSIM/LPIPS/FID、lidar metrics、radar F1、下游 nuScenes 检测器与 UniAD 规划；渲染 49–77 camera frames/s（比 SplatAD 慢 5–9%、比 NeuRAD 快 7–10×）。结果（论文，未复现）：**SplatAD 30 场景基准（PandaSet/Argoverse 2/nuScenes 各 10）** RigSplat held-out camera PSNR/SSIM/LPIPS：PandaSet **27.78/0.838/0.179** vs SplatAD+ 27.61/0.834/0.187 → **+0.17 dB**（95% CI [0.13,0.22]，10/10）；Argoverse 2 **30.48/0.861/0.227** vs 29.89/0.850/0.243 → **+0.59 dB** [0.35,0.90]，10/10；nuScenes **31.86/0.911/0.204** vs 29.63/0.882/0.256 → **+2.22 dB** [1.73,2.71]，10/10（vs SplatAD (reprod.) 分别 +0.70/+1.33/+3.55 dB；除 PandaSet LPIPS 外每项最佳；FID 降 2.6/1.4/10.9）；**pose 精度**：nuScenes 记录 pose 最差（相邻 sweep 残差 lidar 对齐 0.93–1.91 mrad vs 其他数据集 0.29–0.51；835 scene gyro 距 0.34 mrad/0.1s；odometry 在 34/35 scene 更接近 gyro，1.6s median 1.31→0.55 mrad；held-out lidar point-to-plane 11.03→7.48cm/35 scenes；BA 再 −1.90cm）；**CARLA 6 个合成场景**（已知 ground truth pose/mounting）：rig refinement 以 lidar BA+multi-view photometric consensus 初始化，去除 **90–91% mounting rotation error、95–96% frame-to-frame drift**，6/6 超 per-image；**消融/泛化**：rig 修正超 per-image +0.32 dB（30/30）、超无修正 +1.07 dB、完整 pose pipeline vs none +1.52 dB；跨框架 SplatAD +0.13/+0.45/+0.41 dB（PandaSet/AV2/nuScenes）、NeuRAD unseen nuScenes +0.80 dB；UniAD 在 RigSplat renders 上规划与真实帧 3s 差 0.64m 且碰撞不增；**下游感知/radar**：nuScenes 18 val scenes 30m 内 camera 检测器 **+1.2–4.9 NDS**、两个 lidar 检测器 **+4.8–9.3 NDS**（vs SplatAD/SplatAD+ 较优者），path camera–lidar 检测器保留 95% real NDS（SplatAD+ 89%），LiRaFusion/RaCFormer 保留 88%/91%，camera 30m 外落后 SplatAD+ 0.7 NDS；hard nuScenes 20 scenes radar F1 **0.575 vs NeuRadar 0.554**（5/10 更好），超 pseudo-radar +0.241 F1，渲染 14.5 vs 17.7ms/scan。**审计/边界**：**无代码/poses/eval protocol 发布**（仅未来释放承诺）；pose pipeline 步骤按数据集手选；BA 仅 nuScenes；刚性 rig 忽略快速振动；真实驾驶无 ground-truth poses，held-out 收益为间接证据；radar 仅训练 scan 之间 held-out、未测新视角且 0.033 F1 来自 static training radar map；track completion 受远处稀疏 return 限制；MOISST++ Splatfacto benchmark 偏向 MOISST++ poses（RigSplat All-Frame/held-out 低 0.66dB，尽管 RigSplat poses 在 15 序列另一协议高 0.58dB）；CARLA 仅 6 个合成场景做已知真值校准验证，**非 CARLA 0.9.x 渲染器/闭环**；无 S7 fixed-rig 6V 1600×900+radar/LiDAR 部署、无 planner、无 S5 work-zone/教师；未实测；**多传感器神经驾驶模拟/rig 校准 watchlist**（camera+lidar+radar 单场景 3DGS、共享 rig/mounting 精化、下游检测器/规划验证、CARLA 合成校准），不改 S7 6V 顺序/SafeDriveVLA fallback。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **RigSplat: Joint Scene and Rig Refinement for Multi-Sensor Driving Simulation** |
| arXiv/状态 | **2612.17894v1**（2026-12-11；26 页含参考文献与 14 页附录；14 图/20 表；cs.CV 主类，交叉 cs.RO）；paper **arXiv nonexclusive-distrib 1.0**；无 venue/录用声明 |
| 作者/单位 | Tung Phan-Minh、Yunhao Ba、Hongyu Xu、Eric M. Wolff、Benjamin Snyder（General Motors） |
| 代码/数据 | **paper-only：无公开 repo/代码；论文称未来 release nuScenes poses 和 evaluation protocol 但无 URL；GitHub 检索 0（2026-12-16）**；无权重/数据集下载；无本地运行 |
| 许可 | 论文 arXiv nonexclusive-distrib 1.0；无代码/poses 许可可审计；SplatAD/Splatfacto/NeuRAD/KISS-ICP/各数据集条款独立 |

---

## 2. 方法/评测/结果

- **Rig 精化**：静态 3DGS + per-actor Gaussians/track completion；共享 rig SE(3) 修正在参考 lidar 训练 sweep 时刻，插值到每个传感器 capture time/held-out time；常数 camera/lidar mounting 修正（radar 继承共享 rig 修正、M_s=I）；rolling shutter/lidar intensity/ray drop；KISS-ICP odometry + 记录轨迹对齐 + gravity tilt anchoring/backward-odom warm-up/平滑 + nuScenes lidar BA；camera+lidar 联合优化场景/rig/mounting/actor smoothness。
- **Radar decoder**：scene/rig 冻结后拟合 transformer radar decoder；first+second surfaces、detection probability p、count scale m=1 训练/1.375 评分、static training radar map；仅 held-out-between-training scans。
- **协议**：每 scene 30k steps/1×H100；每传感器隔帧 held-out；camera PSNR/SSIM/LPIPS/FID、lidar metrics、radar F1；下游 nuScenes 检测器与 UniAD；渲染 49–77 fps/1×H100。
- **结果（论文，未复现）**：

| 数据集（held-out camera） | RigSplat PSNR/SSIM/LPIPS | SplatAD+ PSNR | ΔPSNR vs SplatAD+ | Wins |
|---|---:|---:|---:|---:|
| PandaSet | 27.78/0.838/0.179 | 27.61 | **+0.17 dB** [0.13,0.22] | 10/10 |
| Argoverse 2 | 30.48/0.861/0.227 | 29.89 | **+0.59 dB** [0.35,0.90] | 10/10 |
| nuScenes | 31.86/0.911/0.204 | 29.63 | **+2.22 dB** [1.73,2.71] | 10/10 |

- vs SplatAD (reprod.) +0.70/+1.33/+3.55 dB；FID −2.6/−1.4/−10.9；pose 精度与 CARLA 6 合成场景（90–91% 旋转误差/95–96% drift 去除，6/6 胜）；rig vs per-image +0.32 dB（30/30）、vs none +1.07、whole pose +1.52；SplatAD 跨框架 +0.13/+0.45/+0.41、NeuRAD +0.80；lidar 检测器 +4.8–9.3 NDS（30m 内）、camera +1.2–4.9 NDS；radar F1 0.575 vs NeuRadar 0.554；0.033 F1 来自 static map。

---

## 3. 代码/许可/审计

1. **paper-only**：无代码/poses/eval protocol URL（仅承诺未来 release）；GitHub 检索 0；无权重/数据集；无本地运行。
2. **许可/依赖**：论文 arXiv nonexclusive-distrib 1.0；无代码/poses 许可；PandaSet/Argoverse 2/nuScenes/Waymo/TruckScenes、SplatAD/Splatfacto/NeuRAD/KISS-ICP 条款独立；未下载。
3. **局限/边界**：pose pipeline 按数据集手选；BA 仅 nuScenes；刚性 rig 忽略快速振动；真实驾驶无 pose GT；radar 仅训练 scan 之间 held-out、新视角未测、0.033 F1 来自 static map；track completion 远处稀疏；MOISST++ Splatfacto 基准偏向 MOISST++ poses；CARLA 仅 6 合成场景校准验证、非闭环；无 S7 fixed-rig 6V+radar/LiDAR 部署、无 planner、无 S5；未实测。

---

## 4. 对 S7/S5 的判断

**S7/S5：多传感器神经驾驶模拟/rig 校准 watchlist，不是部署候选。**
- 可借鉴：① 共享 rigid-rig 运动修正 + 常数 camera/lidar mounting 精化的联合优化，对多传感器标定/时间同步误差建模有参考；② 单场景 camera+lidar+radar 3DGS 渲染与下游检测器/规划闭环验证（lidar 检测器 +4.8–9.3 NDS，UniAD plan gap 0.64m）；③ CARLA 6 合成场景已知真值验证显示 rig refinement 去除 90–91% mounting rotation error/95–96% drift，可作为 S7 固定 rig 标定/传感器仿真保真度评估的思路；④ radar decoder 与 NeuRadar 持平的 F1/更快渲染。
- 不可直接用于 S7：无代码/poses（未来 release 承诺）；非 CARLA 0.9.x 渲染器/闭环，无 S7 fixed-rig 6V 1600×900+radar/LiDAR 接口；pose 步骤手选、radar 新视角未测、真实 pose GT 缺失；**不改 AlignDrive→SparseDriveV2→HiP-AD 顺序或 SafeDriveVLA fallback**。
- **S5**：无 S5 work-zone/LEAD 场景语义/教师证据；仅通用重建数据集。

---

## 5. CPU-only 校验

`experiments/ad_models/test_rigsplat_contract.py` 已运行通过（读 snapshot/论文事实，CPU only，无 GPU/CARLA/数据集/权重）：

```text
OK: RigSplat paper/license/contract check (CPU only).
  arXiv 2612.17894v1 (2026-12-11, 26 pages/14 figures/20 tables, cs.CV/cs.RO; arXiv nonexclusive-distrib 1.0; no venue; General Motors)
  paper-only: no repo/code; nuScenes poses/eval protocol promised future release, no URL (GitHub search 0); datasets/weights not downloaded
  dynamic 3DGS multi-sensor simulator: shared rig SE(3) motion + camera/lidar mountings + KISS-ICP/BA init + radar decoder (scene/rig frozen)
  SplatAD 30 scenes PSNR 27.78/30.48/31.86 vs SplatAD+ 27.61/29.89/29.63: +0.17/+0.59/+2.22 dB (10/10 each; vs SplatAD reprod +0.70/+1.33/+3.55)
  CARLA 6 synthetic scenes: removes 90-91% mounting rotation error/95-96% drift, beats per-image all 6; not CARLA closed-loop
  lidar detectors +4.8-9.3 NDS within 30m; camera detector +1.2-4.9 NDS; radar F1 0.575 vs NeuRadar 0.554; 0.033 F1 from static map
  hand-tuned pose steps/rigid rig ignores vibration/radar new viewpoints untested; no S7 6V+radar/LiDAR/S5; multi-sensor sim/calibration watchlist; 未实测
```

事实文件：`repos/ad_models/rigsplat/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md}`。

---

## 6. 证明了什么 / 没证明什么

### 证明

- arXiv 2612.17894v1、26 页/14 图/20 表、cs.CV/cs.RO、无 venue、General Motors、paper arXiv nonexclusive-distrib 1.0；
- paper-only 无代码/poses（仅未来 release 承诺，GitHub 检索 0）；
- 动态 3DGS 多传感器仿真 + 共享 rig/mounting 精化 + radar decoder、SplatAD 30 场景 +0.17/+0.59/+2.22 dB（10/10）、lidar 检测器 +4.8–9.3 NDS、radar F1 0.575 vs NeuRadar 0.554、CARLA 6 合成场景校准验证、局限；
- 无 CARLA 9.x 闭环/无 S7 6V+radar/S5、无代码权重/无本地运行的边界。

### 没证明

- 代码/poses/eval protocol 可用性与复现；S7 fixed-rig 6V+radar 部署或 S5 迁移；radar 新视角/真实 pose GT；未实测。

---

## 7. 参考

- <https://arxiv.org/abs/2612.17894>
- <https://arxiv.org/pdf/2612.17894>
- `repos/ad_models/rigsplat/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md}`
- `experiments/ad_models/test_rigsplat_contract.py`
