# Pelican-Sim 2.0：统一世界模型模拟器（arXiv 2612.28983v1；X-Humanoid；waypoint/manipulation 可组合 visual action videos + Tri-stream DiT（RGB Cosmos-Predict2.5 + waypoint/manipulation experts，task-masked joint attention）+ 三阶段渐进训练 + Agentic Keyframe Memory；世界模型 benchmark WorldOracle/HTEWorld/WorldSimProbe/TriWorldBench：SV 78.73/73.14/69.74/78.45/63.74（+5.53–10.53）、EWMScore 64.50 vs WEM 61.48、RoboTwin 62.38 vs LingBot-VA 57.00、TWB 69.66；Waymo 仅驾驶训练数据，无 AD 专项评测；6 表/2 图，paper arXiv nonexclusive-distrib 1.0；GitHub repo Apache-2.0 仅 README/assets，无代码/权重，HF 链不可达，snapshot 4 metadata files only；S7/S5 多域 world-model simulator watchlist）

更新：2026-12-19  
来源：arXiv **2612.28983v1**（提交 2026-12-17；cs.RO 主类 + cs.CV；comments **Project page: this https URL**；无 journal ref；HTML **6 表/2 图**（Tables 1–6；Figures 1–2）；PDF 未下载、页数未本地核验；paper **arXiv nonexclusive-distrib 1.0**）；17 作者 Shilong Zou、Qinghua Xing、Guoze Sun、Shilin Zhang、Zeyuan Ding、Yi Zhang、Yuhang Huang、Lingfeng Tan、Junwei Liao、Zebin Huang、Wei Li、Ke Cheng、Han Dong、Yijie Tang、Yong Dai、Jian Tang、Xiaozhu Ju（Beijing Innovation Center of Humanoid Robotics (X-Humanoid), WFM System Group；emails jack.zou/vito.dai/jian.tang/jason.ju@x-humanoid.com）；项目页 `https://zoushilong1024.github.io/Pelican-Sim2.0/` HTTP 200；GitHub `https://github.com/Open-X-Humanoid/Pelican-Sim2.0` 验证 **Apache-2.0** main commit **8f14ff3a911aa6e08b5da4486fc1c73bdf3d5bc5**（2026-12-15T03:15:53Z；10 commits；created 2026-12-02/pushed 2026-12-15；API 13,945KB；1 star/0 forks）；树 15 entries 仅 LICENSE/README/.gitignore + `assets/*.png` 11 张，**无训练/评测代码或权重**；论文称将发布 code/model weights/eval scripts；HF 链接 `https://huggingface.co/ShilongZou/Pelican-Sim2.0` 列出但审计环境网络不可达、未下载/未核验；snapshot **4 元数据文件**（`ABSTRACT.md`、`FACTS.json`、`SOURCE.md`、`repo_audit.json`；无 `code/`、`cpu_check_output.txt`、`commits.txt`）；无代码/权重/数据/PDF 下载。

