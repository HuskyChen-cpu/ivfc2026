# HWarp / Region-of-Interest Warping for Efficient Semantic Segmentation of Driving Scenes（arXiv 2612.28637v1；TU Braunschweig/Volkswagen AG；horizon-aligned ROI input warping：高误差地平线附近保高分辨率、低误差区降采样；HWarp-→HWarp index-mask unwarp（19× 降低）+ K=8 切片矩阵 warping（98% 开销降低）；HWarp+ 可选 warped 微调；Cityscapes FLOPs 最高 −71%（MiT-B2 717→203G）、A100 FPS 最高 +56%（PSPNet 12.1→18.8）、mIoU 近似；A2D2/KITTI 泛化 + 检测 −32%/+ panoptic −25% FLOPs；WACV 2027 UrbanState Workshop，5 表/12 图，paper arXiv nonexclusive-distrib 1.0；无自有代码/权重/数据 URL，GitHub 搜索 0，snapshot 4 metadata files only；S7/S5 camera segmentation/detection ROI 预处理效率 watchlist）

更新：2026-12-18  
来源：arXiv **2612.28637v1**（提交 2026-12-17；cs.CV；comments **Accepted at the UrbanState Workshop (Multimodal Urban Sensing and Representation for Autonomous Mobility) at WACV 2027. 17 pages, 12 figures, 5 tables, including supplementary material**；无 journal ref；HTML **5 表/12 图**（Tables 1–5；Figures 1–12）；PDF 未下载、页数未本地核验；paper **arXiv nonexclusive-distrib 1.0**）；5 作者 Timo Bartels、Danish Nazir、Tim Fingscheidt（TU Braunschweig）、Jan Piewek、Thorsten Bagdonat（Group Innovation, Volkswagen AG, Wolfsburg）；emails timo.bartels@tu-bs.de/danish.nazir@tu-bs.de/t.fingscheidt@tu-bs.de/jan.piewek@volkswagen.de/thorsten.bagdonat@volkswagen.de；无自有项目页/代码/权重/数据 URL；HTML 仅提及外部 MMSegmentation；2026-12-18 GitHub 精确标题/phrase 搜索 **total_count 0**；snapshot **4 元数据文件**（`ABSTRACT.md`、`FACTS.json`、`SOURCE.md`、`repo_audit.json`；无 `code/`、`cpu_check_output.txt`、`commits.txt`）；无代码/权重/数据/PDF 下载。

