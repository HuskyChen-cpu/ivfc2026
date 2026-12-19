# CARLA 模仿学习：在 CARLA 中训练紧凑多模态行为克隆驾驶策略（Jordy Kieto；1,358,211 参数，5 帧前视 RGB FOV90 + 32ch LiDAR BEV + telemetry + 特权 HD-map 25 lane waypoints；Town01/02 448 recordings/236,882 windows≈3.3h；离线 epoch10 val loss 1.53e-3/MSE .84/.98/1.57e-3/turn F1 .78；闭环仅作者定性观察，Table 4 定量协议未跑；paper CC BY 4.0；GitHub JordyKieto/carla-imitation-learning commit 0871b52... 无根 LICENSE、Keras/ONNX 权重未下载；lightweight CARLA BC baseline/evidence-audit watchlist）

更新：2026-12-17  
来源：arXiv **2609.17757v1**（2026-09-15；cs.AI 主类+cs.RO；comments **13 页/4 图**；Code/data/policy link；无 journal ref；HTML 全文 **4 编号表/4 图**；PDF 未下载、页数未本地核验；paper **CC BY 4.0**）；作者 Jordy Kieto（arXiv abs/HTML 未给 affiliation）；代码 GitHub **`JordyKieto/carla-imitation-learning`** main 最新 commit **`0871b52e8ff04694bf674ad128768634cebe2c4e`**（2026-11-02T14:04:55Z；repo created 2026-09-15；API size 26,608KB；0 stars/0 forks；**无根 LICENSE**/GitHub API None；tree 58 entries/47 blobs/29,981,492B raw；snapshot 6 根文件 + `code/` **28 文件/271,322B**（20 Python/4,106 行；3 MD、1 YAML、1 TXT、1 TeX、1 example、1 gitignore）；排除 19 blobs/29,710,170B = Keras+ONNX 权重 11,182,835B、GIF/PNG 资产 10,287,619B、PDF 3,096,937B、results 9 文件、samples 4 文件；权重未下载；README 链接 HF model `jordykieto/carla-imitation-learning` 与 dataset `jordykieto/carla-driving-demos` 未验证）；未跑 GPU/CARLA/TensorFlow/ONNX（**未实测**）。

