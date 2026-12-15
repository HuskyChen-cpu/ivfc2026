# DriveArena：ICCV 2025 SUMO/LimSim + SD1.5 生成式闭环仿真平台（非 CARLA；嵌套 GPL-3.0；环境/文档多处不一致）

更新：2026-12-15  
来源：arXiv **2408.00415v1**（2024-08-01）、ICCV 2025、GitHub `PJLab-ADG/DriveArena` commit `bab94c5` 源码/docs snapshot。只读/CPU；未下载权重/数据集、未跑 CARLA/SUMO/GPU。  
结论先行：DriveArena 不是 CARLA，也不是新驾驶模型；它是 **Traffic Manager（LimSim/SUMO，10Hz 交通、2Hz 规划/0.5s 控制）+ World Dreamer（Stable Diffusion v1.5 + ControlNet/cross-view/auto-regressive，224×400 6 视角→driver 侧超分 900×1600）+ 驾驶代理 FastAPI 服务** 的模块化闭环生成仿真平台，支持 nuScenes/nuPlan 风格 6 相机、地图/天气/参考图条件、OSM 任意地图和 4 个内置地图（含 `carla-town05` 路网转换，非 CARLA runtime）。但代码级检查发现：**根 LICENSE Apache-2.0 与嵌套 `TrafficManager/LimSim/LICENSE` GPL-3.0 冲突**；WorldDreamer HF 权重（`jokester-yxm/DriveArena`）未核；环境是重型遗留拆分栈（TrafficManager py3.8 + torch1.9.1 + SUMO + GUI display；WorldDreamer py3.9 + torch1.10.2+cu113 + vendored diffusers0.17.1/xformers0.0.19/BEVFusion）；**TrafficManager 配置端口 11002/11003 与 API 默认 11000/11001 不一致**，文档命令/文件名多处笔误；默认 `use_agent_path: false` 为开环；论文仅 **4 条闭环路线**（UniAD avg PDMS 0.667 / RC 0.137 / ADS 0.086），无 B2D/work-zone/fixed-rig 6V。对 S7 只能作为非 CARLA 生成式闭环环境参考（需自定义 driver FastAPI 包装并解决许可/依赖/输出），不是 S7 评测替代；S5 无 work-zone。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **DriveArena: A Closed-loop Generative Simulation Platform for Autonomous Driving**（README 正文一处仍写旧词 “Controllable”；GitHub About/ICCV Open Access/arXiv 用 “Closed-loop”） |
| arXiv / 会议 | **2408.00415v1**（2024-08-01，19 页；cs.RO/cs.AI/cs.CV），paper license arXiv nonexclusive-distrib 1.0；**ICCV 2025** |
| 作者/单位 | Xuemeng Yang, Licheng Wen, Yukai Ma, Jianbiao Mei, Xin Li, Tiantian Wei, Wenjie Lei, Daocheng Fu, Pinlong Cai, Min Dou, Botian Shi, Liang He, Yong Liu, Yu Qiao；上海 AI Lab、浙大、上交、TUM、华东师大 |
| 代码 | `PJLab-ADG/DriveArena`，根 **LICENSE.txt Apache-2.0**，commit `bab94c537c6fb2c136caf53604c4a0b9a99efac6`（2025-05-22T11:26:02Z，“uppdate readme.md”），repo ~687 MB/476 stars/9,190 files（含 vendored UniAD/VAD/WorldDreamer/nuPlan/BEVFusion/xFormers/diffusers）；roadmap 仍标 Evaluation Code/Development Tutorial 未勾选 |
| **许可冲突** | 根 README/LICENSE Apache-2.0，但 **`TrafficManager/LimSim/LICENSE` 是 GNU GPL-3.0**；UniAD/VAD/BEVFusion/xformers/diffusers 等嵌套组件各自保留第三方许可；HF 权重单独条款未核 |
| 权重 | World Dreamer model zoo：HF **`jokester-yxm/DriveArena`**（`SDv1.5_mv_single_ref_nus`、`SDv1.5_mv_single_ref_nus_nup`，200k iters）；另需 `stable-diffusion-v1-5` + `CLIP-ViT-B-32-laion2B-s34B-b79K`；**未下载/未核 license**（HF API 超时） |

