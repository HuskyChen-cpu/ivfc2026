# DriveMirror（HUST/Alibaba Token Hub；coding agent 从视频+语言构造可执行 Blender 驾驶场景的 benchmark/eval toolkit：V2C 100 clips 复刻 + IT2C 100 clips 想象，fidelity rubric（V2C 1,884 rubrics/4,466 CP；IT2C 1,338/3,267）+ BEV plausibility 15 问（1,038/998）+ 虚拟 LiDAR 几何 CD/AbsRel/δ1 + FID/FVD + ADE/FDE；15 agents，V2C 最高 rubric 59.4% / plaus 40.0%，IT2C 最高 plaus 53.7%；paper CC BY 4.0 / code MIT / data CC BY-NC-SA 4.0；数据/banks 未下载，snapshot 6 根文件+code/ 156 文件/1,187,419B；S7/S5 可执行场景生成 benchmark/toolkit watchlist）

更新：2026-12-18  
来源：arXiv **2612.29442v1**（提交 2026-12-17；cs.CV；comments `The benchmark data and evaluation toolkit are available at this https URL`；无 journal ref；HTML **8 表/12 图**；PDF 未下载、页数未本地核验；paper **CC BY 4.0**）；6 作者 Xin Zhou*、Zongchuang Zhao*、Zhibo Yang†、Zhaohai Li、Dingkang Liang†、Xiang Bai（*共同一作，†项目负责人；Huazhong University of Science and Technology；Alibaba Token Hub, Alibaba Group）；项目页 **`https://h-embodvis.github.io/DriveMirror/`**（2026-12-18 HTTP 200）；代码 GitHub **`H-EmbodVis/DriveMirror`** main commit **`c42b4c7c57c367099ebc9c2bc5a6fd020a36532c`**（2026-12-18T06:50:53Z "init commit"；created 2026-12-07T08:47:13Z；pushed 2026-12-18T06:51:14Z；API 195,128KB；32 stars/0 forks；**MIT** code + **CC BY-NC-SA 4.0** data；1 commit；0 releases；tree 753 entries/711 blobs/14,733,125B raw）。

