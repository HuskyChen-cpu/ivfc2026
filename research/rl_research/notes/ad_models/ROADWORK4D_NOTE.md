# ROADWork4D / Dash2Sim：野外行车记录仪视频构建施工区 4D 驾驶日志与闭环基准（CMU/NEC Labs America/MIT/UC San Diego；4,244 场景/17 城/724.5km，ROADWork4D-CL 2,201 经 nuPlan+OSM 非反应回放验证；E2E 4,244=3,732+512，OneVL ADE 1.390→0.808、横向误差 −65%；paper arXiv nonexclusive-distrib 1.0；GitHub anuragxel/roadwork4d-dataset MIT/数据 ODC-By 1.0 commit 3a532b5... curated snapshot 43 文件/1,510,111B；S5 施工区数据集/环境 watchlist）

更新：2026-12-17  
来源：arXiv **2606.07366** v2（v1 2026-06-05 / **v2 2026-11-30**；cs.CV；no comments；no journal ref；HTML v2 **15 编号表/32 图**；PDF 未下载、页数未本地核验；paper **arXiv nonexclusive-distrib 1.0**）；作者 Anurag Ghosh、Francesco Pittaluga、Khiem Vuong、Angela Chen、Juan Alvarez-Padilla、Manmohan Chandraker、Srinivasa Narasimhan（Carnegie Mellon University / NEC Labs America / MIT / UC San Diego）；项目页 https://www.cs.cmu.edu/~dash2sim/ ；代码/数据工具 **anuragxel/roadwork4d-dataset** main commit **`3a532b5a7427cf7d35e789e7968773b52bf30e46`**（2026-12-07T22:15:10Z；Code MIT；tree 48 entries/44 blobs/32,880,296B raw；curated snapshot 6 根文件+`code/` 43 文件/1,510,111B（25 Python/6,649 行；11 YAML/1 YML/1 TOML/1 MD/2 TXT/2 no-ext）；排除 1 GIF blob/31,370,185B；HF 数据集 `anuragxel/roadwork4d-dataset` 未下载/核验，README 称数据 ODC-By 1.0 且可能数百 GB）。

结论先行：**Dash2Sim** 用街景（Google Street View）影像作几何锚点，把野外单目行车记录仪视频恢复成**米制、地理配准的 4D 驾驶日志**（轨迹/深度/3D 跟踪/车道/OSM 地图），得到 **ROADWork4D**：4,244 个施工区场景、17 个美国城市、724.5 km、633,404 帧@5Hz、142,863 条 3D 轨迹（2.74M boxes）。其中 2,201 场景通过 **nuPlan 闭环接口 + OpenStreetMap + IDM 反应体** 的非反应日志回放验证（channel-insensitive score>90）成为 **ROADWork4D-CL**。在 CL 上规则/混合规划器（PDM-Closed 53.0、Pluto Hybrid 57.5）远超学习规划器（PlanTF 17.7、Diffusion Planner 24.0），通道敏感度是主要瓶颈；在 E2E 上微调 OneVL 使 ADE 1.390→0.808、FDE 3.326→2.034、横向误差 0.31→0.11m（−65%）；Dash2Sim 深度使 OmniRe 渲染 CLIP-FID −19%。局限：单前视、nuPlan privileged 闭环 + OSM SD 地图/IDM、非 CARLA/B2D、无固定 rig 6V/LiDAR，**S5 施工区数据集/环境参考 watchlist**，不是 S7 模型或 S5 教师。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **Dash2Sim: Driving Simulation from the in-the-wild Dashcam Videos in Work Zones**（v1 HTML 标题为 "Dash2Sim: Closed-Loop Driving Simulation from the in-the-wild Dashcam Videos"） |
| arXiv/状态 | **2606.07366** v2（v1 2026-06-05 / v2 2026-11-30；cs.CV；no comments；no journal ref；HTML v2 15 编号表/32 图；PDF 未下载；paper arXiv nonexclusive-distrib 1.0） |
| 作者/单位 | Anurag Ghosh、Francesco Pittaluga、Khiem Vuong、Angela Chen、Juan Alvarez-Padilla、Manmohan Chandraker、Srinivasa Narasimhan（CMU / NEC Labs America / MIT / UC San Diego） |
| 代码/许可 | GitHub `anuragxel/roadwork4d-dataset` main commit `3a532b5a7427cf7d35e789e7968773b52bf30e46`（2026-12-07T22:15:10Z；created 2026-09-24T17:56:03Z；pushed 2026-12-07T22:15:18Z；API size 113,369KB；23 stars/4 forks；**Code MIT** LICENSE 1,069B；README 称数据 **ODC-By 1.0**；tree 48 entries/44 blobs/32,880,296B raw；curated snapshot 6 根文件+code/ 43 文件/1,510,111B（25 Python/6,649 行；11 YAML scenario_filters/1 YML environment/1 TOML pyproject/1 MD/2 TXT/2 no-ext=LICENSE+.gitignore）；排除 1 GIF blob/31,370,185B `assets/roadwork4d-banner.gif`；HF 数据集未下载/核验；无模型权重） |
| 方法/数据 | Dash2Sim 街景锚定 SfM + 语义/跟踪/深度/3D lifting；ROADWork4D 4,244 场景/17 城/724.5km/35.2h/633,404 帧@5Hz/276.3M SfM 点/142,863 轨迹（65.0k 动态+77.9k 静态）/2.74M boxes/11 类；CL 2,201 经 nuPlan 接口+OSM 地图+IDM 非反应回放验证；E2E 4,244=3,732 train+512 held-out；CL 2,201=1,689 train+512 test；E2E-Only 2,043 |
| 代码/数据接口 | `conventions.py`（坐标系/四元数 WXYZ/11 类/5-10-30Hz/内参）；`reader.py`（`Snippet` 懒加载：ego trajectory、future_xy/future_poses、boxes_at、lanes、buildings、depth、sfm_points3D、tracking_2d、osm）；11 个 `scenario_filters` YAML token 列表；`snippets.txt` 4,244；scripts/viz；**无模型/训练代码** |

