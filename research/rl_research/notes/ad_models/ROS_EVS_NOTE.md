# ROS-EVS：可靠的离轨迹监督用于外推视角合成（3DGS + Co-Seed/RDC/SurfGuide；Waymo 8 场景 + CARLA 五场景 1–3m 横向外推；paper-only 无代码；渲染/仿真 watchlist）

更新：2026-12-16  
来源：arXiv **2612.20007v1**（2026-12-12；9 页/3 图/3 表；cs.CV；paper **arXiv nonexclusive-distrib 1.0**；无 venue/comments）；作者 Miaoxin Shen（清华大学车辆与运载学院/智能绿色车辆与交通全国重点实验室/中国科学院大学）、Yunong Mao（清华大学/内蒙古大学）、Lei He*（清华大学，通讯）；**paper-only 无公开 ROS-EVS repo/代码/权重/数据**（GitHub 标题检索 0；论文无代码 URL；无数据集发布）；无 CARLA/Waymo/GPU/权重/数据运行；结果均论文报告（**未实测**）。  
结论先行：ROS-EVS 是面向**闭环自动驾驶训练/评测的外推视角合成（Extrapolative View Synthesis, EVS）**的 3DGS 几何-监督框架（非驾驶规划器/模型/CARLA 环境）：针对自车偏离记录轨迹（变道、避障、超车）时几何不准与视角可见性变化导致伪影的问题，提出三部分：① **Co-Seed（Complementary Gaussian Seeding）**：用重要性采样视觉几何提供稠密静态场景覆盖，用多帧 LiDAR/参数化几何提供可靠动态物体建模（5×5 cells、ε0.2、βd0.5、mmax3、最多70万静态点）；② **RDC（Reliable Depth Calibration）**：用 LiDAR 残差+对称多视角约束定位不可靠深度并选择性校正（δabs0.25m、δrel0.05、K=8；Pbad>0.6 区域二像素闭运算且要求≥5错误点+≥0.5m²；B-spline间距8px；λL/λMV/λsm=(1,1,5)；校正范围0.8–1.2；4次对应更新；每个深度估计最多1500个 camera-z-buffered LiDAR prompts）；③ **SurfGuide（Surface-Guided Extrapolated Supervision）**：构造保边界表面+目标视角可见性推理，在左右横向偏移0.5/1/1.5/2m 生成几何/可见性一致的离轨迹 RGB-D 监督，mask 掉出视野/无效深度/被拒边界/未解遮挡洞；观测视角权重 RGB L1/SSIM/inverse-depth=0.8/0.2/0.1，外推视角 RGB/inverse-depth 各0.1、500步后启用；densification/pruning 仅用观测视角统计。评测：**Waymo** Open Dataset 中 OmniRe 选的8个高复杂动态场景，前/左前/右前3相机640×960；观测重建+时间视角插值 PSNR（full/human/vehicle）；Waymo 离轨迹无 GT 仅定性比较；**CARLA** 同步五场景基准，保留内参/朝向在横向偏移1/2/3m 采集 held-out 目标视角 GT，full-image PSNR（**未写 CARLA 版本**）。论文结果：Waymo 观测重建 full-image **34.5183 dB**（OmniRe34.3697，+0.15dB），human28.0114（最高），vehicle28.9090（略低于 OmniRe/SplatAD）；时间插值32.7654（OmniRe32.6437，~0.12dB）；CARLA 观测34.1150（最高，+0.11 SplatAD/+0.21 OmniRe）；横向1/2/3m 方向平均 PSNR **28.51/26.28/24.55 dB**，比最强可比基线高 **+0.76/+0.37/+0.10 dB**，六个 direction-distance 设置全部第一，3m 超过训练最大2m；消融 Co-Seed 外推 +0.44–0.51dB、SurfGuide 在 RDC 上再 +0.70–0.95dB、完整比 V0 +1.12–1.36dB。局限：新暴露（disoccluded）未见区域仍欠约束；未来工作 uncertainty-aware 多假设 3D completion/生成先验；Waymo 离轨迹仅定性；CARLA 仅5场景/3前相机/横向1–3m；无代码/权重/数据。**S7/S5 闭环渲染/仿真/外推视角合成 watchlist**（离线3DGS重建，不是规划器/动作模型，不是 CARLA0.9.16闭环/S7 fixed-rig6V/S5教师；不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线）。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **ROS-EVS: Reliable Off-Trajectory Supervision for Extrapolative View Synthesis for Autonomous Driving** |
| arXiv/状态 | **2612.20007v1**（2026-12-12；9 页/3 图/3 表；cs.CV；paper **arXiv nonexclusive-distrib 1.0**；无 venue/comments） |
| 作者/单位 | Miaoxin Shen（清华大学车辆与运载学院/智能绿色车辆与交通全国重点实验室/中国科学院大学）、Yunong Mao（清华大学/内蒙古大学）、Lei He*（清华大学，通讯） |
| 代码/数据 | **paper-only 无公开 ROS-EVS repo/代码/权重/数据**（GitHub 标题检索 0；论文无代码 URL）；Waymo 8 场景、CARLA 五场景基准/3DGS基线代码均未下载；无运行 |
| 依赖 | 3DGS 动态驾驶场景重建/可微渲染；Waymo Open Dataset；CARLA（版本未写）；LiDAR/深度提示；上游条款独立 |

