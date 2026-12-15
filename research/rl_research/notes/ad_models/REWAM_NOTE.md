# ReWAM：九种世界表征的 World-Action Modeling 统一框架（DINOv3 698M，NAVSIM 91.6/91.7、navhard 39.3，ETI-cache 59ms 91.6/37.8）；代码已发但无根 LICENSE、权重未核、单前视 2Hz NAVSIM、非 S7 部署

更新：2026-12-15  
来源：arXiv **2612.22746v1**（2026-12-14，30 页；cs.CV 主类/cs.RO；paper **CC BY 4.0**；arXiv comment **Under Review**，无录用声明）、项目页 `wswdx.github.io/ReWAM/`、GitHub `AFARI-Research/ReWAM` commit `918e405fc6e0b81fa01e4794857b6389e1168ccf3b669085c6ad6c50c2d47ae5`（2026-12-15，314 tree entries/249 blobs/65 trees）API/raw config/eval/README 审计。**repo 无根 LICENSE**（GitHub API `license: None`）；HF `tracywei/ReWAM`/ModelScope 权重页超时**未核/未下载**；无本地 NAVSIM/nuPlan/GPU/CARLA 运行（**未实测**）。  
结论先行：ReWAM 是 **representation-centric world-action modeling 统一框架**：在同一 MoT 风格架构（冻结视觉 encoder world tokens + MLP action tokens、masked joint attention、flow matching）下实例化 inverse dynamics model（IDM）、world model（WM）、world-action model（WAM），横跨 **九种世界表征**：DINOv3、V-JEPA 2.1、SigLIP2、CLIP、DA3、MoGe-2、SD-VAE、DCAE、BEVFormer；用 RAE 解码器让隐式潜变量可视化，并用冻结 IDM 从预测未来 world token 恢复动作做 **appearance-agnostic world-action consistency** 评测。发现 **image/video self-supervised 表征领先**（尤其 navhard），foundation representations > reconstruction latents/BEV；比较世界-动作交互范式（IWE/ITE/DIE/EO）并提出 **execute-then-imagine（ETI）**：训练时未来 world token 受未来 action 条件监督、直接塑造 action expert，**推理只跑 action rollout**（无未来世界生成；ETI-sync 同步去噪，ETI-cache 先用干净可微 action rollout 再缓存层间 K/V 去噪，后者最优平衡）。默认 DINOv3 ReWAM **698M 参数**（含视觉 encoder，不含 RAE decoder），**front-camera 272×480、4 历史帧@2Hz、8 future poses@0.5s**，在 **NAVSIM navtrain** 训练、nuPlan 4Hz 预训练 WM；结果（论文，未复现）：**ReWAM(IWE) NAVSIM v1 navtest PDMS 91.6、v2 navtest EPDMS 91.7、v2 navhard EPDMS 39.3，延迟 214ms（A100 bf16 bs1）**；**ETI-cache 59ms（较 IWE 3.6×、较 ITE 4.8×）、91.6/91.7/37.8**；navhard 领先 DriveLaW 30.6/DriveVA 30.5/EponaV2 36.1；zero-shot（仅 NAVSIM 训练，open-loop）nuScenes L2 0.36m/collision 0.01%、**Bench2Drive (CARLA) L2 1.30m/collision 1.64%**（对比 DriveVA 1.33m/2.00%，基线数值沿用 DriveVA；**是开环规划指标，非 CARLA 闭环 DS/SR**）。**审计/阻断**：① GitHub 代码已发（configs/eval/train/rollout、vendored NAVSIM v1/v2、PyTorch 2.6、nuplan-devkit v1.2、`NPROC_PER_NODE=8` 示例），但**无根 LICENSE/LICENSE.md**（仅 third_party NAVSIM/OpenScene license），代码再分发/复用前必须澄清；② 9 个 `.pt` 权重列于 HF/ModelScope 但 HF 超时未核，且需外部 DINOv3/V-JEPA 2.1/DINO backbone；③ **front-camera 2Hz NAVSIM/nuPlan**，非 S7 fixed-rig 6V 1600×900/LiDAR/radar；**repo 无 CARLA 闭环代码**（tree 无 carla/b2d/bench 文件），Table 7 Bench2Drive 仅开环零样本；59ms 是 A100 bf16 bs1，非 3090/onboard；无 work-zone/S5 语义/教师证据；**planner/world-action model 研究 watchlist，非 S7 部署候选，不改 AlignDrive→SparseDriveV2→HiP-AD 顺序或 SafeDriveVLA fallback**。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **ReWAM: A Unified Framework for Representation-Centric Analysis of World-Action Modeling** |
| arXiv/状态 | **2612.22746v1**（2026-12-14；30 页；cs.CV 主类/cs.RO）；paper **CC BY 4.0**；comment **Under Review**，无录用 venue |
| 作者/单位 | Dongxu Wei, Minqing Huang, Tingguang Zhou, Hangning Zhou†, Feiyang Tan, Mu Yang, Peidong Liu*；Westlake University / Afari Intelligent Drive（† project lead，* corresponding） |
| 代码/权重 | 项目页 `https://wswdx.github.io/ReWAM/`；GitHub `https://github.com/AFARI-Research/ReWAM` commit `918e405fc6e0b81fa01e4794857b6389e1168ccf3b669085c6ad6c50c2d47ae5`（2026-12-15，README 称 code+pretrained weights released）；README 列 HF `tracywei/ReWAM` 与 ModelScope `despertracy/ReWAM` 共 9 个 `.pt`；**HF 超时未核/未下载** |
| 许可 | 论文 CC BY 4.0；**repo 根 LICENSE/LICENSE.md 缺失**（raw HTTP 404、GitHub API `license: None`），仅 `third_party/navsim_v1/LICENSE`、`third_party/navsim_v2/LICENSE`、`tools/data/LICENSE-OpenScene`；权重/license 未核；外部 DINOv3/V-JEPA2.1/DINO backbone 各自许可 |

