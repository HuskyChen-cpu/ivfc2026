# WZDrive：人机在环驾驶模拟器施工区轨迹预测数据集/基准（NYU；WZDrive-Data 1,183 施工区片段/33 驾驶员/26,892 窗口≈3.7h；DualSense CARLA–SUMO 共仿真 + VR 工人；6 场景 S1–S6；2s 观测→5s 未来 @5Hz；WZDrive 六阶段训练 Phase A→Phase B→ProgressFix→HeadOnly→Direct-K6→AnchorCal；K=6 minADE 1.094m/minFDE 2.115m；paper CC BY 4.0；GitHub shuo9898-zs/WZDrive commit 4baade26... 无根 LICENSE、curated snapshot 140 文件/935,588B；S5 施工区人机在环数据集/轨迹预测基准 watchlist）

更新：2026-12-17  
来源：arXiv **2610.12747v1**（2026-10-08；cs.RO 主类+cs.AI/cs.LG；no comments/journal ref；HTML **4 编号表/4 图**；PDF 未下载、页数未本地核验；paper **CC BY 4.0**）；作者 Shuo Zhang*、Aman Sunesh*、Semiha Ergan、Kaan Ozbay（New York University, New York City, NY, USA；* 共同一作）；项目页 `https://shuo9898-zs.github.io/wzdrive/`；代码 GitHub **`shuo9898-zs/WZDrive`** main 最新 commit **`4baade26aa3c3ca16431bef050eee38fb34e8786`**（2026-12-10T17:13:59Z "Refresh WZDrive release docs and add an agent skill"；created 2026-09-15T22:48:37Z；pushed 2026-12-10T17:14:58Z；API size 20,145KB；0 stars/0 forks；**无根 LICENSE**/API None；tree **801 entries/652 blobs/30,116,267B raw**）；curated snapshot 6 根文件+`code/` **140 curated project/core 文件/935,588B**（121 Python/34,269 行；6 YAML、4 MD、1 TOML、1 TXT、1 JSON、6 no-ext=5 LICENSE + .gitignore）；排除 512 blobs/29,180,679B（297 baseline/其他 Python 2,080,464B、86 JPG 17,878,039B、40 PNG 1,392,460B、**18 PT 训练子集张量 7,385,841B**、13 MD、12 YAML、7 TXT、13 CPP/CU/H、4 SH、4 JSON、3 YML/SVG/CSV、2 TOML、7 no-ext；vendored baseline 代码除 5 个 LICENSE 外未纳入）；Hugging Face 数据集 `shuoz/WZDrive` 与 checkpoints `shuoz/WZDrive-checkpoints` 未下载/未验证（本机 HF 连接失败）；相关早期非官方 repo `Aman-Sunesh/vr-workzone-trajectory-prediction` commit `1eec89fa04af2f61ff8ee1e83cbe22d54102fab4`（2026-06-29；31 blobs/60,336,823B；无 LICENSE/README）仅记录；未跑 GPU/torch/模型/数据/checkpoint（**未实测**）。