结论先行：行为克隆离线训练、闭环部署时动作会改变后续观测。该报告研究紧凑多模态策略仅靠离线专家演示能在 CARLA 中获得多少闭环驾驶能力。**观测（Table 1）**：5 帧历史——前视 RGB FOV90（224² 拍摄→96²）、32 通道 LiDAR 50m/50k pts/s → 64×64×1 BEV 直方图（x∈(0,30)m, |y|<10m，max-normalized）、5 维 telemetry（其中 2 维重复，实际 4 个信号）、25 个 2m 间距车道中心 waypoints（来自 HD-map lane graph + GT ego pose，**特权输入**；采集/驾驶时 debug waypoints 还会画进 RGB）。**架构**：逐时间步 per-modality encoders（RGB/LiDAR 各 3 层 stride 3×3 conv 32/64/128 + GAP 得 128+128；waypoint/telemetry Flatten+Dense32 得 32+32）→ 拼接 320→Dense256 + 固定随机（非学习）位置编码→两层 Transformer block（4 heads/key_dim64，FFN512→256）→ 最后时间步 Dense128→Dense3 输出连续 throttle/brake/steer（裁剪 [0,1]/[-1,1]）；**1,358,211 参数**；无过去控制输入。**数据/训练（Table 2）**：CARLA **0.9.16** synchronous 20Hz（dt=0.05s）；专家为人类键盘或 Traffic Manager autopilot；系统化 route generation 枚举 spawn points、查询道路拓扑可行 maneuver、只保留确认执行了 maneuver 的 autopilot rollout；Town01/Town02 共 **448 recordings**（2026-05-09 394 + 2026-05-10 54），**236,882 个 5 帧窗口（≈3.3h）**，方向占比 straight 89.47%/left 5.85%/right 4.67%，brake>0 2.0%，median 595 windows≈30s；按 recording+direction 时序切分 165,777 train/71,108 val；Adam lr3e-3 batch409；53 epochs/21,750 steps/8.88M windows/1.64h；每10 epoch存 checkpoint，发布 **epoch-10** checkpoint（run barzksni）。结果（论文 HTML，未实测）：**Table 3 离线验证** epoch10 val loss **1.53e-3**、MAE throttle .017/brake .017/steer .013、turn F1 **.78**、分方向 val MSE straight/left/right **.84e-3/.98e-3/1.57e-3**；epochs50–53 val loss .70e-3、MAE .008/.004/.006、F1 .82、MSE .36e-3/.93e-3/.83e-3；epoch1 val loss 1.26e-2、F1 .39；右转误差约 straight 的 2×、后期左转约 2.6×。**闭环**：20Hz synchronous CARLA 0.9.16，政策独自控制，无交通参与者/行人/天气变化、无人工/安全控制器干预；作者报告（证据等级 Q+A，non-benchmark）在 Town01/Town02 训练与 held-out 路线上连续驾驶数小时无碰撞、可定性迁移到未见过的弯曲多车道 CARLA town（图4，未给 map 名）、观察到从大偏差恢复（训练未含 recovery demos，未系统量化）；**Table 4 定量闭环协议明确 NOT YET RUN**（Town01/Town02 + unseen towns + offset recovery，route completion/collisions per km/off-road per km/interventions，多 seed）；无多 seed 重训/系统 rollout 统计/架构或输入消融。审计/边界/局限：`test_carla_imitation_contract.py` 通过；CPU-only：20 Python AST 通过、config.yaml safe_load 通过（dt.05/FOV90 224/LiDAR32ch 50m 64×64/25 waypoints/batch409 lr.003/split.7/seed42）；**repo 无测试**；requirements `carla==0.9.16`/`tensorflow==2.20.0`/`tf2onnx`；README 有 HF links 与 Keras/ONNX 说明；权重 `artifacts/policy.keras` 5,635,290B、`policy.onnx` 5,547,545B 仅在 GitHub tree 中，未下载；无 GPU/CARLA/TensorFlow/ONNX 运行。局限：闭环证据为定性/观察（无 benchmark 日志）；推理时特权 HD-map waypoints + GT ego pose + RGB 中 debug waypoints；交叉口 first-successor waypoint 歧义；验证为同 recording 时序 hold-out；89% straight、无交通/行人/天气、仅两地图、autopilot 忽略灯/标志；位置编码固定随机、telemetry 有重复分量、LiDAR BEV max-normalization 受近 ego 点主导；历史 ~7min/1-in-10 collision 为无 artifact 作者报告；仅仿真；**repo 无 LICENSE**（仅 paper CC BY 4.0）；权重/HF 未下载/验证；单前视 FOV90+LiDAR BEV 非 fixed-rig6V+radar、非 B2D0.0.4/S5/LEAD。**S7/S5：lightweight CARLA 0.9.16 模仿学习 baseline / 演示数据与证据审计 watchlist**（可参考 1.36M 紧凑编码器、3.3h 系统化演示数据流水线、claim audit/证据分级、闭环协议设计；不是 S7 6V 部署模型或 S5 教师；不改 AlignDrive→SparseDriveV2→HiP-AD 顺序、SafeDriveVLA 单前视 fallback、S5 LEAD/CaRL 教师路线）。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **Imitation Learning for Autonomous Driving in CARLA** |
| arXiv/状态 | **2609.17757v1**（2026-09-15；cs.AI/cs.RO；comments 13 页/4 图；Code/data/policy link；no journal ref；HTML 4 编号表/4 图；PDF 未下载；paper CC BY 4.0） |
| 作者/单位 | Jordy Kieto（abs/HTML 未给 affiliation；链接 GitHub/YouTube） |
| 代码/许可 | GitHub `JordyKieto/carla-imitation-learning` main commit `0871b52e8ff04694bf674ad128768634cebe2c4e`（2026-11-02T14:04:55Z；API size 26,608KB；**无根 LICENSE**/API None；tree 58 entries/47 blobs/29,981,492B raw；snapshot 6 根文件+code/ 28 文件/271,322B（20 Python/4,106 行）；排除 Keras+ONNX 权重 11,182,835B、assets 10,287,619B、PDF 3,096,937B、results/samples；权重未下载；HF model/dataset 未验证） |
| 方法/评测 | 1,358,211 参数多模态 BC：5 帧前视 RGB FOV90 224²→96² + 32ch LiDAR BEV 64×64 + telemetry 5 + 特权 25 waypoints@2m；per-modality encoders+2 Transformer blocks→throttle/brake/steer；Town01/02 448 recordings/236,882 windows≈3.3h；CARLA0.9.16 20Hz；Table4 定量闭环协议未跑 |

---

## 2. 方法/结果（论文 HTML，未实测）

- **方法/评测**：见上（观测 Table1、架构、训练 Table2、闭环 20Hz synchronous CARLA0.9.16、Table4 协议未跑）。

