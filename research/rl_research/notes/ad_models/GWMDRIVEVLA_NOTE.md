# GWMDriveVLA：多 VLA 统一训练/评测框架，B2D 闭环固定在旧 220

更新：2026-12-14  
来源：arXiv **2611.40897**（2026-11-30）、`GWM-Drive-Research/GWMDriveVLA`（main）、README、LICENSE、`docs/1.model_zoo.md`、`docs/5.evaluation.md`、`cfgs/*/bench2drive*.yaml`、`weights/README.md`、`THIRD_PARTY_NOTICES.md`。只读/CPU；未跑 CARLA/GPU、未下载权重。  
结论先行：GWMDriveVLA 是一个**统一的多 VLA 训练/评测框架**，把 OpenDriveVLA、UniDriveVLA、MindDrive、ReCogDrive、DriveBase/DriveBase+、Qwen-Drive、WAM-Flow、TransFuser 等整合到共享 dataset/train/eval 接口。它的 B2D **闭环**只覆盖 **UniDriveVLA 2B Stage-3**，而且固定用 **CARLA 0.9.15 + 旧 `bench2drive220.xml` + 220 routes**；MindDrive 只是**离线预测导出**，不是闭环。框架原始代码 Apache-2.0，但组件 license 混合（MindDrive 含 NVIDIA 非商用算子、WAM-Flow 含 CC BY-NC），不能整体当 Apache 用。它不是新的 S7 模型；可作为评测/鲁棒性对照参考。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | GWMDriveVLA: A Comprehensive Benchmark for Driving Vision-Language-Action Models |
| arXiv | **2611.40897** |
| 提交 | 2026-11-30 |
| 代码 | `GWM-Drive-Research/GWMDriveVLA`（main，1877 files） |
| License | **Apache-2.0**（原始框架代码；组件保留各自 license） |
| Python | 框架 3.10+；模型 profile 各自不同 |
| 集成数 | README 表 **9 个**；论文摘要说 ten VLA families + world-action reference |
| 权重 | **不打包**，全部从上游获取 |
| B2D 闭环 | **仅 UniDriveVLA 2B Stage-3** |
| B2D 路线 | **旧 `bench2drive220.xml`**，`EXPECTED_ROUTE_COUNT: 220` |
| CARLA | **0.9.15** |

本地快照：`repos/ad_models/gwmdrivevla/`。

---

## 2. 集成了什么

README 的 model zoo：

- OpenDriveVLA：nuScenes 训练/预测；NAVSIM 仅 feature-cache x/y 预测；
- UniDriveVLA：nuScenes 感知/规划；**Bench2Drive 训练 + 闭环**；
- DriveBase / DriveBase+：2B/8B IL + clean GRPO / rank-16 adaptation；
- ReCogDrive：NAVSIM 2B 在线/cache 预测 + frozen-VLM planner IL；
- MindDrive：**0.5B B2D 离线推理 adapter**；
- Qwen-Drive：原生 SFT/RL checkpoint 推理；
- WAM-Flow：NAVSIM 原生推理；
- TransFuser / AlpaSim：SimScale LTF 推理 + AlpaSim bridge。

注意：论文摘要说 **ten VLA families**，repo README 表是 **9 个 integration**；以 repo 实际代码为准，不要把数量当能力证明。

---

## 3. B2D 闭环契约（关键）

`cfgs/unidrivevla/bench2drive_closed_loop.yaml`：

```yaml
DATA: {NAME: bench2drive, VERSION: v1, SPLIT: val}
MODEL: {NAME: UniDriveVLA, CHECKPOINT: UniDriveVLA_Stage3_Bench2drive_2B.pt}
EVALUATION:
  RUNTIME: simulation
  SIMULATOR: bench2drive
  MODE: closed_loop
  PROTOCOLS: [{NAME: official, VERSION: "1", EXPECTED_ROUTE_COUNT: 220}]
SIMULATOR: {NAME: carla, VERSION: "0.9.15", OFFSCREEN: true}
CLOSED_LOOP: {ROUTES: data/bench2drive/routes/bench2drive220.xml, REPETITIONS: 1}
```

要点：

- 它用的是**旧 220**，不是 0.0.4 val 的 `bench2drive_0.0.4_val.xml`；
- `DATA.VERSION: v1` 与旧 220 对应；要换 0.0.4 必须改 route XML、data/version 和可能的 schema；
- docs 示例 `GPU_PER_NODE=4`，每个 worker 一个 CARLA server + 一个模型进程；不是单卡脚本；
- B2D 闭环输入：images、calibration、ego_status、ego_pose、navigation；UniDriveVLA 原生 6V + anchors；
- 与 S7 fixed-rig 仍有 6V 标定/相机顺序/输出 adapter 的差异，不能直接替换。

**结论**：这个框架的 B2D 闭环是“UniDriveVLA 的旧 220 复现”，不是 0.0.4 评测方案；不能把它的分数与 0.0.4 表混排。

---

## 4. MindDrive 只是离线导出

`cfgs/minddrive/bench2drive_inference.yaml` 顶部明确：

```text
# Prediction export only; not an official MindDrive closed-loop reproduction.
```

并且：

