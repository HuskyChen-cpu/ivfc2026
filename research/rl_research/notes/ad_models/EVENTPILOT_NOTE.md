# EventPilot：事件相机动态驾驶推理与规划（NUS/CNRS/IPAL，1.76M QA 基准 + RVT/Qwen3.5-9B 事件 VLM；代码级/CPU scoring 检查；Apache-2.0 code，数据集 CC BY-NC-SA 4.0 未下载，checkpoints 未下载；event-camera VLM/benchmark watchlist）

更新：2026-12-16  
来源：arXiv **2612.13599v1**（2026-12-08；cs.CV；40 页/21 图/24 表；paper **arXiv nonexclusive-distrib 1.0**；abs 无 venue/acceptance；项目页 `https://eventpilot-drive.github.io/`）；作者 Dongyue Lu、Guian Fang、Ao Liang、Wei Chow、Lingdong Kong、Camille Simon Chane、Wei Tsang Ooi（National University of Singapore；IPAL, CNRS IRL 2955, Singapore；CNRS@CREATE；ETIS UMR 8051, CY Cergy Paris University, ENSEA, CNRS）；公开 repo **`DylanOrange/EventPilot` commit `9592bb21a79922b2b6c453db14c441c19b5b3d97`**（2026-12-08，root LICENSE **Apache-2.0**）；HF 数据集 `dylanorange/EventPilot`（README 称解压后约 **1.8 TB**，注释 **CC BY-NC-SA 4.0** 非商业，派生媒体遵循源数据集研究许可，**未下载**）；HF checkpoints `dylanorange/EventPilot-models`（RGB+Event/Event-only/Planner 三个，**未下载、checkpoint license 未核验**）；RVT-B/Qwen3.5-9B 权重未下载；CPU 静态/AST/YAML/JSON/scoring 检查通过，无数据集/权重/torch/GPU/CARLA 运行（**未实测**训练/推理）。  
结论先行：EventPilot 是**事件相机动态驾驶推理与规划大规模基准 + 单阶段事件 VLM/规划器**（非 CARLA 闭环规划器/环境）。基准 **1,763,327 QA 对**（1,474,822 train / 288,505 test）、**21 题型**、**6 驾驶闭环问题族**（2D Object Motion、3D Object State、Ego Motion & Interaction、Traffic Events、Ego Planning、Hard-to-See Targets）、**8 个数据集**（6 真实事件相机：DSEC/DSEC-3DOD、M3ED、PEOD、DDD20、EvTTC、CoSEC；2 个用标定 v2e 模拟事件：nuScenes、Argoverse 2）；答案直接由物理/几何真值计算（3D 框、轨迹、ego pose、HD map、车辆信号、实测 TTC），序列级 train/test 严格分离；条件控制评测分 **Clean / Real Adverse / Degraded**（eval.jsonl 4,608、test.jsonl 9,088、planning_test.jsonl 开环规划）。**EventPilot-VLM**：4 帧 RGB + 同步事件流；RVT 事件编码器；**gated local event injection** 在当前帧视觉 token 位置注入局部事件特征（可学习 scalar gate，centering/normalize）+ 每 50ms 的 **global temporal tokens**；**Qwen3.5-9B + LoRA**（视觉 encoder 冻结），单阶段联合训练 RVT/fusion/LoRA（无独立 alignment 阶段）；规划变体加轻量 **waypoint regression head**，一次回归 6 个未来 waypoint（0.5s 间隔），避免逐 token 文本解码；3 个 YAML 配置（RGB+Event、Event-only 灰帧、Planner），train 12,500 steps（planning 6,250），总 batch 64（samples_per_gpu2、torchrun 多卡），LoRA rank64/alpha128，lr LoRA2e-4/RVT6e-5/fusion4e-4，wd0.01，warmup250 cosine，bf16，rgb_degradation_probability0.3，no_ego_probability0.5，image_max_side768；Python3.11+CUDA12.8，requirements transformers==5.5.0/peft==0.19.1/accelerate==1.14.0/flash-attn==2.8.3.post1/flash-linear-attention==0.4.2/causal-conv1d==1.5.2/numpy==1.26.4/h5py==3.16.0/hdf5plugin==7.0.0/pillow==11.3.0 + torch/torchvision/scipy/pyyaml。论文/README 结果（未实测）：**Table 2（Evaluation Clean/Real Adverse/Degraded；balanced Test Avg）EventPilot RGB+Event 72.6/71.4/69.5/68.4**；Event-only 69.3/66.2/69.0/64.4；RGB-only 70.7/65.7/61.6/64.8；事件相对同架构 RGB-only **Clean +1.9 / Degraded +7.9**（Table S10 六种退化全部 69.5 vs 61.6）；基线 Gemini3.8 Flash 57.3/53.8/51.2/56.9、GPT-6.1 56.4/49.7/43.9/56.8、Qwen3.5-9B 41.9/40.3/29.6/42.3、ReCogDrive36.7/40.2/32.4/37.1、EventGPT-Plus24.1/23.9/24.3/32.2、EvQA events34.5/32.7/32.4/42.8、EvQA V+E39.4/41.6/28.8/44.3。**Table 3 EventDrive**（Perc./Und./Pred./Plan./L2 m）：EventPilot events **93.9/27.1/74.2/79.1/1.62** vs EventDrive-VLM64.0/48.5/58.5/63.6/6.89、LLaVA-OV-1.5 79.9/25.7/49.1/57.5/9.19；Event+frame EventPilot 96.6/77.3/75.2/84.3/1.28 vs EventDrive-VLM83.7/70.3/65.0/74.7/3.66。**Table 5 开环规划** avg L2(m)（1–3s，无 ego status 仅导航指令；Clean/Real Adverse/Degraded）：nuScenes 0.73/–/0.87（RGB-only0.79/–/1.22）；Argoverse2 0.89/–/1.02（0.94/–/1.44）；M3ED 0.73/0.56/0.81（0.77/0.62/0.92）；DDD20 3.83/4.90/3.53（4.83/5.35/6.22）。消融/扰动：Table S13 full schedule72.6/71.4/69.5；half-schedule base67.4/65.8/62.4，w/o local injection62.4/63.1/57.8、w/o global tokens65.6/64.8/61.5、w/o centering&gate51.9/49.0/50.3、w/o RVT pretraining62.4/60.2/56.2、w/o balanced data62.2/62.5/57.6；events every frame71.6/71.2/68.1、32 query tokens71.7/71.9/69.6、cross-attention72.7/71.4/69.7；Table S14 事件扰动（Clean/Real Adverse）unchanged72.6/71.4、bins shuffled71.1/68.3、time-reversed62.3/58.5、events removed50.0/51.0、RGB-only70.7/65.7。**Table S19 planning latency**：median single-GPU waypoints from head **113.3ms（RGB-only）/160.7ms（EventPilot）** vs 文本解码3,761/3,756ms（论文报告、未本地实测）。代码级/CPU 检查：snapshot `code/` **56 文件/0.53MB**（GitHub tree 69 entries/59 blobs/~3.6MB，排除3张 PNG 资产）；**39 Python/6,719 行 AST 通过**（行数=换行数+1/文件；wc -l 6,680）；**3 YAML 配置解析通过**；**6 个 dataprep JSON 解析通过**；root **Apache-2.0 LICENSE**；纯 stdlib `eventpilot/scoring.py` 合约测试通过（parse_number/tolerance/choice/json/distance/time/trajectory/summarize 六族与 planning L2）；README/docs 核对 1,763,327 QA/1.8TB/CC BY-NC-SA4.0/4,608/9,088/checkpoints；torch 未安装故 model/train/eval 未跑；snapshot 无 .pt/.pth/.h5/.png；无数据集/权重/GPU/CARLA。局限/边界：规划是录制日志上的**开环**评测（闭环需实时事件模拟器，论文明确说明）；仅前视相机（8 个源数据集共同前视，未覆盖环视 rig）；答案精度受源标注质量限制（用 dead-zone 阈值缓解）；数据集 **CC BY-NC-SA 4.0 非商业** ~1.8TB 未下载、派生媒体源数据集研究许可、HF checkpoints 与 RVT/Qwen3.5-9B 权重未下载/条款独立；多卡/CUDA12.8/flash-attn 管线，无本地延迟/显存测量。**S7/S5 event-camera 驾驶推理/规划基准与事件 VLM watchlist**（S7 fixed-rig6V 无事件相机；非 CARLA0.9.16 闭环/6×2/S5 work-zone；不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线）。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **EventPilot: Event Cameras for Dynamic Driving Reasoning and Planning** |
| arXiv/状态 | **2612.13599v1**（2026-12-08；cs.CV；40页/21图/24表；paper **arXiv nonexclusive-distrib 1.0**；abs 无 venue/acceptance；项目页 `https://eventpilot-drive.github.io/`） |
| 作者/单位 | Dongyue Lu、Guian Fang、Ao Liang、Wei Chow、Lingdong Kong、Camille Simon Chane、Wei Tsang Ooi（NUS；IPAL CNRS IRL2955 Singapore；CNRS@CREATE；ETIS UMR8051 CY Cergy Paris/ENSEA/CNRS） |
| 代码/数据 | repo `DylanOrange/EventPilot` commit `9592bb21a79922b2b6c453db14c441c19b5b3d97`（2026-12-08；**Apache-2.0**）；snapshot `code/` 56 文件/0.53MB；HF 数据集 `dylanorange/EventPilot` **CC BY-NC-SA 4.0** ~1.8TB **未下载**；HF `dylanorange/EventPilot-models` 3 checkpoints **未下载/license 未核验**；Qwen3.5-9B/RVT-B 未下载 |
| 依赖 | Python3.11+CUDA12.8；requirements torch/torchvision、transformers==5.5.0、peft==0.19.1、accelerate==1.14.0、flash-attn==2.8.3.post1、flash-linear-attention==0.4.2、causal-conv1d==1.5.2、numpy==1.26.4、h5py==3.16.0、hdf5plugin==7.0.0、pillow==11.3.0、scipy、pyyaml；无本地运行 |

