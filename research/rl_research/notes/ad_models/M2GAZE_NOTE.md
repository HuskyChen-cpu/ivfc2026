# M2Gaze：座舱与道路跨视角多乘员 3D 注视目标估计（BJTU 合成数据集+基准+M2GTE；代码级/CPU benchmark archive 检查；无根 LICENSE，数据集 CC BY-NC 4.0 未下载；车内 human-factors gaze watchlist）

更新：2026-12-16  
来源：arXiv **2612.20092v1**（2026-12-12；cs.CV；paper **arXiv nonexclusive-distrib 1.0**；abs 元数据无 venue/acceptance；PDF 约25MB 未完整抓取/未全文审计；项目页 `https://zixin-ma.github.io/M2Gaze/`）；作者 Zixin Ma、Chengqing Bu、Mengxue Qu、Yan Fang、Yuyao Huang、Shijun Li、Yixin Yang、Yao Zhao*、Yunchao Wei*（Beijing Jiaotong University，*通讯）；公开 repo **`Zixin-Ma/M2Gaze` commit `e13cc1a72bdec229ab3cc3a9f9d3ba401c7998c0`**（2026-12-15，**无根 LICENSE**，GitHub API license null；README 数据集徽章 **Dataset License CC BY-NC 4.0** 非商业；数据集在 ModelScope `McCarthy/M2Gaze` 申请访问，**未下载**；M2GTE fold checkpoints **TODO after paper acceptance** 未发布；5 个冻结上游 backbone 未下载）；CPU 静态/benchmark archive/metrics 检查通过，无数据集/权重/torch/GPU/CARLA 运行（**未实测**训练/推理）。  
结论先行：M2Gaze 是**座舱+道路 10 同步视角多乘员 3D 注视目标估计合成数据集与基准**（cabin safety/DMS human-factors 感知；非 AD 规划器/CARLA 环境）。问题：跨视角注视目标估计需把乘员与近处座舱物体及远处道路目标联系到共享 3D 空间，但现有驾驶数据集主要聚焦司机，缺少同步 cabin–road 观测及多乘员直接 3D 注视目标标注。数据：**10 同步视角（4 座舱 + 6 外部/道路）**、每乘员直接记录的 gaze 方向/3D 目标位置及对应 2D 投影；**19,800 gaze events**、**24 occupant identities**、**11 target categories**（交通参与者、道路及周边、其他乘员、座舱部件）；60 runs/3 groups；**identity-disjoint 3 折基准**（每折 16 身份训练、8 留出身份 6,600 events 测试；group_01/02/03 对应 seeds17/18/19）；联合评估 **2D projection**（relative 2D error、in-frame rate IFR）与 **3D localization**（relative 3D error、valid 3D output rate OR、gaze angle）。**M2GTE 参考基线**：给定同步 RGB+相机标定，person/scene 模块生成表面候选；学习 selector 结合候选几何与可见视角外观选择 3D 目标并投影回各相机；guide 训练 AdamW batch64 lr3e-4 weight decay0.01 cosine decay grad clip1.0 epoch30 取最终 checkpoint；依赖 Linux NVIDIA GPU+CUDA12.8+C++17+Conda/venv，requirements torch>=2.5,<3（guide 安装 torch2.10/torchvision0.25 cu128）、numpy>=1.26,<3、scipy>=1.13、opencv-python-headless>=4.10、PyYAML>=6、filelock>=3.13；上游冻结模型 **UniGaze H/14 Joint、MoGe-3 ViT-L、DINOv3 ViT-S/16、SAM2.1 Hiera Tiny、Kornia LoFTR**（另有 face-alignment S3FD/FAN）；ray caster C++17 首次编译；`.venv-gaze` 用 timm0.3.2。论文/项目页结果（未实测）：**Table 1（3 identity-disjoint folds 合并 held-out identities）** **M2GTE Rel2D mean0.061/median0.040、IFR95.1%、Rel3D mean0.837/median0.197、OR99.9%、gaze angle mean6.148°/median3.654°**；MVGT 0.064/0.037、Rel3D1.116/0.435、angle7.632/3.749；Oracle0.046/0.026、Rel3D0.120/0.064、angle4.729/2.347；M2GTE 2D 误差与 MVGT 相近但 **median relative 3D error 低 54.7%**；其他基线 GazeTR 0.252/0.257、IFR25.8%、Rel3D1.038/0.961、angle24.003/21.054；GaT0.184/0.155、51.4%、2.133/0.805、14.915/12.798；3DGazeNet0.206/0.182、53.1%、1.205/0.863、14.803/12.807；UG-X0.264/0.257、43.4%、0.982/0.921；UG-J0.186/0.164、64.4%、1.182/0.787；UG-J+MinAng0.191/0.164、77.9%、1.590/0.795。**Table 4 3D 监督（3 seeds）** mean relative 3D error：single-view 2D **1.869** vs multi-view 2D **1.620** vs direct 3D **0.957**（direct 3D 较 multi-view 2D 降 **40.9%**，仅位置监督变化）。真实场景：MVGT mean normalized 2D error **0.162** vs Crossview-fine-tuned MVGT **0.180**；Look Both Ways (LBW) 用 M2Gaze driver examples 微调在 matched protocol 下 mean relative 2D error 降低 **23.4%**。代码级/CPU 检查：snapshot `code/` **70 文件/1.67MB**（全量 78 文件排除 8 张 webp 图）（commit e13cc1a）；**51 Python/8,426 行 AST 通过**；requirements/README/guides 核对；**无根 LICENSE**；README dataset badge CC BY-NC4.0、ModelScope 访问、TODO 发布三折 M2GTE checkpoints；gzip JSON **cameras.json.gz 19,800 keys（19,797 truthy）、predictions.json.gz 19,785 子集**，每组 cameras 6,600、saved 6,595/6,596/6,594（匹配 repo test expectations）；纯 numpy `benchmark/metrics.py` 导入测试 vector/distribution/score_view 基本用例通过；torch 未安装故 repo torch unittest 未跑；snapshot 无 .pt/.pth/.safetensors，无数据集图像/backbone/checkpoints/GPU/CARLA。guide 说明原 candidate/feature 文件不可得，full RGB training/eval 未验证，但 saved predictions 已对 Table1 验证（`evaluate.py --replay`）。局限/边界：无根 LICENSE、数据集 CC BY-NC4.0 非商业且 ModelScope 未下载、5 上游 backbone 与 M2GTE checkpoints 未下载/未发布、需 CUDA GPU+C++17+torch2.10 管线、原 candidate/feature 不可得；合成 cabin-road 10 视角基准非 AD 规划器/CARLA/S7 fixed-rig6V/S5 work-zone；无 6×2 waypoint。**S7/S5 车内 human-factors/多乘员 3D 注视基准与数据集 watchlist**（不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线）。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **M2Gaze: Multi-Occupant 3D Gaze Target Estimation Across Cabin and Road Views** |
| arXiv/状态 | **2612.20092v1**（2026-12-12；cs.CV；paper **arXiv nonexclusive-distrib 1.0**；abs 无 venue/acceptance；PDF 约25MB 未完整抓取） |
| 作者/单位 | Zixin Ma、Chengqing Bu、Mengxue Qu、Yan Fang、Yuyao Huang、Shijun Li、Yixin Yang、Yao Zhao*、Yunchao Wei*（Beijing Jiaotong University） |
| 代码/数据 | repo `Zixin-Ma/M2Gaze` commit `e13cc1a72bdec229ab3cc3a9f9d3ba401c7998c0`（2026-12-15，无根 LICENSE）；snapshot `code/` 70 文件/1.67MB（全量 78 文件排除 8 张 webp 图）；数据集 ModelScope `McCarthy/M2Gaze` **CC BY-NC 4.0 未下载**；5 上游 backbones 与 M2GTE 三折 checkpoints 未下载/未发布 |
| 依赖 | requirements torch>=2.5,<3、numpy>=1.26,<3、scipy>=1.13、opencv-python-headless>=4.10、PyYAML>=6、filelock>=3.13；guide CUDA12.8/C++17/Conda，torch2.10/torchvision0.25 cu128；UniGaze/MoGe/SAM2/Kornia LoFTR/face-alignment/DINOv3；无本地运行 |

