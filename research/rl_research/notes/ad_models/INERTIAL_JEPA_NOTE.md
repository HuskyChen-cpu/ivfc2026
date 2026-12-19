# Inertial-JEPA / Inertial-JEPA: Efficient Object-Centric World Modeling Based on Inertial Residuals（arXiv 2612.26477v1；AAAI 2027；Peking University College of Urban and Environmental Sciences/RIMBOT；physics-informed object-centric JEPA：inertial prior OLS continuation residual + attention residual mixer + stochastic residual-token concatenation + interaction-aware sampling；CLEVRER 2% 样本 90.14%/0.11 GPU-h；Push-T 89.33%（150-traj 论文）/46/50=92.00%（release manifest）；MOVi-C 17-step rollout 0.08998/0.11346；14 页，11 编号表/5 图，paper arXiv nonexclusive-distrib 1.0；官方 repo TianchiXu1/injepa MIT LICENSE 1,113B + LICENSE_SCOPE commit 863721dd，snapshot root 6 + code/ 102 files/1,031,436B；pure CPU 22 tests + reproduce tables/figures 通过；S7/S5 object-centric latent world-model watchlist；未实测）

更新：2026-12-19  
来源：arXiv **2612.26477v1**（提交 2026-12-16T12:31:11Z；cs.CV；comments **Accepted at the 41st AAAI Conference on Artificial Intelligence (AAAI 2027). Author-accepted manuscript with technical supplement. 14 pages**；无 journal ref；HTML **11 编号表/5 图**（Tables 1–4、A1–A7；Figures 1–3、A1–A2；27 `<table>`/16 `<figure>` 含公式块）；PDF 未下载、页数未本地核验；paper **arXiv nonexclusive-distrib 1.0**（abs；HTML 页脚 arXiv.org perpetual non-exclusive license））；4 作者 Tianchi Xu、Yuanxin Zhong*、Wenbo Zhao、Zhecheng Wang*（College of Urban and Environmental Sciences, Peking University；RIMBOT；* 通讯；打印邮箱 tianchixu@stu.pku.edu.cn、jacob@rimbot.com、zhaowenbo26@stu.pku.edu.cn、zhecheng@pku.edu.cn）；官方 repo **`https://github.com/TianchiXu1/injepa`**（MIT LICENSE 1,113B，Copyright (c) 2026 Tianchi Xu, Yuanxin Zhong, Wenbo Zhao, and Zhecheng Wang；`LICENSE_SCOPE.md` 排除 `src/slot_predictor.py` adapted shared backbone；`src/third_party/videosaur/LICENSE` MIT 1,098B；main commit **`863721dd836d582dc161bc97ca629ed6cee34648`**，2026-12-14T07:31:49Z "Release Inertial-JEPA implementation and reproducibility assets"；created 2026-12-14T07:32:09Z；pushed 2026-12-14T07:32:16Z；API 338KB；1 commit/0 stars/0 forks/0 open issues）；tree **136 entries/102 blobs/1,031,436B**（72 Python/16,205 lines、9 JSON、7 MD、2 JSONL/100 records、2 CSV、2 LICENSE、2 TXT、1 YAML、1 YML、1 CFF、1 PNG、1 INI、.gitignore）；**curated snapshot root 6 + `code/` 102 files/1,031,436B**（无排除；无权重/数据/slot archives；`.git` metadata 未纳入；外部数据/权重未下载；**未实测**）。

