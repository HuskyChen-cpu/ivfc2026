# CarlAnomaly：CARLA 大规模多模态异常检测基准（WACV 2027；728 场景/491,100 timesteps/9 类异常/4 评测层级/4 相机+64 线 LiDAR+GNSS/IMU/weather；MIT devkit+baselines、数据 CC BY 4.0 1.3TB；无雷达/非 6V/S5，perception/OOD 环境 watchlist）

更新：2026-12-15  
来源：arXiv **2612.06583v1**（2026-12-03，18 页；cs.CV 主类，交叉 cs.AI/cs.ML；paper **arXiv nonexclusive-distrib 1.0**；**accepted WACV 2027**）、论文 PDF/abs、项目站点 `https://carlanomaly.de`（HTTP 200）与 GitHub `carlanomaly/devkit`（MIT，commit `e028a047fee17556e92c148ce197338f6f28985e`，2026-12-15，67 files）、`carlanomaly/baselines`（MIT，commit `bc5ece1701b69da6dcbc38984ee48dc2879cb8a8`，2026-12-15，60 files）静态/代码级审计。**数据集 1.3 TB 未下载、baseline checkpoints 未下载、torch/pytorch-ood 未安装**；无本地 CARLA/GPU/数据运行；除代码/元数据外结果均为论文报告（**未实测**）。  
结论先行：CarlAnomaly 是 **CARLA 生成的驾驶多模态异常检测 benchmark**（perception/OOD 评测，不是规划器）：利用 CARLA 生成 **6 个城镇**、clear/rain/fog 连续天气插值、全部传感器同步 **10 FPS** 的数据——**4 个 RGB 相机**（前/左/右/后，1920×1080，视场有重叠）+ 每相机 depth 与 semantic/instance segmentation masks + **语义 LiDAR 64 线/120m**（instance ID 与相机分割一致）+ GNSS + IMU + weather metadata（太阳位置/降水/风/雾）+ collision sensor（actor IDs/强度）+ driver-control（throttle/brake/steering）。数据划分：训练 **101 个 5 分钟正常场景**（每 3,000 timesteps，8h25m）；测试 **627 个 30 秒场景**（107 正常/53m30s + 520 异常/4h20m）；总计 **728 个人工验证场景、491,100 标注 timesteps**、>13.5h 模拟驾驶、**9 类异常**（unknown objects/contextual/temporal/covariate shifts，如 debris spawn、turned-off traffic lights、erratic driver、vanishing actor、instant weather change、traffic/street light flickering）、**4 个评测层级**（sample=像素或 LiDAR 点、sensor=单传感器读数、timestep=全传感器联合、scenario=整段驾驶；无空间范围的类型从 timestep 层进入）；每个异常场景仅含单一类型的一个或多个事件；所有场景由两名作者独立审核且仅在一致 Good 时发布（Cohen κ=0.47）；数据集总量 **1.3 TB**，站点/README 标注 **数据 CC BY 4.0、代码 MIT**。Devkit（`carlanomaly/devkit`，Python≥3.10，MIT）：PyTorch 数据集各模态按 index 对齐；官方评测器 `PixelEvaluator`/`PointEvaluator`/`SensorEvaluator`/`TimestepEvaluator`/`ScenarioEvaluator`，指标 AUROC/AUPR/AP/FPR@95TPR（scenario 级另加 time-to-detection，α=0.01），依赖 `pytorch-ood @ git+...@ccae5511...`；`carlanomaly-download` 支持按需分片下载（`base`=front camera+vehicle data+labels；`--parts lidar --splits test` 等）；docs `docs.carlanomaly.de`。Baselines（MIT，60 files，Python3.11+）：requirements 含 devkit、torchvision/tqdm/tensorboard/matplotlib/scipy、`spconv-cu124==2.3.8`、fpsample、omegaconf、transformers；`download_checkpoints.sh` 从 `https://data.carlanomaly.de/v1/models` 下载 6 个 checkpoint（`deeplabv3_r50_msp.pt`、`unet_ffp.pt`、`mask4former.pt`、`mask2former_swin_l_full.pt`、`vjepa2_predictor.pt`、`weather_resnet18.pt`? 实际文件名见 repo audit: `weather_resnet18.pt`）；evaluate/train 脚本分方法，Mask4Former checkpoint 在 repo 外训练，Mask2Former 来自 HuggingFace transformers；图像下采样 960×540（V-JEPA2 256×256），LiDAR 训练降采样/测试全点云，V-JEPA2 首16/末12 timesteps（约9%）不计分。结果（Table3，全部仅正常训练集训练，pooled test AUROC/AP/FPR95%）：**Random** 50.0/0/95.0 sample、49.6/83.0/94.7 scenario；**RGB DeepLabv3 MaxLogit** sample 79.1/0.2/91.4、sensor 48.9/5.0/94.5、timestep 42.4/8.9/98.7、scenario 48.8/82.3/91.6；**RGB Mask2Former RbA** 42.4/2.4/99.7、64.4/17.7/89.2、58.8/18.6/92.3、58.4/88.7/93.5；**LiDAR Mask4Former MaxLogit** 56.6/0.0/99.6、48.4/5.1/95.3、48.8/10.1/95.1、46.2/82.2/92.5；**RGB frame prediction MSE** 73.6/0.1/99.9、49.9/5.0/94.2、49.8/11.4/95.7、59.0/87.5/90.7；**RGB V-JEPA2 L2**（sample –）sensor 56.0/6.4/92.6、timestep 62.4/21.8/91.9、scenario 65.9/91.3/88.8；**Late Fusion**（Mask2Former+weather detector）timestep 69.6/23.4/86.6、scenario 69.0/91.6/93.5；无 detector 在所有 anomaly types/tiers 稳定泛化，sample-level 性能不转化为更高层，late fusion 最好 pooled timestep/scenario AUROC（主要来自 V-JEPA2+weather detector），V-JEPA2 检测最多场景且平均 capped delay 最短但延迟绝对值仍高。**审计/边界**：**CARLA 版本未在 paper/site 中说明**（仅称 CARLA simulator）；4 相机+64 线 LiDAR+GNSS/IMU/weather/collision/control，**无 radar**，非 S7 fixed-rig 6V 1600×900+LiDAR/radar；是 **CARLA 感知/OOD anomaly benchmark**（非 planner/control，无闭环驾驶路线或轨迹输出）；模拟数据仅反映 CARLA 外观/传感器/交通/长尾，存在 sim-to-real gap；sample masks 由 CARLA actor ID 生成可能与人类概念不一致，偶有 simulator artifacts；要求异常在前视相机至少一度清晰可见，排除主要在侧/后视、LiDAR、车辆动力学或跨模态不一致的异常；baseline 使用降采样前视单相机（除 LiDAR 模型），多相机/全分辨率可能不同；数据集 **1.3 TB** 未下载、checkpoints 未下载、本地无 torch/pytorch-ood 未运行；无 S5 work-zone/LEAD 语义/教师；**CARLA anomaly/OOD perception benchmark + devkit watchlist**（对 S7/SafeDriveVLA OOD/异常压力测试、传感器融合失效分析、时域/天气/未知物体鲁棒性有参考；但 4 相机+LiDAR 非 6V/radar、CARLA 版本未明、1.3TB、simulation-only、非 planner、无 S5，非 S7/S5 部署候选，不改 S7 6V 顺序或 SafeDriveVLA fallback）。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **CarlAnomaly: A Large-Scale Multimodal Anomaly Detection Benchmark for Autonomous Driving** |
| arXiv/状态 | **2612.06583v1**（2026-12-03；18 页；cs.CV 主类/cs.AI/cs.ML）；paper **arXiv nonexclusive-distrib 1.0**；**accepted WACV 2027**（IEEE/CVF WACV 2027 accepted version） |
| 作者/单位 | Konstantin Kirchheim*, Theo Langer*（Otto von Guericke University Magdeburg）、Max Peter Ronecker（Graz University of Technology）、Benjamin Noack（OVGU）、Daniel Watzenig（TU Graz）、Frank Ortmeier（OVGU）；* 共同一作 |
| 站点/代码/数据 | 站点 `https://carlanomaly.de`；docs `https://docs.carlanomaly.de`；GitHub `carlanomaly/devkit` commit `e028a047fee17556e92c148ce197338f6f28985e`（2026-12-15，67 files，MIT）；`carlanomaly/baselines` commit `bc5ece1701b69da6dcbc38984ee48dc2879cb8a8`（2026-12-15，60 files，MIT）；数据集 1.3 TB 未下载（CC BY 4.0），checkpoints 从 `data.carlanomaly.de/v1/models` 未下载 |
| 许可 | 论文 arXiv nonexclusive-distrib 1.0；accepted version © 2027 IEEE；devkit/baselines 代码 MIT；数据 CC BY 4.0；上游模型（V-JEPA2/Mask2Former/Mask4Former/DeepLabV3）条款独立 |