结论先行：城市道路施工区（roadway work zones）中车道布局与连通性临时改变、施工人员与周边车辆交互复杂，自车未来轨迹更难预测，且缺少专用数据与系统评测。**WZDrive-Data** 用 **DualSense 人机在环平台**（CARLA–SUMO 共仿真 + Logitech G923 方向盘/踏板 + 眼动 + 场景感知 + VR 控制工人）采集 **1,183 个施工区驾驶片段、33 名有效驾驶员**（招募 34 人，1 人传感器断连剔除；18–34 岁，均值 25.94/SD 3.42，驾驶经验中位 5.0 年；IRB 批准），覆盖 **3 种施工区布局、6 种场景条件**（S1 标准封道对照、S2 无前置警告标志、S3 雨天、S4 弯道、S5 夜间、S6 卡车参与；S1 8m 锥桶施工区+上游 8m 警告牌；每图 4–6 辆 SUMO 控制 IDM 背景车，S6 全为卡车），**26,892 个重叠预测窗口≈3.7h**，**5Hz，2s 观测（10 帧）→5s 未来（25 个 0.2s 位置）**；模态含自车运动、驾驶员控制、眼动（10Hz 对齐 5Hz）、周边车辆、VR 工人姿态、前视 RGB/语义分割/驾驶界面截图 10Hz、车道几何/连通性向量图、施工区几何/工人动画。模型 **WZDrive** 使用模态专用编码器+运动/控制学习加权融合，**六阶段训练**：Phase A 多模态预训练（重建/对比/拓扑/路线覆盖/行驶距离）→ Phase B 监督轨迹（轨迹+终点损失及路线/排序/一致性/refinement 辅助）→ ProgressFix 路线进度细化 → HeadOnly 每步行驶增量修正（25 步）→ Direct-K6 直接六候选轨迹解码器（轨迹/终点/候选打分/运动先验/路线多样性损失）→ **AnchorCal 时间位置校准**（冻结 Direct-K6，在 decoder 特征上接校准头预测 1/3/5s 纵横向位置修正，线性插值到 25 步并加到原预测）。评测 Set1 按驾驶员划分 27 train 驾驶员/P14,P20,P34 val/P2,P12,P31 test，**22,540/2,119/2,233** 窗口；另设驾驶员不交叠 Set2/Set3。结果（论文 HTML/项目页，未实测）：**Table 2 K=1 ADE/FDE(m)** Stay Ego 21.635/42.053、CV Ego 7.237/16.896、LSTM Ego+control+WZ 2.988/7.513、Transformer Ego+control+WZ 2.876/7.284、GRU Ego+control+WZ+lane 2.860/7.320；**Table 3 K=6 无 WZ→有 WZ minADE6/minFDE6(m)**：PGP 1.286/2.749→1.260（−2.02%）/2.742（−0.25%）、MTR 1.317/2.660→1.299（−1.37%）/2.567（−3.50%）、Forecast-MAE 1.373/2.650→1.264（−7.94%）/2.475（−6.60%）、LAformer 1.204/2.662→1.179（−2.08%）/2.550（−4.21%）、DeMo 1.514/2.436→1.281（−15.39%）/2.462（+1.07%）、RouteFormer 2.106/4.023→2.050（−2.65%）/3.847（−4.38%）、MM-GRU 1.234/2.682→1.124（−8.91%）/2.242（−16.41%），**WZDrive 1.094±0.022（−7.18%，相对有 WZ 的 LAformer）/2.115±0.082（−13.18%，相对无 WZ 的 DeMo）**（3 seeds 均值±SD）。**Table 4 消融**：Set1 full 1.103/2.119、无 gaze 1.108/2.116、无驾驶控制 1.293/2.419、无 WZ/工人 1.187/2.390；分阶段 Set1/Set2/Set3：Phase B 1.572/3.692, 1.900/4.156, 1.989/4.133；ProgressFix 1.621/3.827, 1.910/4.207, 1.981/4.377；HeadOnly 1.591/3.614, 1.913/4.169, 2.001/4.341；Direct-K6 1.148/2.244, 1.418/2.749, 1.530/2.801；**AnchorCal 1.094/2.115, 1.345/2.539, 1.496/2.809**。审计/边界：`test_wzdrive_contract.py` 通过；CPU-only：121 Python AST 通过（UTF-8-BOM 解码；4 个 BOM 文件：`pretraining/topology_targets.py`、`losses/road_compliance.py`、`data/targets.py`、`scripts/train_pipeline.py`）、6 YAML `safe_load`、1 JSON、`pyproject.toml` tomllib；静态核对 README/pyproject/requirements/`wz.yaml`/`smoke_test.py` shape `(1,6,25,2)`/`run.py`/docs REPRODUCIBILITY+BASELINES/SKILL/sample manifest P10/train_pipeline AnchorCal/5 个嵌套 LICENSE（LAformer/MTR/QCNet Apache-2.0；PGP/RouteFormer MIT）；`torch` 缺失，未运行 `smoke_test.py`；无 `__pycache__`/`.pyc`；无 GPU/CUDA/权重/数据运行。局限：仅人机在环模拟器数据（CARLA–SUMO 共仿真，非真实道路施工区驾驶）；33 名 18–34 岁驾驶员、单一机构、3 布局/6 场景；仅 2s→5s 自车轨迹预测（无闭环控制/规划/3D 感知/6V/LiDAR/雷达/fixed-rig），gaze 消融收益有限（无 gaze minFDE 略好）；驾驶员分组绝对误差有差异；官方 repo **无根 LICENSE**，vendored baseline 许可混合且 DeMo/Forecast-MAE 无独立 LICENSE 文件；HF 数据/checkpoints 未下载/验证；GitHub 18 个 PT 样本/图片/baseline 代码均排除；无 CARLA0.9.16/B2D0.0.4/S5 runtime/LEAD。**S7/S5：S5 施工区人机在环数据集/轨迹预测基准 watchlist**（对 S5 施工区场景条件 S1–S6、临时封道/工人交互、人驾控制/眼动数据采集和轨迹预测基线有参考价值；不是 S7 6V 策略或 S5 教师/规划器；不改 AlignDrive→SparseDriveV2→HiP-AD 顺序、SafeDriveVLA 单前视 fallback、S5 LEAD/CaRL 教师路线）。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **Trajectory Prediction for Autonomous Driving in Road Construction Zones Using Human-in-the-Loop Driving Data** |
| arXiv/状态 | **2610.12747v1**（2026-10-08；cs.RO/cs.AI/cs.LG；no comments/journal ref；HTML 4 编号表/4 图；PDF 未下载；paper CC BY 4.0） |
| 作者/单位 | Shuo Zhang*、Aman Sunesh*、Semiha Ergan、Kaan Ozbay（New York University；* 共同一作） |
| 代码/许可 | GitHub `shuo9898-zs/WZDrive` main commit `4baade26aa3c3ca16431bef050eee38fb34e8786`（2026-12-10T17:13:59Z；API size 20,145KB；**无根 LICENSE**；nested LAformer/MTR/QCNet Apache-2.0、PGP/RouteFormer MIT；DeMo/Forecast-MAE 无独立 LICENSE；tree 801 entries/652 blobs/30,116,267B raw；curated snapshot 6 根文件+code/ 140 文件/935,588B（121 Python/34,269 行）；排除 18 PT/图片/baseline 代码；HF 数据/权重未下载） |
| 方法/评测 | WZDrive-Data 1,183 片段/33 驾驶员/26,892 窗口/≈3.7h，3 布局/6 场景 S1–S6，5Hz 2s→5s；WZDrive 六阶段 Phase A→Phase B→ProgressFix→HeadOnly→Direct-K6→AnchorCal；K=6 minADE/minFDE；Set1/Set2/Set3 驾驶员不交叠 |

