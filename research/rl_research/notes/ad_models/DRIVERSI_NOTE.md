# DriveRSI：用失败集驱动 WAM 的 policy/simulator/evaluator 递归自提升；NAVSIM v1 92.0–92.1 PDMS / v2 91.7–91.8 / NavHard 36.4–40.1 / HUGSIM HD 45.1；Apache-2.0 代码、HF 权重未核、论文 CC BY-NC-ND

更新：2026-12-15  
来源：arXiv **2612.22613v1**（2026-12-14，18 页；cs.CV；paper **CC BY-NC-ND 4.0**；无 venue/录用声明，project page `driversi.github.io`）、论文 PDF、GitHub `DriveRSI/DriveRSI` commit `833b8999`（2026-11-28 Initial commit，**Apache-2.0**）关键源码/配置/脚本/文档审计。只读/CPU；**无权重下载、无 CARLA/GPU/HUGSIM/NAVSIM 运行**。  
结论先行：DriveRSI 把 **policy（提候选轨迹）、simulator（想象未来前视 VAE latent）、evaluator（预测 NAVSIM 六项子分）** 统一进一个 **9.9B MoT**（role-specific transformer weights + 联合因果注意力）；训练闭环 **Failure Mining + Joint Post-Training**：先在训练场景探测失败集，再用 Flow-GRPO 优化 policy（只在 evaluator 同意时保留正 advantage、含 anchor/consensus），同时用同批候选及想象未来训练 evaluator，simulator 固定；每轮重挖失败集并提高探索 η 0.3→0.5→0.7；加 SimScale 合成场景得到 **DriveRSI-Scale**。结果（论文/README，未复现）：NAVSIM v1 navtest **92.0 单轨迹 / 92.1 best-of-8**（Scale **92.1/92.2**）；v2 EPDMS **91.7 / 91.8**；navhard two-stage **36.4 / 40.1**；HUGSIM prechallenge345 zero-shot closed-loop HD **38.8 / 45.1**。**关键边界**：论文 **CC BY-NC-ND 4.0**，repo Apache-2.0；HF `DriveRSI/DriveRSI` 权重未核/未下载，还需外部 Wan2.2-TI2V-5B-Diffusers 与 DINOv2 ViT-S/14；仅 NAVSIM v1/v2 + HUGSIM（非 CARLA 3DGS），无 CARLA/B2D/F2D agent；front camera 256×448 + 8×3 @2Hz 4s，单轨迹 0.65s A100/plan、best-of-8 1.9s；训练 8×80GB（~32h 预训练 + 每轮 0.5–1 天），HUGSIM 8 GPU×2 slots、每 server ~25GB；**无固定 rig 6V/LiDAR/radar/work-zone/S5**；仅方法 watchlist，不改 S7 6V 顺序。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **DriveRSI: Recursive Self-Improvement of World Action Models for End-to-end Autonomous Driving** |
| arXiv/状态 | **2612.22613v1**（2026-12-14；18 页；cs.CV）；paper **CC BY-NC-ND 4.0**；无 venue/录用声明；project page `https://driversi.github.io/` |
| 作者/单位 | Zhenjie Yang*, Xinqi Wang*, Haochen Tian, Caojun Wang, Shaofeng Zhang, Xiaosong Jia†；复旦大学 / 香港大学 / 中国科学技术大学 |
| 代码/仓库 | `https://github.com/DriveRSI/DriveRSI`，commit `833b8999869dc121a0a4b07f77d4ec247c908961`（2026-11-28 “Initial commit”），**Apache-2.0**，140 files；含 NAVSIM 子集（独立 `navsim/LICENSE`）、HUGSIM adapter/server/run 脚本、eval/grpo/train/config/src 模块；无权重/数据 |
| 权重/数据 | **repo 无权重**；README 指向 HF `DriveRSI/DriveRSI`（`driversi_scale_navtest.pt`/`driversi_scale_navhard.pt`/`driversi_scale_hugsim.pt`/`video_init/`）；另需 `Wan-AI/Wan2.2-TI2V-5B-Diffusers` 与 `timm/vit_small_patch14_reg4_dinov2.lvd142m`；HF/权重未核/未下载 |
| 许可 | 论文 CC BY-NC-ND 4.0（arXiv abs）；repo Apache-2.0；第三方 OpenWAM/DriveWAM/SimScale/DrivoR/SimWAM/NAVSIM/nuPlan/Wan2.2/DINOv2/Flow-GRPO/HUGSIM/HUGSIM_garage 按各自条款；repo 许可不覆盖基础权重/数据 |

