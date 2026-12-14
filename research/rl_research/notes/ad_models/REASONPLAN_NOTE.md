# ReasonPlan：CoRL 2025 MLLM（SigLIP+Qwen-0.5B）闭环规划，B2D DS 64.01/SR 34.55，DOS zero-shot 78.02；无 LICENSE/无 checkpoint，online 代码只喂前视

更新：2026-12-15  
来源：arXiv **2505.20024v2**（2025-09-22）、CoRL 2025 论文 PDF、GitHub `Liuxueyi/ReasonPlan` master commit `62cd39a8` snapshot。只读/CPU；未下载权重/数据集、未跑 CARLA/GPU。  
结论先行：ReasonPlan 用 **SigLIP-SO400M** + **Qwen-0.5B**（LLaVA-NeXT interleave base），以自监督 **Next Scene Prediction (NSP)** 对齐未来视觉特征 + 监督 **Decision Chain-of-Thought (DeCoT)** 做闭环驾驶推理；发布 **PDR 210k** 数据。Bench2Drive 220 闭环 **DS 64.01 / SR 34.55%**（非蒸馏 IL SOTA，高于 MomAD 47.91/18.11 +16.1 DS），DOS zero-shot **avg DS 78.02**（DOS_01–04: 67.77/91.65/80.57/77.85）。但代码级检查发现：**repo 没有 LICENSE 文件**（GitHub API license null，仅 pyproject classifier Apache）、**没有发布 ReasonPlan checkpoint**（需自己两阶段训练）、需 **patch transformers qwen2 modeling_qwen2.py 第 1210 行**、且 **online B2D agent 的 DatasetUtils 只把 `CAM_FRONT` 单图送模型**，与论文/训练数据的 6 路 surround-view 1600×900 AnyRes 10 grids 不一致；另有 prompt 8s/16 点 vs 代码截断 6 点、hardcoded B2D 70/110 标定矩阵、文本解析失败回退零轨迹等。当前只作闭环 MLLM/推理数据构造参考 watchlist。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **ReasonPlan: Unified Scene Prediction and Decision Reasoning for Closed-loop Autonomous Driving** |
| arXiv / 会议 | **2505.20024v2**（v1 2025-05-26，v2 2025-09-22）/ **CoRL 2025**（PMLR v305） |
| 作者/单位 | Xueyi Liu, Zuodong Zhong, Junli Wang, Yuxin Guo, Zhiguo Su, Qichao Zhang, Yun-Fu Liu, Yinfeng Gao, Yupeng Zheng, Qiao Lin, Huiyong Chen, Dongbin Zhao；中科院自动化所 SKL-MAIS/国科大/EACON/北科大 |
| 论文 license | arXiv nonexclusive-distrib 1.0 |
| 代码 | `Liuxueyi/ReasonPlan`，branch master，commit `62cd39a8`（2025-09-20），约 112 KB；**无 LICENSE 文件**，GitHub API license `null`；`pyproject.toml` classifier 写 Apache Software License，homepage/bug tracker 指向 LLaVA |
| 数据集 | PDR：<https://huggingface.co/datasets/LiuxyIA/ReasonPlan_PDR>（203,353 train + 11,047 test；abstract 210k）；dataset license 未核 |
| 权重 | **无 ReasonPlan checkpoint 链接**；eval 脚本用 `/path/to/your/ckpt/checkpoint-12710`，闭环用 `TEAM_CONFIG=/path/to/your/checkpoint`；需从 base `lmms-lab/llava-next-interleave-qwen-0.5b` + `google/siglip-so400m-patch14-384` 自训 |

---

## 2. 方法

- **Backbone**：SigLIP-SO400M-patch14-384 视觉编码 + MLP projector + Qwen-0.5B（LLaVA-NeXT interleave-qwen-0.5b 初始化）。
- **NSP（Next Scene Prediction，自监督）**：用 LLM 预测 +3s 未来场景视觉 embedding（论文只对 front-view 计算 MSE，其它视角特征保留作条件）。
- **DeCoT（Decision Chain-of-Thought，监督）**：单次前向生成 `Scene Understanding -> Traffic Sign Recognition -> Critical Object Identification for Risk Assessment -> Meta Action -> Trajectory Generation`，文本监督交叉熵。
- **Loss**：`L_total = λ1·L_image + λ2·L_text`，两个权重均 1.0；lr 5e-5。
- **两阶段训练**：Stage 1 1 epoch 对齐 projector/context；Stage 2 3 epochs 联合微调 projector/context/LLM；论文 **8×L20 48GB**、batch 16，Stage1 约 6h + Stage2 约 23h；脚本默认 4 本地 GPU（`localhost:0,1,2,3`）、batch 2/GPU、DeepSpeed ZeRO-3、`model_max_length 32768`。
- **PDR 数据**：210k planning-oriented decision reasoning 样本（203,353 train + 11,047 test），自动标注流水线 + 人工核验推理链。