结论先行：DriveMirror 评测 **coding agent 能否从真实驾驶 clip 构造可执行、可编辑、可仿真的 4D Blender 场景**，区分**复刻**（V2C：8s 前视视频+标定）与**想象**（IT2C：首帧+文字描述+未来 2Hz 17 点 ego 轨迹+标定）。每任务 100 clips（互不相交，各 60 PhysicalAI-AV/20 NAVSIM(nuPlan)/20 nuScenes），agent 从空场景写 native `bpy` 程序并输出 `build.py`/`scene.blend`/`render.mp4`（1280×720、24fps、192 帧）/`world.json`。评测从多视角进行：**fidelity** 用时间窗化的前视 checkpoint rubric（V2C 1,884 rubrics/4,466 CP；IT2C 1,338/3,267；Basic/Static/Dynamic 共 17 子维，全部 CP 过才过 rubric）；**plausibility** 用首帧 BEV+轨迹+场景程序回答 15 个固定问题（collision C1–C4/topology T1–T6/motion M1–M5；V2C 1,038、IT2C 998 适用题）；**参考指标** 用虚拟 LiDAR 5 帧的 CD/AbsRel/δ1、front+两侧 3 视角两段 4s 的 FID/FVD（600 clips/9,600 frames）、V2C 的 ADE/FDE。15 个前沿模型（Claude/GPT/Gemini/Kimi/DeepSeek/Qwen/MiMo/GLM/Grok 等）在 16h、≤1M context 的 Harbor 沙箱中运行：**V2C 最高 fidelity rubric 59.4%（Claude Sonnet 5.5）、最高 plausibility 40.0%（Claude Opus 5.5），IT2C 最高 fidelity 71.0%（GPT-6 Astra）、最高 plausibility 53.7%（Claude Opus 5.5）**；30%–50% frontier 仍失败；metric 3D（深度/轨迹/整场景一致）是主要瓶颈。仓库提供数据准备、prompt、Harbor 任务导出/收集、LLM judge 导出/收集、指标聚合与表格脚本，以及 **15 条 prompt 模板/示例**；benchmark clips/annotations/rubric banks 不随 repo 再分发（`data/` + `docs/assets/` 共 555 blobs/13,545,706B 被排除/未下载），需从原数据集按条款下载并由 `drivemirror data prepare` 重建。**S7/S5：可执行场景生成/coding-agent benchmark 与 Blender/Harbor 评测工具链 watchlist；不是部署策略/教师，不改 AlignDrive→SparseDriveV2→HiP-AD 顺序、SafeDriveVLA fallback 或 S5 LEAD/CaRL 教师路线。**

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **DriveMirror: Benchmarking Executable Driving Scene Construction from Video and Language** |
| arXiv/状态 | **2612.29442v1**（2026-12-17；cs.CV；comments The benchmark data and evaluation toolkit are available at this https URL；无 journal ref；HTML **8 表/12 图**；PDF 未下载；paper **CC BY 4.0**） |
| 作者/单位 | Xin Zhou*、Zongchuang Zhao*、Zhibo Yang†、Zhaohai Li、Dingkang Liang†、Xiang Bai；Huazhong University of Science and Technology；Alibaba Token Hub, Alibaba Group |
| 项目/代码/许可 | 项目页 `https://h-embodvis.github.io/DriveMirror/` HTTP 200；GitHub `H-EmbodVis/DriveMirror` main commit `c42b4c7c57c367099ebc9c2bc5a6fd020a36532c`（2026-12-18T06:50:53Z；created 2026-12-07T08:47:13Z；pushed 06:51:14Z；API 195,128KB；32 stars/0 forks；MIT code；1 commit；0 releases；tree 753 entries/711 blobs/14,733,125B raw）；snapshot 6 根文件+`code/` **156 文件/1,187,419B**（98 Python/16,941 行；39 MD；6 SH；2 TOML；2 TXT；1 JSON；1 YAML；CITATION.cff；LICENSE；LICENSE-DATA；.gitignore；Dockerfile + Dockerfile.agent + Dockerfile.verifier）；排除 **555 blobs/13,545,706B** = data/ 547/8,475,779B + docs/assets/ 8/5,069,927B |
| 方法/评测 | V2C + IT2C；每任务 100 disjoint clips（60 PhysicalAI-AV/20 NAVSIM(nuPlan)/20 nuScenes），8s 24fps 1280×720 192 帧；V2C fidelity 1,884 rubrics/4,466 CPs（Basic 792/840、Static 729/2,542、Dynamic 363/1,084）；IT2C 1,338/3,267（Basic 501/502、Static 505/1,672、Dynamic 332/1,093）；17 子维 B1–B8/S1–S6/D1–D3；plausibility 15 问 C1–C4/T1–T6/M1–M5，V2C 1,038 / IT2C 998；geometry 虚拟 LiDAR 5 帧（0/48/96/144/191）CD/AbsRel/δ1；appearance FID/FVD 3 视角×2 段；V2C ADE/FDE；Harbor 0.23.0/Blender 5.2.2 LTS/ffmpeg；15 模型 16h/1M context |

---

## 2. 基准/结果（论文 HTML v1，**未实测**）

