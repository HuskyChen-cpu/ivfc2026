# Longest6 v2：36 条 1–2km 长路线，但必须用 split XML，combined `longest6.xml` 是旧 schema

更新：2026-12-14  
来源：`autonomousvision/carla_garage`（branch `leaderboard_2`）`leaderboard/data/longest6_split/`、`longest6.xml`、README、LICENSE；本地 36 个 split XML。只读/CPU；未跑 CARLA/GPU、未做模型推理。  
结论先行：Longest6 v2 是 **36 条 Town01–06 的中长路线**，**median 1.556 km、total 55.618 km**，适合补 B2D/F2D 的“长程复合误差”评测。但有一个代码级坑：**combined `leaderboard/data/longest6.xml` 是旧 schema**（直接 `<waypoint>`、单数 `<weather>`、无 scenarios），而 `carla_garage` 的 `route_parser.py` 读的是 `<waypoints><position>`；**必须用 `longest6_split/*.xml`**。另外 README 说 7 种 legacy scenario，split 文件实际只观察到 **6 种**；且训练 Town01–06 是允许的，所以它不是 held-out 泛化集。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| Benchmark | **Longest6 v2** |
| 来源 | `autonomousvision/carla_garage` `leaderboard_2` 分支 |
| 参考 | Chitta et al., CARLA Longest6 (PAMI 2022) |
| 适配 | CARLA **0.9.15** + Leaderboard 2.0 logic |
| 路线数 | **36**（id 0–35） |
| Town | **Town01–Town06，各 6 条** |
| 场景 | 7 种 legacy 类型 intended；split 实测 **6 种** |
| License | carla_garage **MIT**；route data 来自 Leaderboard 1.0；README 允许在 Town01–06 训练 |
| 定位 | intermediate difficulty / long-horizon benchmark |

---

## 2. 路线统计

| 项 | 数值 |
|---|---:|
| routes | **36** |
| waypoints/route | 14–75，median **41** |
| length/route | 0.686–2.842 km，median **1.556 km** |
| total length | **55.618 km** |
| `<weathers>` | **36/36** split 文件都有 |
| `<waypoints><position>` | **36/36** |
| scenario types observed | **6** |

每个 town 6 条：

```text
Town01 6, Town02 6, Town03 6, Town04 6, Town05 6, Town06 6
```

---

## 3. 与 B2D 0.0.4 val 对比

| 项 | B2D 0.0.4 val | Longest6 v2 |
|---|---:|---:|
| routes | 220 | **36** |
| total km | 24.061 | **55.618** |
| median route | 129.225 m | **1556.47 m** |
| waypoints/route | 17–68 | 14–75 |
| town | 以 Town12/13 为主 | **Town01–06** |
| 用途 | 短程多场景闭环 | **长程复合误差** |

结论：

- Longest6 路线数只有 B2D 的 ~1/6，但总里程 ~2.3×、median 长度 ~12×；
- 它更适合看“长程累积错误/恢复”，不能替代 B2D 220 的短程多场景覆盖；
- 两者 town 分布不同，分数不能直接横比。

---

## 4. 代码级 schema 坑（本轮核心）

### split 文件（推荐）

`longest6_split/longest6_XX.xml`：

```xml
<routes><route id="0" town="Town01">
  <weathers><weather .../></weathers>
  <waypoints><position x=... y=... z=.../></waypoints>
  <scenarios><scenario type=.../></scenarios>
</route></routes>
```

- 36/36 都有 `<weathers>`、`<position>`、`<scenarios>`；
- 与 `carla_garage` 的 `route_parser.py` 匹配：`route.find('waypoints').iter('position')`。

### combined `longest6.xml`（旧 schema）

`leaderboard/data/longest6.xml`：

```xml
<routes><route id="0" town="Town01">
  <waypoint x=... y=... z=... yaw=... pitch=... roll=.../>
  ...
  <weather .../>
</route></routes>
```

