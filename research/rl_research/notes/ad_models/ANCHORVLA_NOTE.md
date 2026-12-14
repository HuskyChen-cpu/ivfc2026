# AnchorVLA：InternVL2-1B + anchor/residual flow，B2D 89.92/77.28，74ms，但无 code/weights

更新：2026-12-14  
来源：arXiv **2607.03182v2**（2026-12-02）、论文 PDF。只读/CPU；未下载权重、未跑 CARLA/GPU。  
结论先行：AnchorVLA 是 **单前视 VLA** 的强延迟参考：用 **K=100 trajectory-pattern anchors + M=6 候选 + DARF 2 步 residual flow**，把高层行为决策和连续轨迹分开。Bench2Drive **DS 89.92 / SR 77.28 / efficiency 251.14 / comfort 28.94**；Table 6 报告 **74 ms** 完整轨迹生成（无 shared CoT），介于 SimLingo 38ms 与 SimLingo-AR 361ms 之间。但 **无 code/weights**，输出是 **20 direction + 10 velocity waypoints**，不是 6×2，且不是 fixed-rig 6V。它是 1V fallback 的 latency/架构参考，不是现成方案。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **AnchorVLA: Bridging Discrete Decisions and Continuous Trajectories for Vision-Language-Action Planning** |
| arXiv | **2607.03182**（v2 2026-12-02；初版 2026-07） |
| 单位 | Tsinghua University；Southeast University；Meituan；Dongfeng Motor |
| 作者 | Qi Liu, Yabei Li, Heng Zhang, Lei He |
| 类型 | VLA planner，不是 benchmark |
| code/weights | **未发布**（无 GitHub/HF 链接） |
| License | arXiv.org perpetual non-exclusive |

---

## 2. 架构

| 组件 | 事实 |
|---|---|
| Backbone | **InternVL2-1B**（InternViT-300M + Qwen2-0.5B-Instruct） |
| **DAAR** | Decision-as-Anchor Representation；**K=100** trajectory-pattern anchors；**M=6** 候选 |
| **DARF** | Decision-Anchored Residual Flow；**2 Euler steps**；flow decoder 10ms |
| 输出 | **20 direction waypoints @1m**（2.5s horizon）+ **10 velocity waypoints @2.5s** |
| 输入 | front-view camera image tiles + language prompt + GPS target points/nav commands |
| 训练 | DAAR 15 epochs 8×A100 batch16；DARF 15 epochs 4×A100 batch32 |

关键：

- 不做 coordinate-level autoregressive；用 anchor token 表示 behavior-level 决策；
- DARF 在选定 anchor 的 residual space 里生成连续轨迹；
- K=100 anchors、M=6 candidates、2 步 flow；
- 输出是 **20 path + 10 speed**，与 SimLingo 系格式接近，不是 6×2。

---

## 3. Bench2Drive

| 方法 | Planning | DS | SR (%) | Efficiency | Comfort |
|---|---|---|---:|---:|---:|
| SimLingo | MLP | 85.07 | 67.27 | 259.23 | 33.67 |
| SimLingo-AR | coordinate AR | 89.57 | 73.18 | 250.30 | 26.13 |
| LinkVLA | VLA | 91.01 | 74.55 | 255.84 | 34.62 |
| BridgeDrive | diffusion | 87.99 | 74.99 | 236.49 | 20.98 |
| **AnchorVLA** | **DAAR + DARF** | **89.92** | **77.28** | 251.14 | 28.94 |

注意：

- **SR 77.28** 高于 LinkVLA 74.55、BridgeDrive 74.99、SimLingo 67.27；
- **DS 89.92** 略低于 LinkVLA 91.01；
- 论文称 state-of-the-art SR，不是 DS 绝对最高；
- 这些是论文数字，未本地复现。

---

## 4. 延迟

| 方法 | Latency |
|---|---:|
| SimLingo | **38 ms** |
| SimLingo-AR | **361 ms** |
| **AnchorVLA** | **74 ms** |

- Table 6 的 74ms 是“完整轨迹生成、未含 shared CoT”；
- Table 1 里的 251.14 是 **Efficiency**，不是 latency，别混用；
- 74ms 对 10Hz 闭环有吸引力，但仍是 1V、无权重；
- 3090 未测；不同 backbone/硬件不能直接换算。

---

## 5. 输出契约

```text
Direction: 20 spatial waypoints, 1 m increments, 2.5 s horizon
Velocity:  10 future ego waypoints, 2.5 s horizon
```

对 S7：

- S7 需要 6×2 @0.5s；AnchorVLA 是 20+10，需要 adapter；
- 不能直接沿用 6×2 控制器；
- 需要确认 waypoint 坐标系/朝向/速度单位；
- 1V front camera，不是 fixed-rig 6V。

---

## 6. 对 S7/S5 的判断

**S7：1V latency/架构参考，不是 drop-in。**

- 74ms + 89.92/77.28，在同 backbone 下比 SimLingo-AR 361ms 快很多；
- Anchor/residual flow 的“离散决策 + 连续执行”接口对 S7 输出 adapter 有参考价值；
- 但无 code/weights，不能 smoke/复现；
- 单前视 FOV（论文未在正文明确）与 fixed-rig 6V 不匹配；
- 若权重发布且 3090 ≥10Hz，可作为 1V fallback 候选；AlignDrive 仍是 6V primary。

**S5：不直接相关。**

- 没有施工区语义/特权接口；
- 但 anchor 行为分类（lane keeping/braking/yielding/turning/overtaking）可参考到 S5 行为层。

---

## 7. License/可用性

- 论文：arXiv.org perpetual non-exclusive；
- code/weights：**未发布**；
- 不能复现 89.92/77.28，也不能再分发；
- 当前只进 watchlist/1V latency reference。

---

## 8. CPU-only 校验

```text
OK: AnchorVLA contract (CPU only).
  InternVL2-1B; DAAR K=100/M=6; DARF 2 Euler steps
  B2D 89.92/77.28; latency 74 ms; output 20+10 waypoints
  single front camera; not fixed-rig 6V
  no code/weights; no CARLA/GPU
```

事实文件：`repos/ad_models/anchorvla/FACTS.json`。  
测试：`experiments/ad_models/test_anchorvla_contract.py`。

---

## 9. 证明了什么 / 没证明什么

### 证明

- arXiv 2607.03182v2、Tsinghua/Southeast/Meituan/Dongfeng；
- InternVL2-1B、DAAR K=100/M=6、DARF 2 steps；
- B2D 89.92/77.28 / efficiency 251.14 / comfort 28.94；
- latency 74ms（Table 6），SimLingo-AR 361ms；
- 输出 20 direction + 10 velocity；
- 训练 8×A100 + 4×A100；
- 无 code/weights。

### 没证明

- 本地复现；
- 3090 latency/显存；
- fixed-rig 6V 适配；
- 20+10 → 6×2 转换；
- code/weights license。

---

## 10. 参考

- <https://arxiv.org/abs/2607.03182>
- <https://arxiv.org/pdf/2607.03182>
- `repos/ad_models/anchorvla/{FACTS.json,SOURCE.md,ABSTRACT.md}`
- `experiments/ad_models/test_anchorvla_contract.py`
