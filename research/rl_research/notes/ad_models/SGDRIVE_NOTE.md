# SGDrive：CVPR 2026 InternVL3-2B 层级世界认知 + DiT，NAVSIM PDMS 87.4/91.1，4 帧前视、1–2TB hidden cache

更新：2026-12-15  
来源：arXiv **2601.05640v2**（2026-01-12）、CVPR 2026 论文、GitHub `LogosRoboticsGroup/SGDrive` commit `d25cdce` 代码/config snapshot。只读/CPU；未下载权重/缓存、未跑 CARLA/GPU。  
结论先行：SGDrive 在 **InternVL3-2B** VLM 上以 **scene→agent→goal** 层级 world queries（当前+未来 world 子查询 + block-wise attention mask）做 driving world cognition，再用 **DiT diffusion planner** 生成轨迹。仅**前视相机（实际 4 帧历史 cam_f0）**、无 LiDAR，NAVSIM v1 **PDMS 87.4（IL）/ 91.1（RFT/RL）**，NAVSIM v2 **EPDMS 86.2**，navhard_two_stage 27.1。关键限制：代码 MIT + paper arXiv nonexclusive；但 HF 权重未核（README/文档有 "(coming soon)" 矛盾）；**`cam_type='single'` 参数在 agent 中未存储/未使用**，实际 feature builder 固定读取 4 帧 `cam_f0`；eval 依赖 VLM + DiT 两套 checkpoint 与 **hidden-state cache**（文档警告 **1–2 TB 磁盘**），训练论文 32×H20；仅 NAVSIM，无 CARLA/B2D 闭环。只进单前视 VLM/世界认知架构 watchlist。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **SGDrive: Scene-to-Goal Hierarchical World Cognition for Autonomous Driving** |
| arXiv / 会议 | **2601.05640v2**（v1 2026-01-09，v2 2026-01-12）/ **CVPR 2026** |
| 作者/单位 | Jingyu Li, Junjie Wu, Dongnan Hu, Xiangkai Huang, Bin Sun, Zhihui Hao, Xianpeng Lang, Xiatian Zhu, Li Zhang；复旦大学/上海创智学院/理想汽车/同济大学/萨里大学 |
| 论文 license | arXiv nonexclusive-distrib 1.0 |
| 代码 | `LogosRoboticsGroup/SGDrive`，**MIT**（Copyright 2025 Logos Robotics Group），commit `d25cdce`（2026-10-24） |
| 权重/数据 | README 链接 HF `SII-Whaleice/SGDrive/tree/main`；README 表格仍写 `Weight Download(coming soon)`，docs 也有 "(coming soon)"；HF API 超时，**未下载/未核**；eval 脚本要求独立 `VLM_PATH` + `CHECKPOINT` glob |

---

## 2. 方法

- **Backbone**：**InternVL3-2B**（300M InternViT + Qwen2.5 LLM）。
- **层级 world cognition**：
  - 5 个层级 world 子查询：当前 scene/agent/goal + 未来 world 预测；
  - 结构化 **block-wise attention mask**：不同知识类别互不串扰，但可访问 visual/text 上下文；
  - 监督：scene geometry、安全关键 agent（车辆/行人/骑行者，仅前视 frustum 与 ego 轨迹相关）、short-term goal（约 4s 后 ego pose）。
- **Planner**：DiT diffusion planner（small/large），`action_dim=3`、`action_horizon=8`，DDIM 采样。
- **训练**：Stage 1 3.1M QA 驾驶预训练 1 epoch + 85k 轨迹 QA 3 epochs；Stage 2 冻结 VLM，单训 DiT **220 epochs**；论文 4 节点×8 **H20 = 32 GPU**；代码脚本默认 2 GPU/node，`TRAIN_TEST_SPLIT=navmini`。
- **RL/RFT**：脚本支持 `agent.grpo=True`/`run_training_sgdrive_rl.py`（与 RecogDrive 同 RL 配置），论文报 **91.1 PDMS**；eval 脚本默认 `grpo=False`。

---

## 3. 输入/输出契约（代码级发现）

| 项 | 事实 |
|---|---|
| 相机 | 前视 `cam_f0`；**4 帧历史**（`for i in range(4): cameras[i].cam_f0.image`），不是 4 路不同相机 |
| 图像预处理 | InternVL `load_image(image_file, input_size=448, max_num=4)` dynamic preprocess，448×448 patches，bf16；非 fixed-rig 标定 |
| Ego/历史 | `history_trajectory` 取 `ego_statuses[:4]` 最近 4 个 ego pose `(x,y,heading)`；`status_feature` = command one-hot(4) + velocity(2) + acceleration(2) = 8 维 |
| 输出 | `TrajectorySampling(time_horizon=4, interval_length=0.5)` → **8×3** `(x,y,heading)`，4s@0.5s；prompt 要求 "Predict 8 future trajectory points" |
| 配置 quirk | `sgdrive_agent.yaml` 与 eval/train 脚本设 `cam_type='single'`，但 `SGDriveAgent.__init__` 仅接受参数，**从未 `self.cam_type=...` 或使用**（源码中 `cam_type` 只出现 1 次在签名）；feature builder 无 `cam_type` 分支，固定 4 帧 `cam_f0` |
| 缓存/权重 | eval 脚本 `cache_hidden_state=True`、`use_cache_without_dataset=True`，需要 `VLM_PATH`（internvl_wm）和 `CHECKPOINT`（`sgdrive_agent_dit_checkpoint/*.ckpt`）；docs 警告 hidden-state 缓存约 **1–2 TB 磁盘** |
| 数据/评测 | 仅 NAVSIM v1/v2/hard；仓库无 CARLA/B2D agent/config |

