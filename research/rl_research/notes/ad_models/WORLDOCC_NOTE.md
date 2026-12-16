# WorldOcc：面向多样化可学习交通的实时占用闭环仿真器与评测基准（哈工大/中关村实验室/北航；无学习世界模型的政策-场景解耦 + 误差有界刚体算子 Ego Warp-Recenter / Actor Erase-Print + 可插拔 actor 策略网络；Occ3D-nuScenes Avg IoU/mIoU 75.6/74.1 @1270 FPS、16s 长时域；WorldOcc-Bench 占用规划器闭环基准与 RLFT 后训练；CC BY 4.0；paper-only 代码待发布；occupancy environment/benchmark watchlist）

更新：2026-12-17  
来源：arXiv **2611.36881v1**（2026-11-27；cs.AI；无 comments/journal reference；HTML 全文 **28 编号表/13 图**；PDF 未下载、页数未本地核验；paper **CC BY 4.0**；无 venue/journal ref）；作者 Cong Feng、Jiakai Wang、Haozheng Wang、Pu Feng、Xuesong Bai、Hui He、Xianglong Liu（哈尔滨工业大学；中关村实验室；北京航空航天大学）；**paper-only**：abs/HTML 无 repo/project/code/weights/data URL；HTML 可复现声明称 “Code is prepared for release; experimental archives and weights are supplied separately”、脚注 “Code will be released.”（无链接）；GitHub 精确标题检索 **0**（2026-12-17）；snapshot 仅 4 元数据文件；无本地 GPU/Occ3D/nuScenes/Waymo/nuPlan-Occ/CARLA-SC/planner 运行（**未实测**）。  
结论先行：现有占用仿真器多建立在学习世界模型上，将场景演化与交通参与者（actor）决策纠缠，难同时做到实时、高保真、长时域和多样化可学习交通。**WorldOcc** 提出**不使用学习世界模型**的占用仿真器：① **政策-场景解耦架构**：场景转移与 actor 策略独立建模，转移负责保真、策略负责多样/灵活；② **误差有界刚体算子转移**：**Ego Warp-Recenter**（在受控 driven-vs-GT 位姿偏差下，从同一时刻记录参考重建占用状态并 warp/recenter；GPU-resident 约 1270 FPS RTX4090）与 **Actor Erase-Print**（擦除 actor 体素并打印重驱动 actor，避免递归体素标签预测的误差累积）；ego 用 iLQR 解一次/占用帧并以固定 20Hz 自行车模型执行；actor 用 IDM 启发式 waypoint-following unicycle 控制器；③ **可插拔 actor 策略网络**：在仿真器内学习并部署 normal→adversarial 交通行为（PPO RL actor+critic 91K 参数，1×RTX4090 0.93M steps；BC 78K 参数，1×RTX4090 300 episodes）；④ **WorldOcc-Bench**：首个面向占用规划器的多样化交通闭环基准，通过冻结 I2-tokenizer 占用 latent 桥接 OccWorld/Ego-MLP/Go-Straight/BEV-Planner+/++/DiffusionDrive/ResWorld/SSR/WorldEngine（BC/RLFT）等规划器；指标 WorldOcc-Score（NC/DAC/TTC/Comf/RC 子分 + recorded/normal/adversarial/overall 分数）与开环 L2/collision。评测：Occ3D-nuScenes（150 scenes/6,019 frames/2Hz/0.4m voxel/200×200×16/18 类）与 Occ3D-Waymo（202 scenes/~39,987 frames/10Hz+2Hz）；CARLA-SC 16 帧/1.6s 生成器组合保真；nuPlan-Occ mini 30 scenes 转移一致性。结果（论文 HTML，未实测）：**Table 2 Occ3D-nuScenes** Avg IoU/mIoU **WorldOcc 75.6/74.1 @1270 FPS**（1/2/3/8/16s 75.1/74.9、76.1/74.5、75.8/74.8、75.4/72.6、74.5/73.9；log-replay 上限 100/100）vs I2-World 49.80/39.73 @37.0 FPS、DOME 36.36/27.10 @6.5 FPS、OccWorld 26.63/17.14 @18.0 FPS、DynamicCity 30.0/21.6；**Table 3 Occ3D-Waymo** Avg IoU/mIoU WorldOcc 2Hz **95.44/95.29**、10Hz **92.84/91.65** vs I2-World zero-shot 52.36/36.38、60.97/43.73；**Table 4 训练成本**：WorldOcc RL 91K 参数/1×RTX4090/0.93M steps、BC 78K/1×RTX4090/300 episodes vs DOME 32×RTX4090/2000 epochs、OccWorld 8×RTX4090/200 epochs、I2-World 48 epochs；**Table 5 WorldOcc-Bench** overall WorldOcc-Score：GT-Following 人类参考 .807（recorded .864/normal .804/adv .753；L2 0/coll 0）、WorldEngine RLFT .281、BC .263、BEV-Planner++ .248、BEV-Planner+ .246、DiffusionDrive .242、Go-Straight .224、SSR .207、OccWorld .189（L2 .63m/coll 3.18%）、Ego-MLP .183、ResWorld .034；**Table 19 RLFT** WorldEngine recorded score IL base .273 → n=1 .293 → **n=2 .309（最优）** → n=3 .255 … n=6 .251；**Table 27 CARLA-SC 16f/1.6s** 10 个 DynamicCity 样本生成器组合 mean IoU .983±.005/mIoU .943±.018 vs recorded CARLA-SC .988/.958（gap .004/.014）；**Table 28 nuPlan-Occ mini** 1s IoU/mIoU/Lane .9015/.6697/.8689、5s .8905/.6359/.8522、10s .8814/.6166/.8394、20s .8805/.6248/.8307。审计/边界/局限：**paper-only** 无 repo/代码/权重/数据；GitHub 精确标题检索 0；snapshot 4 元数据文件；`test_worldocc_contract.py` 通过；paper **CC BY 4.0**；外部 Occ3D/nuScenes/Waymo/I2-tokenizer/planner/CARLA-SC/nuPlan-Occ 等条款独立；局限：仅占用空间，不做传感器级渲染/感知评测（占用需经 UniScene/AnyScene 等渲染到相机/LiDAR）；GT occupancy 输入参考不是学习规划器的数学上界；不建模感知误差/传感不确定性，无 matched GT-vs-predicted 对比；转移条件标签差界不保证低反事实误差/有界累积位姿漂移；“diverse traffic” 指 actor 行为/道路拓扑，天气不在占用模态内；描述性运动学统计不验证舒适性/物理可行性（横向加速度上四分位 4.97 m/s²）；代码未发布；1270 FPS 仅 GPU-resident Ego Warp-Recenter 算子（不含 controller/actor editing/tokenizer/planner）；非 CARLA0.9.16/B2D0.0.4/fixed-rig6V+LiDAR+5radar/S5 work-zone/LEAD。**S7/S5：environment/benchmark watchlist**（可借鉴无学习世界模型的占用闭环仿真、长时域误差有界刚体算子、可学习 normal/adversarial traffic、WorldOcc-Bench/RLFT 后训练环境；不是 S7 6V 模型或 S5 教师；不改 AlignDrive→SparseDriveV2→HiP-AD 顺序、SafeDriveVLA 单前视 fallback 或 S5 LEAD/CaRL 教师路线）。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **WorldOcc: A Real-Time Occupancy Simulator Towards Closed-Loop Evaluation with Diverse and Learnable Traffic Behaviors** |
| arXiv/状态 | **2611.36881v1**（2026-11-27；cs.AI；无 comments/journal ref；HTML 28 编号表/13 图；PDF 未下载、页数未本地核验；paper CC BY 4.0） |
| 作者/单位 | Cong Feng、Jiakai Wang、Haozheng Wang、Pu Feng、Xuesong Bai、Hui He、Xianglong Liu（哈尔滨工业大学；中关村实验室；北京航空航天大学） |
| 代码/数据 | **paper-only** 无 repo/code/weights/data URL；HTML “Code is prepared for release/Code will be released” 无链接；GitHub 精确标题检索 0；snapshot 4 元数据文件；无本地 GPU/Occ3D/nuScenes/Waymo/nuPlan-Occ/CARLA-SC 运行 |
| 方法/评测 | 政策-场景解耦、无学习世界模型；Ego Warp-Recenter + Actor Erase-Print 刚体算子；PPO/BC actor 策略（91K/78K 参数）；iLQR 20Hz ego；WorldOcc-Bench 占用规划器闭环基准（I2-tokenizer 桥接）；Occ3D-nuScenes/Waymo、CARLA-SC、nuPlan-Occ mini |

