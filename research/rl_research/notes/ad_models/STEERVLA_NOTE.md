# SteerVLA：VLM→语言→VLA 分层，B2D 90.71/73.64，施工区长尾 96.50 vs 62.66

更新：2026-12-15  
来源：arXiv **2602.08440v2**、论文 PDF、项目页。只读/CPU；未下载权重、未跑 CARLA/GPU。  
结论先行：SteerVLA 是 **高层 VLM 生成 reasoning + meta-action，低层 VLA 执行** 的分层系统。B2D **90.71/73.64**（+4.77 DS vs SimLingo 85.94/66.82）；在 **Bench2Drive-LongTail（11 类/80 路由）** 上 **91.91 vs 83.87（+8.04）**，其中 **Construction Zone 96.50 vs 62.66**、Traffic Accident 86.33 vs 68.91、Blocked Intersection 100 vs 76.86。它是 S5 施工区长尾的强参考，也是 S7 “慢高层 VLM + 快低层 VLA”的架构参考；但 **无 code/weights**，2.51s latency 与 20Hz 控制的关系需要澄清，且单前视不是 fixed-rig 6V。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **SteerVLA: Steering Vision-Language-Action Models in Long-Tail Driving Scenarios** |
| arXiv | **2602.08440v2**（初版 2026-02） |
| 单位 | Stanford University；UC Berkeley |
| 作者 | Tian Gao, Celine Tan, Catherine Glossop, Timothy Gao, Jiankai Sun, Kyle Stachowicz, Shirley Wu, Oier Mees, Dorsa Sadigh, Sergey Levine, Chelsea Finn |
| 类型 | hierarchical VLM→VLA planner |
| code/weights | **未发布**（项目页无 code/checkpoint） |
| License | arXiv.org perpetual non-exclusive |

---

## 2. 架构

| 组件 | 事实 |
|---|---|
| High-level | **InternVL2-1B** VLM，fine-tune 出 reasoning trace + meta-action（语言指令） |
| Low-level | **InternVL2-1B** VLA + 两个 MLP waypoint heads；language-conditioned |
| Backbone | InternVL2-1B（Qwen2.5-0.5B-Instruct + InternViT-300M-448px） |
| 接口 | fine-grained language instructions（高层→低层） |
| 输入 | 单前视 camera、routing commands、ego states |
| LiDAR | 无 |
| fixed-rig 6V | **否** |
| 训练 | SimLingo trajectories/meta-actions + VLM-augmented language annotations；high-level 20 epochs，low-level 30 epochs |

关键：

- 高层 VLM 先解释场景、给出 meta-action；
- 低层 VLA 以语言指令 + 当前图像/ego state 输出 waypoints；
- 语言接口让高层 reasoning 更直接地约束 control；
- 论文明确单前视限制侧后方可见性，未来工作是多视角。

---

## 3. Bench2Drive

| 方法 | Sensors | DS | SR (%) |
|---|---|---|---:|
| DriveMoE | M | 74.22 | 48.64 |
| ORION | M | 77.74 | 54.62 |
| AutoVLA | M | 78.84 | 57.73 |
| SimLingo | S | 85.94 | 66.82 |
| **SteerVLA** | **S** | **90.71** | **73.64** |

注意：

- 论文 Table 3 的 SimLingo 是 **85.94/66.82**，与其他表的 85.07/67.27 略有差异；不要混用；
- SteerVLA **+4.77 DS**；
- 单前视 S，不是 6V；
- 这些是论文数字，未本地复现。

---

## 4. Bench2Drive-LongTail（11 类/80 路由）

| 类别 | Routes | SimLingo DS | SteerVLA DS |
|---|---:|---:|---:|
| Illegally Parked Vehicle | 10 | 96.00 | 100.00 |
| Adjacent Door Opening | 5 | 92.00 | 92.00 |
| Roadside Cyclist | 10 | 88.00 | 88.00 |
| **Construction Zone** | **10** | **62.66** | **96.50** |
| **Traffic Accident** | **10** | **68.91** | **86.33** |
| Jaywalking Pedestrian | 10 | 100.00 | 95.00 |
| Crossing Vehicle Runs Red | 5 | 71.94 | 72.06 |
| Control Loss | 5 | 100.00 | 100.00 |
| Hard Brake | 5 | 100.00 | 98.86 |
| **Blocked Intersection** | **5** | **76.86** | **100.00** |
| Yield to Emergency Vehicle | 5 | 70.00 | 76.00 |
| **Route-weighted mean** | **80** | **83.87** | **91.91** |

