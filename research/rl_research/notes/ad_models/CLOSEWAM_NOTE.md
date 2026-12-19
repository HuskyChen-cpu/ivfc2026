# CLoSe-WAM（USC/Woven by Toyota/Toyota Research Institute；驾驶 world-action model 闭环自校正：慢循环 ① 重建训练日志模拟器中 WAM 先驾 1–3s 后特权规则教师接管、计划+沿教师路径渲染视频监督；② 反事实事件/双生对（前车刹停/切入/路边车起步 vs 继续）教师只看当前状态无未来剧本；快循环部署时不重训，用最近 K=4 有效区间最小二乘拟合转向增益 g（r_k≈g a_k），横向 y 乘 m=clip(1/g,1,2.5)；NavSafe v0.1.0 280 场景 DS：4B 43.67→70.99、16B 50.05→75.78；Navhard-CL 421 场景 16B DS 62.16→64.58；paper arXiv nonexclusive-distrib 1.0；GitHub ffengc/CLoSe-WAM 仅 README+5 GIF+2 PNG、无代码/权重/checkpoint/LICENSE，snapshot 4 元数据文件；S7/S5 闭环 WAM 自校正方法 watchlist）

更新：2026-12-18  
来源：arXiv **2612.05381v1**（提交 2026-12-03；cs.CV+cs.RO；无 comments/journal ref；HTML **4 图/5 表**；PDF 未下载、页数未本地核验；paper **arXiv nonexclusive-distrib 1.0**）；11 作者 Fengcheng Yu、Dhruv Parikh、Thang Vu、Maulik Bhatt、Yu Zeng、Junjie Ye、Igor Vasiljevic、Rowan Thomas McAllister、Charles C Ochoa、Yue Wang*、Vitor Campagnolo Guizilini*（*equal advising；University of Southern California；Woven by Toyota；Toyota Research Institute）；项目页 **`https://ffengc.github.io/CLoSe-WAM/`**；GitHub **`ffengc/CLoSe-WAM`** main commit **`b431001f365f165bfe8eca39121886354d22aad4`**（2026-12-11T22:14:20Z "README: add project page link"; created 2026-12-04T03:28:21Z；pushed 2026-12-11T22:14:22Z；API size 41,174KB；1 star/0 forks；**license None，无根 LICENSE**；2 commits；0 releases；tree **9 entries/8 blobs/19,265,895B raw** = `README.md` 6,454B + 5 GIF + 2 PNG 19,259,441B；**仅 README+媒体，无实现代码/权重/checkpoint**）。Snapshot **4 元数据文件**（`ABSTRACT.md`、`FACTS.json`、`SOURCE.md`、`repo_audit.json`），无 `code/`、无 `cpu_check_output.txt`；无权重/数据/PDF 下载。

