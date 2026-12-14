# BLUE：单前视 + 0.11M 语言门控，B2D 90.58/76.18，但代码/权重未发布

更新：2026-12-12  
来源：论文 **BLUE: Toward Better Language Use in Efficient Vision-Language-Action Models for Autonomous Driving**（arXiv **2606.08684**，EMNLP 2026，Bosch Research）、项目页 <https://blue-website.github.io/>、Bench2Drive leaderboard 表。只读；未下载权重、未跑 CARLA/GPU。  
结论先行：BLUE 是 **单前视、SimLingo 系 VLA + 0.11M 轻量语言门控**，Bench2Drive 报告 **DS 90.58 / SR 76.18**（leaderboard 表；项目页写 76.2% SR），高于 SafeDriveVLA（87.29/68.18）和 SparseDriveV2（89.15/70.00）。它只在前视语言真正有用的帧激活语言生成，其余帧直接出 waypoint，报告 **2.54× 推理加速**。但截至 2026-12-12 **代码/权重尚未发布**（项目页写“will be fully released”），因此只能进 watchlist，不能替代 SafeDriveVLA 做 smoke。

---

## 1. 基本信息

- 标题：BLUE: Toward Better Language Use in Efficient Vision-Language-Action Models for Autonomous Driving。
- arXiv：**2606.08684**（2026-06）；EMNLP 2026。
- 机构：Bosch Research。
- 项目页：<https://blue-website.github.io/>。
- 代码/权重：**未发布**；项目页 Code/Checkpoint/Data/Logs 均为“will be fully released”。
- 本地快照：无（只有论文/项目页信息）。

---

## 2. 方法

- Backbone：**SimLingo**（InternVL2-1B，单前视 1024×512 FOV110，20 route + 10 speed wps）。
- 核心观察：
  - 语言只在**少部分路线/帧**上有用；
  - 每帧都生成语言很浪费；
  - 预训练 VLA hidden state 已编码“这一帧是否需要语言”。
- BLUE：
  - 冻结 VLA backbone；
  - 训练一个 **0.11M 参数的 MLP gate**；
  - gate 读取 hidden state，决定当前帧：
    - 激活语言生成（language branch），或
    - 直接输出 waypoint（no-language branch）；
  - 不修改 backbone，不需要额外人工标注。
- 训练标签来自常规驾驶评估（routine driving evaluation）。

---

## 3. 结果

| 指标 | 值 |
|---|---:|
| Bench2Drive DS | **90.58**（leaderboard 表） |
| Bench2Drive SR | **76.18%**（leaderboard 表）/ 76.2%（项目页） |
| Longest6 v2 DS | 36 |
| 推理加速 | **2.54×** |
| 相对 SimLingo backbone SR 提升 | +8.9% |
| 可训练参数 | **0.11M** |

对比：

| 方法 | DS | SR (%) |
|---|---:|---:|
| BLUE | **90.58** | **76.18** |
| SparseDriveV2 | 89.15 | 70.00 |
| SafeDriveVLA | 87.29 | 68.18 |
| SimLingo | 85.07 | 67.27 |

注意：这些是论文/leaderboard 报告值，**未在本机复现**；B2D route set（旧 220 vs 0.0.4 220）未确认，不能与 0.0.4 表直接横比。

---

## 4. 对 S7 的影响

### 如果代码/权重发布

- 单前视，**不受 6V 接口缺口影响**；
- B2D SR 76.18，高于 SafeDriveVLA/SparseDriveV2；
- 0.11M gate + frozen backbone，推理成本接近 SimLingo，2.54× 加速；
- 可能成为 S7 第一候选。

### 当前状态

- 没有官方代码/权重；
- 无法核对 CARLA agent、sensor contract、target point、PID；
- 没有 license（代码/权重）；
- 不能进提交镜像，不能替代 SafeDriveVLA 做 smoke。

排序暂不变：

1. SafeDriveVLA（可跑、Apache-2.0、单前视）
2. SparseDriveV2（6V 条件候选）
3. Orion-Lite（轻量备选）
4. MindDrive 3B / ORION 7B（6V 对照）
5. **BLUE / LinkVLA（watchlist；等代码/权重）**

---

## 5. 与 SimLingo/SafeDriveVLA 的关系

| 项 | BLUE | SafeDriveVLA | SimLingo |
|---|---|---|---|
| 输入 | 单前视（SimLingo 系） | 单前视 | 单前视 |
| Backbone | SimLingo / InternVL2-1B | InternVL3-1B + V-JEPA2 | InternVL2-1B |
| 语言 | 按帧 gate 决定是否生成 | 每帧生成 mode/action | 每帧生成语言/route |
| 输出 | 20 route + 10 speed wps | 20 path + 10 action tokens | 20 route + 10 speed wps |
| 加速 | 2.54× | 未实测 | 34ms |
| 代码/权重 | **未发布** | 已公开 | 已公开 |

BLUE 的 FOV 很可能仍是 SimLingo 的 **110°**，fixed-rig 64.56° 的 FOV 分布差仍然存在；不能因为“单前视”就忽略。

---

## 6. 参考

- 论文：<https://arxiv.org/abs/2606.08684>
- 项目页：<https://blue-website.github.io/>
- Bench2Drive leaderboard 表（外部汇总）
- `SAFEDRIVEVLA_NOTE.md`、`SPARSEDRIVEV2_NOTE.md`、`LINKVLA_NOTE.md`
- `S7_FOV_MISMATCH.md`