---

## 2. 方法/结果（论文 HTML v2/README，未实测）

- **4D 日志恢复**：单目行车记录仪视频 + 邻近 Street View 全景（EigenPlaces/FAISS 检索、SuperPoint+LightGlue、Global SfM、与街景位姿相似变换对齐米制/经纬度；路面 ground plane）；语义/2D tracking/深度/3D lifting（长尾施工物 exemplar mining + SAM3）；4,244 场景来自 4,375 个 ROADWork 源视频（131 个 SfM 失败）。数据率：frames/depth/tracks 5Hz、ego trajectory 10Hz、原始视频 30Hz；类别 11（vehicle/pedestrian + 9 类施工静态物：cone/drum/barricade/barrier/vertical panel/tubular marker/arrow board/TTC sign/TTC message board）。
- **闭环验证/基准**：以非反应 IDM agents 回放记录 ego 轨迹，在 **nuPlan privileged-planning 接口 + OpenStreetMap 地图** 下打分；channel-insensitive replay >90 的 2,201 场景组成 ROADWork4D-CL。**不是 CARLA/Bench2Drive**；地图为 OSM SD map，反应体为规则 IDM。
- **划分**：ROADWork4D-E2E 全部 4,244 = 3,732 训练 + 512 held-out；ROADWork4D-CL 2,201 = 1,689 训练 + 同 512 测试；E2E-Only 2,043；E2E 训练=CL 1,689 + E2E-Only 2,043。repo `scenario_filters` token 计数已 CPU 验证：all 4,244 / clean 2,201 / clean_train 1,689 / clean_500 512 / clean_50 50 / 1-17city 371/880/1,159/1,524/1,689 / debug10 10。
- **环境/依赖**：Python≥3.10，core numpy≥1.23/scipy≥1.10；可选 h5py/hdf5plugin/opencv/pillow/av/shapely/networkx/matplotlib/pycocotools/rerun-sdk/tqdm；系统 ffmpeg；闭环需 nuPlan + OSM + IDM（未安装）；论文 E2E 用 OneVL LoRA rank16 2 epochs，Text-CoT 用 Qwen3-VL-30B-A3B-Instruct 生成 trace。

