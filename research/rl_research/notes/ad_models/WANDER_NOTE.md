# Wander：AAAI 2027 train-distill-adapt，世界模型专家蒸馏 + On-Policy Distillation，5 个 CarDreamer 任务成功率 76.8%→90.4%；无公开代码/权重/License

更新：2026-12-15  
来源：arXiv **2612.11204v1**（2026-12-07，9 页，8 图 3 表；**accepted AAAI 2027**）、论文 PDF、GitHub `ZyhNoPanic/Wander` README/repo metadata snapshot（commit `86495e2f`）。只读/CPU；无代码/权重、未跑 CARLA/GPU。  
结论先行：Wander 针对离线 IL 的闭环复合误差问题，把**探索**和**部署**分开：① 用 **world-model RL（Dreamer-style RSSM）** 为 5 个交互场景训练**场景专属世界模型专家**（特权语义 BEV 历史 + ego state，离散油门/转向动作；road-to-agent 分解使静态道路上下文单向条件动态 agent 行为）；② 将各专家**完整软动作分布**蒸馏进一个无循环 world-model state 的 **Transformer-MoE 学生**（causal BEV 历史 + ego-motion → 动作），离线学生 5 任务平均 **76.8%**（Hard BC 71.3%、DenseFFN 72.3%、专家 97.9%）；③ 用 **On-Policy Distillation (OPD)** 在**学生自己诱导的闭环轨迹**上让对应场景专家按学生执行动作推进 RSSM state、重新标注完整软动作分布，9 轮 OPD（约 0.88M simulator steps，约为专家训练 15%）把平均成功率提到 **90.4%**（continued offline 68.5%、Fresh 60.1%、DART 64.0%）。但仓库只有 README/图/PDF，**没有代码、权重，也没有 LICENSE**（README “Code: coming soon”）；实验仅 5 个 CarDreamer CARLA 交互任务，输入是**特权 BEV、离散动作**，非传感器感知/连续控制，不是 B2D 220/fixed-rig S7 6V；只做闭环训练/专家再查询方法 watchlist。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **Learn to Drive, Then Drive to Learn: Re-Querying World-Model Experts for One Closed-Loop Policy** |
| arXiv / 会议 | **2612.11204v1**（2026-12-07，cs.RO/cs.LG；9 页/8 图/3 表）；**accepted AAAI 2027**；paper arXiv nonexclusive-distrib 1.0 |
| 作者/单位 | Yuhang Zhang, Shiyu Fang, Chengkai Xu, Yiming Cui, Jiaqi Liu, Peng Hang, Jian Sun；同济大学交通运输工程学院、UNC Chapel Hill 计算机系 |
| 代码/权重 | repo `ZyhNoPanic/Wander` commit `86495e2f51bc37d723dca98e42ae0c05ea213e06`（2026-12-07T07:26:41Z Initial Commit），3,768 KB/0 stars；**无 LICENSE（GitHub API license null）**；tree 仅 `README.md`、5 个 PNG、`paper/Wander.pdf`；**无代码、无权重**；README 写 “Code: coming soon” / “Trust me, very SOOOOON.” |

---

## 2. 方法：train-distill-adapt

- **Stage 1 — 场景 world-model 专家**：
  - benchmark 为 **CarDreamer（CARLA）** 5 个交互任务：**Left Turn、Right Turn、Lane Merge、Roundabout、Overtake**；
  - 观测为**特权语义 BEV 历史 + ego-state 向量**；动作为**离散加速度/转向指令**；不是 raw camera/LiDAR 感知，也不是连续控制；
  - 每个任务一个 Dreamer-style RSSM 专家；**road-to-agent 分解**：road/agent 两套 encoder，分支级重建/KL，agent 分支以因果方式条件于 road context（与双向交换对比，road→agent 单向更优）；imagined actor-critic；专家平均成功率 **97.9±0.5%**。
- **Stage 2 — 多专家软蒸馏到统一 Transformer-MoE 学生**：
  - 输入 causal privileged BEV 历史 + ego-motion；输出动作分布；推理时无循环 world-model state、无 task label（训练期 task IDs 仅作辅助标签），可取 argmax；
  - 蒸馏逐帧 **forward KL 软动作分布** + 离散动作组 KL（decel/keep/accel 组，安全性加权）+ MoE load-balancing + route/InfoNCE 辅助；学生 5 任务 mean **76.8±1.0%**，Hard BC 71.3%、DenseFFN 72.3%，专家 97.9%；组件消融 Full 76.8 vs -Route 75.1 / -MoE 73.9 / -InfoNCE 72.3 / -Split 71.5 / -Road-routing 70.6。
- **Stage 3 — On-Policy Distillation (OPD)**：
  - 学生执行动作采集**学生诱导闭环轨迹**；对应场景专家用**学生实际执行的上一动作**推进 RSSM state（`RSSMObsStep(s_{t-1}, a_{t-1}^student, o_t)`），然后对同一观测输出**完整软动作分布**作为标签（不新增教师控制步）；对学生轨迹用 clipped forward KL + group loss；OPD 期间冻结 road branch / agent encoder / MoE gate；
  - **9 轮 OPD**，约 **0.88M simulator steps**（约为专家训练总步数 15%）；5 任务 mean **90.4±1.0%**：Right 95.3、Overtake 98.7、Lane Merge 86.3、Roundabout 87.7、Left Turn 84.0；
  - 对照：offline 76.8±1.0%、continued offline 68.5±4.0%、Fresh expert 60.1±2.0%、DART 64.0±0.8%；Hard BC 单轮 on-policy 反而 -20.1 点，soft pipeline +4.6 点；专家接管测试中专家救回 **97/102** 触发失败 episode；roundabout 最敏感（continue 26.3% vs OPD 87.7%）。