---

## 2. 架构与运行契约（代码级）

- **设计**：模块化分布式，三者通过 **FastAPI HTTP** 通信；Traffic Manager 需在带 **display** 的本地机器运行（dearpygui GUI），World Dreamer 与 DrivingAgent 可跑远程机器/SSH tunnel。
- **Traffic Manager（LimSim/SUMO，非 CARLA）**：
  - 底层 `TrafficManager/LimSim` 交通流 + SUMO；支持 `boston-seaport`、`singapore-onenorth`、`boston-thomaspark`、`carla-town05` 路网（`carla-town05` 只是路网数据，不是 CARLA runtime）及任意 OSM 地图。
  - `TrafficManager/config.yaml` 默认：`step_length: 0.1`（10Hz 交通步进）、`max_sim_time: 100.0`、`use_agent_path: false`（默认开环；闭环需改 true，且 `timestamp > 1.0` 后才用 agent 轨迹，前 1s 开环）、`image.target_size: [560, 315]`、`map.name: boston-seaport`、`gui_display: true`。
  - `sim_manager.py`：每 5 tick（`timeStep % 5 == 0`，即 0.5s / 2Hz）时间戳 +0.5，调用 `planner.plan`、构造 `limsim2diffusion` 条件 → POST `dreamer-api/`；返回 6 视图拼接 PNG → base64 发给 driver `/driver-api/`，轮询 `/driver-get/`；取 `bbox_results[0]["planning_traj"][0]`、`bev_pred_img` base64，保存图像，LimSim 插值轨迹，记录 `Scorer`；闭环时替换 ego 轨迹；含 `CameraImages`/`PRED_BEV` GUI。
  - **端口契约**：`TrafficManager/config.yaml` 配 `servers.diffusion = http://127.0.0.1:11002/`、`servers.driver = http://127.0.0.1:11003/`；但 `WorldDreamer/tools/dreamer_fast_api.py` 默认 `--port 11000`、`--agent_port 11001`；UniAD/VAD fast_api 默认 `--port 11001`。按默认直接启动会出现 11002/11003 无服务、11001 与 dreamer agent_port 相同等冲突，必须显式改端口或改 config。
  - 计分：`score_calculator.py` 自定义 PDMS 权重 `ttc=5, c=2, ep=5`；阈值 lat accel 4.89、lon accel 2.40/−4.05、yaw accel 1.93、lon jerk 8.37、yaw rate 0.95；NC 不分 at-fault；EP 用 Traffic Manager Ego path planner；按帧平均；闭环 `ADS = RC * PDMS`，`RC = drive_length / route_length`。
- **World Dreamer（生成式渲染）**：
  - SD v1.5 初始化 + ControlNet + 跨视角 attention + 前帧 reference 自回归；条件包含地图/layout canvas、3D boxes、相机 K/R/T、ego 相对位姿、文本 prompt（GPT-4V 场景描述/天气/风格）、参考图；每步生成 **6 张 224×400**（nuScenes 风格环视）垂直拼接 PNG。
  - `dreamer_fast_api.py`：`@app.post("/dreamer-api/")` 接收布局/参数 JSON 返回 PNG；后台 `send2agent()` 把 base64 拼图 + timestamp/command(0 right/1 left/2 forward)/accel/rotation_rate/vel/ego_pose POST 到 `http://localhost:{agent_port}/driver-api`，每次 timestamp +0.5；`/dreamer-clean/` 清 reference/queue/timestamp；内部 `for cam_i in range(6)` 更新参考图。
  - 训练：nuScenes 700 train/150 val（+ 可选 nuPlan 64 logs）；8×A100 80GB，batch 4×8，200k iters，AdamW 1e-4；ASAP 12Hz 插值标注；输出 224×400，入驱动代理前由 CAMixerSR ×4 超分到约 896×1600（UniAD pad 到 928×1600）。
