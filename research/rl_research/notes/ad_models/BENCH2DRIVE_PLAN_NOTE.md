# Bench2Drive-Plan：把特权 planner 拉进 B2D 闭环协议，但 license 是 CC BY-NC-ND

更新：2026-12-14  
来源：arXiv **2611.38920**（2026-11-28）、`chtholly3/Bench2Drive-Plan`（master）、README、LICENSE、`baseline_results.csv`、`splits/bench2drive_base_train_val_split.json`。只读/CPU；未跑 CARLA/GPU、未下载权重。  
结论先行：Bench2Drive-Plan 是一个**新的评测/基准环境**，把 PLUTO、Diffusion Planner、InstructDriver、BEV-RGB、BEV-Mask 五个**特权 planner** 放到 Bench2Drive 的同一套 scenario/simulator/controller/metric 下。它不是 S7 的可部署模型：输入是 ground-truth actor/HD map/navigation，PLUTO agent 还依赖 `CarlaDataProvider.get_all_actors()` 和 BEV 相机；license 是 **CC BY-NC-ND 4.0**，不能衍生/再分发。可作**特权上限/reference**，不能进提交镜像或 S5 训练。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | Bench2Drive-Plan: Bridging Privileged Planner and End-to-End Autonomous Driving under Shared Protocols |
| arXiv | **2611.38920** |
| 提交 | 2026-11-28 |
| 代码 | `chtholly3/Bench2Drive-Plan`（master，579 files） |
| License | **CC BY-NC-ND 4.0**（GitHub API 显示 NOASSERTION，LICENSE 文本是 CC） |
| Python | 3.9+ |
| 训练栈 | recipes 用 CUDA 11.8 PyTorch wheels |
| 权重 | repo tree 中**没有预训练 checkpoint**，只有基线训练配置/入口 |
| 数据 | v0.0.3 / v0.0.4 routes + maps；实验用 **v0.0.3 Base + legacy map repairs** |
| 评测 | 官方 Bench2Drive 闭环协议；每基线有 agent/config |

本地快照：`repos/ad_models/bench2drive_plan/`。

---

## 2. 五个基线结果（自定义 50-route v0.0.3 split）

| Method | DS | SR | 输入范式 |
|---|---:|---:|---|
| PLUTO | **64.74** | **35.91** | vectorized |
| Diffusion Planner | 58.78 | 26.36 | diffusion / vectorized |
| InstructDriver | 57.16 | 24.09 | language |
| BEV-RGB | 51.10 | 21.36 | raster RGB BEV |
| BEV-Mask | 41.30 | 13.64 | raster semantic mask |

这些数字**不能和 B2D 220 / 0.0.4 220 的 DS 90+ 直接比较**：

- 评测集是 **v0.0.3 Base 的 50 条 held-out route**，不是官方 220；
- 50 条 val 的 `(town, route id)` 与旧 220、0.0.4 val 220、0.0.4 训练 1100 **均为 0 重叠**；
- 训练/评测协议、输入（特权 vs raw sensor）、模型规模都不同。

---

## 3. 输入/传感器：特权，不是 fixed-rig 6V

README/代码确认：

- 预处理从 B2D annotations/maps 提取 **ground-truth actor states、map element IDs、navigation、traffic controls**；
- PLUTO agent 的 `sensors()` 只有 IMU/GPS/SPEED + 一个 512×512 俯视 `bev` 相机；
- agent 通过 `CarlaDataProvider.get_all_actors()` 读取场景 actor，属于**特权信息**；
- 没有 6 路前向相机、没有 fixed-rig 标定、没有 LiDAR 点云输入。

因此：

- **不是 S7 部署候选**；
- 不能直接接 fixed-rig `ModelInput`；
- 作为**特权 planner 上限**或场景难度参考有意义；
- 若要与 S7 对比，必须另跑同一 0.0.4 220，不可拿这 50 条的数字横比。

---

## 4. License 与工程边界

