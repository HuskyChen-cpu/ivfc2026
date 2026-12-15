# BridgeSim：MetaDrive/ScenarioNet 跨模拟器闭环平台 + OL-CL gap/TTA；NavHard 421 场景；非 CARLA/S7；repo 无根 LICENSE、README Apache vs setup MIT；TTA/adversarial 文档与代码不一致

更新：2026-12-15  
来源：arXiv **2604.10856v1**（2026-04-12，26 页；cs.RO；**CoRL 2026 accepted**；paper **CC BY-NC-SA 4.0**；UCLA/UCSD/Qualcomm）、论文 PDF、GitHub `VAIL-UCLA/BridgeSim` commit `d8495aff`（2026-11-21，58 stars/2 forks/2,440 blobs）raw/contents/tree 审计。只读/CPU；**无 HF 权重（API 超时未核）、无本地 MetaDrive/GPU/CARLA 运行**。  
结论先行：BridgeSim 是**非 CARLA** 的跨模拟器端到端驾驶闭环评测平台，基于 **MetaDrive + ScenarioNet**，把 NAVSIM/NavHard、Bench2Drive、nuScenes、Waymo 日志转成统一 ScenarioNet 场景，在 10Hz MetaDrive 中做 open-loop/closed-loop 评测；内置 UniAD/VAD/TCP/RAP/LEAD/DiffusionDrive/V2/DrivoR/Transfuser/LTF/OpenPilot/Alpamayo adapter 与可选 runtime ray/point-cloud LiDAR。论文核心论点：OL→CL gap 来自（1）observational domain shift（可适配）与（2）objective mismatch（主因：OL 策略学到有偏 Q 估计器，忽视反应式闭环与时间一致性）；提出 **TTA**：flow-matching observational calibrator + truncated Q-value estimator（只信规划时域 H，`Qhat=R_k+γ^k E[V(s_t+k)]−γ^H E[V(s_t+H)]`）+ adaptive replan（保留已校验旧计划剩余段，除非新候选在共享时域严格更高）。数据规模：**NavHard 421 / WOMD 400 / nuScenes 143** 场景；论文 NavHard rr5、8s（Table 4）：UniAD 31.00/57.55、VAD 26.25/57.60、DiffusionDrive 43.29/69.70、DDv2 29.81/62.01、RAP 52.08/72.41、LEAD 26.34/54.02、TransFuser 41.46/68.17、LTF 50.10/69.29、DrivoR 42.79/66.54、OpenPilot 64.75/79.50、Alpamayo-R1 37.78/64.69、Human 91.14/91.96；**TTA DiffusionDrive 67.84/79.77（+24.55 DS）、TTA DDv2 61.46/76.86（+31.65）、TTA RAP 80.92/91.68（+28.84）**。反应式 Table 2：IDM TTA 分别 +17.4/+22.0/+19.1 DS（62.68/53.96/79.07）；Safety-Critical +16.3/+19.5/+14.1（55.02/47.64/65.94）。**代码审计关键发现**：repo 无根 LICENSE（GitHub API null），但 README 说 Apache-2.0、setup.py classifier 说 MIT、nested Bench2Drive 是 **CC BY-NC-ND 4.0**、paper CC BY-NC-SA，许可冲突；`docs/TTA_module.md` 仅 74B 占位、README 未勾选 TTA/adversarial，但实际存在 `TTAScorer`（`--trajectory-scorer tta`；plan continuity + 未来 agent 线性外推碰撞评分 + discounted EPDMS-like 分数，**不是论文 Eq.6 的字面 truncated Q 学习器**）和 flow-matching BEV calibrator 代码（`--enable-bev-calibrator`，权重外部）；CLI/EnvironmentManager traffic mode 只有 `no_traffic/log_replay/IDM`，adversarial 是 vendored ADV-BMT 离线场景扰动脚本，不是运行时模式；BaseAdapter 默认 6 相机 1600×900 FOV70/110 + third-person，但 EnvironmentManager 只创建单一 900×900 RGBCamera、capture 只 setFov 不设 width/height，靠 adapter crop/resize；可选 LiDAR 是 2D ray / depth point cloud，**无 radar**。依赖重（mdsn Python3.9 + torch2.7.1+cu118 + numpy2.0.2 + nuplan_devkit + Panda3D headless OpenGL；b2d Python3.8 + torch2.4.1+cu118），GPU/外部数据/权重必需；只有 1 个顶层单测 `test_ego_progress_normalization.py`。**S7 非可部署/非 CARLA 替代**：无 fixed-rig 6V 标定/FOV、无 5-radar、无 work-zone/S5、无法运行 S7 agent/controller/CARLA 官方评测、许可阻塞提交；只进**OL-CL 诊断平台 + TTA/BEV 校准 + 长时域/反应式评测**环境/方法 watchlist。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **BridgeSim: Unveiling the OL-CL Gap in End-to-End Autonomous Driving** |
| arXiv/状态 | **2604.10856v1**（Submitted 2026-04-12；26 页；cs.RO）；repo citation **CoRL 2026**（10th Annual Conference on Robot Learning，OpenReview `YnMZwXZ68A`）；project page `https://vail-ucla.github.io/BridgeSim/` |
| 许可 | paper **CC BY-NC-SA 4.0**；repo GitHub API license **null**、**无根 LICENSE**；README 写 Apache-2.0 vs `setup.py` classifier MIT；nested `metadrive/LICENSE.txt` Apache-2.0；nested `bridgesim/modelzoo/bench2drive/LICENSE` **CC BY-NC-ND 4.0**；Alpamayo 为外部 git submodule；模型权重沿用各自原许可 |
| 作者/单位 | Seth Z. Zhao*, Luobin Wang*, Hongwei Ruan, Yuxin Bao, Yilan Chen, Ziyang Leng, Abhijit Ravichandran, Honglin He, Zewei Zhou, Xu Han, Abhishek Peri, Zhiyu Huang, Pranav Desai, Henrik Christensen, Jiaqi Ma†, Bolei Zhou†；UCLA / UCSD / Qualcomm |
| 代码/仓库 | `https://github.com/VAIL-UCLA/BridgeSim`，commit `d8495aff826080d4343d4d7b33e41cd6ce27f24f`（2026-11-21 “update README”；创建 2026-02-03，push 2026-11-21），GitHub size 69,193 KB，**2,440 blobs / 107.4 MB tree bytes**，58 stars/2 forks |
| 权重/数据 | repo 无大权重文件；README/docs 指向 **Hugging Face `sethzhao506ucla/BridgeSim`**（`huggingface-cli download ...`）；HF API 超时/未核、未下载；数据需原始 NavSIM/B2D/nuScenes/Waymo + 转换 |

