# Reins：前沿 Coding Agent 当驾驶员（CARLA probe 暂停 + MCP/代码沙箱/感知工具）；B2D 旧220 Gemini 94.52/83.18、F2D 泛化 HM 89.4；repo MIT 无权重、需外部 API；非实时/非S7部署

更新：2026-12-15  
来源：arXiv **2612.22840v1**（2026-12-14，26 页；cs.RO；paper **CC BY 4.0**；无 venue/录用声明，README citation 注 to appear；project page `valeoai.github.io/Reins`）、论文 PDF、GitHub `valeoai/Reins` commit `1b7b58b`（2026-12-14，MIT）树/关键源码/脚本/patch/路线表审计。只读/CPU；**无权重下载、无 CARLA/GPU/外部 agent API 调用**。  
结论先行：Reins 是 valeo.ai 的**agentic autonomous driving harness**：不做驾驶微调，直接让通用 frontier coding agent CLI（Claude Code / OpenAI Codex / Google Antigravity `agy`）通过 MCP server `carla` 的 4 个工具（`probe`/`read`/`write_script`/`run_script`）驱动 CARLA 0.9.15。核心机制：CARLA 20Hz 同步运行但**每 tick 暂停**，等 agent 思考、看图、调感知工具、写 Python、给带 `why` 理由的 `apply_plan`（ego-frame waypoints + target speed + burst ticks）；然后 PID 跟踪该计划跑 tick 数再暂停，所以**决策延迟不扣分**（20–40 decisions/route）。三个文档（prompt + operator guide + protocol）解释车体/控制器（车头 2.44m/车尾 2.45m/半宽0.92m；前视相机在 x=-1.5m 即保险杠后约3.9m；控制器 lookahead 滞后约0.2m；waypoints 2–3m 间隔、超出 burst 10m）与驾驶规则；**控制说明比完美感知更关键**（Sol dev10 harness-only 59.3 → full guide 79.8 CAM；GT 55.0→99.7；3行 waypoint 控制说明恢复到 79.0/92.7）。感知阶梯 `cam / depseg(Depth Pro 2 深度+SAM 3 分割) / bev(TransFuser v6 视觉only 3D boxes/BEV 地图/车道/红绿灯，丢弃其规划，输入 dummy LiDAR/radar) / gt(特权参考)`；代码沙箱禁止子进程/网络（仅感知服务地址）。**结果**：论文 Table 1 B2D 220：Reins+Gemini 4 Neon **DS 94.52/SR 83.18%**，GPT-6.2 Sol **87.10/69.55**，Claude Opus 5.5 **82.94/56.36**，高于 best VLA MCL-VLA 92.59/80.76 与 TFv6 cam-only 91.60；但**代码审计发现其 setup 钉 B2D 0.0.4 commit `7ec25d1c` 却 split 旧的 `bench2drive220.xml`**：该文件与旧 220 完全一致（220/220 id-town 匹配），与 `bench2drive_0.0.4_val.xml` 仅 2/220 重叠 → Reins B2D 结果是**旧 220**，不能与 0.0.4 表混排。**Fail2Drive**（100 对=200 routes，Town13，held-out）：Gemini **in-dist HM 88.2 → gen HM 89.4（+1.4%，唯一不掉的 sensor 方法）**，Opus 76.5→73.3（−4.2%）、Sol 79.2→72.3（−8.8%）、BridgeDrive LiDAR 93.3→78.3（−16.0%）、TFv6 91.7→74.8（−18.4%）、MCL-VLA 84.7→72.3（−14.6%）、特权 PDM-Lite 96.3→94.6（−1.7%，仍最高）。**成本/审计**：off-board 厂商云，dev10 2–20M tokens/route、7–41s/decision、BEV 5.7–19.5min/route，96.5–98.2% tokens 在重复读缓存上下文；论文自述实时仍差数量级。repo MIT，但无权重：需登录 `claude`/`codex`/`agy` 或 API key + 外网；setup 需 Linux/NVIDIA≥24GB/~40GB disk/CARLA0.9.15+AdditionalMaps/Python3.10 daemon + Python3.12 torch2.10 cu128 感知 env + LEAD cvpr2026/TFv6 checkpoint（HF `ln2697/tfv6` rev `2b3173e7`，SHA 钉死）；Depth Pro2 权重 research-only、SAM3 gated HF token、B2D CC BY-NC-ND 不重分发；F2D 需另一套 12.8GB 定制 CARLA build（30 个新 asset，stock 0.9.15 会静默替换 blueprint），200 routes/leaderboard MIT vendored，speed-limit .npy 75MB 由 setup 取/生成；FAIL2DRIVE.md 引用不存在的 `scripts/run_eval.sh`/`docs/HANDOFF.md`；默认 config 4 相机，`TFV6_CAMERAS=1` 才用 6 环视替换 FL/FR 共 8 相机（paper 表称 8 cam），无 LiDAR/radar。**S7 非可部署**：外部云 agent 非实时/非 onboard、无权重、暂停模拟协议与 S7 20Hz ModelInput/controller 不兼容、相机 FOV110/90 与 fixed-rig 6V 不同；只进 **agentic upper-bound/failure 分析/长尾标注 + F2D 泛化评测协议** watchlist；无 work-zone/S5 教师能力。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **Reins: Agentic Autonomous Driving** |
| arXiv/状态 | **2612.22840v1**（Submitted 2026-12-14T18:15:58Z；26 页；cs.RO；PDF footer Preprint December 15, 2026）；无 venue/录用声明（README citation note “to appear”）；project page `https://valeoai.github.io/Reins/` |
| 许可 | paper **CC BY 4.0**；repo root **MIT**（Copyright (c) 2026 valeo.ai；GitHub API MIT）；vendored Fail2Drive **MIT**（upstream commit `bceb18afb7d62e06e990739e013e750d92ad7a88`）；B2D **CC BY-NC-ND 4.0**（不重分发，setup 拉取+patch）；Depth Pro 2 权重 research-only；SAM 3 gated HF `facebook/sam3`；LEAD/TFv6 上游条款 |
| 作者/单位 | Ellington Kirby*, Elias Ramzi*, Éloi Zablocki, Monika Wysoczańska, Amaia Cardiel, Andrei Bursuc, Alexandre Boulch；valeo.ai (Paris)；APTIKAL, LIG, Université Grenoble Alpes；*equal contribution |
| 代码/仓库 | `https://github.com/valeoai/Reins`，commit `1b7b58b36710f4139051a3e5cb48513fa1d93753`（2026-12-14 “Figure 2 updated...”；创建 2026-12-11，push 2026-12-14），GitHub size 105,461KB，**523 blobs / 13.9MB tree bytes**，1 star/0 forks；包含 probe daemon、MCP server、code sandbox、3 个 agent adapters、感知服务、prompts、setup 脚本、11 个 pytest 文件、vendored F2D（200 route XMLs/leaderboard/scenario_runner/maps，speed-limit .npy 除外） |
| 权重/数据 | **repo 无权重/CARLA binary**；不训练/不分发 agent 模型；需要外部已登录 `claude`/`codex`/`agy` CLI 或 `ANTHROPIC_API_KEY`/`OPENAI_API_KEY`/`GEMINI_API_KEY`；感知工具 setup 额外取 Depth Pro 2/SAM 3/LEAD；本地未下载/未核 |

