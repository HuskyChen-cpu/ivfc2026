# HUGSIM：3DGS 闭环模拟器（非 CARLA），6 相机 800×450 近 fixed-rig FOV，Gymnasium + FIFO，CUDA/3DGS 资产重

更新：2026-12-15  
来源：arXiv **2412.01718v1**（2024-12-02，paper arXiv nonexclusive）及 GitHub `hyzhou404/HUGSIM` commit `62c690d` 代码/config snapshot。只读/CPU；未装 pixi/CUDA、未下载场景资产、未跑模拟器/GPU/CARLA。  
结论先行：HUGSIM 是**基于 3D Gaussian Splatting 的闭环模拟器**（Gymnasium env `hugsim_env/HUGSim-v0`），**不是 CARLA**（snapshot 无 CARLA import）。它提供 **6 个 nuScenes 命名相机**、800×450 渲染，nuScenes 相机配置前视 FOV **65.12°**、后视 **90.22°**、侧视 64.9–65.2°，与 S7 fixed-rig（前 64.56°、后 89.34°）很接近，相机名也一致；但 observation 只有 **RGB/semantic/depth，无 LiDAR/radar**，action 是 `steer_rate` + `acc`（dt=0.25s，4Hz），`closed_loop.py` 仅内置 `uniad/vad/ltf` 客户端，且需 CUDA 源码编译 gsplat/pytorch3d/tiny-cudann/simple-knn/apex 与 3DGS 场景/车辆资产（Hugging Face 分发，部分竞赛场景私有）。它可作为**非 CARLA 的 6V 视觉闭环/域外评测候选**（ExploreVLA 已在其上做 zero-shot HD-Score），但无施工区场景、非 CARLA/S5，需大量移植/资产下载，当前仅 watchlist。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **HUGSIM: A Real-Time, Photo-Realistic and Closed-Loop Simulator for Autonomous Driving** |
| arXiv | **2412.01718v1**（2024-12-02，cs.CV/cs.RO） |
| 作者/单位 | Hongyu Zhou, Longzhong Lin, Jiabao Wang, Yichong Lu, Dongfeng Bai, Bingbing Liu, Yue Wang, Andreas Geiger, Yiyi Liao；浙江大学/Huawei/图宾根大学/Tübingen AI Center |
| 论文 license | arXiv nonexclusive-distrib 1.0 |
| 代码 | `hyzhou404/HUGSIM`，**MIT**（X-D Lab, Zhejiang University），commit `62c690d`（2025-11-08） |
| 模拟类型 | **3DGS 闭环模拟器** + Gymnasium env；不是 CARLA |
| 数据/场景 | 论文：>70 sequences、>400 scenarios，来源 KITTI-360/Waymo/nuScenes/PandaSet；难度 easy/medium/hard/extreme；代码仅附 5 个 nuScenes benchmark YAML 样例；资产在 HF `XDimLab/HUGSIM` / `hyzhou404/HUGSIM` sample_data |

---

## 2. 接口与传感器（代码核对）

| 项 | 事实 |
|---|---|
| env ID | `hugsim_env/HUGSim-v0`（`closed_loop.py`: `gymnasium.make(...)`） |
| observation | `rgb` / `semantic` / `depth` 每种 6 相机；**无 LiDAR/radar**，无 HD map observation（`load_HD_map` 仅场景配置） |
| 相机（4 套配置一致） | `CAM_BACK`, `CAM_BACK_LEFT`, `CAM_BACK_RIGHT`, `CAM_FRONT`, `CAM_FRONT_LEFT`, `CAM_FRONT_RIGHT`；**800×450** |
| nuScenes FOV | 前 65.12°，后 90.22°，前左 64.91°，前右 64.96°，后左 65.03°，后右 65.24° |
| Waymo/PandaSet FOV | 前 58.12°，后 82.22°/80.22° |
| action | `steer_rate`（配置 `min_steer=-15,max_steer=15`，代码转弧度），`acc` ∈ [-2.0, 2.0]；`dt=0.25`（4Hz），`fric=0.2`, `Lr=Lf=1.35`, `max_speed=0.5` |
| info | `ego_pos/ego_rot/ego_velo/ego_steer/accelerate/steer_rate/timestamp/command/ego_box/obj_boxes/cam_params/collision/rc` |
| 控制 | `traj2control(plan_traj, info)` → LQR/iLQR 产生 `acc, steer_rate`；轨迹到全局 `traj_transform_to_global` |
| 闭环协议 | `closed_loop.py` 建 FIFO `obs_pipe`/`plan_pipe`，pickle `(obs, info)` → `plan_traj`；最大 **400 steps**（`cnt > 400` 结束） |
| CLI 支持 | `--ad uniad / vad / ltf`；其他报 `NotImplementedError`（ExploreVLA 用同 FIFO 协议需自定义启动，非现成 CLI 选项） |
| 控制/评价 | `hugsim_evaluate` 输出 `nc/dac/ttc/c/pdms/rc/hdscore`；`HD-Score = mean PDMS × route_completion`，PDMS=NC×DAC×(5·TTC+2·Comfort)/7；权重 `ttc=5,c=2,ep=5` |

---

## 3. 依赖/资产/运行成本