---

## 3. 结果

| 项 | 成功率为 5 任务平均（3 seeds × 100 episodes/task） |
|---|---:|
| 场景专家 | **97.9±0.5%** |
| Offline soft-distilled student | **76.8±1.0%** |
| Hard BC（one-hot） | 71.3±1.3% |
| DenseFFN（去 MoE） | 72.3±0.8% |
| Continued offline（matched updates） | 68.5±4.0% |
| Fresh expert（新采专家 rollout） | 60.1±2.0% |
| DART（噪声 expert rollout） | 64.0±0.8% |
| **OPD（9 轮）** | **90.4±1.0%** |

- per-task OPD：Right Turn 95.3±1.2、Overtake 98.7±1.5、Lane Merge 86.3±3.1、Roundabout 87.7±3.5、Left Turn 84.0±2.0；
- per-task offline：Right 91.0、Overtake 85.0、Lane Merge 56.3、Roundabout 81.7、Left Turn 70.0；
- 学生组件消融（per-frame supervision 下）：Full 76.8、−Road routing 70.6、−Split 71.5、−InfoNCE 72.3、−MoE 73.9、−Route 75.1；
- 论文局限（明示）：仅**特权 BEV 输入、离散动作、5 个较独立任务**；传感器感知、连续控制、更长时域/混合机动的 route-level 评测仍未解决；蒸馏把学生上限锁在教师水平；未来工作结合 teacher relabeling 与闭环 reward。

---

## 4. 对 S7/S5 的判断

**S7：方法 watchlist（闭环专家再查询/OPD），不是可部署候选。**

- **无代码、无权重、无 LICENSE**；仓库仅 README/图/PDF（code coming soon）；复现/授权都不成立；
- 输入是**特权语义 BEV**，动作是**离散加速度/转向**；不是 raw camera/LiDAR 感知，也不是 S7 fixed-rig 6V + 连续控制接口；
- 只在 **5 个 CarDreamer CARLA 交互任务**评测，不是 B2D 220、Longest6 或 S5 work-zone；无 route-level 混合场景；
- 需要每个场景独立 world-model 专家保留作 relabeler；OPD 需要在线 simulator 交互（虽然仅约专家训练 15% steps）；蒸馏上限受教师限制；
- 可借鉴思路：**场景专家软分布蒸馏 → 统一 MoE 学生（无循环 latent state）→ 学生诱导 states 上用场景专家 full soft distribution 做 OPD**，可用于 S7/S5 的专家数据再标注/闭环后优化（但需改为传感器输入/连续控制并自备代码/仿真）；
- 不替代 AlignDrive/SparseDriveV2/HiP-AD。

**S5：方法参考。**

- 场景专家 + 学生 + 学生轨迹再查询的闭环后优化框架可借鉴到 S5 教师数据/偏好优化；
- 无 work-zone/S5 评测、无本地 CARLA；不改变 S5 LEAD/PDM-Lite 路线。

---

## 5. CPU-only 校验

`test_wander_contract.py` 已运行通过（读 paper/repo metadata snapshot，CPU only）：

```text
OK: Wander paper/license/contract check (CPU only).
  arXiv 2612.11204v1 (AAAI 2027 accepted, paper arXiv nonexclusive); repo 86495e2f has no code/weights/LICENSE
  5 privileged-BEV CarDreamer CARLA tasks (Left/Right/Lane Merge/Roundabout/Overtake), discrete actions
  experts 97.9% -> offline student 76.8% -> OPD 90.4% (9 rounds, 0.88M steps); continue offline 68.5%
  not sensor-based/continuous/S7 fixed-rig 6V; no CARLA/B2D code; method watchlist
```

事实文件：`repos/ad_models/wander/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md,repo_README.md}`。

---

## 6. 证明了什么 / 没证明什么

### 证明

- arXiv 2612.11204v1、AAAI 2027 accepted、9页/8图/3表、作者单位、paper arXiv nonexclusive；
- repo commit `86495e2f`、无 LICENSE、仅 README/assets/PDF、无代码/权重（code coming soon）；
- 方法/5 任务/特权 BEV/离散动作/三阶段训练/OPD 细节与全部表格数字、局限性；
- 无本地代码/权重/CARLA/GPU。

### 没证明

- 代码/权重是否发布及复现；
- 真实 CARLA/CarDreamer 运行、专家/学生延迟/显存；
- 连续控制/传感器感知/route-level/B2D/S7 6V 适配；
- S5 work-zone。

---

## 7. 参考

- <https://arxiv.org/abs/2612.11204>
- <https://github.com/ZyhNoPanic/Wander>（commit `86495e2f`，仅 README/assets/PDF）
- `repos/ad_models/wander/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md,repo_README.md}`
- `experiments/ad_models/test_wander_contract.py`
