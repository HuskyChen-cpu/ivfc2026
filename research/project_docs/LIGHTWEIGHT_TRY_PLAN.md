# 轻量基线三步试跑计划（1.36M 纯控制策略）

> 本文只给出**可直接复制的命令**，本轮**不执行**下载、Docker、仿真或训练。
> 工作目录统一为 `/home/husky/IdeaProjects/ivfc2026/Open_Docker`。
> 需要批准的事项在对应步骤用 **【需批准】** 标出。

## 公共变量（每个 shell 先执行一次）

```bash
cd /home/husky/IdeaProjects/ivfc2026/Open_Docker
PY=/home/husky/anaconda3/envs/ivfc2026/bin/python
mkdir -p /tmp/opencode/lightweight136m /tmp/ivfc_lightweight
```

---

## Step 1：mock 后端跑通 `--check-only` 与短场景数据流（本机、无 Docker）

目标：在**不下载模型、不启动仿真**的前提下，确认接口形状、五字段控制、帧连续性与数据流报告都正常。

### 1A 本机纯 Python（可直接执行，不碰 Docker）

```bash
$PY -m py_compile tools/lightweight_adapter_template.py
$PY tools/lightweight_adapter_template.py --self-test --frames 20 --print-feeds
$PY -m unittest discover -s sdk/examples/ivfc_agent/tests -v
IVFC_BACKEND=rule IVFC_LOG_DIR=/tmp/ivfc_lightweight \
  $PY sdk/examples/ivfc_agent/tools/check_env.py --require rule
$PY sdk/examples/ivfc_agent/tools/dataflow_report.py --selftest
```

预期输出（关键行）：

```
vision    shape=(1, 5, 96, 96, 3) ...
lidar     shape=(1, 5, 64, 64, 1) ...
telemetry shape=(1, 5, 5) ...
waypoints shape=(1, 5, 25, 3) ...
PASS: backend=lightweight_mock frames=20 ... throttle=0.35 brake=0.00 steer!=0
Ran 47 tests ... OK（以本机实际数量为准）
result: PASS            # check_env
dataflow selftest PASS
```

### 1B `--check-only` 接口自检 【需批准】

`controller.py --check-only` 必须启动镜像，本子代理不执行。若批准新增入口文件并构建镜像，命令如下：

```bash
# 新增入口 agent_lightweight.py 的关键接线（见下方代码块），构建镜像后：
$PY controller.py --agent-image myteam/lightweight136m:mock-v1 \
  --agent-gpu none --agent-cpus 2 --check-only --view none
```

新入口文件的接线骨架（**新增文件需批准**，此处仅展示）：

```python
# agent_lightweight.py（示意，不落地）
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'tools'))
import ivfc_agent.models.factory as factory
from lightweight_adapter_template import MockLowParamBackend

factory.create_backend = lambda settings: MockLowParamBackend(settings)  # 不修改 factory.py
from ivfc_agent.runtime import DrivingAgent

class Agent(DrivingAgent):
    pass
```

> 注意 `runtime._init_backend()` 的进程级缓存匹配要求 `backend.name == 'rule'`
> （或 `IVFC_BACKEND=automot` 时 name=='automot'）。单 episode 不影响；
> 多 episode 复用可把 `MockLowParamBackend.name` 改为 `'rule'`，或直接采用
> 模板中的 `DirectControlAgent` 入口。

---

## Step 2：接入真实 1.36M ONNX，做离线单帧推理 【需批准下载】

目标：验证**真实模型**能吃下 adapter 产出的四个张量，并输出合法 `[throttle, brake, steer]`；不启动 CARLA。

### 2A 下载（约 5–6 MB，需你批准；本轮不执行）

二选一：

```bash
# 方式 A：只下 ONNX（需要 huggingface_hub / huggingface-cli）
huggingface-cli download jordykieto/carla-imitation-learning policy.onnx \
  --local-dir /tmp/opencode/lightweight136m
```

```bash
# 方式 B：克隆小仓库（含 artifacts/policy.onnx 与 samples/，推荐，便于取样本）
git clone --depth 1 https://github.com/JordyKieto/carla-imitation-learning.git \
  /tmp/opencode/carla-imitation-learning
```

安装推理依赖（需批准）：

```bash
$PY -m pip install onnxruntime
```

### 2B 单帧推理（复制即可；不下载时不执行）

```bash
ONNX=/tmp/opencode/carla-imitation-learning/artifacts/policy.onnx
$PY - "$ONNX" <<'PY'
import os, sys
import numpy as np
import onnxruntime as ort
sys.path.insert(0, os.path.abspath('tools'))
from lightweight_adapter_template import (
    TemporalStack, build_policy_feeds, synthetic_model_input, policy_output_to_control,
)
sess = ort.InferenceSession(sys.argv[1], providers=['CPUExecutionProvider'])
print('ONNX inputs :', [(i.name, i.shape) for i in sess.get_inputs()])
print('ONNX outputs:', [(o.name, o.shape) for o in sess.get_outputs()])
feeds = build_policy_feeds(synthetic_model_input(0), TemporalStack())
for k, v in feeds.items():
    print('feed', k, v.shape, v.dtype)
action = sess.run(['controls'], feeds)[0][0]
print('action      :', action)
print('IVFC control:', policy_output_to_control(action))
PY
```

