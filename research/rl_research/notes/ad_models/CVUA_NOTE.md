# CVUA：面向多相机鸟瞰图分割的跨视角预测不确定性对齐（UT Dallas/UC Berkeley；相机视角 epistemic 不确定性 + Delaunay 几何映射到 BEV + top-k 不确定性正则对齐 BEV Dirichlet vacuity；LSS/CVT/CycleBEV/SimpleBEV/GaussianLSS 在 CARLA/NuScenes 上 OOD AUPR/AUROC 提升；IEEE BigData 2026 接收；代码 repo 无根 LICENSE；multi-camera BEV 感知可靠性/OOD watchlist）

更新：2026-12-17  
来源：arXiv **2612.08529v1**（2026-12-05；cs.CV 主类+cs.LG；comments **10 pages, 3 figures, 4 tables. Accepted as a regular paper at the 2026 IEEE International Conference on Big Data (IEEE BigData 2026). Code: this https URL**；无 journal ref；HTML 全文 **4 编号表/3 图**；PDF 未下载、页数未本地核验；paper **arXiv nonexclusive-distrib 1.0**）；作者 Tianhao Wang、Kangshuo Li、Ali Riahi Samani、Leo Dai、Feng Chen（The University of Texas at Dallas；University of California, Berkeley）；代码 GitHub **`UTD-Autopilot/UncertaintyBEVMapping`** 默认分支 **`topk2`** commit **`33f1e86c57653004955cdf2bb3e16c1844b052ce`**（2025-05-24T06:43:31Z；**无根 LICENSE**/GitHub API license None；repo API size 13,405KB；tree **284 entries/230 blobs/44,918,161B raw**，含预编译 18.7MB `.so`、2.96MB `.egg`、DCNv3 `.whl`、5 个 ~22.1MB notebooks、私有子模块 `.gitmodules`；snapshot 6 根文件 + `code/` **221 选中文本/代码文件/1,112,015B**（133 Python/23,327 行、51 YAML 配置；backbones/DeepLabV3Plus + uncertainty_bev_mapping + configs + scripts；排除 notebooks/wheels/binaries/.vscode）；无权重/数据下载；无本地 GPU/torch/CARLA/nuScenes 运行（**未实测**）。  
结论先行：多相机 BEV 语义分割（BEVSS）支撑规划控制，分布偏移下需准确分割和校准不确定性；现有 UQ（dropout/deep ensembles/energy/EDL/EDL-UFCE）直接在 BEV 输出空间估计，忽略多相机聚合与投影过程中的误差/信息损失，OOD 目标的不确定性可能失准。论文提出 **Cross-View Uncertainty Alignment (CVUA)**：① **相机视角不确定性估计**：在几何/空间结构更保留的相机视角用辅助 **DeepLabv3+ ResNet101** 估计像素级 epistemic 不确定性（背景/车辆/可行驶区域）；② **几何感知相机→BEV 映射**：利用相机内参/外参/深度（CARLA 密集深度或 NuScenes 投影 LiDAR 深度）把相机像素投影到 BEV，用 **Delaunay 三角剖分**对稀疏投影加密并处理映射伪影；③ **top-k 不确定性正则**：将 BEV 证据学习的 Dirichlet vacuity epistemic 不确定性与映射到 BEV 的相机视角不确定性在 top-k 最高映射不确定性区域对齐（`loss_ood`：mapped_uncertainty==1 mask + `torch.topk(mapped_region_A,k)` + `ood_reg*ood_lambda`；configs CARLA `k=800, τ=0.90`、NuScenes `k=50, τ=0.50`，`β=1e-3`、`γ=1e-2`，40 epochs）；训练用 pseudo-OOD 数据但不使用 OOD 标签，true-OOD 类/帧与训练分离；**推理仅需 BEVSS backbone**（相机估计器与映射仅训练期使用），架构无关。评测 **5 个 BEV backbone**：**LSS、CVT、CycleBEV、SimpleBEV、GaussianLSS**；基线 Deep Ensemble(3 模型)、Energy、EDL、EDL-UFCE；数据 **CARLA** true-OOD **Wolf/Kangaroo**（各 2,000 帧/5 towns；pseudo-OOD deer/bear/cow 在训练）与 **NuScenes/NuImages** true-OOD **Motorcycle/Barrier**（pseudo-OOD bicycle/rack、cones/pushable；NuScenes 8:2 train/val，官方 val test；NuImages 训练相机估计器）；BEV 200×200 网格/100×100m、二类 vehicle/background；指标 vehicle IoU、OOD AUPR/AUROC。结果（论文 HTML，未实测）：**Table I CARLA Wolf/Kangaroo AUPR/AUROC**：LSS CVUA **.0697/.7025, .0583/.7211** vs EDL-UFCE .0047/.6821, .0035/.7102；CVT **.0973/.8918, .1226/.8945** vs .0464/.8706, .0511/.8881；CycleBEV **.0866/.8327, .0908/.8331** vs .0152/.7591, .0215/.7379；SimpleBEV **.1312/.8528, .1579/.8784** vs .0122/.6910, .0101/.7018；GaussianLSS **.0629/.8055, .0580/.8183** vs .0039/.6807, .0029/.6758；Vehicle IoU 相近（CVUA w/o Top-k 变动 ≤.0369）。论文称 CVUA 在所有 dataset–backbone–OOD 组合 AUPR/AUROC 均优于最强非 CVUA；相对最强非 CVUA **AUPR 增益 CARLA .0509–.1478 / NuScenes .0197–.1326，AUROC .0064–.1766 / .0190–.1909**；例 NuScenes CycleBEV Barrier AUROC +.1909、SimpleBEV Barrier +.0243/+.1350、Motorcycle +.0407/+.1305、GaussianLSS Motorcycle AUPR .0045→.1340（AUROC .8178→.8150）。**消融**：CVUA w/o Top-k 增益明显小（top-k 关键）；Table III 相机 cue（CARLA/LSS）predicted camera labels AUPR .05205/AUROC .6559 vs ground-truth labels .06200/.7589；相机估计器 CARLA .63/.99、NuImages .74/.99；随机移除 0–50% 不确定性像素 CARLA SimpleBEV AUPR .1312→.1280/AUROC .8528→.8401、NuScenes .1340→.1272/.8150→.7984；Table IV top-k 敏感性 NuScenes Barrier LSS k=60/55/50/45/40 AUPR .0560/.0562/.0554/.0552/.0561、AUROC .7199/.7210/.7039/.7035/.7062；映射区域扩张 2/4/8/16 格性能下降。审计/边界/局限：**代码 repo 可用但无根 LICENSE**（GitHub API None；`.gitmodules` 私有 InternImage URL；预编译 CUDA `.so/.egg/.whl` 与 22MB notebooks；`README` 拼写 `requirments.txt`；`run.py` 0 字节；无 tests）；`test_cvua_contract.py` 通过；paper **arXiv nonexclusive-distrib 1.0**（IEEE BigData 2026 accepted regular paper）；外部 nuScenes/NuImages/CARLA/CARLA-OOD/CycleBEV/GaussianLSS/SimpleBEV/CVT/LSS/DeepLabV3Plus/PyTorch/DCNv3-spconv 条款独立；工程检查：133 Python/23,327 行 AST 通过（2 个 invalid `\s` SyntaxWarning）、51 YAML safe_load 通过、静态 config/code 检查通过；host torch/CUDA/data/CARLA 缺，未训练/推理。局限：仅 CARLA/NuScenes BEVSS OOD 检测（二类 vehicle/background）；依赖深度/相机标定（CARLA 密集深度、NuScenes LiDAR 投影深度）；Delaunay 映射伪影（重建 vehicle IoU .4796/OOD IoU .2432）；pseudo-OOD/true-OOD 划分协议；未来工作不确定几何/动态环境；无闭环规划/控制、无 S7 fixed-rig6V+LiDAR/radar/B2D0.0.4/S5 work-zone/LEAD。**S7/S5：multi-camera BEV perception reliability/OOD watchlist**（可借鉴训练期相机→BEV 不确定性对齐/top-k 正则提升 5 种 BEV 架构 OOD 校准且推理无开销；不是 S7 6V 部署候选或 S5 教师；不改 AlignDrive→SparseDriveV2→HiP-AD 顺序、SafeDriveVLA 单前视 fallback 或 S5 LEAD/CaRL 教师路线）。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **Cross-View Predictive Uncertainty Alignment for Bird's-Eye-View Segmentation from Multi-Camera Images** |
| arXiv/状态 | **2612.08529v1**（2026-12-05；cs.CV/cs.LG；comments 10 pages/3 figures/4 tables，Accepted regular paper IEEE BigData 2026，Code link；无 journal ref；HTML 4 编号表/3 图；PDF 未下载；paper arXiv nonexclusive-distrib 1.0） |
| 作者/单位 | Tianhao Wang、Kangshuo Li、Ali Riahi Samani、Leo Dai、Feng Chen（UT Dallas；UC Berkeley） |
| 代码/许可 | GitHub `UTD-Autopilot/UncertaintyBEVMapping` 分支 `topk2` commit `33f1e86c57653004955cdf2bb3e16c1844b052ce`（2025-05-24T06:43:31Z；**无根 LICENSE**/API None）；tree 284 entries/230 blobs/44,918,161B raw；snapshot code/ 221 文件/1,112,015B（133 Python/23,327 行、51 YAML）+6 根文件；排除 notebooks/wheels/.so/.egg/.vscode；无权重/数据下载 |
| 方法/评测 | 训练期相机视角 epistemic 不确定性（DeepLabv3+ ResNet101）→ Delaunay 几何映射 BEV → top-k 不确定性正则对齐 BEV Dirichlet vacuity；推理仅 BEV backbone；5 backbone LSS/CVT/CycleBEV/SimpleBEV/GaussianLSS；CARLA Wolf/Kangaroo 与 NuScenes Motorcycle/Barrier true OOD；AUPR/AUROC/vehicle IoU |

