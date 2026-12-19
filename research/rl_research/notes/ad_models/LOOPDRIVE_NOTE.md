# LoopDrive：选择性循环 Transformer 的紧凑端到端驾驶（HK PolyU/SJTU/Tongji/CUC/BIT/Afari/清华；DrivoR 4V 相机-only → NAVSIM v1 93.8 PDMS / v2 54.0 EPDMS / HUGSIM zero-shot RC 51.3、HD 37.3；21M/292 GFLOPs，参数 −48%/计算 −16.5%；paper arXiv nonexclusive-distrib 1.0；GitHub AFARI-Research/LoopDrive Apache-2.0 commit 2626255... curated snapshot 73 文件/269,899B；S7/S5 紧凑循环架构/效率 watchlist）

更新：2026-12-17  
来源：arXiv **2612.06316v1**（2026-12-03；cs.CV；comments Project page + Code；no journal ref；HTML **15 编号表/7 图**；PDF 未下载、页数未本地核验；paper **arXiv nonexclusive-distrib 1.0**）；作者 Haodi Weng、Bohan Li、Tong Zhao、Dongcheng Luo、Zhenxin Diao、Xiwu Chen、Feiyang Tan、Hangning Zhou、Hao Zhao（The Hong Kong Polytechnic University / Shanghai Jiao Tong University / Tongji University / Communication University of China / Beijing Institute of Technology / Afari Intelligent Drive / Tsinghua University）；项目页 https://victorvv-1024.github.io/LoopDrive/ ；代码 **AFARI-Research/LoopDrive** main commit **`2626255371cb87053c79132b44a6f7cb38551e4d`**（2026-12-07T13:13:30Z；Apache-2.0；tree 104 entries/87 blobs/18,894,224B raw；curated snapshot 6 根文件+`code/` 73 文件/269,899B（35 Python/5,294 行；18 MD/7 YAML/1 YML/7 SH/1 lock/4 no-ext）；排除 14 张图片 blobs/18,624,325B（assets，README 保留））。

结论先行：LoopDrive 在 DrivoR generate-then-select 架构上系统研究“哪些 Transformer 模块适合循环复用”。**感知编码器与轨迹解码器循环有效，轨迹评分器循环反而降分**；直接拿预训练 DINOv2 改循环编码器效果差，需**两阶段训练：先 ImageNet 蒸馏 DINOv2 ViT-S 到循环编码器，再冻结蒸馏编码器+LoRA 适配驾驶**。最终 LoopDrive 21M/292 GFLOPs，在 NAVSIM-v1/v2 与 HUGSIM 上保持或略超 DrivoR（41M/350 GFLOPs）。但仅 NAVSIM/HUGSIM（4 相机、无 LiDAR，HUGSIM 3DGS 非 CARLA），不是 S7 6V/B2D 可部署模型。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **LoopDrive: Compact End-to-End Autonomous Driving with Selectively Looped Transformers** |
| arXiv/状态 | **2612.06316v1**（2026-12-03；cs.CV；comments Project page + Code；no journal ref；HTML 15 编号表/7 图；PDF 未下载；paper arXiv nonexclusive-distrib 1.0） |
| 作者/单位 | Haodi Weng、Bohan Li、Tong Zhao、Dongcheng Luo、Zhenxin Diao、Xiwu Chen、Feiyang Tan、Hangning Zhou、Hao Zhao（HK PolyU / SJTU / Tongji / CUC / BIT / Afari Intelligent Drive / Tsinghua） |
| 代码/许可 | GitHub `AFARI-Research/LoopDrive` main commit `2626255371cb87053c79132b44a6f7cb38551e4d`（2026-12-07T13:13:30Z "Add encoder loop count checkpoints"；created 2026-12-02T14:45:55Z；pushed 2026-12-07T13:13:34Z；API size 18,075KB；65 stars/5 forks；**Apache-2.0** root LICENSE 11,357B + nested navsim/agents/drivoR/LICENSE Apache-2.0 11,357B；tree 104 entries/87 blobs/18,894,224B raw；curated snapshot 6 根文件+code/ 73 文件/269,899B（35 Python/5,294 行；18 MD/7 YAML/1 YML/7 SH/1 lock/4 no-ext）；排除 14 张图片 blobs/18,624,325B（2 PNG/6 GIF/6 JPG；assets/README.md 保留）；HF `AFARI-Research/LoopDrive` + ModelScope `AFARI/LoopDrive` 权重未下载/未核验，权重许可未核验） |
| 方法/评测 | DrivoR 4V 相机-only（cam_f0/cam_l0/cam_r0/cam_b0，3 帧历史+ego status，无 LiDAR）；64 候选×8 点@4s/0.5s；循环感知编码器（5 段 DINOv2 蒸馏块，默认 10 次，可选 8/10/12/15）+循环轨迹解码器（8 次，interval-conditioned gate），评分器不循环；ImageNet 蒸馏→冻结+LoRA 驾驶适配；NAVSIM-v1/v2 + HUGSIM zero-shot |

