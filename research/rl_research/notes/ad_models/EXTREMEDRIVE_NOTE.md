# ExtremeDrive（清华车辆学院/智能绿色车辆全国重点实验室+西部智车；真实世界极端/安全关键驾驶数据集+执行式规划基准：589 场景/420km/~20h、重庆+漠河、长安深蓝 SL03 相机×6+LiDAR+RTK GNSS/IMU+CAN FD@4Hz；急避/制动 72%/28%、P90 减速 9.97 vs 1.25m/s²；共享 LQR+7DOF 车辆模型@1kHz、摩擦 μ=.30/.60/.85、4s 8 位姿执行指标 S+/碰撞/道路/TTC/进度/舒适/关键成功率；HyperDiffusion S+80.57/ES61.70、TransFuser ADE1.09/FDE2.71、关键数据等量训练 TF ADE 3.28→2.31/ES 47.43→57.45；paper CC BY-NC-ND 4.0、数据 HF CC BY-NC 4.0；GitHub XinhanLi21/ExtremeDrive 项目代码/标注无公开再分发许可，snapshot 108 文件/336,756B、68 Python/3,771 行 AST/3 YAML/3 shell 通过+2 agent tests OK，全测试 9 OK/8 缺 shapely，数据/权重未下载；S7/S5 真实安全关键/恶劣条件数据集与执行基准 watchlist）

更新：2026-12-18  
来源：arXiv **2611.20574v1**（提交 2026-11-16；cs.RO 主类+eess.SY；无 comments/journal ref；HTML **5 图/5 表**；PDF 未下载、页数未本地核验；paper **CC BY-NC-ND 4.0**）；10 作者 Xinhan Li*、Yuhong Jiang*、Shiyue Zhao、Junzhi Zhang†、Chengkun He、Ruihai Ma、Shijie Zhao、Wenxuan Cheng、Jinbo Lv、Tao Liu（*共同一作；†通讯 jzhzhang@mail.tsinghua.edu.cn；School of Vehicle and Mobility, Tsinghua University；State Key Laboratory of Intelligent Green Vehicle and Mobility, Tsinghua University；Xibu Zhiche (Chongqing) Technology Co., Ltd.）；项目页 **`https://sean-shiyuez.github.io/extreme-driving-dataset-web/`**（2026-12-18 HTTP 200）；数据源 Hugging Face **`Stary108/Extreme_Driving_Conditions_Dataset`**（CC BY-NC 4.0，DOI `10.57967/hf/8637`，需登录/接受访问条件；未下载）；代码 GitHub **`XinhanLi21/ExtremeDrive`** main commit **`a564bab677cb384b99dde60b7f2a24d2b428f014`**（2026-11-17T05:44:27Z "Add project website and paper citation"; created 2026-11-07T14:22:04Z；pushed 2026-11-17T05:44:30Z；API 98,336KB；2 stars/0 forks；license **Other/NOASSERTION**；42 commits；0 tags；0 releases；tree **5363 entries/5325 blobs/118,678,401B raw**）。Curated snapshot 6 根文件+`code/` **108 文件/336,756B**（68 Python/3,771 行；21 MD；3 YML；3 JSON；3 SH；1 TOML；1 `.in`；LICENSE；`.gitignore`；`.gitattributes`；`.ipynb`；`.jsonl`；`NAVSIM_LICENSE`；`NUPLAN_LICENSE`；`NOTICE.txt`）；排除 **5,217 blobs/118,341,645B** = `assets/` 5,212 blobs/115,259,229B（contexts/context_blobs/splits/sampling/cohort/manifest/friction/CAN zip 等数据）+ `docs/media/` 5 文件/3,082,416B（3 PNG+2 源 JSON）；snapshot 内无权重/数据/PDF/媒体。许可分层：论文 CC BY-NC-ND 4.0；HF 源数据 CC BY-NC 4.0；**repo `LICENSE` 986B 明确说明 ExtremeDrive 项目代码与额外审核标注资产尚无公开再分发许可（权利归各自所有者）**；vendored NAVSIM/nuPlan 依赖保留原许可（`NAVSIM_LICENSE` 11,346B、`NUPLAN_LICENSE` 549B、`NOTICE.txt` 497B、`manifest.json` 3,592B）；CAN zip 单独归档未下载。