---

## 2. 方法/结果（论文 HTML/项目页，未实测）

- **数据/模型**：见上（DualSense CARLA–SUMO 人机在环；多模态编码器；六阶段训练与 AnchorCal；22,540/2,119/2,233）。

| 结果（未实测） | 数值/内容 | 说明 |
|---|---|---|
| Table 2 K=1 | Stay 21.635/42.053；CV 7.237/16.896；LSTM 2.988/7.513；Transformer 2.876/7.284；GRU 2.860/7.320 | ADE/FDE (m) |
| Table 3 K=6 | WZDrive **1.094±0.022/2.115±0.082**（−7.18% vs LAformer+WZ；−13.18% vs DeMo 无 WZ）；PGP 1.286/2.749→1.260/2.742；MTR 1.317/2.660→1.299/2.567；Forecast-MAE 1.373/2.650→1.264/2.475；LAformer 1.204/2.662→1.179/2.550；DeMo 1.514/2.436→1.281/2.462；RouteFormer 2.106/4.023→2.050/3.847；MM-GRU 1.234/2.682→1.124/2.242 | 无 WZ→有 WZ；3 seeds |
| Table 4 消融 | full 1.103/2.119；无 gaze 1.108/2.116；无控制 1.293/2.419；无 WZ/工人 1.187/2.390；AnchorCal Set1/2/3 1.094/2.115, 1.345/2.539, 1.496/2.809 | 分阶段/分组 |
| 局限/许可 | 模拟器人机在环数据、33 名年轻驾驶员/单一机构、3 布局/6 场景；仅自车轨迹预测 2s→5s；无闭环/规划/3D 感知/6V；gaze 消融有限；repo 无根 LICENSE+混合/缺失 baseline LICENSE；HF 未下载/验证 | 未实测 |

