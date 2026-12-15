# Loop2Scenic：多模态查询→Scenic→CARLA 闭式视觉反馈的安全关键场景生成（250 queries，5 轮 CSR 100%/FA 80.2%，SafeBench OS 0.725，CARLA0.9.15 闭式压测 SimLingo/ORION/OpenDriveVLA）；无代码/权重、Qwen3.8 API 依赖、非 fixed-rig 6V/S5

更新：2026-12-15  
来源：arXiv **2612.02878v1**（2026-12-01，35 页/16 图/29 表含附录；cs.CV 主类，交叉 cs.AI/cs.RO；paper **arXiv nonexclusive-distrib 1.0**；无 venue/录用声明）、论文 PDF/abs、项目页 `https://tum-avs.github.io/Loop2Scenic/` HTTP 200 审计。项目页无 GitHub/HF 链接；论文 Appendix A.1 明言 “We plan to release the implementation in the future”；**无公开代码/权重/prompts**（22 prompt files/4,021 行未发布）；无本地 CARLA/Scenic/VLM 运行，结果均为论文报告（**未实测**）。  
结论先行：Loop2Scenic 是面向 **CARLA + Scenic 安全关键驾驶场景生成与闭式测试** 的 self-refining agentic 框架：输入 **文本/图像/视频多模态查询** → Qwen3.8-Max VLM Interpreter 抽取分层 DSL（ego E、其他 actors O、临时改动 TM、路侧物体 R、空间关系 SR、限制 C、环境、simulator header）→ 多模态 RAG（200 个 seed Scenic 程序 + 922 个 code snippets；Qwen3-VL-Embedding-2B 2048-d + all-MiniLM-L6-v2 384-d）→ Gradio/8-node LangGraph component generator/error resolver 写/修 Scenic 程序 → **CARLA 执行**记录 BEV/labeled top-down/FPV → Qwen3.8-Max **VLM critic** 按 query-derived criteria 打分；≥90 接受，否则定向修复/重生成/回退 seed，最多 **5 轮**（修复阈值 60）；生成用 **Scenic 3.1.0 + CARLA 0.9.16**，baseline/SafeBench/驾驶测试用 **CARLA 0.9.15**；工作站 RTX 5090 32GB + RTX 6000 Ada 48GB。基准：**250 条安全关键 query、5 种输入模态、14 个公开来源**、人工 criteria；5 轮 **GSR 100%/CSR 100%/FA 80.2%**（对比 Chat2Scenic 65.2/54.5、ScenicNL 29.6/23.1、NL2Scenic 26.4/23.9；无检索无 loop 60.8/50.5；0/1/3/5 轮 FA 70.5/75.7/79.0/80.2）；代价 **1085 s/279,516 tokens per query**（5 轮；Chat2Scenic 1274 s/74,893 tokens）。SafeBench 安全关键性：5 轮 mean OS **0.725**（3 轮 0.737；baselines 0.754–0.830 on their available scenarios），matched queries 上 policy-averaged OS **比四个 baseline 低 2.7–14.1%**（SAC 4.1–17.4%、PPO 3.9–19.9%、TD3 0.3–6.9%），250 场景 vs baselines 73/64/162。闭式 ADS 测试：250 个 SAC-tuned 场景，CARLA 0.9.15、10 FPS、episode ≤30s、steering cap 0.3、brake cap 0.375；non-reactive 脚本交通 vs reactive 交通（脚本车辆加 IDM 纵向刹车；行人/6 辆直接速度车辆保持脚本）；每 policy/traffic mode 500 scene episodes（6 policies×2 modes=6,000 outcomes）：5 轮 DS/SR：non-reactive **SimLingo 39.6/23.6、ORION 48.2/19.6、OpenDriveVLA 28.8/7.6**，SAC†37.4/14.4、PPO†47.3/17.8、TD3†43.3/13.8；reactive **SimLingo 39.9/24.6、ORION 49.2/20.8、OpenDriveVLA 28.2/7.2**，SAC†40.4/17.0、PPO†49.1/20.0、TD3†45.6/16.6；3→5 轮所有驾驶栈 DS 降 1.9–5.1 点/SR 降 0.2–6.0pp；reactive 一般使 5 个系统 DS +0.3–3.0/SR +1.0–2.8pp（OpenDriveVLA 例外 SR 更低）；VLA 接口：SimLingo 1 前视 1024×512 FOV110° 5Hz own PID，ORION 6 相机 1600×900 FOV70°/rear110° 5Hz half precision Bench2Drive PID，OpenDriveVLA same 6 cameras 2Hz 6 text waypoints。**审计/边界**：**无代码/权重/prompts**（未来发布）；依赖 Qwen3.8-Max API 或本地 Qwen3.8-27B/Gemma-4-31B-it/Nemotron-3-Nano-Omni vLLM；generator/critic/judge 共用 Qwen3.8-Max（自评偏差风险）；5 轮 ~18min/query、高 token 成本；benchmark 250 queries/14 sources，未见来源泛化未证；Scenic 2/3 与 CARLA0.9.16/0.9.15 baseline/测试环境分裂；闭式 VLA 测试用 released checkpoints 在 CARLA 0.9.15 5Hz/2Hz 规划、非 S7 fixed-rig 6V 1600×900 10Hz+LiDAR/radar；无 S5 work-zone/LEAD 语义/教师（例子中 construction barrier 修补仅为通用 Scenic 场景内容）；**CARLA 场景生成/闭式评测 watchlist**（可用于压测 S7 VLA 候选 SimLingo/ORION/OpenDriveVLA，展示其安全关键场景下低 DS/SR；但不改 S7 6V 顺序/SafeDriveVLA fallback，不进 S5 教师路线）。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **Loop2Scenic: A Self-Refining Agentic Framework with Closed-Loop Visual Feedback for Multimodal Safety-Critical Driving Scenario Generation** |
| arXiv/状态 | **2612.02878v1**（2026-12-01；35 页/16 图/29 表含附录；cs.CV 主类，cs.AI/cs.RO）；paper **arXiv nonexclusive-distrib 1.0**；无 venue/录用声明 |
| 作者/单位 | Yuan Gao*, Chen Li*, Lim Yung Loon, Finn Rasmus Schäfer, Felix Jahncke, Mattia Piccinini（TUM AVS）、Qunying Song（UCL）、Sebastian Schmidt（TUM Data Analytics and ML）、Johannes Betz（TUM AVS）；* equal contribution；德国慕尼黑工业大学 Autonomous Vehicle Systems / 英国伦敦大学学院 / TUM Data Analytics and ML |
| 项目/代码/权重 | 项目页 `https://tum-avs.github.io/Loop2Scenic/` HTTP 200，无 GitHub/HF 链接；Appendix A.1 称 implementation “planned future release”；无 repo/commit/LICENSE/checkpoint/prompts；无本地运行 |
| 许可 | 论文 arXiv nonexclusive-distrib 1.0；无代码/权重许可可审计；依赖 Qwen3.8-Max/Flash、DeepSeek-V4.1-Flash API、本地 Qwen3.8-27B/Gemma-4-31B-it/Nemotron-3-Nano-Omni vLLM、Qwen3-VL-Embedding-2B、all-MiniLM-L6-v2、Scenic 3.1.0、CARLA 0.9.16/0.9.15、VLA checkpoints；条款独立；未下载 |

