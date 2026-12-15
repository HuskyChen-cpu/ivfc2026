# TrajWAM：Qwen2.5-VL-3B + 轨迹条件化 DINOv3 BEV 辅助学习，B2D 旧 220 DS 91.53 / SR 75.45%，RTX5090 3.51s/帧（watchlist）

更新：2026-12-15  
来源：arXiv **2611.24192v1**（2026-11-18）、论文 PDF、GitHub `FangWD520/TrajWAM` commit `33f163cd` snapshot + bundled `bench2drive220.xml`。只读/CPU；未下载权重、未跑 CARLA/GPU/模型推理。  
结论先行：TrajWAM 用 **Qwen2.5-VL-3B** 驾驶规划器，训练期加入**轨迹条件化世界动作模型辅助分支**：ActionEncoder 把 4 点 ego 轨迹编码 → latent FiLM 调制共享 VLM 的 future-query 状态 → 冻结投影读出去匹配 **DINOv3 ViT-L/16** 的 BEV 未来特征（当前锚点 + 4 个未来时刻 0.5/1.0/1.5/2.0s）；日志轨迹做 factual 重建，扰动轨迹做单侧 feature separation；native 推理保留固定 1305 future-query tokens，但**绕过 DINO teacher/readout/ActionEncoder/FiLM/aux decoders**，直接自回归生成 reasoning + 4 个 waypoint（0.5s 间隔、2s）再过 PID。**Bench2Drive 旧 220**（repo bundled XML 与旧 220 route IDs 220/220 一致，与 0.0.4 val 仅 2/220 重叠）**DS 91.53 / SR 75.45%**（166/220），non-ablated 对比 DeepSight 86.23/71.36、SparseDriveV2 89.15/70.00、DynVLA 88.34/72.73。但它是**单 seed 旧 220、评测-only 发布、8.8GB Baidu 权重（Qwen Research License + DINOv3 License）、Qwen2.5-VL-3B、6 路 B2D 硬编码 1600×900 FOV70/110 + CAM_BEV + 真值 ego pose + 每步存 JPEG、RTX5090 单帧生成 3.51s（约 0.28 Hz）**，不是 S7 fixed-rig/10Hz 部署候选；只留强 B2D 参考与训练方法 watchlist。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **TrajWAM: Trajectory-Conditioned World Action Modeling for Vision-Language Driving**（PDF/仓库标题；**arXiv 元数据标题为 Trajectory-Conditioned Future Learning for Vision-Language Driving**，不一致） |
| arXiv / 会议 | **2611.24192v1**（2026-11-18，cs.CV/cs.RO，22 页含附录）；arXiv preprint（无 venue/acceptance 信息）；paper license arXiv nonexclusive-distrib 1.0 |
| 作者/单位 | Xuerui Fang, Gulimila Kezierbieke, CHEN WANGXING, Hui Li；新疆农业大学、ToReality（杭州）网络科技、江南大学；通讯 glml@xjau.edu.cn / lihui.cv@jiangnan.edu.cn |
| 代码 | `FangWD520/TrajWAM`，代码根 **Apache-2.0**，commit `33f163cd5628641397451d9659f66d76342ec5f1`（2026-11-20T13:01:37Z），repo 7,481 KB/2 stars；**仅发布闭环评测 runtime**（模型加载、agent、bundled B2D 评测/路线、launcher/聚合）；**训练与 aux prediction 入口不在发布内**；来源基于 DeepSight/Transformers/Bench2Drive/CARLA |
| 权重 | **Baidu Netdisk** `TrajWAM-v1.0.0.zip`（`pan.baidu.com/s/10GRbfS7DTxYw7yINi5rpQw?pwd=1234`，提取码 1234），与 Git 分开；**未下载**；模型权重适用 **Qwen RESEARCH LICENSE AGREEMENT + DINOv3 License**（根 Apache-2.0 不替代模型条款）；模型卡称 checkpoint `wam-stage1-v6/checkpoint-3542`，**4,085,644,803 参数（4.086B）/ 8.800 GB payload**（Base Planner 4.063B/8.755GB，+22.52M/+45.04MB），BF16 两片 safetensors + SHA256 |
| B2D XML | bundled `bench2drive/leaderboard/data/bench2drive220.xml` 220 unique IDs；与旧 220 参考 XML **220/220** 相同，与 0.0.4 val 仅 **2/220** 重合 → **旧 220，不是 0.0.4** |

---

## 2. 方法