---

## 2. 方法/实验/结果

- **统一框架**：IDM（从观测视频 world tokens 恢复动作）、WM（动作条件预测未来 world tokens）、WAM（联合生成未来 world+action）；九种表征：DINOv3、V-JEPA 2.1、SigLIP2、CLIP、DA3、MoGe-2、SD-VAE、DCAE、BEVFormer；冻结 encoder latent 为 world token，浅 MLP 投影 ego waypoint 为 action token；MoT 风格 world/action experts + masked joint attention + flow matching；可选 RAE 解码器可视化隐式 DINOv3/V-JEPA 预测；冻结 IDM 评测 world-action consistency（appearance-agnostic，避免只比 RGB 质量）。
- **表征结论**：image/video SSL（DINOv3/V-JEPA 2.1）在 IDM action recovery、WM consistency、WAM planning 一致领先（navhard 上差距更大）；foundation representations（语言对齐/几何）> reconstruction latents（SD-VAE/DCAE）> 驾驶专用 BEVFormer 在 navhard 最低；IDM/WM 误差与 WAM navhard EPDMS 相关。
- **交互与 ETI**：IWE（联合去噪 world+action，214ms）、ITE（先 world 后 action，286ms）、DIE（world/action 互不可见，action-only 59ms 但 navhard 35.9）、EO（无 world 监督，88.4 PDMS）、**ETI**（action 先生成，future world token attend to future actions；训练时 world 监督反传 action expert；推理只 action rollout）；**ETI-sync** 同步去噪双方（world 看 noisy action，60ms，91.2/91.3/36.2）；**ETI-cache** 先可微 rollout 干净 action 并把其 token 以 τa=0 经 action expert 缓存层间 K/V 供 world 去噪（59ms，91.6/91.7/37.8）。
- **配置/代码契约**：默认 DINOv3 ReWAM **698M**（含 visual encoder，不含 RAE decoder）；front camera `CAM_F0` **272×480**、4 history frames@2Hz、8 future frames（4s，输出 8 poses@0.5s，action_mode trajectory、action_dim 3）、driving command + ego status；WM 在 nuPlan 4Hz 预训练再 NAVSIM navtrain 微调；WAM 在 NAVSIM 2Hz navtrain 训练；ETI-cache eval `num_inference_steps=3`、fp32、undistort true、默认不 RGB decode；评测 NAVSIM v1 navtest PDMS、v2 navtest EPDMS、v2 navhard two-stage EPDMS（S1 真实观测+S2 合成 follow-up）。
- **消融/对比（论文，未复现）**：ReWAM(IWE) 91.6 PDMS v1/91.7 EPDMS v2/39.3 EPDMS navhard/214ms；ETI-cache 91.6/91.7/37.8/59ms；ETI-sync 91.2/91.3/36.2/60ms；DIE 90.9/91.2/35.9/59ms；ITE 91.5/91.5/38.4/286ms；EO 88.4/88.7/30.6/59ms。Table 5 navtest PDMS 91.6 vs DriveWorld-VLA 91.3、UNIVERSE 91.0、DriveVA 90.9、ReCogDrive 90.8、SGDrive 91.1（部分基线 3C+L）；Table 6 navhard EPDMS 39.3/37.8 vs EponaV2 6.7B–/36.1、DriveLaW 8.1B/30.6、DriveVA 11.4B/30.5、Epona 2.5B/25.0、DriveVLA-W0 9.3B/24.4（延迟 A100 bf16 bs1）。
- **Zero-shot（Table 7，open-loop，仅 NAVSIM 训练无目标域微调；其他方法数值沿用 DriveVA）**：ReWAM nuScenes L2 avg **0.36m**（1s/2s/3s 0.12/0.32/0.64m）、collision avg **0.01%**；Bench2Drive (CARLA) L2 avg **1.30m**（0.55/1.23/2.12m）、collision avg **1.64%**（0.95/1.56/2.42%）vs DriveVA 1.33m/2.00%、DriveVLA-W0 3.00m/2.52%、PWM 2.80m/3.76%；是开环 L2/collision 指标，非闭环 DS/SR。