---

## 2. 方法/协议

- **暂停-探针循环**：CARLA 0.9.15 同步 20Hz（1 tick=0.05s）；模拟器每 tick 暂停等 agent 发送 advancing command。agent CLI 以 vendor 原生 headless 模式运行，**关闭内置 shell/文件/网页工具**，只给一个 stdio MCP server `carla` 的 4 个工具：`probe`（一条 JSON command：`status`/`percept`/`apply_plan`/`clearance`/`hold` 等）、`read`（读三份 driver 文档或图像）、`write_script`/`run_script`（私有 code dir 内 Python，读帧/相机模型/感知服务）。每 route 使用全新隔离 agent 实例；每次 `apply_plan`/`set_control`/`hold`/`tick`/`shutdown` 必须带 `why="..."` 理由，日志记录；preflight 用 fake simulator 跑真实 CLI 检查隔离。
- **驾驶命令**：`percept` 返回 ego（speed/IMU/GNSS/pose estimate）、ego-frame sparse route waypoints+next turn、当前 tick 全部相机 JPG 路径；`apply_plan` 传 ego-frame waypoint 列表、`target_speed`、`ticks`（burst），PID 跟踪该轨迹跑指定 ticks 后暂停并返回下一观察；`clearance` 把 agent 自己估计的障碍点换算成车体当前/沿路径 clearance（返回 now_m / along_plan.min_m / swept corridor width，负值=撞上）；`hold` 刹车；`set_control` 原始控制；`record` 记录相机 log。`percept=true` 可把下一观察附在驱动命令回复里（一次 round trip）。
- **三份文档**：`prompts/driving_loop.md`、`prompts/operator_guide.md`（约 6,252 words 全量）、`prompts/protocol.md`；operator guide 解释车体/控制器（Lincoln MKZ 2020：front 2.44m/rear 2.45m/half-width 0.92m；CAM_FRONT 在 x=-1.5m 即前保险杠后约3.9m；控制器瞄准 lookahead 点、滞后约0.2m；waypoints 2–3m 间距并超出 burst 10m）和规则（五问：慢区/跟车/停止线/2s 内冲突/占用车道超车；紧急车辆/stop/信号灯程序）。输入仅传感器 track（cameras+I MU/GNSS/speed+sparse route），不给路线 XML/scorer/live score（除非 privileged）。
- **感知配置**：
  - `cam`：4/8 路 RGB + ego + route；无感知服务；
  - `depseg`：Depth Pro 2 度量深度 + SAM 3 开放词表实例分割（本地 HTTP，Python3.12/torch2.10 cu128 独立 env）；
  - `bev`：TransFuser v6（LEAD vision-only，`visiononly_resnet34`，HF `ln2697/tfv6` rev `2b3173e7`，SHA256 钉死）作为**感知工具**返回 3D boxes、BEV 语义/车道/红绿灯、driver_lib；规划输出丢弃，LiDAR/radar 输入全 0 dummy；
  - `gt`：特权 ground truth（actors/lanes/lights/signs/dense route/live score/plan check），参考上界，不属 B2D SENSORS track。