---

## 4. 结果

| Benchmark | 结果 |
|---|---|
| NAVSIM v1 VLM Q&A SFT | PDMS **85.5** |
| NAVSIM v1 **IL (SFT)** | **PDMS 87.4**；NC 98.6 / DAC 95.1 / TTC 95.4 / Comf 100 / EP 81.2 |
| NAVSIM v1 **RFT/RL** | **PDMS 91.1**；NC 98.6 / DAC 97.8 / TTC 96.2 / Comf 100 / EP 85.8 |
| NAVSIM v2（IL） | **EPDMS 86.2**；NC 98.6 / DAC 94.3 / EP 86.0 / TTC 97.9 / HC 98.3 / TL 99.9 / DDC 99.5 / LK 96.1 / EC 85.9 |
| NAVSIM v2 navhard_two_stage（IL） | EPDMS **27.1** |

- 论文主结果仅 2B；比 InternVL3-8B/QwenVL2.5-8B 等大模型高；但全部为 NAVSIM（非 CARLA/B2D 闭环）。
- 无本地权重/推理/延迟/显存实测。

---

## 5. 对 S7/S5 的判断

**SGDrive：单前视 VLM 世界认知 + DiT 架构参考，不是 S7 6V 候选。**

- **非 6V**：只用 4 帧前视 `cam_f0`，丢弃 fixed-rig 其余 5 路；无 LiDAR；FOV/标定未对齐；
- **输出**：8×3 @0.5s 4s 时间轴与 S7 6×2@0.5s 有重叠（前 6 点 3s），但坐标轴/横向符号需 adapter 核对；2B VLM + DiT 在 3090/8GB 未测，不能当轻量；
- **工程成本**：论文训练 32×H20；hidden-state cache 1–2TB；eval 需两套 checkpoint（VLM + DiT）且 HF 权重未核；`cam_type` 参数未使用说明 config 易误导；
- **可借鉴**：scene-agent-goal 层级 world queries、block-wise attention、world knowledge dense supervision、DiT 轨迹头、VLM/DiT 解耦+缓存；
- **关键词**：watchlist/架构参考；无 CARLA/B2D，不替代 AlignDrive/SparseDriveV2/HiP-AD。

**S5**：无施工区/work-zone 评测/数据；方法可借鉴，但不改变 S5 教师/采集路线。

---

## 6. CPU-only 校验

`test_sgdrive_contract.py` 已运行通过（读 snapshot + 论文 PDF/abs，CPU only）：

```text
OK: SGDrive paper/code/checkpoint/contract check (CPU only).
  CVPR 2026; arXiv 2601.05640v2; repo MIT commit d25cdce; HF weights unverified
  InternVL3-2B + DiT; 4 history cam_f0 frames; 8x3 trajectory 4s@0.5s
  cam_type arg present but unused; actual input 4x front cam_f0
  NAVSIM v1 PDMS 85.5/87.4 IL/91.1 RL; v2 EPDMS 86.2; navhard 27.1
  separate VLM+DiT checkpoints; 1-2TB hidden cache; 32xH20 training
  not 6V/CARLA/B2D; no weights/GPU/CARLA
```

事实文件：`repos/ad_models/sgdrive/FACTS.json`、`repo_audit.json`。

---

## 7. 证明了什么 / 没证明什么

### 证明

- CVPR 2026、arXiv 2601.05640v2、作者/单位、paper arXiv nonexclusive、repo MIT commit `d25cdce`；
- InternVL3-2B、scene-agent-goal world queries、block-wise attention、DiT planner（action_dim 3/horizon 8/DDIM）；
- NAVSIM v1 85.5/87.4/91.1、NAVSIM v2 EPDMS 86.2、navhard 27.1；
- 4 帧 `cam_f0` 输入、8 维 status_feature、8×3@0.5s 输出、eval 需 VLM+DiT+hidden cache、1–2TB 磁盘警告；
- `cam_type` 参数在 agent 中未存储/未使用；HF 权重未核/未下载。

### 没证明

- HF 权重/QA 数据集实际内容/许可/大小；
- 本地模型前向/3090 VRAM/延迟/缓存构建时间；
- S7 fixed-rig 6V/FOV/标定/横向符号适配；
- CARLA/B2D 闭环（论文提及 supplementary B2D 但在 arXiv 未验证，代码无 B2D 配置）；
- S5 work-zone。

---

## 8. 参考

- <https://arxiv.org/abs/2601.05640>
- <https://github.com/LogosRoboticsGroup/SGDrive>（commit `d25cdce`）
- <https://huggingface.co/SII-Whaleice/SGDrive/tree/main>（README 链接；未下载）
- `repos/ad_models/sgdrive/{FACTS.json,SOURCE.md,ABSTRACT.md,repo_audit.json,README.md,docs/,scripts/,navsim/}`
- `experiments/ad_models/test_sgdrive_contract.py`
