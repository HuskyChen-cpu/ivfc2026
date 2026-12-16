# ConVeRT：验证离线 VLM 约束用于天气感知驾驶策略微调（UCF/LMU，CARLA 0.9.16 + CaRL + PPO-Lagrangian；paper-only 无代码；arXiv nonexclusive + ©2027 IEEE；S7/S5 约束 RL 安全/天气 watchlist）

更新：2026-12-16  
来源：arXiv **2612.04460v1**（2026-12-02；cs.RO 主类/cs.CV；10 页/6 表/3 图；paper **arXiv nonexclusive-distrib 1.0**；PDF 页脚 **©2027 IEEE personal-use notice**；abs 无 venue/acceptance）；作者 Hao Cheng¹、Zhouqiao Zhao²、Zijin Wang¹、Xishun Liao¹*（¹University of Central Florida, USA；²Loyola Marymount University, USA）；无 abs/PDF 代码或数据链接，GitHub 标题检索 **0 匹配**（2026-12-16），无公开代码/权重/数据；snapshot 仅 4 元数据文件；无 GPU/CARLA 本地运行（**未实测**）。  
结论先行：ConVeRT 是**用离线冻结 VLM 提出场景/天气相关约束 + 规则验证器筛选 + PPO-Lagrangian 微调预训练 CaRL 特权 RL planner** 的约束 RL 安全/天气方法（CARLA 0.9.16 闭环研究，非独立部署模型/CARLA benchmark 发布）。流程：离线冻结 **Qwen3.8-27B** VLM 从 nuScenes 帧+度量事实出发，从固定目录选 6 个速率约束（speed、TTC、headway、pedestrian clearance、acceleration、lateral acceleration）并设置阈值；3 个始终开启约束（collision、leaving drivable area、red light）→ 共 9 个 cost；**规则验证器**拒绝低于安全下限、漏必需约束、雨/夜比晴天宽松、或未通过简化 1 秒检查的提议；通过者按天气/场景特征索引为约束库（**6,858 训练 / 1,468 验证 nuScenes 帧**）；CARLA 每步检索最近条目并在线复核，转成 PPO-Lagrangian 的 cost，无匹配/失败则回退手写天气表。Actor 是预训练 **CaRL** 网络（自有输入 **10 通道特权 BEV + 8 measurements**，各组相同），非对称 critic（仅训练）用 CARLA 真值渲染的 oracle BEV + 19 维状态（含降水/路面湿度/雾/夜间 4 个天气特征）；PPO-Lagrangian 1 reward critic + 9 cost critics，乘子投影 `[0,Mi]`、η=0.05，caps 始终-on=10、速率=1（消融 1/6），H=1,200 simulator steps（60s）；每 run 10⁶ CaRL decisions（2×10⁶ simulator steps，单 V100 约 7.5h），actor lr1e-5、clip0.1、KL0.01，前 50k decisions 仅训 critics，前 100k 乘子为 0；每组 3 seeds（CaRL 单个 released checkpoint）。天气：**CARLA 0.9.16**，训练 Town01/Town02/Town03/Town10HD（每镇一个 simulator），60s 约 200m 路线；四天气类 clear/rain/night/rain+night；CARLA preset 不改变车辆动力学，作者额外加 **rain 轮胎摩擦系数 ×5/7**（湿/干 0.5/0.7）与 **night 50m 能见度 cutoff**（从 actor/critic BEV 移除更远车辆/行人）。评测：**Town05**（fine-tune 留出；每 seed 96 episodes = 4 scenarios×4 weather×6 repetitions，3 seeds）、**Town03**（训练镇新 seeds）、**32 条约 1.2km 长路线**（Town05，背景交通/过街行人）；但 CaRL 预训练已见 Towns 1–7/10，故 Town05 是 fine-tune 后迁移而非未见地图泛化。结果（论文，未实测）：**reward-only fine-tuning B0** Town05 success 0.69 vs CaRL 0.68，collisions 0.18 vs0.27/km，但 **红灯 episodes Town05 38%/Town03 23%/long 60%** vs CaRL ≤2%；约束组 cap1 红灯 ≤5%、碰撞更少但 success/progress 低（Table3）；**Table3 cap1/6**：Town05 B2 **0.67/DS0.73/coll0.23/red0.11/speed2.9**、M2 **0.62/0.74/0.14/0.01/2.7**；Town03 B2 0.60/0.67/0.17/0.11/3.6、M2 0.58/0.67/0.08/0.02/3.2；long B2 0.29/0.41/0.41/0.27/4.2、M2 0.23/0.48/0.22/0.07/3.4。Cap1/6 pooled M2 collisions **21 in 141km =0.15/km** vs B2 **44 in 150km =0.29/km**，M2 更慢（Town05 最多慢0.4m/s、long 0.4–1.3m/s），但 actor 加天气输入重训后优势消失（B2 **12/152km** vs M2 **18/137km**；无输入时44/150 vs21/141）。验证器 Table5 pass（训练/验证）：thinking off **82.6%/74.5%**（retrieval pool92.9/90.9），thinking on **88.7%/86.3%**（90.1/87.8）；拒绝 17%/11% 训练提议；M2 在线回退天气表 22–25% decisions、~7% 无近邻、~70% 无需回退。Table6 天气分项（cap1/6 B2/M2）：Clear T05 succ .74/.60、coll T05 .00/.00、coll long .73/.15；Rain .61/.56、.41/.10、.49/.31；Night .69/.72、.19/.00、.37/.15；Rain+night .64/.62、.36/.46、.21/.26。乘子饱和：cap1/6 所有 6 个速率乘子止于 ~0.14 到 cap；cap1 加速度乘子每约束 run 到 cap；速率预算未达（M2 cap1/6 每 episode 47–69 headway violation steps vs 允许 ~5；B2 ~120 speed violation steps vs ~5）；reward 0.8×限速与雨 cap 6.7 vs5.6m/s（30km/h 路）及15m gap 2.2s headway vs 3–4s 约束冲突。局限（论文自述）：只有 3 seeds、描述性无统计检验；缺同 7 特征手写场景规则/VLM 无图像对照，不能把 M2 vs B2 差异归因 VLM 判断；未验证库 cap1/6 只有天气输入；Town05 被 CaRL 预训练过；只试两个手设 caps 且速率预算未达/乘子饱和；planner 用 oracle BEV 和简化天气模型；验证器只看 1 秒内 3 个时刻且回退限制未验证；假设 nuScenes 提议可迁移到 CARLA 状态；无代码/权重/数据。**S7/S5 constrained-RL 安全/天气鲁棒性 watchlist（围绕 CaRL 教师）；非 fixed-rig 可部署资产，不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线。**

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **ConVeRT: Verifying Offline VLM Constraints for Weather-Aware Driving Policy Fine-Tuning** |
| arXiv/状态 | **2612.04460v1**（2026-12-02；cs.RO/cs.CV；10页/6表/3图；paper arXiv nonexclusive-distrib 1.0 + PDF 页脚 ©2027 IEEE personal-use；abs 无 venue/acceptance） |
| 作者/单位 | Hao Cheng、Zhouqiao Zhao、Zijin Wang、Xishun Liao*（University of Central Florida；Loyola Marymount University） |
| 代码/数据 | **paper-only**：abs/PDF 无代码/数据 URL；GitHub 标题检索 0（2026-12-16）；无代码/权重/数据；外部 CaRL checkpoint/CARLA 0.9.16/nuScenes/Qwen3.8-27B 独立条款 |
| 依赖/运行 | CARLA 0.9.16、预训练 CaRL、离线 Qwen3.8-27B、PPO-Lagrangian；单 V100 每 10⁶ CaRL decisions 约 7.5h；无本地 GPU/CARLA |