---

## 2. 方法/结果（论文/README，未实测）

- **基准/模型/协议**：见上（1,763,327 QA、21 题型/6 族、8 数据集、Clean/Real Adverse/Degraded、RVT+Qwen3.5-9B LoRA+local injection+global temporal tokens+waypoint head）。
- **结果表**：

| 结果（论文/README，未实测） | 数值 | 说明 |
|---|---|---|
| Table 2 评测 Clean/Real Adverse/Degraded + Test Avg | **EventPilot RGB+Event 72.6/71.4/69.5/68.4**；Event-only 69.3/66.2/69.0/64.4；RGB-only 70.7/65.7/61.6/64.8 | 事件相对同架构 RGB Clean **+1.9** / Degraded **+7.9**；基线 Gemini3.8 Flash57.3/53.8/51.2/56.9、GPT-6.1 56.4/49.7/43.9/56.8、Qwen3.5-9B 41.9/40.3/29.6/42.3、ReCogDrive36.7/40.2/32.4/37.1、EventGPT-Plus24.1/23.9/24.3/32.2、EvQA events34.5/32.7/32.4/42.8、EvQA V+E39.4/41.6/28.8/44.3 |
| Table 3 EventDrive（Perc./Und./Pred./Plan./L2） | EventPilot events **93.9/27.1/74.2/79.1/1.62**；Event+frame 96.6/77.3/75.2/84.3/1.28 | EventDrive-VLM events64.0/48.5/58.5/63.6/6.89；EventGPT52.9/17.5/46.6/52.5/11.42；LLaVA-OV-1.5 79.9/25.7/49.1/57.5/9.19 |
| Table 5 开环规划 avg L2(m)，无 ego status（Clean/Real Adverse/Degraded） | nuScenes **0.73/–/0.87**；Argoverse2 **0.89/–/1.02**；M3ED **0.73/0.56/0.81**；DDD20 **3.83/4.90/3.53** | RGB-only nuScenes0.79/–/1.22、AV2 0.94/–/1.44、M3ED0.77/0.62/0.92、DDD20 4.83/5.35/6.22；ST-P3 1–3s 平均 L2 |
| 消融/事件扰动 | Table S13 full72.6/71.4/69.5；half-schedule base67.4/65.8/62.4；w/o local injection62.4/63.1/57.8、w/o global tokens65.6/64.8/61.5、w/o centering&gate51.9/49.0/50.3、w/o RVT pretraining62.4/60.2/56.2、w/o balanced data62.2/62.5/57.6；Table S14 unchanged72.6/71.4、bins shuffled71.1/68.3、time-reversed62.3/58.5、events removed50.0/51.0、RGB-only70.7/65.7 | events every frame71.6/71.2/68.1；32 query tokens71.7/71.9/69.6；cross-attention72.7/71.4/69.7 |
| Table S19 规划延迟 | median single-GPU per sample：head waypoints **113.3ms RGB-only /160.7ms EventPilot**；文本解码3,761/3,756ms；event encoding48.4ms；head0.3ms | 论文报告，未本地测量；GPU 型号/显存未核验 |
| 代码/CPU 检查 | snapshot `code/` 56 文件/0.53MB；39 Python/6,719 行 AST；3 YAML+6 JSON；scoring 合约测试通过；root Apache-2.0 | README 1.8TB/1.76M/CC BY-NC-SA4.0；checkpoints/dataset 未下载；无 torch/GPU/CARLA |
| 局限/边界 | 开环规划（无闭环事件模拟器）；仅前视；源标注精度限制；数据集 CC BY-NC-SA4.0 非商业 ~1.8TB 未下载；checkpoints/RVT/Qwen 未下载 | event-camera 基准/VLM，非 CARLA0.9.16/6×2/S7 fixed-rig6V/S5 work-zone；无事件相机 in fixed-rig |