结论先行：**Inertial-JEPA (In-JEPA)** 是 physics-informed、interaction-aware 的 object-centric JEPA world model：冻结 object-centric encoder（VideoSAUR 或 SAVi）输出 slots `z_t∈R^{N×d}`（d=128；CLEVRER N=7、Push-T N=4、MOVi-C N=11）；对每个对象用历史 H−1 帧做 **OLS 线性外推** `z̃_{H−1}^i=b^i+(H−1)v^i`，定义 **inertial residual** `r^i=z_{H−1}^i−z̃_{H−1}^i`；robust normalize `r̄=(r−μ_med)/(σ_mad+ε)`；**attention residual mixer**（learned 49,152 参数）跨对象关联 residual：`a^i=softmax(W_Q u^i(W_K u^{1:N})^T/√d)W_V u^{1:N}+p_{H−1}`；**stochastic residual-token concatenation** 把随机子集（CLEVRER/MOVi-C `k~U{0..4}`；Push-T 全部 4 个 visual residual）附加到 observed history，再用单一 future-state 目标 `L_future=1/(TNd) Σ_{τ=H}^{H+T−1}||ẑ_τ−sg(z_τ)||_F²` 训练 predictor；**interaction-aware data sampling** 选 motion-change 窗口。主设置：CLEVRER H/T=6/10、Push-T 3/1、MOVi-C 7/1；CLEVRER 30 epochs、interaction-aware 19,058 samples/2,220 updates、seed 42。结果（论文 HTML v1 + 仓库 released result records/reproduce，**未实测**）：**CLEVRER** VideoSAUR In-JEPA **event 2%** **0.11 GPU-h、overall 90.14%**（descriptive 93.13、explanatory per option 97.37/per question 92.72、predictive per option 93.44/per question 87.60、counterfactual per option 89.54/per question 71.12），vs C-JEPA event 2% **0.08 GPU-h/85.83%**、In-JEPA random 2% 0.12 GPU-h/87.95%、In-JEPA full data 5.54 GPU-h/89.77%、C-JEPA full 3.21 GPU-h/88.10%、SlotFormer 7.11 GPU-h/88.35%、OCVP-Seq 6.59 GPU-h/88.67%；SAVi encoder In-JEPA event 2% **83.96%/0.14 GPU-h** vs C-JEPA 83.47%/0.08。**Push-T** Table 3（150 trajectories）：**In-JEPA（6 tokens/128 dim/|M|=0）89.33%** vs C-JEPA 87.33/85.33（|M|=1/2）、OC-JEPA 74.00、OC-DINO-WM 58.00、DINO-WM-Reg. 90.00、LeWM 41.33、JEPA-WM 43.33；**release manifest 50 trajectories 46/50=92.00%**（seed 42/eval seed 1；与论文 150-traj 协议不同）。**MOVi-C** 17-step prediction（125 held-out videos，7 observed frames）：仓库 records all-step mean per-frame Hungarian MSE **0.08998**、step-17 **0.11346**；论文 Table A7 foreground latent error 28.99±0.22 vs OCVP-Seq 29.28±0.06、decoded FG-mIoU 16.81±0.63 vs 15.58±0.11。Predictor runtime：In-JEPA Push-T 4 slots 6.88 ms/train、0.75 ms/infer vs DINO-WM 13.62/3.16；CLEVRER 7 slots 5.21/0.74 vs 346.21/120.12；MOVi-C 11 slots 5.95/0.73 vs 46.59/15.54。**CPU-only 审计（2026-12-19）**：72/72 Python AST OK（16,205 lines）；9/9 JSON、2/2 JSONL（100 records）、2/2 CSV（CLEVRER 5,000 行；MOVi-C 2,125 行=125×17）、2 YAML+CITATION.cff parsed；pure CPU pytest **22 passed in 0.27s**（test_paper_tables/test_result_records/test_select_training_windows/test_planning_history）；`scripts/reproduce_tables.py` 写出 paper_tables.md/json（CLEVRER 90.14、Push-T 46/50 92.00、MOVi-C 0.08998/0.11346）；`scripts/reproduce_figures.py` 写出 movic_rollout.pdf 19,672B+json 1,865B；full pytest 3 个 torch-import 模块因本地缺 torch 收集失败（test_inertial_residual_tokens、test_pusht_training_adapters、test_movic_training）；未跑 GPU/RTX/CUDA/CLEVRER/MOVi-C/Push-T 训练推理；无数据/权重/VideoSAUR/DINOv2 下载。局限：仅模拟 object-centric 视频推理/预测 + 2D Push-T 操作规划，无真实/AD/CARLA/道路/6V/LiDAR/radar/S5/LEAD；冻结 slot encoder 假设；数据/权重/slot archive 未随 repo（DATA.md 外链未下载）；root MIT 排除 adapted shared backbone（`src/slot_predictor.py` 上游无 license）；release 每 benchmark 单训练 seed；Push-T release 50-traj 92.00% vs 论文 150-traj 89.33%；本地缺 torch 3 个测试模块未跑；**未实测**。**S7/S5 object-centric latent world-model/dynamics/交互采样与 CPU reproducibility watchlist；非策略/教师；不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线**。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **Inertial-JEPA: Efficient Object-Centric World Modeling Based on Inertial Residuals** |
| arXiv/状态 | **2612.26477v1**（2026-12-16T12:31:11Z；cs.CV；comments AAAI 2027 accepted author-accepted manuscript + technical supplement，14 页；无 journal ref；HTML 11 编号表/5 图；paper arXiv nonexclusive-distrib 1.0） |
| 作者/单位 | Tianchi Xu、Yuanxin Zhong*、Wenbo Zhao、Zhecheng Wang*；Peking University College of Urban and Environmental Sciences / RIMBOT；打印邮箱 |
| 项目/代码/许可 | 官方 repo **TianchiXu1/injepa** **MIT** LICENSE 1,113B + LICENSE_SCOPE，commit `863721dd836d582dc161bc97ca629ed6cee34648`（1 commit/0 stars/0 forks）；snapshot root 6 + code/ 102 files/1,031,436B；无权重/数据集 |
| 方法/评测 | inertial residual + attention mixer + stochastic residual tokens + interaction-aware sampling；CLEVRER 2% **90.14%**、Push-T **89.33%**（150-traj）/46/50 92.00%（release）、MOVi-C 0.08998/0.11346；**未实测** |