- **数据/任务**：200 clips = V2C 100 + IT2C 100（互不相交），每任务 60 PhysicalAI-AV（fisheye f-theta front 30Hz）+20 NAVSIM/nuPlan（pinhole CAM_F0）+20 nuScenes（pinhole CAM_FRONT），均 8s/24fps/1280×720（192 帧），clips 不再分发（仅 public dataset 标识）；25-clip k-means 子集用于 judge/human 一致性与消融。V2C 输入 8s 视频+标定（评测时不给 ego 位姿）；IT2C 输入首帧+详细描述+2Hz 未来 ego 轨迹（17 poses 0–8s）+标定；agent 从空场景写 native `bpy`（禁外部资产/网络/包安装/输入像素作纹理），交 `build.py`+`scene.blend`+`render.mp4`+`world.json`+`observations.md`/`report.md`。
- **rubric 构建/评测**：fidelity 17 子维（Basic B1 天气/时间、B2 标定/安装、B3 ego 地面支撑、B4 穿插、B5 车辆接地面、B6 车轮滚动、B7 运动连续性、B8 静态世界稳定；Static S1 参与者出现/计数、S2 道路拓扑/车道线、S3 信号灯、S4 标志牌、S5 街景/路界、S6 相对位姿/遮挡；Dynamic D1 车辆运动/交互、D2 车灯/信号时序、D3 行人动作/互动）。每个 fidelity rubric 含若干时间窗 checkpoint；judge 在前视渲染视频上判 pass/fail/unscored（unscored 记失败）；Basic 中视觉不可判参数（如标定）由 judge 读 `build.py` 做 code review；rubric 全 CP 过才算过；CP/Rubric 过率为 micro/pooled。Plausibility 15 个固定 BEV 问题：collision C1–C4（车-车、车-人、车-两轮车、车-固定物）、topology T1–T6（连通性、标线、街景、交叉口、匝道、环岛）、motion M1–M5（机动车/行人/两轮车/停走等/合流）；per-scene 适用题冻结（每 V2C 5–14、IT2C 5–15 题；V2C 1,038 / IT2C 998）；BEV 首帧+时间标签轨迹+场景程序判定，unassessable 记失败。
- **参考指标**：geometry 用生成相机位姿+记录相机外参在 5 帧（0/48/96/144/191）投虚拟 LiDAR 射线（记录返回方向），CD（50m内前后视点集）、AbsRel、δ1（共享像素深度）；appearance 用 front + front_left + front_right 与记录视频（front/两侧），每 8s 视频切 2 段 4s、4fps 采样，共 600 clips/9,600 frames，pooled FID/FVD（torchmetrics）；V2C ego 轨迹从生成的相机位姿与记录外参反推后轴轨迹，ADE/FDE（不作尺度拟合）。
- **Table 1 对比**：BlenderGym（I，static，code）、3DCodeBench（T/I，static，code）、BlenderWorld（T/I/V，partial motion，code）、4DCodeBench（V，4D/motion/interaction/code）、BVB（V，motion partial，code）、CineRecon（V，4D/motion/interaction/code）、Video2World（V，4D/motion/interaction partial，code）、Real2Gym（V，4D/motion partial，code）、DrivingGen（I/T/τ，video world-model benchmark，no code）、**DriveMirror（V 和 I+T+τ，4D、motion、interaction、traffic、code）**。文字：现有 code benchmark 覆盖物体/室内/电影/具身视频，DriveMirror 针对大规模户外交通场景与显式可执行程序及闭环复用。
- **Table 2 主结果（15 agents；% 或 m；未实测）**：
  - **V2C**：Claude Sonnet 5.5 **Rubric 59.4 / CP 72.5 / Plaus 36.0 / CD 0.85 / AbsRel 12.5 / δ1 86.0 / FID 52.2 / FVD 274.9 / ADE 1.03 / FDE 2.01**（turns 989.8 / tokens 1551.7K / tools 1089.9）；Claude Opus 5.5 **56.1/69.2/40.0（plaus 最佳）/CD 0.70（最佳）/AbsRel 10.6（最佳）/δ1 88.2（最佳）/FID 60.9 / FVD 280.8 / ADE 0.90（最佳）/FDE 1.72（最佳）**；GPT-6 Astra **58.8/71.3/32.9**（CD 0.79 / AbsRel 13.5 / δ1 82.7 / FID 65.7 / FVD 322.1 / ADE 1.53 / FDE 2.95；tokens 198.1K，约 Sonnet 的 1/8）；DeepSeek-V4.1-Flash 37.9/41.2/28.3（CD 1.04 / AbsRel 20.1 / δ1 71.1 / FID 99.9 / FVD 512.7 / ADE 3.44 / FDE 6.52）；Grok 4.7 最低 26.2/21.0/24.3（CD 1.40 / AbsRel 31.7 / δ1 60.3 / FID 175.5 / FVD 1020.5 / ADE 9.32 / FDE 17.30）。其余：Gemini 4 Argon 50.5/63.0/30.0、GPT-6.1 Sol 55.5/68.0/33.3、GPT-6.1 Terra 44.7/54.3/34.5、Kimi K3.1 Pro 40.5/49.0/21.7、Kimi K3 31.8/31.0/18.9、Muse Spark 1.3 31.7/34.3/21.7、MiMo-V2.6-Pro 29.8/25.5/19.8、Qwen3.8-Max 29.7/30.3/18.2、GLM-5.3-Flash 28.1/25.3/22.9、Doubao-Seed-2.1-Pro 27.3/24.6/16.6。
  - **IT2C**：GPT-6 Astra **71.0 / 84.7 / 47.6**（CD 0.96 / AbsRel 16.9 / δ1 75.2 / FID 58.3 / FVD 272.1）；Claude Opus 5.5 **70.1 / 84.7 / 53.7（plaus 最佳）/ CD 0.89（最佳）/ AbsRel 14.9（最佳）/ δ1 79.4（最佳）/ FID 51.8（最佳）/ FVD 246.3（最佳）**；Claude Sonnet 5.5 66.6/82.3/42.7；GPT-6.1 Sol 66.3/83.3/43.4；Gemini 4 Argon 57.3/75.5/34.4；GPT-6.1 Terra 58.6/75.4/34.6；Kimi K3.1 Pro 56.7/74.4/28.5；DeepSeek-V4.1-Flash 50.7/68.2/29.6；Muse Spark 1.3 46.2/61.1/22.0；MiMo-V2.6-Pro 40.8/51.7/22.5；Qwen3.8-Max 40.7/54.1/23.2；Kimi K3 36.8/45.4/19.7；GLM-5.3-Flash 36.7/44.9/21.6；Grok 4.7 34.2/40.2/20.1；Doubao-Seed-2.1-Pro 33.8/39.9/16.5（最低）。
  - 文字：无 V2C agent 过 60% fidelity rubrics；无 agent plausibility 超 40.0%（IT2C 最高 53.7%）；Static/Dynamic 失败率约为 Basic 的 2 倍以上；V2C 多数 agent ADE >3m（接近一个车道宽，最优 0.90m 的 3 倍）；V2C 与 IT2C fidelity 排名大体一致（同 top4/next3/last8）；token 多不等于几何更准。