---

## 2. 方法/结果（论文，未实测）

- **方法/协议**：见上（离线 VLM 约束目录/规则验证器/约束库、PPO-Lagrangian+CaRL actor/oracle BEV critics、CARLA 0.9.16 towns/weather friction&visibility、Town05 held-out from fine-tune/Town03/32 long routes、3 seeds、caps 10/1/1/6）。
- **结果表**：

| 结果（论文，未实测） | 数值/内容 | 说明 |
|---|---|---|
| B0 reward-only 红灯/碰撞 | Town05 succ 0.69 vs CaRL 0.68，coll0.18 vs0.27/km；红灯 Town05 **38%**/Town03 23%/long **60%** vs CaRL ≤2% | 约束组 cap1 红灯≤5%、碰撞更少但 success/progress 低 |
| Table3 cap1/6 B2/M2 Town05/Town03/long | Town05 B2 **0.67/0.73/0.23/0.11/2.9**、M2 **0.62/0.74/0.14/0.01/2.7**；Town03 B2 0.60/0.67/0.17/0.11/3.6、M2 0.58/0.67/0.08/0.02/3.2；long B2 0.29/0.41/0.41/0.27/4.2、M2 0.23/0.48/0.22/0.07/3.4 | Succ/DS/Coll per km/Red share/Speed m/s，3 seeds均值；cap1 B2 succ0.42/M2 0.32（Town05），B2 coll0.03/M2 0.00 |
| Pooled cap1/6 碰撞与天气输入消融 | M2 **21/141km=0.15/km** vs B2 **44/150km=0.29/km**；加 actor 天气输入后 B2 **12/152km** vs M2 **18/137km** | M2 更慢；优势消失，作者不归因 VLM 判断；long routes B1/B2 DS0.52–0.56 > M1/M2 0.46、coll0.04–0.09 vs0.20–0.22/km |
| Table5 验证器/库 | thinking off pass train/val **82.6%/74.5%**（retrieval92.9/90.9）；thinking on **88.7%/86.3%**（90.1/87.8） | 拒绝训练提议17%/11%；M2 在线回退天气表22–25% decisions、~7%无近邻 |
| Table6 天气（cap1/6 B2/M2） | Clear T05 succ .74/.60、coll T05 .00/.00、coll long .73/.15；Rain .61/.56、.41/.10、.49/.31；Night .69/.72、.19/.00、.37/.15；Rain+night .64/.62、.36/.46、.21/.26 | M2 Rain+night 碰撞略高 |
| 乘子饱和/局限 | cap1/6 速率乘子~0.14到cap；M2 cap1/6 47–69 headway violation steps/episode vs允许~5；B2~120 speed steps vs~5 | 3 seeds描述性无统计；缺同特征规则/VLM无图对照；Town05 CaRL预训练；两 caps；oracle BEV/简化天气；无代码/权重/数据 |