---

## 2. 方法/结果（论文 HTML，未实测）

- **方法**：见上（相机估计器、Delaunay 几何映射、top-k 对齐损失、pseudo/true-OOD 协议、配置、5 backbones）。
- **关键结果**：

| 结果（未实测） | 数值/内容 | 说明 |
|---|---|---|
| Table I CARLA | LSS CVUA .0697/.7025, .0583/.7211；CVT .0973/.8918, .1226/.8945；CycleBEV .0866/.8327, .0908/.8331；SimpleBEV .1312/.8528, .1579/.8784；GaussianLSS .0629/.8055, .0580/.8183 | Wolf/Kangaroo AUPR/AUROC；均优于 EDL-UFCE 等非 CVUA |
| 增益汇总 | AUPR CARLA .0509–.1478 / NuScenes .0197–.1326；AUROC .0064–.1766 / .0190–.1909；vehicle IoU 变化 ≤.0369 | 所有组合一致；推理无额外模块 |
| 消融 | w/o Top-k 增益小；相机 cue predicted .05205/.6559 vs GT .06200/.7589；随机移除 0–50% 像素轻微退化；k40–60 AUPR .0010/AUROC .0175；扩张 2–16 格退化 | top-k 关键、对稀疏/不完美 cue 稳健 |
| 工程/局限 | repo 无根 LICENSE/私有子模块/CUDA 二进制/notebooks/空 run.py/无 tests；AST 133 Python 23,327 行、51 YAML；host torch 缺；仅 BEVSS OOD，依赖深度标定/Delaunay 伪影；无闭环/B2D/S7/S5/LEAD | 未实测 |