---

## 2. 方法/训练/输入输出/成本

- **三角色 MoT**：policy πθ(Aτ|Ot,Et) 生成候选轨迹；simulator pθ(Oτ|Ot,Et,Aτ) 想象候选对应的未来前视 VAE latents；evaluator qθ(Vτ|Ot,Et,Aτ,Oτ) 读取 current/future/action 预测 6 项 NAVSIM 子分 `{NC,DAC,TTC,EP,DDC,C}`（每项一个 head）。三角色各有 transformer 权重、共享 VAE encoder 与条件编码器；每层联合 self-attention 的因果 mask：action 不看未来视频；future 看 action；evaluator 看全部。
- **模型规模**：simulator **7.18B**（从 NAVSIM 微调的 Wan2.2-TI2V-5B 初始化）；policy **1.76B**；evaluator **0.82B**；共享条件编码器 0.14B；**总 9.9B**；30 blocks，joint self-attention 24 heads × 128 dim；navigation command 用 UMT5，ego state（speed/acceleration/past 4 poses）用 MLP；action/video 均 flow matching，推理 10 action Euler + 5 video Euler steps。
- **输入/输出**：front-view camera（config `height=256,width=448`, `history_num_frames=4`）+ ego state + command（4 类 left/straight/right/unknown）；输出 8 waypoints @2Hz = 4s `(Δx,Δy,Δψ)`；simulator 用 `future_image_indices=[1,3,5,7]` 四帧未来 latent。
- **RSI 闭环**：
  - **Step I Failure Mining**：在当前训练集探测 policy/evaluator/simulator 失败；policy failure set 用 human gap（round0 1,865 scenes，94% unsafe），evaluator failure set 来自候选排序错误，simulator failure set 来自想象质量；
  - **Step II Joint Post-Training**：policy 用 clipped Flow-GRPO（N=8 候选，K=4 clipped updates/rollout，只在 evaluator 同意时保留正 advantage，anchor/consensus）；evaluator 在同批候选+想象未来上训练；simulator 保持固定（消融称固定最佳）；每轮重新挖失败集并升高 η 0.3→0.5→0.7（β 等按阶段）；SimScale 合成场景（与 navtest/navhard 不共享 log）加入失败集得 DriveRSI-Scale。
- **预训练/后训练细节**：NAVSIM navtrain 103,288 scenes，global batch 128，AdamW (β1=0.9, β2=0.95, wd=0.1)，lr simulator 5e-6 / policy+evaluator 5e-5 / new layers 1e-4，500 warmup，15k step 减半；stage1 16k steps（WAM 85%/AC-WM 10%/VM 5%）→ 90.08 PDMS navtest；stage2 2k steps（25/15/60）→ 90.28 PDMS；post policy LoRA rank16 α32（31.5M params）lr 5e-5，evaluator lr 5e-6–1e-5，每轮 2k–5k updates；**8 GPUs × 80GB**，预训练约 32h，每轮后训练约 0.5–1 天。
- **推理成本**：A100 BF16 batch1：单轨迹模式仅生成 action、不生成视频，**0.65 s/plan**；best-of-8 对 8 候选分别想象未来并评估，**1.9 s/plan**（8 个候选 batch，2.9× 而非 8×）；evaluator utility Eq.13 按论文印刷为 `U = pNC·pDAC·(5·pTTC + 5·pEP + 2·pC)/12`（evaluator 有六头含 DDC，但 Eq.13 未含 pDDC）。