---

## 3. 代码级审计/许可/边界

1. **可用性**：abs/PDF 无代码/数据 URL；GitHub 标题检索 **0 匹配**（2026-12-16）；无公开代码/权重/数据；snapshot 仅 4 元数据文件；`test_convert_weather_contract.py` 静态检查通过；无 GPU/CARLA。
2. **许可**：paper **arXiv nonexclusive-distrib 1.0**；PDF 页脚 **©2027 IEEE personal use permitted**，其他复用需 IEEE 许可；CaRL/CARLA0.9.16/nuScenes/Qwen3.8-27B/Leaderboard 2.0 条款独立。
3. **边界**：CaRL 特权 10ch BEV+8 measurements，CARLA0.9.16 训练/评测；非 S7 fixed-rig6V 传感器/6×2/控制器/B2D；无 S5 work-zone/LEAD 语义；offline VLM/verifier/library 未发布；3 seeds 描述性、Town05 被 CaRL 预训练、预算未达/乘子饱和、oracle BEV/简化天气、VLM 判断未隔离。

---

## 4. 对 S7/S5 的判断

**S7/S5：constrained-RL 安全/天气鲁棒性 watchlist（围绕 CaRL 教师），不是部署候选/教师资产。**
- 可借鉴：① 离线 VLM 约束提议+规则验证器（安全下限/必需激活/天气单调性/1s 检查）架构；② PPO-Lagrangian cost budgets/caps 与乘子饱和诊断；③ reward-only fine-tuning 导致红灯率飙升（38–60%）与红灯 cost 的副作用；④ 天气摩擦 ×5/7、夜间 50m 能见度简化与消融；⑤ 透明报告 3 seeds/缺对照/预算未达。
- 不可直接用于 S7/S5：无代码/权重/数据；特权 CaRL BEV 非 fixed-rig6V/6×2；CARLA0.9.16 研究非 B2D/S7 评测；无 S5 施工区/LEAD；约束库不能直接作为 S5 教师；**不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线**。