- 直接 `<waypoint>` 子节点，没有 `<waypoints>` wrapper；
- 单数 `<weather>`，没有 `<weathers>`；
- **没有 `<scenarios>`**；
- 标准 parser 会 `route.find('waypoints')` 得到 `None`，无法读取；
- 因此 **不要用 combined XML 跑评测**，用 `longest6_split/*.xml`。

这是一个实际可复现的 schema mismatch；测试 `test_longest6_contract.py` 已断言 parser 读 `<position>`、combined 是 `<waypoint>`。

---

## 5. 场景类型

split 文件观察到 6 种：

| 类型 | 次数 |
|---|---:|
| DynamicObjectCrossing | 116 |
| SignalizedJunctionLeftTurn | 112 |
| ControlLoss | 80 |
| SignalizedJunctionRightTurn | 76 |
| OppositeVehicleRunningRedLight | 43 |
| VehicleTurningRoute | 2 |

README 说 Longest6 v2 有 **7 种** Leaderboard 1.0 场景；split 文件只出现 6 种，可能有一个类型未被任何 route 使用/转换遗漏。不能据此断言第 7 种不存在，但当前 36 个 split 文件里没有观察到。

---

## 6. 对 S7/S5 的判断

**S7：长程补充评测，适合 fixed-rig 6V 的“累积误差”检查。**

- 36 条 ~1.5km 路线，能暴露短程 B2D 看不到的累积漂移/恢复问题；
- sensor-agnostic：agent 自定义传感器，S7 fixed-rig 6V 可接自己的 wrapper；
- 但 Town01–06 与 B2D 0.0.4（Town12/13 为主）不同，分数不能直接横比；
- 训练 Town01–06 是允许的，所以它是 **training benchmark**，不是 held-out 泛化集；
- 与 F2D/S2D 互补：F2D 长尾配对、S2D 安全/施工区、Longest6 长程。

**S5：不直接相关。**

- 观察到的 6 种场景里没有 ConstructionObstacle/施工区类型；
- 不能替代 S5 施工区评测；
- 但长程路线可用于 S5 执行层的稳定性/恢复测试。

---

## 7. License/可用性

- `carla_garage` repo：**MIT**（2024 Bernhard Jaeger et al.）；
- route data：来自 CARLA Leaderboard 1.0 Longest6；
- README 明确 “Longest6 is a training benchmark, so training on Town 01-06 is allowed”；
- 没有单独的 route data license 文本；
- 36 个 split XML 已在本地快照（约 0.5MB），未下载 CARLA/权重。

---

## 8. CPU-only 校验

```text
OK: Longest6 v2 route/schema contract (CPU only).
  36 routes; Town01-Town06 x6; 14-75 waypoints
  median 1.556 km; total 55.618 km; 6 scenario types observed
  split files use <position>; combined longest6.xml uses legacy <waypoint>
  use longest6_split/*.xml; no CARLA/GPU
```

事实文件：`repos/ad_models/longest6/FACTS.json`、`route_index.json`。  
测试：`experiments/ad_models/test_longest6_contract.py`。

---

## 9. 证明了什么 / 没证明什么

### 证明

- 36 routes、Town01–06 各 6、id 0–35；
- 14–75 waypoints、median 1.556 km、total 55.618 km；
- 36/36 split 文件有 weathers/position/scenarios；
- combined `longest6.xml` 是旧 `<waypoint>` schema、无 scenarios；
- parser 读 `<position>`；
- 6 种 scenario type observed，README 说 7；
- MIT code license；training allowed；
- 未跑 CARLA/GPU。

### 没证明

- 36 条路线在 S7 fixed-rig 6V 上的表现；
- 与 B2D 0.0.4 的可比性；
- 第 7 种 scenario 的存在/缺失；
- route data 的再分发 license；
- CARLA 0.9.15 运行时兼容。

---

## 10. 参考

- `repos/ad_models/carla_garage/README.md`（Longest6 v2）
- `repos/ad_models/longest6/{FACTS.json,SOURCE.md,route_index.json,LICENSE}`
- `repos/ad_models/longest6/longest6_split/*.xml`
- `experiments/ad_models/test_longest6_contract.py`
