# AnchorWorld: Spatially Controllable 3D World Generation via Optimal Transport（arXiv 2612.18458v1；Peking University/Tsinghua University/Westlake University/Independent Researcher；Yinghao Li*/Lingdong Shen*/Jiacheng Li*/Siheng Wang/Jiulu Liu/Zhengdao Li†；training-free 3D Gaussian world generation from sparse text anchors + optional sketch guides：spatial token transport/Wasserstein barycenter + stage-specific fusion + coordinated Gaussian decoding；Grid3 3×3 BB/Linear–B/OB AC 0.2120/0.2111/0.2124、RS 0.5872/0.5686/0.5756、time 175.9/150.1/146.6s（quality gain 未统计确立，OB 最低时间）；HTML 10 编号图/8 编号表，paper arXiv nonexclusive-distrib 1.0；官方 repo hhhyl567/AnchorWorld-Code commit 0a53ed979dedc00a858c21282f50b0277611a6d6；snapshot root 6 + code/ 218 files/1,533,048B；no root LICENSE（仅 assets/MorphAny3D-LICENSE.txt MIT）；CPU-only 111 AST/86 JSON/4 CSV/4 JS + targeted pytest 9 passed/3 failed（缺 plyfile/fire）；无权重/数据；S7/S5 simulation/scene-content watchlist；未实测）

更新：2026-12-19  
来源：arXiv **2612.18458v1**（提交 2026-12-11T12:57:50Z；cs.CV；comments **Preprint**；无 journal ref/DOI；HTML **10 编号图/8 编号表**（Fig. 1–10；Tables 1–8）；PDF 未下载、页数未本地核验；paper **arXiv nonexclusive-distrib 1.0**（HTML 页脚 arXiv.org perpetual non-exclusive license））；6 作者 Yinghao Li^1,*、Lingdong Shen^1,*、Jiacheng Li^2,*、Siheng Wang^3、Jiulu Liu^1、Zhengdao Li^4,†（1 Peking University；2 Tsinghua University；3 Westlake University；4 Independent Researcher；* 共同贡献；† 通讯；HTML 未打印邮箱）；项目页 **`https://hhhyl567.github.io/AnchorWorld-website/`**（HTTP 200；Paper/Code 链接）；官方 repo **`https://github.com/hhhyl567/AnchorWorld-Code`**（**无根 LICENSE**，GitHub API license None；仅 `assets/MorphAny3D-LICENSE.txt` **MIT** Copyright (c) 2025 Xiaokun Sun；README 无 license 节；main commit **`0a53ed979dedc00a858c21282f50b0277611a6d6`**，2026-12-14T14:28:27Z 'Release AnchorWorld with Studio and reproducible 3D world generation'；created 2026-12-14T17:38:37Z；pushed 2026-12-14T17:44:33Z；API 13,430KB；1 star/0 forks/0 open issues；1 commit）；tree **274 entries/258 blobs/14,971,001B**（111 Python/86 JSON/4 TXT/4 JS/4 CSV/2 MD/1 HTML/1 CSS/.gitignore/4 topology_maps PNG/28 JPG+11 PNG+1 SVG media）；**curated snapshot root 6 + `code/` 218 files/1,533,048B**（排除 40 media assets 13,437,953B，保留 topology_maps PNG；无 weights/datasets/checkpoints；**未实测**）。

