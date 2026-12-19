# PRISM / Prompt-Queried Rotation-Equivariant Representations for Outdoor Point Cloud Registration under Large Rotations（arXiv 2612.11085v2；AAAI 2027；NTU/Shandong University/BIT；Guohao Peng*/Yichen Zhou*†/Heshan Li/Zhipeng Gu/Yanpu Yun/Yuanzhe Wang/Yufeng Yue/Danwei Wang；rotation-equivariant outdoor LiDAR registration：Prompt-Queried Aggregation (PQA) + Multi-Scale Hypothesis Proposer (MHP global/patch/point) + Super-Resolution Refinement (SRR)；LaRotKITTI/LaRotNuScenes 大旋转测试集；RR 1°/10cm 91.64–95.61%；HTML 9 编号表/10 编号图，paper arXiv nonexclusive-distrib 1.0；官方 repo Ea510chan/PRISM original MIT + third-party licenses incl kNN-CUDA noncommercial/ShareAlike commit be0cd116b3ca9efe83151e6e22f5e3fe7caf93fd；snapshot root 6 + code/ 96 files/4,393,959B；53 Python AST/4 JSON/2 example npy OK；CUDA/PyTorch3D build blocked torch/CUDA missing；weights CC BY-NC 4.0 HF not downloaded；S7/S5 LiDAR localization/registration watchlist；未实测）

更新：2026-12-19  
来源：arXiv **2612.11085v2**（提交 2026-12-07T13:45:59Z；更新 2026-12-13T15:13:47Z；cs.RO；comments **Accepted at AAAI 2027. 19 pages, 10 figures. Project page: https://ea510chan.github.io/PRISM**；无 journal ref；HTML **9 编号表/10 编号图**（Tables 1–3 + S1–S6；Figures 1–5 + S1–S5）；PDF 未下载、页数未本地核验；paper **arXiv nonexclusive-distrib 1.0**）；8 作者 Guohao Peng*、Yichen Zhou*†、Heshan Li、Zhipeng Gu、Yanpu Yun、Yuanzhe Wang、Yufeng Yue、Danwei Wang（NTU / Shandong University / Beijing Institute of Technology；* 共同一作；† 通讯 `yichen003@e.ntu.edu.sg`）；项目页 **`https://ea510chan.github.io/PRISM`**（HTTP 200；Paper/arXiv/Code GitHub/Weights HF `Eachan/PRISM`/Datasets HF `Eachan/PRISM-datasets`；LaRot 旋转分布/RR viewer）；官方 repo **`https://github.com/Ea510chan/PRISM`**（root LICENSE **PRISM original contributions — MIT License**；`THIRD_PARTY.md`/licenses：GeoTransformer MIT、Vector Neurons MIT、PAConv Apache-2.0/PARENet、Bag-of-Queries MIT、KPConv MIT、PointDSC credit、**kNN-CUDA attribution/noncommercial/share-alike**；GitHub API license NOASSERTION；main commit **`be0cd116b3ca9efe83151e6e22f5e3fe7caf93fd`**，2026-12-08T07:29:08Z；created 2026-12-02T16:48:29Z；pushed 2026-12-08T15:17:28Z；API 7,875KB；5 stars/0 forks/0 open issues；4 commits）；tree **141 entries/103 blobs/5,162,603B**（53 Python/4,318 lines；4 JSON；8 PKL metadata；2 NPY examples；6 C++/2 CUDA/6 headers；6 license notices；configs；prism modules；scripts/run.py；examples/demo.py/demo.html/kitti_pair；7 media PNG/WebP）；**curated snapshot root 6 + `code/` 96 files/4,393,959B**（排除 7 media assets 768,644B；无 weights/checkpoints；example KITTI pair 源自 KITTI CC BY-NC-SA 3.0；**未实测**）。