---

## 2. 方法/结果（论文 HTML，未实测）

- **方法**：见上（政策-场景解耦；误差有界刚体算子；可插拔 actor 策略；WorldOcc-Bench 指标/规划器）。
- **关键结果**：

| 结果（未实测） | 数值/内容 | 说明 |
|---|---|---|
| Table 2/3 占用保真 | nuScenes Avg IoU/mIoU **75.6/74.1 @1270 FPS** vs I2-World 49.80/39.73@37FPS、DOME 36.36/27.10@6.5FPS、OccWorld 26.63/17.14@18FPS；Waymo 2Hz 95.44/95.29、10Hz 92.84/91.65 | 16s 长时域；log-replay 100/100 |
| Table 5 WorldOcc-Bench | GT-Following .807；WorldEngine RLFT .281/BC .263；BEV-Planner++ .248；DiffusionDrive .242；OccWorld .189（.63m/3.18%）；ResWorld .034 | 150 闭环场景；RLFT n=2 .309 最佳 |
| Table 4/27/28 | RL 91K 参数/1×RTX4090/0.93M steps vs DOME 32×RTX4090/2000 epochs；CARLA-SC 16f mean IoU .983±.005/mIoU .943±.018 vs recorded .988/.958；nuPlan-Occ 1s .9015/.6697/.8689→20s .8805/.6248/.8307 | 训练成本低；生成器组合/转移一致性 |
| 局限/许可 | 仅占用空间无传感器渲染/感知；GT occupancy 输入/无感知误差；转移界不保证反事实/累积漂移；代码未发布；1270 FPS 仅算子；CC BY 4.0；非 CARLA0.9.16/B2D/S7/S5/LEAD | 未实测 |

