# Trailblazer：面向自回归驾驶 VLA 的投机轨迹解码（CityU HK/MBZUAI；轻量 draft head 复用 prefill+ego motion，冻结 teacher 单次并行验证 + 几何前缀接受 + AR suffix；OpenDriveVLA-0.5B/R&B-EnCoRe Qwen3-VL-4B nuScenes val 解码 2.17×/2.89×、E2E 1.65×/2.73×；paper arXiv nonexclusive-distrib 1.0，GitHub code 无根 LICENSE、draft .pt 未下载；S7/S5 VLA 推理延迟 watchlist）

更新：2026-12-17  
来源：arXiv **2612.01806v1**（2026-12-01；cs.RO；comments **7 pages**；no journal ref；HTML **4 编号表/6 图**；PDF 未下载、页数未本地核验；paper **arXiv nonexclusive-distrib 1.0**）；作者 Haibo Hu、Lianming Huang（City University of Hong Kong）、Qiao Li、Chun Jason Xue（Mohamed bin Zayed University of Artificial Intelligence, MBZUAI）；代码 **`https://github.com/DanileHaibo/Trailblazer-AD`**（main commit **`4aaa5d00ee7f8cbc0a1e6f854b9afb110093003a`**，2026-11-25T15:24:14Z；created 2026-11-17T06:47:39Z；pushed 2026-11-25T15:24:17Z；API size 34,250KB；0 stars/0 forks；**无根 LICENSE / GitHub API None**）。Snapshot：6 根文件 + `code/` **118 文件/1,137,531B**（63 Python/12,315 行；33 JSON/12 MD/3 TEX/3 HTML/3 SH/1 no-ext=.gitignore）；故意排除 10 blobs/40,299,852B（2 个 draft `.pt` 权重 10,552,776B + 1 PNG/4 JPG 图片 1,942,766B + 3 个巨大 live per-frame JSON 27,804,310B）；teacher 权重/nuScenes 数据/draft 权重均未下载。

结论先行：自回归驾驶 VLA 逐个生成 waypoint/action token，推理延迟主要落在串行解码。近端 waypoint 可由 ego motion 廉价外推，轻量上下文预测与 token→物理坐标转换开销很小。**Trailblazer** 冻结目标 VLA，用一个复用多模态 prefill 特征 + 16-d ego motion、带 bicycle 运动学先验的紧凑 residual-MLP **draft head** 一次预测 6 个 waypoint（3s@0.5s）；draft head 用冻结 teacher **逐 token top-1 选择生成的轨迹**（非 GT）监督；teacher 用共享 prefill KV 在**一次并行 teacher-forced/verify pass** 中评估全部 draft token，解码成米制 waypoint 后按纵向/横向阈值接受最长有效前缀，再由 teacher **自回归续写被拒后缀**（只做一轮投机验证）。在 OpenDriveVLA-0.5B 与 Qwen3-VL-4B R&B-EnCoRe（trajectory-only）nuScenes val 开环上，论文摘要报 **2.17×/2.89× 解码加速与 1.65×/2.73× E2E 加速**；但 Table II 的 OpenDriveVLA 解码加速为 **2.27×**（摘要 2.17× vs 表 2.27× 不一致，已记录），E2E 表为 1.64×/2.73×，L2 avg 0.35→0.37m、0.52→0.53m，碰撞率略升。仓库 README 的 full-val live CUDA-sync 结果与论文数字不同：OpenDrive 6015 帧、平均接受 4.42/6、1611→885ms（**1.82×**）；R&B 6017 帧、4.14/6、2385→882ms（**2.70×**）。限制：仅 nuScenes 开环 6 waypoint、两个文本 waypoint teacher；无 CARLA/Bench2Drive/闭环；无根 LICENSE；teacher 权重 gated/约 10GB 且数据未下载；draft `.pt` 未下载；本地 torch 缺失，tests/imports 未运行；**S7/S5 VLA 推理延迟/投机解码 watchlist**，不是部署策略/教师。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **Trailblazer: Speculative Trajectory Decoding for Faster Autoregressive Driving VLAs** |
| arXiv/状态 | **2612.01806v1**（2026-12-01；cs.RO；comments 7 pages；no journal ref；HTML 4 编号表/6 图；PDF 未下载；paper **arXiv nonexclusive-distrib 1.0**） |
| 作者/单位 | Haibo Hu、Lianming Huang（City University of Hong Kong）；Qiao Li、Chun Jason Xue（MBZUAI） |
| 代码/许可 | GitHub **`DanileHaibo/Trailblazer-AD`** main commit **`4aaa5d00ee7f8cbc0a1e6f854b9afb110093003a`**（2026-11-25T15:24:14Z "Restore Fig.1 overview in the README; keep Fig.3 removed."；created 2026-11-17T06:47:39Z；pushed 2026-11-25T15:24:17Z；API size 34,250KB；0 stars/0 forks；**无根 LICENSE / GitHub API None**；14 commits；tree 141 entries/128 blobs/41,437,383B raw）。**paper arXiv nonexclusive-distrib 1.0；repo 无根 LICENSE，draft `.pt` 权重无显式许可；teacher 权重 OpenDriveVLA/OpenDriveVLA-0.5B（gated HF）与 stanfordasl/nuscenes-waypoints-model（Qwen3-VL-4B，~10GB）外部且未下载**。Snapshot 6 根文件 + `code/` 118 文件/1,137,531B；无权重/图片/巨大 live JSON |
| 方法/评测 | 冻结目标 VLA + 轻量 residual-MLP draft head（共享 multimodal prefill + 16-d ego features + bicycle prior）→ 6 waypoints/3s；teacher top-1 轨迹监督 → 单次并行 verify → 米制 waypoint 几何前缀接受 → AR 续写后缀；OpenDriveVLA-0.5B（Qwen2.5-0.5B+UniAD）与 R&B-EnCoRe trajectory-only（Qwen3-VL-4B）nuScenes val 开环；Table I/II/III/IV + repo live full-val + unified L20 加速对比 |

