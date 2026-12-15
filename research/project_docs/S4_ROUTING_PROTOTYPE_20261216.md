# S4 OpenDRIVE 车道图原型（2026-12-16）

## 实现

`Open_Docker/sdk/examples/ivfc_agent/opendrive.py`（纯 Python，仅解析
reset packet 公开 `map.content`）：

- 解析 `<road>/<planView>/<geometry>` 的 `line` 与 `arc`（Town01 共
  322 line + 160 arc，122 roads / 12 junctions）；
- 解析 laneSection / lane width 多项式 / lane link（同路跨段与 junction
  connection laneLink）；
- OpenDRIVE 右手系 → CARLA 车体系/世界系转换：`world_y = -xodr_y`，
  并将 lane 中心线沿 XODR 右法线偏移（`lane_id<0` 沿 s 递增行驶，
  `lane_id>0` 沿 s 递减行驶）；
- 按 2m 采样每段 driving lane 的 CARLA 世界中心线，生成有向 lane edge
  图；`block_region(x,y,r)` 屏蔽施工/封路区域；`shortest_path(start,goal)`
  用 A*（边权 lane 长度）搜索绕行路线；`path_polyline()` 输出连续路径。

## 离线 Town01 S4-0002 验证（读取 `/opt/maps/Town01.xodr`）

- 解析耗时 0.03s，生成 124 条 driving lane edge；
- nominal 路径：8 条 edge、长度约 392.5m，road 序列
  `11→0→40→1→62→2→118→3`（manifest nominal 集合
  `[0,1,2,3,11,40,62,118]` 完全一致）；
- 用 closure_center=(221.63,-2.04) 半径 12m 屏蔽后：
  - 12 条 edge、绕行路径长度约 493.1m，road 序列
    `11→0→46→16→253→10→341→25→85→2→118→3`；
  - 路径距 `right_turn_exit=(334.893,10.788)` 最近点 0.0m（满足 8m）；
  - 最终回到 road3 lane -1，靠近 nominal goal；
- 说明 lane graph/A*/right-turn bypass 逻辑可用；剩余 S4 关键项是
  **运行时闭合检测**（公开 map 不包含临时 closure，需由相机/
  前视证据或路线障碍触发）以及把重规划路径写回
  `RouteTracker`/控制器；当前尚未接入 runtime。

## 2026-12-16 S4 runtime 接线（原型）

- 新增 `Open_Docker/sdk/examples/ivfc_agent/s4_router.py`：
  - `S4Router.replan(ego_xy, heading, closure_xy, radius_m=12, goal_xy=...)`：
    解析公开 `map.content` OpenDRIVE，屏蔽 closure 区域，用 A* 生成绕行
    lane 折线（2m 采样→1.5m dense），并构造与原 reset 相同 schema 的
    `navigation.routes.dense`（world + **合成 GPS 折线**，用原始 route 的
    first gps/scale 反算，确保 `RouteTracker.project_gps` 的 raw_x/raw_y
    仍等于 CARLA 世界坐标）；
  - 真实 Town01 S4-0002 离线：`block_region(221.63,-2.04,12)` 后 found，
    roads `11,0,46,16,253,10,341,25,85,2,118,3`，length≈494.7m，
    polyline 480 点；
- runtime 已预留 `_detect_s4_closure()` / `_replan_s4()`：检测到 closure
  世界坐标后替换 `self.route`、同步 `ego_estimator.route`/feature origin，
  清空 policy 缓存并记录 `s4_replan` decision；当前 detector 返回 None
  （待真实视觉/LiDAR 校准）；
- `IVFC_DETOUR_DUMP=1` 时 S4 任务每 20 步保存前视 jpg + ego 系过滤
  LiDAR `npz` 到 `/output/s4_debug/`，用于标定首次可见距离/障碍证据；
- 新增 `tests/test_s4_router.py`（3 tests：合成 XODR 绕行+GPS 投影一致、
  全封路无路径、runtime 路由替换单元测试）通过；agent 全量单测 195 passed。