---

## 2. 方法/结果（论文，未实测）

- **评测设置**：Waymo：8 个高复杂动态场景（按 OmniRe 选择，含行人/骑行者等），前/左前/右前相机640×960；在记录视角上评 scene reconstruction 与 temporal view interpolation PSNR（full/human/vehicle 区域），离轨迹渲染因无 GT 仅定性；CARLA：同步五场景离线采集 lateral 1/2/3m 目标视角 GT（保持内参/朝向），评 observed reconstruction 与 lateral extrapolation full-image PSNR；每场景内平均后跨场景等权。
- **结果表**：

| 结果（论文，未实测） | 数值 | 说明 |
|---|---|---|
| Waymo Table I 观测重建 PSNR full/human/vehicle | ROS-EVS **34.5183/28.0114/28.9090** | OmniRe34.3697/27.9757/28.7597；PVG33.7388/25.5600/26.0024；Street Gaussians31.7925/23.1420/28.0053；SplatAD29.8017/17.2281/28.9522；BézierGS29.2970/22.9701/24.8825；full +0.15dB vs OmniRe，human 最高，vehicle 略低于 OmniRe/SplatAD |
| Waymo 时间插值 PSNR | ROS-EVS **32.7654/24.2569/27.5752** | OmniRe32.6437/24.2560/27.4545；PVG31.0861/22.1731/22.9167；StreetGS30.9393/22.0889/26.5694；SplatAD29.2771/16.8282/27.8341；BézierGS27.9855/21.8187/23.5147；比 OmniRe 高约0.12dB |
| CARLA Table II 观测重建 full PSNR | ROS-EVS **34.1150** 最高 | SplatAD34.0071；OmniRe33.9039；StreetGS33.2198；PVG33.0934；+0.11 SplatAD/+0.21 OmniRe |
| CARLA 横向外推 PSNR（Right3/2/1m, Left1/2/3m） | ROS-EVS **24.5955/26.3346/28.6083 / 28.4156/26.2182/24.5025** | SplatAD24.5131/25.9654/27.7552/27.7304/25.8488/24.3840；StreetGS24.2629/25.7796/27.8202/27.6850/25.5480/24.0188；OmniRe23.3846/25.1506/27.4840/27.1284/24.8572/23.2044；PVG20.1067/21.7941/24.0949/24.1505/22.0530/20.6483；方向平均 **28.51/26.28/24.55dB**（1/2/3m），+0.76/+0.37/+0.10dB 超最强可比基线，六设置全第一；3m 超出训练最大2m |
| 消融 Table III CARLA（V0→V3） | V0(无组件)33.9039，外推23.2044/24.8572/27.1284/27.4840/25.1506/23.3846（与 OmniRe 行相同）；V1(+Co-Seed)34.1394，外推+0.44–0.51dB（23.6821/25.3256/27.6409/27.9324/25.5903/23.8208）；V2(+RDC)34.1463，外推23.6107/25.2731/27.6388/27.9095/25.5475/23.7557；V3(全组件)34.1150，外推**24.5025/26.2182/28.4156/28.6083/26.3346/24.5955** | SurfGuide 相对 V2 再 +0.70–0.95dB；完整相对 V0 +1.12–1.36dB，同时保持观测重建 |