- **DrivingAgent API**：
  - UniAD `demo/uniad_fast_api.py`、VAD `demo/vad_fast_api.py`（其默认端口 11001；UniAD 默认 `ckpts/uniad_base_e2e.pth` + `ckpts/CAMixerSRx4_DF.pth`；VAD 默认 `ckpts/VAD_base.pth`）。
  - `@app.post("/driver-api/")` 接收 base64 PNG、timestamp、command、accel、rotation_rate、vel、ego_pose；`@app.get("/driver-get/")` 返回 `bbox_results[0]["planning_traj"][0]` 与 `bev_pred_img` base64。
  - `split_image(img, 224)` 把垂直 6 图切开；WorldDreamer/扩散顺序为 `front_left, front, front_right, back_right, back, back_left`；UniAD 代码重排为 `[1,2,0,4,5,3]` = `front, front_right, front_left, back, back_left, back_right`，CAMixerSR 4× 放大并 pad 到 928×1600；需要 CUDA。
- **文档/代码不一致（实测）**：
  - `docs/RUN_SIMULATION.md` 命令写 `demo/fast_api_uniad.py` / `demo/fast_api_vad.py`，实际文件是 `demo/uniad_fast_api.py` / `demo/vad_fast_api.py`；
  - `TrafficManager/docs/quickstart.md` 写 `TrafficManager/sim_manage_vad.py`，实际树文件是 `sim_manager_vad.py`；quickstart 的 config 片段写 11000/11001，而仓库 `TrafficManager/config.yaml` 默认 11002/11003；quickstart 明示需本地 display；
  - README leaderboard 的 `sing_route_1` ADS 写成 0.1684（=RC），论文 Table 3 是 **0.1282**（PDMS 0.7615 / RC 0.1684）。

---

## 3. 环境/依赖（重型遗留拆分栈）

| 组件 | 环境 |
|---|---|
| TrafficManager | conda **python 3.8**；`torch==1.9.1`、`mmcv_full==1.4.0`、`numpy==1.24.4`、`sumolib/traci==1.19.0`、`dearpygui`、`nuscenes_devkit`、`shapely`、`opencv_python 4.10`；需要 SUMO 系统包与本地显示器 |
| WorldDreamer | conda **python 3.9**，CUDA 11.3+；`torch==1.10.2+cu113`、torchvision 0.11.3、`transformers==4.27.4`、`accelerate==0.20.3`、`mmcv-full==1.4.5`、`mmdet==2.20.0`、vendored diffusers 0.17.1、xformers 0.0.19、BEVFusion、nuplan-devkit source、nuscenes-devkit；多 GB 依赖+SD/CLIP/WorldDreamer 权重 |
| DrivingAgent | UniAD/VAD 各需旧 mmcv/mmdet3d 环境与 ckpt；可独立主机部署（FastAPI + SSH tunnel） |
| 本地验证 | 只读 snapshot，无 GPU/CARLA/SUMO/权重；未验证任何推理/延迟 |

---

## 4. 结果

| 项 | 结果 |
|---|---|
| World Dreamer 保真（UniAD 评测，nuScenes val 150 scenes，2Hz） | 原始 nuScenes 开环 PDMS **0.910±0.09**；World Dreamer 生成图+GT 轨迹 **0.902±0.09**；DriveArena open-loop **0.636±0.08**；Human 0.950±0.06 |
| 闭环（4 条预设路线，每条约 120s，UniAD） | sing_route_1 PDMS 0.7615 / RC 0.1684 / ADS **0.1282**；sing_route_2 0.7215/0.169/0.0875；boston_route_1 0.4952/0.091/0.0450；boston_route_2 0.6888/0.121/0.0835；**Avg PDMS 0.667±0.12 / RC 0.137±0.04 / ADS 0.086±0.03** |
| 控制频率 | Traffic Manager 10Hz 步进；规划/控制 2Hz（0.5s）；最大仿真时间默认 100s（论文闭环约 120s 路线） |
| 限制 | 论文闭环仅 **4 条路线**；仓库 demo 只支持 UniAD/VAD；无 B2D/S5 work-zone/fixed-rig；无 CARLA runtime；无 headless GUI 方案 |

---

