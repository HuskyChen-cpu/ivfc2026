# WorldRFT：AAAI 2026 隐空间世界模型 + 层级规划 + 碰撞感知 GRPO，NAVSIM PDMS 87.0/87.8，但 repo 仅占位 readme

更新：2026-12-15  
来源：arXiv **2512.19133v1**（2025-12-22）、AAAI 2026 论文 PDF、GitHub `pengxuanyang/WorldRFT` repo snapshot。只读/CPU；未下载权重/代码（实际也没有）、未跑 CARLA/GPU。  
结论先行：WorldRFT 用冻结 **VGGT** + ResNet 构建 **Spatial-aware World Encoder**，把规划分解为 **target region（Laplace）/spatial path/temporal trajectory** 三层查询并用 **local-aware iterative refinement（K=3，相机投影 + deformable conv）** 迭代；再用 **GRPO**（轨迹高斯化 + 碰撞感知奖励 -1/0）做 safety RL 微调。NAVSIM camera-only **PDMS 87.0（IL）/ 87.8（RFT）**，nuScenes RFT collision **0.05%**（83% 降幅），训练只需 **8×RTX 3090**（batch 64）相对友好。但 **GitHub `pengxuanyang/WorldRFT` 目前仅 Apache-2.0 LICENSE + 150 字节 `readme.md`**："I'm busy with my courses... code will be sorted out and uploaded soon"——**0 个 Python 文件、无配置/权重**；且 NAVSIM 输入是 front/front-left/front-right **3 路前视拼接 256×1024**，不是 fixed-rig 6V，也无 CARLA/B2D。当前只作训练方法/架构参考（不可复现/不可部署）。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **WorldRFT: Latent World Model Planning with Reinforcement Fine-Tuning for Autonomous Driving** |
| arXiv / 会议 | **2512.19133v1**（2025-12-22）/ **AAAI 2026** |
| 作者/单位 | Pengxuan Yang, Ben Lu, Zhongpu Xia, Chao Han, Yinfeng Gao, Teng Zhang, Kun Zhan, XianPeng Lang, Yupeng Zheng, Qichao Zhang；中科院自动化所多模态 AI 全国重点实验室、国科大、理想汽车 |
| 论文 license | arXiv nonexclusive-distrib 1.0 |
| 代码 | `pengxuanyang/WorldRFT`，**Apache-2.0**，commit `e59a4b99`（2025-12-23）；**实际仅 LICENSE + 150 字节 readme.md** |
| 权重 | **未发布**；repo 无任何 `.py`/config/checkpoint |

---

## 2. 方法

- **Spatial-aware World Encoder (SWE)**：冻结 **VGGT** 提取 3D geometry tokens + ResNet 视觉特征，轻量融合模块得到 latent world representation；Grounded-SAM 生成伪语义标签做 semantic loss。
- **Hierarchical planning decomposition**：
  - **target region**：用 Laplace 分布（均值 + scale）建模未来目的地不确定性，而非单点；
  - **spatial path**：时间无关的等距 path points；
  - **temporal trajectory**：带时间戳的轨迹点；
  - target/path/traj 三组查询先 cross-attention 提取任务特征，再 self-attention 交换意图信息。
- **Local-aware iterative refinement**：将轨迹点通过相机参数投影到特征图，deformable conv 采样局部特征，全局/局部融合后迭代 K=3 次；world decoder 预测未来轨迹。
- **GRPO（RFT）**：轨迹回归改成高斯分布（均值 + 方差网络/协方差），碰撞感知奖励 `r=-1`（碰撞）或 `0`（无碰撞），group G=10，KL 系数 0.1、reference loss 0.12、maximum-entropy loss 0.1、lr 3e-6；参考模型为预训练策略。
- **训练成本**：
  - NavSim：输入 **front + front-left + front-right 拼接图 256×1024**，ResNet-34；spatial path 50 点@2m，temporal 8 点@0.5s（4s）；IL 100 epochs **8×RTX 3090** batch 64；GRPO 10 epochs 8×RTX 3090 batch 64；
  - nuScenes：6 surround cameras 360×640 ResNet-50；VGGT 输入 rescale/crop 294×518；12 epochs 8×RTX 3090 batch 8 lr 5e-5；3s 轨迹 6 点@0.5s。

---

## 3. 输入/输出契约（论文附录）

| 项 | 事实 |
|---|---|
| NAVSIM 相机 | **3 路前视**（front/front-left/front-right）拼接为一张 **256×1024** 图；不是单前视，也不是完整 6V |
| nuScenes 相机 | 6 路 surround 360×640；与 fixed-rig 相机数一致但标定/分辨率不同 |
| LiDAR | 无（camera-only） |
| NAVSIM 输出 | 8 点 @0.5s（4s，2Hz）+ LQR 平滑/上采样；spatial path 50 点 @2m；target region Laplace |
| nuScenes 输出 | 3s 6 点 @0.5s；spatial path 30 点@2m |
| 外部依赖 | 冻结 VGGT、Grounded-SAM 伪语义；训练 8×3090 |
| 本地可执行性 | **0**（repo 占位，无 code/weights/config） |

