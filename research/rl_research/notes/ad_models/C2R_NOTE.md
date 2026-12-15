# Coarse-to-Refine（C2R）：单次自回归 Pass 内“粗轨迹→显式推理→精轨迹”的驾驶 VLA；NAVSIM v1 92.1 PDMS / v2 EPDMS† 90.4；Apache-2.0 代码、HF 权重未核、单前视非 S7 可部署

更新：2026-12-15  
来源：arXiv **2612.04922v1**（2026-12-03，36 页；cs.CV；**NeurIPS 2026 Poster**；paper **arXiv nonexclusive-distrib 1.0**）、论文 PDF、GitHub `Mashiroln/Coarse2Refine` commit `a5796bf`（2026-12-05，**Apache-2.0**）关键源码/配置/脚本/统计审计。只读/CPU；**无权重下载、无 CARLA/GPU/vLLM 调用**。  
结论先行：C2R 把驾驶轨迹生成改成**单次自回归 pass**：先给粗轨迹 τc，再对粗轨迹做显式对象/行为/自然语言 refinement reasoning，最后生成精轨迹 τf；标准推理只消费最终解析出的 τf，不需要外部 planner 或多轮循环。训练用 GSRS 数据构造（G1 用 Qwen3-VL-235B 基于人类 GT 做 prefix reasoning；I1 warmup SFT；G2 用 warmup 策略采样候选、NAVSIM scorer 选 refined 目标、Qwen3-VL-235B 标注 refinement reasoning；I2 C2R SFT），再用 NAVSIM PDMS 作为 verified reward 做 RLVR（GRPO + SAPO-style soft gating + segment weights 0.25/0.70/1.60）。结果（论文，未复现）：NAVSIM v1 **92.1 PDMS**、v2 **E 87.2 / EPDMS† 90.4**、NavHard **49.6 EPDMS**（SimScale + scorer）；非 scorer navtrain-only **34.0**、SimScale **42.8**。**代码级/审计**：repo 代码 Apache-2.0 但 **HF `MashiroLn/Coarse2Refine` 权重/标注未核（API 超时）/未下载**；`docs/quick_start.md`/`docs/deploy.md` 与 `scripts/run_eval.sh` 仍是 Curious-VLA/Qwen2.5-VL 旧内容，`scripts/run_rl_train.sh` 仍指向 Curious-VLA 配置；C2R 专用入口是 `run_c2r_pdm_score_evaluation.sh` + `agent=coarse2refine`；Qwen3-VL-4B 全参 SFT/RL 8×H100，H20 vLLM BF16 1.98 s/scene，**单前视、NAVSIM v1/v2 only、无 CARLA/B2D/6V/LiDAR/radar/work-zone**。只作 **方法/架构 watchlist**，不改 S7 6V 顺序或 S5 教师线。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **Coarse-to-Refine: Trajectory Self-Refinement in Single Autoregressive Pass for Driving VLA** |
| arXiv/状态 | **2612.04922v1**（2026-12-03；36 页；cs.CV；arXiv abs comment / PDF footer：NeurIPS 2026 Poster）；paper license **arXiv nonexclusive-distrib 1.0** |
| 作者/单位 | Canyu Chen*, Yuguang Yang*, Jianing Pang, Zhewen Tan, Cheng Chi, Chunyang Liu, Kehua Sheng, Linlin Yang, Xiaoyan Luo, Bo Zhang†, Yan Wang†, Baochang Zhang†；北航（国家卓越工程师学院/电子信息工程学院/计算机学院/宇航学院/杭州创新研究院）、清华 AIR、中国人民大学、DiDi、中国传媒大学；*equal contribution |
| 代码/仓库 | `https://github.com/Mashiroln/Coarse2Refine`，commit `a5796bf1e1629805c372b57d9165185acb505967`（2026-12-05 “Trim Ray scorer and training notes”），**Apache-2.0**；405 blobs / 235,159 tree bytes；GitHub API 当时限流，stars/forks 未取 |
| 权重/标注 | **repo 无权重/训练数据**；README 指向 Hugging Face `MashiroLn/Coarse2Refine`（navtrain、SimScale RL checkpoint 与 coarse-to-refined annotations；Model Zoo 标 103,259 / 204,393 examples）；HF API 超时**未核、未下载** |
| 许可 | root LICENSE Apache-2.0；`navsim_eval/LICENSE` Apache-2.0；`EasyR1/LICENSE` Apache-2.0；Qwen3-VL-4B base、LLaMA-Factory、vLLM、NAVSIM 等按上游条款；论文本身 arXiv nonexclusive |