- **相机契约（repo `reins/config.yaml`）**：默认 **4 相机**：CAM_FRONT 1024×512 FOV110 @(-1.5,0,2.0)；CAM_FRONT_LEFT/RIGHT 800×450 FOV90 yaw −/+60° @(0.5,∓0.5,1.7)；CAM_BACK 800×450 FOV110 @(-1.5,0,1.7)；另有 speedometer/IMU/GNSS。`TFV6_CAMERAS=1` 时 6 个 LEAD 384×384 FOV60 环视相机替换 FL/FR，总计 **8 个 RGB 相机传感器**（paper Table 1 Cam=8）；默认 percept 视角子集 `CAM_FRONT,TFV6_1,TFV6_3,CAM_BACK`（4 路）。**无 LiDAR/radar**；不是 S7 fixed-rig 6V 1600×900 FOV64/89 + 1 LiDAR + 5 radar。
- **Bench2Drive 设置**：220 routes/44 scenario/5 each；4000 ticks=200s；blocked 60s/route deviation>30m 结束；sensors track route points ≤50m apart；慢速不罚 SR；DS=route completion×infraction factors。**代码审计关键**：`scripts/setup_bench2drive.sh` 钉 B2D commit `7ec25d1c9f7522d923ce5f3420986cef1cb2d956`（"Release Bench2Drive 0.0.4"），但 `split_routes.py` 输入 `leaderboard/data/bench2drive220.xml`；经核对该 commit 的 `bench2drive220.xml` 与**旧 220** route IDs 完全一致（220/220 id-town），与 `bench2drive_0.0.4_val.xml` 仅 2/220 重叠 → **Reins B2D 220 结果是旧 220，不是 0.0.4 val**。patch 仅改 MIT leaderboard/scenario_runner 支持 pause/probe。
- **Fail2Drive 设置**：**100 对=200 routes**（100 Base in-dist + 100 Generalization shifted twin），Town13，17 scenario types，held-out；vendored upstream MIT commit `bceb18af`，含 200 route XML/leaderboard/scenario_runner/12 town map .t7；**需要单独 F2D 定制 CARLA build**（`fail2drive_simulator.tar.gz` 12.8GB，解压约 30GB，30 个新 asset 烘进 custom Content pak；stock CARLA 0.9.15 不报错但静默替换 blueprint，测不出东西）；setup 校验 novel-asset pack 并下载/生成 12 个 speed-limit .npy（75MB，未入 git）；F2D 无 tick cap，slow driving 降低 DS，outside-route-lanes 不计 SR，route points ≤200m on sensors；报告 Base/Gen DS/SR/**HM** 与 drop（`tools/f2d_score.py`）。
- **工具/环境**：CARLA 0.9.15 + AdditionalMaps；Python3.10 daemon venv + uv；感知 env Python3.12 torch2.10.0 cu128；LEAD cvpr2026 commit `730bc1a2` + BEV env；Linux x86-64、GPU ≥24GB（或 2 张小卡）、~40GB 盘（F2D 另 ~30GB）；外网+Agent CLI 登录；`AGENTS.md`/`USAGE.md` 完整 setup/doctor/preflight 检查。

---

## 3. 结果（论文报告，未复现）

| 项 | 结果 |
|---|---|
| **Bench2Drive 220（Table 1，旧-220 setup）** | **Reins+Gemini 4 Neon DS 94.52 / SR 83.18%**；Reins+GPT-6.2 Sol 87.10/69.55；Reins+Claude Opus 5.5 82.94/56.36；对比 image-only：MCL-VLA 92.59/80.76、TFv6 cam-only 91.60、LinkVLA 91.01/74.55、FIVE-VLA 90.95/77.27、BLUE 90.58/76.18、AnchorVLA 89.92/77.28、TakeVLA 89.72/73.73、SimLingo 85.07/67.27、ORION 77.74/54.62；特权 LEAD 96.80/96.60、PDM-Lite 97.02/92.27；LiDAR/雷达 TFv6 95.20/86.80、BridgeDrive 96.34/89.25 |
| **Fail2Drive（Table 2，100对，in-dist → gen HM）** | **Reins+Gemini 4 Neon 88.2 → 89.4（+1.4%）**（in DS86.5/SR90.0，gen DS86.9/SR92.0）——唯一不掉且 sensor SOTA；Reins+Claude Opus 5.5 76.5→73.3（−4.2%）；Reins+GPT-6.2 Sol 79.2→72.3（−8.8%）；LiDAR：BridgeDrive 93.3→78.3（−16.0%）、TFv6 91.7→74.8（−18.4%）；image-only：MCL-VLA 84.7→72.3（−14.6%）、BLUE 84.8→65.6（−22.7%）、SimLingo 80.9→62.2（−23.1%）、FIVE-VLA 84.8→71.9（−15.3%）；特权 PDM-Lite 96.3→94.6（−1.7%，仍最高） |
| **dev10 文档/感知消融（Table 3/10）** | Sol CAM：harness-only 59.3/20 → full guide 79.8/60；GT har.: 55.0/20 → 99.7/90；CAM +3行 waypoint 控制 79.0/60；GT +3行 92.7/80。感知阶梯 CAM/DEPSEG/BEV/GT DS（SR）：Sol 79.8(60)/84.9(60)/92.6(60)/97.6(96.7)；Gemini 91.7(70)/96.4(80)/95.0(90)/100(100)；Opus 85.8(60)/81.4(50)/82.5(70)/100(100)；固定规则 BEV 仅 61.8 DS |
| **Blind/sighted & sway** | Gemini 初始 blind（未读到图像/部分 guide）：B2D 220 DS 87.8/SR67.3 vs sighted 94.5/83.2；F2D gen HM 76.7→86.9；sway (RMS): scripted BEV 22cm vs agents Sol CAM35/Sol BEV47/Gemini BEV48 cm |
| **工具/成本（Table4/6/7/8 & A.7）** | dev10 DEPSEG：Sol DS84.9/24 decisions/7s/dec/3.2 imgs/0.2 scripts/2.4M tokens/route；Gemini 96.4/20.5/41s/2.7/1.1/15.5M；Opus 81.4/40/19s/1.7/0.9/18.4M；Sonnet 44.5/31/15s/11.2M；Haiku 38.8/28/9s/9.0M。BEV all220 时长：Sol 5.7/Gemini 19.5/Opus 12.2 min/route；96.5–98.2% tokens 是重复读缓存上下文；B2D 失败率表：vehicle collision Sol17.7/Gemini7.7/Opus18.2%，Gemini outside-route-lanes 9.1% 最高、route not completed 0% |

---

## 4. 代码级/仓库/许可/审计

1. **B2D route set 是旧 220，不是 0.0.4**：`setup_bench2drive.sh` 虽然钉 commit `7ec25d1c`（"Release Bench2Drive 0.0.4"）并 post 了 probe patch，但 split 的是 `leaderboard/data/bench2drive220.xml`；实测该 commit XML = 旧 220（220/220 id-town 匹配旧 snapshot，大小 693,537B vs 旧 693,538B 差换行），与同 commit `bench2drive_0.0.4_val.xml`（735,811B，首 route 26537/Town15，末 10220/Town12）仅 2/220 重叠。因此 Reins B2D 表只能作为**旧 220** 结果（和 SimLingo/LinkVLA 等旧表同口径），不能与 0.0.4 表横比；论文未注明 route XML 版本。
2. **Fail2Drive 定制 CARLA 与规则差异**：F2D vendored 200 route XML（MIT）但运行时必须 F2D CARLA build（12.8GB，30 个新 asset）；stock 0.9.15 静默替换 blueprint；F2D 无 tick cap、慢速罚 DS、outside-lane 不计 SR、route point 间隔 200m（B2D 50m），同一驾驶在不同 benchmark 分数不同；held-out 不可训练/调参；speed-limit .npy 75MB 由 setup 下载或对运行中 CARLA 重生成（12 张）；本地没有 F2D simulator，未测。
3. **外部 Agent/云依赖与不可复现性**：repo 无 agent 模型权重/无 API key；需要已登录 `claude`/`codex`/`agy` 或 API key，图像/传感器/工具输出发送给 vendor 云；每次决策 7–41s、每 route 5.7–19.5min、2–20M tokens、96.5–98.2% tokens 重复缓存；off-board datacenter，**不是实时/onboard**（论文 Limitations 自己说 real-time 仍差数量级）；模型版本随 vendor 更新会漂移（论文固定 model id 如 `gpt-6.2-sol`/`claude-opus-5-5`/Gemini 4 Neon，但 repo 仅 adapter CLI 参数，不锁权重快照）；我们无账号/无外网 API，未运行。
4. **隔离/安全**：code_runner 用 AST/系统钩子禁止 subprocess/os.system/fork/spawn/pty、限制文件读写根、网络仅允许配置感知地址；MCP 只暴露 4 工具；adapters 关闭内置工具（Gemini 特例仅允许 read_file 读其 offload 的 step outputs）；preflight 检查。但依赖第三方 CLI 的 permission hook 与宿主隔离（depth defense），未本地验证；图像/路线信息发送第三方 API 存在隐私/成本风险。
5. **感知/许可边界**：Depth Pro 2 权重 research-only（Apple CDN 首次使用下载）；SAM 3 gated HF token（`facebook/sam3`）；LEAD cvpr2026 + HF `ln2697/tfv6` visiononly checkpoint 上游条款；B2D CC BY-NC-ND 不重分发；F2D routes held-out；根 MIT 仅覆盖 Reins 代码；不能进 IVFC 提交镜像/主训练或商用。默认 config 4 相机，必须 `TFV6_CAMERAS=1` 才凑到 8；`benchmark/FAIL2DRIVE.md` 引用不存在的 `scripts/run_eval.sh`/`docs/HANDOFF.md`（commit tree 只有 `run_session.sh`/setup 脚本）。
6. **效率/规模**：开发机要求 ≥24GB GPU、~40GB disk（F2D 另~30GB）、CARLA0.9.15 + maps + 多个 venv/模型下载；setup 取 CARLA/B2D/F2D/perception/LEAD 等，安全/隐私/许可全链未核；无本地 CARLA/GPU/权重运行。

---

## 5. 对 S7/S5 的判断

**S7：agentic upper-bound / 分析 watchlist，不是部署候选或 CARLA 替代。**

- **不可 onboard/实时**：依赖外部 frontier agent 云 API/CLI，7–41s/decision、分钟/route、百万级 tokens，只因为 CARLA 被暂停才可行；S7 20Hz 闭环/20Hz 控制器/PC 无 pause 协议，无法直接接入 `ModelInput`/remote/controller；
- **传感器/协议不兼容**：默认 4 相机/8 相机（含 TFv6 6 环视）FOV110/90/60，无 LiDAR/radar；非 fixed-rig 6V 1600×900 FOV64/89 + 1 LiDAR + 5 radar；probe daemon 依赖 patched B2D/F2D leaderboard；
- **许可/成本/可复现**：external API/vendor terms、Depth Pro2 research-only、SAM3 gated、B2D NC-ND、F2D held-out；无本地账号/权重；论文模型版本未来变化；
- **可借鉴**：① 把“车体/控制器如何执行轨迹”显式写进 agent/策略上下文（对 VLA/LLM 提示与接口设计有价值）；② `clearance`/清扫路径/waypoint 生成规则与代码工具把感知转成几何；③ 长尾 F2D 配对评测与 HM drop 报告协议；④ 用 frontier agent 做失败场景挖掘/标注/teacher 评审（论文明确建议作为慢 planner 监督快策略或标注 rare scenarios）；⑤ 感知工具与固定规则脚本对比证明规划/推理而非单纯感知。
- 不替代 AlignDrive/SparseDriveV2/HiP-AD；不改变 S7 6V 顺序。

**S5：无直接 S5 教师/场景能力。**

- 无 work-zone/S5 harness，无 LEAD/CaRL `ActiveScenario`/ConstructionObstacle 接口；F2D construction 系列是 held-out Town13 泛化场景（且规则/模拟器不同），不能作为 IVFC S5 施工区证据或教师；不改变 S5 bridge/teacher 路线。

---

## 6. CPU-only 校验

`test_reins_contract.py` 已运行通过（读 snapshot/论文事实 + 源码/脚本/patch/route 列表，CPU only，无 CARLA/GPU/API/权重）：

```text
OK: Reins paper/repo/license/contract check (CPU only).
  arXiv 2612.22840v1 (2026-12-14, 26 pages, CC BY 4.0, valeo.ai/APTIKAL-LIG-UGA; no venue) MIT repo valeoai/Reins 1b7b58b, no weights
  Off-board frontier agent (Claude/Codex/Antigravity) + paused CARLA 0.9.15 probe/MCP/code sandbox; 4 default cams / 8 with TFv6 ring; no LiDAR/radar
  B2D old-220: Gemini 94.52/83.18, Sol 87.10/69.55, Opus 82.94/56.36; F2D gen HM 89.4 (+1.4%), BridgeDrive 78.3 (-16%), PDM-Lite 94.6
  Setup pins 0.0.4 repo commit but splits old bench2drive220.xml (2/220 overlap 0.0.4 val); F2D custom 12.8GB CARLA; 2-20M tokens/route; watchlist
```

事实文件：`repos/ad_models/reins/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md,...}`。

---

## 7. 证明了什么 / 没证明什么

### 证明

- arXiv 2612.22840v1（2026-12-14，26 页，cs.RO，CC BY 4.0，无 venue，valeo.ai/APTIKAL-LIG-UGA）；
- repo `valeoai/Reins` commit `1b7b58b`（MIT，523 blobs/13.9MB tree，1 star/0 forks，11 tests），完整 harness/adapter/MCP/sandbox/perception/prompts/scripts/vendored F2D；无权重/无 CARLA binary/无 B2D 副本；
- 论文 B2D/F2D 结果、文档/感知/工具消融、成本 tokens/latency、sway；代码级 B2D setup 用旧 `bench2drive220.xml`（220/220 旧 ID、2/220 与 0.0.4 val 重叠）、F2D 定制 CARLA 12.8GB/30 assets/held-out、相机 4/8 配置、外部云依赖和许可边界；
- 未跑 CARLA/GPU/外部 API/权重，未下载权重；所有本地验证 CPU-only。

### 没证明

- 本地安装/setup 是否成功、API/CLI 可用性、模型行为/延迟/成本、B2D/F2D 分数复现；F2D 定制 CARLA 是否可获取/加载 novel assets；
- 隔离机制在恶意 agent 下是否绝对安全；第三方模型版本/条款稳定性；
- 对 S7 6V/fixed-rig/20Hz 或 S5 施工区的可迁移性/安全性。

---

## 8. 参考

- <https://arxiv.org/abs/2612.22840>
- <https://valeoai.github.io/Reins/>
- <https://github.com/valeoai/Reins>（commit `1b7b58b`）
- `repos/ad_models/reins/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md,...}`
- `experiments/ad_models/test_reins_contract.py`