---

## 2. 方法/结果（论文 HTML/README，未实测）

- **DrivoR 基础**：4 相机图像 + ego status → 生成 64 条候选轨迹（8 poses/4s@0.5s）→ DINOv2 ViT-S 感知编码器 + 轨迹解码器 + 独立 scorer 打分选最高分。
- **选择性循环**：感知编码器把 12 层 ViT 换成 5 个连续 shared block 段（首尾各一次，中间段循环；默认 10 次 block applications，可推理时选 8/10/12/15）；轨迹解码器用单个 DrivoR block 循环 8 次 + interval-conditioned gates；**scorer 保持 untied**（loop-all 18M 反而降到 90.9）。
- **两阶段训练**：① ImageNet 蒸馏 DINOv2 ViT-S 到循环编码器（`configs/imagenet.yaml`: 20 epochs、batch 8/GPU、lr 1e-4、wd 1e-4）；② 冻结蒸馏编码器 + LoRA rank32 驾驶适配（navtest navtrain/trainval 25 epochs、navhard navtrain 20 epochs，4 GPU×batch16、lr 2e-4；SimScale 65k/134k 30/60 epochs，8 GPU×batch16、lr 2.828e-4；总 batch 64/128）。训练时随机循环步数，推理可单模型变步数。
- **评测配置**：navtest 12,146 scenes；navhard 5,912；navval 18,179；HUGSIM `prechallenge345` 345 episodes（HUGSIM_garage commit `c18814c...`，3DGS 闭环，非 CARLA）。`upstream.lock` 固定 DrivoR `fc6e5aa...`、NAVSIM navtest `0811876...`/navhard `359c7f7...`、DINOv2 `eaffc35...`、HUGSIM_garage `c18814c...`。
- 依赖：Python 3.10、torch 2.5.1、torchvision 0.20.1、pytorch-lightning 2.2.1、timm 0.9.12、numpy 1.26.4、hydra-core 1.3.2、opencv-python 4.11.0.86。