---

## 3. 代码级审计/许可/边界

1. **可用性/许可**：官方 repo `shuo9898-zs/WZDrive` main commit `4baade26aa3c3ca16431bef050eee38fb34e8786`（2026-12-10T17:13:59Z；created 2026-09-15T22:48:37Z；API size 20,145KB；0 stars/0 forks；**无根 LICENSE**；tree 801 entries/652 blobs/30,116,267B raw）；curated snapshot 6 根文件+code/ 140 文件/935,588B（121 Python/34,269 行；6 YAML、4 MD、1 TOML、1 TXT、1 JSON、6 no-ext=5 LICENSE+.gitignore）；排除 512 blobs/29,180,679B（297 baseline/其他 Python 2,080,464B、86 JPG 17,878,039B、40 PNG 1,392,460B、18 PT 7,385,841B、13 MD、12 YAML、7 TXT、13 CPP/CU/H、4 SH、4 JSON、3 YML/SVG/CSV、2 TOML、7 no-ext；vendored baseline 代码除许可外未纳入）；nested LAformer/MTR/QCNet Apache-2.0、PGP/RouteFormer MIT；README 说明 DeMo/Forecast-MAE 拷贝无独立 LICENSE、第三方代码与参与者数据按各自条款；HF 数据集 `shuoz/WZDrive`/checkpoints `shuoz/WZDrive-checkpoints` 未下载/验证；相关早期非官方 repo `Aman-Sunesh/vr-workzone-trajectory-prediction` commit `1eec89fa04af2f61ff8ee1e83cbe22d54102fab4`（2026-06-29；31 blobs/60,336,823B；无 LICENSE/README）仅记录；无 GPU/CUDA/模型/数据/权重运行。
2. **代码级检查**：121 Python AST 通过（UTF-8-BOM 解码；4 个 BOM 文件：`pretraining/topology_targets.py`、`losses/road_compliance.py`、`data/targets.py`、`scripts/train_pipeline.py`）；6 YAML `safe_load` 通过；1 JSON；`pyproject.toml` tomllib；静态核对 `wz.yaml`（d_model128/num_modes6/fps5/history10/future25/topology_mode workzone/use_controls+gaze+workers true/AnchorCal trainable 16,770）、`smoke_test.py`（`pred.shape == (1,6,25,2)`、random weights/no accuracy claim）、`run.py`、README、docs REPRODUCIBILITY（22,540/2,119/2,233；554MB compressed/16.41GB restored；six-stage Phase A→Phase B→ProgressFix→HeadOnly→Direct-K6→AnchorCal）、docs BASELINES（14 confirmed table checkpoints + 3 AnchorCal candidates；baseline runner 说明）、SKILL、sample manifest P10、嵌套 LICENSE；`torch` 缺失，`smoke_test.py` 未运行；curated snapshot 无 tests；无 `__pycache__`/`.pyc`。
3. **边界**：WZDrive-Data 为人机在环模拟器施工区轨迹数据集/基准，WZDrive 为 5Hz 2s→5s 自车轨迹预测器（K=6×25×2），非闭环控制/规划策略或 S7 6V 模型；含眼动（可选）与驾驶控制但无 6V/LiDAR/雷达/fixed-rig；不涉及 CARLA0.9.16/B2D0.0.4/S5 runtime/LEAD。

