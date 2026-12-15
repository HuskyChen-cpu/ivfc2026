# DriveFuture：NeurIPS 2026 poster；future-conditioned latent world model + LatentAlign/PFG；NAVSIM v2 navhard 55.5（GTRS-Dense）/navtest 89.9/v1 90.7；repo 无 code/weights/LICENSE

更新：2026-12-15  
来源：arXiv **2605.09701v1**（2026-05-10，24 页/7 图；cs.CV；paper license **CC BY 4.0**；PDF footer Preprint；arXiv metadata 无 venue；NeurIPS 2026 Poster 页面 `neurips.cc/virtual/2026/poster/149040` 列出）、论文 PDF、GitHub `damonxzhou/DriveFuture` commit `c41dbafe` 仓库元数据/README/文件检查。只读/CPU；**无 code/checkpoint 可下载，未跑 GPU/CARLA/模型**。  
结论先行：DriveFuture 把**未来 world latent 作为扩散轨迹规划器的显式条件**而非仅辅助预测：训练期先由当前 latent + 轨迹意图预测未来 latent，再用**单层 cross-attention Future Alignment Adapter** 对 stop-gradient GT 未来 BEV token bank 做 grounding，**LatentAlign** sigmoid 课程逐渐从 GT grounded future 过渡到自预测 future；推理时 adapter 旁路，只条件于预测未来 latent，并用 **PFG（Progressive Foresight Guidance）** 解决“预测未来需要轨迹、轨迹又需要未来”的循环：CFG 三分支（unconditional / 运动学恒加速外推 / Tweedie 自洽轨迹估计），随去噪进度在 kinematic（高噪声）和 Tweedie（低噪声）间切换；diT 轨迹规划器（5 层，默认 100 proposals，8 poses @0.5s=4s），可选外部 **GTRS-Dense** scorer 选最终轨迹。输入为 **2 帧时间 + 两条 6 相机拼接全景（front: left-front/front/right-front；rear: left-rear/rear/right-rear），每条 2048×512** + ego status；论文未提 LiDAR；训练 **8×NVIDIA 5090**、100–130 epochs、Adam lr1e-4、batch16 + grad accum5、bf16、λplan=λbev=10。论文结果：**NAVSIM-v2 navhard 55.5 EPDMS（with GTRS-Dense；无 GTRS 消融 full 34.6）/ navtest corrected EPDMS 89.9（legacy EPDMS* 86.4）/ v1 PDMS 90.7**；未报告参数/延迟/VRAM。**仓库是空壳**：`damonxzhou/DriveFuture` 仅 3 个 blob（README.md、DriveFuture.png、**2 字节 CRLF 的 `assets/submission.pkl` 占位文件**），**无 LICENSE/无源码/无 config/无 checkpoint**，README 写代码和权重 TBD 且 Getting Started 片段残缺；无法审计因果推理/输入预处理/checkpoint/许可或复现。无 CARLA/B2D/6V/fixed-rig/work-zone；只进 future-conditioned latent world model + LatentAlign/PFG 方法 watchlist，非 S7 可部署。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **DriveFuture: Future-Aware Latent World Models for Autonomous Driving** |
| arXiv/状态 | **2605.09701v1**（Submitted 2026-05-10；24 页/7 图；cs.CV）；PDF footer **Preprint**；arXiv metadata **无 comments/venue**；被 **NeurIPS 2026 Poster** 页面列出（`neurips.cc/virtual/2026/poster/149040`，web 核实；README 未写 venue） |
| 许可 | paper **CC BY 4.0**；repo **无 LICENSE（GitHub API license null）**；无 code/checkpoint license；无 weight hash |
| 作者/单位 | Yufeng Hong*, Xiaotian Zhou*, Yingyan Li, Xiangpo Zhou, Lin Liu, Yadan Luo, Shaoqing Xu, Lei Yang, Ziying Song†；北京理工大学、中科院自动化所、北京航空航天大学、北京交通大学、昆士兰大学、澳门大学、南洋理工、燕山大学 |
| 代码/仓库 | repo `damonxzhou/DriveFuture`，默认 `main`，commit `c41dbafe480a7ceb6ebc71ae3154604b97ca7547`（2026-11-04 “Rename submission.pkl to assets/submission.pkl”，创建于 2026-11-04T15:18:51Z），2,205KB / 0 stars / 0 forks / 3 个 blob；**仅 README.md（3,483B）、DriveFuture.png（1,016,001B）、assets/submission.pkl（2 字节 CRLF）** |
| 发布状态 | README news “TBD: Code and checkpoints will be released soon”；Getting Started 缺失，残留片段 `ing started from NAVSIM environment preparation]`；`assets/submission.pkl` 仅 `\r\n` 2 字节，空占位，不是有效 NAVSIM submission |

