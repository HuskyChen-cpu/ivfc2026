# When2Go：CDA Class B 意图共享的合作式端到端 CARLA 驾驶（route-time conflict map + 反对称 order gate；V2Xverse 70.0 / InterDrive 97.79与90.70 / MDrive 88.16 DS、95.0% 无碰撞；LiDAR-only、CARLA0.9.10.1/0.9.12、CC BY-NC-SA、paper-only；cooperative V2X watchlist）

更新：2026-12-16  
来源：arXiv **2611.13494v1**（2026-11-10，29 页/14 图/17 表；cs.RO；paper **CC BY-NC-SA 4.0** 非商业+相同方式共享；无 venue/录用声明）；作者 Haohua Que、Mingkai Liu、Tianle Zhu、Zhipeng Bao、Yiping Li、Handong Yao*（University of Georgia，* 通讯）；论文 PDF/abs 审计 + GitHub 检索（**无官方 repo/code/weights/project URL**；搜索0相关官方仓库）；无代码/权重/数据下载，无 CARLA/GPU 运行；结果均论文报告（**未实测**）。  
结论先行：现有合作式端到端多工作在 SAE J3216 CDA **Class A（共享状态/感知）**，只交换看到的东西不交换意图，导致各自决策“谁先走”，可能双双礼让死锁或双双通过相撞；When2Go 在 **Class B 或更高（共享意图）** 下让每辆连接车广播 LiDAR 检测+预测运动 instance tokens、自身 plan 和 intended trajectory；接收方把融合检测/预测/伙伴计划画进 **route-time conflict map**（沿 ego 未来路线的时间-弧长占用，4×T×S，S=60 列 Δs0.5m，4 通道=vehicles/pedestrians/cyclists/partner plans），planner 在 map 上给 **64 个候选速度剖面**（2s horizon@0.2s，从静止到全速）打分；两车 intended trajectory 冲突时，**order gate**（0.27M 参数反对称 precedence network，由 right-of-way 规则生成的 counterfactual pairs 单独训练）从双方广播的同一对消息解码出**无环先后顺序**，两车得到相同 order 并写入 conflict map；模型为单套 **18.0M 参数 LiDAR-only** 端到端网络（pillar encoder+BEV backbone+3 层 deformable attention transformer；输入3帧 LiDAR sweeps ±48m，64线20Hz 85m，+status vector: speed/nav command/target point/过去1s位置/前方10路线点；输出2s waypoints/speed profile 由 benchmark PID 跟踪，作者运行关闭 forced push）；广播接收最多融合3个 source、读最多3个伙伴 plan（70m内）；训练用 V2Xverse 特权专家模仿+时间重标注（2s horizon 内不可观测的专家停车改为 distance-keeping 剖面≤6.5m/s、4m+1s gap；横穿车辆/骑行者提前 commit/yield；红绿灯/停牌停车只看作 distance keeping）、概率0.5 virtual partners、risk labels box test；训练用 released V2Xverse Town01–04/Town06 记录 **31,755 samples**（Town05 held out；InterDrive/MDrive 也含训练城镇），约3h on one RTX PRO 6000，约0.1s/vehicle forward pass。评测：**V2Xverse**（CARLA0.9.10.1，Town05 85 public runs，1 controlled vehicle+1 roadside unit，背景车/人/自行车）、**InterDrive**（CARLA0.9.10.1，46 tests，2–8 controlled vehicles，路口/汇入/变道，无/有背景交通）、**MDrive**（CARLA0.9.12，225 scenarios，1–8 vehicles，3 buckets 含真实日志重放）；repetition r seed2000+r，报告未见过的 repetition 3–8 V2Xverse（510 runs）/3–5 InterDrive-traffic/MDrive。**结果（论文，未复现）**：**Table1** When2Go：V2Xverse **DS70.00/SR0.42**（16个复跑方法最佳59.1；与另一车碰撞6/100 runs vs cooperative复跑38–69；CoDriving已发表77.15来自67条非公开路线）；InterDrive无交通 **DS97.79/SR0.89**（CoLMIN published90.12/0.81、CoLMDriver published88.53/0.80）；InterDrive有交通 **DS90.70/SR0.75**（CoLMIN published78.93/0.67、CoLMDriver77.09/0.63）；MDrive **95.0%车辆无碰撞/DS88.16**（Defer to Plan复跑85.13、CoDriving published82.67、最安全基线TCP 87.7%无碰撞、CoLMDriver family69.1–74.1）；多数优势来自更少碰撞（InterDrive infraction仅损失1.2/0.8分），变道 bucket 98.25/96.84 vs67.20/67.45。**消融 Table2（ΔDS V2X/InterDrive无交通/有交通）**：无map tokens only −6.4/−4.6/−0.5；无partner plans −2.0/−6.0/−1.6；无forecasts −1.3/−3.3/−2.0；BEV occupancy替代map −5.9/−1.8/−1.3；无reliability −6.4/−2.2/+1.2；无risk envelope −1.0/−4.2/−1.4；直接用专家原计划 −6.4/−4.5/−2.5；只放开无法解释停车 +0.5/−2.2/−3.0；只distance keeping −3.9/−2.3/+0.3；无commit/yield early −4.2/−3.0/−4.5；risk label无box test −3.6/−10.9/−4.8；无virtual partners −0.7/−6.1/−1.4；order gate本身 +4.1 DS [+1.3,+7.7]、SR0.83→0.89；acyclic decoding比直接用pairwise +1.3。**不完美信道 Table6（InterDrive无交通）**：200ms延迟 DS94.63(−3.2)、400ms91.35(−6.4)、800ms90.22(−7.6)、组合200ms+30%丢包+0.3m/0.5° pose误差92.51(−5.3)；完全无消息分数跌10.7。**审计/边界**：**paper-only 无 repo/code/weights/project URL**（GitHub检索0官方仓库；baseline checkpoints外部未下载）；**论文 license CC BY-NC-SA 4.0（非商业+share-alike）**；**planner沿给定路线，自身不做变道**；**无红绿灯/停牌输入**；**仅 LiDAR**（无相机/radar）；labels/order gate 依赖特权模拟器状态/规则；order gate 只在两个固定 plan 间选择；**有交通时 24/138 runs 成对 stall**；全部 simulation；CARLA0.9.10.1/0.9.12 非0.9.16/B2D0.0.4；无 S7 fixed-rig6V+LiDAR/radar、无 S5 work-zone/LEAD 语义；未实测；**S7/S5 合作式 V2X 意图共享/冲突顺序/不完美信道 watchlist**（对 S7 多车/远程协调、stale-message 安全、冲突先后规则有概念参考；不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线）。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **Route-Time Conflict Maps for Cooperative End-to-End Autonomous Driving**（When2Go） |
| arXiv/状态 | **2611.13494v1**（2026-11-10；29 页/14 图/17 表；cs.RO）；paper **CC BY-NC-SA 4.0**；无 venue/录用声明 |
| 作者/单位 | Haohua Que、Mingkai Liu、Tianle Zhu、Zhipeng Bao、Yiping Li、Handong Yao*（University of Georgia） |
| 代码/权重 | **paper-only 无官方 repo/code/weights/project URL**（GitHub 检索0）；无自身权重发布；baseline checkpoints 外部未下载 |
| 运行依赖 | CARLA **0.9.10.1**（V2Xverse/InterDrive）、**0.9.12**（MDrive）；V2Xverse/InterDrive/MDrive 及大量复跑基线（WOR/LAV/TransFuser/InterFuser/TCP/VAD/UniAD/LMDrive/CoDriving/Defer to Plan/CoLMDriver/CoLMIN/Co-Fusion/V2X-ViT）；NVIDIA L4/L40S/A100 集群；~3h训练 on RTX PRO 6000 |