---

## 3. 代码级/许可/审计

1. **GitHub 发布状态**：API 显示 repo 创建 2026-12-13，pushes 2026-12-15T09:01:47Z，commit `918e405...`（"Update readme"），tree 314 entries（249 blobs/65 trees）。包含 `configs/`（RAE/WM/WAM train/eval、`wam_dinov3_eti_cache_eval.yaml`）、`evaluation/{agent,pdms,epdms,navhard}.py`、`scripts/{train,evaluate,rollout,infer_wam,...}`、`src/{data,models}`、`third_party/navsim_v1`、`third_party/navsim_v2`、`tools/data`、`docs/data.md`、`weights/README.md`。
2. **代码契约（raw 审计）**：`evaluation/agent.py` 的 `WAMAgent(AbstractAgent)` 将 `agent_input.cameras` 叠成 4 张历史图像（272×480，undistort），由 `ego_statuses` 计算 4 个历史 action，使用 `driving_command`，torch no_grad，输出 Trajectory 8 poses@0.5s；`scripts/evaluate.sh` 按 pdms/epdms/navhard 选 NAVSIM v1/v2 后端并跑 `torch.distributed.run scripts/evaluate_wam.py --benchmark ... --config configs/wam_dinov3_eti_cache_eval.yaml --metric-cache ... --output ...`；示例 `NPROC_PER_NODE=8`；`docs/data.md` 要求 NAVSIM 2Hz logs/CAM_F0 sensor blobs、nuPlan 4Hz processed sequences/maps、官方 metric caches；`requirements.txt` torch==2.6.0、torchvision==0.21.0、transformers==4.49.0、nuplan-devkit v1.2、Python>=3.11；**无 CARLA/Bench2Drive 闭环脚本**（tree 检索 carla/b2d/bench 为 0）。
3. **许可阻断**：**无根 LICENSE/LICENSE.md**（GitHub API license None，raw 404）；仅 third_party NAVSIM/OpenScene license；论文 CC BY 4.0 不覆盖代码或权重；HF/ModelScope 权重页超时未核且无权重许可文件；外部 DINOv3/V-JEPA2.1/DINO backbone 需另下（各自许可）。**不可在许可澄清前复用/再分发代码或权重**。
4. **任务范围/硬件**：front-camera-only 272×480 2Hz 4 历史帧/8 future poses；无 fixed-rig 6V 1600×900/LiDAR/radar；无 S7 6V/radar 输入适配/输出控制接口；无 CARLA 闭环、无 work-zone/LEAD `ActiveScenario`/`InvadingTurn`/`ConstructionObstacle`；59ms 是 A100 bf16 bs1，非 3090/onboard；需 NAVSIM/nuPlan 数据与 metric cache，训练/评测示例 8 GPUs；无本地运行（未实测）。

