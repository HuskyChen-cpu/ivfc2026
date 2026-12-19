# JEPAhead: From Inpainting to Causal Forecasting for Urban Driving（arXiv 2611.08657v2；Eldorado Research Institute/University of Campinas；Daniel G. P. Petrini/Davi Pincinato/Fabio Grassiotto/Pedro L. F. Prado/Alexandre F. S. Osorio/Raphael V. Ramos/Felipe Pamboukian；冻结 V-JEPA ViT-L/16 encoder 上微调 predictor：从 bidirectional latent inpainting 改为 action-free causal forecasting；32 frames/16 groups → 8 future groups/16 frames single pass；group causal attention/residual；CARLA Town12 PDM-Lite；591-candidate retrieval top-1 69.0% vs persistence 55.3%、top-5 84.8% vs 74.2%；cos 0.8478；HTML 3 编号表/2 编号图，paper CC BY 4.0；无公开 repo/code/data/weights；snapshot root 4 metadata files only；S7/S5 CARLA world-model/representation forecasting watchlist；未实测）

更新：2026-12-19  
来源：arXiv **2611.08657v2**（v1 提交 2026-11-05T20:06:13Z；v2 更新 2026-11-25T14:02:55Z；cs.CV 主类+cs.AI；comments **7 pages, 2 figures**；无 journal ref/DOI；HTML **2 编号图/3 编号表**（Fig. 1–2；Tables 1–3）；PDF 未下载、页数未本地核验；paper **CC BY 4.0**（HTML 页脚 License: CC BY 4.0））；7 作者 Daniel G. P. Petrini、Davi Pincinato、Fabio Grassiotto、Pedro L. F. Prado、Alexandre F. S. Osorio、Raphael V. Ramos、Felipe Pamboukian（Eldorado Research Institute, Campinas / University of Campinas (Unicamp)；邮箱打印于 HTML）；**无公开 repo/project page/code/data/weights**（HTML 无 GitHub/项目/数据链接；GitHub 精确标题/JEPAhead 搜索 total_count 0 on 2026-12-19）；**snapshot root 4 metadata files only**（`ABSTRACT.md`、`FACTS.json`、`SOURCE.md`、`repo_audit.json`；无 `code/`、`commits.txt`、`cpu_check_output.txt`）。