结论先行：驾驶 world-action model（WAM）联合生成未来视频与自车 4 秒 waypoint 计划，但只在人类日志上训练，看到的是“人类动作的结果”而非“自己计划被执行后的结果”，闭环时计划与执行脱节。**CLoSe-WAM** 给出慢-快两个闭环自校正循环。**慢循环（训练）**：基座为 Cosmos 3 4B/16B WAM，在 NAVSIM navtrain 日志上训练。第一轮由 WAM 在“从训练日志重建的模拟器”里驾驶 1–3s 后交由特权规则教师（可读自车位姿、人类日志路线/速度；纯追踪+速度修正+每步运动学 rollout/replan）接管；对每个 `t>=t_h` 采样 `(o_t, tau*_t, v*_t)`：目标计划=教师未来 4s 在自车系下的轨迹，目标视频=沿教师实际执行路径渲染的相机帧，`D_rec` 并入人类日志，计划与视频都用 flow matching 损失；每段 7s（限于重建可靠区），采集时按 waypoint 精确移动车辆（无控制器动力学），并选取部分段对 WAM 计划做约 1m 横向/几度航向偏移。第二轮为**反事实事件/双生对**：同场景跑两次，其中一辆脚本车在 `t_e` 改变行为（前车刹停、邻道切入、路边停靠车驶出），双生继续原行为；WAM 部分段驶到 `t_e` 后 1–2s 再交教师，教师只看到当前他车位置/速度、无未来事件剧本；只取 `t>=t_h` 且 `t>t_e`、按仿真时间配对的样本作计划+视频监督（9.5s 段）。4B 第一轮 `D_rec` 5,475 样本/274 场景，第二轮 `D_pair` 1,882 对/101 场景；每轮 10k steps；4B 1 步去噪、16B 4 步。**快循环（部署，不重训/不建控制器模型）**：每完成一个重规划区间 k，取第二 waypoint 方位角 `a_k=atan2(y_2,x_2)` 作请求转向代理，记录实际航向变化 `r_k`；在最近 K=4 个有效区间（请求转向≥0.5°、g 下限 0.3；4B 初值 g0=1，16B 初值 0.5 且 4 个采样计划取平均）用最小二乘拟合 `r_k≈g a_k`；将下一计划所有 waypoint 的横向 y 乘以 `m=clip(1/g,1,2.5)`、纵向 x 不变，再交给控制器。**它只放大计划中已有转向**，不能减弱过度转向或修正坏计划。评测： **NavSafe v0.1.0** 280 个闭环场景/28 类事件（0.5s 重规划、benchmark 跟踪控制器；Table I CLoSe-WAM 3 seeds，基座 WAM/消融/Navhard 单 seed）；**Navhard-CL/Navhard-Base 421 场景**由 DreamStream 生成式模拟器渲染（物理 rollout+视频渲染；不用快循环）。结果（论文 HTML v1，**未实测**）：Table I NavSafe DS/DE/Comf./TC/VRUC/TV/TI：Base WAM 4B 43.67/171.67/92.75/17.00/15.00/16.36/6.67 → **CLoSe-WAM 4B 70.99 (+27.3)/188.84/90.65/59.33/51.67/58.48/37.78**；Base WAM 16B 50.05/173.02/92.48/24.00/17.50/39.09/16.67 → **CLoSe-WAM 16B 75.78 (+25.7)/190.19/94.28/65.67/51.67/64.24/43.33**；SR 15.4%→55.6%（4B）、28.2%→60.7%（16B）；对比 LTF 53.04、DiffusionDrive 44.77、DrivoR 64.74、SparseDriveV2 65.26、MTDrive-mtGRPO 55.86、GTRS-Dense-V2-99 64.27、GTRS-Dense-V2-99 SimScale 73.54、DriveLaW 34.68、DriveVLA-W0 45.06、SimWAM-RL 55.41、SimWAM 57.53。Table II Navhard-CL 421（DS/EPDMS/RC，16B 无快循环）：Base 62.16/73.50/85.51、**CLoSe-WAM 16B 64.58/74.81/86.70**、LTF 53.28/67.84/77.93、DiffusionDrive 59.68/72.98/81.37、DiffusionDriveV2 58.35/67.52/85.48、DrivoR 46.21/68.64/66.28。Table III 第一轮消融（4B 无校正，DS/SR）：base 43.7/15.4%、仅教师驱动 42.6/14.3%、固定离线恢复数据 44,866 SimScale 样本 41.7/12.5%、仅计划监督 52.5/32.1%、**闭环恢复示范 55.5/37.1%**；35 个留出场景×左/右共 70 次横向推离（计划侧移约 1.1m）后 5s 中位剩余偏移 base 89% vs 训练后 13%（例子 base 1.2m→5s 后 2.0m，训练后 2s 内回正）。Table IV 第二轮事件消融（4B 有校正，DS 事件/无事件/干预）：无事件 44.8/67.7/42.2、仅事件无双生 45.3/68.8/44.7、**带双生 53.0/71.5/46.4**；805 对留出双生场景中，无双生模型在双生样本上对未来 4s 少走 >5m 的比例 34% vs 带双生 2%。Table V 执行校正（4B NavSafe，无→有，ΔDS）：Base 43.7→47.7（+4.0）、+恢复 55.5→72.4（+16.9）、+反事实对 58.4→72.7（+14.3）、LTF 51.5→56.5（+5.0）、DrivoR 62.8→69.3（+6.5）、SimWAM 55.6→69.8（+14.2）；计划转向完成率中位 52%→93%，驶出可行驶区域结束 108→49（base 转向完成率 47%→95% 但 162/280 仍驶出）。局限：无独立 Limitations 章节；NavSafe v0.1.0/Navhard-CL 421 仅两基准，基座 WAM/消融/Navhard-CL 单 seed；模拟器从训练日志重建、7s/9.5s 短段、采集精确 waypoint 执行绕过控制器动力学；特权教师只看当前他车状态、无未来事件剧本；每对仅一辆脚本车改变行为；快循环线性转向增益假设、K=4、转向≥0.5°、g≥0.3、m≤2.5，只放大横向 y，不能修坏计划或过度转向；未报训练算力/GPU 小时/延迟/显存；无真实车/恶劣天气/安全认证；无代码/权重/checkpoint/许可；非 CARLA0.9.16/B2D0.0.4/fixed-rig6V/S5/LEAD。**S7/S5 闭环 WAM 自校正方法 watchlist**，不是策略/教师。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **CLoSe-WAM: Closed-Loop Self-Correction for World-Action Driving Models** |
| arXiv/状态 | **2612.05381v1**（2026-12-03；cs.CV+cs.RO；无 comments/journal ref；HTML 4 图/5 表；PDF 未下载；paper arXiv nonexclusive-distrib 1.0） |
| 作者/单位 | Fengcheng Yu、Dhruv Parikh、Thang Vu、Maulik Bhatt、Yu Zeng、Junjie Ye、Igor Vasiljevic、Rowan Thomas McAllister、Charles C Ochoa、Yue Wang*、Vitor Campagnolo Guizilini*（*equal advising）；USC；Woven by Toyota；Toyota Research Institute |
| 项目/代码/许可 | 项目页 `https://ffengc.github.io/CLoSe-WAM/`（仅 arXiv/PDF/Code/BibTeX 链接，无权重）；GitHub `ffengc/CLoSe-WAM` main commit `b431001f365f165bfe8eca39121886354d22aad4`（2026-12-11；2 commits；0 releases；API 41,174KB；1 star/0 forks；**license None/无根 LICENSE**；tree 9 entries/8 blobs/19,265,895B raw = README 6,454B + 5 GIF + 2 PNG 19,259,441B）；**仅 README/媒体，无代码/权重/checkpoint**；snapshot 4 元数据文件，无 `code/`、无 `cpu_check_output.txt` |
| 方法/评测 | Cosmos 3 WAM 4B/16B（NAVSIM navtrain）；慢循环 ① 重建训练日志模拟器+特权规则教师恢复示范 ② 反事实事件/双生对；快循环在线执行校正（K=4 最小二乘 g，横向 y×clip(1/g,1,2.5)）；NavSafe v0.1.0 280 场景 + Navhard-CL 421 场景 DreamStream |

