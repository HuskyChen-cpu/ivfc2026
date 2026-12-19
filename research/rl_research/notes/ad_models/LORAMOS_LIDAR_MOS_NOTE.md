# LoRa-MOS: Density-Decay-Robust LiDAR Moving Object Segmentation via Logarithmic Spatial Representation and Range-Balanced Learning（arXiv 2612.10538v1；IEEE RA-L vol.11 no.12 pp.13789-13796 2026；DOI 10.1109/LRA.2026.3742273；Gyeongsang National University；Minjae Lee/Jiho Bae/Jongmin Kim/Gun-Woo Kim*/Suwon Lee*；LogBEV 对数空间表示 + dual-stream RV movable 语义引导/BEV temporal moving + Range-Balanced Learning；SemanticKITTI 0–50m moving IoU .755/.754/.681/.674/.613、Full .745、IDW-IoU .644；Apollo 跨数据集 .711/.741/.721/.654/.572、Full .714、IDW .618；inference 36.5±0.3ms+29.90±0.08ms/15.1Hz；HTML 5 编号表/6 编号图，paper CC BY 4.0；官方 repo MinChoi0129/LoRaMOS commit 6ccb4f1fe817db0cebff086d7367566a0bcd4156；snapshot root 6 + code/ 51 files/362,591B；checkpoint parts/visualization 排除；无 root LICENSE；CPU-only 27 AST/10 shell/3 YAML OK；S7/S5 LiDAR MOS range-robustness watchlist；未实测）

更新：2026-12-19  
来源：arXiv **2612.10538v1**（提交 2026-12-07T07:48:59Z；cs.RO；comments **8 pages, 6 figures, 5 tables. Published in IEEE Robotics and Automation Letters (RA-L). Code: https://github.com/MinChoi0129/LoRaMOS**；journal_ref **IEEE Robotics and Automation Letters, vol. 11, no. 12, pp. 13789-13796, 2026**；DOI **10.1109/LRA.2026.3742273**；HTML **5 编号表/6 编号图**（Tables I–V；Figs. 1–6）；PDF 未下载、页数未本地核验；paper **CC BY 4.0**（HTML 页脚与 IEEE notice：Creative Commons Attribution 4.0 License））；5 作者 Minjae Lee、Jiho Bae、Jongmin Kim、Gun-Woo Kim*、Suwon Lee*（Department of Computer Science and Engineering, Gyeongsang National University, Jinju-si 52828, South Korea；* 通讯 `gunwoo.kim@gnu.ac.kr` / `leesuwon@gnu.ac.kr`）；官方 repo **`https://github.com/MinChoi0129/LoRaMOS`**（**无 LICENSE 文件**，GitHub API license None；README 无 license 节；`config/semantic-kitti-mos.yaml` 头注释提到 root LICENSE 但文件不存在；main commit **`6ccb4f1fe817db0cebff086d7367566a0bcd4156`**，2026-10-30T06:32:16Z；created 2026-02-28T11:51:38Z；pushed 2026-10-30T06:32:16Z；API 126,247KB；4 stars/1 fork/0 open issues；10 commits）；tree **88 entries/73 blobs/149,599,371B**（27 Python/10 shell/3 YAML/2 TXT/4 C++/CUDA/header/1 MD/.gitignore/3 checkpoint parts 112,613,800B/7 NPY 35,840,896B/12 PNG 782,084B）；**curated snapshot root 6 + `code/` 51 files/362,591B**（exclusions 22 files 149,236,780B：checkpoint parts + visualization npy/png；无 weights/datasets；**未实测**）。