- **Base Planner（Phase I）**：Qwen2.5-VL-3B；reasoning/waypoint 监督 + trajectory-agnostic DINOv3-aligned BEV future reconstruction（DeepSight-style）。
- **TrajWAM（Phase II）**：
  - **ActionEncoder**：4 个未来 waypoint `A*_t ∈ R^{4×2}`（米，ego 当前帧 `[forward, lateral]`）flatten/normalize（`σ=10`）→ 2 层 MLP 到 hidden D=2048；
  - **Latent FiLM**：`[Δγ, β] = Flat(e_t(A))`，zero-init；对共享 VLM 的 future-query token 状态 `Q` 做 `(1+Δγ)⊙Q + β`；在 planner-logit 计算之后作用于辅助 readout；
  - **Readout/投影**：冻结线性投影 `V: R^D -> R^1024`，预测 DINOv3-aligned BEV 特征；监督时刻 `T={0,0.5,1.0,1.5,2.0}s`（当前锚点 + 4 个未来），DINOv3 ViT-L/16 教师取 CLS + 256 patch tokens × 1024 通道（valid mask，排除 register tokens）；
  - **Factual reconstruction**：用日志执行轨迹 `A*` 的预测 `Ŷ(A*)` 与冻结 DINOv3 目标 `Y*` 做 MSE `Lfact`；
  - **Perturbed-query separation**：构造无标签扰动轨迹 `A^-`（forward 距离独立缩放 U(0.7,1.3)，lateral 加 σ=2 m 高斯噪声）；`Lsep = [m_sem - d_sem(sg(Ŷ(A*)), Ŷ(A^-))]_+`，`m_sem=0.05`，`λsep=0.5`，单侧只通过扰动预测回传；
  - **总目标** `L = Lrec + 2*Lfact + λsep*Lsep`；梯度只更新最后 4 层 planner、ActionEncoder 和 latent FiLM（vision tower 与 multimodal projector 冻结；DINOv3 冻结）；
  - **训练**：Phase II 24 epochs、226,656 B2D examples、**8×A100** BF16、effective batch 64、AdamW cosine + 10% warm-up，最后 4 层 lr 2e-5、ActionEncoder/FiLM lr 2e-4；无 val-based checkpoint 选择；full 220 用 seed 42，120-route 对照用 seed 42/43。
- **Native 推理**：保留固定 **1,305 个 future-query tokens** 在 prompt 中，但**绕过** DINO teacher/readout/ActionEncoder/FiLM/aux decoders；Qwen2.5-VL-3B 自回归生成 reasoning + waypoints，继承 PID 转油门/刹车/转向。

---

## 3. 输入/输出契约与代码级发现