---

## 2. 方法（论文）

- **整体**：基于 **TransFuser** 规划 pipeline + 条件扩散轨迹规划器；可选 **GTRS-Dense** scorer 选最终轨迹。
- **输入**：**两个时间帧 + 两条拼接全景**：front panorama 由 left-front/front/right-front 三相机拼接，rear panorama 由 left-rear/rear/right-rear 三相机拼接；每条 resize 至 **2048×512**；加 ego status。论文未提 LiDAR；代码不可得无法验证实际 sensor/preprocessing。
- **场景 latent**：BEV encoder 将观测+ego status 编码为 `Z_t ∈ R^{65×256}`（64 个 spatial BEV tokens，由 16×64 BEV anchors 下采样 + 1 个 ego-status token）。
- **Latent Dynamics Predictor**：轨迹 tokenizer `E_tau`（8 poses，归一化差分 `dx,dy` + `sin/cos heading`）与 `Z_t` concat；`K=16` learnable future queries 经 transformer decoder 层 attend `[Z_t || E_tau]` 预测未来 latent `Z_hat_{t+T}`；训练期轨迹条件从 GT trajectory / 恒加速度运动学 surrogate `tau_kin` / learned null token 三源按概率 `(p_gt,p_kin,p_empty)` 随机采样。
- **Future Alignment Adapter**：单层 multi-head cross-attention，query=预测未来 latent，key/value=**stop-gradient GT 未来 BEV token bank** `Z_{t+T}=sg(phi_enc(I_{t+T}))`；训练时有未来帧的样本用 grounded latent，否则退回预测 latent；**推理时旁路 adapter，直接条件于预测未来 latent**。
- **LatentAlign**：sigmoid annealing `alpha(e)=1-sigma(beta(e-e0))` 在训练中逐渐从 grounded future latent `Z^c_{t+T}` 过渡到自预测 `Z_hat_{t+T}`；`tf=1.5, qs=16, e0=0.83`。
- **Planning Decoder**：条件 DiT，动作空间为差分轨迹 `(dx,dy,sin theta,cos theta)`；5 层 transformer；每块先 cross-attend scene `[e_s || Z_t]` 再 cross-attend future context `Z^c_{t+T}`；未来 cross-attention 输出投影零初始化以 warm-start；默认 **100 proposals**，8 poses @0.5s = 4s。
- **推理 PFG（Progressive Foresight Guidance）**：CFG 三支（unconditional / 运动学恒加速外推 `tau_kin` / Tweedie 自洽轨迹 `tau_tw = cumsum(a_hat_0)`）；相位参数 `(rho,nu)=(0.7,0.3)`，默认强度 `(w_kin,w_tw)=(1.5,2.5)`；高噪声靠 kinematic 稳定，低噪声靠 Tweedie 轨迹精修；`use_dspcfg` 等开关见附录；论文称推理不使用未来观测/GT 轨迹；navhard leaderboard 提交用 **GTRS-Dense scorer** 从 proposals 选最终轨迹。
- **训练**：NAVSIM navtrain；**8×NVIDIA 5090**；100 epochs（主文 implementation；附录 dev runs 100–130 epochs）；Adam lr **1e-4**；batch **16/step + gradient accumulation 5**；bf16；grad clip 1.0；`L = 10*L_plan + 10*L_BEV`（DDPM noise MSE + 7 类 BEV 语义 CE）；论文未报告参数量/推理延迟/VRAM。