结论先行：LoRa-MOS 面向 LiDAR MOS 在远距离性能因 **inverse-square 点密度衰减** 与近场偏差而急剧下降的问题，提出三项互补设计：① **LogBEV**：按 LiDAR 传感器几何用对数/非线性径向映射（系数 **ω=5.0**）重整 BEV 网格，使各距离区间点密度更均匀（表 I：KITTI CoV 由 Cartesian 1.01 降至 LogBEV 0.41、近场 empty-cell 45%→66%；Apollo .73→.20、38%→63%）；点云序列为 **8 帧累积**（当前 t0 + 7 历史；按 SE(3) 对齐，Gaussian 扰动 σ=.01，x/y flip），PointNet-style MLP 提取逐点特征后投影到 LogBEV。② **Semantic-guided dual-stream MOS**：RV 分支仅用 t0（LMNet 投影）预测 movable 概率图，变换到 BEV 后以 **stop-gradient residual attention** `e_hat = e ⊗ (1+m)` 引导 BEV 时序 moving encoder；3D fusion 用 t0 点特征 + moving BEV 特征 + detached movable logits 输出 moving/movable logits。③ **Range-Balanced Learning (RBL)**：按 0–10/10–20/20–30/30–40/40–50m 距离区间，目标样本数 `b` = 远场两区间（30–40,40–50m）平均点数，每区间随机保留 min(n_i,b) 点（代码 samples_per_bin=4000）后计算 weighted NLL/CE + Lovász-Softmax loss，使近/远场对梯度贡献均衡（不同于重加权/难例挖掘）。训练：SemanticKITTI train 00–07/09–10、val 08、test 11–21；Object Bank copy-paste augmentation；batch4，8 帧，SGD momentum .9/NAG/wd .001，lr .02 每 10 epochs×0.5、100 epochs；Apollo 跨数据集 test 00–04 不微调；intensity >1 自动 /255。结果（HTML v1，**未实测**）：**Table II SemanticKITTI Moving IoU** [0–10/10–20/20–30/30–40/40–50/Full/IDW]：LMNet .739/.657/.469/.405/.339/.671/.388；4DMOS .761/.659/.614/.435/.119/.697/.291；4DMOS w/RBL .709/.677/.701/.616/.269/.689/.436；InsMOS .735/.558/.424/.504/.339/.630/.408；MF-MOS .746/.684/.542/.482/.426/.697/.468；StreamMOS .844/.705/.702/.667/.564/.778/.617；StreamMOS w/LogBEV+RBL .825/.692/.686/.686/.612/.764/.647；SwiftMOS .706/.679/.651/.601/.522/.688/.567；**LoRa-MOS .755/.754/.681/.674/.613/.745/.644**（published standalone 中 IDW-IoU 最高、40–50m 比 StreamMOS +4.9%p；StreamMOS Full IoU .778 最高；组件加到 StreamMOS 使 IDW .617→.647；RBL 加到 4DMOS IDW .291→.436）。**Table III Apollo 跨数据集**（仅 SemanticKITTI 训练、无微调）：MF-MOS .227/.248/.089/.005/.001/.209/.025；4DMOS .669/.705/.654/.424/.149/.662/.304；4DMOS w/RBL .747/.713/.696/.567/.222/.721/.390；StreamMOS .655/.250/.047/.025/.019/.177/.047；SwiftMOS .491/.724/.731/.655/.499/.554/.571；**LoRa-MOS .711/.741/.721/.654/.572/.714/.618**。**Table IV 速度**：LoRa-MOS preprocessing 36.5±0.3ms、GPU forward 29.90±0.08ms、15.1Hz；w/o LogBEV 17.9±0.6ms/29.90±0.08ms/20.9Hz；LMNet 107.9±3.7/12.53±0.03/8.3Hz；InsMOS 72.9±2.0/46.89±14.60/8.3Hz；SwiftMOS 28.6±0.8/14.48±0.29/23.2Hz；StreamMOS 3.3±0.1/48.88±1.22/19.2Hz；StreamMOS w/LogBEV 7.3±0.3/48.88±1.22/17.8Hz。**Table V 消融** case (a) 基线 BEV .655/.642/.612/.576/.504/.643/.543；case (g) .793/.714/.592/.585/.493/.741/.542；full case (k) .755/.754/.681/.674/.613/.745/.644（RBL 提升 40–50m、0–10m 略降）；ω=5.0 最佳（IV-F）。定性（IV-E）：远场 LoRa-MOS precision .844、F1 .786（recall 距最佳 .003），近场 recall .870（StreamMOS F1 .904）。**CPU-only 代码审计（2026-12-19）**：27/27 Python AST、10/10 `bash -n`、3/3 YAML PyYAML 通过；4 个 C++/CUDA/header 源文件存在未编译；本地有 numpy/yaml，缺 torch/open3d/rerun/spconv；repo 无测试；未跑 GPU/CUDA/deformattn 构建/训练/推理/CARLA；checkpoint split parts 与 visualization npy/png 排除且未下载；无 caches。局限：无 dedicated Limitations 节；conclusion 指未来需研究极端远场点稀疏时 RBL 是否稳定收敛；仅 SemanticKITTI + Apollo；需要 8 帧累积 LiDAR/pose 与 SemanticKITTI 格式标注；无 CARLA 闭环/规划/控制/嵌入式实时测试；无根 LICENSE（代码许可未声明，仅 paper CC BY 4.0）；**S7/S5 LiDAR moving-object segmentation range-robustness watchlist；非策略/教师；不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线；未实测**。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **LoRa-MOS: Density-Decay-Robust LiDAR Moving Object Segmentation via Logarithmic Spatial Representation and Range-Balanced Learning** |
| arXiv/状态 | **2612.10538v1**（2026-12-07T07:48:59Z；cs.RO；comments 8 pages, 6 figures, 5 tables, Published in IEEE RA-L, code link；journal_ref IEEE RA-L vol.11 no.12 pp.13789-13796 2026；DOI 10.1109/LRA.2026.3742273；HTML 5 表/6 图；paper CC BY 4.0） |
| 作者/单位 | Minjae Lee、Jiho Bae、Jongmin Kim、Gun-Woo Kim*、Suwon Lee*；Gyeongsang National University；* gunwoo.kim@gnu.ac.kr / leesuwon@gnu.ac.kr |
| 项目/代码/许可 | 官方 repo **MinChoi0129/LoRaMOS**（无 LICENSE/API None；README 无 license 节；仅 paper CC BY 4.0）commit `6ccb4f1fe817db0cebff086d7367566a0bcd4156`（10 commits/4 stars/1 fork；tree 88 entries/73 blobs/149,599,371B；snapshot root 6 + code/ 51 files/362,591B；exclusions 22 files 149,236,780B；checkpoint parts 未下载） |
| 方法/结果 | LogBEV（ω=5.0 对数径向 BEV）+ RV movable 引导/BEV temporal moving 双流 + RBL 采样；SemanticKITTI moving IoU .755/.754/.681/.674/.613 Full .745 IDW .644；Apollo .711/.741/.721/.654/.572 Full .714 IDW .618；36.5ms+29.90ms/15.1Hz；**未实测** |