| 结果（未实测） | 数值/内容 | 说明 |
|---|---|---|
| NAVSIM-v1 navtest PDMS（Table 1） | LoopDrive 21M/292 GFLOPs **93.8**（trainval；+65k SimScale 94.2，+134k 94.4；navtrain 93.0）；DrivoR 41M/350 **93.7**（navtrain 93.1、+65k 94.0、+134k 94.6） | 参数 −48%、计算 −16.5%；DriveSuprim 93.5、Drive-JEPA 93.7、SparseDriveV2 92.0、Human driver 94.8、PDM-Closed 89.1 |
| NAVSIM-v2 navhard-two-stage EPDMS（Table 3） | LoopDrive **48.6 / 52.8 / 54.0**（无额外/+65k/+134k SimScale）；DrivoR 48.3/52.3/54.6；SimScale +185k 53.2；ZTRS 48.1 | 官方 metric fix 后 |
| HUGSIM zero-shot closed-loop（Table 2，345 episodes E/M/H/X） | LoopDrive RC 83.6/53.3/35.7/45.5 avg **51.3**，HD-Score 76.3/38.6/19.8/30.4 avg **37.3**；DrivoR avg 49.8/35.7；UniAD 45.9/32.7；LTF 38.9/23.7；VAD 31.4/13.4 | 非 CARLA 3DGS；HUGSIM README 提醒 wall-clock/路线采样波动 |
| 效率（Table 4，fp32 bs1 单 PPU，非指定 3090） | LoopDrive **21M/292 GFLOPs/112.5ms/403MiB/93.8**；DrivoR 41M/350/117.8ms/480MiB/93.7；Drive-JEPA 311M/158/84.2ms/1229MiB/93.7；LTF 56M/27/16.3ms/271MiB/83.8 | README loop counts S/M/L/Max 8/10/12/15→234.9/292.4/350.0/436.3 GFLOPs |
| 消融 navval PDMS（Table 5/README） | main **91.5**；loop-trajectory 91.0；loop-encoder 91.0；loop-all 18M **90.9**；no-distill 87.5；frozen-encoder 86.3；full-finetune 89.5；fixed-counts 91.0；no-interval-cond 90.3 | 循环 scorer 降分；蒸馏+LoRA 关键 |
| 局限 | 仅 NAVSIM-v1/v2 + HUGSIM 3DGS；4 相机无 LiDAR、config 图 1148×672；无 CARLA0.9.16/B2D0.0.4/fixed-rig 6V/S5 runtime/LEAD；HF/ModelScope 权重与数据未下载/核验，权重许可未核验；paper nonexclusive vs repo Apache-2.0；训练 4–8 GPU；112.5ms 非 3090 实测 | 未实测 |

---

## 3. 代码级审计/许可/边界

1. **可用性/许可**：GitHub `AFARI-Research/LoopDrive` main commit `2626255371cb87053c79132b44a6f7cb38551e4d`（2026-12-07T13:13:30Z；created 2026-12-02；API size 18,075KB；65 stars/5 forks；Apache-2.0 root + nested DrivoR LICENSE；tree 104 entries/87 blobs/18,894,224B raw）；curated snapshot 6 根文件+`code/` 73 文件/269,899B（35 Python/5,294 行；18 MD/7 YAML/1 YML/7 SH/1 lock/4 no-ext=LICENSE+.gitignore+.gitattributes+navsim/agents/drivoR/LICENSE）；排除 14 张图片/18,624,325B（assets 中 2 PNG/6 GIF/6 JPG；`assets/README.md` 保留）。无权重/checkpoint/数据。HF `AFARI-Research/LoopDrive`、ModelScope `AFARI/LoopDrive` 权重与 NAVSIM/OpenScene/SimScale/HUGSIM 数据未下载/验证。
2. **代码级检查**：35 Python AST 通过；8 YAML `safe_load`（configs/navtest/navhard/navval/hugsim/imagenet、environment.yml、drivoR agent.yaml、loopdrive planner.yaml）；7 SH `bash -n`；`upstream.lock` YAML 可解析；静态核对 README/checkpoint links、planner.yaml（proposal_num 64、image_size 1148×672、cam_f0/l0/r0/b0 各 [3]、cam_l1/l2 与 lidar_pc 为空、trajectory 4s/0.5s、LoRA rank32）、`LoopDriveModel` 9 个 variants、encoder `LAYERS/BOUNDS/COUNT_RANGES/EVAL_COUNTS`、`LoopDriveAgent` 输入 camera 列表与 strict checkpoint load、configs 训练/scene 数；**本机缺 torch → LoopDriveAgent import、NAVSIM/HUGSIM 推理/训练/评测未运行**；无 `__pycache__`/`.pyc`。
3. **边界**：LoopDrive 是相机-only 端到端规划器（4 路 NAVSIM 相机、3 帧历史、无 LiDAR/radar），只在 NAVSIM-v1/v2（OpenScene/nuPlan 派生 pseudo-closed-loop）及 HUGSIM 3DGS 零样本闭环验证；非 CARLA 0.9.16/B2D 0.0.4/fixed-rig 6V 或 S5 work-zone runtime/LEAD。权重/数据未下载，权重 license 未核验；paper arXiv nonexclusive-distrib 1.0 vs repo Apache-2.0；训练配置需 4–8 GPU，112.5ms 是 fp32 bs1 单 PPU（未指定 3090）。

