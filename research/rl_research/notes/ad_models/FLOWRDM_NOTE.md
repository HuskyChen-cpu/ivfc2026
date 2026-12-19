# FlowRDM：流模型后训练作为表示分布匹配（EPFL/NVIDIA/KE:SAI/Stanford；黑盒奖励分组→固定特征空间 MMD 匹配→速度回归，无需奖励梯度；闭环驾驶 VLA 199M flow 专家 post-training km/AF 1.89→2.75 +45.5%、441 AlpaSim 场景；paper arXiv nonexclusive-distrib 1.0；GitHub vita-epfl/FlowRDM Apache-2.0 commit e3b5f20... curated snapshot 99 文件/690,821B；S7/S5 post-training/reward optimization watchlist）

更新：2026-12-17  
来源：arXiv **2612.16508v1**（2026-12-10；cs.CV 主类+cs.LG/cs.RO；comments **23 pages, 8 figures, 11 tables**；project page；no journal ref；HTML **11 编号表/7 图题**；PDF 未下载、页数未本地核验；paper **arXiv nonexclusive-distrib 1.0**）；作者 Lan Feng、Peter Karkus、Maximilian Igl、Yuxiao Chen、Daniel Dauner、Alexander Naumann、Jef Packer、Wenhao Ding、Xiangyu Chen、Alexandre Alahi、Boris Ivanovic、Marco Pavone（EPFL/NVIDIA/KE:SAI/Stanford University；12 作者）；项目页 `https://alan-lanfeng.github.io/FlowRDM-website/`；代码 GitHub **`vita-epfl/FlowRDM`** main 最新 commit **`e3b5f20bef570bd142594725505ea40cab39e4c3`**（2026-12-11T16:29:24Z "README: without the Python and PyTorch badges"；created 2026-12-10T11:19:33Z；pushed 2026-12-11T16:29:26Z；API size 36,519KB；2 stars/0 forks；**Apache-2.0** LICENSE 11,357B；tree **782 entries/722 blobs/41,504,807B raw**）；curated snapshot 6 根文件+`code/` **99 selected project/core files/690,821B**（62 Python/8,495 行；12 MD、9 YAML、7 SH、3 TXT、2 JSON、1 TOML、3 no-ext=LICENSE+.gitignore+robot/NOTICE）；排除 623 blobs/40,813,986B = `visual/` 614 文件/35,111,748B（图像生成 configs/src/tests/vendored third_party，含 decord wheel 13,580,705B+hpsv2 wheel 9,017,341B、PNG/JPG、第三方便利 license）+ `assets/` 9 文件/5,702,238B（6 PNG/2 JPG + `assets/paper/FlowRDM_arxiv.pdf` 3,337,728B）；HF 权重 `epfl-vita/flowrdm-weights`（四份 1.03GB shard）与公开底座 `nvidia/Alpamayo2-Edge` revision `b92b6aa...` 链接未下载/未验证；论文 2B Alpamayo-like base policy 数据/代码专有未公开；未跑 GPU/torch/权重/数据/rollout（**未实测**）。

