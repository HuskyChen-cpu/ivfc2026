# GeoTex / Geometry-as-Texture Encoding and History-Grounded 4D Occupancy Forecasting（arXiv 2611.33693v1；Xidian University/Peking University；Shijun Guo/Yaming Yang/Haoran Xu/Wei Zhao†/Ziyu Guan/Cai Xu/Peixi Peng；AD 4D occupancy world model：GeoTex Representation（within-column height + cross-column geometric texture latent）+ GeoTex Prediction（fixed cross-observation relational memory + target-referenced historical residual updates）+ prediction-domain decoder adaptation；Occ3D-nuScenes short-term Avg 46.76 mIoU/57.97 IoU（2.33M vs GenieDrive 3.47M，+9.79%/+11.91%）、long-term 32.28/46.63；reconstruction 95.03/88.40；HTML 7 编号表/9 编号图，paper arXiv nonexclusive-distrib 1.0；code included in supplementary only，无公开 repo/data/weights；snapshot root 4 metadata files only；S7/S5 4D occupancy world-model watchlist；未实测）

更新：2026-12-19  
来源：arXiv **2611.33693v1**（提交 2026-11-25T02:58:48Z；cs.CV；无 comments/journal ref；HTML **7 编号表/9 编号图**（Tables 1–5 + A1–A2；Figures 1–5 + A1–A4）；PDF 未下载、页数未本地核验；paper **arXiv nonexclusive-distrib 1.0**（HTML 页脚 arXiv.org perpetual non-exclusive license））；7 作者 Shijun Guo、Yaming Yang、Haoran Xu、Wei Zhao†、Ziyu Guan、Cai Xu、Peixi Peng（Xidian University / Peking University；Wei Zhao 通讯，HTML 显示 `ywzhao@mail.xidian.edu.cn`）；**无公开 repo/project page/code URL**（摘要称 **Code is included in the supplementary material**；GitHub 搜索 `GeoTex occupancy forecasting` total_count 0）；**snapshot root 4 metadata files only**（无 `code/`）。