---

## 2. 方法/结果（论文 HTML + repo README/JSON，未实测）

- **问题定位**：自回归 VLA 顺序生成 trajectory token 导致延迟；近端 waypoint 可用运动学外推近似；Table I 显示并行 teacher-forced pass（K=6）后 token→(x,y) 转换很便宜：R&B-EnCoRe 并行前向 **39.75ms** + 转换 **0.83ms** vs one-shot MLP **1.25ms**；OpenDriveVLA **22.70ms** + **0.05ms** vs **0.99ms**。
- **Pipeline**：draft head 复用目标 VLA 的 prefill 特征与 ego-motion（16-d：速度、command one-hot、加速度、yaw-rate、曲率、history 等）和 bicycle/kinematic prior，联合预测全部 6 waypoint；训练目标是冻结 teacher 经每步 top-1 token 解码得到的轨迹（不是 GT），以贴近 teacher 规划行为；teacher 在共享 prefill KV 上**一次并行 teacher-forced/verify** 全部 draft token，转成米制坐标后与 draft 比较，接受最长满足纵向/横向容差的 prefix，首个失败点起拒绝，teacher 以自回归续写剩余后缀（无第二轮 draft）。
- **代码默认 vs 论文/live 默认**：`trajspec/accept.py::AcceptConfig` 数据类默认 `lon_m=0.35m`、`lat_m=0.20m`、可选 `heading_rad=0.15`、`use_heading=False`；README/TRANSFER/论文 live 与 `unified_accel_table.json` 使用的接受阈值是 `lon=0.50m / lat=0.30m`；`spec_loop.py` 在 `n_accept < H` 时调用 `seam_blend` 过渡，而 `sd_baselines.commit_spec` 默认 `seam="blend"` 并提供 `seam="hard"`（`tests/test_seam.py::test_commit_spec_hard_reproduces_paper`），即代码默认平滑拼接与论文 hard splice 选项不同，需要按评测协议显式对齐。