结论先行：**Pelican-Sim 2.0** 是跨 navigation / autonomous driving / robotic manipulation / mobile manipulation 的统一 world-model simulator，但报告评测均在具身/操作/多视角机器人基准上；**驾驶仅作为 Waymo Open Dataset for End-to-End Driving 训练数据与 waypoint visual action 接口**，无 AD 专项评测。方法：将全局移动与局部操作表示为**可组合 visual action videos**：waypoint action video **W**（navigation/driving；driving 用相机内外参把未来 3D waypoints 投到当前图像平面；室内 navigation 画地面路径）；manipulation action video **M**（FK 渲染 camera-aligned 关节/夹爪 skeleton，颜色编码夹爪开合）；给定 `V0`、`(W,M)`、可选指令 `c`，采样 `V_hat ~ p_θ(V|V0,W,M,c)`；mobile manipulation 用几何合成（基座路径/相机视角；固定基座相机 arm pose 投影不变，外接固定相机需重投影；路径须保持目标可达）。**Tri-stream DiT**：Mixture-of-Transformers（RGB expert 从 **Cosmos-Predict2.5** 初始化；waypoint/manipulation experts 从 Stage-1 RGB 适配权重插值/缩放）；**task-masked joint self-attention** 按任务控制跨流 token 可见性（Table 1）；四任务 image-conditioned / action-conditioned video prediction、joint observation-action prediction、video-to-action transfer。**三阶段训练**（Table 2）：Stage1 RGB visual dynamics；Stage2 单控制 action grounding（driving/navigation RGB+W；manipulation RGB+M；四任务）；Stage3 组合交互（BEHAVIOR-1K 配对 `(V,W,M)`）。训练数据：操作 RealSource World/RoboMIND/AgiBot World（DexHand 子集）/RoboTwin/LIBERO/ManiSkill/RoboCasa；navigation ReplicaCAD/HSSD 渲染；driving Waymo Open Dataset for End-to-End Driving。**AKM**：按指令/视角检索最多 4 张历史参考帧，独立 VAE/DiT 编码后以 gated attention 注入 RGB expert。评测：WorldOracle（AgiBot G2/YAM）、HTEWorld（300 trajectories/10 BEHAVIOR-1K 任务；EWMScore=16 WorldArena 指标均值）、WorldSimProbe RoboTwin T1–T4、TriWorldBench 多视角（TWB-Score，79 submissions）。结果（论文 HTML v1，**未实测**）：**Table 3 WorldOracle**（PSC/KIAF/ISA/SV）：AgiBot G2 Core 83.76/68.26/84.18/**78.73（+5.53** vs GE-Sim 2.0 73.20）；Policy 77.94/62.22/79.28/**73.14（+10.53** vs 62.61）；Long 68.91/60.12/80.20/**69.74（+7.17** vs 62.57）；YAM Core 82.49/71.43/81.44/**78.45（+9.24** vs HWM-AC 69.21）；YAM Long 63.56/56.45/71.19/**63.74（+9.01** vs BWM 54.73）；五点均最高，staged +3.66 Core、AKM +1.81 Long。**Table 4 HTEWorld** EWMScore **64.50** vs WEM Wan2.2 61.48（+3.02），15/16 指标领先（IQ69.48/AQ53.02/JEPA2.94/DD45.34/Flow53.40/MS83.09/BC90.73/SC84.61/Photo41.58/DA89.12/TA38.41/Persp98.73/Sem93.22/Act4.95/Inst89.79/Inter93.59）；progressive 60.54→64.50。**Table 5 WorldSimProbe** RoboTwin T1/T2/T3/T4/Overall：36.90/79.30/76.67/56.63/**62.38** vs LingBot-VA 57.00（T2/T3 +17.10/+12.27）、Ctrl-World 55.58、IRASim 50.23。**Table 6 TriWorldBench**：tri-view 87.68*/task alignment 87.65*/physical3D 59.23/motion 49.62/temporal 64.25/visual 37.25/**TWB 69.66**，79 submissions 中 tri-view/task alignment 第 1、总第 14；vs LinearEWM 67.63/CausalWM 66.04/WoVR Plus 65.39。局限：learned visual simulator 不保证精确物理状态/无碰撞可执行轨迹；机器人轨迹需额外映射；下游 policy/held-out/novel 组合待验证；temporal consistency 待改进；**无 AD 专项评测**；GitHub 仅 README/assets（无代码/权重）；HF 链不可达未下载；无 GPU/CUDA/Cosmos/robotics sim/Waymo/CARLA 运行；**未实测**。**S7/S5 具身/多域 world-model simulator watchlist；非策略/教师；不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线**。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **Pelican-Sim 2.0: A Unified World Model Simulator for Open-World Embodied Interaction** |
| arXiv/状态 | **2612.28983v1**（2026-12-17；cs.RO 主类+cs.CV；comments Project page；无 journal ref；HTML **6 表/2 图**；PDF 未下载；paper **arXiv nonexclusive-distrib 1.0**） |
| 作者/单位 | Shilong Zou、Qinghua Xing、Guoze Sun、Shilin Zhang、Zeyuan Ding、Yi Zhang、Yuhang Huang、Lingfeng Tan、Junwei Liao、Zebin Huang、Wei Li、Ke Cheng、Han Dong、Yijie Tang、Yong Dai、Jian Tang、Xiaozhu Ju — Beijing Innovation Center of Humanoid Robotics (X-Humanoid) WFM System Group；emails jack.zou/vito.dai/jian.tang/jason.ju@x-humanoid.com |
| 项目/代码/许可 | 项目页 HTTP 200；GitHub repo 验证 Apache-2.0 commit 8f14ff3a911a（10 commits；仅 README/LICENSE/.gitignore + 11 assets PNG，无代码/权重）；论文称将发布 code/weights/eval scripts；HF 链接列出但网络不可达未下载/未核验；snapshot 4 metadata files only；paper arXiv nonexclusive-distrib 1.0；外部 Waymo/RealSource/RoboMIND/AgiBot/RoboTwin/LIBERO/ManiSkill/RoboCasa/ReplicaCAD/HSSD/BEHAVIOR-1K/Cosmos-Predict2.5/各 baseline 各自条款未下载 |
| 方法/评测 | waypoint/manipulation visual action videos + Tri-stream DiT（RGB Cosmos-Predict2.5 + waypoint/manipulation experts + task-masked attention）+ 3-stage training + AKM；WorldOracle/HTEWorld/WorldSimProbe/TriWorldBench；**无 AD 专项评测**；**未实测** |

---

## 2. 方法/结果（论文 HTML v1，**未实测**）

- **Visual action videos**：W（navigation/driving；driving 把未来 3D waypoints 用相机内外参投到当前图像；navigation 画地面路径）；M（FK 关节/夹爪 skeleton，颜色编码夹爪开合）；几何合成处理 mobile manipulation（基座路径/相机视角；外接固定相机需重投影；路径须保持可达）。
- **Tri-stream DiT**：RGB expert Cosmos-Predict2.5；waypoint/manipulation experts 从 Stage-1 权重初始化；task-masked joint self-attention（Table 1）；四任务 image-conditioned/action-conditioned/joint observation-action/video-to-action。
- **三阶段训练**（Table 2）：Stage1 RGB visual dynamics；Stage2 individual action grounding（(V,W) 或 (V,M)，四任务）；Stage3 paired controls（BEHAVIOR-1K `(V,W,M)`）。训练数据：操作 RealSource/RoboMIND/AgiBot（DexHand 子集）RoboTwin/LIBERO/ManiSkill/RoboCasa；navigation ReplicaCAD/HSSD；driving Waymo Open Dataset for End-to-End Driving。
- **AKM**：检索最多 4 张历史参考帧，独立 VAE/DiT 编码 + gated attention 注入 RGB expert；训练用 VLM agent 维护 scene/object 记录。
- **Table 3 WorldOracle**：AgiBot G2 Core/Policy/Long：78.73(+5.53)/73.14(+10.53)/69.74(+7.17)；YAM Core/Long：78.45(+9.24)/63.74(+9.01)；staged +3.66 Core；AKM +1.81 Long。
- **Table 4 HTEWorld**：EWMScore 64.50 vs WEM Wan2.2 61.48（+3.02），15/16 指标领先；progressive 60.54→64.50。
- **Table 5 WorldSimProbe RoboTwin**：T1/T2/T3/T4/Overall 36.90/79.30/76.67/56.63/62.38 vs LingBot-VA 57.00。
- **Table 6 TriWorldBench**：tri-view 87.68*/task alignment 87.65*/TWB 69.66（temporal 64.25 待改进）；79 submissions 总第 14、两项第 1。
- **局限**：learned visual simulator 无精确物理/无碰撞可执行保证；机器人轨迹需额外映射；下游 policy/held-out/novel 组合待验证；temporal consistency 待改进；无 AD 专项评测；**未实测**。