结论先行：AnchorWorld 是 **training-free 的可控 3D Gaussian 世界生成**，从稀疏文本 anchor（及可选 sketch）生成连续可探索 3D 场景（面向内容创作/VR/自动驾驶仿真等），针对多 prompt 空间控制中“假设序列位置对应语义/独立融合”以及重叠窗口局部解码不一致问题：① **Spatial token transport**：将 contextual tokens 视为 empirical distributions，在每个 sparse-structure (SS) window 计算 spatially weighted **Wasserstein barycenter**（two-anchor 解析权重无关 matching），并兼容 cross-attention；② **Stage-specific fusion + joint sampling**：SS 阶段用 transported conditions；structured-latent 阶段混合速度预测（非重复 transport），重叠窗口更新同一 world；可选 **sketch-guided structure composition**（road/river/wall 跨 tile）；③ **Coordinated Gaussian decoding**：按 world voxel/Gaussian slot 对齐，preactivation pooling（先池化再非线性转换）并做 coverage-preserving opacity redistribution。运行于单张 RTX 4090 24G，512×512 render；Grid3 3×3 benchmark（6 两 anchor+3 三 anchor+3 四 anchor=12 cases ×12 seed=144 case–seed pairs/method；σ=40；TRELLIS text-large flow + TRELLIS image-large SS/Gaussian decoders；25 steps、ζ=3、CFG γ=7.5；64³ windows、stride32、单垂直层；kernel std 4 SS latent cells/16 SLAT voxels；σ_D=16）。结果（HTML v1，**未实测**）：**Table 1** BB AC .2120/RS .5872/time 175.9s；Linear–B .2111/.5686/150.1s；**OB (ours) .2124/.5756/146.6s**；OB−BB AC .0004 [−.0022,.0029]/RS −.0116 [−.0397,.0165]；OB−Linear–B AC .0013 [−.0010,.0036]/RS .0070 [−.0185,.0318]（全部 CI 含 0，**no statistically resolved quality gain**；OB 最低 mean time）。**Table 2 tile-level**（108 results/method）：BB .1997/.3723/.0182/.1414；Linear–B .1990/.3797/.0184/.1350；OB .1986/.3693/.0191/.1343（Tile AC/Tile RS/ΔAC/ΔRS；Linear–B tile RS 最高）。**Table 3 stage fusion ablation**（5×5, 12 pairs）：BB .2140/.6576/429.4s；OB .2161/.6196/368.6s；BO .2159/.6614/354.3s；OO .2180/.6305/293.8s（OO AC 最高/时间最低，BO RS 最高；paired intervals 含 0）。**Table 4 transport diagnostics** K=2/3/4：non-ID .363/.262/.302、ΔZ .399/.141/.180、neighbor diff 0/.205/.212、iter 1.00/3.24/3.89、OT ms/win 9.38/77.01/102.96。**Table 5 cached-latent decoder ablation** A–E：boundary 15.6558/16.2553/15.3233/18.4502/18.8741、detail 1014.73/1027.88/1057.82/1144.25/1274.48、decode s 72.6/142.6/143.0/88.3/174.0、Gauss M 5.225/13.573/13.687/5.126/13.424、Pruned M 0/.718/.603/.098/.867。**Table 6 structure ablation**（n=6）：Full AC .2113/concept CLIP .1647/coverage .9992/gaps 1.0/time 1746.9s；No geometric comp. .2114/.1224/–/–/763.7s；No provenance .2107/.1633/.9992/1.0/940.7s；No feature protection .2117/.1559/.9992/1.0/589.8s。**Table 7 5×5 cost**（n=36）：BB 422.9±99.2s/GPU peak 7.61GiB/PLY 939.9MiB；Linear–B 365.5±76.6/7.22/878.3；OB 350.6±65.9/7.19/808.2；fixed OB case 321.4s cold/320.7±1.6s warm/6.95GiB；K=4 J=4→25 time 209.3→565.9s、Gaussian 1.67→14.72M、GPU peak 6.24–7.82GiB、AC .1963→.2263；J=9 K=2/3/4 time 298.4/299.5/276.0s、AC .2058/.1941/.1982。**CPU-only 审计（2026-12-19）**：111/111 Python AST、86/86 JSON、4/4 CSV（comparison 6×10/cross_tile 13×25/scaling 8×16/worlds 37×5）、4/4 JS `node --check` 通过；README CPU pytest 子集 `tests/test_demo_ui.py`+`tests/test_release_paths.py` **9 passed/3 failed**（2 缺 plyfile、1 subprocess 缺 fire）；本地 numpy/scipy/PIL/pytest/cv2/skimage/flask 有，缺 plyfile/fire/torch/gradio/TRELLIS；未跑 GPU/CUDA/TRELLIS/pipeline 生成/Studio server/render；无权重/数据下载；无 caches。局限（Section 5）：Euclidean contextual token distance 未校准语义/视觉距离；optimal assignment/smooth anchor field 不保证有意义中间世界；padding token 与 content 同权重；alternating solver 依赖初始化/局部最优；最佳融合规则依 context/stage；固定局部分辨率/单垂直层，不能任意体积扩展/精确放置独立物体；大世界成本上升；structure module 对 donor/raster/terrain/voxel 敏感；occupancy connectedness ≠ 可用道路/连续河流/保持分支拓扑；fixed slot 解码仍歧义；opacity redistribution 仍可能出现 seams/missing/smoothing；评测 prompt/layout/settings 有限；AC/RS 语义指标非可通行性/几何连续性；边界 RGB jump 需与 detail/cost 同读。**S7/S5 simulation/scene-content generation watchlist；非策略/教师；不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线；未实测**。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **AnchorWorld: Spatially Controllable 3D World Generation via Optimal Transport** |
| arXiv/状态 | **2612.18458v1**（2026-12-11T12:57:50Z；cs.CV；comments Preprint；无 journal ref/DOI；HTML 10 编号图/8 编号表；paper arXiv nonexclusive-distrib 1.0） |
| 作者/单位 | Yinghao Li*、Lingdong Shen*、Jiacheng Li*、Siheng Wang、Jiulu Liu、Zhengdao Li†；Peking University/Tsinghua/Westlake/Independent；* 共同贡献；† 通讯（邮箱未打印） |
| 项目/代码/许可 | 项目页 https://hhhyl567.github.io/AnchorWorld-website/；官方 repo **hhhyl567/AnchorWorld-Code**（**no root LICENSE**；仅 MorphAny3D LICENSE MIT Copyright 2025 Xiaokun Sun；API None）commit `0a53ed979dedc00a858c21282f50b0277611a6d6`（1 commit/1 star/0 forks；tree 274 entries/258 blobs/14,971,001B；snapshot root 6 + code/ 218 files/1,533,048B；exclusions 40 media 13,437,953B）；TRELLIS/CLIP 权重未下载 |
| 方法/结果 | training-free 3D Gaussian world gen（spatial OT barycenter + stage fusion + coordinated Gaussian decoding + optional sketch）；Table 1 OB AC .2124/RS .5756/time 146.6s（quality gain 未统计确立）；Table 7 OB 350.6s/7.19GiB；**未实测** |