---

## 4. 对 S7/S5 的判断

**S7/S5：紧凑/选择性循环 Transformer 架构与效率 watchlist，不是部署候选/教师。**
- 可借鉴：① **按模块计算角色选择性循环**（感知编码器、轨迹解码器循环；scorer 独立）与 **5 段连续共享块 + interval-conditioned gate** 的架构设计；② **ImageNet 蒸馏 DINOv2 → 冻结 + LoRA 驾驶适配** 的两阶段训练配方（直接适配循环编码器仅 87.5，蒸馏后 91.5）；③ **可变 loop count**（8/10/12/15）按算力预算换精度；④ 4 相机 3 帧历史 + ego status 的纯相机输入配置、NAVSIM/HUGSIM 评测流程与 configs 可作为后续紧凑 S7/S5 模型参考。
- 不可直接用于 S7/S5：仅 4 路 NAVSIM 相机（cam_f0/l0/r0/b0）无 LiDAR、无 fixed-rig 6V 1600×900 标定/雷达；未在 CARLA0.9.16/B2D0.0.4/S5 construction 场景验证；权重、数据未下载/核实许可，paper arXiv nonexclusive 与 repo Apache-2.0 分离；训练需 4–8 GPU，单 PPU 112.5ms 未在 3090 实测。**不改变 S7 AlignDrive→SparseDriveV2→HiP-AD 顺序、SafeDriveVLA 单前视 fallback 或 S5 LEAD/CaRL 教师路线。**

---

## 5. CPU-only 校验

`experiments/ad_models/test_loopdrive_contract.py` 已运行通过（CPU-only，读 snapshot/论文/代码元数据与静态检查，无 GPU/权重/数据/模型）：
- 35 Python AST、8 YAML safe_load、7 SH `bash -n` 通过；torch 缺失未运行 import/NAVSIM/HUGSIM/train/eval；无 `__pycache__`/`.pyc`。
- 事实文件：`repos/ad_models/loopdrive/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md,commits.txt,cpu_check_output.txt}` + `code/`（73 文件/269,899B；`cpu_check_output.txt` 与测试 stdout 一致）。

---

## 6. 证明了什么 / 没证明什么

### 证明

- arXiv 2612.06316v1、cs.CV、2026-12-03、HTML 15 编号表/7 图、paper arXiv nonexclusive-distrib 1.0、9 作者/7 单位；
- GitHub `AFARI-Research/LoopDrive` main commit `2626255371c...`、Apache-2.0 + nested DrivoR Apache-2.0、tree 104 entries/87 blobs/18,894,224B、curated snapshot 73 文件/269,899B（35 Python/5,294 行）、排除 14 图片/18,624,325B；权重/数据未下载；
- 方法/配置/Table 1–5/README 数值与静态约束；35 Python AST/8 YAML/7 SH 通过；未实测。

### 没证明

- HF/ModelScope 权重与权重 license、NAVSIM/OpenScene/SimScale/HUGSIM 数据、LoopDriveAgent/model 推理、NAVSIM/HUGSIM 闭环、训练/Tables 1–15 复现、3090 延迟/显存、CARLA0.9.16/B2D0.0.4/fixed-rig 6V/S5/LEAD 迁移。**未实测**。