| 结果（未实测） | 数值/内容 | 说明 |
|---|---|---|
| 数据集（Table A.1/正文） | 4,244 场景、17 城、724.5 km、35.2h、633,404 帧@5Hz、276.3M SfM 点、142,863 轨迹（65.0k/77.9k）、2.74M boxes；4,244=3,732+512，CL 2,201=1,689+512，E2E-Only 2,043 | repo filters 计数一致 |
| 几何/深度（Table 2/3/C.1） | nuScenes-mini：无街景 recon 43%/scale 1.5708*/ATE .070m*，coarse GPS 100%/1.6102/.084/4.010；Ours 100%/**1.0024**/.084/.107。深度 512-scene eval：MapAnything .162/7.74/82.98/61.45/37.83；VGGT .148/7.86/82.77/62.15/39.20；VGGT-Ω .113/6.66/88.69/73.00/51.18；**Dash2Sim MP-SfM .072/5.83/93.71/88.53/79.18**。LiDAR 中位误差 25.4cm@10m/26.2cm@20m | AbsRel/RMSE/δ1/δ0.5/δ0.25 |
| CL 闭环（Table 4，Score/Coll.%，CLS-NR 与 CLS-R） | PlanTF 17.7/4.3、18.0/4.3；Diffusion Planner 24.0/51.8、31.3/39.1；Pluto 32.7/10.5、40.3/6.8；**PDM-Closed 53.0/2.2、53.7/1.8**；**Pluto Hybrid 57.5/4.7、59.7/1.6** | 学习规划器弱，规则/混合强 |
| 通道敏感度（Table 5/B.2） | channel-sensitive vs insensitive Score/DAC Fail%：PlanTF 17.7/18.0 vs 22.9/5.3；Diffusion Planner 24.0/30.9 vs 30.9/9.2；Pluto 32.7/23.4 vs 43.0/4.3；PDM-Closed 53.0/27.3 vs 57.4/9.4；Pluto Hybrid 57.5/17.8 vs **68.8/1.2**；objects-only PDM-Closed 56.4/0.6、Pluto Hybrid 62.2/0.8 | 施工区 layout 主要难点 |
| E2E（Table 6，OneVL 512 held-out，3,732 训练） | Answer-Only ADE **1.390→0.808**、FDE **3.326→2.034**；Text-CoT 1.547→.824/3.646→2.046；Latent-CoT 1.525→.804/3.597→2.028；数据：CL .827/2.090、E2E-Only .847/2.146、E2E **.808/2.034** | 横向误差 .31→.11m（−65%）、heading ~3×；单城 ADE→.943 改善 15/16 城，10 城 .824 后平台 |
| NVS/生成（Table 7/B.3） | OmniRe 22.21/.769/.269/104.1/18.5/.090/.120 vs OmniRe+Ours 22.42(+.9%)/.777(+1.0%)/.232(−14%)/89.7(−14%)/14.9(−19%)/.081(−10%)/.101(−16%)；full-split cFID 7.2→5.9（−18%）、LPIPS .208→.170（−18%）；§4.4 相机控制生成（ego camera/他车视角）为定性 | cFID/CLIP-FID −19% |
| 局限 | 单前视单目、重建/物体/agent/OSM 地图误差；nuPlan privileged 闭环 + OSM SD 地图 + IDM 规则反应体（无让行谈判/激进并线/旗手服从）；无红绿灯/信号恢复；EKF 恒速 agent tracks；无真实路测；**无 CARLA0.9.16/B2D0.0.4/fixed-rig 6V/LiDAR/radar/S5 runtime/LEAD**；数据集未下载；paper nonexclusive vs repo MIT + README ODC-By 1.0 数据 | 未实测 |

---

## 3. 代码级审计/许可/边界

1. **可用性/许可**：GitHub `anuragxel/roadwork4d-dataset` main commit `3a532b5a7427cf7d35e789e7968773b52bf30e46`（2026-12-07T22:15:10Z；created 2026-09-24；API size 113,369KB；23 stars/4 forks；Code MIT LICENSE 1,069B；README 称数据 ODC-By 1.0；tree 48 entries/44 blobs/32,880,296B raw）；curated snapshot 6 根文件+`code/` 43 文件/1,510,111B（25 Python/6,649 行；11 YAML scenario_filters/1 YML environment/1 TOML pyproject/1 MD README/2 TXT requirements+snippets/2 no-ext=LICENSE+.gitignore）；排除 1 GIF/31,370,185B `assets/roadwork4d-banner.gif`。无 dataset/视频/深度/SfM/OSM/权重；HF `anuragxel/roadwork4d-dataset` 未下载/验证。
2. **代码级检查**：25 Python AST 通过；12 YAML `safe_load`（11 scenario_filters + environment.yml）；`pyproject.toml` tomllib（name roadwork4d 1.0.0/MIT/numpy/scipy/dataset URL）；`conventions`/`reader` import 通过；验证 `snippets.txt` 4,244 与 all filter 集合一致；11 个 filter token 数、clean⊆all、clean500⊆clean、clean50⊆clean500、clean_train==train_17city、train17 与 clean500 不相交、并集==clean、all−clean500=3,732、all−clean=2,043、城市子集⊆17city；11 类 taxonomy/alias Person、FPS 5/10/30、相机高度 1.5m、K_matrix、四元数 wxyz↔xyzw 往返、snippet 名称解析（San Antonio/Los Angeles）、Snippet 方法存在性。**未下载数据、未跑 nuPlan/OSM/ffmpeg/GPU/CARLA**；无 `__pycache__`/`.pyc`。
3. **边界**：ROADWork4D 是施工区野外 dashcam 4D 日志/数据集与**privileged** 闭环基准（nuPlan 接口+OSM+IDM），不是 CARLA/B2D 环境或传感器级仿真器；单前视无 fixed-rig 6V/LiDAR/radar；闭环保留“GT 感知+地图”特权输入、不评估感知失败；数据未下载，无模型训练/权重；paper arXiv nonexclusive-distrib 1.0 与 repo MIT 代码/README ODC-By 1.0 数据分离，数据许可未独立核验。