| 结果（论文 HTML，未实测） | 数值/内容 | 说明 |
|---|---|---|
| Table II nuScenes val 开环（L2 m 1/2/3s/Avg；Col % 1/2/3s/Avg） | OpenDriveVLA：L2 **0.15/0.32/0.57/0.35**，碰撞 **0.02/0.08/0.27/0.12%**，E2E 1640ms/decode 1194ms，1.00×/1.00×；+Trailblazer：**0.18/0.34/0.58/0.37**，碰撞 **0.05/0.09/0.28/0.14%**，E2E **996ms**/decode **525ms**，**1.64× E2E / 2.27× decode**，draft 0.78M，Qwen2.5-0.5B | R&B-EnCoRe traj-only：**0.25/0.47/0.83/0.52**，碰撞 **0.04/0.18/0.46/0.23%**，E2E 2349ms/decode 2275ms，Qwen3-VL-4B；+Trailblazer：**0.26/0.48/0.83/0.53**，碰撞 **0.07/0.18/0.45/0.24%**，E2E **862ms**/decode **788ms**，**2.73× E2E / 2.89× decode**，draft 1.85M；基线 ST-P3 L2 1.33/2.11/2.90/2.11、UniAD .44/.67/.96/.69、OpenEMMA 1.45/3.21/3.76/2.81 |
| 摘要/正文不一致 | 摘要与正文称 OpenDriveVLA/R&B 解码加速 **2.17×/2.89×**、E2E **1.65×/2.73×**；Table II 为 **1.64× E2E / 2.27× decode** 与 2.73×/2.89× | 2.17× vs Table II **2.27×** 差异需引用时注明；repo live 又是 1.82×/2.70× |
| Table III 消融（L2 / Col） | OpenDrive Target only .15/.32/.57、.02/.08/.27；Draft only **.21/.70/1.04**、.45/.57/.69；Trailblazer .18/.34/.58、.05/.09/.28。R&B Target only .23/.46/.81、.07/.25/.57；Draft only **.30/.61/1.08**、.03/.14/.58；Trailblazer .24/.48/.83、.11/.277/.58 | draft-only 质量显著差；Trailblazer 相对 teacher-only 在 R&B L2/碰撞略退化 |
| Table IV wall-clock（ms） | OpenDrive 原始 prefill 446.00 + AR/decode 1193.95 = 1639.95；Trailblazer prefill 446.00 + draft 1.04 + verify 23.20 + AR/tail 525.42 = **995.66**。R&B 原始 prefill 74.16 + decode 2274.64 = 2348.80；Trailblazer 74.16 + 1.08 + 42.67 + 744.03 = **861.94** | prefill 不变；tail continuation 是剩余主要成本；OpenDrive prefill 占比大故 E2E 加速低于 R&B |
| Repo README live full-val（CUDA-sync） | OpenDrive **6015 帧**，平均接受 **4.42/6**，official `generate()` **1611ms**，Trailblazer E2E **885ms**，**1.82×**；masked L2 teacher/spec 1/2/3s **.58/.82/.96 vs .61/.84/.98**。R&B **6017 帧**，**4.14/6**，**2385ms→882ms**，**2.70×**；masked L2 **.24/.49/.84 vs .27/.53/.91** | 精确 masked JSON：OD speedup 1.821、accept 4.416、1610.79ms→884.68ms；RNB 2.703、4.144、2385.27ms→882.48ms。`weights/README.md`：val accept OpenDrive 4.33/6（holdout 4.11）、R&B 4.59/6（holdout 3.81） |
| Unified 加速表（`unified_accel_table.json`） | OpenDriveVLA-0.5B+UniAD，**NVIDIA L20**，n=40，start 1500，GT-valid 34，accept lon .5/lat .3：AR greedy 1639ms/1.00×/ADE .691；Spec-VLA exact 1700ms/.96×/.691；Spec-VLA pose-relax 908ms/1.81×/.750；PD-VLA parallel 1289ms/1.27×/29.235；pruning oracle 25% 1639ms/1.00×/.659；**TrajSpecDec 957ms/1.71×/.692** | 视觉塔每帧只跑一次并在所有行共享；每行调用前重置 UniAD 时序状态；不是 3090 实测 |
| 局限 | 仅 nuScenes val 开环 6 waypoint/3s，两个文本 waypoint teacher；无 CARLA0.9.16/B2D0.0.4/闭环；teacher 权重外部/gated（~1.4GB+~9GB）未下载；nuScenes/VAD pkl 未下载；draft `.pt` 排除未下载；**NO root LICENSE**；prefill 不变限制 E2E；tail 成本主导；接受阈值导致 L2/碰撞略退化；论文摘要/表差异；CUDA-sync 独占 GPU（统一表 L20）非 3090；无 fixed-rig 6V/LiDAR/雷达/S5 runtime/LEAD | `SpecResult.decode_speedup` 是 decode-step 计数（H vs 1+remaining）而非 wall-clock；不要将 `full_val_6019.json` 的步骤模型 decode_speedup=4.21 当作实测 E2E |