- Repo LICENSE 是 **CC BY-NC-ND 4.0**：禁止衍生作品、禁再分发、非商用；
- 即使只改 adapter/agent 做集成，也可能构成 derivative；保守做法是**只读参考/评测**，不把代码并入提交镜像；
- `baselines/*/model/UPSTREAM_LICENSE` 可能还有各自条款，使用前逐项确认；
- 没有 released checkpoint，复现需要自己训练五个基线，成本远高于 S7 现有候选；
- 对 S5：没有施工场景语义/特权接口，**不是 S5 教师**。

---

### 4.1 MapStore × B2D map `arr`

Town01 base/0.0.4 的 `arr` 满足 `MapStore.process_map_logic` 的字段假设：`[road_id, dict]`、segment `Points/Type/Topology`、每 lane 有 `Center`、`Trigger_Volumes` 都是 `TrafficLight` 并被跳过。只是 schema 级检查，未执行 shapely/scipy 几何组装；其他 towns 未逐项验证。**Town10HD 扩展：有 15 TrafficLight + 3 StopSign triggers；parser 的 `if Type != 'TrafficLight'` 会把 StopSign 当 crosswalk，语义上很可能是错的**。详见 `B2DPLAN_MAPSTORE_COMPAT.md`、`B2D_MAP_TOWN_VARIANTS.md`。

## 5. CPU-only 校验

```text
OK: Bench2Drive-Plan contract (CPU only).
  arXiv 2611.38920; CC BY-NC-ND 4.0; 5 baselines
  PLUTO 64.74/35.91, Diffusion 58.78/26.36, InstructDriver 57.16/24.09
  custom 50-route v0.0.3 split; 0 overlap with old 220 / 0.0.4 val / 0.0.4 train
  privileged actor states + BEV camera; not fixed-rig 6V, not S7-deployable
  no pretrained checkpoints in tree; reference/upper-bound only
```

事实文件：`repos/ad_models/bench2drive_plan/FACTS.json`。  
测试：`experiments/ad_models/test_bench2drive_plan_contract.py`。

---

## 6. 证明了什么 / 没证明什么

### 证明

- arXiv 2611.38920、CC BY-NC-ND 4.0、五个基线及 DS/SR；
- 自定义 50-route v0.0.3 split 与旧 220 / 0.0.4 val / 0.0.4 训练均 0 key 重叠；
- 输入是特权 actor/map/navigation，PLUTO agent 不是 raw-sensor 6V；
- repo 无预训练 checkpoint；
- 实验用 v0.0.3 + legacy map repairs，不是 0.0.4 220。

### 没证明

- 本地复现这五个基线；
- 在 0.0.4 220 上的表现；
- 训练成本/显存/延迟；
- adapter 集成是否构成 derivative（需法律判断）；
- 对 S7/S5 的直接收益。

---

## 7. 对 S7/S5 的建议

1. **不作为 S7 候选**：特权输入 + CC BY-NC-ND，不能进提交镜像。
2. **可作 reference/upper bound**：如果要在同一 0.0.4 220 上比较“特权 planner vs sensor-only”，需要自己重跑五基线，成本高；先用现有 LEAD/PDM-Lite 做特权对照更划算。
3. **不要混表**：50-route v0.0.3 的数字与 220/0.0.4 的表不能放在同一列。
4. **S5 不用**：没有施工场景语义，且 license 禁衍生。
5. 若只想借它的 **scene pipeline/数据格式**，先确认 license 与上游条款；保守只读。

---

## 8. 参考

- <https://arxiv.org/abs/2611.38920>
- <https://github.com/chtholly3/Bench2Drive-Plan>
- `repos/ad_models/bench2drive_plan/{README.md,LICENSE,baseline_results.csv,bench2drive_base_train_val_split.json,FACTS.json}`
- `experiments/ad_models/test_bench2drive_plan_contract.py`
- `B2D_TRAIN_VAL_ROUTE_OVERLAP.md`、`B2D_LICENSE_SURFACE.md`、`BENCH2DRIVE_004_VAL.md`
