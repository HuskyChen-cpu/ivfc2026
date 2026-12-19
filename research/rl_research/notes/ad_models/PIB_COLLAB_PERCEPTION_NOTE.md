# PIB Collaborative Perception / Robust Collaborative Perception for Smart Cities and Low-Altitude Economy（arXiv 2612.29032v1；City University of Hong Kong PhD thesis，Zhengru Fang；task-oriented collaborative perception：PACP who + PIB what + R-ACP when + O-VIB GPS-denied edge-aerial visual navigation；CARLA OPV2V / Wildtrack / 357,690-frame UAV 数据集；Jetson/UGV/UAV 硬件；PIB repo `fangzr/PIB-Prioritized-Information-Bottleneck-Framework` Apache-2.0 commit 785897c6，snapshot root 6 + code/ 54 files/240,925B；paper CC BY 4.0；S7/S5 V2X 协同感知/通信 watchlist；未实测）

更新：2026-12-19  
来源：arXiv **2612.29032v1**（abs history **Submitted on 3 Oct 2026**；thesis 标注 **April 2026**；cs.NI 主类+cs.RO；comments **Zhengru Fang's PhD thesis at City University of Hong Kong**；无 journal ref；HTML **9 表/50 编号图**（102 figure/panel 容器含子图；4 algorithm float）；paper **CC BY 4.0**）；作者 **Zhengru Fang**（方政儒），City University of Hong Kong, Department of Computer Science，PhD thesis April 2026，supervisor **Prof. Yuguang Fang**；HTML 打印标题/委员会页，无作者邮箱；PIB 章节 repo **`https://github.com/fangzr/PIB-Prioritized-Information-Bottleneck-Framework`**（Apache-2.0，LICENSE 11,357B；main commit **`785897c6176464535c3207a7ed4d0514839b163f`**，2025-03-23T02:10:31Z；created 2024-04-18；pushed 2025-03-23；API 186,321KB；18 stars/1 fork；42 commits；0 open issues）；GitHub tree 74 blobs/133,101,316B；**curated snapshot root 6 + `code/` 54 files/240,925B**（49 Python/4,823 lines；3 Markdown；LICENSE；.gitignore）；排除 20 files/132,860,391B（Demo/ 9 files/131,488,399B = 3 MP4+6 GIF；Figure/ 6 images/1,341,252B；5 .DS_Store/30,740B）；无权重/数据；**仅 PIB 章节代码，无 PACP/R-ACP/O-VIB 代码**；**未实测**。