| 项 | 事实 |
|---|---|
| 相机（`sensors()`） | **6 路 1600×900**：`CAM_FRONT` (x0.80,y0,z1.60,yaw0,FOV70)、`CAM_FRONT_LEFT` (x0.27,y−0.55,z1.60,yaw−55,FOV70)、`CAM_FRONT_RIGHT` (x0.27,y+0.55,z1.60,yaw55,FOV70)、`CAM_BACK` (x−2.0,y0,z1.60,yaw180,**FOV110**)、`CAM_BACK_LEFT` (x−0.32,y−0.55,z1.60,yaw−110,FOV70)、`CAM_BACK_RIGHT` (x−0.32,y+0.55,z1.60,yaw110,FOV70)；另有 `IMU`、`GPS`、`SPEED` |
| B2D 额外传感器 | 当 `IS_BENCH2DRIVE` 设置时追加 **`CAM_BEV`** 1600×900 FOV110 pitch −90 z3.0；`tick()`/`save_cur_frame()`/`save()` 会读/存它 → B2D 运行必需 |
| 历史/多视角输入 | **4 张历史 `CAM_FRONT`**（prompt/代码：2.0/1.5/1.0/0.5s ago；不足用 `assets/hisblack.jpg` 占位）+ **当前 6 路环视** = **10 张图**；prompt 明示 “current frame six-view images” 与 6 个相机 token；无 LiDAR/radar 输入模型 |
| 路线/ego/指令 | `RoutePlanner` 由 GPS + route 计算 near command/target；prompt 包含由 sampled route waypoints 经**硬编码 topdown cam2ego + 内参**投影得到的 target pixel tokens、历史 ego 轨迹、当前 speed/acceleration、`<CoT_flag_True>`；指令 “generate BEV image and plan waypoints (0.5s intervals) for the next 2 seconds” |
| 预处理 | Qwen processor `resized_height=364, resized_width=644`（与 agent sensors 1600×900 区分）；pending 图像由磁盘 JPEG 读回 |
| 硬编码/特权 | `lidar2img`、`lidar2cam`（6 相机）、`lidar2ego`、topdown `cam2ego`/内参均硬编码 B2D rig；`get_bounding_boxes()` 通过 `self.manager.ego_vehicles[0]` 读**仿真器真值 ego pose/extent/world2ego**；每步把 7 路相机（含 CAM_BEV）按 JPEG quality 20 写到 `SAVE_PATH/Scenarios/.../camera/<CAM>/*.jpg`，随后从磁盘路径读回推理；`SAVE_PATH` 必须设置（launcher 设置） |
| 模型加载 | `native_loading.load_native_model`：检查 checkpoint 全文件/index/safetensors header，要求 config `wam_enabled=True` 拒绝 public init weights，`Qwen2_5_VLForConditionalGeneration.from_pretrained(..., attn_implementation="sdpa", local_files_only=True)`，缺/多/不匹配 tensor 直接报错，要求完整模型在 `cuda:0`；**不需要 FlashAttention** |
| 环境 | CARLA **0.9.16**、Python 3.10/3.11、**torch 2.7.1+cu128**、torchvision 0.22.1、**transformers 4.56.0**；`scripts/setup.sh` 安装 requirements 后把 vendored Qwen2.5-VL/DINOv3 5 个文件 patch 到已安装 Transformers（备份+校验）；每 GPU 一个 planner + 一个 CARLA evaluator |
| 输出 | `model.generate(max_new_tokens=15000)`；文本取 `'future waypoints: '` 到 `'. </answer>'`，正则解析成 `[[float(matches[i+1]), float(matches[i])], ...]`（4×2，0.5s 间隔 2s）；**未观察到解析失败 fallback**；PID 输出 `steer∈[-1,1]`、`throttle∈[0,0.75]`、`brake∈[0,1]`；实测平均输出 tokens 93.25 |

---

## 4. 结果

| Benchmark | 结果 |
|---|---|
| Bench2Drive 旧 220（bundled `bench2drive220.xml`） | **DS 91.53 / SR 75.45%**（166/220 strict success），Efficiency 171.41，Smoothness 15.27；24 条有 disqualifying infraction；30 条未完成（12 route deviation / 12 timeout / 5 vehicle blocked / 1 agent crash） |
| Multi-ability mean | **69.92%**：Merging 75.00、Overtaking 82.22、Emergency Brake 65.00、Give Way 50.00、Traffic Sign 77.37 |
| 论文对比 | DeepSight 86.23/71.36；SparseDriveV2 89.15/70.00；DynVLA 88.34/72.73；SimLingo 85.94/66.82；ORION 77.74/54.62；ReasonPlan 64.01/34.55 |
| 220 route 消融 | Base Planner Phase I 85.94/70.91%；planning-only FT 86.22/71.36%；unconditioned future FT 85.34/73.18%；TrajWAM w/o separation 89.34/74.55%；full **91.53/75.45%** |
| 120 route 两 seed | planning-only 82.90±0.37 DS；full correct pairing 88.45±0.34；shuffled pairing 84.20±0.25；相对 planning-only FT +5.31 DS/+4.09 SR 点（+9 条成功路线，full 220）；论文 120 subset +5.55 DS |
| 延迟（RTX 5090 BF16 batch1 SDPA） | generation **3.5086 s**，file-to-waypoints **3.7676 s**，PID 0.1982 ms，peak allocated **8.2217 GiB**，平均输出 93.25 tokens；DeepSight 3.4926 s / 3.7539 s / 8.1813 GiB |

- 注意：headline 91.53/75.45 是 **旧 220** 单 seed；repo XML 与旧 220 220/220 匹配、与 0.0.4 val 仅 2/220 匹配；不能与 S7/0.0.4 结果混排。
- 评测-only 发布；训练代码、aux prediction 入口、训练日志不在 repo；权重单独 Baidu；未下载未本地验证。
- 论文局限：full 220 只 1 个 training seed；120-route 对照 2 seed；初始模型预训练路线覆盖未知；query diagnostics 只测无标签扰动轨迹响应；无真实世界迁移/work-zone/NAVSIM。

---

## 5. 对 S7/S5 的判断

**S7：不是可部署候选，作为强 B2D 参考与训练方法 watchlist。**