---

## 4. 对 S7/S5 的判断

**S5：施工区数据集/环境/元数据参考 watchlist（优先级参考），不是 S5 runtime/教师；S7 非候选。**
- 可借鉴：① **17 城 4,244 施工区场景/2,201 CL 场景/512 held-out token** 可作 S5 施工区长尾数据设计、路线/场景筛选与 benchmark 参考；② **9 类施工静态物 taxonomy**（cone/drum/barricade/barrier/vertical panel/tubular marker/arrow board/TTC sign/TTC message board）与 `scenario_filters` 子集划分方法；③ **非反应日志回放验证/通道敏感度 CLS-NR vs CLS-R** 评测思路（施工区临时通道/改道使合法驾驶被判离路，需 channel-insensitive 评测）；④ `reader.py` 坐标/四元数 WXYZ/10Hz ego/5Hz frames 约定；⑤ 结果提示学习规划器在施工区弱、规则/混合强、横向定位是主要难点。
- 不可直接用于 S7/S5：单前视单目 dashcam（无 6V/LiDAR/radar、无固定 rig）；nuPlan privileged 闭环 + OSM 地图 + IDM 规则反应体，非 CARLA0.9.16/B2D0.0.4；仅 privileged 规划（GT 感知/地图），不是 sensor-only 策略或 S5 runtime；无 `active_scenarios`/`ConstructionObstacle`/`InvadingTurn`/`LEAD` 集成；数据集 HF 未下载/核验（可能数百 GB），无模型/权重。**不改变 S7 AlignDrive→SparseDriveV2→HiP-AD 顺序、SafeDriveVLA fallback 或 S5 LEAD/CaRL 教师路线。**

---

## 5. CPU-only 校验

`experiments/ad_models/test_roadwork4d_contract.py` 已运行通过（CPU-only，读 snapshot/论文/元数据并导入无数据集 reader，无 GPU/权重/数据/模型）：
- 25 Python AST、12 YAML safe_load、tomllib、conventions/reader import、scenario token 计数/集合关系、11 类/FPS/四元数/snippet 解析通过；无 `__pycache__`/`.pyc`。
- 事实文件：`repos/ad_models/roadwork4d/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md,commits.txt,cpu_check_output.txt}` + `code/`（43 文件/1,510,111B；`cpu_check_output.txt` 与测试 stdout 一致）。

---

## 6. 证明了什么 / 没证明什么

### 证明

- arXiv 2606.07366 v1 2026-06-05 / v2 2026-11-30、cs.CV、HTML v2 15 编号表/32 图、paper arXiv nonexclusive-distrib 1.0、7 作者/4 单位、v1→v2 标题/实验变化；
- GitHub `anuragxel/roadwork4d-dataset` main commit `3a532b5...`、Code MIT（1,069B）+ README ODC-By 1.0 数据、tree 48 entries/44 blobs/32,880,296B、curated snapshot 43 文件/1,510,111B（25 Python/6,649 行）、排除 1 GIF/31,370,185B；数据集未下载；
- 数据/划分/token 计数（4,244/2,201/1,689/512/50/3,732/2,043）、metadata 集合关系、reader conventions、Table 2–7 数值与局限；25 Python AST/12 YAML/tomllib/import 通过；未实测。

### 没证明

- HF 数据集下载/加载、视频/深度/SfM/OSM 真实解析、nuPlan/OSM/IDM 闭环运行、OneVL 微调/推理、Qwen trace 生成、OmniRe 训练/渲染、生成合成 demo、Tables 1–7/B/C 复现；CARLA0.9.16/B2D0.0.4/fixed-rig 6V/LiDAR/radar/S5 runtime/LEAD 迁移。**未实测**。