---

## 3. 代码级审计/许可/边界

1. **可用性/CPU 检查**：repo commit `9592bb2...`（2026-12-08，Apache-2.0）；snapshot `code/` 56 文件/0.53MB（排除3张 PNG）；**39 Python/6,719 行 AST 通过**；3 YAML 配置/6 dataprep JSON 解析；`eventpilot/scoring.py` 纯 Python 测试通过；README/docs/requirements 核对；`test_eventpilot_contract.py` 通过并写 `cpu_check_output.txt`；torch 未安装，model/train/eval 未跑；无数据/权重/GPU/CARLA。
2. **许可**：paper arXiv nonexclusive-distrib 1.0；**代码 Apache-2.0**（root LICENSE）；**数据集注释 CC BY-NC-SA 4.0 非商业**，派生媒体遵循 DSEC/M3ED/PEOD/DDD20/EvTTC/CoSEC/nuScenes/Argoverse 2 源数据集研究许可；HF 数据集 ~1.8TB 未下载、HF 3 checkpoints 未下载/license 未核验；上游 Qwen3.5-9B、RVT-B、v2e、E2VID 条款独立。
3. **边界**：事件相机前视基准/事件 VLM，是录制日志上的开环规划评测，不是 CARLA0.9.16 闭环 planner/controller；无 6×2 waypoint/VehicleControl、无 S7 fixed-rig6V（6 RGB+1 LiDAR+5 radar+GNSS/IMU/speed，无事件相机）、无 S5 work-zone/LEAD；多卡 CUDA12.8/flash-attn 管线，无本地 GPU 延迟/显存测量。