---

## 2. 数据/方法/评测/结果

- **传感器/环境**：CARLA 6 towns；4 RGB cameras front/left/right/rear 1920×1080 with overlapping FOV，depth + semantic/instance segmentation masks；语义 LiDAR 64 channels range 120m 与相机分割 instance 一致；GNSS、IMU、weather metadata（太阳位置/降水/风/雾）、collision（actor IDs/intensity）、driver control（throttle/brake/steering）；synchronous 10 FPS。
- **划分/规模**：train 101 正常场景×5min（3,000 timesteps each，8h25m）；test 627 场景×30s（107 正常/53m30s + 520 异常/4h20m）；总 728 human-verified 场景/491,100 annotated timesteps/>13.5h/1.3TB；9 anomaly types（unknown-object/contextual/temporal/covariate：debris spawn、turned-off traffic lights、flickering traffic/street lights、erratic driver、vanishing actor、instant weather change 等）；4 evaluation tiers（sample/sensor/timestep/scenario）；每异常场景单类型事件；双人独立审核 unanimous Good，κ=0.47。
- **Devkit（MIT，67 files）**：Python≥3.10；deps numpy/pandas/pyarrow/Pillow/torch + `pytorch-ood @ git+...@ccae5511...`；PyTorch 数据集模态 index-aligned；evaluators Pixel/Point/Sensor/Timestep/Scenario，指标 AUROC/AUPR/AP/FPR@95TPR（scenario 另 TTD α=0.01）；`carlanomaly-download` 分片下载（base=front camera+vehicle data+labels；lidar 等可单独下载）；docs/test 文件齐全。
- **Baselines（MIT，60 files）**：Python3.11+ req carlanomaly devkit、torchvision/tqdm/tensorboard/matplotlib/scipy、`spconv-cu124==2.3.8`、fpsample、omegaconf、transformers；`download_checkpoints.sh` 下载 6 checkpoints（deeplabv3_r50_msp.pt、unet_ffp.pt、mask4former.pt、mask2former_swin_l_full.pt、vjepa2_predictor.pt、weather_resnet18.pt）；每方法 train/evaluate 脚本；Mask4Former checkpoint 在 repo 外训练；Mask2Former 用 HuggingFace transformers；图像缩至 960×540（V-JEPA2 256×256），LiDAR train 降采样/eval 全点，V-JEPA2 首16/末12 timesteps（~9%）不计分。
- **结果（Table3，未复现）**：