结论先行：流模型常用不可微奖励后训练，现有方法或独立按样本重加权、或沿单均值方向移动一组样本，忽略样本间关系。**FlowRDM** 把流模型后训练统一为**表示分布匹配（Representation Distribution Matching, RDM）**：每轮对共享 prompt/条件/访问状态的 **K 个样本组成一组**，① 奖励对组样本重加权得到目标分布；② 在固定表示 `f=φ(x)` 中计算 **MMD witness 梯度方向 d**（Gaussian/linear kernel，逐样本/逐组）；③ 拉回 `g=J_φ^T d`；④ 回归拟合 flow 速度到 `v_old − η g`（步长 η），**无需奖励梯度或采样似然**。不同任务选用不同组/差异度/表示：text-to-image 用生成器特征+Gaussian MMD；video/world model 用 latents+生成器特征；**closed-loop driving** 用沿路线的 Frenet 坐标（8 个时域点）线性核、每组为同一状态执行的 K 个计划；robot control 用 action chunk（linear/degree-2 MMD）。驾驶实验：**Alpamayo-like 2B VLA policy**（专有数据训练；训练代码/数据未公开）+ 冻结视觉语言 backbone + **199M flow-matching trajectory expert**（28 层、宽度 512，输出 64 步加速度/曲率 @10Hz）；**920 个训练场景中的 1,788 个 pre-failure 状态**（与 **441 个 held-out AlpaSim 场景**不相交），**25,662 个评分计划**（8,289 通过/17,373 失败）；奖励=无失败且保留≥95%记录进度为 1，否则 0（碰撞/驶离道路/驶离走廊/停滞）；组选择要求同组同时含通过与失败；一轮过评分计划=**101 updates × 256 plans**，AdamW lr4e-4、warmup/cosine、trust region1e-5；8 GPU 约 40 分钟；2 个训练种子（44/45）。**公开 Alpamayo2-Edge 适配**（项目页/driving README 补充、非论文正文）：冻结 VLM backbone，仅后训练 199M flow expert；官方 AlpaSim suite **875 场景×3 rollouts**；权重 `epfl-vita/flowrdm-weights`、公开底座 revision `b92b6aa...`。结果（论文 HTML/项目页/README，未实测）：**Table 4 闭环驾驶 441 held-out AlpaSim 场景**（score / km per at-fault event / off-road / at-fault collision / rear-end）：base 2B 0.840/1.89/30/15/23；Flow-GRPO 0.832/1.80/36/11/19；FPO++ 0.836/1.98/34/9/29；DiffusionNFT 0.832/1.75/34/14/27；Alpamayo 1.5 10B 0.794/1.59/28/24/32；**FlowRDM（Frenet，linear kernel）0.879/2.75/25/7/25**（km/AF **+45.5%**，collision 15→7）；变体 Gaussian kernel 0.845/2.21/29/10/25、rewards-as-witness 0.850/2.12/26/14/34、Cartesian 0.854/2.35/27/10/23、passing-only 0.857/2.27/28/10/21。**Table 10 组形成**：pre-failure 0.879/2.75/25/7/25；recorded trajectories 0.839/2.00/30/12/43；rollouts without failure 0.841/1.91/33/12/32；recorded trajectory target 0.577/0.53/69/44/70。**公开 Alpamayo2-Edge 补充**：官方 suite base 0.9216/12.33±2.41/41 incidents；FlowRDM post-trained seeds43–45 0.9474/16.87±1.69/30、46–48 0.9527/17.60±1.97/29；held-out 0.9280/10.77±1.07/46、0.9344/17.55±3.46/29（项目页主打 held-out 12.33→17.55）；validation 441 场景 base 0.8912–0.8942/6.50–8.21 vs FlowRDM 0.9132–0.9176/7.07–7.63。**其他任务**：FLUX.1-dev 四奖励 total 2.803→3.198（+14.1%，Table 2）vs DiffusionNFT 2.995/DiffusionART 3.106；SD3.5-Medium 2.014→3.215（+59.7%，500 updates/128 GPU-h）；Wan2.2 盲 VLM 评审偏好 FlowRDM **78%**（73–83）of 256 pairs；Cosmos3 Physics-IQ Verified 67.8（Super）/63.7（Nano）；manipulation Square 0.637±0.008 vs re-run FPO++ 0.550±0.002；humanoid 197M steps 在全部 7 动作超 FPO++/Gaussian PPO 295M。审计/边界：`test_flowrdm_contract.py` 通过；CPU-only：62 Python AST 通过（3 个 invalid-escape SyntaxWarning）、9 YAML `safe_load`、2 JSON、`pyproject.toml` tomllib、7 SH `bash -n`；静态核对 README/driving README protocol（441/1,788/25,662/101 等）/recipes/tests/VERIFICATION/robot+video docs/licenses；`flowrdm` import 失败（缺 torch），未跑 pytest/toy_2d；无 `__pycache__`/`.pyc`；无 GPU/CUDA/权重/数据/rollout。局限：论文 2B Alpamayo-like base policy 训练数据/代码专有未公开（driving 目录是方法接口+toy+recipes+公开 Alpamayo2-Edge 适配）；441 场景/1,788 状态/2 seeds/AlpaSim（非 CARLA0.9.16/B2D0.0.4）；仅后训练 199M flow expert（backbone 冻结）；论文 arXiv nonexclusive-distrib 1.0 与 repo Apache-2.0+nested 第三方许可不同；visual/video/robot 需大模型/GPU 且许可混合，visual/ 已排除（35.1MB）；HF 权重未下载/验证；公开 Alpamayo2-Edge 表格非论文正文且协议不同；无 fixed-rig 6V/LiDAR/radar/S5 runtime/LEAD。**S7/S5：post-training/reward optimization 方法 watchlist**（黑盒奖励分组匹配、failure-state 组选择、flow 速度回归、VLA 后训练适配对 S7/S5 策略后训练/奖励优化/失败状态数据筛选有参考价值；不是可部署 6V 模型或 S5 教师；不改 AlignDrive→SparseDriveV2→HiP-AD 顺序、SafeDriveVLA 单前视 fallback、S5 LEAD/CaRL 教师路线）。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **Flow Model Post-Training as Representation Distribution Matching** |
| arXiv/状态 | **2612.16508v1**（2026-12-10；cs.CV/cs.LG/cs.RO；comments 23 页/8 图/11 表；project page；no journal ref；HTML 11 编号表/7 图题；PDF 未下载；paper arXiv nonexclusive-distrib 1.0） |
| 作者/单位 | Lan Feng、Peter Karkus、Maximilian Igl、Yuxiao Chen、Daniel Dauner、Alexander Naumann、Jef Packer、Wenhao Ding、Xiangyu Chen、Alexandre Alahi、Boris Ivanovic、Marco Pavone（EPFL/NVIDIA/KE:SAI/Stanford） |
| 代码/许可 | GitHub `vita-epfl/FlowRDM` main commit `e3b5f20bef570bd142594725505ea40cab39e4c3`（2026-12-11T16:29:24Z；API size 36,519KB；Apache-2.0；nested robot/NOTICE+licenses；tree 782 entries/722 blobs/41,504,807B raw；curated snapshot 6 根文件+code/ 99 文件/690,821B（62 Python/8,495 行）；排除 visual/ 614 文件/35,111,748B+assets/ 9 文件/5,702,238B；HF 权重未下载） |
| 方法/评测 | FlowRDM 黑盒奖励分组→固定特征 MMD witness→速度回归；驾驶 Alpamayo-like 2B VLA + 199M flow expert，441 AlpaSim 场景/1,788 pre-failure 状态/25,662 计划/101 updates；score 0.879、km/AF 2.75 |