---

## 2. 平台/方法

- **仿真平台**：基于 **MetaDrive + ScenarioNet**（vendored），非 CARLA；`EnvironmentManager` 用 `ScenarioEnv` 加载转换后的 scenario；sim dt=0.1s（10Hz）；open_loop（ego 跟随 GT，测规划）与 closed_loop（模型控制 ego）；Pure Pursuit/PID 跟踪；`--replan-rate` 默认 1，论文 NavHard 表用 **rr=5（2Hz）**、**8s horizon**，长时域研究 4/8/12/16s；`--ego-replay-frames` 初始日志 replay warm-up（README 建议 20）。
- **场景转换/规模**：OpenScene/NavSIM 过滤器（navhard_two_stage / navtest）、Bench2Drive、nuScenes、Waymo converters → `ScenarioDescription`（矢量化地图、objects tracks 10Hz 插值、dynamic traffic lights、right-handed 局部 anchor 坐标）；论文附录：**BridgeSim-NavHard 421**（nuPlan 2Hz→10Hz）、**WOMD 400**（9s 10Hz）、**nuScenes 143**（2Hz，MetaDrive 10Hz 渲染每 5 步采样）。
- **交通模式**：`EnvironmentManager.TrafficMode` 与 CLI `--traffic-mode` choices 只有 `no_traffic`、`log_replay`、`IDM`；`docs/evaluation.md`/README 同样列三种。Adversarial/Safety-Critical 评测由 vendored **ADV-BMT** 离线扰动生成 adversarial scenarios（`ADV-BMT/scripts/...`，docs/data_preparation），**无运行时 adversarial traffic mode**；README 该项未勾选。
- **传感器**：MetaDrive 渲染合成图像。BaseAdapter 默认 6 相机 1600×900 FOV 70（front/side）/110（back）+ third-person 900×900（UniAD/VAD/LEAD/TCP）；DiffusionDrive/V2/LTF/Transfuser 用 3 个 NAVSIM 相机 stitched 后裁到 1024×256；DrivoR 4/8 相机；RAP 相机参数来自配置（1920×1120 等）。`EnvironmentManager` 实际只建一个 `RGBCamera, 900, 900`；`base_evaluator.perceive` 读取 adapter camera configs 仅 `sensor.lens.setFov` 后 `sensor.perceive(...)`，**不使用 config width/height**，由 adapter 自行 crop/resize。可选 runtime LiDAR：`ray_lidar`（2D 物理射线，默认 720 lasers/50m，文档表）与 `point_cloud_lidar`（深度相机 xyz 网格 200×64、FOV90）；**无 radar**。与 S7 fixed-rig（6V 1600×900 不同 FOV + 1 LiDAR + 5 radar）不同，且是合成渲染非 CARLA。
- **OL-CL 分解**：observational domain shift（源/目标观测通道引起 latent 分布差异，可用 flow matching 等适配恢复）+ **objective mismatch**（OL 目标 J_OL≈J_H 强制 exec horizon k=H，忽视闭环反应式/执行时域；OL 策略 Q 估计有偏，忽略反应性与时间一致性）。
- **TTA（论文）**：
  1. **Observational calibrator**：flow-matching transport `g: Z→Z` 对齐 source/target latent 特征分布，multi-objective loss（encoder loss/contrastive/KL 等，附录 C.1）；论文用 fixed sampling steps 的 flow matching 网络。
  2. **Truncated Q-value**：`Qhat^π(s_t,a_t) = R_k(s_t,a_t) + γ^k E[V^π(s_{t+k})] − γ^H E[V^π(s_{t+H})]`，只信规划时域 H 内，消去无穷尾；在候选轨迹集中选最大 Qhat。
  3. **Adaptive replan**：将上次选中未执行余段空间变换到当前 ego 系 `a_rem`，与每个新候选共享 `(H−k)` 前缀比较 Qhat；若旧余段 Qhat ≥ 所有新候选则保留旧计划，否则选新候选 argmax。