| Method | Sample AUROC/AP/FPR95 | Sensor | Timestep | Scenario |
|---|---:|---:|---:|---:|
| Random | 50.0/0.0/95.0 | 49.9/5.2/95.0 | 50.1/10.5/94.9 | 49.6/83.0/94.7 |
| RGB DeepLabv3 (MaxLogit) | 79.1/0.2/91.4 | 48.9/5.0/94.5 | 42.4/8.9/98.7 | 48.8/82.3/91.6 |
| RGB Mask2Former (RbA) | 42.4/2.4/99.7 | 64.4/17.7/89.2 | 58.8/18.6/92.3 | 58.4/88.7/93.5 |
| LiDAR Mask4Former (MaxLogit) | 56.6/0.0/99.6 | 48.4/5.1/95.3 | 48.8/10.1/95.1 | 46.2/82.2/92.5 |
| RGB Frame Prediction (MSE) | 73.6/0.1/99.9 | 49.9/5.0/94.2 | 49.8/11.4/95.7 | 59.0/87.5/90.7 |
| RGB V-JEPA 2 (L2) | – | 56.0/6.4/92.6 | 62.4/21.8/91.9 | 65.9/91.3/88.8 |
| Late Fusion (camera+vehicle) | – | – | 69.6/23.4/86.6 | 69.0/91.6/93.5 |

- 结论：无 detector 在所有 anomaly types/tiers 稳定泛化；sample-level 性能不转化为更高层；late fusion 最好 pooled timestep/scenario AUROC，主要来自 V-JEPA2+weather detector；V-JEPA2 检测最多场景且平均 capped delay 最短但绝对延迟高。

---

## 3. 代码级/许可/审计

1. **代码可访问且许可清晰**：devkit/baselines 均 MIT（GitHub 2026-12-15 创建/推送，67/60 files），带 tests、README、docs；快照保存 14 个文本/代码文件 + repo trees/commits，未下载数据/权重。
2. **本地未运行**：系统 Python 无 torch/torchvision/pytorch-ood，数据集 1.3TB 未下载，无法跑 devkit 测试/评测/checkpoints；仅做静态代码级审计与合约断言。
3. **CARLA 版本/传感器边界**：paper/site 未说明 CARLA 版本；4 相机+depth/seg+64 线 LiDAR 120m+GNSS/IMU/weather/collision/control @10FPS，**无 radar**，非 S7 fixed-rig 6V 1600×900+LiDAR/radar；是 perception anomaly benchmark 非 planner/control，无闭环驾驶路线；无 S5 work-zone/LEAD 语义/教师。
4. **局限**：simulation-only/sim-to-real gap；sample masks 来自 CARLA actor IDs 可能与人类概念不一致，偶有 simulator artifacts；front-camera-visibility 要求排除主要侧/后视/LiDAR/动力学异常；baseline 降采样前视单相机（除 LiDAR）；V-JEPA2 ~9% timesteps 不计分；FPR95 阈值选择/test 使用注意；数据 1.3TB/checkpoints 未下载；未实测。