- `RUN.MODE: eval`，没有 `EVALUATION`/`CLOSED_LOOP` 段；
- `TRUST_CHECKPOINT: false`；
- 输入 images/calibration/lidar/ego_pose/navigation；
- 上游 MindDrive 依赖 pin **Python 3.8**，而框架是 **Python 3.10+**，还要自己编译 custom MMCV operators。

所以不能用这个 adapter 直接宣称“MindDrive B2D 闭环复现”；要闭环仍得回到 MindDrive 原仓库/原生环境。

---

## 5. License 不是“整仓 Apache-2.0”

`THIRD_PARTY_NOTICES.md` 明确：

- 原始框架代码：**Apache-2.0**；
- **MindDrive**：Apache-2.0 + embedded **NVIDIA noncommercial** / MIT / BSD 算子；仅非商用研究/评测；
- **WAM-Flow**：mixed Apache-2.0 / **CC BY-NC 4.0** / MIT；完整 runtime 不是纯 Apache；
- **AutoVLA**：Academic Software License，禁止再转让/衍生，已从 OpenSource edition 排除；
- **DriveMoE**：未确认再分发授权，已排除；
- CARLA Leaderboard/ScenarioRunner vendored 部分、MMCV/MMDetection3D 等也各有 license。

对 IVFC：

- 不能把整仓直接塞进提交镜像；
- 若只用 UniDriveVLA/OpenDriveVLA 等 Apache 组件，仍需逐项确认模型权重/数据条款；
- MindDrive/WAM-Flow 相关代码不要进商用/再分发路径。

---

## 6. 论文的鲁棒性结论（未本地实测）

摘要声称：

- 用 ground-truth 选 best sampled trajectory 会把 PDMS **抬高 0.90–1.34 分**，超过很多方法间差距；
- clean accuracy **不能预测** corruption robustness；
- RL 提升 clean 分数，但对 robustness 的影响因方法而异；
- 提出 DriveBase+ 作为较强鲁棒 baseline；
- 统一在 NAVSIM、nuScenes、Bench2Drive 上跑十类 VLA + world-action reference，并加图像 blur/darken/compress corruption layer。

对 S7 的启示：

1. **不要用未来 GT 选轨迹**；adapter 必须用模型自己的选择/首个采样，否则闭环分数虚高。
2. 只看 clean DS/SR 不够；至少记录 blur/darken/JPEG 压缩下的退化。
3. 论文数字未本地复现，不能当 S7 实测结论。

---

## 7. CPU-only 校验

```text
OK: GWMDriveVLA framework/B2D contract (CPU only).
  arXiv 2611.40897; framework Apache-2.0; 9 integrations in repo table
  B2D closed loop: UniDriveVLA 2B Stage-3, CARLA 0.9.15, old bench2drive220.xml, 220 routes
  MindDrive: offline inference only; Python 3.8 upstream vs 3.10+ framework
  no weights bundled; MindDrive NVIDIA NC + WAM-Flow CC BY-NC components
  corruption claims recorded, not measured
```

事实文件：`repos/ad_models/gwmdrivevla/FACTS.json`。  
测试：`experiments/ad_models/test_gwmdrivevla_contract.py`。

---

## 8. 证明了什么 / 没证明什么

### 证明

- arXiv 2611.40897、框架 Apache-2.0、9 个 repo integration；
- B2D 闭环只覆盖 UniDriveVLA 2B Stage-3，CARLA 0.9.15、旧 `bench2drive220.xml`、220 routes；
- MindDrive 配置是离线导出，不是闭环；Python 3.8 vs 3.10+ 版本冲突；
- 无打包权重；
- MindDrive/WAM-Flow 的混合 license 例外；
- 论文的 corruption/GT-selection 结论（仅记录）。

### 没证明

- 本地复现任何模型/B2D 分数；
- 0.0.4 val 兼容性；
- 单卡 3090 可行性/显存/延迟；
- corruption layer 的实际实现细节与可复现性；
- 各组件权重/数据的最终 license；
- 对 S7 fixed-rig 的直接收益。

---

## 9. 对 S7/S5 的建议

1. **不作为 S7 部署候选**：它是框架，不是单个 fixed-rig 模型；B2D 闭环绑定 UniDriveVLA + 旧 220。
2. **可作评测/鲁棒性参考**：尤其是“不要 GT 选轨迹”和 corruption 评估设计；但不要直接复用其 B2D 分数表。
3. **MindDrive 仍回原仓库**：离线 adapter + Python 3.8/custom MMCV 不适合作为 S7 主路径。
4. **License 逐项审**：框架 Apache 不等于组件 Apache；MindDrive/WAM-Flow 不进提交镜像。
5. **不用于 S5**：没有施工场景语义/教师接口。

---

## 10. 参考

- <https://arxiv.org/abs/2611.40897>
- <https://github.com/GWM-Drive-Research/GWMDriveVLA>
- `repos/ad_models/gwmdrivevla/{README.md,LICENSE,MODEL_ZOO.md,EVALUATION.md,bench2drive_closed_loop.yaml,minddrive_bench2drive_inference.yaml,WEIGHTS_README.md,THIRD_PARTY_NOTICES.md,FACTS.json}`
- `experiments/ad_models/test_gwmdrivevla_contract.py`
- `BENCH2DRIVE_PLAN_NOTE.md`、`BENCH2DRIVE_004_VAL.md`、`B2D_TRAIN_VAL_ROUTE_OVERLAP.md`