---

## 4. 对 S7/S5 的判断

**S7/S5：事件相机动态驾驶推理/规划基准与事件 VLM watchlist，不是部署候选/教师。**
- 可借鉴：① 物理/几何真值生成 1.76M QA/21 题型/6 驾驶闭环族，避免 RGB 帧语言模型标注偏差；② Clean/Real Adverse/Degraded 条件控制评测 + 事件扰动探针（打乱/时间反转/移除）；③ 事件到预训练 VLM 视觉 token 的 gated local injection + global temporal tokens 单阶段训练，不破坏预训练 token 布局；④ 轻量规划回归头避免慢文本解码与 ST-P3 L2 协议；⑤ 严格的序列级 train/test 与源数据集许可披露。
- 不可直接用于 S7/S5：S7 fixed-rig 无事件相机、仅前视无环视 6V、录制日志开环非 CARLA 闭环/6×2、数据集 CC BY-NC-SA 4.0 非商业 ~1.8TB 未下载、checkpoints/RVT/Qwen 权重未下载、CUDA12.8/flash-attn 多卡依赖；无 S5 work-zone/LEAD；**不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线**。

---

## 5. CPU-only 校验

`experiments/ad_models/test_eventpilot_contract.py` 已运行通过（读 snapshot/论文/代码事实 + 39 Python AST + 3 YAML + 6 JSON + scoring 纯 Python 合约测试，CPU only，无 GPU/CARLA/数据集/权重）：