---

## 2. 方法/结果（论文 HTML v1，未实测）

- **慢循环训练**：基座 Cosmos 3 4B/16B 在 NAVSIM navtrain 日志上训练，输入近期前视相机帧+自车状态+导航指令，联合生成 4s waypoint 计划与未来视频；第一轮 WAM 在从训练日志重建的模拟器里驾驶 1–3s（`t_h` 交接）后由特权规则教师（自车位姿、人类日志路线/速度；纯追踪+速度修正+运动学 rollout/replan）接管；对每个 `t>=t_h`（且剩余≥4s）取 `(o_t,tau*_t,v*_t)`，目标计划=教师未来 4s 自车系轨迹，目标视频=沿教师实际执行路径渲染的相机帧；`D_rec` 并入人类日志；flow matching 计划+视频损失；7s 段；采集时直接按 waypoint 移动车辆；部分段把 WAM 计划横向偏移约 1m/航向偏几度；也采集教师全程驱动（`t_h=0`）段。第二轮同场景事件/双生对：一辆脚本车在 `t_e` 前车刹停/邻道切入/路边停靠车驶出，双生保持原行为；WAM 驶到 `t_e` 后 1–2s 交教师（教师仅见当前他车位置/速度、无未来事件剧本）；只取 `t>=t_h` 且 `t>t_e` 并按仿真时间配对样本，计划+视频监督；9.5s 段；`D=D_human∪D_rec∪D_pair`；4B 规模 `D_rec` 5,475 样本/274 场景、`D_pair` 1,882 对/101 场景；每轮 10k steps；4B 1 步、16B 4 步去噪。
- **快循环部署校正**：不重训、不建控制器模型；每完成区间 k 计算请求方位 `a_k=atan2(y_2,x_2)`（第二 waypoint）与实际航向变化 `r_k`；在最近 K=4 个有效区间（请求转向≥0.5°；g 下限 0.3；初值 4B g0=1、16B g0=0.5 且 16B 取 4 个采样计划平均）最小二乘拟合 `r_k≈g a_k`；下一计划所有 waypoint 横向 y 乘 `m=clip(1/g,1,2.5)`，纵向 x 不变；只增强已有转向，不能削弱过度转向或修坏计划。算法称同样可套到 LTF/DrivoR/SimWAM 等计划器。
- **评测/结果**：NavSafe v0.1.0（280 闭环场景/28 事件类型；0.5s 重规划；benchmark 跟踪控制器；CLoSe-WAM 3 seeds，其余单 seed）；Navhard-CL/Navhard-Base 421 场景由 DreamStream 物理 rollout+视频渲染（16B 不用快循环）；指标 DS/DE/Comf./TC/VRUC/TV/TI、EPDMS/RC、SR；附表 Table I–V 全部数值见上（4B 70.99、16B 75.78；Navhard 64.58/74.81/86.70；消融 55.5 vs base 43.7 vs teacher 42.6 vs fixed offline 41.7 vs plan-only 52.5；事件/双生 53.0 vs 44.8/45.3；校正增益 +4.0/+16.9/+14.3/+5.0/+6.5/+14.2；转向完成 52%→93%、off-road 108→49；70 推离 89%→13%）。35 场景推离与 805 留出双生对诊断见 Table III/IV。
- **局限**：无独立 Limitations；仅 NavSafe v0.1.0 与 Navhard-CL 421；基座 WAM/消融/Navhard-CL 单 seed；模拟器由日志重建、7s/9.5s 短段、精确 waypoint 执行；教师具特权但无未来剧本；事件对只改一辆脚本车；快循环线性转向增益、K=4、g≥.3、m≤2.5、只能放大横向 y；无算力/GPU/延迟；无真实车/恶劣天气/安全认证；无代码/权重/checkpoint/许可；非 CARLA0.9.16/B2D0.0.4/fixed-rig6V/S5/LEAD。