结论先行：JEPAhead 研究在 **冻结 V-JEPA ViT-L/16 encoder** 的 latent 空间中做 **action-free causal forecasting**（城市驾驶）：保留 V-JEPA 的 JEPA 预测形式，但把 bidirectional latent inpainting 改为严格未来的 causal forecasting（context x 是连续过去观测，target y 严格在后，z 仅位置查询）；输入 32 RGB frames 224×224，3D patch embedding kernel/stride (2,16,16) → 16 temporal groups ×196 spatial tokens=3136 tokens；预测器微调预训练 V-JEPA predictor（12 blocks、384-d、16 heads、**23.9M params**）预测 8 个 future token groups（对应 16 frames）一次前向；K=16 context groups（32 frames）+H=8 query groups（1568 mask-token queries，仅位置、无内容）拼接 4704 tokens，**group-level causal attention mask**（重写 block forward 以显式传播 mask，使用 memory-efficient attention），位置编码按 K+H=24 groups 重新生成，输出残差 `s_y = s_x[K-1] + Δ`；compact predictor 基线 **3.97M params（6.0× fewer）** 时空分解（256-d、depthwise 3×3 空间 conv、196 条时间序列 attention）。训练在冻结 encoder 缓存 token 上，loss = 1.0 L_cos + 0.5 L_sl1 + 0.5 L_delta + 0.2 L_deltadir + 0.1 L_accel；AdamW batch32/wd1e-4/clip1.0/fp16，3 epochs warmup+cosine 至 1e-6，early stopping patience10；peak lr 6e-4（adapted, 30 epochs）/1.5e-3（compact, 50 epochs，早停在 53%/35% peak lr）。数据：CARLA Town12 由 **PDM-Lite 规则 expert** 全程驾驶；路线级划分 seed42 70/10/20% → **1218/174/348 routes**；stride16 frames 采样 → **6368/931/1773 samples** train/val/test；global retrieval 每 3 个 test sample 取 1 → **591 samples/301 routes**，全部 591 futures 为候选池。结果（HTML v2，**未实测**）：**Table 1** original（adapted）cos **0.8478**、top25 .7113、top10 .6508、retr@1 **0.6904**、retr@5 **0.8479**、std ratio .984、Fréchet 5.95；compact .8421/.7021/.6414/.5882/.7728/.934/5.28；persistence .7814/.5309/.4249/.5529/.7418/1.018/2.52；EMA .6609/.3573/.2399/.3780/.5909/1.603/90.12；linear .4920/.2161/.1202/.2481/.4473/3.047/632.27；chance retr@1 .00169（adapted 相对 persistence 30.4% skill、top10 39.3%；top-1 retrieval 69.0% vs persistence 55.3%，top-5 84.8% vs 74.2%；within-route 2AFC 11,348 pairs ≥48 frames 间隔 91.9% vs persistence 87.4%，chance 50%）。**Table 2** retrieval by horizon h=1..8：original .914/.829/.739/.709/.638/.602/.579/.513；compact .848/.753/.645/.604/.548/.462/.443/.403；persistence .858/.714/.623/.563/.492/.415/.399/.359；ratio o/p 1.07/1.16/1.19/1.26/1.30/1.45/1.45/1.43。**Table 3** pixel/perceptual（GAN decoder 6.97M params；oracle=true future tokens 解码）：original L1 **0.0612**/top10% .1594/PSNR **21.01**/LPIPS .2926/LPIPS top10 .3784；compact .0621/.1656/20.89/.2916/.3802；persistence .0636/.1843/20.63/.2907/.3851；EMA .0801/.2116/18.92/.3386/.4245；linear .1297/.2303/15.26/.5157/.5519；oracle .0443/.0869/23.51/.2269/.2711（L1 相对 persistence −3.8% 全局/−13.5% dynamic，占 oracle dynamic L1 headroom 25.6%；LPIPS 全局略差/+1.7% dynamic；oracle 揭示 decoder reconstruction error）。摘要：固定 linear probe 在真实 encoder tokens 上对发生 semantic-class 变化的 patches 达 **0.16 mIoU vs persistence 0.13**；vehicle-conditioned retrieval 在最长 horizon 比 persistence 高 **15 percentage points**。局限/讨论：无 dedicated Limitations 节；支持冻结特征含预测结构，但 **下游驾驶任务效用未验证**；persistence 是强 baseline；增益集中在长 horizon/动态 token；语义证据仅固定 linear probe；pixel 改善有限且 LPIPS 提升小；decoder reconstruction error 由 oracle 揭示；仅 CARLA Town12 单仿真/PDM-Lite；无闭环规划/控制/安全评测；无公开 code/weights/data；外部 V-JEPA/PDM-Lite/CARLA 条款独立；**S7/S5 CARLA world-model/latent forecasting representation watchlist；非策略/教师；不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线；未实测**。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **JEPAhead: From Inpainting to Causal Forecasting for Urban Driving** |
| arXiv/状态 | **2611.08657v2**（v1 2026-11-05T20:06:13Z/v2 2026-11-25T14:02:55Z；cs.CV+cs.AI；comments 7 pages, 2 figures；无 journal ref/DOI；HTML 2 编号图/3 编号表；paper CC BY 4.0） |
| 作者/单位 | Daniel G. P. Petrini、Davi Pincinato、Fabio Grassiotto、Pedro L. F. Prado、Alexandre F. S. Osorio、Raphael V. Ramos、Felipe Pamboukian；Eldorado Research Institute/University of Campinas（Unicamp） |
| 项目/代码/许可 | 无公开 repo/project page/code/data/weights（GitHub JEPAhead 搜索 0）；paper **CC BY 4.0**；snapshot root 4 metadata files only |
| 方法/结果 | 冻结 V-JEPA ViT-L/16 encoder；微调 predictor 从 inpainting→action-free causal forecasting；23.9M params；CARLA Town12 PDM-Lite；retr@1 69.0% vs persistence 55.3%；cos .8478；L1 .0612；**未实测** |

