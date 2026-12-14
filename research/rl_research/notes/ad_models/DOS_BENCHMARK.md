# DOS（Drive in Occlusion Sim）：100 条 Town05 遮挡场景，老 CARLA 0.9.9/0.9.10 栈，旧 schema 与 0.9.15 不兼容

更新：2026-12-15  
来源：论文 **ReasonNet: End-to-End Driving with Temporal and Global Reasoning**（CVPR 2023，arXiv 2305.10507，paper CC BY 4.0）；仓库 `opendilab/DOS`（Apache-2.0，commit `59ffe335`）；本地 `DOS_benchmark/`、老 leaderboard `RouteParser`/`AgentWrapper`、custom scenarios。CPU-only；未跑 CARLA/GPU。  
结论先行：DOS 是 ReasonNet 发布的 **100 条 Town05 遮挡场景** 基准（4 族各 25 条：Parked Cars / Sudden Brake / Left Turn / Red Light Infraction；4 XML ×25 routes×2 keypoints = 100 routes/200 keypoints；4 JSON ×25 event configs = 100）。它适合作为 S5/S7 的**遮挡/安全 held-out 评测候选**，但仓库是 **老 CARLA 0.9.9/0.9.10 + Python3.7** 栈：README 0.9.10.1、`scenario_runner/CARLA_VER` 写 `RELEASE=CARLA_0.9.9`、`run_evaluation.sh` 用 `carla-0.9.10-py3.7` egg，版本不一致；旧 route XML schema 与当前 `carla_garage`/B2D 0.9.15 `RouteParser` **不兼容**（0.9.15 parser 在 DOS XML 上直接 AttributeError）；旧 wrapper sensor limit 为 **camera 10 / LiDAR 1 / radar 2**，S7 6 相机+1 LiDAR 通过，**5 radar 超限 2**。当前只进环境/评测候选，需移植加适配后才能跑。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 基准名 | **DOS = Drive in Occlusion Sim / DriveOcclusionSim** |
| 来源论文 | **ReasonNet: End-to-End Driving with Temporal and Global Reasoning** |
| arXiv / 会议 | **2305.10507** / CVPR 2023；paper CC BY 4.0 |
| 作者 | Hao Shao, Letian Wang, Ruobing Chen, Steven L. Waslander, Hongsheng Li, Yu Liu |
| 代码仓库 | <https://github.com/opendilab/DOS>；**Apache-2.0**；commit `59ffe335cd73b9f7029e6f60dd11cba93eb3d294`（2023-06-29） |
| CARLA 版本 | README **0.9.10.1**；`scenario_runner/CARLA_VER` **CARLA_0.9.9**；`run_evaluation.sh` `carla-0.9.10-py3.7-linux-x86_64.egg` → **三处不一致** |
| Python/依赖 | 老 leaderboard/scenario_runner；`run_evaluation.sh` 指向 py3.7 egg；evaluator 用 `distutils.version`/`pkg_resources` |
| 本地验证 | 仅 CPU stub：旧 RouteParser 可解析 100/100；未启动 CARLA/未跑任何 scenario |

---

## 2. 四个场景族

| ID | 场景 | RouteScenario 映射类 | 说明 |
|---|---|---|---|
| DOS_01 | Parked Cars | `CuttingInStationaryObject` | 直道旁停满车，行人从人行道经车间遮挡区突然出现 |
| DOS_02 | Sudden Brake | `CuttingInActiveObject` | 前车突然刹车 + 行人从侧方出现（被遮挡） |
| DOS_03 | Left Turn | `OccludedLeftCrossingJunction` | 无保护左转，对向卡车间歇遮挡直行车 |
| DOS_04 | Red Light Infraction | `OccludedCrossingJunction` | 路口前行，卡车遮挡闯红灯横穿车辆 + 前车急刹 |

- 每族 **25** 个 case（变化道路环境/背景车流），共 **100**；
- 同时包含车辆与行人遮挡、间歇遮挡（时序推理）和持续遮挡（全局推理线索）。

---

## 3. 文件结构/统计（CPU 校验）

| 项 | 数值 |
|---|---:|
| XML 文件 | 4（`DOS_0X_town05.xml`） |
| JSON 文件 | 4（`DOS_0X_town05.json`） |
| 每 XML 路线数 | 25 |
| **总路线数** | **100** |
| 每路线 keypoints | 2 |
| **总 keypoints** | **200** |
| 每 JSON scenario type | 1（`DOS_01`..`DOS_04`） |
| 每族 event configs | 25 |
| **总 event configs** | **100** |
| Town | 全部 **Town05** |

- XML schema：`<routes><route id=.. town=..><waypoint x=.. y=.. z=.. pitch=.. roll=.. /></route></routes>`；**直接子元素 `<waypoint>`**，没有 `<waypoints><position>`、没有 `<scenarios><scenario>` 块；
- JSON schema：`available_scenarios -> Town05 -> [{scenario_type: DOS_0X, available_event_configurations: [25 transforms]}]`；scenario 与 route 的匹配由旧 `RouteParser.scan_route_for_scenarios` 完成；
- 旧 `RouteParser.parse_routes_file(xml, json, False)` 解析 4 个 XML 共 **100** 条路线、每条 2 keypoints；
- **新 `carla_garage` 0.9.15 `RouteParser`** 要求 `route.find('waypoints').iter('position')` + `route.find('scenarios').iter('scenario')`；对 DOS XML 触发 **AttributeError**（`NoneType` 无 `iter`），需要 XML 转换或旧 parser 桥接。