---

## 3. 输入/输出契约与代码级发现

| 项 | 事实 |
|---|---|
| 论文输入 | **6 路 surround-view 1600×900**，AnyRes 编成 **10 个 384×384 网格** |
| 训练代码 | `llava/dataset/dataset.py` 的 `prepate_clip_data` 遍历 `images_path.values()` 加载**全部 6 张图** + 30 帧后未来图（NSP） |
| **Online agent 代码** | `team_code/dataset_utils.py::prepate_clip_data` 只用 **`sample_dict['CAM_FRONT']` 单图**；prompt 写 `"This is a picture taken by a car camera <image>..."`，**不含 map/perception/navi token**；与论文/训练的 6 图输入不一致，需上游确认 checkpoint 实际输入 |
| `sensors()` | 6 RGB 相机 `CAM_FRONT/FRONT_LEFT/FRONT_RIGHT/BACK/BACK_LEFT/BACK_RIGHT`，**1600×900**，前/前左/前右/后左/后右 FOV **70°**，后视 FOV **110°**；IMU/GNSS/speedometer；`IS_BENCH2DRIVE` 时额外 topdown `bev` 1024×1024 FOV 50°；**无 LiDAR sensor** |
| 硬编码标定 | Agent 内硬编码 B2D `lidar2img`/`lidar2cam`/`lidar2ego`（如 CAM_FRONT 第一行 `1.14251841e+03...`），与 S7 fixed-rig 不同；可视化/risky projection 用 |
| 推理生成 | `model.generate(max_new_tokens=1024, do_sample=False, top_k=1)`，文本生成推理链+轨迹 |
| 轨迹解析 | `decode_tokens` 取 `"planning trajectory should be:"` 后用 `ast.literal_eval` 解析；agent 取 `planning_traj[:6]`；异常时回退 `np.zeros((6,2))`（停车） |
| **Prompt 矛盾** | `dataset_utils.set_prompt` 写 `please predict the 8s future trajectory`；`llava/constants.py` 写 `8-second ... 2 Hz with 16 waypoints`；但 Figure 4 示例答案只有 6 点，agent 也只取 `[:6]`；时间/点数口径不一致 |
| 控制 | `PIDController` → `steer∈[-1,1]`、`throttle∈[0,0.75]`、`brake∈[0,1]` |
| 环境 patch | README 要求修改已安装 `transformers/models/qwen2/modeling_qwen2.py` **第 1210 行**：`hidden_states = outputs.hidden_states` → `hidden_states = hidden_states`；脆弱 site-packages patch |
| 依赖 | Python 3.8、torch 2.3.0+cu118、flash-attn **2.5.8 cu118 cp38** wheel、accelerate 0.28.0、deepspeed 0.12.2、pydantic 1.10.8、MMCV/Bench2DriveZoo |

---

## 4. 结果

| Benchmark | 结果 |
|---|---|
| Bench2Drive 220 闭环 | **DS 64.01 / SR 34.55%**；Efficiency 180.64；Comfort 25.63；open-loop avg L2 0.61 |
| 多能力 mean | **36.66%**（M 37.50 / O 26.67 / EB 33.30 / GW 40.00 / TS 45.79） |
| 对比 | MomAD 47.91/18.11（+16.1 DS）；DriveAdapter* 64.22/33.08；VAD 42.35/15.00；UniAD-Base 45.81/16.36 |
| DOS zero-shot（4 类，未训练 DOS） | DOS_01 **67.77** / DOS_02 **91.65** / DOS_03 **80.57** / DOS_04 **77.85** / avg **78.02**；对比 UniAD-Base 71.09、LMDrive 64.53、VAD 60.84、MomAD 57.08 |

- DOS 数值与 Round 174 PerlAD 论文对比表里的 ReasonPlan 行完全一致（67.77/91.65/80.57/77.85，avg 78.02），交叉一致；
- 论文称超过非蒸馏 IL SOTA MomAD +16.1 DS、+16.44% SR/L2；Comfort 25.63 偏低，论文承认可后平滑/调控制器。

---

## 5. 许可/权重/可复现性发现

- **无 LICENSE 文件**：GitHub API `license=null`；仅 `pyproject.toml` 的 classifier `License :: OSI Approved :: Apache Software License`，且项目大量代码继承 LLaVA（homepage/bug tracker 指向 LLaVA）→ 实际授权不清晰，复用/再分发前需上游澄清；
- **无 ReasonPlan checkpoint**：README 只给 base 模型下载（SigLIP、LLaVA-Qwen-0.5B）和 PDR 数据集；`eval_multi.sh` 明确 `CHECKPOINT_DIR=/path/to/your/ckpt`、`STEPS=(12710)`，闭环 `TEAM_CONFIG=/path/to/your/checkpoint`；未训练/未找到发布权重；
- **transformers patch**：README 要求魔改 site-packages 中 Qwen2 模型第 1210 行；环境 Python3.8/torch2.3.0+cu118/FA2.5.8 cp38 wheel，较旧且脆弱；
- **online/training 输入不一致**：paper/training 6 图 AnyRes vs online `DatasetUtils` 只看 `CAM_FRONT`；需用训练后的 checkpoint 验证真实推理期望；
- **输出文本解析脆弱**：`ast.literal_eval` 解析自然语言输出，失败回退零轨迹（停车）；prompt 8s/16 点 vs 代码 `[:6]`；
- **PDR dataset** HF 链接存在但 license/size 未核；
- 无 CARLA/B2D 本地运行、无 GPU、无权重。