---

## 2. 方法/结果

- **18.0M LiDAR-only 网络** + Class B 广播（instance tokens+plan+intended trajectory）；route-time conflict map 4×T×S（S=60×0.5m）；64 speed profiles（2s@0.2s）；order gate 0.27M；同一消息→同一无环 order。
- **训练**：V2Xverse 专家模仿+时间重标注（2s内不可解释停车改 distance-keeping）；virtual partners p0.5；31,755 samples Town01–04/06；Town05 held out。
- **结果（论文，未复现）**：

| Benchmark | When2Go | 对照 |
|---|---|---|
| V2Xverse public | DS **70.00**, SR0.42 | 16复跑最佳59.1；碰撞他车6/100 vs38–69 |
| InterDrive 无交通 | DS **97.79**, SR **0.89** | CoLMIN published90.12/0.81 |
| InterDrive 有交通 | DS **90.70**, SR **0.75** | CoLMIN published78.93/0.67 |
| MDrive | **95.0%**无碰撞, DS **88.16** | Defer to Plan85.13；TCP87.7%无碰撞；CoDriving published82.67 |

- 消融：无 map tokens only −6.4/−4.6/−0.5；无 partner plans −2.0/−6.0/−1.6；无 risk envelope −1.0/−4.2/−1.4；无 box test −3.6/−10.9/−4.8；order gate +4.1 DS [+1.3,+7.7]。
- 信道：200/400/800ms延迟 DS94.63/91.35/90.22；组合200ms+30%丢包+pose误差92.51；无消息−10.7。