- **评测指标**：BridgeSim DS（EPDMS×RC 复合；EPDMS 子项 NC/DAC/DDC/TLC/TTC/LK/HC/EC）；开环用 EPDMS/minADE/ADE 做相关性分析。

---

## 3. 结果（论文报告，未复现）

| 项 | 结果 |
|---|---|
| **NavHard log-replay，rr=5，8s（Table 4）** | Human **91.14 DS / 91.96 EPDMS / 98.86 RC**；UniAD(B2D) 31.00/57.55/55.25；VAD(B2D) 26.25/57.60/46.76；DiffusionDrive(NAVSIM) 43.29/69.70/61.30；DiffusionDriveV2 29.81/62.01/45.85；RAP 52.08/72.41/70.74；LEAD 26.34/54.02/47.42；TransFuser 41.46/68.17/61.28；LTF 50.10/69.29/70.64；DrivoR 42.79/66.54/64.66；OpenPilot 64.75/79.50/82.21；Alpamayo-R1 37.78/64.69/59.65 |
| **TTA（Table 4）** | TTA(DiffusionDrive) **67.84 DS / 79.77 EPDMS / 82.54 RC（+24.55 DS）**；TTA(DDv2) **61.46 / 76.86 / 77.86（+31.65）**；TTA(RAP) **80.92 / 91.68 / 87.06（+28.84）**；但 HC/EC 部分下降（如 TTA DD HC36.18 vs 基线 91.64、EC33.72 vs 39.02） |
| **Reactive Table 2（IDM）** | 基线 DiffusionDrive 45.30/72.95、DDv2 31.94/65.43、RAP 60.02/76.85 → TTA **62.68 (+17.4)/84.36、53.96 (+22.0)/77.47、79.07 (+19.1)/90.92**（DS+EPDMS） |
| **Reactive Table 2（Safety-Critical）** | 基线 38.68/68.16、28.17/61.45、51.83/70.88 → TTA **55.02 (+16.3)/78.95、47.64 (+19.5)/71.66、65.94 (+14.1)/82.01** |
| **长时域/未见过场景/scaling** | Fig3：T=80 下最优执行 vs 固定 k 前缀；OL（learned Q）vs CL（GT EPDMS 近似无偏价值）在 T=40/80/120/160 差异；OL-CL Pearson 相关性随时域衰减；Fig5：log-replay NavHard 4/8/12/16s 上 TTA 减缓衰减，unseen nuScenes/WOMD 有提升（图/正文，无完整数值表） |