---

## 2. 方法/结果（论文 HTML/项目页/README，未实测）

- **方法/评测**：见上（group/target/MMD/pull-back/velocity regression；任务实例；驾驶协议；公开 Alpamayo2-Edge 补充）。

| 结果（未实测） | 数值/内容 | 说明 |
|---|---|---|
| Table 4 驾驶 | FlowRDM **0.879/2.75/25/7/25**（score/kmAF/off-road/collision/rear-end）；base 0.840/1.89/30/15/23；Flow-GRPO 0.832/1.80；FPO++ 0.836/1.98；DiffusionNFT 0.832/1.75；Alpamayo1.5 10B 0.794/1.59 | +45.5% km/AF；collision 15→7 |
| 变体/分组 | Gaussian .845/2.21；witness .850/2.12；Cartesian .854/2.35；passing-only .857/2.27；组形成 recorded .839/2.00、no-failure .841/1.91、recorded-target .577/.53 | Table 4/10 |
| 公开 Alpamayo2-Edge | base .9216/12.33±2.41/41；FlowRDM .9474/16.87±1.69/30、.9527/17.60±1.97/29；held-out .9344/17.55±3.46/29 | 补充、非论文 |
| 其他/局限 | FLUX 2.803→3.198（+14.1%）、SD3.5 2.014→3.215（+59.7%）、Wan2.2 78%、Cosmos3 67.8/63.7、Square .637、humanoid 197M steps；2B base 专有/AlpaSim/2 seeds/no LICENSE 差异/visual 排除 | 未实测 |

---

## 3. 代码级审计/许可/边界