结论先行：现有驾驶数据集/基准多聚焦常规驾驶，缺少真实世界的紧急机动、复杂交互与极端环境（冰雪/湿滑/低光/雨）。**ExtremeDrive** 在重庆与漠河用改装长安深蓝 SL03 采集：立体相机 1280×720 + 5 路 640×480 相机 + 120° 水平 FOV LiDAR + RTK GNSS/IMU + CAN FD（驾驶员输入/执行器/车辆动力学），标称 **4Hz**；车辆质量 2178kg、Iz 3216kg·m²、lf 1.526m/lr 1.374m、车轮惯量 2.5kg·m²；从约 **20h/420km** 原始记录精选 **589 个驾驶场景**；含紧急制动/避险、湿滑/积雪/结冰、常规驾驶、复杂交通、低光、雨；关键场景中避险占 **72.0%**、制动/停车 28.0%；关键片段 P90 峰值减速度 **9.97 vs 常规 1.25 m/s²**（约 8×），峰值横摆角速度 **23.12 vs 15.64 deg/s**，中位锚点车速 10.55/10.56m/s。每个规划片段为记录锚点+**4s 未来自车轨迹**，相邻起点间隔 0.25s；按源场景/地图 ID 划分 train/val/test（无共享源场景/地图）；关键子集按紧急机动标签定义。标注：完整场景道路几何（白/黄标线、可行驶面、物理排除区、虚线）、相机-LiDAR 关联 3D 交通参与者框/轨迹（跨帧一致 ID）、VLM 辅助且人工复核的语义/运动属性及置信度、**Chain of Causation (CoC)** 因果记录；人脸/车牌模糊。基准：规划器按指定传感器/自车输入预测 **8 个 0.5s 间隔位姿（4Hz 时 16 个）**，变换到场景系后以 10Hz 插值给共享 **LQR** 跟踪器，由在 1kHz 积分的标定 **7DOF 车辆动力学模型**执行（四轮转动、滑移组合力限制、执行器延迟/滞后/限幅）；摩擦按源场景经验赋值 **μ=0.30 雪 / 0.60 湿 / 0.85 干**，同一场景对所有规划器固定；周围交通按记录轨迹非反应回放；几何检查 20Hz。指标：碰撞门控 N；道路合规 R（白/黄标线 0cm 容差、可行驶面 0.15m 外扩容差、物理排除）；TTC T（1s 预测、0.1s 步长）；进度 P；舒适 C（加速度/jerk/横摆/横摆角加速度超限严重度，仅非关键片段）；综合 `S+=100·N·R·(5P+5T+2aC)/(10+2a)`（关键机动 a=0，其余 a=1）；关键紧急成功率 `E=N·R·T0.5`（0.5s TTC 项、不计舒适）。结果（论文 HTML v1，**未实测**）：Table III 对比 5 规划器（ADE/FDE m；S+；碰撞%/道路%/TTC%/进度%/舒适%/关键成功率%）：HyperDiffusion(V) **1.17/2.79, 80.57, 2.53, 85.85, 88.88, 92.82, 99.82, 61.70**；SimLingo(V) 1.47/3.44, 77.58, 3.97, 82.19, 87.95, 90.20, 99.78, 51.77；Latent TransFuser(V) 1.18/2.91, 75.46, 3.38, 80.33, 88.45, 92.05, 99.90, 58.16；DiffusionDrive(V+L) 1.28/3.33, 74.85, 3.30, 79.86, 88.65, 92.51, 96.88, 57.45；TransFuser(V+L) **1.09/2.71**, 74.26, 3.46, 77.95, 88.57, 92.60, 99.93, 56.03；最低轨迹误差不等于最高安全分，SimLingo 综合高于 Latent TransFuser 但关键成功率更低。Table IV 六条留出日志回放 RMSE（位置 m/纵向速度/横向速度）：干地运动学自行车 0.697/0.378/0.081 vs 7DOF 0.688/0.373/0.055；湿地 0.717/0.428/0.058 vs 7DOF 0.698/0.415/0.045（横向速度 RMSE 降 32.2%/22.7%）。Table V 等训练量关键数据价值（每臂 3,161 clips，177 常规换关键，3 对 seed，100 epochs）：MLP 常规→混合 关键 ADE/FDE 4.11±.03/8.06±.15→3.16±.11/6.06±.32、ES 42.35±.26→59.10±.54；TransFuser 3.28±.09/8.28±.20→2.31±.16/5.53±.51、ES 47.43±.20→57.45±2.33；DiffusionDrive 3.53±.11/8.72±.22→2.36±.03/5.58±.04、ES 46.35±1.55→57.05±.71；关键 ADE 降 29.5%/33.0%、FDE 降 33.2%/36.0%，bootstrap 95% CI [−3.07,−0.24]/[−3.67,−0.34]m。工具链：`extremebench/`（agents/benchmark/execution/toolkit/_vendor）、examples、scripts、tests 11 模块、docs、tutorials、README/LICENSE/pyproject/environment/.github；本地 CPU-only：68 Python AST（3,771 行）、3 YAML safe_load、3 shell `bash -n` 通过；快照 `tests.test_agent_api` **2 tests OK**；完整 clone `unittest discover` 17 tests 中 **9 OK、8 import error 均缺 `shapely`**（测试还依赖被排除的 `assets/` 数据；本地缺 shapely/pyquaternion/huggingface_hub）；smoke/evaluation 未运行。局限/未来：589 场景规模有限，需更多独立关键场景/道路/地点与低摩擦高滑移物理测量；当前单 4s 规划/非反应交通，无顺序重规划/反应式交通；VLM 辅助标签；repo 项目代码/标注无公开再分发许可、HF 数据 gated 非商用；无 CARLA0.9.16/B2D0.0.4/fixed-rig6V/S5/LEAD；无安全认证。**S7/S5 真实安全关键/恶劣条件数据集与执行式基准 watchlist**，不是策略/教师。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **ExtremeDrive: A Real-World Dataset and Benchmark for Critical Driving** |
| arXiv/状态 | **2611.20574v1**（2026-11-16；cs.RO 主类+eess.SY；无 comments/journal ref；HTML 5 图/5 表；PDF 未下载；paper CC BY-NC-ND 4.0） |
| 作者/单位 | Xinhan Li*、Yuhong Jiang*、Shiyue Zhao、Junzhi Zhang†、Chengkun He、Ruihai Ma、Shijie Zhao、Wenxuan Cheng、Jinbo Lv、Tao Liu；清华大学车辆与运载学院/智能绿色车辆与交通全国重点实验室；西部智车（重庆）科技有限公司 |
| 项目/代码/许可 | 项目页 `https://sean-shiyuez.github.io/extreme-driving-dataset-web/`（HTTP 200）；Hugging Face 数据 `Stary108/Extreme_Driving_Conditions_Dataset` CC BY-NC 4.0 DOI 10.57967/hf/8637（gated/未下载）；GitHub `XinhanLi21/ExtremeDrive` main commit `a564bab...`（2026-11-17；42 commits；0 tags/releases；API 98,336KB；2 stars/0 forks；license Other/NOASSERTION；tree 5363 entries/5325 blobs/118,678,401B raw）；snapshot 6 根文件+`code/` 108 文件/336,756B（68 Python/3,771 行；21 MD；3 YML；3 JSON；3 SH；TOML；.in；LICENSE；.gitignore；.gitattributes；.ipynb；.jsonl；NAVSIM_LICENSE；NUPLAN_LICENSE；NOTICE.txt）；排除 assets/ 5,212 blobs/115,259,229B + docs/media/ 5 文件/3,082,416B；repo LICENSE 986B：项目代码/额外审核标注无公开再分发许可（原权利保留），vendored NAVSIM/nuPlan 保留原许可 |
| 方法/评测 | 589 场景/420km/约 20h；重庆+漠河；深蓝 SL03 立体 1280×720+5×640×480 相机+120° LiDAR+RTK GNSS/IMU+CAN FD@4Hz；LQR+7DOF@1kHz、摩擦 .30/.60/.85、4s 8 位姿；碰撞/道路/TTC/进度/舒适 S+/关键成功 E |