---

## 3. 审计/许可/边界

1. **paper-only**：无官方 repo/code/weights；无本地 CARLA/V2Xverse/InterDrive/MDrive 运行/下载。
2. **许可/依赖**：论文 **CC BY-NC-SA 4.0**（非商业+share-alike）；CARLA0.9.10.1/0.9.12、benchmarks/基线权重上游条款独立；未下载。
3. **局限**：沿路线不变道；无红绿灯/停牌输入；仅 LiDAR；labels/order gate 依赖特权模拟器；order gate 两固定 plan 选择；24/138 runs 交通 pair stall；全部 simulation；baseline 复跑/适配混杂（CoLMIN InterDrive为 published 非复跑）；无 S7 fixed-rig6V+LiDAR/radar、无 CARLA0.9.16/S5；未实测。

---

## 4. 对 S7/S5 的判断

**S7/S5：合作式 V2X 意图共享/冲突顺序/不完美信道 watchlist，不是 S7/S5 部署候选。**
- 可借鉴：① route-time conflict map 将融合检测/预测/伙伴意图落到 ego 路线时间占用；② 反对称 order gate 用双方相同消息达到一致无环顺序，避免死锁/同时通过；③ 200–800ms 延迟/丢包/pose 误差测试对 S7 远程推理 stale-action 安全与多车协调有参考；④ 2–8 车多智能体 CARLA 闭环评测与强强基线复跑谨慎态度。
- 不可直接用于 S7：多车 V2X 合作、LiDAR-only、CARLA0.9.10.1/0.9.12 非0.9.16/B2D0.0.4、不变道/无红绿灯/停牌；无 S7 fixed-rig6V+相机/radar、无 S5 work-zone；无代码/权重且 CC BY-NC-SA 限制；**不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线**。

---

## 5. CPU-only 校验

`experiments/ad_models/test_when2go_contract.py` 已运行通过（读 snapshot/论文事实，CPU only，无 GPU/CARLA/权重）：

```text
OK: When2Go paper/license/contract check (CPU only).
  arXiv 2611.13494v1 (2026-11-10, 29 pages/14 figures/17 tables, cs.RO; CC BY-NC-SA 4.0; no venue; University of Georgia)
  paper-only: no official repo/code/weights/project URL (GitHub search 0); baseline checkpoints external; no CARLA/GPU/weights run
  cooperative end-to-end LiDAR-only 18.0M model: Class B intent broadcast + route-time conflict map 4xTx60 + 64 speed profiles + antisymmetric order gate 0.27M
  trained on released V2Xverse Town01-04/06 31,755 samples (Town05 held out), ~3h RTX PRO 6000, ~0.1s/vehicle forward; CARLA0.9.10.1 (V2Xverse/InterDrive), 0.9.12 (MDrive)
  results: V2Xverse70.00/0.42, InterDrive97.79/0.89 and90.70/0.75, MDrive95.0% collision-free/DS88.16; ablations map/plans/risk/box-test/order gate; 200-800ms channels
  no lane changes/traffic lights/stop signs, LiDAR-only, pairs stall24/138, simulation-only; CC BY-NC-SA, no S7 fixed-rig6V/CARLA0.9.16/S5; cooperative V2X watchlist; 未实测
```

事实文件：`repos/ad_models/when2go/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md}`。

---

## 6. 证明了什么 / 没证明什么

### 证明

- arXiv 2611.13494v1、29页/14图/17表、cs.RO、CC BY-NC-SA 4.0、作者/单位；paper-only 无官方 repo/权重；
- Class B 意图共享+route-time conflict map+order gate 方法、训练/评测协议、Table1/2/6 与 limitations；
- CARLA0.9.10.1/0.9.12、LiDAR-only、不变道/无红绿灯、24/138 stall、无 S7 fixed-rig6V/S5、未实测边界。

### 没证明

- 代码/权重复现；V2Xverse/InterDrive/MDrive 完整复现；S7 fixed-rig 或 S5 work-zone 迁移；真实车/硬件验证；未实测。

---

## 7. 参考

- <https://arxiv.org/abs/2611.13494>
- `repos/ad_models/when2go/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md}`
- `experiments/ad_models/test_when2go_contract.py`