---

## 2. 方法/结果（论文/项目页，未实测）

- **数据/基准/M2GTE/依赖**：见上（10 同步视角 4 cabin+6 road；19,800 events/24 identities/11 categories；3 identity-disjoint folds 16 train identities/6,600 held-out events；2D/3D joint benchmark；M2GTE candidate selector；CUDA/C++17 五 backbone）。
- **结果表**：

| 结果（论文/项目页，未实测） | 数值 | 说明 |
|---|---|---|
| Table 1 M2GTE vs MVGT vs Oracle（3 folds） | M2GTE Rel2D **0.061/0.040**、IFR95.1%、Rel3D **0.837/0.197**、OR99.9%、angle **6.148°/3.654°**；MVGT 0.064/0.037、Rel3D1.116/0.435、angle7.632/3.749；Oracle0.046/0.026、Rel3D0.120/0.064、angle4.729/2.347 | 2D 误差相近但 median relative 3D error 低 **54.7%**；其他基线 GazeTR0.252/0.257 IFR25.8 Rel3D1.038/0.961 angle24.003/21.054；GaT0.184/0.155 51.4 2.133/0.805 14.915/12.798；3DGazeNet0.206/0.182 53.1 1.205/0.863 14.803/12.807；UG-X0.264/0.257 43.4 0.982/0.921；UG-J0.186/0.164 64.4 1.182/0.787；UG-J+MinAng0.191/0.164 77.9 1.590/0.795 |
| Table 4 3D 监督（3 seeds） | single-view 2D 1.869；multi-view 2D 1.620；direct 3D **0.957** | 仅位置监督变化；direct 3D 较 multi-view 2D 降 **40.9%** mean relative 3D error |
| 真实场景 MVGT/LBW | MVGT mean normalized 2D error **0.162** vs MVGT-C **0.180**；LBW M2Gaze driver examples 微调 mean relative 2D error **−23.4%** vs continued LBW-only matched protocol | M2Gaze 作为额外训练数据适配真实驾驶 |
| 仓库 benchmark archive/metrics | cameras 19,800（19,797 truthy）、predictions19,785 子集；每组 6,600 cameras、saved 6,595/6,596/6,594；numpy metrics helpers basics pass | saved predictions 已对 Table1 验证（evaluate.py --replay）；guide 说明原 candidate/feature 文件不可得，full RGB training/eval 未验证 |
| 局限/边界 | 合成 10 视角 cabin+road gaze 数据集/基准；无根 LICENSE；数据集 CC BY-NC4.0 非商业 ModelScope 申请未下载；5 backbones/checkpoints 未下载/未发布；CUDA GPU+C++17+torch2.10 | 非 AD 规划器/动作/CARLA0.9.16闭环/S7 fixed-rig6V/S5 work-zone；无 6×2 waypoint |