---

## 2. 数据/方法/结果（论文 HTML v1，未实测）

- **数据/采集**：长安深蓝 SL03；传感器/参数见上；589 场景、~20h/420km、重庆+漠河；紧急制动/避险、湿滑/雪/冰、常规、复杂交互、低光、雨；关键场景避险 72.0%/制动 28.0%；关键 P90 减速 9.97 vs 1.25m/s²、横摆 23.12 vs 15.64deg/s；锚点速度 10.55/10.56m/s；锚点+4s 未来规划片段、0.25s 间隔；按源场景/地图划分；完整场景几何+交通参与者轨迹 ID+语义/运动标注+CoC；人脸/车牌模糊。
- **基准/指标**：8 位姿@0.5s（4Hz 时 16）；LQR+7DOF@1kHz；执行器延迟/滞后/限幅；滑移组合力；摩擦 .30/.60/.85 固定；非反应交通回放；N/R/T/P/C 与 `S+=100NR(5P+5T+2aC)/(10+2a)`、`E=NRT0.5`；20Hz 几何；完整协议见 `docs/PROTOCOL.md`（`T_0.5`/`T_1.0`，标记 0cm 容差与可行驶面 0.15m 区分）。
- **结果**：Table III/IV/V 数值见上；核心：HyperDiffusion 最低碰撞 2.53%/最高 S+ 80.57/ES 61.70；TransFuser 最低 ADE 1.09/FDE 2.71 但 S+ 74.26/ES 56.03；增加关键数据在等训练量下 TransFuser/DiffusionDrive 关键 ADE 降 29.5%/33.0%、ES +10.0/+10.7pp；7DOF 横向速度 RMSE 优于运动学自行车 32.2% 干/22.7% 湿。
- **局限**：见上（589 场景、单 4s/非反应、更多独立场景/物理测量/顺序重规划/反应式交通、VLM 辅助标注、无公开代码/标注再分发许可、HF gated 非商用、无 CARLA/B2D/fixed-rig6V/S5/LEAD、无安全认证）。