---

## 3. 代码级审计/边界

1. **GitHub 可用性/许可**：`DanileHaibo/Trailblazer-AD` 真实存在，main 最新 commit `4aaa5d00ee7f8cbc0a1e6f854b9afb110093003a`（2026-11-25T15:24:14Z；created 2026-11-17；pushed 2026-11-25T15:24:17Z；API size 34,250KB；0 stars/0 forks；**NO root LICENSE / GitHub API None**）；14 commits；tree 141 entries/128 blobs/41,437,383B raw。仓库无 LICENSE/版权头（README/TRANSFER/survey/scripts 检查），draft `.pt` 无显式许可；teacher 权重 OpenDriveVLA/OpenDriveVLA-0.5B（gated HF）与 stanfordasl/nuscenes-waypoints-model（Qwen3-VL-4B）外部，~10GB，未下载；nuScenes/VAD temporal pkl 未下载。
2. **Curated snapshot**：6 根文件（`ABSTRACT.md`、`FACTS.json`、`SOURCE.md`、`commits.txt`、`cpu_check_output.txt`、`repo_audit.json`）+ `code/` **118 文件/1,137,531B**（63 Python/12,315 行；33 JSON；12 MD；3 TEX；3 HTML；3 SH；1 no-ext `.gitignore`）。排除 10 blobs/40,299,852B：2 个 draft-head `.pt` 权重 **10,552,776B**（`weights/draft_opendrive_nusc.pt` 3,139,812B + `weights/draft_waypoints_nusc.pt` 7,412,964B）、1 PNG 1,171,126B（`docs/figures/fig1_overview.png`）、4 JPG 771,640B（`results/motivation_frontcam/...`）、3 个巨大 live JSON **27,804,310B**（`results/live_specdec_opendrive_full_6019.json` 10,452,507B；`results/live_waypoints_rnb_full_6019.json` 8,674,668B；`results/live_waypoints_rnb_full_6019_rerun.json` 8,677,135B）。`weights/README.md` 保留；无权重/数据/图片/PDF。
3. **CPU-only 检查**：2026-12-17 本机 Python 3.14.6 + numpy 2.4.6，**torch 缺失**（pytest 模块可用，但 tests 需要 torch）；63 Python AST 通过、33 JSON 解析通过、3 SH `bash -n` 通过；静态检查 README/TRANSFER/weights README/trajspec `AcceptConfig`/`DraftHead`/`spec_loop`/tests/scripts/masked+unified JSON。`tests/test_accept.py`、`test_sd_baselines.py`、`test_seam.py` 以及 `trajspec` imports **未运行**（torch 缺失）；无 GPU/CUDA/teacher 权重/nuScenes 数据/CARLA；无 `__pycache__`/`.pyc`；`test_trailblazer_contract.py` 通过且 `cpu_check_output.txt` 与 stdout 一致。
4. **代码结构**：`trajspec/accept.py`（`AcceptConfig` + `longest_prefix_accept`，逐轴纵向/横向，可选 heading）；`draft_head.py`（`EXTRA_SIZE=16`、`DraftHead` residual MLP + bicycle prior，默认 horizon=6/dt=0.5/width512）；`spec_loop.py`（`ARTeacher` Protocol：`prefill/teacher_waypoints/continue_decode`；`speculative_trajectory` + `SpecResult` + `train_step`；train_step hinge 用 0.50/0.30）；`live_spec.py`、`sd_baselines.py`、`eval_loop.py`、`metrics.py`、adapters（opendrivevla/rnb_waypoints/waypoints）；scripts 39 个（live eval、双 GPU launch、merge、masked summarize、bench/profile、训练/诊断/可视化）；7 篇 survey MD。`weights/README.md` 说明 head 由 teacher 轨迹而非 GT 监督，draft `.pt` 含 hidden_size（OpenDrive 896/Qwen3-VL 2560）与 16-d extra，加载需 `.cuda()`；teacher 权重从 HF 下载或 gated 登录。
5. **边界**：Trailblazer 是冻结 AR 驾驶 VLA 的推理加速方法/框架，不是新 planner、端到端策略或 CARLA 环境；评测仅 nuScenes val 开环 planning 6 waypoint（3s）两个文本 waypoint teacher，无闭环/CARLA0.9.16/Bench2Drive0.0.4；无 fixed-rig 6V 1600×900+5 radar/LiDAR/radar 输入/输出，无 S5 work-zone/`active_scenarios`/`ConstructionObstacle`/`InvadingTurn`/LEAD 集成；无根 LICENSE 且 draft 权重/teacher 权重/数据未下载；本地 torch 缺失无法复现 latency/L2/collision；**非部署策略/教师**。