---

## 3. 代码级审计/许可/边界

1. **可用性/CPU 检查**：repo commit `e13cc1a...`（2026-12-15，无根 LICENSE）；snapshot `code/` 70 文件/1.67MB（全量 78 文件排除 8 张 webp 图）；**51 Python/8,426 行 AST 通过**；requirements/README/guides 核对；archive counts/groups；numpy `benchmark/metrics.py` 基本函数测试；`test_m2gaze_contract.py` 通过并写 `cpu_check_output.txt`；torch 未安装故 torch tests 未跑；无 dataset/backbone/checkpoints/GPU/CARLA。
2. **许可**：paper arXiv nonexclusive-distrib 1.0；**repo 无根 LICENSE**；README 数据集徽章 **CC BY-NC 4.0（非商业）**；ModelScope 数据集访问申请未下载；5 冻结上游 backbone（UniGaze/MoGe/DINOv3/SAM2/Kornia LoFTR）与 face-alignment 条款独立未核验；M2GTE checkpoints 未发布。
3. **边界**：合成 cabin+road 10 视角多乘员 3D gaze 数据集/基准 + M2GTE selector，非 AD 规划器/动作/CARLA 闭环；无 S7 fixed-rig6V/S5 work-zone；无本地 GPU/推理/延迟测量；guide 原 candidate/feature 文件不可得。

---

## 4. 对 S7/S5 的判断

