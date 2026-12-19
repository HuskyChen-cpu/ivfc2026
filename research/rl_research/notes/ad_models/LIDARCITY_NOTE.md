# LidarCity：LLM agent 自动调参的程序化城市 LiDAR 模拟器（HSE/Yandex；用 Claude Opus 5.5 High effort 逆程序化建模城市，Blender 重建/资产、GET3D 车辆、AvatarCLIP+Mixamo 行人、Open3D raycasting+ego mask raydrop；推理无需 LLM/神经网络；KITTI-360/Waymo，3.3%/1.7% 数据，$19.02/序列、$106.54/区域；Table I FPVD 18.6/LidarDM JSD .079/MMD .75，Table II JSD .0577/MMD 9.87/ICP .0062/22FPS；paper CC BY 4.0；源码/视频 URL https://zyrianov.org/lidarcity 2026-12-18 HTTP 404、无官方 GitHub repo，snapshot 4 元数据文件；S7/S5 程序化 LiDAR 仿真/合成传感器资产 watchlist）

更新：2026-12-18  
来源：arXiv **2612.27206v1**（提交 2026-12-16；cs.CV；无 comments/journal ref；HTML **8 图/2 表**；PDF 未下载、页数未本地核验；paper **CC BY 4.0**）；作者 Anastasiia Lelekova*、Alexandra Ovsyannikova*、Anastasiia Leskova*、Daniil Baryshev*（Higher School of Economics；*共同一作、作者顺序随机）、Maksim Petukhov、Boris Kovalenko、Vlas Zyrianov（Yandex）；论文/HTML 称源码和视频可视化在 **`https://zyrianov.org/lidarcity`**，2026-12-18 抓取 **HTTP 404（GitHub Pages page not found）**；GitHub 仓库搜索 `LidarCity` total_count **3**，均无关：`hleong75/LidarCity`（MIT；创建 2026-01-25；城市地理空间 LiDAR 批量处理 CLI/PDAL toolbox，不是本论文），`MyMusicalMind/Lidarc`、`MPKaronde/MILO-Mobile-Indoor-Localization-Observer-`。无官方 repo/commit/代码许可；snapshot **4 元数据文件**（`ABSTRACT.md`、`FACTS.json`、`SOURCE.md`、`repo_audit.json`），无 `code/`、无 `cpu_check_output.txt`；无权重/数据/PDF 下载。

