# Bench2Drive Dev10：10 条全部属于旧 220，不能替代 0.0.4 val

更新：2026-12-12  
来源：`Thinklab-SJTU/Bench2Drive` 0.0.4 的 `leaderboard/data/drivetransformer_bench2drive_dev10.xml`、`bench2drive220.xml`、`bench2drive_0.0.4_val.xml`。只读；未跑 CARLA/GPU。  
结论先行：Dev10 的 10 条 route **全部在旧 `bench2drive220.xml`**，与 0.0.4 val 的 220 条 **0/10 重叠**。因此 Dev10 只能做旧 220 的快速 ablation，**不能替代 0.0.4 val**；S7 若用 0.0.4 评测，需要另选子集或跑完整 220。

---

## 1. Dev10 事实

Bench2Drive README：

> Dev10 is 10 clips carefully selected from the official 220 routes, to be both difficult and representative with low variance. It is suggested to be used for ablation study.

XML：`drivetransformer_bench2drive_dev10.xml`，10 条：

```text
17569, 2091, 25378, 25381, 25424,
26405, 27494, 28198, 3255, 3514
```

---

## 2. 路线集归属

| 集合 | 数量 | Dev10 重叠 |
|---|---:|---:|
| 旧 `bench2drive220.xml` | 220 | **10/10** |
| 新 `bench2drive_0.0.4_val.xml` | 220 | **0/10** |

CPU-only 校验：

```text
OK: Bench2Drive Dev10 overlap (CPU only).
  Dev10 routes: 10
  in old bench2drive220.xml: 10/10
  in 0.0.4 val: 0/10
  => Dev10 is an old-220 quick-dev subset; it cannot substitute 0.0.4 val
```

---

## 3. 影响

- 旧 220 的 Dev10 结果不能直接用于 0.0.4 排名；
- 0.0.4 需要新的 10 条子集，或直接跑完整 220；
- 如果论文/代码只报 Dev10，必须注明是旧 220；
- S7 的快速 ablation 若固定 0.0.4，应重新选 10 条代表性路线，不能复用 Dev10。

---

## 4. 参考

- `repos/ad_models/bench2drive_004/drivetransformer_bench2drive_dev10.xml`
- `repos/ad_models/bench2drive_004/bench2drive220.xml`
- `repos/ad_models/bench2drive_004/bench2drive_0.0.4_val.xml`
- `experiments/ad_models/test_b2d_dev10_overlap.py`
- `BENCH2DRIVE_004_VAL.md`