- **Table 3（25-clip 子集 judge/人一致）**：judge-pair Pearson rubric/CP/plaus V2C 0.989–0.997、IT2C 0.905–0.994（最低 0.905）；Spearman rank vs 人工 0.950–0.974；judge-vs-human 逐 clip 投票一致 76–83%（GPT-6.1 Sol 81.2% V2C/79.8% IT2C，另两 judge IT2C 掉 5–6 点）；人工 rater 间 88.6% V2C/82.2% IT2C。
- **Table 4（DeepSeek-V4.1-Flash，25-clip 消融；V2C rubric/CP/plaus；IT2C rubric/CP/plaus）**：Claude Code 36.4/38.7/24.9；48.8/67.0/32.5；Codex 37.2/39.7/25.7；46.9/65.1/25.5；DeepSeek Harness 32.6/36.2/24.9；47.2/64.3/29.2；Qoder CLI 33.8/34.6/21.9；45.0/62.6/26.3；effort low 34.0/34.9/27.1；44.4/61.7/29.2，high 32.3/33.2/24.2；46.9/63.1/29.6，max 36.4/38.7/24.9；48.8/67.0/32.5。文字：换 harness 对 V2C rubric 影响 <5 点，max effort 两任务均最好；基座能力比 harness/reasoning 预算更关键。
- **Table A1–A4/附录**：A1 17 子维定义；A2 rubric/CP 计数；A3 按 category/source 细分（V2C 最佳 Basic 78.3/Static 39.2/Dynamic 61.2 Claude Sonnet 5.5；IT2C 最佳 Basic 90.4/Static 50.3/Dynamic 76.5；plaus collision/topology/motion V2C 最高 50.2/35.8/35.1、IT2C 58.6/52.1/50.8，Claude Opus 5.5；source 最佳 PhysicalAI-AV/NAVSIM/nuScenes ~61.6/69.5/70.1 IT2C）；A4 plausibility 问题表；附录 A：容器 Blender 5.2 LTS+GPU、网络/资产/包禁止、GPT 用 Codex 0.153.4 其余 Claude Code 2.1.263、14 agents max/Grok xhigh、1M context（Grok 500K）；附录 F 全 prompt。
- **策略演示（未实测）**：在编辑过的 GPT-6 Astra 场景上 Qwen-Drive-1.0 闭环跑 5s 路径（每 0.5s 跟踪，渲染 4s）：原场景行进 22.3m→有 crossing guard 5.3m；模型提议绕过 cone 但在 3.1s 撞 cone、2.6s 撞驶出的 SUV。适配：Qwen-Drive-1.0 对停车场肩部狗过度减速（4s 走 3.6m，脚本专家 10.7m）；改变狗距离/速度并加专家窗口/学生修正/NAVSIM，微调 action head 使未见 built street 86 窗口开环规划 ADE 相对专家 −18.1%（未见 dog −17.4%、turkey −16.9%）；shoulder walk 增益最大，crossing 后比专家略多等。世界模型对比：MiniMax-H3/Cosmos3-Nano 视频会漂移/模糊；脚本 CARLA 受固定地图/资产限制；GPT-6 Astra 的 Blender 场景保持显式几何/运动。
- **局限**：multi-turn 长程 agentic coding 任务，每场景耗时数小时、输出可达百万 token，成本高；LLM judge 非完美（逐 clip 投票一致 76–83%）；25-clip 子集只用于 judge 一致性和消融；Blender 5.2.2/Harbor 0.23.0/GPU、源数据集、rubric banks 与外观权重本地未下载/未运行；无单元测试；无策略权重/训练；非 CARLA0.9.16/B2D 0.0.4/fixed-rig6V/S5/LEAD；无实车/安全认证。

