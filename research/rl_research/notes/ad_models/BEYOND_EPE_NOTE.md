# Beyond Endpoint Error：用驾驶结果评估事件相机光流（University of Birmingham/UCL；CARLA 0.9.13 1,350 staged hazard encounters ×10 场景×3站点×3速度×3变体×5光照；DVS 640×480+稠密 GT flow；open-loop RSS规划+kinematic bicycle；OF/SD/ST 碰撞率 18.0%/17.1%/3.7%；EPE AUROC 0.38–0.46 不能预测安全；控制性 flow 破坏同 EPE 可致 <1%–46% 碰撞；Zenodo 24973638 代码 MIT+第三方 GPL-3.0/MIT；权重缺失；event-perception/safety-metric evaluation watchlist）

更新：2026-12-17  
来源：arXiv **2612.13148v1**（2026-12-08；cs.CV；comments **19 页（9 主+10 补充）/8 图**；code Zenodo link；无 journal ref；HTML 全文 **17 编号表**；PDF 未下载、页数未本地核验；paper **CC BY 4.0**）；作者 Joseph Mitchell（University of Birmingham）、Marika Taylor（University College London）、Luca Arnaboldi（University of Birmingham）；代码 **Zenodo record 24973638**，DOI **`https://doi.org/10.5281/zenodo.24973638`**（published 2026-12-08 rev4；license **MIT**；`beyond_epe_code.zip` **578,462B**，md5 `e64ff8654a69a64d632fb21eda1614fb`，sha256 `0be4320dd169ef0314e0b02c10733c08613e39215cfefccf19119d8ffbb43eba`；解压 224 文件/2,627,362B；snapshot 6 根文件 + `code/` **222 文件/1,207,446B**（91 Python/23,710 行；100 JSON、11 shell、6 slurm、6 TXT、5 no-ext、2 YML、1 MD）；排除 2 数据文件/1,419,916B：`capture/scenarios/scenario_matrix.csv` 190,988B + `third_party/OF_EV_SNN/results/carla_eval/dsec_validity_prior.npy` 1,228,928B；`checkpoints/` 仅 `.keep`，无权重/数据集下载）；未跑 GPU/CARLA0.9.13/模型（**未实测**）。