结论先行：论文按**who / what / when** 三问建立任务导向通信的协同感知框架并延伸到低空经济：
- **PACP**（Ch.3，谁协作）：**BEV-match** 由 BEV 感知区域重叠/互补性生成 priority weights；两阶段优化结合**子模协作者选择**、优先级感知带宽/子信道分配、按优先级与信道状态的自适应自编码压缩。**CARLA+OpenCOOD OPV2V**（73 scenes/11,464 frames/>232,000 3D boxes；6 车道 200 m；0–50 km/h；10 车/4 子信道/40 Mbits/8 mW 等 Table 3.2）；baselines FTS/DMDDA/No Fusion；utility **+8.27%**（8.0 mW）、AP@IoU **+13.60%**，摘要最高 **+41.5%** 感知精度并降低通信开销。
- **PIB**（Ch.4，传什么）：WiFi/边缘相机 7 视角；priority weights 由相机视场覆盖（RoI）+ SNR/信道质量决定并嵌入**确定性/变分 Information Bottleneck**；重要相机高保真、冗余视角激进压缩；**组合多臂 bandit / UCB** 分布式在线边缘服务器选择；边缘端无需视频重建。**EPFL Wildtrack**（7 相机、每相机 400 frames@2fps、>40,000 bboxes、>300 行人）；硬件测试台 **Jetson Orin Nano 4GB / Orin NX 16GB / ThinkStation P360 + RTX 5000 Ada edge servers**；baselines TOCOM-TEM/JPEG/H.265/H.264/AV1；**MODA 最高 +17.8%**、通信开销 **−82.65%**；repo README Table 1 编码延迟 766.15±70.55 / 229.34±2.67 / 37.80±0.94 ms。
- **R-ACP**（Ch.5，何时传）：**Age of Perceived Targets（AoPT）** 同时衡量目标陈旧度与视角质量；channel-aware **Re-ID 自标定**（YOLOv5s 10±2 ms + OSNet-x1.0 60±15 ms + 欧氏匹配 3±1 ms = **73±18 ms**）缓解移动导致的外参漂移；IB 编码 + 优先级感知融合过滤损坏包，最高 **40% packet loss**。UGV-edge 平台（UGV RGB + Jetson Orin NX 8G → Wi-Fi → edge Jetson Orin NX Super 16G）；Wildtrack 7 相机位置当 UGV；结果标定精度最高 **+89.4%**（89.39%）、**MODA +25.49%**（25.5%）、通信 **−51.36%**（51.4%）。
- **O-VIB**（Ch.6，低空经济 GPS 拒止导航）：5 相机 UAV（Front/Back/Left/Right/Down）+ **CLIP ViT-B/32** 512-d 特征；**Orthogonally-constrained Variational Information Bottleneck（O-VIB）** + **ARD** 剪除跨视角冗余 latent 维度；**split computing**（UAV 轻量编码 + 边缘重定位）；CARLA 衍生 8 地图、**357,690 多视角帧**（400×300，RGB/semantic/depth+pose）；UAV Jetson Orin NX 8GB、Relay RSU Raspberry Pi 5 16GB、Edge RSU Jetson Orin NX Super 16GB、IEEE 802.11；baselines vanilla VIB/JPEG/H.264/H.265/WebP；**<10 KB/s 下 sub-10 m**（8 KB/s 仍 <10 m），误差相对 vanilla VIB **−42.1%**、相对 WebP **−62.6%**，延迟相对 JPEG/H.264/H.265 **−95%+**；>50 KB/s 各方法收敛到约 10 m。结论称 O-VIB 数据集与代码已发布，但 HTML 未给 URL。

局限/边界：仅相机协同感知/通信/边缘视频分析/UAV 视觉定位；CARLA 只用于 OPV2V(PACP) 仿真数据与 O-VIB CARLA 衍生 UAV 数据集，不是 CARLA 闭环驾驶；无 CARLA0.9.15/0.9.16/B2D/fixed-rig6V/S5/LEAD；PIB repo 仅 Ch.4，依赖 Python 3.7.12/PyTorch 1.10/torchvision 0.11/kornia 0.6.1 + 外部 Wildtrack 数据集；本地缺 torch/torchvision/kornia，未跑训练/推理；无完整论文代码/权重/数据。**S7/S5 V2X 协同感知/任务导向通信/多相机压缩/自标定/边缘协同 watchlist；非策略/教师；不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线；未实测**。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **Robust Collaborative Perception for Smart Cities and Low-Altitude Economy**（PhD thesis，City University of Hong Kong，April 2026） |
| arXiv/状态 | **2612.29032v1**（abs history Submitted on 3 Oct 2026；cs.NI+cs.RO；comments Zhengru Fang's PhD thesis at City University of Hong Kong；无 journal ref；HTML 9 表/50 编号图；paper CC BY 4.0） |
| 作者/单位 | Zhengru Fang（方政儒）— City University of Hong Kong, Department of Computer Science；supervisor Prof. Yuguang Fang；HTML 无作者邮箱 |
| 项目/代码/许可 | PIB 章节 repo **fangzr/PIB-Prioritized-Information-Bottleneck-Framework** Apache-2.0 LICENSE 11,357B；commit **785897c6176464535c3207a7ed4d0514839b163f**（42 commits/18 stars/1 fork）；snapshot root 6 + code/ 54 files/240,925B；仅 PIB/Wildtrack 代码；无权重/数据；paper CC BY 4.0 |
| 方法/评测 | PACP、PIB、R-ACP、O-VIB；CARLA OPV2V、Wildtrack、357,690 帧 UAV 数据集；Jetson/UGV/UAV 硬件；**未实测** |

---

## 2. 方法/结果（论文 HTML v1，**未实测**）