---

## 3. 代码/许可/审计/边界

1. **仓库内容**：`drivemirror/` 124 文件：`cli.py`、`__main__.py`、`common/`（agents/cameras/cases/io/layout/video）、`data/`（calibration/cli/ego/media/navsim/nuscenes/physicalai/prepare/verify）、`generation/`（checker/cli/collect/harbor_export/prompt/stage + 7 prompts + harbor_assets Dockerfile.agent/Dockerfile.verifier/entrypoint.sh/install_blender.sh/snapshot_output.sh/test.sh/verify.py/docker-gpu.compose.yaml/requirements-tools.txt/requirements-mcp.txt）、`eval/fidelity` 14 文件（4 judge prompts + aggregate/collect/contract/harbor_export/media/package/runtime）、`eval/plausibility` 29 文件（bev/render/entities/overview/scene、judge bev_score/adaptive/bpy calculation、harbor_assets test.sh/solve.sh/verify_frozen.py/task.toml/Dockerfile、prompts + prompt_lock.json、questions）、`eval/geometry` 11 文件（chamfer/depth/probe/reference/transforms/scan_probe）、`eval/ego` 7 文件（ade/aggregate/blender ego_probe）、`eval/appearance` 10 文件（fd/reference/run/side_camera/side_probe/sides/weights/aggregate）；`results/`（cli/collect/tables/usage）；`docs/` 9 MD；`prompts/` README+13 rendered examples；`scripts/` extract_expected_tables.py/render_prompts.py；root CITATION.cff/pyproject.toml/README/LICENSE/LICENSE-DATA/.gitignore。
2. **许可/数据边界**：paper **CC BY 4.0**；repo code **MIT** LICENSE 1,080B Copyright (c) 2026 The DriveMirror Authors；`LICENSE-DATA` 1,622B 对 `data/benchmark`、`data/annotations`、`data/banks`、`docs/assets` 声明 **CC BY-NC-SA 4.0**；源数据 clips 不再分发：PhysicalAI-AV（Hugging Face `nvidia/PhysicalAI-Autonomous-Vehicles` gated）、NAVSIM/OpenScene+nuPlan 相机图像、nuScenes 各自许可/条款；`data/` 547 文件/8,475,779B（benchmark CSV、IT2C 描述、NAVSIM frame lists、fidelity/plausibility banks）与 `docs/assets/` 8 图片/5,069,927B 在 curated snapshot 中排除且未下载；外观 metric 权重由 `eval appearance download-weights` 外部下载（未下载）；被评测模型/闭环使用 Qwen-Drive-1.0/MiniMax-H3/Cosmos3-Nano 也是外部。
3. **CPU-only 审计（2026-12-18）**：arXiv v1 abs/HTML（8 表/12 图）+项目页 HTTP 200+GitHub tarball/source；snapshot 6 根文件+`code/` 156 文件/1,187,419B；**98 Python AST/16,941 行、1 YAML safe_load、1 JSON parse、6 shell `bash -n`、`python -m drivemirror --help` 和 `--version`（1.0.0）通过**；静态 README/LICENSE/LICENSE-DATA/pyproject/docs/Dockerfile 检查通过；仓库无单元测试套件（仅 Harbor shell verifier/test）；无 `__pycache__`/`.pyc`；`test_drivemirror_contract.py` 通过且 `cpu_check_output.txt` 与测试 stdout 完全一致。
4. **未运行/阻塞**：本机无数据/clips/rubric banks/权重，Harbor 0.23.0/Blender 5.2.2/GPU 运行未实测（系统有 blender 但未执行任何场景构建/渲染）；`data prepare/verify`、`gen stage/export-harbor`、fidelity/plausibility/geometry/ego/appearance 评测与 results collect 均未运行；torch/appearance 依赖缺失；无 GPU/CUDA/CARLA。
5. **边界**：可执行 Blender 场景构造 benchmark / LLM-judge 与参考指标工具链，不是端到端驾驶策略/教师权重，也不是 CARLA 0.9.16/Bench2Drive/fixed-rig 6V/S5 work-zone/LEAD；paper 的 V2C/IT2C 与 closed-loop demo 均用外部模型/渲染；不改 S7/S5 路线。