**README 与论文数值 caveat**：repo README leaderboard 表把 LEAD 写成 **55.61 DS / 71.49 EPDMS / 76.93 RC**（论文 Table 4 为 26.34/54.02/47.42），且不列 TTA 行；可能为后续 checkpoint/配置更新，但未在 commit/README 说明。引用时须固定 commit/表版本，不能混用。

---

## 4. 代码级/仓库/许可/环境审计

1. **TTA 代码存在但与论文/文档不完全一致**：`docs/TTA_module.md` 仅 74 字节占位；README 未勾选“Implementation of TTA module”；但 `bridgesim/evaluation/scorers/TTA_scorer.py` 实际存在（41KB），`unified_evaluator.py` 的 `--trajectory-scorer tta` 创建 `TTAScorer`，接入 DiffusionDrive/V2、RAP、DrivoR、Alpamayo：
   - 实现 **plan continuity**：保留上一最优轨迹剩余段，在当前位置重新投影/打分；若剩余 `<2×K` waypoints 强制切换，否则旧计划 reward ≥ 新最优则保留；
   - 实现 **未来 agent 线性外推**的碰撞/TTC 评分（`gamma=0.99` 折扣），分数 `(COL×DAC×DDC×TLC)×(5×EP+2×LK+2×HC+2×EC)/11`，EP 按共享 progress norm 归一化；
   - **没有论文 Eq.6 的字面 truncated Q 公式/学习 V/Q 网络**；TTAScorer 是手工 EPDMS-like heuristic，不能等同于论文理论 TTA；论文 TTA 的观测校准部分由独立 **BEV flow-matching calibrator** 提供（`bridgesim/evaluation/features/bev_calibrator.py` + `calibration/flow_matching_model.py`，`--enable-bev-calibrator`；UniAD/VAD 256ch/200×200，DiffusionDrive/V2/Transfuser 512ch/8×8，需 `--bev-calibrator-checkpoint`，默认内置路径 + HF 权重外部未核）。`docs/evaluation.md`/evaluation README 还写 flow matching “not implemented yet”，已过时。