---

## 3. 代码/许可/审计/边界

1. **许可**：paper **arXiv nonexclusive-distrib 1.0**；GitHub **license None/无根 LICENSE**（README+媒体无代码许可）；外部 Cosmos 3 基座、NAVSIM、NavSafe、Navhard-CL、DreamStream、SimScale 与基线计划器（LTF/DiffusionDrive/DrivoR/SparseDriveV2/MTDrive/GTRS/DriveLaW/DriveVLA-W0/SimWAM）各自条款；无代码/权重/数据发布。
2. **CPU-only 审计（2026-12-18）**：arXiv v1 abs/HTML（4 图/5 表）+ 项目页 + GitHub repo/tree/commits/README 元数据；snapshot 仅 4 元数据文件，无 `code/`、无 `cpu_check_output.txt`；无权重/checkpoint/数据/PDF 下载；无代码可执行；无 GPU/CUDA/CARLA；无 `__pycache__`/`.pyc`；`test_closewam_contract.py` 通过。
3. **边界**：官方 repo 是 README-only（5 GIF/2 PNG），项目页仅链接 arXiv/PDF/Code/BibTeX，无 checkpoint/权重；依赖外部 Cosmos 3 4B/16B、NAVSIM navtrain、重建模拟器/特权教师、NavSafe/Navhard/DreamStream；非 CARLA0.9.16/B2D0.0.4/fixed-rig6V/S5 runtime/LEAD；不改 S7/S5 路线。