---

## 4. 结果

| Benchmark | 结果 |
|---|---|
| NavSim（camera-only，IL） | **PDMS 87.0**；NC 97.5 / DAC 96.0 / TTC 94.0 / Comf 100 / EP 80.9 |
| NavSim（camera-only，+RFT/GRPO） | **PDMS 87.8**；NC 97.8 / DAC 96.8 / TTC 94.0 / Comf 100 / EP 81.7 |
| 对比 | LAW 84.6；Epona 86.2；LiDAR DiffusionDrive 88.1（差 0.3） |
| nuScenes（无 RFT） | avg L2 0.47m / collision 0.15% |
| nuScenes（+RFT） | avg L2 0.48m / collision **0.05%** |
| nuScenes（+RFT† ego status） | avg L2 **0.33m** / collision **0.04%** |
| 碰撞改善 | 相对 LAW perception-free 0.30%→0.05%，约 **83%** 降幅 |

---

## 5. 代码/许可级发现

- **代码未实际发布**：GitHub repo 只有 `LICENSE`（Apache-2.0）与 `readme.md`（150 字节："Code Update Notice... unable to organize the code in time. The code will be sorted out and uploaded soon."）；无 `.py`、无 config、无权重/checkpoint；
- 论文 arXiv nonexclusive，repo Apache-2.0；由于没有 code，license 目前仅覆盖占位仓库；
- 训练只需 **8×RTX 3090**（比 32×H20 更接近现有硬件），但仍是多卡；未在本机/3090 验证；
- NAVSIM 输入是 **3 路前视拼接 256×1024**（非固定 6V）：若用于 S7 只能借 3 个前/侧相机，丢失后视 3 路；且需重构 VGGT/ResNet/query 结构，无官方实现；
- 无 CARLA/B2D closed-loop，只有 NAVSIM（非反应式）与 nuScenes 开环。

---

## 6. 对 S7/S5 的判断

**S7：训练方法参考，不是可部署候选。**

- 可借鉴：VGGT 3D 几何先验 + latent world model；target region/path/trajectory 层级查询；相机投影 + deformable conv 局部迭代；轨迹高斯化 + 碰撞 reward 的 GRPO；
- 限制：3 路前视拼接 256×1024 丢弃后视；无 code/weights/config，无法本地 smoke；8×3090 全量训练不适合单卡；无 CARLA/B2D；
- 只进 **训练/架构 watchlist**，不替代 AlignDrive/SparseDriveV2/HiP-AD。

**S5：方法参考。**

- 碰撞感知 GRPO 与 local-aware refinement 可借鉴到施工区/障碍场景；
- 无 work-zone/S5 评测与代码；不改变 S5 教师/采集路线。

---

## 7. CPU-only 校验

`test_worldrft_contract.py` 已运行通过（读 paper PDF/abs + repo snapshot，CPU only）：

```text
OK: WorldRFT paper/repo/contract check (CPU only).
  AAAI 2026; arXiv 2512.19133v1; repo Apache-2.0 placeholder only (2 files, 0 py)
  VGGT + ResNet + hierarchical target/path/traj + K=3 local refine + GRPO collision reward
  NavSim 3-front stitched 256x1024 -> 8 pts @0.5s; 87.0 IL / 87.8 RFT PDMS
  nuScenes 6 cam 360x640 -> 0.05% collision with RFT; trained 8xRTX3090
  no code/config/weights published; not 6V/CARLA/B2D; no weights/GPU/CARLA
```

事实文件：`repos/ad_models/worldrft/FACTS.json`、`repo_audit.json`。

---

## 8. 证明了什么 / 没证明什么

### 证明

- AAAI 2026、arXiv 2512.19133v1、paper arXiv nonexclusive、作者/单位；
- repo Apache-2.0、commit `e59a4b99`、仅 LICENSE+150 字节占位 readme、0 Python 文件/无权重；
- VGGT + ResNet SWE、层级 target/path/traj、K=3 local refinement、Grounded-SAM 伪语义；
- GRPO 轨迹高斯化 + 碰撞 reward -1/0、G=10、KL 0.1/ref 0.12/entropy 0.1；
- NavSim 3 前视拼接 256×1024、8 点 4s；nuScenes 6V 360×640、6 点 3s；8×RTX3090 训练；
- NavSim 87.0/87.8、nuScenes 0.33/0.04% 等论文数字。

### 没证明

- 代码/权重是否存在或可复现（目前没有）；
- 本地模型推理/显存/延迟；
- S7 fixed-rig 6V/坐标/横向符号适配；
- CARLA/B2D 闭环；
- S5 work-zone。

---

## 9. 参考

- <https://arxiv.org/abs/2512.19133>
- <https://github.com/pengxuanyang/WorldRFT>（commit `e59a4b99`；仅 LICENSE + readme.md）
- `repos/ad_models/worldrft/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md,LICENSE,readme.md}`
- `experiments/ad_models/test_worldrft_contract.py`