2. **Traffic/adversarial 代码缺口**：`unified_evaluator.py` `--traffic-mode` choices 与 `environment_manager.py` `TrafficMode` 只有 `no_traffic/log_replay/IDM`；`_get_reactive_traffic_setting` 对未知模式抛错。README 表未勾选 adversarial；论文 Table1 宣称支持 Adversarial、Table2 报告 Safety-Critical 模式。repo 带 `ADV-BMT/` 离线生成脚本（docs/data_preparation 说明 perturb trajectory 后运行），但**不能通过 CLI 直接选 adversarial 模式**；Safety-Critical 结果复现需要先自行用 ADV-BMT 生成场景。
3. **许可冲突**：GitHub API license **null**，tree 中无根 LICENSE；README 明确“Apache License 2.0”但 `setup.py` `classifiers` 写 “License :: OSI Approved :: MIT License”；nested `bridgesim/modelzoo/bench2drive/LICENSE` 是 **CC BY-NC-ND 4.0**；`metadrive/LICENSE.txt` Apache-2.0；Alpamayo 是外部 submodule；论文 CC BY-NC-SA 4.0；HF 权重可能受原模型许可约束（HF 页面未核）。提交/再分发/商用需澄清，保守按 NC 处理。
4. **只有 1 个顶层测试**：tree 中 `tests/` 仅 `test_ego_progress_normalization.py`（10KB）；其余 “test*.py” 多是 vendored MetaDrive/Bench2Drive 模型内部脚本；无统一评测/TTA/校准的成套单测；本机无法导入运行重环境（未测）。
5. **依赖与运行门槛**：`mdsn.yml` Python 3.9、torch 2.7.1+cu118、torchvision 0.22.1+cu118、numpy 2.0.2、cupy-cuda11x、nuplan_devkit、diffusers 0.36.0、hydra 1.3.2、gymnasium 1.1.1；`b2d.yml` Python 3.8、torch 2.4.1+cu118、torchvision 0.19.1+cu118；需 CUDA GPU 与 Panda3D offscreen OpenGL；docs QA 要手动建 `/usr/lib/dri/swrast_dri.so` 链接与 `libstdc++.so.6.0.30` 修补、Panda3D model-path；repo 69MB + 外部原始数据/转换场景/HF 权重，无本地安装/运行、无 VRAM/延迟/吞吐实测。
6. **传感器/相机实现 caveat**：BaseAdapter `get_camera_configs` 声明 6 相机 width1600/height900 等，但 `EnvironmentManager` 只创建 `RGBCamera 900,900`，`perceive()` 只 `sensor.lens.setFov(...)` 不传 width/height，实际输出分辨率与 config 不一致依赖 adapter resize/crop；未验证所有 adapter 在该分辨率下的精度。无 radar，runtime LiDAR 只 2D/深度点云；不能代表 S7 CARLA sensors。
7. **数据/权重**：无权重在 git tree；HF `sethzhao506ucla/BridgeSim` 文档链接存在但 API 超时未核；无场景数据，需原始 NavSIM/B2D/nuScenes/Waymo 转换；论文 NavHard 421 场景，转换文档 quickstart 期望 421；无 work-zone/S5 场景或 S7 路线。

---

## 5. 对 S7/S5 的判断

**S7：环境/方法 watchlist，不是 CARLA 或 S7 评测替代。**

- **非 CARLA**：MetaDrive/Panda3D 合成渲染 + ScenarioNet 场景，不是 CARLA 0.9.15 物理/传感器/交通流，不能跑 S7 `ModelInput`/camera bundle/官方 controller/LEAD S5，也不能替代官方 Bench2Drive/Leaderboard 预算（S7 5 radar > 官方 max4 仍待解决；BridgeSim 无 radar）；
- **传感器不匹配**：渲染相机 configs 与 actual 900×900 不一致，6V FOV70/110 或 3/4 cam，非 fixed-rig 6V（FOV64/89、640/704 预处理）；可选 LiDAR 非 S7 1 LiDAR/5 radar；
- **许可阻塞**：无根 LICENSE + README Apache vs setup MIT + nested B2D CC BY-NC-ND + paper NC-SA；HF 权重未核；不适合提交镜像/主训练；
- **重环境**：GPU+OpenGL+Python3.9/3.8+外部数据转换+HF 权重，本机 8GB/CARLA 未测；收益不确定；
- **可借鉴**：① OL-CL gap 的观测域偏移 vs 目标失配诊断；② 学生/闭环测试时用截断时域价值 + 保留旧计划（plan continuity）抑制抖动；③ BEV flow-matching 特征校准；④ 长时域 4/8/12/16s 与反应式 IDM 评测协议；⑤ 论文对 DriveArena/HUGSIM 生成伪影的批评支持此前“非 CARLA 环境只作辅助”的判断。
- **结论**：只做环境/评测方法 watchlist，不改变 S7 6V 顺序（AlignDrive → SparseDriveV2 → HiP-AD hold）。