结论先行：光流网络通常按 EPE 排名，但自动驾驶不会直接消费 flow，而是消费其空间导数导出的 TTC/横向速度；现有事件相机数据集缺少广泛安全关键场景。论文提供：① **CARLA 0.9.13 合成数据集 1,350 个 staged hazard encounters**：10 个场景 S1–S10（停放车驶出、前车急刹、前车变道露出静止车、信号交叉口左转横穿、对向来车驶入、行人步入、骑行者绕停车并线、前车变道露出慢骑行者、侧路货车横穿、超车切入急刹）×3 site（Town10HD/Town02/Town07+备份）×3 ego speed×3 variants×5 illumination（clear/glare/fog/rain/night）=135/场景；DVS 640×480 FOV58.6°、20ms 滑窗；稠密 GT flow 由 CARLA depth+instance segmentation+logged poses 生成（非 CARLA flow camera）；② **open-loop 协议**：在 hazard mask 上拟合仿射 flow→TTC+横向速度+置信度；冻结 RSS 规划器（默认 accel3.0/brake min4 max8 straight6/lateral accel4.0/lateral brake2.0/μlat.5m）选最少制动合法避让 maneuver；kinematic bicycle 执行；其他车重放；撞 hazard/道路使用者/路缘计碰撞；③ 三个网络：**OF_EV_SNN**（SNN IF sigmoid，1.2M，640×480，DSEC EPE1.707）、**SDformerFlow-SPE-QK-s10-c2**（SNN PSN arctan，54.9M，288×384，EPE1.602）、**STTFlowNet-en4**（ANN，57.5M，640×480，EPE0.997）；OF 用作者发布 checkpoint，SD/ST 在 DSEC 重训（权重未发布）。结果（论文 HTML，未实测）：**Table II 碰撞率**（每场景135，27 sites 聚类 bootstrap 95%CI）：全体 1,350 场景 OF **18.0%**、SD **17.1%**、ST **3.7%**（ST 每个场景均≤SNN，约 SNN 的1/5）；S1 1.5/2.2/0.0、S2 4.4/2.2/0.0、S3 18.5/7.4/0.0、S4 **36.3/33.3/10.4**、S5 8.9/2.2/0.0、S6 29.6/30.4/4.4、S7 0.7/0.7/0.7、S8 29.6/24.4/1.5、S9 **43.7/53.3/20.0**、S10 6.7/14.8/0.0；最难 S9/S4，最易 S1/S2/S7≤4.4%。**EPE 不能预测安全（Tables VIII/IX）**：oracle 决策窗内 case 内 EPE AUROC **0.38–0.46**（OF .41/SD .46/ST .38，CI 含/低于.5）；1PE/3PE 区间含/低于.5；AE 仅区分 ST（.68）；divergence error `e_div` 区分 OF/SD（中位 .44 vs .34 与 .39 vs .32 s⁻¹；AUROC .57/.58）但不区分 ST（.17 vs .33；.46）；`e_tau` AUROC OF .58/SD .54/ST .56；三个网络 avoided runs 中位 EPE 接近 1.17–1.26px、divergence .32–.34 s⁻¹，但 ST 碰撞 3.7% vs OF/SD 17.1/18.0%。**Table VIII GT 替换**：用 GT TTC 替换后碰撞 OF 243→96、SD 231→171、ST 50→31；用 GT 横向速度替换后 OF 243→188、SD 231→169、ST 50→38。**控制性 flow 破坏**：相同 EPE 的 damage 可导致 **<1%–46%** 碰撞，取决于 TTC/横向速度扭曲方式；一致的 divergence 低估（<3px EPE）比数倍像素误差的噪声/延迟更危险；噪声造成的碰撞比其 TTC 误差单独预测更多，提示跨窗口不一致误差尤其有害。审计/边界/局限：`test_beyond_epe_contract.py` 通过；CPU-only：91 Python AST、100 JSON、2 YML、11 shell 通过；`python -m av_model.tests.run_all` **all tests passed（65 ok checks，4 SKIPPED 无 capture）**；capture record tests 6+9 passed；`flow.test_batch_infer` 因缺 torch 失败；OF_EV_SNN test 缺 hdf5plugin；SDformerFlow test 缺 torch；无 `__pycache__`/`.pyc`；无 GPU/CARLA/权重/数据。许可：root 非 third_party **MIT**（Copyright 2026 authors）；`third_party/OF_EV_SNN` **GPL-3.0**；`third_party/SDformerFlow` **MIT**（Copyright 2024 Yi Tian）；排除 `.npy` 派生自 DSEC CC BY-SA 4.0；外部 CARLA0.9.13/DSEC/SpikingJelly/torch 等独立。局限：open-loop 重放（ego 动作不反馈到 events/perception，非闭环）；hazard mask oracle；仅 CARLA0.9.13 合成 DVS；3 网络在 neuron/架构/规模/输入/训练均不同（非单变量受控）；SD/ST 权重未发布；未测 SNN 延迟/能耗；无真实事件相机数据；无 S7 fixed-rig6V+LiDAR/5radar、B2D0.0.4/S5 work-zone/LEAD。**S7/S5：event-perception / safety-metric evaluation watchlist**（可借鉴用下游驾驶结果而非 EPE 评估感知、staged hazard 数据集/protocol、divergence/TTC/横向速度/时序噪声指标；不是 S7/S5 部署模型或教师；不改 AlignDrive→SparseDriveV2→HiP-AD 顺序、SafeDriveVLA 单前视 fallback、S5 LEAD/CaRL 教师路线）。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **Beyond Endpoint Error: Evaluating Event-Based Optical Flow by Driving Outcomes** |
| arXiv/状态 | **2612.13148v1**（2026-12-08；cs.CV；comments 19 页（9主+10补充）/8图；code Zenodo link；no journal ref；HTML 17 编号表；PDF 未下载；paper CC BY 4.0） |
| 作者/单位 | Joseph Mitchell（University of Birmingham）、Marika Taylor（University College London）、Luca Arnaboldi（University of Birmingham） |
| 代码/许可 | Zenodo record **24973638** DOI `10.5281/zenodo.24973638`（2026-12-08 rev4；license MIT；`beyond_epe_code.zip` 578,462B md5 `e64ff8654a69a64d632fb21eda1614fb` sha256 `0be4320dd169ef0314e0b02c10733c08613e39215cfefccf19119d8ffbb43eba`；archive 224 文件/2,627,362B；snapshot 6 根文件+code/ 222 文件/1,207,446B（91 Python/23,710 行）；排除 `.csv` 190,988B + `.npy` 1,228,928B；root MIT / OF_EV_SNN GPL-3.0 / SDformerFlow MIT；checkpoints 仅 `.keep`、无权重/数据） |
| 方法/评测 | CARLA0.9.13 1,350 hazards（10 cases×3 sites×3 speeds×3 variants×5 illuminations）；DVS640×480+稠密GT flow；RSS+kinematic bicycle open-loop；OF/SD/ST三网络；EPE/TTC/lateral/divergence误差+碰撞率+控制破坏 |