---

## 3. 结果（论文报告，未复现）

| 项 | 结果 |
|---|---|
| NAVSIM-v2 **navhard** EPDMS | **55.5**（NC90.6/DAC87.5/DDC94.1/TL99.1/EP84.6/TTC88.8/LK58.3/HC93.5/EC45.6；**使用 GTRS-Dense scorer**；navhard 官方两阶段 s1×s2） |
| 去掉 GTRS-Dense 的消融（navhard EPDMS） | baseline KS+GT 30.9；future MSE+KS+GT 32.1；implicit future only 32.0；full implicit future+KS+GT **34.6** |
| NAVSIM-v2 navtest EPDMS | **89.9 corrected EPDMS**（EPDMS* legacy 86.4；NC98.8/DAC99.1/DDC99.6/TL99.9/EP86.6/TTC98.4/LK96.4/HC98.3/EC74.8） |
| NAVSIM-v1 navtest PDMS | **90.7**（NC98.8/DAC99.1/TTC95.4/Comfort100/EP84.2） |
| 超参敏感性（navhard，无 GTRS） | `tf` 0.5/1.0/1.5 = 30.2/31.2/34.6；`qs` 4/16/64 = 28.2/34.6/33.7；`e0` 0.75/0.83/0.95 = 29.2/34.6/28.9 |
| 参数/延迟/VRAM | **未报告/未实测** |

---

## 4. 代码级/仓库核查发现

1. **仓库空壳、无 code/weights/LICENSE**：`damonxzhou/DriveFuture` tree 仅 3 个 blob：`README.md`（3483B）、`DriveFuture.png`（1016001B）、`assets/submission.pkl`；无 `.py`/config/weight 文件；GitHub API license=`null`，repo 无 `LICENSE` 文件。README 明确 `TBD: Code and checkpoints will be released soon`。
2. **`assets/submission.pkl` 是 2 字节空占位**：内容是 `\r\n`，不是有效 NAVSIM submission pickle；不能用于任何提交/复现。
3. **README 残缺**：`Getting Started` 章节缺失，残留片段 `ing started from NAVSIM environment preparation]`；无安装/评测/权重下载命令；无 venue 信息。
4. **无法验证因果/输入/权重**：由于无源码，无法验证 adapter 旁路、PFG CFG/Tweedie 实现、GTRS-Dense scorer 调用、推理是否真不用未来观测/GT 轨迹、输入预处理/sensor 配置、checkpoint strict 加载、性能数据与许可；论文称推理不读未来观测/GT 轨迹，训练期使用 stop-gradient 未来观测与 GT 轨迹/运动学条件 + LatentAlign；navhard Stage 2 合成未来观测是 benchmark 协议要求（非模型输入）。
5. **外部依赖**：navhard 55.5 依赖 **GTRS-Dense scorer**（NVIDIA GTRS 系，repo 未提供）；无 scorer 时 full 模型消融为 34.6；EPDMS 与 EPDMS* 口径差异按论文附录式(18) human-filtered vs legacy。
6. **输入传感器（论文口径）**：2 帧 × 两条 3 相机拼接全景（6 相机视角，front/rear 各 2048×512）+ ego status；不是 S7 6V fixed-rig 原始布局/FOV/标定/10Hz，亦非 CARLA/B2D；未提 LiDAR（无代码可核）。
7. **许可缺失**：paper 仅 CC BY 4.0；repo 无 LICENSE 覆盖代码/权重；无权重/哈希；复用/再分发需等作者发布并澄清许可（NeurIPS 2026 poster 页面列出，但 arXiv metadata 未声明 venue）。
8. **无 CARLA/B2D/work-zone**：仅 NAVSIM 开环/伪仿真 navhard；无 CARLA/B2D agent、无 work-zone/S5。