结论先行：自动驾驶语义分割误差在图像空间**不均匀**（多集中在地平线附近：小目标/均匀类先验），而 CNN/ViT 对每像素等同计算。**HWarp** 提出**地平线对齐 ROI input warping 预处理**：用映射 `M(h)`（非 tanh）压缩低误差区域行、在地平线附近保留高分辨率；推理可零重训使用（HWarp），可选在 warped images/masks 上微调（HWarp+，20% 原迭代/16.7% lr；A100 baseline ≤24h、HWarp+ ≤8h）。朴素 dense warp/unwarp（HWarp-）高开销（Cityscapes 2048×1024/S=19/C=3/H*=512：warp3G+unwarp20G）；HWarp 优化：①对单通道 **index mask** 而非 19 类 logits 反变换（20→1 GFLOPs，19×低，精确）；②按高度切 **K=8** 行块归一化 0/1 矩阵乘法（精确），合计 **98% 开销降低**、H*=512 仅 0.5G GFLOPs；warped 尺寸常 1696×768（W*/H*≈2.2）或 H*=992/512。数据/评测：Cityscapes train/val（19 类）、KITTI val、A2D2 val 子集 942 样本（11 类映射，Cityscapes 无 warped 训练做域泛化）、Cityscapes detection/panoptic val；MMSegmentation；FLOPs、A100/GTX1080 Ti FPS、mIoU mean±95% CI（3 models）。结果（论文 HTML v1，**未实测**）：**Table 1 Cityscapes val** MiT-B0 None 126G/23.6fps/76.4→HWarp(S) 46/35.2/75.0→HWarp+(S) 46/35.2/75.4；MiT-B2 None 717/10.1/81.0→HWarp(M) 203/14.2/80.3→HWarp+(M) 203/14.2/80.5；PSPNet R101 2051/12.1/78.7→HWarp(L) 1275/18.8/79.0→HWarp+(L) 1275/18.8/78.8；DeepLabV3 R101 2781/11.0/78.8→HWarp(L) 1728/17.2/78.8→HWarp+(L) 1728/17.2/78.6；BiSeNet R18 119/93.8/74.4→HWarp(L) 74/114.3/73.6→HWarp+(L) 74/114.3/73.6；DynaSegFormer 47/-/74.3 与 287/-/80.3；CAP 1453/-/78.2；Slimming 155/-/78.4、86/-/73.0；FPGM 87/-/73.1；MTP 158/-/78.6、88/-/73.5。总体 **FLOPs −37% CNN / 最高 −71% MiT-B2（717→203G）**、比 structured pruning 再低 ≤29%、**A100 FPS 最高 +56%（PSPNet 12.1→18.8）**、mIoU 近似/略低。**Figure5** MiT-B1 None 250G vs HWarp+ 119G（−52%），HWarp+ MiT-B3 341G 优于 MiT-B2 None 439G。**Table 2** H*=992：OpenCV 0.0G/40fps/18fps/76.30、Kornia 0.0/2222/772/76.25、HWarp- 45.8/192/188/76.69、HWarp K=8 1.0/2326/1863/76.69；H*=512：HWarp- 23.6/357/195/70.34、HWarp K=1 4.3/1818/1062/70.34。**Table 4** GTX1080 Ti speedups ×1.40–2.38 vs None（B0 5.7→13.6fps、B2 2.4→5.2fps）；**Table 5** tanh 74.1/horizon-tanh 74.6/HWarp M(h) 75.0。泛化：A2D2/KITTI 曲线改善；detection H*=640 保持 mAP ≥32% GFLOPs 节省（Mask R-CNN 460→312；Faster R-CNN 408→260）；panoptic H*=768 ~25% GFLOPs 降低。局限：仅 outdoor 前视固定相机/平地假设，坡道可退化；未来动态 horizon/场景复杂度自适应压缩；无代码/权重/数据；无 CARLA/B2D/fixed-rig/S5/LEAD；**未实测**。**S7/S5 camera-only segmentation/detection ROI 预处理效率/模型无关加速/域泛化 watchlist；非策略/教师；不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线**。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **Region-of-Interest Warping for Efficient Semantic Segmentation of Driving Scenes**（HWarp / HWarp+） |
| arXiv/状态 | **2612.28637v1**（2026-12-17；cs.CV；Accepted at UrbanState Workshop at WACV 2027，17 pages/12 figures/5 tables incl supplementary；无 journal ref；HTML **5 表/12 图**；PDF 未下载；paper **arXiv nonexclusive-distrib 1.0**） |
| 作者/单位 | Timo Bartels、Danish Nazir、Tim Fingscheidt — TU Braunschweig；Jan Piewek、Thorsten Bagdonat — Group Innovation, Volkswagen AG, Wolfsburg；emails timo.bartels@tu-bs.de/danish.nazir@tu-bs.de/t.fingscheidt@tu-bs.de/jan.piewek@volkswagen.de/thorsten.bagdonat@volkswagen.de |
| 项目/代码/许可 | 无自有项目页/代码/权重/数据 URL；HTML 仅外部 MMSegmentation；GitHub 搜索 0；snapshot 4 metadata files only；paper arXiv nonexclusive-distrib 1.0；外部 Cityscapes 非商用 custom/KITTI CC BY-NC-SA 3.0/A2D2 CC BY-ND 4.0/MMSegmentation Apache-2.0/OpenCV/Kornia 等各自条款未下载 |
| 方法/评测 | 地平线对齐 ROI input warping（M(h)）→ HWarp（index-mask unwarp 19× + K=8 切片矩阵）→ HWarp+ 可选 warped 微调；Cityscapes/KITTI/A2D2 + detection/panoptic；FLOPs/A100/GTX1080 FPS/mIoU；**未实测** |

---

## 2. 方法/结果（论文 HTML v1，**未实测**）

