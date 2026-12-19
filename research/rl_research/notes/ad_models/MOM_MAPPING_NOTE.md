# MoM / Metric World Mapping on Maps（arXiv 2612.28885v1；UCL/Niantic Spatial/University of Oxford；以 2D 街道地图为通用几何与度量先验的单目在线定位与稠密 3D 重建：冻结 multi-view transformer + DINOv3 map-token 分支 + 跨注意力；重力对齐度量几何 + 3-DoF 地图定位 volume；pseudo-GT 融合神经地图匹配+SfM 校正 GPS；submap pose graph max-mixture/null hypothesis；KITTI ATE avg 4.32m（no LC）vs AMB3R-SLAM 13.11，stereo+LC 1.59；LaMAria Window-AUC Full 97.2/ATE 2.07m；Oxford day/night avg ATE 0.89/1.03 与 1.14/1.47m；单 H100 10–14 FPS/18GB；12 表/9 图，paper arXiv nonexclusive-distrib 1.0；项目页 HTTP 200 无代码，GitHub 搜索 0，snapshot 4 metadata files only；S7/S5 地图先验定位/建图 watchlist；未实测）

更新：2026-12-19  
来源：arXiv **2612.28885v1**（提交 2026-12-17；cs.CV 主类 + cs.RO；comments **Project page: this https URL**；无 journal ref；HTML **12 表/9 图**（Tables 1–12；Figures 1–9）；PDF 未下载、页数未本地核验；paper **arXiv nonexclusive-distrib 1.0**）；8 作者 Hengyi Wang、Leonard Bruns、Axel Barroso-Laguna、Alan Savio Paul、Shuai Chen、Tommaso Cavallari、Victor Adrian Prisacariu、Eric Brachmann（University College London；Niantic Spatial；University of Oxford；HTML 未打印个人邮箱）；项目页 **https://nianticspatial.github.io/mom** HTTP 200（标题、arXiv/PDF、BibTeX、视频/world tour，**无 code/weights/data 链接**）；2026-12-19 GitHub 精确标题/`Metric World Mapping on Maps`/`nianticspatial mom` 搜索 **total_count 0**；snapshot **4 元数据文件**（`ABSTRACT.md`、`FACTS.json`、`SOURCE.md`、`repo_audit.json`；无 `code/`、`cpu_check_output.txt`、`commits.txt`）；无权重/数据下载。