---

## 3. 代码级审计/许可/边界

1. **可用性/许可**：GitHub `UTD-Autopilot/UncertaintyBEVMapping` 默认分支 `topk2` commit `33f1e86c57653004955cdf2bb3e16c1844b052ce`（2025-05-24T06:43:31Z；repo created/pushed 2025-05-24；API size 13,405KB）；**无根 LICENSE**（GitHub API license None；tree 无 LICENSE/NOTICE）；`.gitmodules` InternImage 私有 URL `git@git.sinomo.net:pdml/internimage.git`；tree 284 entries/230 blobs/44,918,161B raw，含 `.so` 18.7MB/`.egg` 2.96MB/DCNv3 `.whl`/5 notebooks ~22.1MB；snapshot `code/` 221 文件/1,112,015B（133 Python/23,327 行、51 YAML、backbones/DeepLabV3Plus、uncertainty_bev_mapping、scripts、README/requirements/setup/.gitmodules）排除 notebooks/wheels/binaries/.vscode；`test_cvua_contract.py` 通过；paper arXiv nonexclusive-distrib 1.0（IEEE BigData 2026）；外部 nuScenes/NuImages/CARLA/CARLA-OOD/backbones 条款独立；无本地 GPU/数据运行。
2. **代码级检查**：133 Python/23,327 行 AST 通过（2 个 invalid `\s` SyntaxWarning）；51 YAML safe_load 通过；configs 断言 NuScenes LSS top_k=50、CARLA LSS top_k=800、evidential_topk/map_uncertainty/40 epochs/lr0.01；静态检查 `EvidentialTopK.loss_ood` mapped mask/`torch.topk`/`ood_reg`、`loss.py` `ood_reg_topk`/`entropy_reg`、`uncertainty.py` vacuity/dissonance、`mapping.py` Delaunay/points_to_bev/bev_map_frame、`train_bev_topk2_model.py` top_k/ood loss；`requirements_mim.txt` mmcv/mmcv-full 1.6.2/mmdet 2.28.2，requirements.txt torch/torchvision/torchaudio/spconv-cu126/nuscenes-devkit/waymo TF 等；无 tests；host torch/CUDA/data 缺未运行。
3. **边界**：多相机 BEV 分割不确定性/OOD 检测（CARLA-OOD/NuScenes/NuImages 感知，非 planner/CARLA closed-loop/B2D/fixed-rig6V/S5/LEAD）；深度/标定依赖；Delaunay 映射伪影；repo 无 LICENSE/私有子模块/预编译二进制/大 notebooks/空 run.py。