---

## 6. 对 S7/S5 的判断

**S7：闭环 MLLM/推理数据构造参考，不是可部署候选。**

- 6 个相机名字与 B2D/S7 相同，但 FOV 70°/110° 对应 B2D rig（fixed-rig 为 64.56°/89.34°），且 agent 硬编码 B2D `lidar2img/lidar2cam/lidar2ego`；不能直接套 fixed-rig；
- S7 5 radar > old leaderboard limit 2 / B2D wrapper limit 4 仍受 sensor limit 问题约束（见 Round 170/174）；
- 无 LICENSE、无 ReasonPlan checkpoint、需 transformers qwen2 魔改；online 代码仅 front image 与论文 6 图不一致，无法本地 smoke；
- 0.5B LLM + SigLIP-SO400M + 1024 max_new_tokens 文本生成推理链，延迟/吞吐未测；不适合作为实时部署首选；
- 可借鉴：NSP 自监督未来视觉特征对齐 + DeCoT 推理链监督 + PDR 210k 数据 + B2D/DOS 闭环评测设计；B2D DS 64.01/SR 34.55（低于 S7 头部模型）也不支持替代 AlignDrive/SparseDriveV2/HiP-AD。

**S5：方法/数据参考。**

- 推理链（场景/标志/关键物/元动作）和规划数据组织对施工区决策数据有参考；
- 无 work-zone/S5 评测，无 checkpoint/LICENSE；不改变 S5 教师/采集路线。

---

## 7. CPU-only 校验

`test_reasonplan_contract.py` 已运行通过（读 snapshot + 论文 PDF/abs，CPU only）：

```text
OK: ReasonPlan paper/code/license/contract check (CPU only).
  CoRL 2025; arXiv 2505.20024v2; repo no LICENSE, no released ReasonPlan checkpoint
  SigLIP-SO400M + Qwen-0.5B; NSP+DeCoT; PDR 203,353/11,047
  B2D DS 64.01 / SR 34.55%; DOS zero-shot avg DS 78.02
  paper 6x1600x900 AnyRes vs online DatasetUtils only CAM_FRONT
  sensors 6V+B2D 70/110+BEv; hardcoded B2D lidar2img; text decode -> traj[:6] -> PID
  transformers qwen2 patch required; no weights/dataset/GPU/CARLA
```

事实文件：`repos/ad_models/reasonplan/FACTS.json`、`repo_audit.json`。

---

## 8. 证明了什么 / 没证明什么

### 证明

- CoRL 2025、arXiv 2505.20024v2、作者/单位、paper arXiv nonexclusive；
- repo commit `62cd39a8`、无 LICENSE 文件/GitHub API null、pyproject Apache classifier、无 ReasonPlan checkpoint、需 transformers 第 1210 行 patch；
- SigLIP-SO400M + Qwen-0.5B、NSP+DeCoT、PDR 210k（203,353+11,047）；
- B2D 220 DS 64.01/SR 34.55%、多能力 36.66%、open-loop L2 0.61；DOS zero-shot avg 78.02；
- 6 相机 1600×900 FOV 70/110 + IMU/GNSS/speedometer+bev；hardcoded B2D lidar2img；online DatasetUtils 仅 CAM_FRONT；
- 文本生成 max_new_tokens=1024/do_sample=False；轨迹解析 `[:6]`/回退零轨迹/PID 输出范围；prompt 8s/16 点矛盾。

### 没证明

- 本地模型训练/推理/延迟/显存（无权重、无数据集）；
- online agent 仅前视是否与训练 6 图 checkpoint 实际一致（需 checkpoint 实测）；
- LICENSE/代码再分发许可（无 LICENSE 文件）；
- PDR 数据集 license/size/hash；
- S7 fixed-rig 适配、CARLA/B2D/DOS 本地闭环；
- S5 work-zone。

---

## 9. 参考

- <https://arxiv.org/abs/2505.20024>
- <https://github.com/Liuxueyi/ReasonPlan>（commit `62cd39a8`）
- <https://huggingface.co/datasets/LiuxyIA/ReasonPlan_PDR>
- `repos/ad_models/reasonplan/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md,README.md,llava/,scripts/,team_code/}`
- `experiments/ad_models/test_reasonplan_contract.py`
