# GraphPilot × SimLingo：训练时场景图，测试时零开销

更新：2026-12-12  
来源：**GraphPilot: Grounded Scene Graph Conditioning for Language-Based Autonomous Driving**（arXiv **2511.11266**，WACV 2027，Esslingen/Freiburg）、`iis-esslingen/GraphPilot`（Apache-2.0，commit `8d0afa77`）。只读；未下载权重、未跑 CARLA/GPU。  
结论先行：GraphPilot 把 ego-centric CARLA scene graph **只注入训练 prompt**（SG10），测试时用**未修改的 SimLingo agent**，因此**零测试时开销**。SimLingo B2D 从 **DS 87.4 / SR 0.72** 提升到 **88.9 / 0.73**。代码/补丁公开，Apache-2.0；但没有预训练 SG10 checkpoint，需要 SimLingo fine-tune + CARLA scene graph 数据。FOV 仍是 SimLingo 110°，fixed-rig 64.56° 风险不变。

---

## 1. 基本信息

- 论文：GraphPilot: Grounded Scene Graph Conditioning for Language-Based Autonomous Driving。
- arXiv：**2511.11266**；WACV 2027。
- 机构：Esslingen University of Applied Sciences、University of Freiburg。
- 代码：<https://github.com/iis-esslingen/GraphPilot>。
- License：**Apache-2.0**。
- 支持：LMDrive、BEVDriver、**SimLingo**；SpaceDrive 后续。
- 本地快照：`repos/ad_models/graphpilot/`。

---

## 2. 方法

- 训练时（SG10）把 ego-centric scene graph 序列化后注入 SimLingo driving prompt；
- 图来源：CARLA scene graph（actors、lanes、roads、关系）；
- 抽象层级：
  - Full：完整 lane-level graph；
  - Road-Level：collapse lanes to roads；
  - **Actor-Only**：~10× 更少 token，保留关键交互；
- 序列化：Text / JSON / YAML / free-form；prompt V1–V3；
- 测试时：
  - **不注入 scene graph**；
  - 使用未修改的 upstream `team_code/agent_simlingo.py`；
  - 无额外感知/延迟开销。

SimLingo 最佳 SG10 配置：**Actor-Only + JSON + V2**。

---

## 3. 结果

Bench2Drive（220 routes）：

| Setting | DS | SR |
|---|---:|---:|
| SimLingo `SG00-PT` | 87.4 | 0.72 |
| **+ GraphPilot SG10** | **88.9** | **0.73** |

LangAuto：

| Planner | Baseline mean DS | + GraphPilot |
|---|---:|---:|
| LMDrive | 42.9 | **51.8** |
| BEVDriver | 44.7 | **56.1** |

注意：这些是论文/README 报告值，**未在本机复现**；B2D route set 未确认，不能与 0.0.4 表直接横比。

---

## 4. 代码/集成

`SimLingo/training.patch`：

- 新增 `simlingo_training/config/experiment/scene_graph_fine_tuning.yaml`；
- 新增 `scene_text_version` 配置（默认空，关闭）；
- 数据侧读取 `scene_graph_paths`；
- prompt 侧 `format_simlingo_driving_prompt`；
- 训练脚本 `train_scene_graph_fine_tuning.sh`。

`graphpilot` 包：

```python
abstract_structural_object_nodes
format_scene_graph_prompt
format_simlingo_driving_prompt
scene_graph_to_prompt_short
get_scene_graph_path
```

- 需要 CARLA scene graph 数据（`scene_graph/*.pkl`）；
- 可用 `graphpilot-convert` 转 Full/Road/Actor-Only 的 txt/json/yaml；
- **没有预训练 SG10 checkpoint**；需要自己 fine-tune SimLingo。

CPU-only 校验：

```text
OK: GraphPilot x SimLingo contract (CPU only).
  Apache-2.0, WACV 2027, arXiv 2511.11266
  SG10: scene graph only during training; test-time uses unmodified SimLingo agent
  B2D: DS 87.4 -> 88.9, SR 0.72 -> 0.73
  requires SimLingo fine-tune + CARLA scene graphs; no pre-trained SG10 checkpoint
  FOV remains SimLingo 110 deg; fixed-rig 64.56 deg risk remains
```

---

## 5. 对 S7 的影响

### 优点

- **零测试时开销**：不需要在部署时提供 scene graph；
- Apache-2.0；
- 单前视 SimLingo 系，绕过 6V 接口缺口；
- B2D 88.9/0.73，高于 SafeDriveVLA，接近 SparseDriveV2；
- 训练时利用 CARLA 特权图，可能提升交互场景。

### 限制

- 需要 SimLingo fine-tune + CARLA scene graph 数据；
- 没有预训练 SG10 checkpoint；
- FOV 仍是 110°，fixed-rig 64.56° 的分布差仍在；
- 训练数据是 B2D/CARLA，不能直接混 IVFC S5；
- 需要 CARLA scene graph 采集，增加训练管线复杂度。

### 结论

- GraphPilot 是 **SimLingo 的训练增强路线**，不是新的推理后端；
- 如果 S7 决定走 SimLingo/GraphPilot，需要先解决 FOV/fine-tune；
- 当前 SafeDriveVLA 仍是最容易先跑的单前视候选；
- GraphPilot 可进“训练增强 watchlist”，优先级低于 SafeDriveVLA/SparseDriveV2 的 smoke。

---

## 6. 参考

- 论文：<https://arxiv.org/abs/2511.11266>
- 代码：<https://github.com/iis-esslingen/GraphPilot>
- 本地快照：`repos/ad_models/graphpilot/`
- `experiments/ad_models/test_graphpilot_contract.py`
- `SIMLINGO_INPUT_PREPROCESS.md`、`S7_FOV_MISMATCH.md`