---

## 4. 对 S7/S5 的判断

**S7：planner/world-action model 研究 watchlist，不是 S7 部署候选。**
- 可借鉴：① 九种世界表征的统一对比与 appearance-agnostic consistency 评测；② **ETI-cache** 训练期 world 监督塑造 action expert、推理期 action-only 59ms（~17Hz）的范式，对 S7 延迟/世界模型训练方向有参考；③ 698M 相对 2.5–11.4B WAM 更小、NAVSIM/navhard 指标强。
- 不可直接部署：**repo 根 LICENSE 缺失**、HF 权重未核/许可不明；front-camera 2Hz NAVSIM/nuPlan（非 fixed-rig 6V 1600×900 + LiDAR/radar）；**无 CARLA 闭环代码**，Table 7 Bench2Drive 仅开环 L2/collision；无 S7 控制/坐标/传感器接口；未在 3090 测延迟；**不改变 AlignDrive→SparseDriveV2→HiP-AD 顺序和 SafeDriveVLA 单前视 fallback**。
- **S5**：无 S5 work-zone/场景语义/教师证据。

---

## 5. CPU-only 校验

`experiments/ad_models/test_rewam_contract.py` 已运行通过（读 snapshot/论文/仓库 API/raw config 事实，CPU only，无 GPU/CARLA/NAVSIM/权重）：

```text
OK: ReWAM paper/repo/license/contract check (CPU only).
  arXiv 2612.22746v1 (2026-12-14, 30 pages, cs.CV; Under Review; paper CC BY 4.0; Westlake/Afari)
  GitHub AFARI-Research/ReWAM commit 918e405... (2026-12-15; 314 entries/249 blobs); root LICENSE missing (API None)
  HF tracywei/ReWAM + ModelScope despertracy/ReWAM weights unverified (HF timeout); NAVSIM/nuPlan/torch2.6; NPROC_PER_NODE=8 examples
  front-camera 272x480, 4 hist frames@2Hz, 8 future poses@0.5s; WAMAgent returns Trajectory; ETI-cache eval steps=3 fp32
  698M params: 91.6 PDMS v1 / 91.7 EPDMS v2 / 39.3 EPDMS navhard (214ms IWE); ETI-cache 59ms 91.6/91.7/37.8
  zero-shot Bench2Drive CARLA L2 1.30m/collision 1.64% is open-loop only; no CARLA closed-loop code/6V/S5; planner watchlist
```

事实文件：`repos/ad_models/rewam/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md}`。

---

## 6. 证明了什么 / 没证明什么

### 证明

- arXiv 2612.22746v1、30 页、7 作者/两单位、Under Review、paper CC BY 4.0；
- GitHub repo/commit/tree/API license None/raw 404/无 CARLA 路径、代码 contracts 与依赖；
- 方法（九表征、IDM/WM/WAM、ETI/ETI-cache）、NAVSIM 91.6/91.7/39.3、ETI-cache 59ms/91.6/91.7/37.8、navhard Table 6、zero-shot open-loop Table 7 数字；
- 无根 LICENSE、HF 权重未核、front-camera 2Hz、无 CARLA 闭环/6V/S5 的部署边界。

### 没证明

- 代码/权重可复现性或 HF 文件可访问性/哈希/许可；NAVSIM/nuPlan 数据与 metric cache 可运行性；3090 延迟/显存；S7 6V/CARLA 闭环迁移效果；S5 施工区/教师能力；未实测。

---

## 7. 参考

- <https://arxiv.org/abs/2612.22746>
- <https://wswdx.github.io/ReWAM/>
- <https://github.com/AFARI-Research/ReWAM>
- <https://huggingface.co/tracywei/ReWAM>（README 链接；本轮超时未核）
- `repos/ad_models/rewam/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md}`
- `experiments/ad_models/test_rewam_contract.py`