**S7/S5：车内 human-factors/多乘员 3D 注视基准与数据集 watchlist，不是部署候选/教师。**
- 可借鉴：① 同步 cabin(4)+road(6) 10 视角多乘员 3D gaze/2D projection 标注与 identity-disjoint 3 folds 基准；② 2D projection 与 3D localization 指标分开（相似 2D 误差下 3D 差异被揭示）；③ direct 3D vs multi-view 2D 监督对比（−40.9%）；④ MVGT real-scene/LBW adaptation 评估；⑤ M2GTE 候选几何+外观 selector 与 saved-prediction replay 审计思路。
- 不可直接用于 S7/S5：无根 LICENSE、数据集 CC BY-NC4.0 非商业未下载、上游 backbone/checkpoints 未下载；合成座舱/道路 gaze 基准非 AD 规划/控制/CARLA0.9.16闭环；需 CUDA GPU+C++17+torch2.10 管线，无 6×2 waypoint；无 S5 work-zone/LEAD；**不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线**。

---

## 5. CPU-only 校验

`experiments/ad_models/test_m2gaze_contract.py` 已运行通过（读 snapshot/论文/project-page/代码事实 + 51 Python AST + requirements/archive counts + numpy metrics helpers，CPU only，无 GPU/CARLA/数据集/权重）：

```text
OK: M2Gaze code-level/metadata/license contract check (CPU only).
  arXiv 2612.20092v1 (2026-12-12, cs.CV; arXiv nonexclusive-distrib 1.0; Beijing Jiaotong University; 9 authors; project page)
  repo Zixin-Ma/M2Gaze commit e13cc1a72bdec229ab3cc3a9f9d3ba401c7998c0 (2026-12-15); NO root LICENSE (GitHub API null); README dataset badge CC BY-NC 4.0 for ModelScope dataset not downloaded; M2GTE checkpoints TODO after acceptance; 5 upstream backbones not downloaded
  CPU checks: 70 files (full 78-file repo minus 8 webp images)/51 Python AST-pass 8,426 lines; requirements torch>=2.5/numpy/scipy/opencv>=4.10/PyYAML verified; cameras.json.gz 19,800 events (19,797 truthy) predictions.json.gz 19,785 subset groups 6,600 cameras each/saved 6,595/6,596/6,594; numpy metrics helpers vector/distribution/score_view tested; torch not installed so torch tests not run; no dataset/backbones/checkpoints/GPU/CARLA
  results (paper/project page): M2GTE Rel2D 0.061/0.040 IFR95.1%, Rel3D0.837/0.197 OR99.9%, angle6.148/3.654 deg vs MVGT0.064/0.037, Rel3D1.116/0.435 (54.7% lower median3D); direct3D rel3D0.957 vs multi-view2D1.620/single-view2D1.869 (-40.9%); MVGT real 2D error0.162 vs0.180; LBW adaptation -23.4%
  caveats synthetic 10-view cabin+road multi-occupant gaze dataset/benchmark not AD planner/CARLA; no root LICENSE/dataset CC BY-NC4.0 ModelScope/backbones/checkpoints not downloaded; CUDA GPU+C++17+torch2.10 pipeline; in-cabin human-factors gaze benchmark watchlist; not S7 fixed-rig6V/S5; 未实测
```

事实文件：`repos/ad_models/m2gaze/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md,commits.txt,cpu_check_output.txt,code/}`。

---

## 6. 证明了什么 / 没证明什么

### 证明

- arXiv 2612.20092v1、cs.CV、arXiv nonexclusive-distrib 1.0、作者/单位/项目页；
- repo commit e13cc1a、70 文件 snapshot（全量78文件减8 webp）/51 Python AST/8,426 行、无根 LICENSE、README CC BY-NC4.0/ModelScope/TODO checkpoints、archive counts/groups、numpy metrics helpers；
- M2GTE/MVGT/LBW 结果/3D 监督/局限与无 CARLA/S7/S5 边界。

### 没证明

- 数据集/backbone/M2GTE checkpoints 复现、full RGB prep/train/eval、torch tests、RTX/CUDA 训练推理、S7/S5 迁移；未实测。

---

## 7. 参考

- <https://arxiv.org/abs/2612.20092>
- <https://zixin-ma.github.io/M2Gaze/>
- <https://github.com/Zixin-Ma/M2Gaze>
- `repos/ad_models/m2gaze/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md,code/,cpu_check_output.txt}`
- `experiments/ad_models/test_m2gaze_contract.py`