## 5. 对 S7/S5 的判断

**S7：非 CARLA 生成式闭环环境参考，不是可部署/评测替代。**

- 不是 CARLA/B2D；没有 fixed-rig 6V 标定，World Dreamer 用 nuScenes 风格 6 视角 224×400（硬编码相机 K/R/T/layout 条件）；虽然论文提到可换 nuPlan 相机参数，但 S7 S7 fixed-rig FOV64.56/89.34 和 6V 位置未验证；
- 闭环 demo 仅 UniAD/VAD，且需分别准备 CUDA + 旧 mmcv/mmdet3d + 权重；若接 S7 模型必须另写 FastAPI driver wrapper、处理 6 图顺序/缩放/ego_pose/command/vel/accel 和轨迹格式；
- 环境重型且分裂（py3.8/torch1.9.1 + SUMO + display 与 py3.9/torch1.10.2+cu113/vendored diffusers/xformers/BEVFusion），端口/命令文档多处不一致；无 headless 保障；仅 4 条闭环路线；HF 权重未核；
- **许可风险**：根 Apache-2.0 但 LimSim 嵌套 **GPL-3.0**；其他第三方组件/权重各自许可；商用/再分发前必须澄清；
- 仅作为非 CARLA 生成式闭环（地图/天气/参考图可控、OSM 扩展）的**环境/思路参考**；不替代 CARLA/HUGSIM/S7 官方评测；不投入 3090 复现。

**S5：无 work-zone 评测。**

- LimSim+World Dreamer 可用 OSM/自定义 layout 生成场景，但没有 construction/work-zone 语义、S5 评测或教师特权接口；GPL-3.0 LimSim 与权重许可未解；不改变 S5 LEAD/PDM-Lite 路线。

---

## 6. CPU-only 校验

`test_drivearena_contract.py` 已运行通过（读 snapshot + 源码/docs 契约，CPU only）：

```text
OK: DriveArena paper/code/license/environment check (CPU only).
  ICCV 2025; arXiv 2408.00415v1; repo Apache-2.0 commit bab94c5 (LimSim nested GPL-3.0)
  SUMO/LimSim TrafficManager 10Hz/2Hz + SD1.5 WorldDreamer 224x400 -> 900x1600 6 views
  FastAPI ports/config mismatch (11002/11003 vs 11000/11001); docs command/file typos; GUI display
  TrafficManager py3.8/torch1.9.1; WorldDreamer py3.9/torch1.10.2+cu113; weights HF unverified
  4 closed-loop routes UniAD avg PDMS 0.667/RC 0.137/ADS 0.086; no CARLA/B2D/work-zone/fixed-rig
```

事实文件：`repos/ad_models/drivearena/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md,...}`。

---

## 7. 证明了什么 / 没证明什么

### 证明

- ICCV 2025 / arXiv 2408.00415v1 / 作者单位 / paper license；
- repo commit `bab94c5`、根 Apache-2.0 与 LimSim GPL-3.0 冲突、嵌套第三方组件、HF 权重链接/未下载；
- TrafficManager config/loop/scoring、WorldDreamer FastAPI/6 图 224×400 配置、UniAD/VAD API/重排/默认端口；
- 端口/配置/文档命令不一致、GUI display、拆分遗留环境；
- 论文 150-scene 保真结果与 4 条闭环路线 PDMS/RC/ADS、reader 表格 ADS 笔误；
- 无本地权重/GPU/SUMO/CARLA。

### 没证明

- 实际 SUMO/LimSim/WorldDreamer/UniAD/VAD 启动与闭环运行、推理延迟/显存；
- HF 权重大小/license/hash；
- 自定义 S7 6V driver 经 DriveArena 的可用性；
- S5 work-zone/驾驶语义。

---

## 8. 参考

- <https://arxiv.org/abs/2408.00415>
- <https://github.com/PJLab-ADG/DriveArena>（commit `bab94c5`）
- <https://huggingface.co/jokester-yxm/DriveArena>（未下载）
- `repos/ad_models/drivearena/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md,...}`
- `experiments/ad_models/test_drivearena_contract.py`