---

## 2. 方法/结果（论文 HTML v1 + release records，**未实测**）

- **Method**：frozen slot encoder→OLS inertial extrapolation residual r→attention residual mixer（49,152 参数）→stochastic residual-token concatenation→future-state-only predictor loss→interaction-aware sampling。
- **Results**：CLEVRER event 2% 90.14%/0.11 GPU-h vs C-JEPA 85.83%/0.08；Push-T paper 89.33%（150-traj）/release 46/50=92.00%；MOVi-C 17-step MSE 0.08998/0.11346，FG-mIoU 16.81 vs OCVP 15.58；runtime 0.73–0.75 ms vs DINO-WM 3.16–120.12 ms。
- **局限**：仅 CLEVRER/MOVi-C 仿真 + 2D Push-T；数据/权重/slot archive 不随 repo；MIT scope 排除 adapted backbone；release 单 seed；Push-T 协议差异；本地缺 torch；**未实测**。

---

## 3. 代码/许可/审计/边界

1. **代码可用性**：官方 repo **TianchiXu1/injepa** verified（MIT LICENSE 1,113B + LICENSE_SCOPE.md；third_party/videosaur MIT 1,098B；main commit 863721dd836d582dc161bc97ca629ed6cee34648；1 commit；tree 136 entries/102 blobs/1,031,436B；curated snapshot root 6 + code/ **102 files/1,031,436B** = 72 Python/16,205 lines、9 JSON、7 MD、2 JSONL/100 records、2 CSV、2 LICENSE、2 TXT、1 YAML、1 YML、1 CFF、1 PNG、1 INI；无排除；无权重/数据集）。
2. **CPU-only 审计（2026-12-19）**：72/72 Python AST OK；9/9 JSON、2/2 JSONL、2/2 CSV、YAML/CFF、pytest.ini parsed；pure CPU pytest **22 passed in 0.27s**；`scripts/reproduce_tables.py`/`reproduce_figures.py` 成功输出 paper tables 与 MOVi-C 图/JSON；3 个 torch-import test 模块因 torch 缺失收集失败；未跑 GPU/RTX/CUDA/CLEVRER/MOVi-C/Push-T 训练推理/数据下载/CARLA；无 caches；`test_inertial_jepa_contract.py` 通过。
3. **许可**：paper **arXiv nonexclusive-distrib 1.0**；repo **MIT**（root LICENSE 1,113B；LICENSE_SCOPE 排除 `src/slot_predictor.py` adapted backbone；third_party/videosaur MIT 1,098B）；外部 datasets/weights 各自条款未下载。
4. **边界**：仅 object-centric world modeling（CLEVRER/MOVi-C/Push-T）；非 AD/CARLA；无 CARLA0.9.15/0.9.16/B2D/fixed-rig6V/S5/LEAD；不改 S7/S5 路线。

---

## 4. 对 S7/S5 的判断

**S7/S5：object-centric latent world-model/dynamics/交互采样与 CPU reproducibility watchlist；不是策略/教师。**
- 可借鉴：用惯性先验将预测分解为 continuation+residual，显式建模交互变化；attention residual mixer 跨对象关联；stochastic residual-token injection；interaction-aware sampling 用 2% 样本超越全量；future-state-only loss；released result tables/figures 可纯 CPU 复现校验；小样本 2% 数据效率。
- 不可直接用于 S7/S5：仅 CLEVRER/MOVi-C 合成/2D Push-T；无道路/车辆/6V/LiDAR/radar/CARLA；依赖冻结 slot encoder 和外部数据/权重；Push-T release 与论文协议不同；root MIT 许可范围有排除；无实机/闭环驾驶/安全指标；**未实测**。
- **does not change AlignDrive→SparseDriveV2→HiP-AD order, SafeDriveVLA fallback, or S5 LEAD/CaRL teacher route.**

---

## 5. 校验

`experiments/ad_models/test_inertial_jepa_contract.py` 已运行通过（CPU-only；无 GPU/权重/数据/CARLA）：
- snapshot **root 6 + `code/` 102 files/1,031,436B**（`ABSTRACT.md`、`FACTS.json`、`SOURCE.md`、`repo_audit.json`、`commits.txt`、`cpu_check_output.txt`；无排除；无权重/数据集/缓存）。
- 关键事实、Tables 1–4/A1–A7、repo MIT/scope/commit/文件数、72 AST/CSV/JSONL、22 CPU tests + reproduce scripts、torch-missing collection、未实测、路线断言通过。