---

## 4. 对 S7/S5 的判断

**S7/S5：VLA 推理延迟/投机轨迹解码 watchlist，不是部署候选/教师。**
- 可借鉴：① **共享 prefill + 轻量 draft head**（复用冻结 VLA 的 prefill 特征与 ego-motion，不另跑视觉编码器）可降低额外开销；② **draft 用冻结 teacher 的 top-1 轨迹监督（非 GT）**，目标是贴近目标策略自身行为而非只拟合 GT；③ **米制 waypoint 几何前缀接受** 替代严格 token 精确匹配，适合轨迹输出；④ **一次并行 verify + 目标 AR 续写被拒后缀**，避免多轮投机；⑤ 代码提供 `AcceptConfig`、seam blend/hard 切换与 live masked 统计脚本，可作为 S7/S5 VLA（如 OpenDriveVLA/Qwen3-VL 系或暴露 prefill/action token 的 SafeDriveVLA 变体）延迟优化的参考方法。
- 不可直接用于 S7/S5：无根 LICENSE，不能直接再分发/进提交镜像；draft `.pt` 与 teacher 权重（gated OpenDriveVLA-0.5B / ~9GB R&B Qwen3-VL-4B）未下载/未核验；评测仅 nuScenes 开环 6 waypoint，无 CARLA/B2D 闭环；仅 2 个文本 waypoint teacher，未验证 fixed-rig 6V/LiDAR/radar 或 S5 work-zone 场景；prefill 不变、tail 主导、轻微 L2/碰撞退化；延迟为独占 GPU CUDA-sync（统一表 L20，非 3090）；无 3090 显存/延迟；**不改变 S7 AlignDrive→SparseDriveV2→HiP-AD 顺序、SafeDriveVLA fallback 或 S5 LEAD/CaRL 教师路线。**

---

## 5. 校验

`experiments/ad_models/test_trailblazer_contract.py` 已运行通过（CPU-only 论文/HTML + curated GitHub code 静态检查，无 GPU/权重/数据/模型）：
- 快照 6 根文件 + `code/` 118 文件/1,137,531B；无 `.pt`/图片/巨大 live JSON/`LICENSE`；无 `__pycache__`/`.pyc`。
- CPU 检查：63 Python AST、33 JSON、3 SH `bash -n` 通过；torch 缺失，tests/imports 未运行；`cpu_check_output.txt` 与测试 stdout 一致。
- 事实文件：`repos/ad_models/trailblazer/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md,commits.txt,cpu_check_output.txt}`。

---

## 6. 证明了什么 / 没证明什么

### 证明

- arXiv 2612.01806v1、2026-12-01、cs.RO、7 pages comments、HTML 4 编号表/6 图、arXiv nonexclusive-distrib 1.0、4 作者 CityU HK/MBZUAI；
- GitHub `DanileHaibo/Trailblazer-AD` main commit `4aaa5d00ee7f8cbc0a1e6f854b9afb110093003a`、无根 LICENSE、14 commits、tree 141 entries/128 blobs/41,437,383B、curated snapshot 118 文件/1,137,531B + 排除项精确字节；
- 论文 Tables I–IV、摘要/Table II 加速差异、repo README live full-val/ masked JSON/unified L20 表、代码 AcceptConfig/DraftHead/spec_loop/tests/scripts 与无权重/数据边界；未实测。

### 没证明

- torch/pytest 环境下的 `trajspec` imports 与 `tests/test_accept.py`/`test_sd_baselines.py`/`test_seam.py` 运行、teacher/draft 权重加载、live CUDA-sync latency/L2/碰撞复现、Tables I–IV 与 unified 表复现、3090/显存、fixed-rig 6V/LiDAR/radar/S5/LEAD 迁移；**未实测**。
