# GeoAuto：output-level geometry supervision，B2D 79.69/50.91，无 code/weights

更新：2026-12-14  
来源：arXiv **2612.15210v1**（2026-12-09）abs/HTML。只读/CPU；未跑 CARLA/GPU、未下载代码/权重。  
结论先行：GeoAuto 是 XPeng/WashU 的 camera-only VLA 论文。核心是在**训练时**让 VLM 从自己的视觉 token 预测 per-pixel metric point map，并让 occupancy expert 预测 class-agnostic occupancy + scene flow；**推理时 geometry heads 全部移除**，所以保持 base model 的输入/延迟/显存。B2D official 220（论文未 pin old/0.0.4）上 **DS 79.69 / SR 50.91 / Avg L2 0.63**，高于同表的 UniDriveVLA/ORION，但**低于 AlignDrive 89.07/SR73.18 和 SparseDriveV2 89.15/SR70.00**；且**没有公开代码/权重**。只进 watchlist，作为“无推理开销几何监督”的参考。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | GeoAuto: Output-Level Geometry Supervision for Driving VLAs |
| arXiv | **2612.15210** |
| 提交 | 2026-12-09 |
| 作者/机构 | Feng Qiao 等；XPeng Motors + Washington University in St. Louis |
| 会议 | 未标注（arXiv preprint） |
| License | **arXiv.org perpetual non-exclusive license**；code/weights 未声明 |
| 代码/权重 | **arXiv 页面无公开链接** |
| Base model | **Qwen3-VL-2B**（UniDriveVLA stage-1 初始化） |
| 输入 | all surround views，**544×960**；推理时 camera-only |
| 训练 | official Bench2Drive base set；NVIDIA H800；Flow-GRPO 变体 |

---

## 2. 方法

训练时：

1. VLM 从自己的 image tokens 预测 **per-pixel metric point map**；
2. occupancy expert 预测 **class-agnostic occupancy + scene flow**；
3. targets 由 LiDAR/3D boxes 离线构建；
4. 训练后**移除所有 geometry heads**。

因此：

- 推理阶段仍是 **camera-only**；
- 不把 LiDAR/depth/3D foundation model 放进推理 loop；
- 论文消融称 input-level/feature-level geometry 注入会增加 **37–62% latency**、近 2× memory，且不提升规划；output-level 监督无推理开销；
- 有效条件：target 必须 class-agnostic，且梯度要到达 fully trained vision encoder。

---

## 3. Bench2Drive 指标（official 220，未 pin old/0.0.4）

| Method | Avg L2 | DS | SR (%) | Effi | Comf |
|---|---:|---:|---:|---:|---:|
| UniDriveVLA | 0.72 | 78.37 | 51.82 | 198.86 | 11.78 |
| ORION | 0.68 | 77.74 | 54.62 | 151.48 | 17.38 |
| **GeoAuto** | **0.63** | **79.69** | **50.91** | **200.10** | **8.97** |
| AlignDrive（外部表） | – | 89.07 | 73.18 | – | – |
| SparseDriveV2（外部表） | – | 89.15 | 70.00 | – | – |

注意：

- 论文 Table 2 **没有** AlignDrive/SparseDriveV2/LEAD；“最高 DS”只限其表内比较；
- **SR 50.91 低于 ORION 54.62**，不是全面领先；
- 论文只说 **official 220**，**没有 pin** 是旧 220 还是 0.0.4 val；不能假设是 0.0.4，也不能直接与 0.0.4 表横比；
- Comfort 8.97 很低，作者明确说 comfort 不是目标；
- 不能与不同 checkpoint/route set 的分数横比。

---

## 4. 对 S7/S5 的判断

- **不是 S7 候选**：无 code/weights、无 CARLA agent、无 fixed-rig 6V 适配；DS 也低于当前 primary/conditional；
- **不是 S5 教师**：没有施工场景语义/特权接口；
- **可借鉴**：如果以后要训练 6V VLA，output-level geometry 是“无推理开销”的正则思路；但需要 LiDAR/3D boxes 构建训练 target，属于训练期特权；
- surround-view 544×960 与 fixed-rig 1600×900/FOV64.5 不同，仍要做 K/crop/相机顺序适配；
- 论文使用 H800，3090 训练可行性未测；推理显存/延迟未测。

---

## 5. 附带修正：0.0.4 val 缺 `<weathers>` 不会让官方 parser 崩

第 130 轮标记了 0.0.4 val 的 4 条 route（4/12/24/28）缺 `<weathers>`。本轮补查官方/B2D 的 `route_parser.py`：

```python
weathers_elem = route.find("weathers")
if weathers_elem is None:
    return weathers  # empty list
```

- `leaderboard_0916/leaderboard/utils/route_parser.py` 和 SafeDriveVLA vendored B2D parser 都做了判空；
- 所以 **官方 parser 不会 AttributeError**，这 4 条 route 只是没有天气切换（空 weather 列表）；
- 仍要警惕自定义 harness 写 `route.find("weathers").iter("weather")`；本轮 `test_b2d_train_val_overlap.py` 已加入源码断言。

---

## 6. CPU-only 校验

```text
OK: GeoAuto paper contract (CPU only).
  arXiv 2612.15210; Qwen3-VL-2B; surround views 544x960; camera-only inference
  B2D official 220 (unpinned): DS 79.69 / SR 50.91 / L2 0.63 / Comf 8.97
  no public code/weights; below AlignDrive 89.07 and SparseDriveV2 89.15
  output-level geometry: no inference overhead; watchlist only
```

事实文件：`repos/ad_models/geoauto/FACTS.json`。  
测试：`experiments/ad_models/test_geoauto_contract.py`。

---

## 7. 证明了什么 / 没证明什么

### 证明

- arXiv 2612.15210、Qwen3-VL-2B、544×960、camera-only inference；
- B2D official 220（未 pin old/0.0.4）：DS 79.69 / SR 50.91 / L2 0.63 / Comf 8.97；
- 无公开 code/weights 链接；
- 官方/B2D route parser 对缺 `<weathers>` 返回空列表，不崩。

### 没证明

- 本地复现 GeoAuto 指标；
- code/weights 是否存在但未公开；
- 3090 训练/推理可行性、显存、延迟；
- 6V fixed-rig 适配成本；
- 0.0.4 val 表现；
- 任何 license 授权（arXiv license 不是模型权重许可）。

---

## 8. 参考

- <https://arxiv.org/abs/2612.15210>
- `repos/ad_models/geoauto/{SOURCE.md,FACTS.json}`
- `experiments/ad_models/test_geoauto_contract.py`
- `experiments/ad_models/test_b2d_train_val_overlap.py`
- `B2D_TRAIN_VAL_ROUTE_OVERLAP.md`
- `repos/ad_models/leaderboard_0916/leaderboard/utils/route_parser.py`
- `repos/ad_models/safedrive_vla/third_party/bench2drive/leaderboard/leaderboard/utils/route_parser.py`