---

## 2. 方法/实验/结果

- **框架流程**：多模态 query（text/image/video）→ Qwen3.8-Max Interpreter（thinking 开）输出分层 DSL（E/O/TM/R/SR/C/env/header）→ RAG 检索 top-1 seed（200 programs）+ up to 3 code snippets（922 snippets；Qwen3-VL-Embedding-2B 2048-d 场景 + all-MiniLM-L6-v2 384-d 代码；awaiting Qwen3-VL-Reranker）→ 8-node LangGraph（Gradio UI）+ Component Generator/Error Resolver（thinking 关）组装/修复 Scenic 3.1.0 程序 → CARLA 0.9.16 执行录制 BEV/labeled top-down/FPV → Qwen3.8-Max VLM critic（thinking 开）按 query-specific criteria 评分（accept ≥90，else repair/regenerate/fallback seed，tmax=5，repair floor 60）。
- **Benchmark/模型**：250 条安全关键 query、5 种输入模态、14 个公开来源、人工 criteria；类别含 lane change/cut-in 85、braking/obstacle 59、junction turning 等；200-seed corpus + 922 snippets；22 prompt files/4,021 行；默认 Qwen3.8-Max，备选 Qwen3.8-Flash/DeepSeek-V4.1-Flash API、本地 Qwen3.8-27B(NVFP4 23.3GiB)/Gemma-4-31B-it(W4A16 27.9GiB)/Nemotron-3-Nano-Omni(24.3GiB)；生成用 Scenic 3.1.0 + CARLA 0.9.16；baseline/SafeBench/driving tests CARLA 0.9.15；ChatScene 用 Scenic 2，其他 baseline Scenic 3。
- **生成结果（Table 2，Qwen3.8-Max，250 queries）**：5 轮 Loop2Scenic **GSR 100/CSR 100/FA 80.2%**（RT 1085s，tokens 279,516，SQ 80.2）；Chat2Scenic 100/65.2/54.5（1274s/74,893）；ScenicNL 100/29.6/23.1（851s/33,936）；NL2Scenic 97.2/26.4/23.9（899s/30,575）；无检索无 loop 100/60.8/50.5（260s/97,917）；0 轮 100/100/70.5（533s/73,119）；1 轮 100/100/75.7（619s/121,799）；3 轮 100/100/79.0（862s/204,417）；5 轮 100/100/80.2。
- **SafeBench 关键性（Table 3）**：5 轮 mean OS 0.725（3 轮 0.737）；baseline 在各自可用场景 N=73/64/162 上 OS 0.754–0.830；matched queries 上 5 轮 Loop2Scenic 在 SAC/PPO/TD3 下均 OS 更低，policy-averaged 低 2.7–14.1%（相对降幅 SAC 4.1–17.4%、PPO 3.9–19.9%、TD3 0.3–6.9%）；Loop2Scenic 250 场景全可用。
- **闭式 VLA/RL 测试（Table 4 / A23）**：250 SAC-tuned 场景；CARLA 0.9.15、10 FPS、≤30s、steering cap 0.3、brake 0.375；non-reactive 脚本交通 vs reactive（IDM 纵向刹车加到 scripted vehicles；行人/6 直接速度车辆不动）；500 scene episodes/policy/mode ×6 policies ×2 modes=6,000 outcomes；5 轮 DS/SR：non-reactive SimLingo 39.6/23.6、ORION 48.2/19.6、OpenDriveVLA 28.8/7.6、SAC†37.4/14.4、PPO†47.3/17.8、TD3†43.3/13.8；reactive SimLingo 39.9/24.6、ORION 49.2/20.8、OpenDriveVLA 28.2/7.2、SAC†40.4/17.0、PPO†49.1/20.0、TD3†45.6/16.6；3→5 轮全部 DS −1.9–5.1/SR −0.2–6.0；reactive 对 5 个系统 DS +0.3–3.0/SR +1.0–2.8pp，OpenDriveVLA 例外 SR 更低（IDM 刹车与路线脱耦）；4/500 场景（2 个 5 轮程序）首 tick 结束仍计入平均且无碰撞，2 个 5 轮程序计 success；VLA 接口 Table A23：SimLingo 1 前视 1024×512 FOV110° mount(-1.5,0,2.0)m 2 target points 10/20m+speed own PID 5Hz；ORION 6 相机 1600×900 FOV70°/rear110° route command 18m speed/CAN/pose Bench2Drive PID 5Hz half precision；OpenDriveVLA same 6 cameras mission+6 route points 3–18m ego state+2s history 6 text waypoints Bench2Drive PID 2Hz。
- **局限/未来工作**：future work repair memory；实现未来发布；prompts/code 未发；generator/critic/judge 共用 Qwen3.8-Max；250 queries/14 sources；Scenic/CARLA 版本分裂；高成本/API 依赖；VLA 测试分数为压力测试结果，非 S7 固定 rig 部署或完整基准排名。