---

## 4. 对 S7/S5 的判断

**S7/S5：multi-camera BEV perception reliability/OOD watchlist，不是部署候选/教师。**
- 可借鉴：① 在 camera view（而非仅 BEV 输出空间）估计 epistemic 不确定性，经相机→BEV 几何映射（Delaunay 加密）迁移，缓解多相机投影信息损失导致的 OOD 失准；② top-k 正则只对齐映射高不确定性区域，缓解映射伪影，使 5 种不同 BEV 架构（LSS/CVT/CycleBEV/SimpleBEV/GaussianLSS）在 CARLA/NuScenes 上一致提升 AUPR/AUROC；③ 推理期无额外模块，仅训练期对齐，适合 S7 6 相机 BEV pipeline 的可靠性/校准研究；④ 消融显示对稀疏/不完美相机不确定性 cue 稳健，但映射扩张会退化。
- 不可直接用于 S7/S5：repo **无根 LICENSE**（不可再分发/进提交镜像）；仅 CARLA/NuScenes BEVSS 感知 OOD，无跟踪/规划/闭环、无 B2D0.0.4/CARLA0.9.16/S5 work-zone/LEAD；依赖 CARLA-OOD 定制、NuScenes/NuImages、CUDA ops/DCNv3/mmcv、PyTorch/GPU；host torch/数据缺；无 S7 fixed-rig6V+LiDAR/radar 集成；不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线。

---

## 5. CPU-only 校验

`experiments/ad_models/test_cvua_contract.py` 已运行通过（CPU-only 读 snapshot/论文 HTML/GitHub 代码元数据与静态检查，无 GPU/torch/数据/CARLA）：

