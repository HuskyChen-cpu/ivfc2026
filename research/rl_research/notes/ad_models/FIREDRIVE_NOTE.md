# FIRE-Drive：可行性锚点 + 风险评分 + 候选监督的端到端扩散规划（西安电子科技大学；NAVSIM-v1 91.5 PDMS ResNet34；Bench2Drive 220 路线 DS71.43/SR42.73%；代码 MIT；Git LFS 权重未下载；3 相机 b2d_mid+LiDAR+近远路线条件；diffusion-planner watchlist）

更新：2026-12-16  
来源：arXiv **2611.22297v1**（2026-11-17 06:54 UTC；cs.RO 主类+cs.AI；comments **12 页/8 图**；HTML 全文 5 编号表 I–V；paper **CC BY 4.0**；无 venue/journal reference）；作者 Qifeng Xie、Kai-Yuan Feng、Wenkang Wan、Yue Wu、Maoguo Gong、Kai Sheng（Xidian University；Key Laboratory of Collaborative Intelligence Systems, Ministry of Education, Xidian University）；GitHub **`Latte00/FIRE-drive`** commit **`af730e23739bef01eac6ca4ec786aca56ae1298a`**（2026-10-23；main；root **MIT**；tree 252 entries/207 blobs/9,363,620B raw；snapshot code/ 38 个选中文本/代码文件/854,141B + 6 根文件）；**未下载权重/数据/checkpoint**（两 checkpoint 仅 134B Git LFS 指针：257,014,380B / 257,059,798B）；无本地 CARLA/GPU/模型运行（**未实测**）。  
结论先行：FIRE-Drive 是 **基于 DiffusionDrive 的端到端扩散规划器**（NAVSIM v1 + Bench2Drive；非 S7 fixed-rig 6V/S5 work-zone）：主实验用 ResNet34 骨干，**64 个 ego 未来模式**、**2 层 diffusion decoder**、**1 步 lightweight refinement**、anchor 约束时域 **T_c=3**；针对噪声初始化/模式评估/监督质量，提出三个统一目标下的改动：① **动态可行锚点初始化**：用短时域语义可行驶性 + ego 运动可达性定义可行域并投影约束 anchor；② **mode-conditioned BEV risk context/scorer**：候选轨迹专属查询提取局部 BEV 风险证据（风险偏置/监督、障碍/越界/行人/静态权重、时间衰减），融合进打分分支区分几何相近但安全/交互风险/进度不同的模式；③ **高质量缓存候选监督 + 轻量 refinement**：缓存参考候选池经有效性/几何/严格大于 GT 过滤（**103,288 训练场景；48.98% 至少 1 个有效候选；51.02% 跳过候选监督**；无合格候选时保留 GT 监督）。结果（论文 HTML/README，未实测）：**NAVSIM v1 navtest Table I** FIRE-Drive ResNet34 NC98.9 / DAC97.5 / EP87.6 / TTC95.8 / C100 / **PDMS91.5** vs DiffusionDriveV2 98.3/97.9/87.5/94.8/99.9/91.2、DriveSuprim 97.8/97.3/86.7/93.6/100/89.9、ResAD 98.0/97.5/83.3/94.1/100/88.8、DIVER 98.5/96.5/82.6/94.9/100/88.3、DiffusionDrive 98.2/96.2/82.2/94.7/100/88.1、Hydra-MDP++ 97.6/96.0/80.4/93.1/100/86.6、human 100/100/87.5/100/99.9/94.8。**Bench2Drive 220 路线 Table II**：**FIRE-Drive DS71.43 / SR42.73%** vs SoAD70.47/41.36、DIVER68.90/36.75、Diffusion-Phy67.49/36.51、SafeDrive66.77/42.40、DriveAdapter64.22/33.08、DriveTransformer-L63.46/35.01、WoTE61.71/31.36、UniAD-Base45.81/16.36、VAD42.35/15.00；论文注明各方法训练数据/传感器/导航输入/辅助监督不同，属系统级文献对比非匹配重训。**Table III 渐进消融**：DiffusionDrive 88.1 → feasible anchors 89.0 → +candidate supervision 90.3 → +risk-aware scoring 91.3 → +refinement 91.5；**Table IV** full91.5 vs w/o anchor constraint91.1、w/o mode risk context90.7；**Table V 匹配输入 scorer 消融**（重训 scorer，91.0 为独立条件）：Full91.0 vs w/o bias+risk supervision90.4、w/o risk context90.3。**代码级/仓库审计**：repo root **MIT**，Copyright 2024 HUST Vision Lab + 2026 Anonymous Authors；README 说明基于官方 DiffusionDrive baseline；tree 252 entries/207 blobs；**两检查点 `FireDrive_riskattn64_single_gpu-915.ckpt`（size 257,014,380B）与 `firedrive_b2d_navigation.ckpt`（257,059,798B）均为 134B Git LFS 指针，未下载**；`assets/kmeans_navsim_traj_20.npy`（2,688B anchor 文件）和 logo 未纳入快照；无数据/权重下载；snapshot 选 38 个核心文本/代码文件/854,141B（24 Python/18,637 行，AST 全部通过；3 个 YAML safe_load 通过；配置断言 + 静态 B2D/agent/navigation/controller/sensor-contract 检查通过），`test_firedrive_contract.py` 通过；无 torch/CUDA/NAVSIM/Bench2Drive/CARLA/数据。**代码级 B2D 契约**：docs/b2d.md + `scripts/b2d/evaluate.sh` + `b2d/base_agent.py` 显示 **CARLA 0.9.15 + Bench2Drive + Bench2DriveZoo/team_code**、默认 `bench2drive220.xml`、Epic 渲染；**3 路 RGB 相机** CAM_FRONT(0.80,0,1.60,yaw0)、CAM_FRONT_LEFT(0.27,-0.55,1.60,yaw-55)、CAM_FRONT_RIGHT(0.27,+0.55,1.60,yaw+55)，FOV70，scale0.64→1024×576，`b2d_mid` 拼接（side crop/overlap0.30/0.17，JPEG20），拼接后 resize **1024×256**；IMU(-1.4,0,0,tick0.05)/GPS(-1.4,0,0,tick0.01)/SPEED20Hz；`LIDAR_TOP`(0,0,2.0,range64, rotation10Hz, 600k points/s, tick0.05) 两帧运动补偿半圈扫描，front_left 坐标，z_offset2.0/min_z0.2/max_z100，histogram；**near/far 路线点**（scale30m/80m、clip2.0、gate_bias1.0）以 `tp_near/tp_far` + validity 经 `b2d_navigation.py` 门控残差注入 status_encoding（`b2d_navigation_enable/require_features` 开启，缺缓存特征报错；`firedrive_b2d_agent.py` 严格加载权重 `strict=True`，独立 2/50 采样 RoutePlanner 不改变 legacy PID 50m planner）；**AutoMoT-style trajectory-only 控制器**（PAD→front_left 转换，steer_sign=-1.0，route target 仅兼容接口不替代轨迹转向目标）；训练脚本 `train+val` 全量训练并监控 val（文档明确非 held-out validation protocol）。**局限/边界**：仅短时域 T_c=3 anchor 约束，完整时域可行性仍依赖解码/选择；单帧输入限制时序建模；辅助候选池仅覆盖部分行为（尤其被超越/紧急避让）；B2D 3 相机 b2d_mid + LiDAR + near/far 路线条件 + trajectory-only 控制器，CARLA0.9.15/220 路线，非 S7 fixed-rig 6V+5radar/非 0.0.4 protocol；LFS 权重未下载；无本地 CARLA/GPU。**S7/S5 扩散规划器/风险评分/候选监督 watchlist**（可借鉴可行锚点投影、候选专属风险证据 scorer、缓存高质量候选监督与匹配输入消融；代码 MIT 可继续静态/后续 CPU 适配，但传感器/协议与 S7/S5 不匹配，不是 S7 6V 部署候选或 S5 教师，不改 S7 顺序/SafeDriveVLA fallback/S5 LEAD/CaRL 教师路线）。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **FIRE-Drive: Feasibility-Informed Risk Evaluation for End-to-End Diffusion Planning** |
| arXiv/状态 | **2611.22297v1**（2026-11-17；cs.RO 主类+cs.AI；comments 12 页/8 图；HTML 5 编号表 I–V；PDF 17,278KB 未下载、页数未本地核验；paper **CC BY 4.0**；无 venue/journal ref） |
| 作者/单位 | Qifeng Xie、Kai-Yuan Feng、Wenkang Wan、Yue Wu、Maoguo Gong、Kai Sheng（Xidian University；Key Laboratory of Collaborative Intelligence Systems, Ministry of Education, Xidian University） |
| 仓库/许可 | GitHub `Latte00/FIRE-drive` commit `af730e23739bef01eac6ca4ec786aca56ae1298a`（2026-10-23；main；root **MIT**）；tree 252 entries/207 blobs/9,363,620B raw；snapshot code/38 文件/854,141B + 6 根文件；两 checkpoint 为 134B Git LFS 指针（257,014,380B/257,059,798B）未下载；无数据/权重下载 |
| 方法/数据 | DiffusionDrive-based；ResNet34；64 模式；2 层 diffusion decoder；1 refinement；T_c=3；动态可行 anchor；mode BEV risk context/scorer；缓存候选监督（103,288 场景/48.98% 有效/51.02% 跳过）；NAVSIM v1 + Bench2Drive CARLA0.9.15/220 路线；B2D 3 相机 b2d_mid+LiDAR+near/far route+AutoMoT 控制器 |
| 本地校验 | `test_firedrive_contract.py`：24 Python/18,637 行 AST 通过；3 YAML safe_load；B2D config/静态代码/传感器契约检查通过；无 torch/CUDA/CARLA/数据/权重运行 |

