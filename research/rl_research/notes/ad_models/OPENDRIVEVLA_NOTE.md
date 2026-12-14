# OpenDriveVLA：AAAI 2026、Apache-2.0、0.5B，但 nuScenes 开环、无 CARLA/B2D

更新：2026-12-14  
来源：`DriveVLA/OpenDriveVLA`（main）、README、LICENSE、arXiv **2503.23463**、HF `OpenDriveVLA/OpenDriveVLA-0.5B`、repo tree。只读/CPU 扫描；未跑 CARLA/GPU、未下载权重。  
结论先行：OpenDriveVLA（AAAI 2026，**Apache-2.0**）有推理代码和 **0.5B checkpoint**（1.466GB），但它是 **nuScenes 开环** VLA：repo tree 只有 `nuscenes_llava_dataset` 等，**没有 CARLA/Bench2Drive/team_code**。它不是 S7/S5 候选；只作为轻量 VLA 参考/ watchlist。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | OpenDriveVLA: Towards End-to-end Autonomous Driving with Large Vision Language Action Model |
| 会议 | **AAAI 2026** |
| arXiv | **2503.23463** |
| 代码 | `DriveVLA/OpenDriveVLA`（main） |
| License | **Apache-2.0** |
| 模型 | 0.5B / 3B / 7B，Qwen2.5 系 |
| 权重 | HF `OpenDriveVLA/OpenDriveVLA-0.5B`（gated auto） |
| Checkpoint | `model.safetensors` **1,466,080,342 B / 1.37 GiB** |
| 训练脚本 | **未发布**（README TODO 未勾选） |
| 数据 | **nuScenes open-loop**；无 CARLA/B2D |

---

## 2. 方法/输入

- 输入：2D + 3D instance-aware visual representations、ego state、language command；
- 用条件 agent trajectory forecasting 把交互建模放进自回归解码；
- 输出离散 waypoint 序列；
- 0.5B/3B/7B 三个规模，0.5B 最轻。

---

## 3. 指标（nuScenes 开环，paper Table I）

| 模型 | 指标 | Avg L2 (m) | Avg Collision (%) |
|---|---|---:|---:|
| OpenDriveVLA-0.5B | ST-P3 | **0.35** | **0.09** |
| OpenDriveVLA-0.5B | UniAD | 0.68 | 0.26 |
| OpenDriveVLA-3B | ST-P3 | 0.33 | 0.10 |
| OpenDriveVLA-7B | ST-P3 | 0.33 | 0.10 |

这些都是 **open-loop** L2/collision，不能与 Bench2Drive 的 DS/SR 直接比较；论文自己也指出 nuScenes 开环可能偏乐观。

---

## 4. 对 S7/S5 的影响

- **不是 S7 候选**：没有 CARLA agent / B2D 闭环 / 6V+LiDAR 契约；输入是 nuScenes 视觉/实例特征 + 语言；
- **不是 S5 教师**：没有施工场景语义/特权接口；
- 0.5B checkpoint 1.37GB，显存上 3090 可承受，但**跑不了 CARLA 闭环**；
- 作为轻量 VLA 参考：0.5B 在 nuScenes 开环已接近 3B/7B，说明小 VLA 有潜力；但 S7 需要 CARLA/B2D 适配，不是 drop-in；
- 只进 watchlist。

---

## 5. CPU-only 校验

```text
OK: OpenDriveVLA contract (CPU only).
  AAAI 2026, Apache-2.0; 0.5B checkpoint 1,466,080,342 B (gated auto)
  inference code + checkpoint released; training scripts unchecked
  nuScenes open-loop only; no CARLA/Bench2Drive/team_code
  ST-P3 0.5B: L2 0.35 m / collision 0.09%; UniAD: 0.68 / 0.26%
  => watchlist reference; not S7/S5
```

事实文件：`repos/ad_models/opendrivevla/FACTS.json`。  
测试：`experiments/ad_models/test_opendrivevla_contract.py`。

---

## 6. 证明了什么 / 没证明什么

### 证明

- AAAI 2026、Apache-2.0、0.5B checkpoint 大小/gated 状态；
- 推理代码/权重已发布，训练脚本未发布；
- repo 是 nuScenes 开环，无 CARLA/B2D/team_code；
- 0.5B ST-P3 0.35m/0.09%，UniAD 0.68m/0.26%。

### 没证明

- 本地复现指标；
- 3090 推理延迟/显存；
- 迁移到 CARLA/B2D 的可行性；
- 训练脚本/数据是否会发布；
- CARLA 闭环。

---

## 7. 参考

- <https://github.com/DriveVLA/OpenDriveVLA>
- <https://arxiv.org/abs/2503.23463>
- <https://huggingface.co/OpenDriveVLA/OpenDriveVLA-0.5B>
- `repos/ad_models/opendrivevla/{README.md,LICENSE,hf_model_metadata.json,FACTS.json}`
- `experiments/ad_models/test_opendrivevla_contract.py`
- `LVDRIVE_NOTE.md`、`AUTOVLA`/`UNIDRIVEVLA` 相关 note