---

## 4. 对 S7/S5 的判断

**S7：CARLA anomaly/OOD perception benchmark + devkit watchlist，不是部署候选/非 planner。**
- 可借鉴：① 完整的 CARLA 多模态异常基准（4 标注层级、9 类异常、时域/天气/未知物体/covariate shifts），可参考 S7/SafeDriveVLA 的 OOD/异常压力测试设计与指标（AUROC/AP/FPR95/TTD）；② MIT devkit（PyTorch 模态对齐加载、官方 4 级 evaluator、分片下载）与 MIT baselines（可复现实验）工程契约清晰；③ 基线与 late fusion 失败分析提醒单前视/样本级检测不足，需多模态/时域/3D/语义融合。
- 不可直接用于 S7：4 相机+LiDAR 无 radar，非 S7 fixed-rig 6V 1600×900；CARLA 版本未说明；数据集 1.3TB、checkpoints/运行未验证；simulation-only；perception benchmark 无 planner/control/CARLA 闭环；**不改 AlignDrive→SparseDriveV2→HiP-AD 顺序或 SafeDriveVLA fallback**。
- **S5**：无 S5 work-zone/LEAD 场景语义/教师证据。

---

## 5. CPU-only 校验

`experiments/ad_models/test_carlanomaly_contract.py` 已运行通过（读 snapshot/论文/site/GitHub 静态文件与代码事实，CPU only，无 GPU/CARLA/数据/权重）：

```text
OK: CarlAnomaly paper/site/GitHub static audit check (CPU only).
  arXiv 2612.06583v1 (2026-12-03, 18 pages, cs.CV; arXiv nonexclusive-distrib 1.0; accepted WACV 2027; OVGU Magdeburg/TU Graz)
  Code MIT: devkit commit e028a047... (2026-12-15, 67 files) + baselines bc5ece17... (60 files); data CC BY 4.0 1.3TB not downloaded
  CARLA 6 towns, 10FPS: 4 RGB cams 1920x1080 + depth/seg + 64ch LiDAR 120m + GNSS/IMU/weather/collision/control; no radar
  splits: 101 normal 5min train; 627 test 30s (107 normal/520 anomalous); 728 human-verified scenarios/491,100 timesteps; 9 anomaly types/4 tiers
  devkit: Python>=3.10 torch+pytorch-ood pin; modalities index-aligned; Pixel/Point/Sensor/Timestep/Scenario evaluators AUROC/AUPR/AP/FPR95; partial downloader
  baselines: Python3.11, spconv/transformers; 6 checkpoints at data.carlanomaly.de; scenario AUROC 46.2-69.0 (V-JEPA2 65.9, late fusion 69.0); 未下载/未跑
  perception-only CARLA anomaly benchmark; 4-cam+LiDAR rig not S7 fixed-rig 6V+radar; CARLA version unstated; data 1.3TB; no S5 work-zone; watchlist
```

事实/代码文件：`repos/ad_models/carlanomaly/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md,commits.txt,devkit/...,baselines/...}`。

---

## 6. 证明了什么 / 没证明什么

### 证明

- arXiv 2612.06583v1、18 页、6 作者/OVGU+TU Graz、accepted WACV 2027、paper arXiv nonexclusive-distrib 1.0；
- 站点/两个 GitHub repo commit、67/60 files、MIT code + CC BY 4.0 data、devkit/baselines 契约与依赖、6 checkpoint 列表、数据 1.3TB 未下载；
- 数据集规模/传感器/划分/9 类异常/4 层级及 Table3 baseline AUROC/AP/FPR95/TTD 与局限；
- CARLA 版本未说明、4 相机+LiDAR 无 radar、非 S7 fixed-rig 6V/S5、未本地运行的边界。

### 没证明

- 数据集/checkpoint 可访问性/复现/许可落地；devkit/baselines 本地测试或训练/评测复现；3090/S7 6V/radar 或 S5 迁移；未实测。

---

## 7. 参考

- <https://arxiv.org/abs/2612.06583>
- <https://carlanomaly.de>
- <https://github.com/carlanomaly/devkit>
- <https://github.com/carlanomaly/baselines>
- <https://docs.carlanomaly.de>
- `repos/ad_models/carlanomaly/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md,...}`
- `experiments/ad_models/test_carlanomaly_contract.py`