---

## 3. 代码/许可/审计

1. **无代码/权重**：项目页仅内部 anchors/fonts，无 GitHub/HF；Appendix A.1 明言将未来发布实现；无 commit/tree/LICENSE/checkpoint/prompt 文件；22 个 prompt 文件/4,021 行仅在附录描述；无本地运行/下载。
2. **依赖/许可**：论文 arXiv nonexclusive-distrib 1.0；外部 Qwen/DeepSeek/Gemma/Nemotron API 与本地 vLLM 模型、embedding 模型、Scenic/CARLA、SimLingo/ORION/OpenDriveVLA checkpoints 各自条款；未下载任何权重/数据；无 repo LICENSE 可审计。
3. **S7/S5 边界**：CARLA 场景生成与闭式评测框架，非驾驶策略；测试使用 CARLA 0.9.15 10FPS/≤30s/steering/brake caps，VLA 5Hz/2Hz replanning，无 S7 fixed-rig 6V 1600×900 10Hz + LiDAR/radar 接口；生成用 CARLA 0.9.16 + Scenic 3.1.0，baseline/test 用 CARLA 0.9.15；无 S5 work-zone/LEAD `ActiveScenario`/`InvadingTurn`/`ConstructionObstacle` 语义/教师；未实测。

---

## 4. 对 S7/S5 的判断