---

## 2. 方法/结果（论文 HTML/README，未实测）

- **方法**：见上（动态可行 anchor、mode risk context/scorer、缓存候选监督+轻量 refinement；B2D navigation 条件）。
- **关键结果**：

| 结果（未实测） | 数值/内容 | 说明 |
|---|---|---|
| Table I NAVSIM-v1 navtest | FIRE-Drive ResNet34 98.9/97.5/87.6/95.8/100/**91.5** PDMS vs DiffusionDriveV2 98.3/97.9/87.5/94.8/99.9/91.2、DriveSuprim89.9、ResAD88.8、DIVER88.3、DiffusionDrive88.1、Hydra-MDP++86.6、human94.8 | NC/DAC/EP/TTC/C/PDMS |
| Table II Bench2Drive | **FIRE-Drive 71.43 DS / 42.73% SR** vs SoAD70.47/41.36、DIVER68.90/36.75、Diffusion-Phy67.49/36.51、SafeDrive66.77/42.40、DriveAdapter64.22/33.08、DriveTransformer-L63.46/35.01、WoTE61.71/31.36、UniAD45.81/16.36、VAD42.35/15.00 | 220 路线 CARLA0.9.15；系统级文献对比非匹配重训 |
| Table III/IV/V | 渐进 88.1→89.0→90.3→91.3→91.5；full vs w/o anchor91.1、w/o risk context90.7；匹配 scorer Full91.0 vs 90.4/90.3 | 各消融条件独立；候选统计 103,288/48.98%/51.02% |
| 代码/B2D 契约 | 3 相机 FOV70 scale.64=1024×576→b2d_mid 1024×256；IMU/GPS/SPEED；LiDAR_TOP range64/10Hz/600k 两点云半圈/accum2 motion-comp；near/far 30/80m clip2 gate1；AutoMoT trajectory-only；CARLA0.9.15 bench2drive220.xml；train+val recipe | 非 S7 6V/B2D0.0.4/S5 |
| 局限/许可 | 短时域 T_c=3；单帧时序受限；候选池子集；B2D 3 相机/LiDAR/路线条件；LFS 权重未下载；paper CC BY 4.0/repo MIT；无本地运行 | 未实测 |

---

## 3. 代码级审计/许可/边界

1. **可用性/许可**：GitHub `Latte00/FIRE-drive` MIT（Copyright 2024 HUST Vision Lab + 2026 Anonymous Authors）；基于官方 DiffusionDrive；外部 NAVSIM/OpenScene/NAVSIM-v2/Bench2Drive/Bench2DriveZoo/team_code/CARLA0.9.15/nuPlan/PyTorch/Hydra 条款独立；checkpoint 为 134B Git LFS 指针未下载；snapshot 根 6 文件 + code/ 38 选中文本/代码文件/854,141B（无图片/切片/权重/数据/checkpoint）；`test_firedrive_contract.py` 通过；无本地 GPU/CARLA。
2. **代码级检查**：24 Python/18,637 行 AST 全通过；3 YAML safe_load 通过；配置断言（64 模式/2 decoder/1 refinement/time_horizon3 interval.5/history4/future10/b2d_navigation_enable+require_features/near30 far80 clip2 gate1/split trainval/batch32/max_epochs60/gpu/device1/32-true/accum2/lr2e-4/checkpoint monitor val）；`b2d_navigation.py` 6 维输入编码器/门控 sigmoid/clip±2/missing-cache KeyError/validity OR；`firedrive_b2d_agent.py` 2/50 downsample RoutePlanner、tp_near/far/valid、strict=True、front_left 转换；`motion_agent.py` 强制 b2d_mid/histogram/front_left/accum2；`base_agent.py` 3 相机/IMU/GPS/SPEED/LIDAR_TOP 参数；`controller.py` AutoMoT trajectory-only；`transfuser_model_v2.py`/`config.py` navigation 注入；`evaluate.sh`/`docs/b2d.md` CARLA0.9.15/Epic/bench2drive220/传感器/训练+val 非 held-out。
3. **边界**：3 相机 `b2d_mid` panorama + histogram front-left LiDAR + near/far route + trajectory-only 控制器（CARLA0.9.15/Bench2Drive 220）；非 S7 fixed-rig 6V+1LiDAR+5radar/非 0.0.4 protocol/非 S5 work-zone/LEAD；不能直接部署；单帧/T_c=3 和候选池局限见论文。

---

## 4. 对 S7/S5 的判断

**S7/S5：扩散规划器/风险评分/候选监督 watchlist，不是部署候选/教师。**
- 可借鉴：① 短时域语义可行驶性+ego 可达性投影 anchor，避免噪声初始化不可行 proposal；② 候选专属 BEV 风险上下文/偏置/监督进入 scorer，区分几何相近模式；③ 缓存高质量候选做辅助监督+轻量 refinement，并报告 48.98%/51.02% 有效候选真实比例；④ 匹配输入的重训 scorer 对照；⑤ 公开 MIT 代码和 B2D navigation agent/config/docs，可后续静态适配。
- 不可直接用于 S7/S5：B2D 仅 CARLA0.9.15/220 路线、3 相机 b2d_mid+LiDAR+near/far route、AutoMoT controller；权重仅 LFS 指针未下载；非 S7 fixed-rig 6V/5radar、非 B2D0.0.4、非 S5 work-zone/LEAD；不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线。

---

## 5. CPU-only 校验

`experiments/ad_models/test_firedrive_contract.py` 已运行通过（CPU-only 读 snapshot/论文 HTML/元数据/代码静态检查，无代码执行/模型/权重/数据/CARLA/GPU）：

```text
OK: FIRE-Drive paper/HTML/code metadata/license/static contract check (CPU only).
  arXiv 2611.22297v1 (2026-11-17, cs.RO/cs.AI, comments 12 pages/8 figures; HTML 5 tables I-V; PDF 17,278KB not downloaded; paper CC BY 4.0; no venue/journal ref; Xidian University/Key Laboratory of Collaborative Intelligence Systems)
  repo Latte00/FIRE-drive commit af730e23739bef01eac6ca4ec786aca56ae1298a (2026-10-23; main; root MIT LICENSE Copyright 2024 HUST Vision Lab + 2026 Anonymous Authors); tree 252 entries/207 blobs/9,363,620B raw; snapshot code/ 38 selected text/code files/854,141B (24 Python/18,637 lines) + 6 root files; checkpoints are 134B Git-LFS pointers (257,014,380B/257,059,798B) not downloaded; no datasets/weights/images
  method: DiffusionDrive-based E2E diffusion planner (ResNet34; 64 ego modes; 2-layer decoder; 1 refinement; T_c=3): feasible dynamic anchor initialization (semantic drivability + ego reachability), mode-conditioned BEV risk context/scorer risk bias/supervision, cached high-quality candidate supervision (103,288 scenes; 48.98% effective/51.02% skip; validity+geometry+>GT filters) and lightweight refinement
  results (paper HTML/README, 未实测): NAVSIM-v1 navtest NC98.9/DAC97.5/EP87.6/TTC95.8/C100/PDMS91.5 vs DiffusionDriveV2 91.2/DriveSuprim89.9/DiffusionDrive88.1; Bench2Drive 220 routes DS71.43/SR42.73% vs SoAD70.47/41.36/DIVER68.90/36.75/Diffusion-Phy67.49/36.51/SafeDrive66.77/42.40; Table3 ablation 88.1->89.0->90.3->91.3->91.5; Table4 w/o anchor91.1/w/o risk90.7; Table5 matched scorer91.0 vs90.4/90.3
  B2D code contract: CARLA0.9.15+Bench2Drive+Bench2DriveZoo; default bench2drive220.xml; Epic; 3 cams CAM_FRONT(0.80,0,1.60,yaw0)/CAM_FRONT_LEFT(0.27,-0.55,1.60,yaw-55)/CAM_FRONT_RIGHT(0.27,+0.55,1.60,yaw+55) FOV70 scale0.64=1024x576; b2d_mid stitch side crop/overlap .30/.17 JPEG20->1024x256; IMU(-1.4,0,0,tick.05)/GPS(-1.4,0,0,tick.01)/SPEED20Hz; LiDAR_TOP(0,0,2.0,range64,rot10,600k pts/s,tick.05) 2 motion-compensated half-scans front_left histogram zoff2/minz.2/maxz100; near/far route points 30m/80m clip2.0 gateBias1.0; AutoMoT-style trajectory-only controller; train+val recipe/val monitor not held-out
  CPU checks: 24 Python/18,637 lines AST-pass; 3 YAML safe_load pass (b2d training + hydra + 81 overrides); config/static B2D navigation/model/sensor/controller/eval-script/docs/README/LFS-attribute checks pass; no torch/CUDA/NAVSIM/Bench2Drive/CARLA/datasets/weights
  caveats: 3-camera b2d_mid not S7 fixed-rig 6V+5radar; B2D 220 not 0.0.4; LFS weights not downloaded; train+val recipe; single-frame/short-horizon T_c=3/candidate subset limits; planner risk/supervision watchlist; not S7/S5; 未实测
```

事实文件：`repos/ad_models/firedrive/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md,commits.txt,cpu_check_output.txt,code/...}`。

---

## 6. 证明了什么 / 没证明什么

### 证明

- arXiv 2611.22297v1、cs.RO/cs.AI、2026-11-17、comments 12 页/8 图、HTML 5 表 I–V、paper CC BY 4.0；Xidian University；
- repo `Latte00/FIRE-drive` commit af730e2、MIT LICENSE、252 entries/207 blobs、两 LFS checkpoint 指针及大小、snapshot 38 文件/854,141B；
- 24 Python/18,637 行 AST、3 YAML safe_load、B2D 配置与代码级传感器/navigation/controller 契约、B2D 3 相机 b2d_mid 1024×256+LiDAR+near/far route、train+val 非 held-out；
- 方法/Table I–V/候选统计/局限与 watchlist 边界；未实测。

### 没证明

- 模型/权重/LFS checkpoint 加载与推理性能；NAVSIM/OpenScene/Bench2Drive/CARLA0.9.15 闭环与 Table I–V 复现；B2D 传感器/控制器在真实 CARLA 运行；S7 fixed-rig 6V/B2D0.0.4/S5 迁移；PDF 页面/复现实验。**未实测**。

---

## 7. 参考

- <https://arxiv.org/abs/2611.22297>
- <https://arxiv.org/html/2611.22297>
- <https://github.com/Latte00/FIRE-drive>
- `repos/ad_models/firedrive/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md,commits.txt,cpu_check_output.txt,code/}`
- `experiments/ad_models/test_firedrive_contract.py`