---

## 2. 方法/结果（论文 HTML v2，未实测）

- **Method**：冻结 V-JEPA ViT-L/16（24 blocks/1024-d/16 heads），32 frame context (16 groups) -> 8 future groups (16 frames) one pass；group-level causal attention（显式 mask/reimplemented）、K+H=24 group 位置编码重生成、residual 预测、compact 3.97M 时空分解基线；GAN decoder 6.97M（PatchGAN 2.76M train-only）；损失/AdamW/early stop 见 FACTS。
- **Results**：Table 1 adapted cos .8478/retr@1 .6904/retr@5 .8479 vs compact .8421/.5882/.7728 vs persistence .7814/.5529/.7418；30.4% skill/top10 39.3%；2AFC 91.9% vs 87.4%；Table 2 horizon ratio 1.07→1.43；Table 3 L1 .0612 vs persistence .0636/oracle .0443、LPIPS .2926 vs .2907；abstract linear probe .16 vs .13 mIoU、vehicle-conditioned +15pp。
- **局限**：无 dedicated Limitations；下游驾驶未验证；persistence 强；单 CARLA Town12/PDM-Lite；pixel 增益小；无代码/权重/数据；**未实测**。

---

## 3. 代码/许可/审计/边界

1. **代码可用性**：**无公开 repo/code/data/weights**（GitHub JEPAhead 搜索 total_count 0）；paper-only snapshot root **4 metadata files only**（无 `code/`、`commits.txt`、`cpu_check_output.txt`）。
2. **CPU-only 审计（2026-12-19）**：HTML 元数据/2 编号图/3 编号表解析；无可执行代码；无 GPU/CUDA/CARLA/数据/权重；无 caches；`test_jepahead_causal_forecasting_contract.py` 通过。
3. **许可**：paper **CC BY 4.0**；无 repo/LICENSE；外部 V-JEPA/PDM-Lite/CARLA/decoder 条款独立。
4. **边界**：CARLA Town12 离线 latent forecasting/representation 分析；非 AD policy/planner、无 fixed-rig6V/S5/LEAD；不改 S7/S5 路线。

---

## 4. 对 S7/S5 的判断

**S7/S5：CARLA world-model/latent forecasting representation watchlist；不是策略/教师。**
- 可借鉴：frozen encoder + causal latent predictor；group-level causal attention/residual；horizon/dynamic-token/persistence baseline 指标；2AFC/linear-probe 语义分析；compact 6× 参数基线。
- 不可直接用于 S7/S5：CARLA Town12 离线 action-free 预测；无闭环/规划/控制/安全测试；无公开 code/数据/权重；外部 V-JEPA/PDM-Lite；**未实测**。
- **does not change AlignDrive→SparseDriveV2→HiP-AD order, SafeDriveVLA fallback, or S5 LEAD/CaRL teacher route.**

---

## 5. 校验

`experiments/ad_models/test_jepahead_causal_forecasting_contract.py` 已运行通过（CPU-only；无 GPU/权重/数据/CARLA）：
- snapshot **root 4 metadata files only**（`ABSTRACT.md`、`FACTS.json`、`SOURCE.md`、`repo_audit.json`；无 `code/`、`commits.txt`、`cpu_check_output.txt`）。
- 关键事实、Tables 1–3 数字、无公开 repo/code、paper CC BY 4.0、未实测、路线断言通过。