---

## 5. 对 S7/S5 的判断

**S7：方法 watchlist，不是可部署候选。**

- 无代码、无权重、无 LICENSE；`submission.pkl` 空占位；
- 输入 2 帧 + 6 相机拼接双全景 2048×512，不是 S7 fixed-rig 6V 原始 10Hz/标定接口；无 LiDAR；仅 NAVSIM，无 CARLA/B2D；
- 55.5 navhard 依赖外部 GTRS-Dense scorer；无参数/延迟/VRAM；
- 可借鉴方法：**未来 BEV latent 作为扩散规划器显式条件**、**stop-gradient adapter + LatentAlign 课程**、**PFG kinematic/Tweedie 双源 CFG 解决推理循环依赖**；不替代 AlignDrive/SparseDriveV2/HiP-AD。

**S5：无关系。**

- 无 work-zone/S5 评测、无 CARLA 控制/教师接口；不改变 LEAD/CaRL 教师路线。

---

## 6. CPU-only 校验

`test_drivefuture_contract.py` 已运行通过（读 snapshot/论文/仓库文件，CPU only，无 torch 模型/权重/GPU）：

```text
OK: DriveFuture paper/repo/license/contract check (CPU only).
  arXiv 2605.09701v1 CC BY 4.0 (NeurIPS 2026 poster listing; arXiv metadata no venue); repo no LICENSE, 3 blobs only
  Future-conditioned latent world model + Future Alignment Adapter/LatentAlign + PFG diffusion planner + GTRS-Dense scorer
  NAVSIM-v2 navhard 55.5 (with GTRS-Dense; no-scorer full 34.6) / navtest 89.9 corrected (86.4 EPDMS*) / v1 90.7; 8x5090
  Repo only README + PNG + 2-byte CRLF assets/submission.pkl placeholder; no code/weights/configs/LICENSE; method watchlist
```

事实文件：`repos/ad_models/drivefuture/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md,README.md,DriveFuture.png,assets/submission.pkl}`。

---

## 7. 证明了什么 / 没证明什么

### 证明

- arXiv 2605.09701v1（2026-05-10，24 页/7 图，CC BY 4.0）；NeurIPS 2026 Poster 页面列出（arXiv metadata 无 venue）；作者/单位/许可；
- repo `damonxzhou/DriveFuture` commit `c41dbafe`、2,205KB/0 stars/3 blobs、无 LICENSE；仅 README+PNG+2 字节 CRLF `submission.pkl`；README TBD/残缺；
- 方法：2 帧 + 双全景 6 相机 2048×512 + ego status；65×256 scene latent；K=16 future queries；Future Alignment Adapter stop-grad GT future BEV；LatentAlign sigmoid；DiT 5 层 100 proposals 8 poses@0.5s；PFG CFG/Tweedie/kinematic；GTRS-Dense scorer；8×5090 100–130 epochs batch16 accum5 lr1e-4 bf16；
- 结果：navhard 55.5（GTRS-Dense；无 scorer full 34.6）、navtest 89.9 corrected/86.4 EPDMS*、v1 90.7 PDMS；超参/消融；无参数/延迟/VRAM；
- 未跑 GPU/CARLA、无权重/代码。

### 没证明

- 因果推理/无未来泄漏（无代码）、输入预处理实际实现、checkpoint 格式/strict 加载、GTRS-Dense 调用、训练配方/数值复现、真实延迟/VRAM；
- 代码/权重许可与再分发条款；permission to use weights; 6V/fixed-rig/CARLA/B2D/work-zone 适配。

---

## 8. 参考

- <https://arxiv.org/abs/2605.09701>
- <https://github.com/damonxzhou/DriveFuture>（commit `c41dbafe`；空壳）
- <https://neurips.cc/virtual/2026/poster/149040>（NeurIPS 2026 poster 页面）
- `repos/ad_models/drivefuture/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md,...}`
- `experiments/ad_models/test_drivefuture_contract.py`