- **pixi** 环境：Python 3.11.10、torch 2.4.1+cu118、torchvision 0.19.1、gymnasium 1.1.1；
- **CUDA 源码编译**：`gsplat`（HUGSIM_splat fork）、`pytorch3d`、`tiny-cudann`、`simple-knn`、apex（InverseForm 需要）；README 要求先装 pypi 再取消注释源码包后 `pixi install`，再 `pixi run install-apex`；
- **资产**：3DGS 场景重建/导出 + 3DRealCar 车辆 + `scene.pth`/`ground_param.pkl`/`cfg.yaml`；HF 下载/预处理 KITTI-360/Waymo NOTR/nuScenes ASAP 12Hz/PandaSet；`configs/sim/*_base.yaml` 默认是作者内部 `/nas/users/hyzhou/...` 与 `/nas/datasets/...` 路径；
- **benchmark YAML**：仓库 `configs/benchmark/nuscenes/` 仅 5 个样例（scene-0013/scene-0383，easy/medium/hard/extreme）；
- 论文 Table 10 渲染时间分项 6.25 ms 基础 → 10.17 ms 全套（硬件未在抽取文本注明）；**本机未安装/未测**。

---

## 4. Benchmark / 指标

- 论文 Table 13 平均 HD-Score（easy / medium / hard / extreme）：
  - UniAD：0.487 / 0.295 / 0.273 / 0.143；
  - VAD：0.243 / 0.099 / 0.104 / 0.082；
  - LTF：0.528 / 0.246 / 0.198 / 0.081；
- ExploreVLA 论文的 HUGSIM zero-shot HD-Score（按域汇总，非同一四难度表）：KITTI-360 0.105 / Waymo 0.360 / nuScenes 0.517 / PandaSet 0.821；
- 说明：HUGSIM 是强域外/闭环压力测试，现有模型分数普遍低；不是 CARLA/B2D 的替代分数。

---

## 5. 对 S7/S5 的判断

**可作为非 CARLA 的 6V 视觉闭环/域外评测候选，但不是当前主线。**

- **有利**：6 相机名与 fixed-rig 一致；nuScenes 相机配置前视 FOV 65.12° 与 S7 64.56° 仅差 0.56°，后视 90.22° vs 89.34° 差 0.88°，比 CARLA/Leaderboard 的模型 FOV 差异更小；可提供 6 路 RGB（+semantic/depth）；
- **硬限制**：
  1. **无 LiDAR/radar**，只有 RGB/semantic/depth；需要 LiDAR 的模型不能直接用，纯 6V 模型也需重构输入/标定；
  2. **action/step 接口**是 `acc, steer_rate` @4Hz，不是 S7 的 throttle/brake/steer 控制器；需包一层 `traj2control` 并处理 400-step 上限；
  3. `closed_loop.py` 只内置 uniad/vad/ltf；S7/ExploreVLA 需自定义 FIFO 客户端或改脚本；
  4. **无施工区/work-zone/S5 场景**；场景来自 4 个真实驾驶数据集，非 CARLA Town11/12/13；
  5. CUDA 源码编译（gsplat/pytorch3d/tiny-cudann/apex）+ 3DGS 场景/车辆资产重、需 HF 下载/重建；部分场景为竞赛私有；
  6. 非 CARLA，不能替代 B2D/Longest6/F2D 的 CARLA 官方评测。
- **结论**：只进 **非 CARLA 视觉闭环/域外评测候选 watchlist**；若后续要评估 S7 6V 在 3DGS 域的泛化，先做 1 个已发布场景 + 6V 单帧/短 rollout 的 GPU 隔离 smoke，并记录 FOV/K/外参差异；当前不投入。

---

## 6. CPU-only 校验

`test_hugsim_contract.py` 已运行通过（读 snapshot 代码/config/论文，CPU only）：

```text
OK: HUGSIM code/interface/compatibility check (CPU only).
  MIT commit 62c690d; arXiv 2412.01718v1; 3DGS Gymnasium env, not CARLA
  6 cameras 800x450; nuScenes front FOV 65.12 (S7 64.56), back 90.22 (S7 89.34)
  observation rgb/semantic/depth only (no LiDAR/radar); action steer_rate/acc dt=0.25
  FIFO obs_pipe/plan_pipe; closed_loop CLI only uniad/vad/ltf; max 400 steps
  CUDA source builds gsplat/pytorch3d/tinycudann/apex; scenes not downloaded
  not a work-zone/CARLA simulator; no runtime/GPU/CARLA
```

事实文件：`repos/ad_models/hugsim/FACTS.json`、`repo_audit.json`。

---

## 7. 证明了什么 / 没证明什么

### 证明

- arXiv 2412.01718v1、repo MIT commit `62c690d`、paper nonexclusive；
- 3DGS Gymnasium 环境 `hugsim_env/HUGSim-v0`，非 CARLA（snapshot 无 CARLA import）；
- 6 相机名/800×450/FOV；observation 仅 rgb/semantic/depth；action steer_rate/acc dt=0.25；
- closed_loop FIFO obs_pipe/plan_pipe、400 steps、仅 uniad/vad/ltf CLI；
- HD-Score 公式/输出；依赖 pixi/CUDA 源码编译/3DGS 资产；config 内有 `/nas` 内部路径；
- 论文/ExploreVLA HUGSIM 数字。

### 没证明

- 本机安装/pixi/CUDA 编译/运行；
- 场景/车辆资产下载与重建；
- S7/ExploreVLA 的 FIFO 集成本地跑通；
- 延迟/显存；
- 任何模型在 HUGSIM 上的本地闭环分数；
- 官方论文未列 venue/硬件明细。

---

## 8. 参考

- <https://arxiv.org/abs/2412.01718>
- <https://github.com/hyzhou404/HUGSIM>（commit `62c690d`）
- `repos/ad_models/hugsim/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md,closed_loop.py,configs/,sim/,pixi.toml,data/README.md}`
- `experiments/ad_models/test_hugsim_contract.py`