- **Idea**：误差多集中在地平线附近（小目标/均匀先验）；对低误差区降采样、地平线附近高分辨率；CNN/ViT 通用；可零重训推理或可选微调。
- **HWarp/HWarp+**：horizon-aligned `M(h)`（非 tanh）；warped `W*×H*`（1696×768, W*/H*≈2.2 等）；HWarp- dense warp/unwarp（Cityscapes 2048×1024/S19/C3/H*=512：warp 3G+unwarp 20G）；HWarp：index-mask unwarp（20→1G，19×低）+ K=8 行切片归一化 0/1 矩阵（精确），合计 98% 开销降低（H*=512 0.5G）；HWarp+ 在 warped images + nearest-neighbor-like masks 微调（20% iterations，lr 16.7%；A100 baseline ≤24h、HWarp+ ≤8h）。
- **Data**：Cityscapes train/val（19 类）；KITTI val；A2D2 val 942 样本（11 类映射）；Cityscapes detection/panoptic val；MMSegmentation。
- **Table 1 Cityscapes val**：MiT-B0 None 126G/23.6fps/76.4→HWarp(S) 46/35.2/75.0→HWarp+(S) 46/35.2/75.4；MiT-B2 None 717/10.1/81.0→HWarp(M) 203/14.2/80.3→HWarp+(M) 203/14.2/80.5；PSPNet R101 None 2051/12.1/78.7→HWarp(L) 1275/18.8/79.0→HWarp+(L) 1275/18.8/78.8；DeepLabV3 R101 None 2781/11.0/78.8→HWarp(L) 1728/17.2/78.8→HWarp+(L) 1728/17.2/78.6；BiSeNet R18 None 119/93.8/74.4→HWarp(L) 74/114.3/73.6→HWarp+(L) 74/114.3/73.6；DynaSegFormer 47/-/74.3、287/-/80.3；CAP1453/-/78.2；Slimming155/-/78.4、86/-/73.0；FPGM87/-/73.1；MTP158/-/78.6、88/-/73.5。
- **Figures/Tables 2/4/5**：Figure5 MiT-B1 250G→HWarp+119G（−52%），HWarp+ MiT-B3 341G 优于 MiT-B2 None 439G；H*=992 OpenCV 40fps/18fps/76.30、Kornia2222/772/76.25、HWarp-45.8G/192/188/76.69、HWarp K=8 1.0G/2326/1863/76.69；H*=512 HWarp-23.6G/357/195/70.34、HWarp K=1 4.3G/1818/1062/70.34；GTX1080 Ti speedups ×1.40–2.38（B0 5.7→13.6、B2 2.4→5.2）；M(h)75.0 vs tanh74.1/horizon-tanh74.6。
- **泛化**：A2D2/KITTI 域泛化曲线改善；detection H*=640 保持 mAP ≥32% GFLOPs 节省（Mask R-CNN 460→312；Faster R-CNN 408→260）；panoptic H*=768 保持 PQ ~25% GFLOPs 降低。
- **局限**：仅 outdoor、固定前视相机、平地假设；坡道退化；未来动态 horizon/场景自适应压缩；无 CARLA/B2D/fixed-rig/S5/LEAD；无代码/权重/数据；**未实测**。

---

## 3. 代码/许可/审计/边界

1. **代码可用性**：无自有项目页/代码/权重/数据 URL；HTML 仅提及外部 MMSegmentation；GitHub 精确标题/phrase 搜索 0；snapshot 4 metadata files only。
2. **许可**：paper **arXiv nonexclusive-distrib 1.0**；无代码/权重 LICENSE；外部 Cityscapes 非商用 custom/KITTI CC BY-NC-SA 3.0/A2D2 CC BY-ND 4.0/MMSegmentation Apache-2.0/OpenCV/Kornia/其他基线各自条款未下载。
3. **CPU-only 审计（2026-12-18）**：arXiv v1 abs/HTML（5 表/12 图；comments 17 页/12 图/5 表含补充）+ GitHub 搜索 0；snapshot 4 metadata files only；无代码可执行；无 Cityscapes/KITTI/A2D2/A100/GTX1080/GPU/CARLA 运行；无 caches；`test_roi_warping_contract.py` 通过。
4. **边界**：Cityscapes/KITTI/A2D2 离线图像语义分割/检测/panoptic 效率预处理研究；无 CARLA0.9.15/0.9.16/B2D/fixed-rig6V/S5/LEAD；不改 S7/S5 路线。

---

## 4. 对 S7/S5 的判断

**S7/S5：horizon-aligned ROI input warping / 高效语义分割与检测预处理 / sliced warping matrix / 模型无关 CNN-ViT 效率 + 域泛化 watchlist；不是部署策略/教师。**
- 可借鉴：利用 driving segmentation 误差集中地平线的空间偏差；index-mask unwarp（19× 降低）+ K 行切片矩阵（98% 开销降低）；HWarp 零重训推理、HWarp+ 20% iterations 微调；跨 MiT-B0/B2/PSPNet/DeepLabV3/BiSeNet 的 FLOPs/FPS/mIoU；A2D2/KITTI 域泛化、detection/panoptic 泛化。
- 不可直接用于 S7/S5：仅 Cityscapes/KITTI/A2D2 离线单前视图像；固定前视/平地/outdoor 假设，坡道可退化；无 CARLA/闭环/规划/策略/实车；无代码/权重/数据（GitHub 搜索 0）；mIoU 略降（MiT-B0 76.4→75.0/75.4；MiT-B2 81.0→80.3/80.5）；无本地 GPU/CUDA 复现；**未实测**。
- **does not change AlignDrive→SparseDriveV2→HiP-AD order, SafeDriveVLA fallback, or S5 LEAD/CaRL teacher route.**

---

## 5. 校验

`experiments/ad_models/test_roi_warping_contract.py` 已运行通过（CPU-only；无 GPU/CUDA/权重/数据/CARLA）：
- snapshot 仅 4 个元数据文件（`ABSTRACT.md`、`FACTS.json`、`SOURCE.md`、`repo_audit.json`）；无 `code/`、`cpu_check_output.txt`、`commits.txt`、`__pycache__`、`.pyc`、`.pytest_cache`。
- 关键事实、数值、未实测、S7/S5 路线断言通过。