**S7：CARLA 场景生成/闭式评测 watchlist，不是部署候选/非 planner 替换。**
- 可借鉴：① 多模态查询→分层 DSL→RAG→Scenic/CARLA 执行→VLM critic 的自动场景生成与修复流程；② 生成安全关键场景对 VLA/RL 栈做闭式压力测试（Table 4 给出 SimLingo/ORION/OpenDriveVLA 在 5 轮场景上的低 DS/SR，可参考评估 S7 候选模型的失效模式）；③ SafeBench criticality 与非反应/反应交通对比协议。
- 不可直接用于 S7：无代码/权重/prompts；依赖 Qwen3.8-Max API/本地大模型，5 轮 ~1085s/279k tokens per query；Qwen 模型自评；CARLA 0.9.15/0.9.16 10FPS/5Hz 非 fixed-rig 6V 10Hz 1600×900+LiDAR/radar；无 latency/3090 测量；**不改 AlignDrive→SparseDriveV2→HiP-AD 顺序或 SafeDriveVLA fallback**。
- **S5**：无 S5 work-zone/LEAD 场景语义/教师证据；构造障碍修补例子不代表 S5 场景契约。

---

## 5. CPU-only 校验

`experiments/ad_models/test_loop2scenic_contract.py` 已运行通过（读 snapshot/论文/项目页事实，CPU only，无 CARLA/Scenic/VLM/GPU/API）：

```text
OK: Loop2Scenic paper/project-page/license/contract check (CPU only).
  arXiv 2612.02878v1 (2026-12-01, 35 pages; cs.CV; arXiv nonexclusive-distrib 1.0; no venue; TUM/UCL)
  project page tum-avs.github.io/Loop2Scenic; no GitHub/HF; implementation planned future release; no code/weights/prompts
  multimodal query->Qwen3.8-Max interpreter->layered DSL->RAG(200 seeds/922 snippets)->Scenic3.1.0/CARLA0.9.16->VLM critic, max5 rounds
  250 queries/5 modalities: 5-round GSR/CSR 100%, FA 80.2% (vs Chat2Scenic 54.5%); RT 1085s/279,516 tokens per query; 0/1/3/5-round FA 70.5/75.7/79.0/80.2
  SafeBench 5-round OS 0.725 (3-round 0.737; baselines 0.754-0.830); matched policy-avg OS 2.7-14.1% lower; 250 scenarios
  CARLA0.9.15 closed-loop (500 episodes/policy/mode): 5-round non-reactive SimLingo39.6/23.6, ORION48.2/19.6, OpenDriveVLA28.8/7.6; reactive 39.9/24.6, 49.2/20.8, 28.2/7.2
  3->5 rounds lowers DS1.9-5.1/SR0.2-6.0; Qwen3.8 API/shared critic/no code/no 6V-radar/S5; CARLA scenario-gen/eval watchlist
```

事实文件：`repos/ad_models/loop2scenic/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md}`。

---

## 6. 证明了什么 / 没证明什么

### 证明

- arXiv 2612.02878v1、35 页/16 图/29 表、9 作者/TUM/UCL、无 venue、paper arXiv nonexclusive-distrib 1.0；
- 项目页无 GitHub/HF、无代码/权重/prompts、实现未来发布；
- 多模态→Scenic→CARLA+critic 流程、250-query benchmark、生成/SafeBench/闭式 VLA/RL 结果与版本/硬件/依赖细节；
- 非 S7/S5 部署、Qwen API/自评、成本与 0.9.15/0.9.16、无 fixed-rig 6V/radar/S5 的边界。

### 没证明

- 实现/prompts/weights 可复现性与许可；Qwen3.8-Max 输出稳定性/API 成本；CARLA/Scenic/SafeBench 本地复现；S7 6V 或 S5 迁移；未实测。

---

## 7. 参考

- <https://arxiv.org/abs/2612.02878>
- <https://tum-avs.github.io/Loop2Scenic/>
- <https://arxiv.org/pdf/2612.02878>
- `repos/ad_models/loop2scenic/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md}`
- `experiments/ad_models/test_loop2scenic_contract.py`