---

## 4. 对 S7/S5 的判断

**S7/S5：闭环 WAM 自校正训练/校正方法 watchlist，不是部署候选/教师。**
- 可借鉴：慢循环“模拟器内 WAM 先驾→特权教师接管”的恢复示范及沿教师路径渲染视频监督；反事实事件/双生对构造（防止无事件场景误减速）；只取 `t>t_e` 且按时间配对；用推离/剩余偏移/计划转向完成率/off-road 数做消融诊断；部署时不重训的在线执行校正 `r_k≈g a_k` 与横向幅度放大（有上限、只加强转向）；Table III–V 的逐一消融。
- 不可直接用于 S7/S5：无公开代码/权重/checkpoint/许可；依赖外部 Cosmos 3 4B/16B WAM、NAVSIM navtrain、训练日志重建模拟器、特权教师、NavSafe v0.1.0/Navhard-CL/DreamStream；无训练算力/延迟/显存；快循环不能减过度转向/修坏计划且 m≤2.5；基座/消融/Navhard 单 seed、无真实车/天气/安全认证；非 CARLA0.9.16/B2D0.0.4/fixed-rig6V/S5 work-zone/LEAD；**不改 S7 AlignDrive→SparseDriveV2→HiP-AD 顺序、SafeDriveVLA fallback 或 S5 LEAD/CaRL 教师路线。**

---

## 5. 校验

`experiments/ad_models/test_closewam_contract.py` 已运行通过（CPU-only；无 GPU/CUDA/CARLA/权重/数据）：
- 快照仅 4 元数据文件（`ABSTRACT.md`、`FACTS.json`、`SOURCE.md`、`repo_audit.json`）；无 `code/`、无 `cpu_check_output.txt`；无 `__pycache__`/`.pyc`。
- 事实文件：`repos/ad_models/closewam/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md}`。

---

## 6. 证明了什么 / 没证明什么

### 证明

- arXiv 2612.05381v1（2026-12-03，cs.CV+cs.RO，无 comments/journal ref，HTML 4 图/5 表，paper arXiv nonexclusive-distrib 1.0，11 作者 USC/Woven by Toyota/TRI，Yue Wang/Vitor Guizilini 共同指导）；项目页；GitHub `ffengc/CLoSe-WAM` commit `b431001f...`（README 6,454B + 5 GIF + 2 PNG，license None，2 commits，tree 9 entries/8 blobs/19,265,895B raw，无代码/权重/checkpoint）；snapshot 4 元数据文件。
- 方法（慢循环恢复示范/反事实双生对、教师特权范围、快循环 K=4 最小二乘 g/y 放大）、Tables I–V、消融与局限、保守 watchlist 边界；未实测。

### 没证明

- 代码/权重/checkpoint 复现、Cosmos 3 4B/16B 训练、NAVSIM navtrain、重建模拟器/教师/数据生成、NavSafe/Navhard-CL/DreamStream 闭环、Tables I–V/图1–4 复现、70 推离/805 双生对诊断、训练算力/延迟/显存、真实车/天气/安全认证、任何 CARLA0.9.16/B2D0.0.4/fixed-rig6V/S5/LEAD 迁移；**未实测**。
