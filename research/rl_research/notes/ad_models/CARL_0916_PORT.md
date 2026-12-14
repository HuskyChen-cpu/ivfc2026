# CaRL CARLA 0.9.16 移植面：训练栈不可直接换版本，eval-only 才可试

更新：2026-12-12  
来源：`autonomousvision/CaRL`（main，commit `2677d147`）的 `CARLA/README.md`、`setup_carla.sh`、`team_code/{requirements.txt,eval_agent.py,env_agent.py}`、`custom_leaderboard` / `original_leaderboard` evaluator、本地 `leaderboard_0916`。只读；未跑 CARLA/GPU。  
结论先行：**CaRL 的完整训练栈绑定 CARLA 0.9.15 + 自定义 leaderboard，不能只把 `carla` 包换成 0.9.16**。训练入口 `env_agent.py` 依赖只有 CaRL fork 才有的 `NextRoute`、3 参数 `setup()` 和 `--gym_port`；官方 0.9.16 没有这些。**评估入口 `eval_agent.py` 离 0.9.16 近得多**，但 `setup()` 第二参数和 debug 路径仍需 patch。S5 教师采集应优先在隔离的 0.9.15 栈里跑 CaRL eval，而不是先做全量移植。

---

## 1. 版本与目录事实

`CARLA/setup_carla.sh`：

```bash
wget --content-disposition https://tiny.carla.org/carla-0-9-15-linux
tar -xf CARLA_0.9.15.tar.gz
```

`CARLA/team_code/requirements.txt`：

```text
carla==0.9.15
torch==2.5.1
torchvision==0.20.1
numpy==1.26.4
```

`CARLA/README.md` 明确分两套：

- `custom_leaderboard`：修改版 leaderboard 2.0，用于 **RL 训练**；
- `original_leaderboard`：原版 leaderboard 2.0，用于 **评估**。

这不是“一个 agent 文件 + 官方 0.9.16 环境”的结构，而是两套 fork。

---

## 2. 训练栈的硬阻塞

### 2.1 `NextRoute` 只存在于 CaRL 自定义 leaderboard

`CARLA/team_code/env_agent.py`：

```python
from leaderboard.autoagents.agent_wrapper import NextRoute
...
raise NextRoute('Episode ended by roach reward.')
```

CaRL 的 `custom_leaderboard/.../agent_wrapper.py` 定义了：

```python
class NextRoute(Exception):
```

本地官方 0.9.16 `leaderboard_0916/leaderboard/autoagents/{agent_wrapper.py,autonomous_agent.py}` 中没有 `NextRoute`。因此把 `PYTHONPATH` 指向官方 0.9.16 leaderboard 时，`env_agent.py` 在 import 阶段就失败。

### 2.2 训练 evaluator 用 3 参数 `setup()`

`custom_leaderboard_evaluator.py`：

```python
self.agent_instance.setup(args.agent_config, args.gym_port, config)
```

`env_agent.py`：

```python
def setup(self, exp_folder, port, route_config):
```

并带有 `--gym_port` 参数。官方 0.9.16 的 `AutonomousAgent.setup(self, path_to_conf_file)` 只有 1 个参数，evaluator 也只传 config 路径。这不是改一个默认参数就能兼容的；训练 evaluator / agent 通信协议都要一起改。

**结论：CaRL 的 RL 训练栈不要移植到 0.9.16。** 需要训练/复现时用 CaRL 自带 0.9.15 + `custom_leaderboard`。

---

## 3. 评估栈的可移植面

`CARLA/team_code/eval_agent.py`：

```python
from leaderboard.autoagents import autonomous_agent
from srunner.scenariomanager.carla_data_provider import CarlaDataProvider

class EvalAgent(autonomous_agent.AutonomousAgent):
    def setup(self, path_to_conf_file, route_index=None):
        self.track = autonomous_agent.Track.MAP

    def sensors(self):
        sensors = []
        return sensors
```

它不使用 `NextRoute`、`gym_port` 或 CaRL 自定义 evaluator。实际用到的 `CarlaDataProvider` 方法只有：

```text
get_hero_actor()
get_map()
get_all_actors()
```

这三个方法在本地官方 0.9.16 `scenario_runner_0916` 中都存在。`Track.MAP` 也存在。因此 **eval-only 路径** 有移植可能，但有两个已知差异：

### 3.1 evaluator 调用签名不同

CaRL `original_leaderboard_evaluator.py`：

```python
self.agent_instance.setup(args.agent_config, self.route_date_string)
```