- **延迟硬 blocker**：RTX 5090 BF16 单帧 3.51s（约 0.28 Hz），远低于 S7 10Hz；3090 未测且预期更慢；
- **rig 不匹配**：6 路 1600×900 FOV70/110 + CAM_BEV + 硬编码 `lidar2img/lidar2cam/lidar2ego`/topdown 标定；S7 fixed-rig 6V FOV64.56/89.34/K/位置不同；4 历史 CAM_FRONT + 当前 6V 的 10 图输入契约也需重做；
- **运行时依赖特权信息 + 磁盘 I/O**：`manager.ego_vehicles[0]` 真值 pose/extent，`CAM_BEV` 传感器，每步保存并读回 7 路 JPEG 到 `SAVE_PATH`，对 S7 服务化/实时接口额外改造；
- **版本/许可**：旧 220 XML（91.53/75.45 不能当 0.0.4 val）；权重 8.8GB Baidu、Qwen Research License + DINOv3 License（非 Apache-2.0）；模型 4.086B、BF16 8.22GiB 显存虽可在 24GB 卡上装下，但延迟不可接受；
- 可借鉴训练思路：**轨迹条件化 future-query + DINOv3 BEV 辅助重建 + 扰动轨迹单侧 separation**，native 推理不增加分支（但需训练代码，未发布）；
- 不替代 AlignDrive/SparseDriveV2/HiP-AD。

**S5：方法参考。**

- 轨迹条件辅助未来表征学习（有 logged future 的 factual + 无标签反事实轨迹 separation）与 B2D 评测 failure 分析可借鉴；
- 无 work-zone/S5 评测、无 CARLA 本地运行；不改 S5 教师/采集路线。

---

## 6. CPU-only 校验

`test_trajwam_contract.py` 已运行通过（读 snapshot + 论文/仓库事实 + 旧 220 XML 对比，CPU only）：

```text
OK: TrajWAM paper/code/license/contract check (CPU only).
  arXiv 2611.24192v1 (PDF title World Action Modeling; arXiv metadata Future Learning); code Apache-2.0 commit 33f163cd
  eval-only release; weights Baidu (not downloaded) Qwen Research + DINOv3 licenses; 4.086B / 8.8GB BF16
  Qwen2.5-VL-3B + trajectory-conditioned DINOv3-aligned BEV aux; native inference bypasses aux branch
  6 cams 1600x900 FOV70/110 + CAM_BEV + IMU/GPS/SPEED; 4 hist CAM_FRONT + 6V; 4x2 waypoints @0.5s 2s
  B2D old 220 (220/220 old IDs, 2/220 overlap 0.0.4) DS 91.53/SR 75.45%; RTX5090 3.51s/8.22GiB; not S7 10Hz/6V
```

事实文件：`repos/ad_models/trajwam/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md,...}`。

---

## 7. 证明了什么 / 没证明什么

### 证明

- arXiv 2611.24192v1 元数据/PDF 标题差异、作者/单位、paper license；
- repo commit `33f163cd`、代码 Apache-2.0、eval-only scope、权重 Baidu/Qwen Research + DINOv3 许可/8.8GB/4.086B/2 shards SHA；
- 方法细节、训练超参（8×A100/24 epochs/226,656 samples）、220/120 结果与 RTX5090 延迟/8.22GiB；
- agent 6 相机 1600×900 FOV70/110 规格、CAM_BEV/IMU/GPS/SPEED、4 hist CAM_FRONT+6V、364×644 预处理、硬编码标定/manager 真值/JPEG 存放、输出解析/PID clip、SDPA/Transformers 4.56.0 patch；
- bundled `bench2drive220.xml` 220 unique IDs 与旧 220 220/220 相同、与 0.0.4 val 2/220 重合；
- 无本地权重/GPU/CARLA。

### 没证明

- 权重下载/加载/真实推理/3090 延迟/显存；
- 真实 CARLA 0.9.16 闭环评测与 0.0.4 结果；
- 训练/aux prediction 复现；
- 固定 rig S7 适配/10Hz；
- work-zone/S5。

---

## 8. 参考

- <https://arxiv.org/abs/2611.24192>
- <https://github.com/FangWD520/TrajWAM>（commit `33f163cd`）
- <https://pan.baidu.com/s/10GRbfS7DTxYw7yINi5rpQw?pwd=1234>（权重链接；未下载）
- `repos/ad_models/trajwam/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md,README.md,docs/,licenses/,src/wam/,bench2drive/}`
- `experiments/ad_models/test_trajwam_contract.py`