---

## 3. 代码/许可/审计/边界

1. **代码可用性**：GitHub repo Apache-2.0 但仅 README/assets（无训练/评测代码/权重）；HTML 称将发布 code/model weights/eval scripts；HF 链网络不可达未下载/未核验；项目页 HTTP 200；snapshot 4 metadata files only。
2. **许可**：paper **arXiv nonexclusive-distrib 1.0**；repo **Apache-2.0**（但无代码）；外部 RealSource/RoboMIND/AgiBot/RoboTwin/LIBERO/ManiSkill/RoboCasa/ReplicaCAD/HSSD/Waymo/BEHAVIOR-1K/Cosmos-Predict2.5 各自条款未下载。
3. **CPU-only 审计（2026-12-19）**：abs/HTML 6 表/2 图 + repo 验证（README/assets only）+ 项目页 200 + HF 不可达；snapshot 4 metadata files only；无代码可执行；无 GPU/CUDA/Cosmos/robotics sim/Waymo/CARLA 运行；无 caches；`test_pelican_sim2_contract.py` 通过。
4. **边界**：具身/多域 world-model simulator（驾驶仅训练数据）；无 CARLA0.9.15/0.9.16/B2D/fixed-rig6V/S5/LEAD；不改 S7/S5 路线。

---

## 4. 对 S7/S5 的判断

**S7/S5：多域 world-model simulator（composable waypoint/manipulation visual action videos、Tri-stream DiT、progressive cross-domain training、AKM、多视角/具身 benchmark）watchlist；不是部署策略/教师。**
- 可借鉴：将 waypoint 渲染为图像平面 visual action video 统一 navigation/driving；manipulation skeleton video；Tri-stream MoT + task-masked attention 按任务控制流可见性；3-stage 渐进训练；AKM 检索关键帧 gated attention；WorldOracle/HTEWorld/WorldSimProbe/TriWorldBench 多基准评测。
- 不可直接用于 S7/S5：所有报告 benchmark 为具身/操作/多视角机器人，**无 AD 专项指标/闭环/CARLA**；驾驶仅 Waymo 训练数据；learned simulator 不保证物理精确/可执行/无碰撞；需 Cosmos-Predict2.5/大量具身数据/GPU；repo 当前无代码/权重、HF 链不可达；无固定 rig 6V+5 radar/S5/LEAD；**未实测**。
- **does not change AlignDrive→SparseDriveV2→HiP-AD order, SafeDriveVLA fallback, or S5 LEAD/CaRL teacher route.**

---

## 5. 校验

`experiments/ad_models/test_pelican_sim2_contract.py` 已运行通过（CPU-only；无 GPU/CUDA/权重/数据/CARLA）：
- snapshot 仅 4 个元数据文件（`ABSTRACT.md`、`FACTS.json`、`SOURCE.md`、`repo_audit.json`）；无 `code/`、`cpu_check_output.txt`、`commits.txt`、`__pycache__`、`.pyc`、`.pytest_cache`。
- 关键事实、数值、未实测、S7/S5 路线断言通过。