---

## 3. 代码/许可/审计/边界

1. **仓库/代码结构**：`extremebench/agents`、`benchmark`（scoring/protocol/aggregation/comfort/emergency/road_rules/ego_geometry）、`execution`（7DOF/LQR/comfort/friction/mohe_profile/navsim_dynamic）、`toolkit`（data/download/evaluation/friction/instructions/ttc/visualization/cli）、`_vendor`（固定 NAVSIM/nuPlan 依赖闭包+licenses/NOTICE/manifest）；`examples`、`scripts`、`tests` 11 模块、`docs` 19 文档+JSON、`tutorials/quickstart.ipynb`、README/LICENSE/CHANGELOG/CONTRIBUTING/MANIFEST.in/pyproject.toml/environment.yml/.github workflows；68 Python/3,771 行；无权重/checkpoint/PDF/媒体。
2. **CPU-only 审计（2026-12-18）**：snapshot 6 根文件+`code/` 108 文件/336,756B；68 Python AST 通过；3 YAML safe_load 通过；3 shell `bash -n` 通过；快照 `tests.test_agent_api` 2 tests OK；完整 clone `unittest discover` 17 tests：9 OK、8 import error（均 `ModuleNotFoundError: shapely`）；本地缺 shapely/pyquaternion/huggingface_hub；smoke/evaluation 需 assets 数据+依赖未运行；无 GPU/CUDA/CARLA；无 `__pycache__`/`.pyc`；`test_extremedrive_contract.py` 通过且 `cpu_check_output.txt` 与 stdout 完全一致。
3. **许可**：paper CC BY-NC-ND 4.0；HF 数据 CC BY-NC 4.0 gated；repo LICENSE 986B 项目代码/额外标注无公开再分发许可，vendored 依赖原许可；CAN zip 未下载；数据/权重未下载。
4. **边界**：真实世界数据集+执行式轨迹基准/工具链；无神经策略/教师权重；非 S7 fixed-rig 6V+5 radar/LiDAR、非 CARLA0.9.16/B2D0.0.4/S5 work-zone/LEAD；不改 S7/S5 路线。