---

## 2. 方法/结果（论文 HTML，未实测）

- **方法/评测**：见上（10 场景 S1–S10、1350 场景、DVS/GT flow、oracle hazard mask、RSS 参数、open-loop 模型、3 网络结构/参数、控制性 flow 破坏）。

| 结果（未实测） | 数值/内容 | 说明 |
|---|---|---|
| Table II 碰撞率 | OF 18.0%、SD 17.1%、ST 3.7%；S4 36.3/33.3/10.4；S9 43.7/53.3/20.0；S1/S2/S7 ≤4.4%；5 场景 ST 0–0.7% | 135 scenarios/case；27-site CI；ST≤SNN 每场景 |
| Tables VIII/IX EPE vs outcome | EPE AUROC 0.38–0.46（OF .41/SD .46/ST .38）；1PE/3PE≤.5；AE 仅 ST .68；e_div AUROC .57/.58/.46；e_tau .58/.54/.56；avoided median EPE 1.17–1.26px | 三个网络 avoided flow 质量接近但碰撞差 >4× |
| Table VIII GT 输入 | GT TTC：OF243→96、SD231→171、ST50→31；GT lateral：OF243→188、SD231→169、ST50→38 | 说明长/横向分量误差各自影响 |
| 控制性破坏 | 同 EPE damage → <1%–46% 碰撞；<3px EPE 一致 divergence 低估比噪声/延迟更危险；noise 碰撞多于其 TTC 误差 | 时序不一致误差尤其有害 |
| 局限/许可 | open-loop/oracle mask；CARLA0.9.13 合成 DVS；3 网络非受控单变量；SD/ST 权重未发布；未测 SNN 延迟/能耗；GPL-3.0 第三方；无 S7/S5/fixed-rig/B2D0.0.4/LEAD | 未实测 |

---

## 3. 代码级审计/许可/边界