官方 0.9.16 `leaderboard_evaluator.py`：

```python
self.agent_instance.setup(args.agent_config)
```

CaRL `eval_agent.setup()` 的第二参数有默认值 `None`，所以不会在调用处直接报错；但 `route_index` 会一直是 `None`。

### 3.2 debug / 录像路径会拼接 `None`

`eval_agent.py`：

```python
self.route_index = route_index
...
f'{self.config.exp_name}_{self.route_index}.avi'
```

如果 `SAVE_PATH` 设置且 `config.debug` 或 `record_infractions` 为真，`str + None` 会触发 `TypeError`。因此：

- 先跑 **无 debug/无录像** 的 eval smoke；
- 若要保存轨迹/视频，patch evaluator 传入 route 字符串，或在 agent 里给 `route_index` 一个默认值；
- 不要直接依赖官方 0.9.16 evaluator 的单参数调用。

---

## 4. 对 S5 教师采集的建议

### 推荐：隔离 0.9.15 栈跑 CaRL eval

理由：

- CaRL 的权重、训练分布、`custom_leaderboard` 都是 0.9.15；
- eval agent 是 MAP track、无传感器，CARLA 可以用 `-nullrhi` 降低 GPU/渲染开销；
- 不需要把 1.5GB 的 CaRL fork 全量移植到 0.9.16；
- 采集 S5 教师数据只需要 ego 控制/轨迹，不需要 fixed-rig 传感器。

### 需要补的 harness

`eval_agent.py` 的 debug 只保存视频/PNG，不直接写未来 ego trajectory。S5 教师采集需要外层 wrapper 记录：

- 每 tick 的 `carla.VehicleControl`（steer/throttle/brake）；
- ego pose、速度、yaw；
- 场景/route 元数据；
- 由未来 pose 积分出的 6×2 轨迹（或保存 raw pose 后离线积分）。

这部分是 S5 harness 的工作，不是 CaRL 自带功能。

### 若 0.9.16 是硬约束

只移植 eval-only 路径：

1. 用官方 0.9.16 leaderboard + `scenario_runner_0916`；
2. patch evaluator 传 route 字符串，或让 `route_index` 默认 `"unknown"`；
3. 先跑无 debug 的单 route smoke；
4. 不要动 `env_agent.py` / `custom_leaderboard` 的训练通信。

**不要**把 `custom_leaderboard` 直接塞进 0.9.16；`NextRoute`、gym port、3 参数 setup 会一起坏。

---

## 5. 与 S5 场景语义的关系

CaRL 是 RL planner，不消费 `active_scenarios` 的 `InvadingTurn` / `ConstructionObstacle` 对象；它看的是特权 BEV 和 measurements。因此：

- 场景语义仍要由 scenario_runner 正确 spawn 锥桶/护栏并平移 route；
- CaRL 不需要 LEAD 的 `ActiveScenario` 字段；
- 如果 0.9.15 的 CaRL 场景栈能跑 S5 route，就不需要为了 `active_scenarios` 去移植；
- 如果场景栈必须 0.9.16，则这是另一个 port 问题，不是 CaRL agent 本身。

---

## 6. CPU-only 校验

`experiments/ad_models/test_carl_carla_0916_port.py`：

```text
OK: CaRL CARLA 0.9.16 port check (CPU only).
  training: CARLA 0.9.15 + custom leaderboard (NextRoute, gym_port, 3-arg setup)
  official 0.9.16: no NextRoute -> env_agent import fails
  eval: MAP track, no sensors; get_hero_actor/get_map/get_all_actors exist in 0.9.16
  eval caveat: 0.9.16 calls setup(path) only -> route_index=None; debug paths break
  recommendation: run CaRL eval in isolated 0.9.15 first; do not port full training stack
```

不是 CARLA 运行结果，是源码/API 契约检查。未跑 0.9.15/0.9.16、未测 CaRL 推理延迟。

---

## 7. 参考

- `repos/ad_models/carl_carla_src/`（README/setup/requirements/eval_agent/env_agent/evaluator 快照）
- `repos/ad_models/leaderboard_0916/leaderboard/autoagents/`
- `repos/ad_models/scenario_runner_0916/srunner/scenariomanager/carla_data_provider.py`
- `experiments/ad_models/test_carl_carla_0916_port.py`
- `EXPERT_ROUTES.md`、`S5_SCENARIO_HARNESS.md`、`S5_RUNTIME_ROUTE_BRIDGE.md`