---

## 3. 代码级审计/许可/边界

1. **可用性/许可**：**paper-only**；无 repo/project/code/weights/data URL；HTML 称代码 prepared for release/Code will be released 但无链接；GitHub 精确标题检索 0；无根 LICENSE 可核；paper **CC BY 4.0**；外部 Occ3D/nuScenes/Waymo/I2-tokenizer/planner/CARLA-SC/nuPlan-Occ 条款独立；snapshot 4 元数据文件；`test_worldocc_contract.py` 通过；无本地 GPU/数据/规划器运行。
2. **代码级边界**：无源码/配置/权重，无法 AST/执行/复现；全部 Table 1–28 与结果均论文 HTML 报告。
3. **边界**：占用空间闭环仿真器/占用规划器基准（非相机/6V+LiDAR 传感器级 CARLA0.9.16/B2D0.0.4 环境）；GT occupancy 输入/无感知误差建模；无 S7/S5 work-zone/LEAD 语义。

---

## 4. 对 S7/S5 的判断

**S7/S5：environment/benchmark watchlist，不是部署候选/教师。**
- 可借鉴：① 无学习世界模型的“记录参考+误差有界刚体算子”占用长时域仿真（Ego Warp-Recenter + Actor Erase-Print）避免递归预测漂移；② 政策-场景解耦，可独立替换 actor 策略学习 normal/adversarial 交通并做压力测试；③ WorldOcc-Bench 提供闭环占用规划器评测与 RLFT 后训练信号（WorldEngine RLFT n=2 .309 vs IL .273），可参考其留一/多类规划器比较和 WorldOcc-Score 设计；④ 极低训练成本（91K 参数/1×4090/0.93M steps）适合作为轻量环境研究参考。
- 不可直接用于 S7/S5：占用-only、无相机/LiDAR/radar 传感器渲染与感知误差；GT occupancy 输入；无感知不确定性；无代码/权重/数据；CARLA-SC 仅生成器组合小规模保真，不是 CARLA0.9.16/B2D0.0.4/fixed-rig6V/S5/LEAD；不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线。