---

## 3. 结果（论文/README，未复现）

| 设置 | DriveRSI | DriveRSI-Scale（+SimScale） |
|---|---|---|
| NAVSIM navtest v1 单轨迹 PDMS | **92.0**（NC98.6/DAC99.2/TTC96.1/C100.0/EP86.1） | **92.1** |
| NAVSIM navtest v1 best-of-8 PDMS | **92.1** | **92.2** |
| NAVSIM v2 navtest EPDMS | **91.7** | **91.8** |
| NAVSIM v2 navhard two-stage EPDMS | **36.4** | **40.1** |
| HUGSIM prechallenge345 zero-shot closed-loop HD-Score | **38.8** | **45.1** |

- 论文/README 称 NAVSIM navtest 四基准 SOTA；单轨迹 92.1、best-of-8 92.2（Scale）；round 进展 single navtest PDMS：round0 90.3 → joint1 91.7 → joint2 92.0 → SimScale 92.1。
- 消融：Flow-GRPO 用 rule reward 使 PDMS 90.3→83.7；anchor β、探索 η、tie threshold δ、consensus、evaluator 训练集大小表详见论文。
- HUGSIM 评测为 `before_fixes`、GT navigation command、非 CARLA 3DGS 仿真；不是 B2D/CARLA 闭环。

---

## 4. 代码级/许可/审计

1. **NAVSIM 配置可读**：`src/configs/navsim_cfg.py`：`height=256,width=448`、`action_dim=3`、`future_action_steps=8`、`future_image_indices=[1,3,5,7]`、`history_num_frames=4`、4 个 command prompts、`action_num_inference_steps=10`、`video_num_inference_steps=5`、stage ratios 0.85/0.10/0.05 与 stage2 0.25/0.15/0.60、`batch_size=16`（发布 config，论文 global batch 128）、DINOv2/Wan2.2 路径在 `checkpoints/`。
2. **Eval 脚本重**：`scripts/eval/run_planning_eval.sh` 需要 checkpoint + `OPENSCENE_DATA_ROOT` + navtest data + metric cache metadata；`NUM_CANDIDATES` 默认 `1 8`，`NPROC_PER_NODE` 默认 8；N=1 用 `--mode wam`，N>1 用 `--mode vm --num-candidates N`；支持 `EVALUATOR_FUTURE=noise` 消融；输出 JSONL/summary。
3. **HUGSIM 脚本默认 8 GPU×2 server**：`hugsim/run_hugsim.sh` 默认 `GPUS="0 1 2 3 4 5 6 7"`、`SLOTS=2`、`SET=prechallenge345`；启动 16 个 pickle-socket model servers；`docs/hugsim.md` 写 SLOTS 2、每个约 25GB；依赖 HUGSIM_garage checkout、HUGSIM_DATA、HUGSIM_PYTHON；`hugsim/wire.py` 把 `cam_f0/b0/l0/r0` 映射到 HUGSIM `CAM_FRONT/BACK/FRONT_LEFT/FRONT_RIGHT`。
4. **Latency 脚本**：`scripts/eval/latency.py` 测 N=1/best-of-8 CUDA，默认 raw `--hw 1080 1920`，统计 preprocessing/model/total/p50/p90/peak；打印的参数数不含 VAE/text/scene encoders。
5. **权重/许可/依赖**：repo 无 `.pt/.pth/.ckpt/.safetensors`；HF/基础模型未下载未核；`environment.yml` Python3.10、diffusers 0.36.0、transformers 4.55.2、accelerate 1.12.0、timm 1.0.15、numpy 1.26.4、nuplan-devkit v1.2、shapely/geopandas/hydra/ray；README 另装 torch 2.9.0+cu126；`navsim/` 子集有独立 LICENSE；论文 CC BY-NC-ND 4.0，repo Apache-2.0。
6. **无 CARLA/B2D/F2D**：仅 NAVSIM v1/v2 + HUGSIM（HUGSIM 为非 CARLA 3DGS 闭环）；无固定 rig 6V/LiDAR/radar/work-zone/S5；无本地 CARLA/GPU 运行（未实测）。

