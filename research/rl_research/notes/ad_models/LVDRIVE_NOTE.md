# LVDrive：arXiv 2026、camera-only VLA、B2D 80.71/58.26、无公开代码

更新：2026-12-14  
来源：arXiv **2605.22089**、HTML Table 1/2、GitHub 搜索。只读/CPU 扫描；未跑 CARLA/GPU、未下载权重、未找到公开代码。  
结论先行：LVDrive 是 ORION 系的 camera-only VLA，用 **未来前视 VQGAN code embedding** 做潜空间视觉监督，B2D **DS 80.71 / SR 58.26**，高于 ORION/MindDrive，但低于可部署的 SparseDriveV2/AlignDrive/HiP-AD；训练用 **32×H20 96GB**，且**没有公开代码/权重**，只进 watchlist。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | LVDrive: Latent Visual Representation Enhanced Vision-Language-Action Autonomous Driving Model |
| arXiv | **2605.22089**（v1，2026-05-21） |
| Venue | abs 页未列会议（arXiv 2026） |
| 代码/权重 | **未找到公开版本**（GitHub 搜索 0；论文页无 code link） |
| License | unknown / paper-only |
| 模态 | **C（camera-only）** |
| 训练 | 32× NVIDIA H20 96GB |
| 基座 | ORION stage-1 weights；EVA-02-L + QT-Former；Vicuna v1.5 + LoRA |

---

## 2. 方法

- 标准 VLA 依赖稀疏动作监督；LVDrive 增加**未来视觉表示**监督；
- 在 LLM placeholder token 上回归 **6 个未来前视 VQGAN code embedding**，一次 forward 完成，不走自回归像素生成；
- 两阶段轨迹解码：VAE-based planner + trajectory refiner，refiner cross-attend 到潜空间未来特征；
- 目标是用语义潜空间监督替代像素级重建，提升规划。

---

## 3. B2D 结果（paper，未复现）

| 方法 | 模态 | DS | SR (%) | Efficiency | Comfort | Mean Ability |
|---|---|---:|---:|---:|---:|---:|
| ORION | C/L | 77.74 | 54.62 | 151.48 | 17.38 | 0.68* |
| MindDrive | C/L | 78.04 | 55.09 | — | — | — |
| **LVDrive** | **C** | **80.71** | **58.26** | **155.77** | **14.34** | **0.63/54.90** |
| HiP-AD | C | 86.77 | 69.09 | 203.12 | 19.36 | 72.1 |
| AlignDrive | C/L | 89.07 | 73.18 | 212.07 | 16.86 | — |
| SparseDriveV2 | C/L | 89.15 | 70.00 | — | — | — |

\* 表中 ORION 的 mean ability 列可能不是同一指标；以 LVDrive 的 54.90 为准。  
LVDrive 比 ORION 提升 +2.97 DS / +3.64 SR，但仍比 HiP-AD 低约 6 DS / 11 SR，比 AlignDrive 低约 8.4 DS / 14.9 SR。

---

## 4. 训练/推理

- 训练：32×H20 96GB；不适合 3090 全量训练；
- 论文未给出单帧推理延迟（第三方 wiki 提到 2.03 s/frame，但本轮未在论文表确认，暂不引用为结论）；
- camera-only，若代码发布，需核对 FOV/相机数与 fixed-rig 差异；
- 目前无 checkpoint，无法测 3090 VRAM/延迟。

---

## 5. 对 S7/S5 的影响

- **不是 S7 候选**：无公开代码/权重；分数低于三个可部署 6V 候选；训练成本高；
- **不是 S5 教师**：无施工场景语义/特权接口；
- 作为 ORION 系 VLA 的“潜空间未来监督”参考：说明 camera-only VLA 能到 80.7/58.3，但仍未追上 6V 评分式规划器；
- 只进 watchlist；等 code/weights 再评估。

---

## 6. CPU-only 校验

```text
OK: LVDrive paper contract (CPU only).
  arXiv 2605.22089; camera-only VLA; ORION stage-1 init
  B2D: 80.71/58.26, efficiency 155.77, comfort 14.34
  mean ability 54.90; trained on 32x NVIDIA H20 96GB
  no public code/weights; exact FOV/camera pose not released
  below SparseDriveV2/AlignDrive/HiP-AD; watchlist only
```

事实文件：`repos/ad_models/lvdrive/FACTS.json`。  
测试：`experiments/ad_models/test_lvdrive_contract.py`。

---

## 7. 证明了什么 / 没证明什么

### 证明

- LVDrive 的 B2D 80.71/58.26、camera-only、ORION stage-1 初始；
- 训练 32×H20；无公开代码/权重；
- 分数低于 SparseDriveV2/AlignDrive/HiP-AD。

### 没证明

- 论文数字本地复现；
- 推理延迟/3090 显存；
- 精确 FOV/相机位姿（未发布）；
- 代码/权重是否会发布；
- CARLA 闭环。

---

## 8. 参考

- <https://arxiv.org/abs/2605.22089>
- `repos/ad_models/lvdrive/FACTS.json`、`SOURCE.md`
- `experiments/ad_models/test_lvdrive_contract.py`
- `ORION`/`SparseDriveV2`/`AlignDrive`/`HiP-AD` 相关 note