---

## 4. 对 S7/S5 的判断

**S7/S5：S5 施工区人机在环数据集 + 轨迹预测基准 watchlist，不是部署候选/教师。**
- 可借鉴：① 施工区人机在环数据采集设计（CARLA–SUMO 共仿真 + 物理方向盘/踏板 + 眼动 + VR 控制工人）与 6 类场景条件 S1–S6（标准封道、无前置警告牌、雨天、弯道、夜间、卡车参与），可对应 S5 施工区临时交通控制/施工人员交互场景设计；② 1,183 片段/33 驾驶员/26,892 窗口的多模态轨迹预测基准与 6 候选指标、按驾驶员不交叠 split（Set1/2/3），可用于 S5 人驾行为/轨迹预测参考；③ 六阶段训练（Phase A 预训练→Phase B→ProgressFix→HeadOnly→Direct-K6→AnchorCal 1/3/5s 校准并线性插值）和眼动/控制/WZ 输入消融（无 WZ/工人 1.187/2.390 明显变差，控制 1.293/2.419 重要，gaze 影响有限）对 S5 施工区特征/轨迹预测有参考价值；④ 开源 `wztarf` 配置/smoke shape 与许可边界明确，便于隔离复现。
- 不可直接用于 S7/S5：仅人机在环模拟器数据（非真实道路/闭环）；33 名 18–34 岁驾驶员/单机构/3 布局/6 场景；仅 2s→5s 自车轨迹（不输出控制在环策略/规划，无 3D 感知/6V/LiDAR/radar）；repo **无根 LICENSE** 且 baseline 许可混合/部分缺失，HF 数据与 checkpoints 未下载/验证；无 CARLA0.9.16/B2D0.0.4/fixed-rig/S5 runtime/ConstructionObstacle/InvadingTurn/active_scenarios/LEAD；不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线。

---

## 5. CPU-only 校验

`experiments/ad_models/test_wzdrive_contract.py` 已运行通过（CPU-only 读 snapshot/论文 HTML/GitHub curated 代码元数据与静态检查，无 GPU/权重/数据/模型）：