结论先行：大规模单目 SLAM 缺少 loop closure 时累积漂移与尺度歧义，而预建 3D 地图定位又难以扩展。**MoM** 用 **2D 街道地图**（标准清晰度矢量/栅格地图）作为通用几何与度量先验：冻结的 multi-view transformer 几何编码器/解码器 + 可训练 **DINOv3 map-token 分支**，在选定 decoder 层以逐帧 cross-attention 交换几何/地图 token（`Lin_0` 零初始化），将视觉观测写入地图 token 用于定位，同时把地图结构先验写回几何 decoder；geometry decoder 后两个轻量 MLP head 预测重力方向与 log metric scale；地图定位由 alternating attention map decoder + DPT head 输出每像素位置 logits 和每 patch/yaw bin 朝向 logits，形成 3-DoF 地图定位 volume；推理时融合独立每帧 **neural map matching head** 的锐化 volume 与多视图 volume。训练：**pseudo-GT pipeline** 融合 neural map matching 与 SfM 相对位姿以校正消费级 GPS 多路径误差；训练混合 Mapillary MPSD/MGL（AutoCompass pseudo-GT + geo/depth/completeness 过滤）、survey-grade Mapillary Metropolis 与 **CARLA 0.9.15 合成数据**（Town01–05 + Town10HD，3,000 scenes/150k frames；2D 地图栅格由 OpenDRIVE 与资产语义合成；完美 geo-reference/metric depth）。大规模在线建图：**submap-based pose graph optimization**；submap 内以预测的重力对齐度量相对位姿融合多帧地图定位 volume；地图约束用 **max-mixture + null hypothesis**，可在无信息/歧义定位时拒绝地图约束或选其它候选峰；并可扩展 stereo（融合 volume + 三角化特征重投影 + 在线全局视差偏移标定）、IMU（融合重力，降低高度漂移）、GPS（按精度加权的 unary factor）。评测：**KITTI**（11 seq 00–10，mono/stereo，有/无 loop closure，ATE；seq-03 geo-ref 由公开 survey 数据配准）、**LaMAria**（Window-AUC @100m/200m/500m/1km/Full + mean ATE Sim3/SE3，含 IMU/GPS/stereo 变体）、**Oxford Day and Night**（Bod/HBA/Keb/Obs，昼夜 Sim3/SE3 ATE）、KITTI metric depth、geo-referencing/map localization vs AutoCompass、训练标签消融与 mapping 消融、单 H100 runtime。结果（论文 HTML v1，**未实测**）：**Table 1 KITTI ATE** Ours mono no LC **Avg 4.32m（Sim3）** vs AMB3R-SLAM 13.11、VidMap 31.22、LoGeR 18.65、LingBot-Map 28.63、DA3-Long 16.83（SE3 8.61）；Ours+LC **3.32**（SE3 7.62；文本称相对 AMB3R-SLAM 降 70%）；stereo 2.73、stereo+LC **1.59**（SE3 1.71）。**Table 2 LaMAria** Ours Window-AUC 100m/200m/500m/1km/Full **88.1/91.1/94.8/96.5/97.2**、ATE **2.07/2.08**；+IMU 88.1/91.2/95.1/97.0/97.7、1.78/1.79；+GPS 89.4/92.2/95.5/97.0/97.5、1.85/1.87；stereo 90.5/92.7/95.4/96.9/97.4、1.85/1.87；+GPS+IMU 89.4/92.3/95.9/97.5/97.9、1.54/1.56；stereo+GPS+IMU **91.1/93.4/96.2/97.6/98.1、1.43/1.44** vs VidMap 84.2/78.1/67.3/58.8/54.2/ATE 44.13、AMB3R-SLAM 77.7/71.9/60.2/50.0/47.0/42.73、ORB-SLAM3 38.2/26.9/14.9/11.7/10.2/114.22。**Table 3 Oxford Day/Night** Day Ours avg **0.89/1.03**、Night **1.14/1.47** vs VidMap day 1.44/night 3.59、AMB3R day 1.90/night 2.88、LingBot-Map 7.47/12.28。**Table 4 KITTI metric depth**（point Rel/d1.03/d1.10/d1.25；absolute）：Ours **7.35/45.1/82.9/92.8** 与 **8.21/36.6/77.7/92.3**；VGGT-Ω 11.07/11.1/61.4/91.2 与 12.77/16.1/49.4/87.3；AMB3R 12.83/8.3/51.7/90.5；DA3 16.44/2.1/26.0/78.2。**Table 5 geo-referencing**（unaligned）KITTI Ours 2D ATE **10.75m**、position R@1/3/5 33.4/84.8/92.2、yaw 83.6/98.3/98.5 vs AutoCompass+VGGT-Ω 184.80、18.9/63.0/71.1、54.6/75.7/78.6；LaMAria Ours **1.63m** vs 2.16。**Table 6 pseudo-GT 消融**（LaMAria map localization recall R@1m/R@1°：per-frame/fusion pred/fusion GT）：raw GT 30.1/37.0、42.7/44.5、52.1/48.2 vs Ours **38.4/40.2、52.7/48.8、65.0/55.6**。**Table 7 mapping 消融**：Ours 2.07/2.08m vs w/o E_map 22.19/37.57、w/o scale head 80.04/146.35、w/o null 2.77/2.81、w/o top-5 2.53/2.54、w/o max-mixture 19.51/20.48。运行时单 H100 **10–14 FPS**，峰值 18GB。局限：长距离无特征道路（2D 地图约束有限，可加 GNSS）；无 loop closure 时仍有垂直漂移（未来 DEM）；地图定位歧义需 max-mixture/null 多假设；训练依赖 Mapillary/CARLA 合成；无公开代码/权重/数据；CARLA 0.9.15 仅用于合成训练数据而非闭环评测；无 GPU/CARLA/数据运行；**未实测**。**S7/S5 2D 地图先验定位/建图/map localization/pseudo-GT watchlist；非策略/教师；不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线**。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **MoM: Metric World Mapping on Maps** |
| arXiv/状态 | **2612.28885v1**（2026-12-17；cs.CV 主类+cs.RO；comments Project page；HTML **12 表/9 图**；PDF 未下载；paper **arXiv nonexclusive-distrib 1.0**） |
| 作者/单位 | Hengyi Wang、Leonard Bruns、Axel Barroso-Laguna、Alan Savio Paul、Shuai Chen、Tommaso Cavallari、Victor Adrian Prisacariu、Eric Brachmann — University College London / Niantic Spatial / University of Oxford |
| 项目/代码/许可 | 项目页 `https://nianticspatial.github.io/mom` HTTP 200 但无代码/权重/数据链接；GitHub 搜索 0；snapshot 4 metadata files only；paper arXiv nonexclusive-distrib 1.0；外部 CARLA 0.9.15/Mapillary/KITTI/LaMAria/Oxford/VGGT/DINOv3 各自条款未下载 |
| 方法/评测 | 2D 街道地图先验单目定位建图；冻结 multi-view transformer + DINOv3 map token/cross-attn；pseudo-GT + max-mixture/null submap pose graph；KITTI/LaMAria/Oxford Day-Night；**未实测** |