1. **可用性/许可**：GitHub `vita-epfl/FlowRDM` main commit `e3b5f20bef570bd142594725505ea40cab39e4c3`（2026-12-11T16:29:24Z；created 2026-12-10T11:19:33Z；API size 36,519KB；2 stars/0 forks；**Apache-2.0** LICENSE 11,357B；tree 782 entries/722 blobs/41,504,807B raw）；curated snapshot 6 根文件+code/ 99 文件/690,821B（62 Python/8,495 行；12 MD、9 YAML、7 SH、3 TXT、2 JSON、1 TOML、3 no-ext=LICENSE+.gitignore+robot/NOTICE）；排除 623 blobs/40,813,986B = `visual/` 614 文件/35,111,748B（314 Python/174 YAML/48 MD/13 PNG/14 TXT/11 SH/5 .whl，含 decord-0.6.0-1...whl 13,580,705B+hpsv2-1.2.0-2...whl 9,017,341B）+ `assets/` 9 文件/5,702,238B（images+FlowRDM_arxiv.pdf 3,337,728B）；robot/NOTICE + robot/licenses IsaacLab BSD-3-Clause/whole_body_tracking MIT；HF `epfl-vita/flowrdm-weights`（四份 1.03GB shard）与 `nvidia/Alpamayo2-Edge` revision `b92b6aa326bd3e2235db28f248ad5a30b5890e64` 未下载/验证；论文 2B Alpamayo-like base policy/数据/代码专有未公开；paper arXiv nonexclusive-distrib 1.0 vs repo Apache-2.0；无 GPU/CUDA/模型/数据/rollout 运行。
2. **代码级检查**：62 Python AST 通过（3 个 invalid-escape SyntaxWarning）；9 YAML `safe_load`；2 JSON；`pyproject.toml` tomllib（name flowrdm，dependencies torch>=2.1，dev pytest>=7，Python>=3.10）；7 SH `bash -n`；静态核对 README（`pytest tests driving/tests robot/tests`）、driving README（441 场景/1,788 pre-failure/25,662 plans/101 updates/recipes/公共 Alpamayo2-Edge 表）、`driving/recipes/flowrdm.yaml`（method flowrdm、updates 101、rows_per_update 256、lr4e-4、step_size1.0）、toy/policy/losses/frenet、`robot/NOTICE`/licenses、video docs；`flowrdm` import 失败（`ModuleNotFoundError: torch`），未跑 pytest/toy_2d；curated snapshot 无 `__pycache__`/`.pyc`；无 GPU/权重/数据/rollout。
3. **边界**：FlowRDM 是 flow/diffusion 模型的后训练/奖励优化方法（RDM），不是驾驶策略或 CARLA/B2D 环境；驾驶评估用 AlpaSim（非 CARLA0.9.16/B2D0.0.4），仅后训练 199M flow expert（VLM backbone 冻结），2B 底座/数据/训练代码未公开；无 fixed-rig 6V/LiDAR/radar、无 S5 runtime/LEAD。

---

## 4. 对 S7/S5 的判断

**S7/S5：post-training / reward optimization 方法 watchlist，不是部署候选/教师。**
- 可借鉴：① **黑盒奖励→组目标分布→固定特征空间 MMD 匹配→拉回速度回归** 的通用后训练公式（无需奖励梯度/采样似然），可用于 S7/S5 对 flow/diffusion 轨迹头或策略的后训练与失败状态数据筛选；② 驾驶场景把 **pre-failure 状态**分组（同状态执行 K 个计划，保留同时含通过与失败的组），用 Frenet 轨迹特征/线性核和 reward 1/0 做后训练，对 S7/S5 失败采集/闭环后训练有直接方法参考；③ 公开 `epfl-vita/flowrdm-weights` + Alpamayo2-Edge 199M flow expert 适配展示 2B VLA 仅后训练轨迹头的流程（8 GPU~40min，公开后训练约 14–22min），可作为 S7/S5 VLA 后训练成本/流程参照；④ 任务通用性（image/video/world model/robot）与完整 unit/recipe/toy 接口便于隔离复现。
- 不可直接用于 S7/S5：论文 2B Alpamayo-like 底座及其训练数据/代码专有未公开；驾驶评估为 AlpaSim 441 场景/1,788 pre-failure 状态/2 seeds（非 CARLA0.9.16/B2D0.0.4），仅 199M flow expert 后训练且 VLM backbone 冻结；repo 排除 visual/（35.1MB）且第三方便利许可混合；HF 权重未下载/验证；paper nonexclusive 许可；无 fixed-rig 6V/LiDAR/radar/fixed-rig/B2D/S5 runtime/ConstructionObstacle/InvadingTurn/active_scenarios/LEAD；不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线。

---

## 5. CPU-only 校验

`experiments/ad_models/test_flowrdm_contract.py` 已运行通过（CPU-only 读 snapshot/论文 HTML/GitHub curated 代码元数据与静态检查，无 GPU/权重/数据/模型）：