---

## 4. 传感器限制与 S7 兼容性

旧 `leaderboard/autoagents/agent_wrapper.py` 的 `SENSORS_LIMITS`：

| 传感器 | 旧上限 |
|---|---:|
| `sensor.camera.rgb` | 10 |
| `sensor.camera.semantic_segmentation` / `depth` | 10 |
| `sensor.lidar.ray_cast` / `_semantic` | 1 |
| `sensor.other.radar` | **2** |
| `sensor.other.gnss` / `imu` | 1 |
| `sensor.opendrive_map` | 1（SENSORS track 禁止） |
| `sensor.speedometer` | 1 |

- S7 fixed-rig **6 cameras + 1 LiDAR + 5 radar**：
  - camera 6 ≤ 10 → 通过；
  - LiDAR 1 ≤ 1 → 通过；
  - **radar 5 > 2 → 拒绝**（比 0.9.15 wrappers 的 max 4 更严）；
- 旧 wrapper 把 `MAX_ALLOWED_RADIUS_SENSOR` 从 3.0 覆盖成 1000.0（topdown map 生成注释），外参半径检查在此栈几乎不拦；
- 若要跑 S7 官方兼容：需把暴露 radar 降到 ≤2（或自定义 wrapper，不建议），且先移植 CARLA 0.9.15/Python 3.8+ 与 route/scenario 加载。

---

## 5. 对 S7/S5 的判断

**S5/S7 评测环境候选（非模型）。**

- **价值**：100 条遮挡 case 覆盖行人突然穿出、前车急刹、左转遮挡、闯红灯，和 S5 施工区/封路/弱势交通参与者安全测试互补；可作为 held-out 安全/遮挡回归；
- **成本/风险**：
  - 老 CARLA 0.9.9/0.9.10 + py3.7 栈，与现有 CARLA 0.9.15/B2D 不兼容；
  - 旧 route XML/scenario JSON 与 0.9.15 leaderboard `RouteParser` schema 不同，需转换；
  - 自定义 4 个 scenario class 依赖老 scenario_runner/BasicScenario API（`CuttingInStationaryObject/CuttingInActiveObject` 及 `Occluded*`），移植时需重测；
  - S7 5 radar 超过旧 wrapper limit 2；必须面向 ≤2 或 custom eval；
  - Town05 map/assets 需 CARLA 0.9.15 maps；
- **结论**：只进 **held-out 遮挡评测候选**，优先级低于现有 B2D/Longest6/F2D 主线；不建议在未做 0.9.15 移植前为它占用 CARLA 窗口。

---

## 6. CPU-only 校验

`test_dos_benchmark.py` 已运行通过（真实 DOS `RouteParser` + CARLA stub + 新 `carla_garage` parser 对比；CPU only）：

```text
OK: DOS benchmark parser/version/sensor compatibility (CPU only).
  4 XML x 25 routes = 100 routes, 2 keypoints each = 200; all Town05
  4 JSON types DOS_01..04 x 25 configs = 100; custom scenario mapping verified
  old DOS RouteParser parses 100/100 with CARLA stub
  new carla_garage 0.9.15 RouteParser fails on old DOS XML schema (AttributeError)
  old CARLA refs inconsistent: README 0.9.10.1, CARLA_VER 0.9.9, py3.7 0.9.10 egg
  old sensor limits: cam 10/lidar 1/radar 2; S7 6cam+1lidar pass, 5radar FAIL
  stub CARLA only; no CARLA/GPU runtime
```

事实文件：`repos/ad_models/dos/FACTS.json`、`repo_audit.json`。

---

## 7. 证明了什么 / 没证明什么

### 证明

- DOS/ReasonNet CVPR 2023、arXiv 2305.10507、paper CC BY 4.0、repo Apache-2.0、commit `59ffe335`；
- 4 XML×25 routes、4 JSON×25 configs、100 routes/200 keypoints/100 scenarios，全 Town05；
- 4 场景映射类名存在；旧 RouteParser 100/100 可读；
- 新 0.9.15 parser 对 DOS XML 直接失败（schema 不兼容）；
- CARLA 版本引用不一致（README 0.9.10.1 / CARLA_VER 0.9.9 / py3.7 0.9.10 egg）；
- 旧 sensor limits cam10/lidar1/radar2；S7 5 radar 超限。

### 没证明

- CARLA 0.9.15 运行时、scenario 触发、map/assets 可用性；
- 自定义 scenario class 在 0.9.15/scenario_runner 下的行为；
- 任何模型在 DOS 上的本地闭环分数；
- S7 6V 预处理/FOV/雷达适配。

---

## 8. 参考

- <https://arxiv.org/abs/2305.10507>
- <https://github.com/opendilab/DOS>（commit `59ffe335`）
- `repos/ad_models/dos/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md,DOS_benchmark/,leaderboard/,scenario_runner/}`
- `experiments/ad_models/test_dos_benchmark.py`