---

## 5. CPU-only 校验

`experiments/ad_models/test_convert_weather_contract.py` 已运行通过（读 snapshot/论文/元数据事实，CPU only，无 GPU/CARLA/数据集/权重）：

```text
OK: ConVeRT paper-only metadata/license contract check (CPU only).
  arXiv 2612.04460v1 (2026-12-02, cs.RO/cs.CV, 10 pages/6 tables/3 figures; arXiv nonexclusive-distrib 1.0 + PDF footer ©2027 IEEE personal-use notice; UCF/LMU; no venue)
  paper-only: no code/data URL on abs/PDF; GitHub title search 0 (2026-12-16); snapshot 4 files; no code/weights/data; no GPU/CARLA
  method: offline frozen Qwen3.8-27B VLM proposes scene/weather constraints from nuScenes frames (catalog six rate constraints + collision/road-departure/red-light always-on), rule-based verifier (floors/required activation/weather monotonicity/1s check), library 6,858 train/1,468 val; PPO-Lagrangian fine-tune pretrained CaRL actor (10ch privileged BEV+8 measurements) CARLA0.9.16; train Town01/02/03/10HD, eval Town05 held-out-finetuning (but CaRL pretrained Town05)/Town03/32 long routes; rain friction×5/7 night50m cutoff; 3 seeds
  results (paper): B0 reward-only Town05 red-light38%/Town03 23%/long60% vs CaRL≤2%; cap1 constrained groups≤5% red lights fewer collisions but low success; cap1/6 Town05 B2/M2 succ0.67/0.62 DS0.73/0.74 coll0.23/0.14 red0.11/0.01 speed2.9/2.7; pooled M2 21/141km=0.15/km vs B2 44/150km=0.29/km but disappears with actor weather input (B2 12/152km vs M2 18/137km); verifier pass82.6/74.5% off vs88.7/86.3% thinking; multipliers saturate rate budgets unmet; 3 seeds descriptive/missing controls/Town05 CaRL pretrained/oracle BEV
  caveats constrained-RL safety/weather recipe around privileged CaRL CARLA0.9.16, not fixed-rig6V/6×2/B2D/S5 work-zone/LEAD; no code/weights/data; safety/weather watchlist; not S7/S5; 未实测
```

事实文件：`repos/ad_models/convert_weather/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md}`。

---

## 6. 证明了什么 / 没证明什么

### 证明

- arXiv 2612.04460v1、cs.RO/cs.CV、10页/6表/3图、arXiv nonexclusive + PDF ©2027 IEEE、作者/单位、无venue；
- 无代码/数据链接、GitHub 检索0；无代码/权重/数据；
- 方法/结果/验证器/乘子饱和/局限与无 CARLA0.9.16+S7/S5 迁移边界。

### 没证明

- 代码/权重/数据可复现、CARLA0.9.16 训练复现、Qwen 约束生成/验证库复现、V100 时间/进度复现、S7/S5 迁移；未实测。

---

## 7. 参考

- <https://arxiv.org/abs/2612.04460>
- <https://arxiv.org/pdf/2612.04460v1>
- `repos/ad_models/convert_weather/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md}`
- `experiments/ad_models/test_convert_weather_contract.py`