结论先行：PRISM 面向 **大旋转 outdoor LiDAR 点云配准**（全局重定位、反向路线、多 session 地图合并），在旋转等变骨架/金字塔特征上组合三模块：**Prompt-Queried Aggregation (PQA)** 以可学习 prompt 选取 patch 内显著几何形成 rotation-aware patch 表示；**Multi-Scale Hypothesis Proposer (MHP)** 从 global(-G)/patch(-S)/point(-P) 多尺度生成 pose hypotheses；**Super-Resolution Refinement (SRR)** 恢复 sub-voxel correspondences 精细优化位姿；训练/评测：PyTorch on RTX 4090，Adam batch1 lr1e-4/wd1e-6/decay0.95 step4，KITTI 60 epochs / nuScenes 100 epochs；Python 3.8/PyTorch 1.13.1+cu117/PyTorch3D 0.7.3/CUDA 11.7；C++/CUDA 扩展 `prism.ext`/`prism.knn_ext`；数据集 KITTI Odometry、nuScenes 及自建大旋转测试集 **LaRotKITTI/LaRotNuScenes**（相对旋转 >30° 对：LaRotKITTI 100%、LaRotNuScenes 99.1% vs KITTI 5.6%、nuScenes 1.8%）；指标 RRE/RTE/RR（5°/2 m、1°/10 cm）/IR、跨数据集、按旋转角度分箱、ScanNet 室内、消融与运行时。结果（HTML v2/README/项目页，**未实测**）：README/项目页 RR（5°/2 m、1°/10 cm 同数据集、1°/10 cm 跨数据集）：**KITTI 555 pairs 99.82%/94.95%/92.61%**；**LaRotKITTI 836 pairs 94.14%/80.38%/77.27%**；**nuScenes 1,412 pairs 100.00%/95.61%/91.64%**；**LaRotNuScenes 740 pairs 100.00%/94.05%/91.89%**；**Table 2 跨数据集**（KITTI 训练）：PRISM → nuScenes RRE 0.12/RTE 3.13/RR 91.64 vs BUFFER 80.74、UGP 72.95、UMEReg 41.71；→LaRotNuScenes 0.14/2.60/91.89 vs BUFFER 74.19、UGP 62.16、UMEReg 47.30；**Table 3 消融**（LaRotNuScenes/LaRotKITTI RR）：point-level baseline 71.76/65.07 → +PQA+MHP-S 88.65/69.38（+16.89%/+4.31%）→ +MHP-G 92.70/78.83（+4.05%/+9.45%）→ +SRR full **94.05/80.38**（RRE/RTE 0.13/2.14 与 0.05/2.01）；**旋转分箱 IR/RR**：>90° PRISM **70.4/98.0** vs GeoTrans 52.2/89.8、BUFFER 26.9/83.7、PARE-Net 56.4/87.8、DFAT 12.8/93.9；>120° **66.4/100.0** vs 32.5/61.5、17.4/53.9、42.2/69.2、10.7/92.3；>150° **62.0/100.0** vs 6.5/0.0、4.4/0.0、9.7/0.0、9.6/75.0；**ScanNet 室内** PRISM MHP+SRR RR 95.9/IR 95.4 vs PARE-Net 95.0/73.6、DFAT 94.9/–；**运行时** nuScenes w/o SRR 0.527 s/7,484 corr/RRE 0.186/RTE 3.86/IR 35.76/RR 93.06 → +SRR 0.545 s/11,732/0.117/2.25/90.11/95.61；KITTI w/o 0.465 s/7,546/0.182/3.76/42.80/94.05 → +SRR 0.524 s/21,166/0.086/3.88/94.37/94.95。**CPU-only 审计（2026-12-19）**：53/53 Python AST OK（4,318 lines）；4/4 JSON configs parsed；2/2 example NPY（allow_pickle=False）loaded（reference 30,146×3 float32、source 28,913×3 float32；ground_truth 4×4）；8 PKL metadata 文件计数未 unpickle；setup.py 用 CUDAExtension 构建 `prism.ext`/`prism.knn_ext`；本地 torch/PyTorch3D/CUDA/open3d/faiss 缺；未构建/未跑 demo/推理/GPU/CARLA；HF weights `Eachan/PRISM`（CC BY-NC 4.0）与 datasets `Eachan/PRISM-datasets`（KITTI CC BY-NC-SA 3.0/nuScenes）未下载/未核验；无 caches。局限：无可独立验证的论文 Limitations 节；仅 point-cloud registration；强依赖 CUDA/PyTorch3D/RTX 4090；weights 非商业；third-party kNN-CUDA 非商业/ShareAlike；非 AD/CARLA 策略/planner、无 fixed-rig6V/S5/LEAD；**S7/S5 LiDAR localization/registration watchlist；非策略/教师；不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线；未实测**。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **PRISM: Prompt-Queried Rotation-Equivariant Representations for Outdoor Point Cloud Registration under Large Rotations** |
| arXiv/状态 | **2612.11085v2**（2026-12-07T13:45:59Z；updated 2026-12-13T15:13:47Z；cs.RO；comments Accepted at AAAI 2027. 19 pages, 10 figures. Project page: https://ea510chan.github.io/PRISM；无 journal ref；HTML 9 编号表/10 编号图；paper arXiv nonexclusive-distrib 1.0） |
| 作者/单位 | Guohao Peng*、Yichen Zhou*†、Heshan Li、Zhipeng Gu、Yanpu Yun、Yuanzhe Wang、Yufeng Yue、Danwei Wang；NTU/Shandong University/BIT；† yichen003@e.ntu.edu.sg |
| 项目/代码/许可 | 项目页 `https://ea510chan.github.io/PRISM`；官方 repo **Ea510chan/PRISM** root LICENSE original contributions MIT + third-party（kNN-CUDA noncommercial/share-alike）；commit `be0cd116b3ca9efe83151e6e22f5e3fe7caf93fd`（4 commits/5 stars/0 forks）；snapshot root 6 + code/ 96 files/4,393,959B；weights HF Eachan/PRISM CC BY-NC 4.0 未下载/未核验 |
| 方法/结果 | PQA + MHP（global/patch/point）+ SRR rotation-equivariant；KITTI/nuScenes/LaRotKITTI/LaRotNuScenes；RR 1°/10cm 80.38–95.61%；>150° IR/RR 62.0/100.0；CUDA/PyTorch3D；**未实测** |