- **局限**：新暴露（disoccluded）区域在输入视角中未出现、几何本质模糊/欠约束；未来工作 uncertainty-aware 多假设 3D completion/生成先验；Waymo 离轨迹无 GT 仅定性；CARLA 仅5场景/3前相机/1–3m 横向偏移；**未写 CARLA 版本/Town/route/sensor 契约**；无代码/权重/数据；离线重建/渲染，不是在线闭环驾驶模型。

---

## 3. 代码级审计/许可/边界

1. **可用性**：**paper-only**；GitHub 标题检索 0、论文无代码 URL；snapshot 仅 4 元数据文件；无代码/权重/数据；`test_ros_evs_contract.py` 静态检查通过；无 GPU/CARLA/Waymo。
2. **许可**：paper arXiv nonexclusive-distrib 1.0；无代码/数据许可；Waymo/CARLA/3DGS基线上游条款独立且未下载。
3. **边界**：3DGS 离线重建/外推渲染（非 planner/action/控制）；无 CARLA0.9.16 闭环 agent/fixed-rig6V 传感器/S5 work-zone/LEAD；不提供驾驶策略或安全认证；外推新见区域不可靠。

---

## 4. 对 S7/S5 的判断

**S7/S5：闭环仿真/渲染与外推视角合成 watchlist，不是部署候选/教师。**
- 可借鉴：① 面向自车偏离记录轨迹的离轨迹 RGB-D 监督：Co-Seed（视觉+LiDAR/动态几何互补初始化）、RDC（LiDAR残差+对称多视角深度校正）、SurfGuide（保边界表面+目标视角可见性推理，mask 遮挡/越界/无效像素）；② 观测/外推视角梯度联合但 densification/pruning 仅用观测统计的稳定训练策略；③ CARLA 同步横向1–3m held-out GT 外推评测协议可参考（但版本/场景未写）。
- 不可直接用于 S7/S5：非规划器/策略/动作模型，非 CARLA0.9.16 闭环环境；无代码/权重/数据；Waymo 离轨迹定性、CARLA 仅5场景；新暴露区域欠约束；无 fixed-rig6V/S5 work-zone/LEAD；**不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线**。

---

## 5. CPU-only 校验

`experiments/ad_models/test_ros_evs_contract.py` 已运行通过（读 snapshot/论文/元数据事实，CPU only，无 GPU/CARLA/Waymo/权重/数据）：

```text
OK: ROS-EVS paper/metadata/license contract check (CPU only).
  arXiv 2612.20007v1 (2026-12-12, 9 pages/3 figures/3 tables, cs.CV; arXiv nonexclusive-distrib 1.0; no venue; Tsinghua/UCAS/Inner Mongolia Univ)
  paper-only: no ROS-EVS repo/code/weights/data (GitHub title search 0); no local execution; no CARLA/Waymo/GPU/weights/data
  method 3DGS EVS: Co-Seed visual+LiDAR Gaussian seeding; RDC LiDAR-residual/multi-view depth calibration; SurfGuide boundary-preserving visibility-consistent off-trajectory RGB-D supervision
  results Waymo observed 34.5183dB (+0.15 OmniRe)/temporal32.7654; CARLA five-scene lateral1–3m direction-avg28.51/26.28/24.55dB best all six settings; ablation SurfGuide +0.70–0.95dB
  caveats Waymo off-trajectory qualitative/no GT, CARLA 5 scenes/version unstated, newly disoccluded regions under-constrained; offline rendering not planner/S7 fixed-rig6V/S5; rendering watchlist; 未实测
```

事实文件：`repos/ad_models/ros_evs/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md}`。

---

## 6. 证明了什么 / 没证明什么

### 证明

- arXiv 2612.20007v1、9页/3图/3表、arXiv nonexclusive-distrib 1.0、作者/单位、无 venue；
- paper-only 无 repo/代码/权重/数据（GitHub 检索0）；
- 方法/数据协议/Table I–III 结果/消融/局限/无 CARLA 版本及无 S7/S5 语义边界。

### 没证明

- ROS-EVS 代码/数据/权重复现、Waymo/CARLA 3DGS 训练渲染、VRAM/延迟、S7/S5 迁移；未实测。

---

## 7. 参考

- <https://arxiv.org/abs/2612.20007>
- `repos/ad_models/ros_evs/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md}`
- `experiments/ad_models/test_ros_evs_contract.py`