```text
OK: WZDrive paper/HTML/curated GitHub code contract check (CPU only).
  arXiv 2610.12747v1 (2026-10-08, cs.RO/cs.AI/cs.LG, no comments/journal ref, HTML 4 numbered tables/4 figures, PDF not downloaded, paper CC BY 4.0; Shuo Zhang*/Aman Sunesh*/Semiha Ergan/Kaan Ozbay, NYU)
  repo shuo9898-zs/WZDrive main commit 4baade26aa3c3ca16431bef050eee38fb34e8786 (2026-12-10T17:13:59Z; created 2026-09-15; API size 20,145KB; NO root LICENSE; tree 801 entries/652 blobs/30,116,267B raw; curated snapshot 6 root files + code/ 140 files/935,588B (121 Python/34,269 lines; 6 YAML/4 MD/1 TOML/1 TXT/1 JSON/6 no-ext=5 LICENSE+.gitignore) excluding 512 blobs/29,180,679B (297 baseline/other Python, 86 JPG, 40 PNG, 18 PT tensors 7,385,841B, 13 MD, 12 YAML, 7 TXT, 13 CPP/CU/H, 4 SH, 4 JSON, 3 YML/SVG/CSV, 2 TOML, 7 no-ext; vendored baselines except licenses); HF dataset shuoz/WZDrive + checkpoints shuoz/WZDrive-checkpoints not downloaded/verified)
  dataset/model: WZDrive-Data DualSense CARLA-SUMO human-in-loop, 1,183 segments/33 drivers/26,892 windows/~3.7h at 5Hz, 3 work-zone layouts/6 scenario conditions S1-S6, 2s observation (10 frames) -> 5s future (25 positions), modalities ego/controls/gaze/agents/VR worker/RGB/seg/UI/lane map/work-zone; splits 22,540/2,119/2,233; WZDrive modality encoders + six-stage Phase A -> Phase B -> ProgressFix -> HeadOnly -> Direct-K6 -> AnchorCal; K=6 trajectories 25x2; package wztarf Python>=3.10/numpy>=1.24/PyYAML>=6.0/torch>=2.3; RTX4090 experiments
  results (paper HTML, 未实测): Table2 K=1 Stay 21.635/42.053, CV 7.237/16.896, LSTM 2.988/7.513, Transformer 2.876/7.284, GRU 2.860/7.320; Table3 K=6 with WZ WZDrive 1.094+-0.022/2.115+-0.082 (-7.18%/-13.18% vs LAformer with WZ/DeMo without WZ), PGP 1.286/2.749->1.260/2.742, MTR 1.317/2.660->1.299/2.567, Forecast-MAE 1.373/2.650->1.264/2.475, LAformer 1.204/2.662->1.179/2.550, DeMo 1.514/2.436->1.281/2.462, RouteFormer 2.106/4.023->2.050/3.847, MM-GRU 1.234/2.682->1.124/2.242; Table4 full 1.103/2.119 vs without gaze 1.108/2.116, without controls 1.293/2.419, without WZ/workers 1.187/2.390; AnchorCal Set1/Set2/Set3 1.094/2.115, 1.345/2.539, 1.496/2.809
  CPU checks: 121 Python AST pass (UTF-8-BOM decode; 4 BOM files), 6 YAML safe_load, 1 JSON, pyproject tomllib; static README/pyproject/wz.yaml/smoke_test shape (1,6,25,2)/run.py/docs BASELINES+REPRODUCIBILITY/SKILL/sample_manifest P10/train_pipeline AnchorCal; torch missing so smoke_test.py not run; no GPU/CUDA/model/training/data/checkpoint; no __pycache__/.pyc
  caveats: human-in-loop simulator data only (33 young drivers/one institution/3 layouts/6 scenarios); ego trajectory prediction 2s->5s only, no closed-loop control/planner/3D perception/6V/LiDAR/radar; gaze ablation limited; repo no root LICENSE + mixed/missing baseline licenses (DeMo/Forecast-MAE no standalone LICENSE); HF data/checkpoints not downloaded; no CARLA0.9.16/B2D0.0.4/fixed-rig/S5 runtime/LEAD; S5 work-zone human-in-loop dataset/trajectory-prediction benchmark watchlist; not deployable S7/S5 policy/teacher; does not change AlignDrive->SparseDriveV2->HiP-AD order, SafeDriveVLA fallback, or S5 LEAD/CaRL teacher route; 未实测
```

事实文件：`repos/ad_models/wzdrive/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md,commits.txt,cpu_check_output.txt}` + `code/`（140 文件/935,588B；`cpu_check_output.txt` 与测试 stdout 一致）。

---

## 6. 证明了什么 / 没证明什么

### 证明

- arXiv 2610.12747v1、cs.RO/cs.AI/cs.LG、2026-10-08、no comments/journal ref、HTML 4 编号表/4 图、PDF 未下载、paper CC BY 4.0、NYU 4 作者；项目页/官方 repo `shuo9898-zs/WZDrive` commit `4baade26...` 2026-12-10、无根 LICENSE、tree 801 entries/652 blobs/30,116,267B、curated snapshot 140 文件/935,588B（121 Python/34,269 行）、排除 512 blobs/29,180,679B（18 PT/图片/baseline 代码）；嵌套许可/README 说明；
- WZDrive-Data 规模/场景 S1–S6/多模态/六阶段模型/AnchorCal/Table 2–4 关键数字/局限；121 Python AST（utf-8-sig；4 BOM）/6 YAML/1 JSON/tomllib 与静态检查通过；未实测。

### 没证明

- HF 数据集/checkpoints、GitHub 18 PT 样本、模型训练/推理/smoke_test、Tables 1–4 复现、闭环/规划/控制、CARLA0.9.16/B2D0.0.4/S7/S5/LEAD 迁移。**未实测**。