---

## 2. 方法/结果（论文 HTML v2，未实测）

- **Method**：旋转等变金字塔特征；PQA 可学习 prompt 聚合 patch 内几何；MHP global/patch/point 多尺度位姿假设；SRR sub-voxel 对应精化；多项 superpoint/patch/point matching 与 registration 损失；Adam batch1 lr1e-4/wd1e-6/decay0.95 step4；KITTI 60 epochs/nuScenes 100 epochs；RTX 4090/CUDA 11.7/PyTorch 1.13.1/PyTorch3D 0.7.3。
- **Results**：KITTI/LaRotKITTI/nuScenes/LaRotNuScenes RR（1°/10 cm）94.95/80.38/95.61/94.05（跨数据集 92.61/77.27/91.64/91.89）；Table 2 跨数据集 PRISM 91.64/91.89 vs BUFFER 80.74/74.19、UMEReg 41.71/47.30；ablation point baseline 71.76/65.07→full 94.05/80.38；>150° IR/RR 62.0/100.0；ScanNet RR 95.9/IR 95.4；runtime 0.545 s（nuScenes）/0.524 s（KITTI）。
- **局限**：no dedicated Limitations section found；需 CUDA GPU/PyTorch3D；weights CC BY-NC 4.0；third-party kNN-CUDA 非商业/ShareAlike；KITTI/nuScenes 外部数据未下载；**未实测**。

---

## 3. 代码/许可/审计/边界

1. **代码可用性**：官方 repo **Ea510chan/PRISM** verified（root LICENSE MIT original contributions + third-party notices；GitHub API NOASSERTION；main commit be0cd116b3ca9efe83151e6e22f5e3fe7caf93fd；4 commits；tree 141 entries/103 blobs/5,162,603B；curated snapshot root 6 + code/ **96 files/4,393,959B**，排除 7 media 768,644B；无 weights/checkpoints）。
2. **CPU-only 审计（2026-12-19）**：53/53 Python AST OK（4,318 lines）；4/4 JSON；2/2 example NPY（allow_pickle=False）OK；8 PKL metadata 计数未 unpickle；setup.py CUDAExtension；本地 torch/PyTorch3D/CUDA/open3d/faiss 缺；未构建/未跑 demo/推理/GPU/CARLA；无 HF/权重/数据下载；无 caches；`test_prism_registration_contract.py` 通过。
3. **许可**：paper arXiv nonexclusive-distrib 1.0；repo root LICENSE original contributions MIT + third-party（GeoTransformer MIT/VectorNeurons MIT/PAConv Apache-2.0/Bag-of-Queries MIT/KPConv MIT/PointDSC credit/**kNN-CUDA noncommercial/share-alike**）；data KITTI CC BY-NC-SA 3.0/nuScenes terms；weights HF Eachan/PRISM **CC BY-NC 4.0**。
4. **边界**：outdoor LiDAR registration；非 AD/CARLA 策略/planner；无 CARLA0.9.15/0.9.16 B2D/fixed-rig6V/S5/LEAD；不改 S7/S5 路线。

---

## 4. 对 S7/S5 的判断

**S7/S5：outdoor LiDAR localization/registration under large rotations watchlist；不是策略/教师。**
- 可借鉴：rotation-equivariant PQA 表示；global/patch/point 多尺度 MHP 位姿假设；SRR sub-voxel 精化；LaRotKITTI/LaRotNuScenes 大旋转评测协议与按旋转角度分箱；跨数据集 RR 指标；CUDA 扩展与 demo 组织。
- 不可直接用于 S7/S5：仅 point-cloud registration（非 planning/policy）；强依赖 CUDA GPU/PyTorch3D/RTX4090；weights CC BY-NC 4.0、datasets KITTI CC BY-NC-SA 3.0/nuScenes、third-party kNN-CUDA 非商业/ShareAlike；无 CARLA/fixed-rig/S5/LEAD；**未实测**。
- **does not change AlignDrive→SparseDriveV2→HiP-AD order, SafeDriveVLA fallback, or S5 LEAD/CaRL teacher route.**

---

## 5. 校验

`experiments/ad_models/test_prism_registration_contract.py` 已运行通过（CPU-only；无 GPU/权重/数据/CARLA）：
- snapshot **root 6 + `code/` 96 files/4,393,959B**（`ABSTRACT.md`、`FACTS.json`、`SOURCE.md`、`repo_audit.json`、`commits.txt`、`cpu_check_output.txt`；排除 7 media assets 768,644B；无权重/checkpoint/缓存）。
- 关键事实、Tables 1–3/S1–S6、repo 许可/commit/文件数、53 AST/4 JSON/2 NPY、CUDA 阻塞、HF 未下载、未实测、路线断言通过。
