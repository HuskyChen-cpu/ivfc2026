# 开环指标能预测闭环吗？NAVSIM/Bench2Drive 相关性

更新：2026-12-12  
来源：论文 **Do Open-Loop Metrics Predict Closed-Loop Driving? A Cross-Benchmark Correlation Study of NAVSIM and Bench2Drive**（arXiv **2605.00066**）。只读；未跑 CARLA/GPU。  
结论先行：**nuScenes 式 open-loop L2 与 B2D 闭环 DS 没有稳定相关性**；NAVSIM PDMS 与 B2D DS 有较强正相关，但仍有 ranking inversion；单个 NAVSIM 分量里 **Ego Progress（EP）** 最强（ρ≈0.83），collision（NC）较弱（ρ≈0.45）。S7 不能只靠 open-loop L2 选模型；闭环 CARLA 仍是最终判据。

---

## 1. 论文信息

- 标题：Do Open-Loop Metrics Predict Closed-Loop Driving? A Cross-Benchmark Correlation Study of NAVSIM and Bench2Drive。
- arXiv：**2605.00066**（2026-04）。
- 类型：评测方法/相关性研究，不是新模型；不提供 S5/S7 权重。
- 数据/benchmark：NAVSIM v2（PDMS/EPDMS）与 Bench2Drive 220 routes。

---

## 2. 关键结论

### 2.1 传统 L2 不可靠

- 传统 open-loop **L2 displacement** 与 B2D DS **没有稳定相关性**（n=7 paired methods）；
- 原因：L2 可以被 ego status/速度/直行比例解释，不能反映闭环后果；
- 这与 B2D 官方“不要再报 nuScenes open-loop planning L2”的立场一致。

### 2.2 NAVSIM PDMS 更好，但不完美

- NAVSIM **PDMS** 与 B2D DS 有较强正相关（n=8 paired methods）；
- 但仍有 **ranking inversions**（顺序会翻转）；
- PDMS 不能替代 CARLA 闭环，只能做更便宜的预筛选。

### 2.3 单个分量的预测力

- **Ego Progress（EP）** 是最强单分量预测器（ρ≈0.83）；
- Collision（NC）较弱（ρ≈0.45）；
- 其他分量（TTC/LK/HC/EC）不等价；
- 结论：不能用一个“总 L2”或单个 collision 指标代替闭环。

---

## 3. 对 S7/S5 的影响

### S7

- **不要用 nuScenes open-loop L2 选 S7 模型**：SafeDriveVLA/Orion-Lite/MindDrive/ORION 的 L2 差异不能预测 B2D DS。
- 如果必须用 open-loop 预筛：
  - 优先 NAVSIM PDMS/EP，而不是 L2；
  - 记录 ranking inversion 风险；
  - 最终仍要跑 CARLA/B2D/CARLA-F/B2D-C。
- 对 IVFC S7，最稳的流程仍是：
  1. 单帧/开环 smoke 排除明显坏模型；
  2. CARLA 闭环小规模验证；
  3. B2D/CARLA-F/B2D-C 评测；
  4. 部署扰动（Bench2Drive-Robust 协议）。

### S5

- S5 教师筛选同样不能只看 open-loop L2；LEAD/CaRL 的闭环行为才是关键。
- S5 数据本身不依赖该论文。

---

## 4. 与已有笔记的关系

- `B2D_COMFORT_METRIC_BUGS.md`：B2D comfort 指标本身也有实现问题，进一步说明不能只看单一指标。
- `BENCH2DRIVE_ROBUST_NOTE.md`：clean DS 高不等于鲁棒。
- `FAIL2DRIVE_NOTE.md`：paired-route 泛化 gap。
- `SAFEDRIVEVLA_BENCHMARKS.md`：CARLA-F/B2D-C/B2D-Adv 提供更细的能力评测。

---

## 5. 参考

- 论文：<https://arxiv.org/abs/2605.00066>
- NAVSIM：<https://github.com/autonomousvision/navsim>
- Bench2Drive：<https://github.com/Thinklab-SJTU/Bench2Drive>
- `B2D_COMFORT_METRIC_BUGS.md`
- `BENCH2DRIVE_ROBUST_NOTE.md`
- `FAIL2DRIVE_NOTE.md`
- `SAFEDRIVEVLA_BENCHMARKS.md`