---

## 5. CPU-only 校验

`experiments/ad_models/test_worldocc_contract.py` 已运行通过（CPU-only 读 snapshot/论文 HTML 元数据，无代码/权重/数据/GPU/Occ3D/CARLA）：

```text
OK: WorldOcc paper/HTML metadata/license contract check (CPU only).
  arXiv 2611.36881v1 (2026-11-27, cs.AI, no comments/journal ref; HTML 28 numbered tables/13 figures; PDF not downloaded; paper CC BY 4.0; Harbin Institute of Technology/Zhongguancun Laboratory/Beihang University; 7 authors)
  paper-only: no repo/project/code/weights/data URL (HTML says Code is prepared for release/Code will be released); GitHub exact-title search 0; snapshot 4 metadata files; no GPU/Occ3D/nuScenes/Waymo/nuPlan-Occ/CARLA-SC run
  method: real-time semantic-occupancy closed-loop simulator without learned world model: policy-scene disentangled architecture; error-bounded rigid-operator transition Ego Warp-Recenter + Actor Erase-Print reconstructs occupancy from same-time recorded reference; plug-and-play actor policy network (PPO RL 91K params 1xRTX4090 0.93M steps/BC 78K 300 episodes); iLQR ego 20Hz bicycle; IDM-inspired unicycle actors; WorldOcc-Bench occupancy-planner benchmark with diverse/learnable traffic via frozen I2-tokenizer
  results (paper HTML, 未实测): Occ3D-nuScenes Avg IoU/mIoU 75.6/74.1 FPS1270 (Ego Warp-Recenter operator) vs I2-World49.80/39.73/37.0FPS, DOME36.36/27.10/6.5FPS, OccWorld26.63/17.14/18.0FPS, DynamicCity30.0/21.6; Occ3D-Waymo 2Hz95.44/95.29, 10Hz92.84/91.65 vs I2-World zero-shot52.36/36.38,60.97/43.73; WorldOcc-Bench overall GT-Following .807, WorldEngine RLFT .281/BC .263, BEV-Planner++ .248, DiffusionDrive .242, OccWorld .189(.63m/3.18%), Ego-MLP .183; RLFT n=2 .309 best vs IL .273; CARLA-SC 16f mean IoU .983±.005/mIoU .943±.018 vs recorded .988/.958; nuPlan-Occ mini 1s .9015/.6697/Lane .8689 to 20s .8805/.6248/.8307
  caveats: occupancy-only no sensor rendering/perception; GT occupancy input warning/no perception-error model; transition bound not counterfactual/cumulative-drift guarantee; weather outside modality; code not released; no CARLA0.9.16/B2D0.0.4/fixed-rig6V/S5/LEAD; environment/benchmark watchlist; not S7/S5; 未实测
```

事实文件：`repos/ad_models/worldocc/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md}`。

---

## 6. 证明了什么 / 没证明什么

### 证明

- arXiv 2611.36881v1（2026-11-27）、cs.AI、无 comments/journal ref、HTML 28 编号表/13 图、PDF 未下载、paper CC BY 4.0、作者/单位；
- paper-only 无 repo/代码/权重/数据，HTML 称代码待发布，GitHub 精确标题检索 0；
- 方法（无学习世界模型、刚体算子、actor 策略、WorldOcc-Bench）、Table 1–28 关键结果与局限；未实测。

### 没证明

- 代码/权重/数据/仿真器复现、Occ3D/Waymo/nuPlan-Occ/CARLA-SC/WorldOcc-Bench 结果复现、1270 FPS 实际环境、传感器级渲染/感知或 S7/S5 迁移。**未实测**。