| 结果（未实测） | 数值/内容 | 说明 |
|---|---|---|
| Table 1 观测 | RGB FOV90 (0.4,0,1.6)m 224²→96²；LiDAR 32ch 50m 50k pts/s 64×64 BEV；telemetry 5（2 重复）；waypoints 25×3（2m，HD map+GT pose 特权） | debug waypoints 画入 RGB |
| Table 2 训练集 | 448 recordings（394+54）；236,882 五帧窗口≈3.3h 20Hz；straight 89.47%/left 5.85%/right 4.67%；brake>0 2.0%；165,777/71,108 train/val；53 epochs/21,750 steps/1.64h；epoch10 checkpoint | Adam lr3e-3 batch409；Town01/Town02 |
| Table 3 离线验证 | epoch10 val loss 1.53e-3、MAE throttle .017/brake .017/steer .013、turn F1 .78、MSE .84/.98/1.57e-3；epochs50–53 .70e-3、MAE .008/.004/.006、F1 .82、MSE .36/.93/.83e-3；epoch1 1.26e-2/F1 .39 | 同 recording 时序 hold-out；转弯最难 |
| 闭环（Q+A） | 20Hz CARLA0.9.16 独自驾驶；作者报告训练/held-out 路数小时无碰撞；定性未见 town 迁移/大偏差恢复；**Table 4 定量协议 NOT YET RUN** | 无 multi-seed/rollout stats/ablations |
| 局限/许可 | 特权 waypoints/GT pose/debug RGB；无交通/行人/天气、2 maps、89% straight；repo 无 LICENSE；权重未下载；单前视 FOV90 非 fixed-rig6V/雷达；无 S5/LEAD/B2D0.0.4 | 未实测 |

---

## 3. 代码级审计/许可/边界

1. **可用性/许可**：GitHub `JordyKieto/carla-imitation-learning` main commit `0871b52e8ff04694bf674ad128768634cebe2c4e`（2026-11-02T14:04:55Z；created 2026-09-15；API size 26,608KB；0 stars/0 forks；**无根 LICENSE**/API None）；tree 58 entries/47 blobs/29,981,492B raw；snapshot 6 根文件+code/ 28 文件/271,322B（20 Python/4,106 行；3 MD/1 YAML/1 TXT/1 TeX/1 example/1 gitignore）；排除 19 blobs/29,710,170B（`artifacts/policy.keras` 5,635,290B + `policy.onnx` 5,547,545B；assets GIF/PNG 10,287,619B；paper.pdf 3,096,937B；results CSV/JSON/ipynb/PNG；samples tfrecord/parquet/png/meta）；权重未下载；README 链接 HF `jordykieto/carla-imitation-learning`、`jordykieto/carla-driving-demos` 未验证；`test_carla_imitation_contract.py` 通过；paper CC BY 4.0 不覆盖 repo 代码/权重；外部 CARLA0.9.16/TensorFlow2.20/tf2onnx/onnxruntime 等条款独立；无本地 GPU/CARLA/TensorFlow/ONNX 运行。
2. **代码级检查**：20 Python AST 通过；config.yaml `safe_load` 通过（fixed_delta .05/FOV90 224x224/mount .4,0,1.6/LiDAR 32ch 50m 50k pts 64x64 hist x0-30 y±10/25 waypoints/stack5/resize96/split .7/batch409/lr.003/seed42）；代码静态核对 `model/policy.py` `build_policy`、TimeDistributed Conv 32/64/128、waypoint/telemetry Dense32、MultiHeadAttention(4,key_dim=64)、两层 transformer、Dense3 controls、Embedding 常量位置编码；`vehicle_sensors.py` 配置；`vehicle_waypoints.py` Waypoints；`collect/preprocess/train/drive/export_onnx` 存在；requirements `carla==0.9.16`/`tensorflow==2.20.0`/`tf2onnx`；paper/CLAIMS.md 有 26 条 claim 与证据等级（M/Q/I/A/U，含 1,358,211 参数、epoch10 来源、U: not claimed 等）；**repo 无 tests**；无 `__pycache__`/`.pyc`；无 GPU/CARLA/TensorFlow/ONNX 运行。
3. **边界**：单前视 RGB FOV90 + LiDAR BEV 直方图 + telemetry + 特权 HD-map waypoints/GT ego pose；非 S7 fixed-rig 6V FOV70/110+LiDAR+5radar；非 B2D0.0.4/B2D agent；非 S5 work-zone/LEAD；无交通/行人/天气。

---

## 4. 对 S7/S5 的判断