```text
OK: EventPilot code-level/metadata/license/scoring contract check (CPU only).
  arXiv 2612.13599v1 (2026-12-08, cs.CV, 40 pages/21 figures/24 tables; arXiv nonexclusive-distrib 1.0; NUS/CNRS/IPAL/CY Cergy; no venue)
  repo DylanOrange/EventPilot commit 9592bb21a79922b2b6c453db14c441c19b5b3d97 (2026-12-08); root LICENSE Apache-2.0; dataset annotations CC BY-NC-SA 4.0 + source media research licenses; dataset ~1.8TB and HF checkpoints NOT downloaded; Qwen3.5-9B/RVT terms independent
  CPU checks: snapshot code/ 56 files/0.53MB (repo 69 entries/59 blobs/3.6MB minus 3 PNG assets); 39 Python/6,719 lines AST-pass; 3 YAML configs parse; 6 dataprep JSON parse; scoring.py pure-Python tests pass (number/tolerance/choice/json/distance/time/trajectory/summarize planning L2); torch not installed so model/train/eval not run; no dataset/weights/GPU/CARLA
  results (paper/README): EventPilot V+E 72.6/71.4/69.5 test-avg68.4 vs RGB-only70.7/65.7/61.6/64.8 and events-only69.3/66.2/69.0/64.4 (+1.9 clean/+7.9 degraded); EventDrive events 93.9/27.1/74.2/79.1/1.62 vs EventDrive-VLM6.89; planning no-ego L2 nuScenes0.73/0.87, AV2 0.89/1.02, M3ED0.73/0.56/0.81, DDD20 3.83/4.90/3.53; median single-GPU planning latency160.7ms
  caveats event-camera front-view open-loop benchmark+VLM not CARLA closed-loop/planner/6x2; dataset CC BY-NC-SA4.0 ~1.8TB not downloaded, checkpoints not downloaded; no event camera in S7 fixed-rig6V; CUDA12.8/flash-attn/Qwen3.5-9B multi-GPU pipeline; event-VLM benchmark watchlist; not S7/S5; 未实测
```

事实文件：`repos/ad_models/eventpilot/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md,commits.txt,cpu_check_output.txt,code/}`。

---

## 6. 证明了什么 / 没证明什么

### 证明

- arXiv 2612.13599v1、cs.CV、40页/21图/24表、paper arXiv nonexclusive、作者/单位/项目页；
- repo commit 9592bb2、root Apache-2.0、snapshot 56 文件/39 Python AST/6,719 行、3 YAML/6 JSON、scoring 纯 Python 测试；数据集 CC BY-NC-SA4.0/~1.8TB/未下载、checkpoints 未下载；
- EventPilot 基准/模型/结果/延迟/局限与无 CARLA/S7/S5 边界。

### 没证明

- 数据集下载/预处理、checkpoints/RVT-B/Qwen3.5-9B 权重、torch/CUDA 训练推理、评测/延迟复现、S7/S5 迁移；未实测。

---

## 7. 参考

- <https://arxiv.org/abs/2612.13599>
- <https://eventpilot-drive.github.io/>
- <https://github.com/DylanOrange/EventPilot>
- <https://huggingface.co/datasets/dylanorange/EventPilot>
- `repos/ad_models/eventpilot/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md,code/,cpu_check_output.txt}`
- `experiments/ad_models/test_eventpilot_contract.py`