```text
OK: CVUA paper/HTML/GitHub code contract check (CPU only).
  arXiv 2612.08529v1 (2026-12-05, cs.CV/cs.LG, comments 10 pages/3 figures/4 tables Accepted regular paper IEEE BigData 2026, Code link; HTML 4 numbered tables/3 figures; PDF not downloaded; paper arXiv nonexclusive-distrib 1.0; UT Dallas/UC Berkeley; 5 authors)
  repo UTD-Autopilot/UncertaintyBEVMapping branch topk2 commit 33f1e86c57653004955cdf2bb3e16c1844b052ce (2025-05-24T06:43:31Z; NO root LICENSE/GitHub API None; tree 284 entries/230 blobs/44,918,161B raw; snapshot code/ 221 files/1,112,015B (133 Python/23,327 lines, 51 YAML) + 6 root files; excluded notebooks/wheels/binaries; .gitmodules private InternImage URL; run.py 0 bytes; README typo requirments.txt; no tests/weights/data)
  method: training-time CVUA: camera-view epistemic uncertainty (DeepLabv3+ ResNet101) -> geometry-aware Delaunay mapping to BEV -> top-k uncertainty regularization aligning BEV Dirichlet vacuity uncertainty with mapped camera uncertainty (loss_ood: mapped mask + torch.topk + ood_reg; configs CARLA k=800/tau.90, NuScenes k=50/tau.50; beta 1e-3, gamma 1e-2, 40 epochs); inference uses only BEV backbone; 5 backbones LSS/CVT/CycleBEV/SimpleBEV/GaussianLSS; CARLA Wolf/Kangaroo, NuScenes Motorcycle/Barrier true OOD
  results (paper HTML, 未实测): Table I CARLA Wolf/Kangaroo AUPR/AUROC CVUA LSS .0697/.7025, .0583/.7211 (EDL-UFCE .0047/.6821, .0035/.7102); CVT .0973/.8918, .1226/.8945; CycleBEV .0866/.8327, .0908/.8331; SimpleBEV .1312/.8528, .1579/.8784; GaussianLSS .0629/.8055, .0580/.8183; gains over strongest non-CVUA AUPR .0509-.1478 CARLA/.0197-.1326 NuScenes, AUROC .0064-.1766/.0190-.1909; vehicle IoU change <=.0369; ablations: w/o Top-k smaller gains, camera cue predicted .05205/.6559 vs GT .06200/.7589, random pixel removal 0-50% small degradation, k40-60 AUPR .0010/AUROC .0175; map expansion degrades
  CPU checks: 133 Python/23,327 lines AST-pass (2 invalid \s SyntaxWarnings); 51 YAML safe_load pass; static config/evidential_topk/loss/uncertainty/mapping/train checks pass; no tests; torch/CUDA/data/CARLA missing so no GPU/training run
  caveats: perception UQ/BEV OOD only; depth/calibration dependence; Delaunay mapping artifacts (reconstruction vehicle IoU .4796/OOD .2432); pseudo-OOD split; future uncertain geometry/dynamic env; no closed-loop planning/control; repo NO root LICENSE/private submodule/CUDA binaries/notebooks/empty run.py; no B2D0.0.4/fixed-rig6V/S7/S5/LEAD; multi-camera BEV reliability/OOD watchlist; not S7/S5; 未实测
```

事实文件：`repos/ad_models/cvua/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md,commits.txt,cpu_check_output.txt}` + `code/`（221 文件/1,112,015B）。

---

## 6. 证明了什么 / 没证明什么

### 证明

- arXiv 2612.08529v1、cs.CV/cs.LG、2026-12-05、comments 10 页/3 图/4 表 + IEEE BigData 2026 regular paper、HTML 4 表/3 图、PDF 未下载、paper arXiv nonexclusive-distrib 1.0、UT Dallas/UC Berkeley；
- GitHub `UTD-Autopilot/UncertaintyBEVMapping` 分支 topk2 commit `33f1e86...`（2025-05-24T06:43:31Z）、无根 LICENSE、tree 284/230/44,918,161B、snapshot 221 文件/1,112,015B（133 Python/23,327 行、51 YAML）、排除 notebooks/wheels/binaries；
- 方法/Table I–IV 关键结果/消融/局限；AST/YAML/静态检查通过；未实测。

### 没证明

- GPU 训练/推理、Table I–IV AUPR/AUROC/vehicle IoU 复现、CARLA-OOD/NuScenes/NuImages 数据与作者 checkpoint、Delaunay 映射实际精度、闭环/驾驶迁移或 S7/S5 集成。**未实测**。