结论先行：GeoTex 是面向 **4D semantic occupancy forecasting**（Occ3D-nuScenes；200×200×16 voxel，K=18 类含 empty；4 历史帧，默认 T=6 未来帧/T=12 长期）的 occupancy world model，针对 semantic occupancy 把纹理压成离散标签后仅靠 voxel 排列区分类内形状、以及预测未充分利用 history 的问题：**GeoTex Representation（geometry-as-texture encoding）** 联合建模 **within-column height patterns + cross-column relations** 形成紧凑连续 latent（geometric-texture attention 4 heads、latent 50×50×64、stem/feature 48/96、embedding 8），以 content-dependent height unfolding + geometric interaction 恢复 3D 结构；**GeoTex Prediction** 冻结 representation，将 decoded semantic occupancy 作为 target grid 上的 textured evidence，以固定 **cross-observation relational memory**（|M|=4、|H_t|=4、每历史状态 4 samples、8 prediction heads、scene tokens 3、axial x/y factorization、ego-motion projection 12→64）在 rollout 中保留初始观测证据，并以 **target-referenced historical residual updates**（SceneAttn/Refine axial attention）融入最近 history；预测训练后 **prediction-domain decoder adaptation**（`L_adapt = L_rec + η·MSE(pred latent, encoded observed)`）仅用预测 latent 微调解码器以缓解 grid-like semantic confusion/fragmented boundaries。结果（HTML v1，**未实测**）：**Table 1 短期 1s/2s/3s Avg** GeoTex mIoU **54.54/45.99/39.76 Avg 46.76**、IoU **62.59/57.79/53.54 Avg 57.97**、FPS 47.28、params **2.33M** vs GenieDrive 50.47/41.47/35.83 Avg **42.59**、IoU 56.87/51.46/47.08 Avg **51.80**、FPS 41.38、params 3.47M；I²-World Avg 39.73/49.80（22.71M/37.04 FPS）；OccWorld 17.14/26.63、OccSora 23.07/35.01、OccLLaMA 19.93/29.17、Occ-LLM 20.99/32.52、DFIT 22.71/32.27、DOME 27.10/36.36、UniScene 30.01/33.38、COME 34.23/44.13、GAST 47.40/56.24；GAST pooled protocol GeoTex mIoU 48.93；相对 GenieDrive **+9.79% mIoU/+11.91% IoU**。**Table 2 长期 4s/5s/6s Avg** GeoTex mIoU **35.83/32.14/28.86 Avg 32.28**、IoU **49.94/46.61/43.35 Avg 46.63** vs GenieDrive 31.16/27.17/23.66 Avg **27.33**、IoU 42.81/39.00/35.60 Avg **39.14**；GAST Avg 22.05/37.23、I²-World 25.49/38.54、OccWorld 6.61/15.69、DOME 20.05/10.71、UniScene 16.15/14.26；相对增益从 4s 15.0% mIoU/16.7% IoU 增至 6s **22.0%/21.8%**；4s→6s 衰减 GeoTex **−19.45%/−13.20%** vs GenieDrive −24.07%/−16.84%。**Table 3 重建** GeoTex mIoU **95.03**/IoU **88.40**/interface 96.71/interior 99.75 vs GenieDrive 86.15/75.53/91.18/98.64、I²-World 81.22/68.30/86.88/97.34（相对 GenieDrive IoU +17.04%、interface +6.06%）。**Table 4 representation 消融**（Recon mIoU/IoU/interface/interior；Forecast mIoU/IoU）：w/o explicit geometry 84.13/76.19/89.63/99.16/43.57/53.45；w/o joint geometric interaction 91.82/85.32/94.80/99.51/44.46/55.51；Full **95.03/88.40/96.71/99.75/46.76/57.97**。**Table 5 prediction 组件消融**（1s/2s/3s/Avg mIoU；IoU）：w/o relational memory 52.00/43.47/37.34/44.27；60.65/55.46/51.27/55.79；w/o historical residual update 50.68/42.68/36.53/43.30；60.36/55.33/51.05/55.58；w/o decoder adaptation 47.72/38.87/32.85/39.81；60.72/55.89/51.61/56.07；Full 54.54/45.99/39.76/**46.76**；62.59/57.79/53.54/**57.97**。**Table A2 decoder adaptation**：I²-World 39.73→41.65、GenieDrive 39.90→40.45、GeoTex 39.81→**46.76**（IoU 56.07→57.97）。**Table A1** hyperparameters：grid 200×200×16、K=18、L=4、T=6（长期 T=12）、C_emb 8、stem/feature 48/96、latent 50×50×64、decoder 96/48/24、dilation {1,2}、memory 4、history 4、N_cell 5、scene tokens 3、8 heads、4 samples、ego 12→64、weight decay 1e-2。局限：无 dedicated Limitations section；**Appendix F Dynamic Future Ambiguity and Evaluation Limitations** 指出单一观测未来未必唯一确定车辆意图（Fig. A4 GT 直行 vs GeoTex 预测转向支路），mIoU/IoU 与单一 GT voxel overlap 对动态物体存在歧义；code 仅 supplementary，无公开 repo/权重/数据；**S7/S5 4D occupancy world-model representation/forecasting watchlist；非策略/教师；不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线；未实测**。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **GeoTex: Geometry-as-Texture Encoding and History-Grounded 4D Occupancy Forecasting** |
| arXiv/状态 | **2611.33693v1**（2026-11-25T02:58:48Z；cs.CV；无 comments/journal ref；HTML 7 编号表/9 编号图；paper arXiv nonexclusive-distrib 1.0） |
| 作者/单位 | Shijun Guo、Yaming Yang、Haoran Xu、Wei Zhao†、Ziyu Guan、Cai Xu、Peixi Peng；Xidian University/Peking University；Wei Zhao 通讯 `ywzhao@mail.xidian.edu.cn` |
| 项目/代码/许可 | 无项目页/公开 repo；摘要称 Code in supplementary material；GitHub 搜索 0；snapshot root 4 metadata files only；paper arXiv nonexclusive-distrib 1.0 |
| 方法/结果 | GeoTex Representation（geometry-as-texture）+ Prediction（relational memory/residual updates）+ decoder adaptation；Occ3D-nuScenes short-term Avg 46.76/57.97 vs GenieDrive 42.59/51.80（2.33M vs 3.47M）；long-term 32.28/46.63；reconstruction 95.03/88.40；**未实测** |

---

## 2. 方法/结果（论文 HTML v1，未实测）

- **Method**：geometry-as-texture encoding（within-column height + cross-column relation → latent）；fixed cross-observation relational memory + target-referenced historical residual updates；history-grounded forecasting；prediction-domain decoder adaptation；Occ3D-nuScenes 200×200×16/K=18/L=4/T=6。
- **Results**：short-term mIoU/IoU Avg 46.76/57.97（+9.79%/+11.91% vs GenieDrive，2.33M vs 3.47M）；long-term 32.28/46.63（4s→6s 相对增益 15.0%→22.0% mIoU）；reconstruction 95.03/88.40；ablation 全组件最佳；decoder adaptation 39.81→46.76。
- **局限**：No dedicated Limitations section；Appendix F 动态未来歧义/单一 GT overlap 局限；code supplementary-only；无 CARLA/AD policy；**未实测**。

---

## 3. 代码/许可/审计/边界

1. **代码可用性**：**无公开 repo/code/weights/data**；摘要称 Code is included in supplementary material（未提取/未审计）；GitHub 搜索 total_count 0；paper-only snapshot root **4 metadata files only**（`ABSTRACT.md`、`FACTS.json`、`SOURCE.md`、`repo_audit.json`；无 `code/`、`commits.txt`、`cpu_check_output.txt`）。
2. **CPU-only 审计（2026-12-19）**：HTML 元数据/7 编号表/9 编号图解析；无可执行代码；无 GPU/CUDA/CARLA/数据/权重下载；无 caches；`test_geotex_occupancy_contract.py` 通过。
3. **许可**：paper **arXiv nonexclusive-distrib 1.0**；无 repo/LICENSE；code supplementary-only；Occ3D-nuScenes/baselines 上游条款独立。
4. **边界**：AD 4D occupancy WM；非 AD/CARLA 策略/planner；无 CARLA0.9.15/0.9.16 B2D/fixed-rig6V/S5/LEAD；不改 S7/S5 路线。

---

## 4. 对 S7/S5 的判断

**S7/S5：4D occupancy world-model representation/forecasting watchlist；不是策略/教师。**
- 可借鉴：within-column height + cross-column geometric-texture latent；fixed cross-observation relational memory + target-referenced residual updates；prediction-domain decoder adaptation；Occ3D-nuScenes 短期/长期与 GAST pooled 协议；reconstruction interface/interior 指标与消融。
- 不可直接用于 S7/S5：仅 Occ3D-nuScenes occupancy forecasting/reconstruction；无公开 code/weights；single-GT dynamic future ambiguity；Occ3D/nuScenes 外部条款；无 CARLA/fixed-rig/S5/LEAD；**未实测**。
- **does not change AlignDrive→SparseDriveV2→HiP-AD order, SafeDriveVLA fallback, or S5 LEAD/CaRL teacher route.**

---

## 5. 校验

`experiments/ad_models/test_geotex_occupancy_contract.py` 已运行通过（CPU-only；无 GPU/权重/数据/CARLA）：
- snapshot **root 4 metadata files only**（`ABSTRACT.md`、`FACTS.json`、`SOURCE.md`、`repo_audit.json`；无 `code/`、`commits.txt`、`cpu_check_output.txt`）。
- 关键事实、Tables 1–5/A1/A2、无公开 repo/补充材料 code、paper license、未实测、路线断言通过。
