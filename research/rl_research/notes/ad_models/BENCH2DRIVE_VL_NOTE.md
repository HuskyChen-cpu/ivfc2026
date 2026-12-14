# Bench2Drive-VL：VLM4AD 闭环评测与解耦通信

更新：2026-12-12  
来源：arXiv **2604.01259**、`Thinklab-SJTU/Bench2Drive-VL` README/LICENSE/`infer_configure.py`。只读；未跑 CARLA/GPU。  
结论先行：Bench2Drive-VL 是 **VLM4AD 的闭环评测全栈**，CARLA **0.9.15** + VLM 进程解耦（CARLA Python 3.7/3.8，VLM Python 3.9+，web/base64 协议）。它能评测 6 相机/BEV、graph-based CoT、DriveCommenter QA；但 **License 是 CC BY-NC-ND 4.0**，只能评测/研究，不能衍生/商用/混训练/再分发。它不是部署后端，也不是 S5 教师。

---

## 1. 基本信息

- 论文：Bench2Drive-VL: Benchmarks for Closed-Loop Autonomous Driving with Vision-Language Models，arXiv **2604.01259**。
- 代码：<https://github.com/Thinklab-SJTU/Bench2Drive-VL>。
- 文档：<https://thinklab-sjtu.github.io/Bench2Drive-VL/>。
- 数据：HF `Telkwevr/Bench2Drive-VL-base`。
- License：**CC BY-NC-ND 4.0**（root LICENSE）。
- CARLA：**0.9.15**；CARLA 端 Python 3.7/3.8，VLM 端 Python 3.9+。
- 本地快照：`Open_Docker/rl_research/repos/ad_models/bench2drive_vl/`（README/LICENSE/infer config）。

---

## 2. 组成

- **DriveCommenter**：闭环生成 behavior-grounded VQA，覆盖 perception/prediction/planning/behavior；
- 标注数据集 & dynamic label annotator；
- **graph-based reasoning / chain-of-thought** 工具；
- 多模态 baseline / inference tools；
- **closed-loop CARLA evaluation**；
- Docker 支持。

---

## 3. 通信/接口

- CARLA 与 VLM 推理进程**解耦**：CARLA 需要图形/老 Python，VLM 需要新 Python + 大显存；
- 通过 **web API + base64** 传输图像/文本；
- 配置示例：
  - `PORT=7023`（默认）；
  - `MODEL_PATH` / `GPU_ID`；
  - `IN_CARLA`；
  - `USE_BASE64`；
  - `FRAME_PER_SEC=10`；
  - `USE_ALL_CAMERAS`（6 相机）或 `USE_BEV`；
  - `CONTROL_RATE=2.0`（VLM 干预频率，来自文档示例）；
  - graph `NODE`/`EDGE`/`INHERIT`/`USE_GT`。
- 这解决了 CARLA 0.9.15 Python 3.7/3.8 与 VLM Python 3.9+ 的版本冲突，也允许 CARLA 与 VLM 分机/分容器跑。

---

## 4. 对 S7 的参考价值

- **评测**：可以把 ORION/MindDrive/SafeDriveVLA 等 VLM 作为外部模型，用 B2D-VL 的闭环节点/graph CoT 评测；但需要适配它的模型接口。
- **通信**：web/base64 解耦协议可以作为 S7 remote 6V 的参考；但 B2D-VL 是评测框架，不是生产部署后端。
- **6V/BEV**：支持 `USE_ALL_CAMERAS` / `USE_BEV`，比 AutoMoT `ModelInput` 只带前视更完整；但它的协议/配置是评测专用。
- **限制**：
  - License CC BY-NC-ND：不能衍生/商用/再分发，不能把代码/数据放进提交镜像；
  - 不是训练框架，不提供 S5 教师；
  - 评测 route/data 仍属于 B2D 生态，注意 CC BY-NC-ND。

---

## 5. 与 SafeDriveVLA benchmark 的区别

| 项 | Bench2Drive-VL | SafeDriveVLA CARLA-F/B2D-C/B2D-Adv |
|---|---|---|
| 目标 | VLM4AD 闭环 QA/推理 | 命令跟随/冲突/对抗驾驶 |
| 输入 | 6 相机/BEV + graph CoT | 单前视 + 语言/命令 |
| 输出 | VQA/行为/轨迹 | DS/SR/NCR |
| License | CC BY-NC-ND | SafeDriveVLA Apache；B2D 数据 CC BY-NC-ND |
| 用途 | VLM 评测 | 驾驶策略评测 |

两者互补：B2D-VL 更偏“VLM 在闭环中怎么问答/推理”，SafeDriveVLA benchmark 更偏“驾驶策略是否按命令/安全”。

---

## 6. CPU-only 校验

`experiments/ad_models/test_bench2drive_vl_contract.py`：

```text
OK: Bench2Drive-VL interface/license (CPU only).
  CARLA 0.9.15 + decoupled VLM web protocol (port 7023)
  6 cameras/BEV configurable; FRAME_PER_SEC=10; base64 option
  license: CC BY-NC-ND 4.0 -> evaluation only, no derivatives/commercial
  not a deployment backend / not S5 teacher
```

---

## 7. 参考

- 论文：<https://arxiv.org/abs/2604.01259>
- 代码：<https://github.com/Thinklab-SJTU/Bench2Drive-VL>
- 文档：<https://thinklab-sjtu.github.io/Bench2Drive-VL/>
- 数据：<https://huggingface.co/datasets/Telkwevr/Bench2Drive-VL-base>
- 本地快照：`Open_Docker/rl_research/repos/ad_models/bench2drive_vl/`
- `experiments/ad_models/test_bench2drive_vl_contract.py`
- `BENCH2DRIVE_ROBUST_NOTE.md`、`SAFEDRIVEVLA_BENCHMARKS.md`