---

## 2. 方法/结果（论文 HTML v1，**未实测**）

- **Model**：冻结 multi-view transformer + DINOv3 map tokenizer；decoder 层 frame-wise CA（zero-init）；gravity/log-scale MLP heads；map decoder alternating attention + DPT head；neural map matching head 推理融合。
- **Data/training**：Mapillary MPSD/MGL + Metropolis + **CARLA 0.9.15**（Town01–05/Town10HD，3,000 scenes/150k frames）；pseudo-GT 融合 map matching+SfM 校正 GPS。Online mapping：submap pose graph + max-mixture/null。
- **Results**：见上 Table 1–7；KITTI ATE 4.32m no LC/3.32 with LC/1.59 stereo+LC；LaMAria ATE 2.07m/Window-AUC Full 97.2；Oxford Day/Night avg 0.89/1.03 与 1.14/1.47；metric depth δ1.03 45.1；geo-ref 2D ATE 10.75；单 H100 10–14 FPS/18GB。
- **局限**：无特征长直路、无 LC 垂直漂移、地图歧义、Mapillary/CARLA 训练依赖、无代码/权重/数据；CARLA 0.9.15 仅合成训练非闭环评测；**未实测**。

---

## 3. 代码/许可/审计/边界

1. **代码可用性**：无公开 repo；项目页 HTTP 200 无 code 链接；GitHub 搜索 0；snapshot 4 metadata files。
2. **许可**：paper **arXiv nonexclusive-distrib 1.0**；无 repo/LICENSE；外部 CARLA 0.9.15/Mapillary/KITTI/LaMAria/Oxford/VGGT/DINOv3 各自条款未下载。
3. **CPU-only 审计（2026-12-19）**：abs/HTML 12 表/9 图 + 项目页 200；无代码可执行；无 KITTI/LaMAria/Oxford/Mapillary/CARLA/PyTorch/GPU/CUDA 运行；无 caches；`test_mom_mapping_contract.py` 通过。
4. **边界**：仅单目/视觉定位建图研究；CARLA 0.9.15 仅训练数据生成、无 CARLA0.9.15/0.9.16/B2D/fixed-rig6V/S5/LEAD 闭环；不改 S7/S5 路线。

---

## 4. 对 S7/S5 的判断

**S7/S5：2D 街道地图先验度量定位、map localization volume、neural map matching 融合、pseudo-GT 校正 GPS 与 max-mixture/null submap pose graph watchlist；不是策略/教师。**
- 可借鉴：把 2D 矢量/栅格地图作为 metric/geometric prior；gravity-aligned metric geometry + 3-DoF 地图定位 volume；推理时 map matching head 与多视图 volume 融合；pseudo-GT 校正 GPS；submap pose graph + null hypothesis 处理歧义；IMU/stereo/GPS 扩展；单 H100 10–14 FPS/18GB 数据点。
- 不可直接用于 S7/S5：仅离线 KITTI/LaMAria/Oxford 单目/立体定位建图（无规划/CARLA 闭环）；需大规模 Mapillary/CARLA 0.9.15 合成数据与冻结 VGGT/DINOv3；无公开代码/权重；CARLA 0.9.15 仅训练数据；无固定 rig 6V+5 radar/S5/LEAD；**未实测**。
- **does not change AlignDrive→SparseDriveV2→HiP-AD order, SafeDriveVLA fallback, or S5 LEAD/CaRL teacher route.**

---

## 5. 校验

`experiments/ad_models/test_mom_mapping_contract.py` 已运行通过（CPU-only；无 GPU/权重/数据/CARLA）：
- snapshot **4 元数据文件**（`ABSTRACT.md`、`FACTS.json`、`SOURCE.md`、`repo_audit.json`）；无 `code/`、`cpu_check_output.txt`、`commits.txt`；无 caches。
- 关键事实、数值、无代码审计、未实测、S7/S5 路线断言通过。