结论先行：合成 LiDAR 可缓解自动驾驶长尾；手工程序化模拟器场景少/贵，重建式方法依赖已采集真实区域且新视角差，端到端生成模型训练预算大/调参多/失败模式不清。**LidarCity** 用 frontier LLM agent 做**逆程序化建模**：① 真实驾驶序列在 Blender 中重建为 3D 场景并按城市分组提取高质量资产；② LLM 自动调优区域程序化 parcel 生成器与资产放置，匹配场景分布（每城市配置 θ_r，Fig.5 prompt）；③ 一旦调好，推理时**不再用 LLM/神经网络**；由矢量地图直接生成静态程序化场景，插入动态资产（车辆 GET3D；行人 AvatarCLIP+Mixamo 动画），组成 4D 场景；④ 放虚拟 LiDAR，用 Open3D raycasting，再用学习的 ego-vehicle mask 模拟 raydrop（或类似 LidarDM 的 raydrop 网络）。形式 `S=f(M,z; A_r,θ_r)`、`x_t=h(S,B_t,ξ_t; A_dyn)`。数据：KITTI-360 Karlsruhe 一个区域；Waymo Open Perception San Francisco/Phoenix；排除 Waymo `other` 序列；每区域 4 条序列取资产 +2 条调参 +4 条验证=10 条/区域；**KITTI-360 3.3%、Waymo 1.7%**（生成方法 <4% 数据）；无条件 KITTI-360 每方法约 2,000 扫描；条件 Waymo 对 202 条验证序列每帧生成一个合成 LiDAR 扫描；LiDM/LidarDM 与 R2Flow 评测脚本。LLM 成本：Claude Opus 5.5 High effort；12 次重建平均 60.5M tokens/序列（59.7M cached re-reads、0.55M cache writes、0.22M generated），**$19.02/重建序列**，平均 **$106.54/新区域 generator**；agent 随机性导致 generator 质量变化，继续 prompting 可改善。结果（论文 HTML v1，**未实测**）：**Table I KITTI-360 无条件**（LiDM 协议 FRD/FSVD/FPVD/JSD/MMD；LidarDM 协议 JSD/MMD）：LiDARGen 22.9/77.8/67.2/.112/3.03/.123/2.64；UltraLiDAR –/–/–/–/–/.132/.97；LiDM 32.8/19.3/22.3/.199/3.22/.190/4.66；R2Flow 49.1/30.6/30.9/.104/2.32/.147/3.32；LidarDM 61.7/42.3/37.1/.159/2.44/.119/1.67；**LidarCity 35.4/20.9/18.6/.108/2.57/.079/.75**（listed 中 FPVD 与 LidarDM 协议 JSD/MMD 最优；FRD/FSVD 与 LiDM 协议 JSD/MMD 非最优）；定性上远处小物体/墙面更锐利、LidarDM 细节粗/小物体有限。**Table II Waymo 条件生成**（steps/JSD/MMD/ICP Avg/FPS）：LiDARCrafter 256/.065/14.13/.120/.127；LaGen* 35/.075/19.19/.071/.402；Sensor2Sensor* 35/.047/5.210/.081/.421；LidarVerse 4/.046/4.390/.068/11.18；**LidarCity N/A/.0577/9.87/.0062/22**；text：JSD/MMD 在对比 SoTA 中第三（LidarVerse/Sensor2Sensor 更低），mesh 表示带来**最佳时序一致性（ICP Avg .0062）与最快 22 FPS**；摘要/结论称 competitive 定性与定量、**2× faster inference**、使用 <4% 数据、低成本 LLM 调参、推理无神经网络/LLM。局限（无独立 Limitations 章节）：仅 KITTI-360 Karlsruhe + Waymo SF/Phoenix 三个区域、每区域 10 条随机序列、排除 Waymo `other`；LLM 过程随机，结果可用后续 prompting 改善；需 Claude API/Blender/Open3D/GET3D/AvatarCLIP/Mixamo；仅输出 LiDAR 扫描，无相机/radar/planner/闭环/安全验证；Table I/II 非全部指标最优；源码/视频 URL 404、无官方 repo；无代码/权重/数据/PDF 下载；无本地运行；非 CARLA0.9.16/B2D0.0.4/fixed-rig6V/S5/LEAD。**S7/S5 程序化 LiDAR 仿真/合成传感器资产 watchlist**，不是策略/教师。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **LidarCity: LiDAR Simulation in a Procedurally Generated World** |
| arXiv/状态 | **2612.27206v1**（2026-12-16；cs.CV；无 comments/journal ref；HTML 8 图/2 表；PDF 未下载；paper CC BY 4.0） |
| 作者/单位 | Anastasiia Lelekova\*/Alexandra Ovsyannikova\*/Anastasiia Leskova\*/Daniil Baryshev\*（HSE/HSE Saint Petersburg；*共同一作、顺序随机）、Maksim Petukhov/Boris Kovalenko/Vlas Zyrianov（Yandex） |
| 项目/代码 | `https://zyrianov.org/lidarcity` 论文称源码+视频；2026-12-18 **HTTP 404**（GitHub Pages page not found）；GitHub 搜索 `LidarCity` total 3 无关（hleong75/LidarCity MIT 城市地理空间 CLI，2026-01-25；MyMusicalMind/Lidarc；MPKaronde/MILO...）；无官方 repo/commit/license；snapshot 4 元数据文件（无 `code/`、无 `cpu_check_output.txt`） |
| 方法/评测 | LLM agent（Claude Opus 5.5 High effort）逆程序化城市建模；Blender 重建/资产、GET3D 车辆、AvatarCLIP+Mixamo 行人、Open3D raycast+ego mask raydrop；推理无 LLM/神经网络；KITTI-360 Karlsruhe+Waymo SF/Phoenix；10 序列/区域；Table I/II |

---

## 2. 方法/结果（论文 HTML v1，未实测）

- **流程/依赖**：① Blender 重建真实驾驶序列并提取/按城市分组资产；② LLM 调程序化 parcel 生成与资产放置匹配每区域分布；③ 地图→静态场景 + 动态资产（GET3D 车；AvatarCLIP+Mixamo 行人）→4D 场景；④ Open3D raycasting+learned ego mask 模拟 raydrop（或 LidarDM-like raydrop 网络；`S=f(M,z; A_r,θ_r)`、`x_t=h(S,B_t,ξ_t; A_dyn)`）；推理不需要神经网络或 LLM agent。
- **数据/成本**：KITTI-360 Karlsruhe、Waymo Open Perception SF/Phoenix、排除 Waymo `other`；每区域 4 条取资产+2 调参+4 验证=10；KITTI-360 3.3%、Waymo 1.7%；无条件 KITTI-360 约 2,000 扫描/方法；条件 Waymo 202 验证序列每帧一个扫描；Claude Opus 5.5 High effort 离线调参：12 次重建平均 60.5M tokens/序列（59.7M cached re-reads、0.55M cache writes、0.22M generated），$19.02/序列、$106.54/区域。
- **结果表**：见上（Table I/II 全部数值已核）；核心：KITTI-360 FPVD 18.6（所列最佳）、LidarDM 协议 JSD .079/MMD .75（所列最佳）；Waymo 条件 JSD .0577/MMD 9.87（第三）、ICP Avg .0062/FPS 22（最佳）；2× faster/<4% 数据/推理无 LLM。
- **局限**：无独立 Limitations；仅三区域/10 条随机序列/排除 Waymo `other`；LLM 随机、需 prompting、API 成本；依赖 Claude/Blender/Open3D/GET3D/AvatarCLIP/Mixamo；仅 LiDAR、无相机/radar/planner/闭环/安全；非全部指标最优；源码 URL 404/无官方 repo；无权重/数据/代码；非 CARLA0.9.16/B2D0.0.4/fixed-rig6V/S5/LEAD。