验收标准：输入名恰为 `vision/lidar/telemetry/waypoints`，输出 `controls(3,)`，
控制字典五字段齐全且 `0<=throttle<=1, 0<=brake<=1, -1<=steer<=1`。

若要改用仓库真实样本而不是合成帧：按 README 的 `dataset.records.parse_processed`
读 `samples/sample_drive.processed.tfrecord`，把 `vision/lidar/telemetry/waypoints`
各取连续 5 帧堆成 batch=1，再喂同一个 session；无需改 adapter。

---

## Step 3：闭环跑 S1-0001，看非零控制与可比较帧率 【需批准 Docker/仿真】

目标：确认真实闭环里**控制非全零**、帧率与现有 rule 基线可比（S2-0001 历史
数据：total mean ≈8.67 ms，`--view none`；见 `SELFTEST.md`）。

### 3A 环境变量（关键：20 Hz 调用、只解前相机、关雷达）

```bash
export IVFC_BACKEND=rule            # 工厂占位；新入口用 monkeypatch 注入轻量后端
export IVFC_MODEL_PERIOD_STEPS=1    # 每步推理，5 帧连续历史（0.25 s）
export IVFC_WARMUP_STEPS=0          # 想保留预热可设 5
export IVFC_CAMERA_IDS=front        # 6V 只解 1 路
export IVFC_RADAR_ALPHA=0           # 5R 不参与 BEV
export IVFC_USE_REQUEST_HISTORY=0   # 由 adapter 自己维护 5 帧队列
export IVFC_LOG_DIR=/tmp/ivfc_lightweight
mkdir -p "$IVFC_LOG_DIR"
```

### 3B 跑场景与取报告

```bash
$PY controller.py --agent-image myteam/lightweight136m:v1 \
  --case S1-0001 --agent-gpu none --agent-cpus 2 \
  --view none --no-open-browser --step-timeout 30 --timeout 600

RUN=$(ls -td runs/controller-* | head -1)
echo "run dir: $RUN"
$PY sdk/examples/ivfc_agent/tools/dataflow_report.py "$RUN"
```

### 3C 非零控制与帧率检查

```bash
$PY - "$RUN/agent_events.jsonl" <<'PY'
import json, sys, collections, statistics
rows = [json.loads(line) for line in open(sys.argv[1], encoding='utf-8')
        if '"type": "step"' in line]
print('steps            :', len(rows))
print('throttle>0       :', sum(r['control']['throttle'] > 0 for r in rows))
print('brake>0          :', sum(r['control']['brake'] > 0 for r in rows))
print('steer abs>0.01   :', sum(abs(r['control']['steer']) > 0.01 for r in rows))
print('total_ms mean    :', round(statistics.mean(r['timing_ms']['total'] for r in rows), 2))
print('policy_ms mean   :', round(statistics.mean(r['timing_ms']['policy'] for r in rows), 2))
print('sources          :', collections.Counter(r['telemetry'].get('source') for r in rows))
PY
```

验收标准：

- `dataflow_report.py`：PASS（帧连续、传感器 shape 合法、控制合法、0 error）；
- `throttle>0` 与 `steer abs>0.01` 的步数明显大于 0（真策略或 mock 均要求非零控制）；
- `total_ms` 与 rule 基线（≈8.67 ms）同量级；若出现大量 `source=rule` /
  `fallback`，说明后端报错被降级，需查 `agent_events.jsonl` 里的 error 记录。

---

## 需要你批准的事项汇总

1. **下载**：`policy.onnx`（或整个 1.36M 小仓库）与 `onnxruntime` 安装。
2. **新增文件**：`agent_lightweight.py` 之类的新入口（本子代理只在 `tools/`、`docs/` 下新增文件，不落这个文件）。
3. **镜像构建 + Docker/CARLA**：Step1B 的 `--check-only` 与 Step3 的 S1-0001 闭环。
4. **可选**：若要把 mock 换成真 ONNX 进闭环，需批准在 `tools/` 之外启用 `OnnxLowParamBackendStub` 的真实实现（模板目前故意拒绝加载模型）。

## 已知风险

- 训练分布不匹配：原策略没见过交通参与者/IVFC 相机标定，闭环可能跑偏或蹭墙；首轮的目标是“有非零控制 + 数据流 PASS”，不是分数。
- `route_ego` 是导航路线而非 HD-map 车道中心，路口 waypoint 可能与专家意图不同。
- 5 帧历史由 adapter 自维护；若 `IVFC_MODEL_PERIOD_STEPS>1`，帧间隔不是 0.05 s，形状对但时序错。
- controller 会覆盖策略 steer（若走 `DrivingBackend` 路径）；要评价纯控制策略必须用 `DirectControlAgent` 入口。
- 模型卡明确：闭环“数小时无碰撞”是作者观察，不是量化 benchmark；不要据此设定验收阈值。