1. **可用性/许可**：Zenodo software record 24973638（DOI `10.5281/zenodo.24973638`；published 2026-12-08 rev4；license MIT；`beyond_epe_code.zip` 578,462B md5 `e64ff8654a69a64d632fb21eda1614fb` sha256 `0be4320dd169ef0314e0b02c10733c08613e39215cfefccf19119d8ffbb43eba`；解压 224 文件/2,627,362B）；snapshot 6 根文件+code/ 222 文件/1,207,446B（91 Python/23,710 行；100 JSON、11 shell、6 slurm、6 TXT、5 no-ext、2 YML、1 MD）；排除 2 数据文件/1,419,916B（`scenario_matrix.csv` 190,988B、`dsec_validity_prior.npy` 1,228,928B）；`checkpoints/` 仅 `.keep`，权重/数据集未下载；**root LICENSE MIT**（Copyright 2026 authors），`third_party/OF_EV_SNN/LICENSE` **GNU GPL v3**，`third_party/SDformerFlow/LICENSE` **MIT Copyright 2024 Yi Tian**，排除 `.npy` 派生自 DSEC CC BY-SA 4.0；外部 CARLA0.9.13/DSEC/SpikingJelly/torch 等条款独立；`test_beyond_epe_contract.py` 通过；无 GPU/CARLA0.9.13/权重运行。
2. **代码级检查**：91 Python AST 通过；100 JSON、2 YML 解析通过；11 shell `bash -n` 通过；`python -m av_model.tests.run_all` **all tests passed（65 ok checks，4 SKIPPED no capture）**；`capture.record.tests.test_event_writer` **6 tests passed**；`test_kinematics` **9 tests passed**；`flow.test_batch_infer` 因缺 torch 失败；OF_EV_SNN test 缺 hdf5plugin；SDformerFlow test 缺 torch；无 `__pycache__`/`.pyc`/`.pytest_cache`；无 GPU/CARLA/权重/数据运行。静态核对 README `1,350 hazard encounters recorded in CARLA 0.9.13`、requirements numpy2.2.6/torch2.13、requirements-carla `carla==0.9.13`、av_model/control/rss.py `plan`、policy.py `choose_action`、eval/run_case.py `run_case`、capture_scenario.py CASES、tests 与 setup 0.9.13。
3. **边界**：事件相机 DVS 640×480 FOV58.6° + 稠密 GT flow 的 open-loop 评估协议；非 S7 fixed-rig6V+LiDAR+5radar、非 CARLA0.9.16/B2D0.0.4/S5/LEAD 模型；网络 checkpoint 未提供/未下载（OF 已发表、SD/ST 未发布）。

---

## 4. 对 S7/S5 的判断

**S7/S5：event-perception / safety-metric evaluation watchlist，不是部署候选/教师。**
- 可借鉴：① 用下游驾驶结果（open-loop RSS+kinematic bicycle 碰撞）评估光流/感知而非只看 EPE，证明 EPE AUROC 0.38–0.46 不能预测安全；② staged hazard 场景矩阵（10 类×3 site×3 speed×3 variant×5 光照=1,350）与稠密 GT flow 生成/有效性检查、oracle mask 下分离 TTC/横向速度/divergence 误差，可用于 S7/S5 感知鲁棒性/安全评测设计；③ 发现 divergence/TTC/横向速度误差和跨窗口噪声比平均 EPE 更影响碰撞，提示 S7/S5 感知指标应包含关键结构/时序一致性；④ 代码有纯 CPU 可运行的 RSS/车辆/实验分析测试（65 checks+6+9 passed），可作为评估器参考。
- 不可直接用于 S7/S5：单目 DVS 640×480 FOV58.6° 不在 S7 fixed-rig6V+LiDAR+5radar；CARLA0.9.13 合成数据与 open-loop 重放（非闭环 CARLA0.9.16/B2D0.0.4/S5 work-zone/LEAD）；hazard mask oracle；SD/ST 权重未发布、OF 权重未下载；第三方 GPL-3.0 需注意；未测 SNN 延迟/能耗；无 S5 场景语义/教师；不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线。

---

## 5. CPU-only 校验

`experiments/ad_models/test_beyond_epe_contract.py` 已运行通过（CPU-only 读 snapshot/论文 HTML/Zenodo 代码元数据与静态/纯 CPU 测试，无 GPU/权重/数据/CARLA）：