---

## 2. 方法/训练/输入输出

- **单 pass 自精炼**：输出格式为 `coarse_trajectory` → `critical_objects`（12 类 yes/no）+ `meta_behaviour`（speed × command）+ `explanation`（约 100 词）→ `future_trajectory`。推理时 planner **只用最后一个 `future_trajectory`**，没有多轮 feedback、没有外部 planner；与 Prefix Reasoning（先 reasoning 再 trajectory）相比，关键是把“粗轨迹”作为推理对象。
- **GSRS 数据构造**：
  1. **G1 Prefix Annotation**：在训练集上用 Qwen3-VL-235B + 简单规则（由 `ego_status.driving_command` 等生成参考）从人类 GT 轨迹标注 prefix reasoning（critical_objects/meta_behaviour/explanation）；**只离线标注训练样本**。
  2. **I1 Warmup SFT**：Qwen3-VL-4B 全参 SFT 学 prefix reasoning + trajectory，得到 πwarmup。
  3. **G2 C2R Synthesis**：πwarmup 在训练集采样候选轨迹，NAVSIM scorer 选最佳候选作为 refined target τf（人类 GT 保持为 coarse τc），再让 Qwen3-VL-235B 从 τc→τf 标注 refinement reasoning；refined 轨迹平均 PDMS **96.41**（human GT 94.10），≥95 占比 87.99% vs 54.58%。
  4. **I2 C2R SFT**：从 I1 checkpoint 做全参 SFT，监督 τc、Rref、τf。
- **RLVR / SWSAPO**：从 I2 初始化，reward 只来自解析后的最终 τf 的 NAVSIM PDMS；不可解析/无效响应 reward 0；group-relative advantage、SAPO-style soft gating、segment weights **0.25（coarse）/0.70（reasoning）/1.60（future）**（偏向最终轨迹 token）；ADAS 只做训练场景筛选，不引入新标签/外部 planner。
- **输入**：**单前视相机图** `cam_f0=[3]`（其余相机与 LiDAR 全部关）、high-level intent/command、最近 4 个 ego_status 位姿（1.5 s @2 Hz，含当前帧）；`driving_prompt` 强制 history 为 4×3。`compute_trajectory` 从 `history[-1].driving_command` 按 `turn left / go straight / turn right / unknown` 取 intent。
- **输出/解析**：8 个 `(x, y, heading)` waypoint @2 Hz（4 s）；`refined_waypoints` 只在最后一个 `</think>` 后找最终 `future_trajectory` JSON 字段，要求 8 个有限 3D 点；失败/服务器异常时 **constant-velocity fallback**（`x=1..8 * 0.5 * current_speed`，y/heading=0）。`variant=navtrain` 用 `navtrain_stats.json` mean/std 反归一化；`variant=simscale` 直接用 raw 输出。
- **训练配置**：`configs/c2r/sft_stage1.yaml`/`sft_stage2.yaml` 全模块 BF16 SFT、Qwen3-VL-4B、每阶段 3 epochs、effective global batch 32（stage1 per-device 4×1，stage2 per-device 2×1 + ds_z2）、lr 4e-5、cosine、warmup 0.1、cutoff 65536、image_max_pixels 262144；`train_rl.sh` 用 EasyR1 `segment_sapo`、rollout_batch 512、max_response_length 3072、G=8、lr 1e-6、8 GPU/节点、12 epochs、reward `compute_score_fast`。
- **计算/延迟**：论文 Table 11：训练硬件 **1×8×H100 node**，SFT 约 **62 H100-hours**，RLVR 约 **144 H100-hours**。Table 19/21：H20、单 vLLM 0.26.0、TP1、batch 1、greedy、max 768 输出 token、BF16 serial，**1.98 s/scene**（Prefix-Guided 1.50 s；AutoVLA text-waypoint 9.31 s）；优化版用 FP8 W8A8 + CUDA graphs + prefix cache（单独报告）。

---

## 3. 结果（论文报告，未复现）