---

## 4. 对 S7/S5 的判断

**S7/S5：coding-agent 可执行驾驶场景构造 benchmark / Blender-Harbor 评测工具链 watchlist，不是部署候选/教师。**
- 可借鉴：V2C（复刻）与 IT2C（想象）双任务隔离；时间窗 checkpoint rubric（Basic/Static/Dynamic 17 子维）与 BEV plausibility 15 问（collision/topology/motion）互补；rubric 全 CP 过才过、unassessable 记失败；虚拟 LiDAR 几何 CD/AbsRel/δ1、3 视角 FID/FVD 与 V2C ADE/FDE 的多参考指标；25-clip 子集 judge 一致性/消融；Harbor 导出/隔离 generation 与 judge 容器、prompt lock/frozen 输入校验；场景编辑后闭环测试与 action-head 微调 demo 思路。
- 不可直接用于 S7/S5：Blender 生成式场景非 CARLA 0.9.16/Bench2Drive 0.0.4 闭环，无 fixed-rig 6V+5 radar/LiDAR 传感器接口；无策略/权重/训练（闭环使用外部 Qwen-Drive-1.0/脚本专家）；源数据/annotations/banks 未下载且 CC BY-NC-SA 4.0（源数据集 own terms）；paper CC BY 4.0 不覆盖 data/权重；LLM judge 非完美、成本高（16h/百万 token）、25-clip 子集为主；**不改 S7 AlignDrive→SparseDriveV2→HiP-AD 顺序、SafeDriveVLA fallback 或 S5 LEAD/CaRL 教师路线。**

---

## 5. 校验

`experiments/ad_models/test_drivemirror_contract.py` 已运行通过（CPU-only；无 GPU/CUDA/CARLA/权重/数据）：
- snapshot 6 根文件+`code/` 156 文件/1,187,419B（98 Python/16,941 行；39 MD；6 SH；2 TOML；2 TXT；1 JSON；1 YAML；CITATION.cff；LICENSE；LICENSE-DATA；.gitignore；Dockerfile+Dockerfile.agent+Dockerfile.verifier）；排除 data/ 547/8,475,779B + docs/assets/ 8/5,069,927B；无数据/媒体/权重/PDF；无 `__pycache__`/`.pyc`。
- 98 Python AST、1 YAML、1 JSON、6 shell `bash -n`、CLI `--help` / `--version`（1.0.0）通过；`cpu_check_output.txt` 与测试 stdout 完全一致。
- 事实文件：`repos/ad_models/drivemirror/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md,commits.txt,cpu_check_output.txt}`。

---

## 6. 证明了什么 / 没证明什么

### 证明

- arXiv 2612.29442v1（2026-12-17，cs.CV，HTML 8 表/12 图，paper CC BY 4.0，6 作者 HUST/Alibaba Token Hub）；项目页 HTTP 200；GitHub `H-EmbodVis/DriveMirror` main commit `c42b4c7c57c367099ebc9c2bc5a6fd020a36532c`（2026-12-18；API 195,128KB；32 stars/0 forks；MIT；1 commit；0 releases；tree 753 entries/711 blobs/14,733,125B raw；snapshot 156 文件/1,187,419B）；98 Python AST/1 YAML/1 JSON/6 shell/CLI 通过；未实测。
- 200 clips/2 任务、fidelity rubric 计数、BEV plausibility 15 问、geometry/FID-FVD/ADE-FDE 协议、Tables 1–3/A1–A4 数值、策略 demo/局限、许可/边界与 S7/S5 watchlist；未实测。

### 没证明

- DriveMirror 的 data prepare/verify、源数据集下载（PhysicalAI-AV/NAVSIM+nuPlan/nuScenes）、任务输入/评测参考重建、agent 生成场景/Harbor 导出/运行/收集、LLM judge 调用、Blender 5.2.2 渲染、FID/FVD/geometry/ego 指标复现、Tables 1–4/A1–A4/图 1–6/附录复现、Qwen-Drive-1.0 闭环/action-head 微调、GPU/显存/延迟；无 CARLA0.9.16/B2D0.0.4/fixed-rig6V/S5/LEAD 集成或安全认证；**未实测**。