---

## 2. 方法/结果（论文 HTML v1 + 代码审计，未实测）

- **Method**：8 帧累积 LiDAR + SE(3) 对齐 + Gaussian noise/flip；LogBEV 非线性径向 warping（ω=5.0）；RV movable 分支（t0）stop-gradient 引导 BEV moving 分支；3D fusion；RBL 远场均值采样（b per bin）；weighted NLL/CE + Lovász-Softmax；SemanticKITTI + Apollo 跨数据集。
- **Results**：Table II LoRa-MOS .755/.754/.681/.674/.613/.745/.644（最高 IDW；40–50m +4.9pp vs StreamMOS）；Table III Apollo .711/.741/.721/.654/.572/.714/.618；Table IV 36.5±0.3ms +29.90±0.08ms/15.1Hz；Table I density flattening；Table V ablation；far-field precision .844/F1 .786。
- **CPU-only**：27 Python AST/10 shell bash -n/3 YAML 通过；C++/CUDA 未编译；本地缺 torch/open3d/rerun/spconv；repo 无测试；无 GPU/CUDA/CARLA/权重/数据；无 caches。
- **局限**：无 dedicated Limitations；远场极端稀疏下 RBL 收敛待研究；仅 KITTI/Apollo；需要 8 帧累积 LiDAR/pose；无根 LICENSE；**未实测**。

---

## 3. 代码/许可/审计/边界

1. **代码可用性**：官方 repo **MinChoi0129/LoRaMOS** verified；main commit 6ccb4f1fe817db0cebff086d7367566a0bcd4156；tree 88 entries/73 blobs/149,599,371B；curated snapshot root 6 + code/ **51 files/362,591B**；exclusions 22 files 149,236,780B（checkpoint split parts 112,613,800B + npy 35,840,896B + png 782,084B）；无权重/数据。
2. **CPU-only 审计（2026-12-19）**：27/27 Python AST、10/10 shell bash -n、3/3 YAML 通过；C++/CUDA 源未编译；本地缺 torch/open3d/rerun/spconv；无 GPU/CUDA/CARLA/权重/数据；无 caches。
3. **许可**：paper **CC BY 4.0**；repo **no LICENSE**（API None）；代码许可未声明；deformattn 第三方源无独立 license；SemanticKITTI/Apollo/Object Bank 外部条款未下载。
4. **边界**：LiDAR MOS（KITTI/Apollo），非 AD policy/CARLA 闭环/固定 rig 6V；无 S5/LEAD；**不改 S7/S5 路线**。

---

## 4. 对 S7/S5 的判断

**S7/S5：LiDAR moving-object segmentation range-robustness watchlist；不是策略/教师。**
- 可借鉴：LogBEV 密度平坦化（多 LiDAR 传感器 CoV/empty-cell 分析）；RV movable 语义引导 + BEV temporal moving 双流 + stop-gradient；RBL 按距离区间随机采样；range-binned IoU/IDW-IoU 报告；Apollo 跨数据集验证。
- 不可直接用于 S7/S5：模型仅 SemanticKITTI/Apollo 8 帧累积 LiDAR；无 6V/雷达/固定 rig 标定；无 CARLA 闭环；checkpoint/数据未下载；无根 LICENSE；**未实测**。
- **does not change AlignDrive→SparseDriveV2→HiP-AD order, SafeDriveVLA fallback, or S5 LEAD/CaRL teacher route.**

---

## 5. 校验

`experiments/ad_models/test_loramos_lidar_mos_contract.py` 已运行通过（CPU-only；无 GPU/权重/数据/CARLA）：
- snapshot **root 6 + `code/` 51 files/362,591B**（`ABSTRACT.md`、`FACTS.json`、`SOURCE.md`、`repo_audit.json`、`commits.txt`、`cpu_check_output.txt`；exclusions 22 files 149,236,780B；无 checkpoint/datasets/caches）。
- 关键事实、Tables I–V 数字、repo no-LICENSE/paper CC BY 4.0、CPU checks、未实测、路线断言通过。