---

## 5. 对 S7/S5 的判断

**S7：方法 watchlist，不是部署候选。**
- 可借鉴：policy/simulator/evaluator 同模型 MoT + failure-set mining + evaluator-aware Flow-GRPO + 单轨迹推理不生成视频；想象未来用于评价而非仅作训练目标。
- 不可直接部署：9.9B 参数、0.65s A100/plan（20Hz 需求下差数量级）、8×80GB 训练、HUGSIM 8GPU×2slot~25GB；front 256×448 NAVSIM 输入，非 fixed-rig 6V 1600×900 + LiDAR/radar；论文 CC BY-NC-ND、HF 权重未核；不改变 AlignDrive→SparseDriveV2→HiP-AD 顺序和 SafeDriveVLA fallback。
- **S5**：无 work-zone/S5 教师或 CARLA harness。

---

## 6. CPU-only 校验

`experiments/ad_models/test_driversi_contract.py` 已运行通过（读 snapshot + 论文/源码/配置/脚本，CPU only，无 CARLA/GPU/HF/权重）：

```text
OK: DriveRSI paper/repo/license/contract check (CPU only).
  arXiv 2612.22613v1 (2026-12-14, 18 pages, CC BY-NC-ND 4.0, no venue; Fudan/HKU/USTC)
  repo DriveRSI/DriveRSI 833b899 Apache-2.0, 140 files, no weights; HF DriveRSI/DriveRSI + Wan2.2 + DINOv2 unverified
  MoT policy 1.76B / simulator 7.18B / evaluator 0.82B / encoders 0.14B = 9.9B; 30 blocks, 24x128 attention
  front 256x448 + 4 history frames + command -> 8x3 @2Hz (4s); failure mining + joint post-training; single trajectory no video
  NAVSIM v1 92.0/92.1 (Scale 92.1/92.2); v2 91.7/91.8; navhard 36.4/40.1; HUGSIM HD 38.8/45.1
  A100 0.65s single / 1.9s best-of-8; 8x80GB training; HUGSIM 8x2 servers ~25GB; NAVSIM/HUGSIM only, not S7/S5; watchlist
```

事实文件：`repos/ad_models/driversi/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md,...}`。

---

## 7. 证明了什么 / 没证明什么

### 证明

- arXiv 2612.22613v1、18 页、6 作者/单位、无 venue、论文 CC BY-NC-ND 4.0；
- repo `DriveRSI/DriveRSI` commit `833b899`、Apache-2.0、140 files，无权重；
- 三角色 MoT、9.9B 参数拆分、failure-set RSI + Flow-GRPO 细节、NAVSIM/HUGSIM 结果与 A100 0.65/1.9s 成本；
- 配置/脚本关键契约（256×448、8 waypoints@2Hz、4 future latents、8 GPU eval/HUGSIM 2 slots~25GB、无 CARLA/6V/S5）。

### 没证明

- HF 权重/基础模型可访问性/许可；本地环境、训练/评测/复现；3090 显存/延迟；
- HUGSIM/NAVSIM/CARLA/S5 迁移性；代码实际运行正确性（仅静态审计）。

---

## 8. 参考

- <https://arxiv.org/abs/2612.22613>
- <https://driversi.github.io/>
- <https://github.com/DriveRSI/DriveRSI>（commit `833b899`）
- <https://huggingface.co/DriveRSI/DriveRSI>（README 链接；未核/未下载）
- `repos/ad_models/driversi/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md,...}`
- `experiments/ad_models/test_driversi_contract.py`