---

## 2. 方法/结果（论文 HTML v1 + 代码审计，未实测）

- **Method**：frozen TRELLIS text-large + image-large SS/Gaussian decoders；64³ windows/stride32/25 steps/ζ3/CFG7.5；SS 阶段 token OT Wasserstein barycenter；SLAT 阶段 prediction blending + window-center weights；preactivation pooling + coverage-preserving opacity redistribution；可选 sketch-guided road/river/wall + donor/provenance protection。
- **Results**：Table 1 BB .2120/.5872/175.9s、Linear–B .2111/.5686/150.1s、OB .2124/.5756/146.6s（CI 含 0）；Table 2 tile-level；Table 3 stage ablation OO AC .2180/time 293.8s；Table 4-6 mechanism/decoder/structure ablations；Table 7 cost OB 350.6±65.9s vs BB 422.9s（fixed OB 321.4s cold/320.7s warm/6.95GiB）。
- **CPU-only**：111 AST/86 JSON/4 CSV/4 JS node OK；targeted pytest 9 passed/3 failed（缺 plyfile/fire）；本地缺 torch/gradio/TRELLIS/权重；未跑 GPU/CUDA/TRELLIS；无 caches。
- **局限**：Section 5 详细列语义/初始化/固定分辨率/单垂直层/成本/donor 敏感/connectedness≠traversability/decoder 歧义/有限评测/AC-RS 非几何；无 root license；**未实测**。

---

## 3. 代码/许可/审计/边界

1. **代码可用性**：官方 repo **hhhyl567/AnchorWorld-Code** verified（main commit 0a53ed979dedc00a858c21282f50b0277611a6d6；tree 274 entries/258 blobs/14,971,001B；curated snapshot root 6 + code/ **218 files/1,533,048B**；exclusions 40 media 13,437,953B；无权重/数据）。
2. **CPU-only 审计（2026-12-19）**：111 Python AST/86 JSON/4 CSV/4 JS 通过；pytest 子集 9 passed/3 failed（缺 plyfile/fire）；无 GPU/CUDA/TRELLIS/权重；无 caches。
3. **许可**：paper arXiv nonexclusive-distrib 1.0；repo **no root LICENSE**（API None），仅 assets/MorphAny3D-LICENSE.txt MIT © 2025 Xiaokun Sun；原始代码许可未声明；TRELLIS/CLIP 外部条款未下载。
4. **边界**：training-free 3D 场景生成/Studio，不是 AD policy/CARLA 仿真器/闭环模型；无 fixed-rig6V/S5/LEAD；**不改 S7/S5 路线**。

---

## 4. 对 S7/S5 的判断

**S7/S5：simulation/scene-content generation watchlist；不是策略/教师。**
- 可借鉴：sparse text anchor + optional sketch 的空间可控 3D 生成；token OT barycenter/stage-specific fusion；preactivation pooling/coverage-preserving opacity；Studio CPU dry-run/可复现配置/CSV 结果。
- 不可直接用于 S7/S5：需 TRELLIS/CLIP 大权重与 CUDA/RTX4090 24G（本地缺 torch/plyfile/fire/TRELLIS，未下载）；无 CARLA/道路/agent/action/可通行性评测；AC/RS 为语义指标；无 root LICENSE；非 AD policy/teacher；**未实测**。
- **does not change AlignDrive→SparseDriveV2→HiP-AD order, SafeDriveVLA fallback, or S5 LEAD/CaRL teacher route.**

---

## 5. 校验

`experiments/ad_models/test_anchorworld_3d_contract.py` 已运行通过（CPU-only；无 GPU/权重/数据/CARLA）：
- snapshot **root 6 + `code/` 218 files/1,533,048B**（`ABSTRACT.md`、`FACTS.json`、`SOURCE.md`、`repo_audit.json`、`commits.txt`、`cpu_check_output.txt`；exclusions 40 media 13,437,953B；无 weights/datasets/caches）。
- 关键事实、Tables 1–7 数字、repo no-root-license/MorphAny3D MIT、CPU checks、未实测、路线断言通过。
