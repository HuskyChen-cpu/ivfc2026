# S7 command 映射：字符串 → CARLA `RoadOption` → one-hot

更新：2026-12-12  
来源：`scenario_runner_0916/.../local_planner.py` 的 `RoadOption`、ORION/MindDrive `command2hot()`、VAD head 注释。只读，未跑 CARLA/GPU。  
结论先行：AutoMoT `ModelInput.command` 是字符串；ORION/MindDrive 的 `command2hot()` 需要 **CARLA `RoadOption` 整数**。旧笔记里的 `LANEFOLLOW=1` 是错的：它会静默变成 **LEFT**（one-hot index 0）。正确值是 `LEFT=1, RIGHT=2, STRAIGHT=3, LANEFOLLOW=4, CHANGELANELEFT=5, CHANGELANERIGHT=6`。

---

## 1. 正确映射

```python
ROAD_OPTION = {
    "LEFT": 1,
    "RIGHT": 2,
    "STRAIGHT": 3,
    "LANEFOLLOW": 4,
    "CHANGELANELEFT": 5,
    "CHANGELANERIGHT": 6,
    # VOID = -1; command2hot(-1) 会 fallback 到 4 (LANEFOLLOW)
}
```

来源：`local_planner.py`：

```python
class RoadOption(Enum):
    VOID = -1
    LEFT = 1
    RIGHT = 2
    STRAIGHT = 3
    LANEFOLLOW = 4
    CHANGELANELEFT = 5
    CHANGELANERIGHT = 6
```

VAD head 的注释也一致：

```python
# [VOID,LEFT,RIGHT,STRAIGHT,LANEFOLLOW,CHANGELANELEFT,CHANGELANERIGHT]
```

---

## 2. `command2hot()` 的索引

ORION/MindDrive：

```python
def command2hot(command, max_dim=6):
    if command < 0:
        command = 4
    command -= 1
    one_hot = np.zeros(max_dim)
    one_hot[command] = 1
    return one_hot
```

因此：

| command | RoadOption | one-hot index |
|---|---:|---:|
| LEFT | 1 | 0 |
| RIGHT | 2 | 1 |
| STRAIGHT | 3 | 2 |
| LANEFOLLOW | 4 | 3 |
| CHANGELANELEFT | 5 | 4 |
| CHANGELANERIGHT | 6 | 5 |

---

## 3. 两个实际坑

### 3.1 直接传字符串会 `TypeError`

`ModelInput.command` 默认是 `'LANEFOLLOW'`（`str`）。直接调用：

```python
command2hot('LANEFOLLOW')  # TypeError: '<' not supported between str and int
```

适配层必须：

```python
cmd_id = ROAD_OPTION[model_input.command]
one_hot = command2hot(cmd_id)
```

### 3.2 旧映射 `LANEFOLLOW=1` 会静默左转

如果沿用旧笔记：

```python
{"LANEFOLLOW": 1, "LEFT": 2, "RIGHT": 3, "STRAIGHT": 4}
```

`LANEFOLLOW` 会变成 `RoadOption.LEFT`（index 0），模型在每个直行段都收到“左转”command。它不会报错，所以比 `TypeError` 更危险。

---

## 4. CPU-only 校验

`experiments/ad_models/test_command_mapping.py` 已通过：

```text
OK: S7 command mapping (CPU only).
  RoadOption: {'VOID': -1, 'LEFT': 1, 'RIGHT': 2, 'STRAIGHT': 3,
               'LANEFOLLOW': 4, 'CHANGELANELEFT': 5, 'CHANGELANERIGHT': 6}
  string->int: {'LEFT': 1, 'RIGHT': 2, 'STRAIGHT': 3,
                'LANEFOLLOW': 4, 'CHANGELANELEFT': 5, 'CHANGELANERIGHT': 6}
  1 -> one-hot index 0
  ...
  6 -> one-hot index 5
  wrong LANEFOLLOW->1 would silently mean LEFT (index 0)
  direct command2hot('LANEFOLLOW') raises TypeError
```

测试直接用 `ast` 读取本地 `RoadOption` 枚举，避免手抄值漂移；再用与 ORION/MindDrive 相同的 `command2hot` 逻辑验证 1..6 的 one-hot 索引。

---

## 5. 对 S7 适配的结论

1. 先把 `ModelInput.command` 字符串映射成 `RoadOption` 整数；不要传字符串。
2. `LANEFOLLOW=4`，不是 1；one-hot index 是 3，不是 0。
3. `VOID=-1` 时 `command2hot` fallback 到 4（LANEFOLLOW），与源码一致。
4. 该映射只用于 ORION/MindDrive 模型输入；AutoMoT `TrajectoryPrediction.decision` 仍可保留字符串，二者不要混。
5. 若后续接入 SimLingo/TFv6，先确认它们的 command 编码；不要默认复用 ORION 的 6 类 one-hot。

---

## 6. 参考

- `Open_Docker/rl_research/repos/ad_models/scenario_runner_0916/srunner/tests/carla_mocks/agents/navigation/local_planner.py`
- `PCLA/pcla_agents/orion/orion_agent.py`（`command2hot` / `command2nohot`）
- `PCLA/pcla_agents/minddrive/minddrive_agent.py`（同）
- `Open_Docker/rl_research/repos/ad_models/vad/VADv2/VADv2_head.py`（command 顺序注释）
- `experiments/ad_models/test_command_mapping.py`
- `S7_ROUTE_GPS_CONTRACT.md` 第 5 节