```text
OK: FlowRDM paper/HTML/curated GitHub code contract check (CPU only).
  arXiv 2612.16508v1 (2026-12-10, cs.CV/cs.LG/cs.RO, comments 23 pages/8 figures/11 tables, project page, no journal ref, HTML 11 numbered tables/7 figure captions, PDF not downloaded, paper arXiv nonexclusive-distrib 1.0; 12 authors EPFL/NVIDIA/KE:SAI/Stanford)
  repo vita-epfl/FlowRDM main commit e3b5f20bef570bd142594725505ea40cab39e4c3 (2026-12-11T16:29:24Z; created 2026-12-10; API size 36,519KB; Apache-2.0; tree 782 entries/722 blobs/41,504,807B raw; curated snapshot 6 root files + code/ 99 files/690,821B (62 Python/8,495 lines; 12 MD/9 YAML/7 SH/3 TXT/2 JSON/1 TOML/3 no-ext=LICENSE+.gitignore+robot/NOTICE) excluding 623 blobs/40,813,986B = visual/ 614 files/35,111,748B incl decord/hpsv2 wheels 13,580,705B/9,017,341B + assets/ 9 files/5,702,238B incl FlowRDM_arxiv.pdf 3,337,728B; HF epfl-vita/flowrdm-weights and nvidia/Alpamayo2-Edge not downloaded/verified; base 2B policy proprietary)
  method: flow-model post-training as representation distribution matching: group K samples per prompt/condition/state -> reward-weighted target -> fixed features phi(x) -> MMD witness gradient d -> pull back J_phi^T d -> regress velocity v_old-eta*g; driving Frenet 8 horizons linear kernel per pre-failure state; Alpamayo-like 2B VLA frozen VLM + 199M flow expert (28 layers width512, 64 accel/curvature steps@10Hz); 1,788 pre-failure states/920 train scenarios disjoint from 441 held-out AlpaSim scenarios; 25,662 scored plans; 101 updates of 256 plans; two seeds; ~40min 8 GPUs
  results (paper/project/README, 未实测): Table4 driving score/kmAF: base 2B .840/1.89, Flow-GRPO .832/1.80, FPO++ .836/1.98, DiffusionNFT .832/1.75, Alpamayo1.5 10B .794/1.59, FlowRDM .879/2.75 (+45.5%, collisions 15->7); variants Gaussian .845/2.21, rewards-as-witness .850/2.12, Cartesian .854/2.35, passing-only .857/2.27; Table10 pre-failure .879/2.75, recorded .839/2.00, no-failure .841/1.91, recorded-target .577/.53; public Alpamayo2-Edge suite 875 scenarios base .9216/12.33+-2.41/41 vs FlowRDM .9474/16.87+-1.69/30 and .9527/17.60+-1.97/29, held-out .9344/17.55+-3.46/29; FLUX 2.803->3.198 (+14.1%), SD3.5 2.014->3.215 (+59.7%), Wan2.2 judge 78%, Cosmos3 Physics-IQ 67.8/63.7, manipulation Square .637, humanoid 197M steps
  CPU checks: 62 Python AST pass (3 invalid-escape SyntaxWarnings), 9 YAML safe_load, 2 JSON, pyproject tomllib, 7 SH bash -n; static README/driving protocol/recipes/tests/VERIFICATION/robot+video docs/licenses; torch missing so flowrdm import fails/pytest/toy_2d not run; no GPU/CUDA/weights/data/rollouts; no __pycache__/.pyc
  caveats: 2B base policy/data/code proprietary/not public; AlpaSim 441 scenarios/2 seeds not CARLA0.9.16/B2D0.0.4; 199M expert only post-trained; paper nonexclusive license vs repo Apache-2.0 + nested licenses; visual/ excluded (35.1MB); HF weights not downloaded; no fixed-rig 6V/LiDAR/radar/S5 runtime/LEAD; S7/S5 post-training/reward optimization watchlist; not deployable policy/teacher; does not change AlignDrive->SparseDriveV2->HiP-AD order, SafeDriveVLA fallback, or S5 LEAD/CaRL teacher route; 未实测
```

事实文件：`repos/ad_models/flowrdm/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md,commits.txt,cpu_check_output.txt}` + `code/`（99 文件/690,821B；`cpu_check_output.txt` 与测试 stdout 一致）。

---

## 6. 证明了什么 / 没证明什么

### 证明

- arXiv 2612.16508v1、cs.CV/cs.LG/cs.RO、2026-12-10、comments 23页/8图/11表、HTML 11编号表/7图题、PDF 未下载、paper arXiv nonexclusive-distrib 1.0、12 作者 EPFL/NVIDIA/KE:SAI/Stanford；
- GitHub `vita-epfl/FlowRDM` main commit `e3b5f20...`、Apache-2.0、tree 782 entries/722 blobs/41,504,807B、curated snapshot 99 文件/690,821B（62 Python/8,495 行）、排除 623 blobs/40,813,986B（visual/ 614 文件/35,111,748B + assets/ 9 文件/5,702,238B）；HF 权重/底座未下载；
- 方法/Table 4/10/公开 Alpamayo2-Edge/其他任务/局限；62 Python AST/9 YAML/2 JSON/7 SH/tomllib 与静态检查通过；torch 缺失未运行模型；未实测。

### 没证明

- HF 权重/底座、2B base policy 数据/代码、flowrdm/toy/AlpaSim 运行、Tables 1–11/驾驶结果复现、visual/ 代码、CARLA0.9.16/B2D0.0.4/S7/S5/LEAD 迁移。**未实测**。