**S7/S5：lightweight CARLA BC baseline / 演示数据流水线与证据审计 watchlist，不是部署候选/教师。**
- 可借鉴：① 1.36M 紧凑参数、5 帧 RGB+LiDAR BEV+telemetry+waypoints 的轻量多模态编码器/2 层 temporal Transformer 结构，可作 S7/S5 小模型/低算力基线参考；② 系统化 route generation + 只保留已验证 maneuver 的 autopilot rollout，加上 `paper/CLAIMS.md` 的 M/Q/I/A/U 证据分级和 Table 4 定量闭环协议，可作为后续 S5/S7 数据采集与评测设计参考；③ 离线时序 split/turn F1/分方向 MSE 诊断能暴露 89% straight 类不平衡与转弯困难。
- 不可直接用于 S7/S5：单前视 FOV90 + LiDAR 64×64 BEV（非 S7 6V+LiDAR+5radar fixed-rig）；推理使用特权 HD-map waypoints + GT ego pose，且 RGB 中有 debug waypoints；闭环仅作者定性（无交通/行人/天气、仅 Town01/02、无定量 benchmark）；repo 无 LICENSE、Keras/ONNX 权重未下载；无 B2D0.0.4/S5 runtime active_scenarios/ConstructionObstacle/InvadingTurn/LEAD；无本地 GPU/CARLA 运行；不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线。

---

## 5. CPU-only 校验

`experiments/ad_models/test_carla_imitation_contract.py` 已运行通过（CPU-only 读 snapshot/论文 HTML/GitHub 代码元数据与静态检查，无 GPU/权重/数据/CARLA）：

```text
OK: CARLA Imitation Learning paper/HTML/GitHub code contract check (CPU only).
  arXiv 2609.17757v1 (2026-09-15, cs.AI primary + cs.RO, comments 13 pages/4 figures, code/data/policy link, no journal ref; HTML 4 numbered tables/4 figures; PDF not downloaded; paper CC BY 4.0; Jordy Kieto; affiliation not stated)
  repo JordyKieto/carla-imitation-learning main commit 0871b52e8ff04694bf674ad128768634cebe2c4e (2026-11-02T14:04:55Z; created 2026-09-15; API size 26,608KB; NO root LICENSE/license None; tree 58 entries/47 blobs/29,981,492B raw; snapshot 6 root files + code/ 28 files/271,322B (20 Python/4,106 lines) excluding 19 blobs/29,710,170B (Keras+ONNX weights 11,182,835B, assets 10,287,619B, PDF 3,096,937B, results/samples); no weights downloaded)
  method: 1,358,211-param multimodal BC at 20Hz CARLA 0.9.16: 5-frame history front RGB FOV90 224^2->96^2, 32ch LiDAR BEV 64x64 (x0-30m |y|<10m), telemetry 5 (two duplicates), 25 HD-map lane waypoints 2m (privileged map+GT ego pose; debug waypoints drawn in RGB); per-modality encoders + 2 Transformer blocks + throttle/brake/steer; Town01/Town02 448 recordings/236,882 windows ~3.3h (89.47% straight)/53 epochs, released epoch-10
  results (paper HTML, 未实测): Table3 epoch10 val loss1.53e-3, MAE throttle.017/brake.017/steer.013, turn F1.78, MSE .84/.98/1.57e-3; epochs50-53 .70e-3/MAE .008/.004/.006/F1.82; closed-loop author-reported qualitative (hours no collision, unseen town, recovery), Table4 quantitative protocol NOT YET RUN
  CPU checks: 20 Python/4,106 lines AST-pass; config.yaml safe_load pass (dt0.05/FOV90 224/LiDAR32ch 50m 64x64/25 waypoints/batch409 lr.003/split.7); no tests in repo; no GPU/CARLA/TensorFlow/ONNX/weights run
  caveats: privileged HD-map waypoints/GT ego pose + debug waypoints in RGB; qualitative-only closed loop; no traffic/weather, 2 maps, 89% straight; repo NO LICENSE (paper CC BY 4.0 only); Keras/ONNX weights/HF model+dataset not downloaded/verified; single 90deg front RGB + LiDAR BEV not fixed-rig6V+radar; no S5 work-zone/LEAD/B2D0.0.4; lightweight CARLA BC baseline/evidence-audit watchlist; not S7/S5; 未实测
```

事实文件：`repos/ad_models/carla_imitation/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md,commits.txt,cpu_check_output.txt}` + `code/`（28 文件/271,322B）。

---

## 6. 证明了什么 / 没证明什么

### 证明

- arXiv 2609.17757v1、cs.AI/cs.RO、2026-09-15、comments 13 页/4 图、HTML 4 编号表/4 图、PDF 未下载、paper CC BY 4.0、Jordy Kieto；
- GitHub JordyKieto/carla-imitation-learning commit 0871b52...、无根 LICENSE、tree 58/47/29,981,492B、snapshot 28 文件/271,322B（20 Python/4,106 行）、权重未下载；
- 方法/Table 1–4 关键结果/局限；AST/YAML/静态检查通过；未实测。

### 没证明

- Keras/ONNX 权重/HF model/dataset 可用性、TensorFlow/CARLA 0.9.16 推理/闭环复现、Table 4 定量协议、数小时无碰撞/未见 town/恢复观察的定量复现、S7/S5/fixed-rig/B2D0.0.4/LEAD 迁移。**未实测**。