---

## 4. 对 S7/S5 的判断

**S7/S5：真实安全关键/恶劣条件驾驶数据集与执行式规划基准 watchlist，不是部署候选/教师。**
- 可借鉴：真实紧急机动/低附着/雪/湿/低光场景采集与标注（完整场景地图、3D 轨迹 ID、CoC）；共享 LQR+7DOF 执行器/摩擦条件（.30/.60/.85）评估替代单纯轨迹误差；碰撞/道路合规/TTC 1s 与 0.5s/进度/舒适/关键成功率指标与复合分；等训练量关键数据增广对照（routine/mixed）、源场景级 bootstrap CI；CAN 信号与隐私模糊治理；基准 toolkit 与接口设计。
- 不可直接用于 S7/S5：HF 数据集 gated/CC BY-NC 4.0 未下载、repo 项目代码/标注无公开再分发许可；shapely 缺失全测试未过/benchmark 未运行；仅单 4s 非反应规划、无顺序重规划/反应式交通；传感器为实车 6 相机+120° LiDAR+CAN 非 fixed-rig 6V+5 radar/LiDAR；无 CARLA0.9.16/B2D0.0.4/S5 work-zone/LEAD/安全认证；**不改 S7 AlignDrive→SparseDriveV2→HiP-AD 顺序、SafeDriveVLA fallback 或 S5 LEAD/CaRL 教师路线。**

---

## 5. 校验

`experiments/ad_models/test_extremedrive_contract.py` 已运行通过（CPU-only；无 GPU/CUDA/CARLA/权重/数据）：
- 快照 6 根文件+`code/` 108 文件/336,756B（68 Python/3,771 行；21 MD；3 YML；3 JSON；3 SH；TOML；.in；LICENSE；.gitignore；.gitattributes；.ipynb；.jsonl；NAVSIM_LICENSE；NUPLAN_LICENSE；NOTICE.txt）；排除 assets/ 5,212 blobs/115,259,229B + docs/media/ 5 文件/3,082,416B；无二进制/权重/数据/PDF/媒体；无 `__pycache__`/`.pyc`。
- 68 Python AST、3 YAML safe_load、3 shell `bash -n`、`tests.test_agent_api` 2 tests OK 通过；`cpu_check_output.txt` 与测试 stdout 完全一致。
- 事实文件：`repos/ad_models/extremedrive/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md,commits.txt,cpu_check_output.txt}`。

---

## 6. 证明了什么 / 没证明什么

### 证明

- arXiv 2611.20574v1（2026-11-16，cs.RO+eess.SY，HTML 5 图/5 表，paper CC BY-NC-ND 4.0，10 作者清华/西部智车）；项目页 HTTP 200；GitHub `XinhanLi21/ExtremeDrive` commit `a564bab...`（42 commits/0 tags/0 releases，license Other/NOASSERTION，tree 5363 entries/5325 blobs/118,678,401B raw，snapshot 108 文件全部文本/代码保留、排除 assets 数据与 docs/media）；68 Python/3 YAML/3 shell/2 agent tests 通过；未实测。
- 数据组成/传感器/589 场景/关键数据统计、执行式协议指标、Tables I–V 数值、许可/隐私边界；未实测。

### 没证明

- HF 数据集/annotations/context/splits/CAN zip 下载与读取、基准 smoke/评测管线、shapely 安装后 17 tests 全通过、外部 baseline 权重（HyperDiffusion/SimLingo/Latent TransFuser/DiffusionDrive/TransFuser）、Tables I–V/图1–5 复现、真实车复采、CARLA0.9.16/B2D0.0.4/fixed-rig6V/S5/LEAD 迁移或安全认证；**未实测**。
