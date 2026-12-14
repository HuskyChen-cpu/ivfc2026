# Bench2Drive-Speed：目标速度/超车可控性评测，但 CC-BY-NC-ND

更新：2026-12-12  
来源：`Thinklab-SJTU/Bench2Drive-Speed`（main，commit `d45b53cb`）README、`autonomous_agent.py`、`route_speed.py`、`tcp_b2d_speed_agent.py`、`speed_metric_new.py`。只读；未跑 CARLA/GPU。  
结论先行：Bench2Drive-Speed 是 **desired-speed + overtake/follow** 的闭环评测环境，含 **2,100 CARLA scenarios**、目标速度（km/h）和超车/跟车命令。它是 **CC-BY-NC-ND**，只能评测/研究，不能衍生/再分发/混训练。S7 `ModelInput` 目前只有当前 `speed`（m/s），没有 `target_speed`/`overtake` 字段，接入需要接口扩展。

---

## 1. 基本信息

- 论文：Can Users Specify Driving Speed? Bench2Drive-Speed: Benchmark and Baselines for Desired-Speed Conditioned Autonomous Driving，arXiv **2603.25672**。
- 代码：<https://github.com/Thinklab-SJTU/Bench2Drive-Speed>。
- 数据：HF `rethinklab/Bench2Drive-Speed`。
- Baseline：TCP-Speed（HF `rethinklab/TCP-Speed`）。
- License：**CC-BY-NC-ND**（README）。
- 本地快照：`repos/ad_models/bench2drive_speed/`。

---

## 2. 环境能力

- **2,100 CARLA driving scenarios**；
- 目标速度条件（target speed，km/h）；
- overtake / follow 命令；
- 量化可控性指标（speed adherence）；
- closed-loop evaluation；
- 数据集含 expert target-speed signals；
- 可生成 virtual target speed（Short/Long 两种扩展）。

---

## 3. Agent 接口

`Bench2Drive/.../autonomous_agent.py`：

```python
def set_speed_plan(self, speed_plan): ...
def get_planned_speed(self): ...  # km/h or None
def set_overtake(self, value): ...
self.do_overtake = False
```

- `get_planned_speed()`：按 ego 当前位置找最近的 `SpeedPlanNode`，返回其 `target_speed`（km/h）或 `None`；
- `set_overtake(bool)`：设置 `do_overtake`；
- `SpeedPlanNode` 由 `route_speed.py` 生成。

`route_speed.py`：

```python
start_d = seg["start"] * total_length
end_d   = seg["end"]   * total_length
v       = seg["target_speed"]
```

- `speed_config` 的 `start/end` 是**归一化路线比例**，不是米；
- 未覆盖点继承上一个速度；
- 完全无覆盖时默认 **30 km/h**。

`tcp_b2d_speed_agent.py`：

```python
planned_speed = self.get_planned_speed()
planned_speed = planned_speed / 3.6   # km/h -> m/s
planned_speed = planned_speed / 12.   # normalization
self.do_overtake = int(self.do_overtake)
assert self.do_overtake in [0, 1]
```

- TCP-Speed 把目标速度转 m/s，再 /12 归一化；
- overtake 作为 one-hot 输入。

`speed_metric_new.py`：

- `FPS = 10.0`；
- `FOLLOW_TOLERANCE = 0.75`；
- 解析 `speed_config` 和 `target_speed`，计算 speed adherence。

CPU-only 校验：

```text
OK: Bench2Drive-Speed contract (CPU only).
  2,100 scenarios; target speed km/h + overtake/follow; CC-BY-NC-ND
  get_planned_speed() -> km/h or None; set_overtake(bool)
  route_speed: normalized segments * route length; default 30 km/h
  TCP: km/h -> m/s (/3.6), /12 normalization, overtake one-hot
  S7 ModelInput has current speed only; no target_speed/overtake -> extension needed
```

---

## 4. S7 接口缺口

`ModelInput` 当前：

```python
speed: float = 0.0  # current m/s
# no target_speed
# no overtake
```

如果 S7 要支持 desired-speed/overtake：

1. 增加 `target_speed`（km/h 或 m/s，明确单位）和 `overtake`（bool/one-hot）；
2. remote 协议/`contracts.py` 同步扩展；
3. controller 需要跟踪目标速度，而不是只跟当前速度；
4. 评测时用 Bench2Drive-Speed 的 speed adherence 指标。

---

## 5. 合规与用途

- **CC-BY-NC-ND**：不能改数据/再分发/混训练；
- 只能做 held-out 评测/研究；
- 不是 S5 教师数据源；
- 不能把代码/数据放进提交镜像。

---

## 6. 对 S7 的影响

- 如果 IVFC S7 需要“用户指定速度/超车”，Bench2Drive-Speed 是现成评测协议；
- 但当前 S7 `ModelInput` 没有 target speed/overtake，接入成本是接口扩展 + controller；
- 由于 license 限制，它只能做评测，不能做训练/提交资产；
- 短期不影响 SafeDriveVLA/SparseDriveV2 的模型选择。

---

## 7. 参考

- 论文：<https://arxiv.org/abs/2603.25672>
- 代码：<https://github.com/Thinklab-SJTU/Bench2Drive-Speed>
- 数据：<https://huggingface.co/datasets/rethinklab/Bench2Drive-Speed>
- 本地快照：`repos/ad_models/bench2drive_speed/`
- `experiments/ad_models/test_b2d_speed_contract.py`
- `BENCH2DRIVE_ROBUST_NOTE.md`、`BENCH2DRIVE_004_VAL.md`