| Benchmark | C2R | 子指标/备注 |
|---|---|---|
| **NAVSIM v1 NavTest** | **PDMS 92.1** | NC 98.8 / DAC 97.9 / EP 89.0 / TTC 95.4 / C 100.0；Prefix Reasoning baseline 86.5；对比 FLARE 91.4、LaST-VLA 91.3、DriveFine 91.8（1×C LLaDA-8B） |
| **NAVSIM v2 NavTest** | **EPDMS 87.2（† 90.4）** | NC 98.9 / DAC 97.9 / DDC 99.0 / TLC 99.9 / EP 91.1 / TTC 98.3 / LK 96.4 / C 98.3 / EC 83.2；† = NAVSIM v2 official bug-fixed EPDMS |
| **NavHard（SimScale + scorer）** | **49.6 EPDMS** | S1 NC 98.4/DAC 96.9/EP 83.2/TTC 98.4/HC 97.8/EPDMS 84.5；S2 NC 93.1/DAC 86.7/EP 80.8/TTC 90.1/HC 95.6/EPDMS 58.8 |
| NavHard 非 scorer | **34.0（navtrain only）/ 42.8（+SimScale）** | Stage 1/2 EPDMS 80.1/41.6（navtrain）、80.9/53.3（+SimScale） |
| SFT cross-backbone（EPDMS†） | Qwen3-VL-4B 87.24→**88.28**；Qwen3-VL-8B 86.19→87.51；InternVL3.5-8B 85.04→87.70 | Prefix → C2R；RLVR 后 90.4（SWSAPO） |
| 消融目标/格式 | 粗轨迹源用 πwarmup 生成 vs human GT 等；pause tokens + RLVR 崩塌无有效轨迹 | 论文称 refinement formulation 带主要 IL 增益，RLVR 依赖有语义的 reasoning tokens |

> 注：NavHard 的 49.6 是 scorer-based 结果，论文表格将其与 non-scorer 行分开展示；与其他 VLA 对比时应按协议区分。

---

## 4. 代码级/仓库/许可/审计

1. **C2R 专用代码存在且可读**：`navsim_eval/navsim/agents/coarse2refine/{agent.py,trajectory.py,prompt.txt,navtrain_stats.json}` 完整实现单前视 sensor config、4 帧 history prompt、最终 `future_trajectory` 解析、navtrain 反归一化、constant-velocity fallback；`run_c2r_pdm_score_evaluation.sh` 设 `agent=coarse2refine`。另有 `scripts/serve_c2r.sh`（vLLM 多卡端口 8192+）、`scripts/rollout.py`（重复采样/断点续跑/并发）、`configs/c2r/{sft_stage1,sft_stage2,train_rl.sh}`、`datasets/datasets_info.json`、`stats/trajectory_stats_train.json`、`sft/ds_z2_config.json`。
2. **文档/脚本明显 stale**：`docs/quick_start.md`、`docs/deploy.md`、`docs/train_sft.md`、`docs/train_grpo.md` 仍以 **Curious-VLA / Qwen2.5-VL-3B** 为主语，`docs/quick_start.md` 仍让下载 `MashiroLn/Curious-VLA`，引用 `scripts/run_rl_train.sh`/`curious_vla` agent；`scripts/run_eval.sh` 仍写 `EXPERIMENT_NAME=curious_vla_qwen2_5_vl_3b_sft_stage2`、`AGENT_NAME=navsim_qwen_norm_cot_baseline_agent`、`TEMPLATE=qwen2_vl`。`scripts/run_rl_train.sh` 是指向 `../configs/curious_vla/train_rl.sh` 的 symlink（该目标未在本次 sparse checkout 中），而 C2R 配置是 `configs/c2r/train_rl.sh`。复现时必须按 README C2R 入口，不要照 docs 旧命令。
3. **数据/训练路径是占位**：`datasets/datasets_info.json` 指向 `/path/to/QA_sft_navsim_train_cot_1view_103k_golden.json` 与 `/path/to/c2r_navtrain_annotations.json`；`train_rl.sh` 指向 `/path/to/c2r_navtrain_rl@train` 与 `@test`；`configs/c2r/sft_stage1.yaml` 的 deepspeed 路径是 `LLaMA-Factory/examples/deepspeed/ds_z0_config.json`（依赖 setup_env 克隆 LLaMA-Factory）；需外部数据/HF annotations 和本地模型路径。
4. **权重/许可**：repo 自身无 `.pt/.pth/.ckpt`；README 宣称 HF 有 navtrain 与 SimScale RL checkpoint + annotations，但 **HF API 超时，未核**。root code 为 Apache-2.0，但 Qwen3-VL-4B base、LLaMA-Factory、EasyR1/vLLM、NAVSIM 等组件/权重条款独立；论文是 arXiv nonexclusive，不可默认等同 Apache。
5. **部署/传感器不兼容**：单相机（仅 `cam_f0`）+ 4 帧 ego 历史，无 6V/固定 rig、无 LiDAR/radar；Qwen3-VL-4B 全参 SFT/RL 8×H100、H20 1.98s/scene；无 CARLA/Bench2Drive/Fail2Drive agent，无 work-zone/S5 harness。`Agent` 依赖 `CuriousVLAClient` HTTP 服务器（`server_urls` 逗号分隔），不是直接 CARLA 20Hz 控制接口。