- **PACP**：BEV-match priority + 子模协作者选择/带宽分配 + 自适应压缩；OPV2V（73 scenes/11,464 frames/>232k boxes）；utility +8.27%（8.0 mW）、AP@IoU +13.60%；摘要最高 +41.5% 感知精度。
- **PIB**：priority IB + UCB 边缘选择；Wildtrack 7 相机 + 3 类 edge 设备 + RTX 5000 Ada；MODA +17.8%、通信 −82.65%；编码延迟 766.15/229.34/37.80 ms。
- **R-ACP**：AoPT + Re-ID 自标定（73±18 ms）+ 鲁棒融合；UGV-edge；标定 +89.4%、MODA +25.49%、通信 −51.36%（40% packet loss）。
- **O-VIB**：5 相机 UAV + CLIP ViT-B/32；正交约束+ARD+split computing；CARLA 衍生 357,690 帧；<10 KB/s sub-10 m，误差 −42.1% vs VIB/−62.6% vs WebP，延迟 −95%+。
- **局限**：仅相机感知/通信/UAV 定位；无 LiDAR/radar；CARLA 仅数据生成非闭环；PIB repo 只 Ch.4；无完整论文代码/权重/数据；**未实测**。

---

## 3. 代码/许可/审计/边界

1. **代码可用性**：thesis 无完整 repo；PIB 章节 repo verified（Apache-2.0；commit 785897c6176464535c3207a7ed4d0514839b163f；42 commits；tree 74 blobs/133,101,316B；snapshot root 6 + code/ 54 files/240,925B；排除 Demo mp4/gif + Figure 图片 + .DS_Store）；仅 PIB/Wildtrack（feature extraction/coding inference/UCB）；无 PACP/R-ACP/O-VIB 代码，无权重/数据。
2. **许可**：paper **CC BY 4.0**；PIB repo **Apache-2.0**（LICENSE 11,357B）；外部 Wildtrack、CARLA/OpenCOOD OPV2V、CLIP、基线/硬件各自条款未下载。
3. **CPU-only 审计（2026-12-19）**：49/49 Python AST OK（4,823 lines）；pure-numpy UCB import+smoke OK；本地缺 torch/torchvision/kornia；未跑训练/推理；无 Wildtrack/CARLA/权重/GPU/CUDA 运行；无 caches；`test_pib_collab_perception_contract.py` 通过。
4. **边界**：仅协同感知/通信/UAV 定位；无 CARLA0.9.15/0.9.16/B2D/fixed-rig6V/S5/LEAD 闭环；不改 S7/S5 路线。

---

## 4. 对 S7/S5 的判断

**S7/S5：V2X 协同感知/任务导向通信/多相机压缩/自标定/边缘协同 watchlist；不是策略/教师。**
- 可借鉴：PACP BEV-match 协作者选择/带宽分配；PIB 视场+信道权重 IB 与在线边缘选择；R-ACP AoPT 时效指标+Re-ID 自标定+丢包鲁棒融合；O-VIB 正交约束/ARD 剪冗余+UAV-edge split computing；硬件延迟/压缩/精度报告。
- 不可直接用于 S7/S5：仅相机协同感知/通信，无驾驶规划/控制/教师策略；PIB repo 只实现 Ch.4、旧 PyTorch 1.10/Python 3.7.12/kornia 0.6.1、Wildtrack 与训练权重未提供；无完整 PACP/R-ACP/O-VIB 代码/权重；CARLA 仅数据生成非闭环；无 fixed-rig6V/S5/LEAD；**未实测**。
- **does not change AlignDrive→SparseDriveV2→HiP-AD order, SafeDriveVLA fallback, or S5 LEAD/CaRL teacher route.**

---

## 5. 校验

`experiments/ad_models/test_pib_collab_perception_contract.py` 已运行通过（CPU-only；无 GPU/权重/数据/CARLA）：
- snapshot **root 6 + `code/` 54 files/240,925B**（`ABSTRACT.md`、`FACTS.json`、`SOURCE.md`、`repo_audit.json`、`commits.txt`、`cpu_check_output.txt`）；无 caches；排除 20 files/132,860,391B。
- 关键事实、PIB repo Apache-2.0/commit/文件数、49/49 AST、UCB smoke、未实测、S7/S5 路线断言通过。