关键：

- 施工区 +33.84、事故 +17.42、封路 +23.14；
- Jaywalking 95 vs 100、Hard Brake 98.86 vs 100 略低；
- 80 路由是 B2D 220 的子集，11 类；
- 论文没有在正文列出具体 route ID；当前无法从公开 snapshot 重建确切子集。

---

## 5. 延迟/部署

| 项 | 数值 |
|---|---:|
| GPU | **NVIDIA L40** |
| Inference latency | **2.51 s** |
| Control | 论文称 20 Hz closed-loop |

解释：

- 分层系统中，高层 VLM 2.51s、低层 VLA 20Hz 是合理设计（异步）；
- 但论文没有把 high/low latency 拆分写清楚；
- 不能把 2.51s 当低层控制周期；
- 3090 未测；L40 与 3090 不同，不能直接换算。

---

## 6. 对 S5/S7 的判断

**S5：强长尾参考。**

- Construction Zone **96.50 vs 62.66**，说明分层语言引导对施工区理解有显著收益；
- Traffic Accident/Blocked Intersection 也大幅提升；
- Bench2Drive-LongTail 11 类/80 路由可作为 S5 长尾评测设计参考；
- 但只是 B2D 子集，不是独立 S5 施工区 benchmark；无 code/route IDs。

**S7：分层异步架构参考，不是 drop-in。**

- “慢高层 VLM + 快低层 VLA”与 S7 async policy/安全层方向一致；
- 但 high-level 2.51s 对 1s age limit 太慢；只能异步/低频；
- 单前视，不是 fixed-rig 6V；
- 无 code/weights，不能 smoke/复现；
- 若权重发布，可评估低层 VLA 的 20Hz 控制和语言接口。

---

## 7. License/可用性

- 论文：arXiv.org perpetual non-exclusive；
- code/weights：**未发布**；
- 不能复现 90.71/73.64 或 long-tail 91.91；
- 当前只进 watchlist/长尾架构参考。

---

## 8. CPU-only 校验

```text
OK: SteerVLA / Bench2Drive-LongTail contract (CPU only).
  hierarchical InternVL2-1B VLM -> language -> VLA
  B2D 90.71/73.64; long-tail 91.91 vs 83.87 (+8.04)
  80 routes/11 categories; construction 96.50 vs 62.66
  2.51 s L40; 20 Hz claim; no code/weights; no CARLA/GPU
```

事实文件：`repos/ad_models/steervla/FACTS.json`。  
测试：`experiments/ad_models/test_steervla_contract.py`。

---

## 9. 证明了什么 / 没证明什么

### 证明

- arXiv 2602.08440v2、Stanford/UC Berkeley；
- hierarchical InternVL2-1B VLM→language→VLA；
- B2D 90.71/73.64 vs SimLingo 85.94/66.82；
- Bench2Drive-LongTail 11 类/80 路由，91.91 vs 83.87；
- Construction Zone 96.50 vs 62.66；Traffic Accident 86.33 vs 68.91；Blocked Intersection 100 vs 76.86；
- 2.51s L40、20Hz claim；
- 无 code/weights。

### 没证明

- 本地复现；
- high/low latency 拆分；
- 3090 latency/显存；
- fixed-rig 6V 适配；
- 80 路由的具体 ID/可重建性；
- code/weights license。

---

## 10. 参考

- <https://arxiv.org/abs/2602.08440>
- <https://steervla.github.io/>
- `repos/ad_models/steervla/{FACTS.json,SOURCE.md,ABSTRACT.md}`
- `experiments/ad_models/test_steervla_contract.py`