---

## 5. 对 S7/S5 的判断

**S7：只进方法/架构 watchlist，不是部署候选。**

- 单次自回归粗→推理→精轨迹的监督/RL 设计（尤其 segment-weighted RLVR、refinement 目标的 scorer 合成）可作为 VLA/轨迹专家后训练参考；
- 但单前视、NAVSIM v1/v2 only、无 6V fixed-rig/LiDAR/radar、4B VLM 全量训练 8×H100、H20 1.98 s/scene，且权重未核/HF 不可达；**不替代 Rig 6V 顺序（AlignDrive → SparseDriveV2 → HiP-AD）或 SafeDriveVLA 单前视 fallback**；
- 无 CARLA/B2D 闭环代码，不能作为 S7 CARLA 环境替代。

**S5：无施工区/教师证据。**

- 无 work-zone 场景、无 LEAD/PDM-Lite scenario 语义接口、无 CARLA；不改变 S5 教师/bridge 路线。

---

## 6. CPU-only 校验

`experiments/ad_models/test_c2r_contract.py` 已运行通过（读 snapshot/论文事实 + 关键源码/配置/脚本/许可，CPU only，无 CARLA/GPU/vLLM/权重）：

```text
OK: C2R paper/repo/license/contract check (CPU only).
  arXiv 2612.04922v1 (2026-12-03, 36 pages, NeurIPS 2026 Poster, arXiv nonexclusive-distrib 1.0)
  repo Mashiroln/Coarse2Refine a5796bf Apache-2.0; no weights in repo; HF MashiroLn/Coarse2Refine unverified
  single front cam_f0 + 4 ego poses + command -> 8x3 @2Hz (4s), single-pass coarse->reason->refined, constant-velocity fallback
  NAVSIM v1 92.1 PDMS; v2 87.2 EPDMS (90.4 dagger); NavHard 49.6 scorer / 34.0 navtrain non-scorer / 42.8 SimScale
  1x8xH100 training; H20 vLLM BF16 1.98s/scene; stale Curious-VLA docs/scripts; NAVSIM-only, not S7/S5; method watchlist
```

事实文件：`repos/ad_models/coarse2refine/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md,...}`。

---

## 7. 证明了什么 / 没证明什么

### 证明

- arXiv 2612.04922v1、NeurIPS 2026 Poster、36 页、12 位作者/单位、paper arXiv nonexclusive；
- repo `Mashiroln/Coarse2Refine` commit `a5796bf`、Apache-2.0、405 blobs/235KB、C2R agent/prompt/parser/stats/configs/eval/rollout 存在；
- 输入单前视 `cam_f0=[3]` + 4 帧 ego history + command，输出 8×3@2Hz，解析/fallback/反归一化代码路径；
- 论文结果口径（v1 92.1、v2 87.2/90.4†、NavHard 49.6/34.0/42.8）、训练硬件与 H20 延迟表；
- docs/scripts stale（Curious-VLA/Qwen2.5-VL 残留）与 HF 权重未核、无 CARLA/B2D/6V/S5。

### 没证明

- HF checkpoints/annotations 是否存在/可访问/结构与许可；本地环境 setup、vLLM 服务、agent 客户端联调；
- 任何分数、延迟、训练成本复现；3090 显存/延迟；
- 对 S7 fixed-rig 6V/CARLA 20Hz 或 S5 施工区的可迁移性/安全性。

---

## 8. 参考

- <https://arxiv.org/abs/2612.04922>
- <https://github.com/Mashiroln/Coarse2Refine>（commit `a5796bf`）
- <https://huggingface.co/MashiroLn/Coarse2Refine>（README 链接；未核/未下载）
- `repos/ad_models/coarse2refine/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md,...}`
- `experiments/ad_models/test_c2r_contract.py`