**S5：无直接关系。**

- 无 work-zone/S5 场景、无 `ConstructionObstacle`/`InvadingTurn`/LEAD scenario memory；不支持 CARLA 控制/安全员；不改变 LEAD/CaRL S5 教师路线与 S5 bridge。

---

## 6. CPU-only 校验

`test_bridgesim_contract.py` 已运行通过（读 snapshot/论文事实 + 源文件，CPU only，无 torch/MetaDrive/GPU/CARLA）：

```text
OK: BridgeSim paper/repo/license/contract check (CPU only).
  arXiv 2604.10856v1 (2026-04-12, 26 pages, CoRL 2026, CC BY-NC-SA 4.0, UCLA/UCSD/Qualcomm)
  MetaDrive/ScenarioNet OL/CL platform: NavHard 421, WOMD 400, nuScenes 143; traffic no_traffic/log_replay/IDM; ADV-BMT offline; no CARLA/radar
  Paper NavHard TTA RAP 80.92/91.68, DD 67.84/79.77, DDv2 61.46/76.86; reactive IDM/Safety-Critical gains
  Repo no root LICENSE (README Apache vs setup MIT vs nested B2D CC BY-NC-ND); TTA_scorer heuristic + calibrator code; docs placeholder/stale; HF unverified; watchlist
```

事实文件：`repos/ad_models/bridgesim/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md,...}`。

---

## 7. 证明了什么 / 没证明什么

### 证明

- arXiv 2604.10856v1（2026-04-12，26 页，cs.RO，CoRL 2026，paper CC BY-NC-SA 4.0，UCLA/UCSD/Qualcomm）；
- repo `VAIL-UCLA/BridgeSim` commit `d8495aff`（2026-11-21，GitHub size 69MB，2,440 blobs/107MB tree，58 stars/2 forks），无根 LICENSE（API null），README Apache vs setup MIT，nested B2D CC BY-NC-ND，HF 链接但 API 超时未核、未下载；
- 平台/方法/数据规模/指标/论文 Table 2/4/长时域；代码级 TTA_scorer、BEV calibrator、CLI traffic modes、adversarial 离线 ADV-BMT、相机 capture 及依赖；文档/README 不一致与许可冲突；
- 未跑 GPU/CARLA/MetaDrive/模型，未下载权重，全部本地结果未实测。

### 没证明

- 本地 MetaDrive 安装/headless 渲染/场景转换是否成功，GPU 显存/延迟/吞吐，能否在 8GB 本机运行；
- HF 权重可访问性/许可/内容；论文数值复现；TTA_scorer 与论文 TTA 等价性（代码审计显示并非字面 Eq.6）；
- 对 S7 fixed-rig 6V/10Hz/CARLA 官方评测或 S5 work-zone 的可迁移性。

---

## 8. 参考

- <https://arxiv.org/abs/2604.10856>
- <https://vail-ucla.github.io/BridgeSim/>
- <https://github.com/VAIL-UCLA/BridgeSim>（commit `d8495aff`）
- `repos/ad_models/bridgesim/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md,...}`
- `experiments/ad_models/test_bridgesim_contract.py`
