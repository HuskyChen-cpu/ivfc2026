# DriveSuprim：NAVSIM 强模型，但公开代码没有 B2D/CARLA agent

更新：2026-12-13  
来源：`William-Yao-2000/DriveSuprim`（main，commit `80fe792d`）、arXiv **2506.06659**、AAAI 2026、README/tree。只读/CPU 扫描；未跑 CARLA/GPU、未下载权重。  
结论先行：DriveSuprim（AAAI 2026，Apache-2.0）在 NAVSIM v1 **PDMS 93.5**、v2 **EPDMS 87.1**；论文也报告 Bench2Drive **DS 83.02 / SR 60.00**，但**官方仓库只有 NAVSIM 代码/权重，没有 `bench2drive/`、`team_code/`、`carla/` agent**。因此 B2D 数字不可从公开代码复现；只进 watchlist，不是 S7/S5 候选。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | DriveSuprim: Towards Precise Trajectory Selection for End-to-End Planning |
| 会议 | **AAAI 2026** |
| arXiv | **2506.06659** |
| 代码 | `William-Yao-2000/DriveSuprim`，commit `80fe792d` |
| License | **Apache-2.0** |
| NAVSIM v1 | **PDMS 93.5**（ViT-L） |
| NAVSIM v2 | **EPDMS 87.1**（ViT-L）；V2-99 86.0；R34 83.1 |
| B2D（论文） | **DS 83.02 / SR 60.00** |
| 权重 | Hugging Face `alkaid-2000/DriveSuprim`（NAVSIM） |

---

## 2. 方法

- 轨迹选择：从多模态候选轨迹中 coarse-to-fine 选择；
- 多阶段选择 + rotation-based augmentation + self-distillation；
- NAVSIM 上实时（ViT-L 12.5 FPS、R34 27.2 FPS）；
- 核心是 **trajectory selection/reranking**，不是新的端到端感知后端。

---

## 3. 公开仓库实际内容

`tree_paths.txt`：

```text
navsim/agents/drivesuprim/...
navsim/planning/...
scripts/{training,evaluation}/...
```

**没有**：

```text
bench2drive/
team_code/
carla/
```

README 的 checkpoint 表全是 NAVSIM（R34/V2-99/ViT-L），没有 B2D checkpoint。即：

- 论文 B2D 83.02/60.00 是 **paper-only**；
- 不能用公开代码直接跑 CARLA/B2D；
- 不能复现 B2D 分数。

---

## 4. 对 S7/S5 的影响

- **不是 S7 候选**：没有 CARLA agent/传感器契约/B2D checkpoint；
- **不是 S5 教师**：没有施工场景语义；
- **可借鉴**：coarse-to-fine trajectory selection / reranking 思路，可用于 S7 后处理或模型选择；
- 如果后续发布 B2D agent，再评估；当前只进 watchlist。

---

## 5. CPU-only 校验

```text
OK: DriveSuprim contract (CPU only).
  AAAI 2026, Apache-2.0; NAVSIM v1 PDMS 93.5 / v2 EPDMS 87.1
  paper B2D DS 83.02 / SR 60.00, but repo has no B2D/CARLA agent
  checkpoints HF alkaid-2000/DriveSuprim (NAVSIM)
  => watchlist only; not S7/S5; only coarse-to-fine selection idea
```

测试：`experiments/ad_models/test_drivesuprim_contract.py`。

---

## 6. 限制

- 未下载/未加载 checkpoint；
- 未验证 NAVSIM 指标；
- B2D 数字只来自论文；
- 没有 CARLA/B2D 代码路径。

---

## 7. 参考

- <https://github.com/William-Yao-2000/DriveSuprim>
- <https://arxiv.org/abs/2506.06659>
- 本地快照：`repos/ad_models/drivesuprim/`
- `SPACEDRIVE_BEVDRIVER_NOTE.md`、`HYDRA_NEXT_NOTE.md`