```text
OK: Beyond Endpoint Error paper/HTML/Zenodo code contract check (CPU only).
  arXiv 2612.13148v1 (2026-12-08, cs.CV, comments 19 pages (9 main + 10 supplementary), 8 figures, code Zenodo link, no journal ref; HTML 17 numbered tables; PDF not downloaded; paper CC BY 4.0; Univ Birmingham/UCL; 3 authors)
  Zenodo record 24973638 DOI 10.5281/zenodo.24973638 (published 2026-12-08 rev4; license MIT; beyond_epe_code.zip 578,462B md5 e64ff8654a69a64d632fb21eda1614fb sha256 0be4320dd169ef0314e0b02c10733c08613e39215cfefccf19119d8ffbb43eba; archive 224 files/2,627,362B; snapshot code/ 222 files/1,207,446B (91 Python/23,710 lines) excluding scenario_matrix.csv 190,988B + dsec_validity_prior.npy 1,228,928B; root MIT/OF_EV_SNN GPL-3.0/SDformerFlow MIT; checkpoints only .keep)
  method: CARLA 0.9.13 1,350 staged hazard encounters (10 cases S1-S10 x3 sites x3 ego speeds x3 variants x5 illuminations); DVS 640x480 FOV58.6 20ms windows; dense GT flow from depth+instance+poses; open-loop RSS planner + kinematic bicycle; networks OF_EV_SNN 1.2M SNN IF / SDformerFlow 54.9M SNN PSN / STTFlowNet-en4 57.5M ANN; controlled flow damage
  results (paper HTML, 未实测): Table II collisions OF18.0%/SD17.1%/ST3.7% (S4 36.3/33.3/10.4, S9 43.7/53.3/20.0); EPE AUROC 0.38-0.46; divergence error AUROC .57/.58/.46; Table VIII GT TTC collisions OF243->96/SD231->171/ST50->31, GT lateral 243->188/231->169/50->38; similar-EPE damage causes <1%-46% collisions
  CPU checks: 91 Python/23,710 lines AST-pass; 100 JSON/2 YML/11 shell parse pass; av_model.tests.run_all all tests passed (65 ok checks, 4 skipped no capture); capture record tests 6+9 passed; flow.test_batch_infer fails import torch; OF_EV_SNN test missing hdf5plugin; SDformerFlow test missing torch; no GPU/CARLA/weights/data run
  caveats: open-loop/oracle hazard mask; CARLA0.9.13 synthetic DVS only; 3 networks differ in neuron/arch/size/input; weights missing (OF published, SD/ST not published); mixed MIT/GPL-3.0/MIT license; no SNN latency/energy measurement; no S7/S5/fixed-rig/B2D0.0.4/LEAD; event-perception/safety-metric evaluation watchlist; not S7/S5; 未实测
```

事实文件：`repos/ad_models/beyond_epe/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md,commits.txt,cpu_check_output.txt}` + `code/`（222 文件/1,207,446B）。

---

## 6. 证明了什么 / 没证明什么

### 证明

- arXiv 2612.13148v1、cs.CV、2026-12-08、comments 19 页（9主+10补充）/8 图、HTML 17 编号表、PDF 未下载、paper CC BY 4.0、University of Birmingham/UCL 3 作者；
- Zenodo record 24973638 DOI 10.5281/zenodo.24973638、published 2026-12-08 rev4、license MIT、zip 578,462B/sha256、archive 224 文件/2,627,362B、snapshot 222 文件/1,207,446B（91 Python/23,710 行）、排除 `.csv`/`.npy`、无权重；
- 方法/Table I–XVII 关键结果/局限；AST/JSON/YAML/shell 与纯 CPU tests 通过；未实测。

### 没证明

- 网络 checkpoint/数据集可用性、CARLA0.9.13 场景重建/flow 生成/网络推理/碰撞结果复现、Table I–XVII 数值复现、SNN 延迟能耗、闭环/S7/S5/fixed-rig/B2D0.0.4/LEAD 迁移。**未实测**。