---

## 3. 代码/项目页/审计/边界

1. **源码可用性**：论文/HTML 明示源码+视频在 `https://zyrianov.org/lidarcity`；2026-12-18 抓取返回 **HTTP 404**（GitHub Pages 页面不存在）；HTML 无其他 code/GitHub 链接；GitHub repository 搜索 `LidarCity` total_count 3，`hleong75/LidarCity`（MIT，created 2026-01-25，README 为 PDAL/LAS 批量城市地理空间 CLI）与 MyMusicalMind/Lidarc、MPKaronde/MILO... 均非本论文；无官方实现/权重/数据 repo。
2. **许可**：paper **CC BY 4.0**；无 code/weights/data 许可可审；KITTI-360/Waymo、Claude Opus 5.5 API、Blender/Open3D/GET3D/AvatarCLIP/Mixamo 外部条款独立；未下载。
3. **审计（2026-12-18，CPU-only）**：仅 arXiv abs/HTML（8 图/2 表）、项目 URL 检查、GitHub 搜索元数据；snapshot 4 元数据文件；无 `code/`、无 `cpu_check_output.txt`；`test_lidarcity_contract.py` 通过；无代码执行、无数据/权重/PDF 下载、无 GPU/CARLA；无 `__pycache__`/`.pyc`。

---

## 4. 对 S7/S5 的判断

**S7/S5：程序化 LiDAR 仿真/合成传感器资产 watchlist，不是部署候选/教师。**
- 可借鉴：LLM agent 离线逆程序化建模/区域生成器调参、推理无 LLM/神经网络、Blender/资产提取+GET3D 车辆+AvatarCLIP/Mixamo 行人、Open3D raycasting+ego mask raydrop、3D map→4D 场景、数据效率/API 成本核算、KITTI-360/Waymo 评测指标。
- 不可直接用于 S7/S5：无公开代码/权重/数据，源码 URL 404；依赖 Claude API/Blender/Open3D/GET3D/AvatarCLIP/Mixamo/KITTI-360/Waymo；仅 LiDAR 扫描无相机/radar/planner/闭环/安全验证；仅三区域、非反应静态+动态资产程序化场景；非 CARLA0.9.16/B2D0.0.4/fixed-rig6V+5 radar/S5 work-zone/LEAD；不是策略/教师；**不改 S7 AlignDrive→SparseDriveV2→HiP-AD 顺序、SafeDriveVLA fallback 或 S5 LEAD/CaRL 教师路线。**

---

## 5. 校验

`experiments/ad_models/test_lidarcity_contract.py` 已运行通过（CPU-only；无 GPU/CARLA/权重/数据）：
- 快照仅 4 元数据文件（`ABSTRACT.md`、`FACTS.json`、`SOURCE.md`、`repo_audit.json`）；无 `code/`、无 `cpu_check_output.txt`；无 `__pycache__`/`.pyc`。
- 事实文件：`repos/ad_models/lidarcity/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md}`。

---

## 6. 证明了什么 / 没证明什么

### 证明

- arXiv 2612.27206v1（2026-12-16，cs.CV，无 comments/journal ref，HTML 8 图/2 表，paper CC BY 4.0，7 作者 HSE/Yandex，前四共同一作/顺序随机）；源码/视频 URL 2026-12-18 HTTP 404、GitHub 搜索 3 个无关 repo、无官方 repo；snapshot 4 元数据文件；Tables I–II、方法/成本/局限与保守 watchlist 边界。
- 方法（LLM agent 逆程序化建模、Blender/GET3D/AvatarCLIP/Mixamo/Open3D/ego mask raydrop、推理无 LLM/网络）、设置与成本、结果数值；未实测。

### 没证明

- 源码/模型/数据复现、Tables I–II/图1–8 复现、Claude/API 成本实测、Blender/Open3D/GET3D/AvatarCLIP/Mixamo 运行、KITTI-360/Waymo 数据、任何 CARLA0.9.16/B2D0.0.4/fixed-rig6V/S5/LEAD 迁移或安全/闭环评测；**未实测**。
