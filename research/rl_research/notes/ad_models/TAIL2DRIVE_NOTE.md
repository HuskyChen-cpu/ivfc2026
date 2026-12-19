# Tail2Drive（valeo.ai/Sorbonne/Université Grenoble Alpes；CARLA 1.0 协作式闭环长尾驾驶基准+场景编写工具：75 条稀有场景/10 类/12 镇、38 仅接触+37 行为 oracle、场景因子 DS×SR×HM、coding-agent YAML→route/scenario/twin 自动门禁；paper CC BY-NC-ND 4.0 / repo Apache-2.0；release content packs 未下载，snapshot 6 根文件+code/ 274 文件/2,777,205B；S7/S5 CARLA 1.0 长尾基准 watchlist）

更新：2026-12-18  
来源：arXiv **2612.29206v1**（提交 2026-12-17；cs.CV 主类+cs.RO；comments `Project page: this https URL`；无 journal ref；HTML **7 表/4 图**；PDF 未下载、页数未本地核验；paper **CC BY-NC-ND 4.0**）；8 作者 Éloi Zablocki*、Elias Ramzi*、Ellington Kirby、Amaia Cardiel、Monika Wysoczańska、Alexandre Boulch、Andrei Bursuc、Matthieu Cord（*核心贡献；valeo.ai, Paris；APTIKAL, LIG, Université Grenoble Alpes；Sorbonne Université, CNRS, ISIR）；项目页 **`https://valeoai.github.io/tail2drive/`**（2026-12-18 HTTP 200）；代码 GitHub **`valeoai/tail2drive`** main commit **`18f9a2fa4d93c8ffab31450279c33e4a12141ca2`**（2026-12-17T17:42:34Z；created 2026-12-15T11:57:46Z；pushed 2026-12-17T17:42:38Z；API 138,694KB；3 stars/0 forks；**Apache-2.0** LICENSE 11,358B；3 commits；release **v1.0.0** 2026-12-17T13:53:43Z "Tail2Drive 1.0.0 (75 routes)"；tree 635 entries/599 blobs/146,391,815B raw）。

结论先行：Bench2Drive/Fail2Drive 上接近特权专家的策略在**长尾**情境仍会失败；Tail2Drive 把“长尾”形式化为一个**可协作增长、逐代冻结**的 CARLA 1.0 闭环基准。第一代 **75 条互不重复的稀有场景**（与 Bench2Drive 无对应），覆盖 10 类、12 个镇（Town_C 16 条为 CARLA 1.0 新镇）；每条场景带一个 oracle（38 条只判是否接触 hazard，37 条还判必须行为）；新增 **场景因子**计分（首次决定性事件：撞行人 ×0.50/车辆 ×0.60/其他 ×0.65、违抗 oracle ×0.70；DS=完成度×B2D 违规惩罚×场景因子，SR=ok 比例，HM=SR/DS 调和平均）。贡献者用 coding agent 编写场景族（actors、特权专家答案、oracle、seeded generator、新资产），自动门禁检查 functional/deterministic、专家可解（无违规/接触、TTC≥1s、遵守 oracle）、难（裸 PDM-Lite 失败）、无 hazard 的 twin 路线，再人工审查真实/新颖。论文 6 策略（TF++/TFv6/BridgeDrive/SimLingo/BLUE/MCL-VLA）Tail2Drive **SR 1.3–9.3%**、DS **37.9–43.8**，而 Bench2Drive SR 67.3–89.3%；约 48–60% 撞 hazard、35–39% 违抗 oracle，警察/工人/急救 46/48 次被违抗。仓库提供 **YAML specs→route XML+twin 编译器、gates、oracle/hazard 评分、Docker/requirements、75 路线/基线 CSV/RESULTS、content pack 外部链接**；需要 CARLA 1.0+AdditionalMaps 1.0+content packs+Docker/GPU，本地无运行。**S7/S5：CARLA 1.0 协作式长尾基准/场景编写与 oracle 评估 watchlist；不是部署策略/教师，不改 AlignDrive→SparseDriveV2→HiP-AD 顺序、SafeDriveVLA fallback 或 S5 LEAD/CaRL 教师路线。**

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **Tail2Drive: A Collaborative Benchmark for Long-Tail Driving** |
| arXiv/状态 | **2612.29206v1**（2026-12-17；cs.CV+cs.RO；comments Project page: this https URL；无 journal ref；HTML 7 表/4 图；PDF 未下载；paper **CC BY-NC-ND 4.0**） |
| 作者/单位 | Éloi Zablocki*、Elias Ramzi*、Ellington Kirby、Amaia Cardiel、Monika Wysoczańska、Alexandre Boulch、Andrei Bursuc、Matthieu Cord；valeo.ai, Paris；APTIKAL, LIG, Université Grenoble Alpes；Sorbonne Université, CNRS, ISIR |
| 项目/代码/许可 | 项目页 `https://valeoai.github.io/tail2drive/` HTTP 200；GitHub `valeoai/tail2drive` main commit `18f9a2fa4d93c8ffab31450279c33e4a12141ca2`（2026-12-17T17:42:34Z；created 2026-12-15；pushed 17:42:38Z；API 138,694KB；3 stars/0 forks；**Apache-2.0** LICENSE 11,358B；3 commits；release v1.0.0 2026-12-17T13:53:43Z；tree 635 entries/599 blobs/146,391,815B raw）；snapshot 6 根文件+`code/` **274 文件/2,777,205B**（98 Python/33,625 行；76 YAML+1 YML；75 XML；7 MD；6 JSON；2 CSV；1 SH；1 patch；Dockerfile；.sha256；.txt；LICENSE；.gitignore；.gitattributes；.dockerignore）；排除 **325 blobs/143,614,610B** = website/ 320/135,887,563B + docs/img/ 3/5,574,987B + expert/*.npy 2/2,152,060B |
| 方法/评测 | CARLA 1.0 + AdditionalMaps 1.0；Bench2Drive 传感器/route 格式/违规规则；75 route/scenario（revision 2026-12-17-75-routes，seed1），10 类、12 镇（Town_C 16）；38 仅接触 + 37 行为 oracle；场景因子 DS/SR/HM；coding-agent 场景族+YAML spec→route/twin；gate 自动检查+人工审查；6 策略基线（外部 checkpoint） |

---

## 2. 基准/结果（论文 HTML v1，**未实测**）

- **任务/场景**：第一代 **75 条不同稀有场景**（与 Bench2Drive 无对应；论文 Table 3 10 类：Rare road users 13、Other road users' mistakes 4、Objects falling from vehicles 9、Objects falling from environment 7、Oversize vehicles and loads 5、Rail and runway crossings 7、Police, workers and emergency services 8、Signals, closures and damaged roads 11、Anticipation and courtesy 5、Local and regional rules 6）。**12 镇**（Fig. 4：Town_C 16/Town12 15/Town01 7/Town04 6/Town05 6/Town13 6/Town03 5/Town07 5/Town02 4/Town06 3/Town10HD 1/Town15 1）；Town_C 为 CARLA 1.0 新镇（0.9.15 训练策略未见）。**38 条** oracle 只查不接触 hazard，**37 条**还查行为（hold/directing/scenario-specific）。
- **场景创建/门禁**：场景想法来自手写、语言模型、道路运营事件、交通法规、事故研究；贡献者+coding agent 编写场景族（actors、特权专家答案、oracle、seeded generator、新资产）；自动检查+人工审查：functional/deterministic；专家可解（无违规/不接触 hazard/与 hazard TTC≥1s/遵守 oracle）；难（裸 PDM-Lite 无场景族答案会撞/违抗 oracle）；无 hazard twin route 可由专家完成；真实且新（人工看专家/策略影片）；贡献者可用 issue 提场景，或用 coding agent 实现并 PR；每代冻结作回归。
- **计分（Table 2）**：一次运行由首个决定性事件决定 outcome：`hit` 行人 hazard RC×0.50 / 车辆 hazard RC×0.60 / 其他 hazard RC×0.65；`disobeyed`（不遵守 oracle）RC×0.70；`collided`（其他碰撞）RC；`unfinished`（阻塞/离开路线）RC；`ok` 100%。**DS = 完成度 × Bench2Drive 违规惩罚 × 场景因子**；**SR = ok 比例**；**HM = 2·SR·DS/(SR+DS)**。B2D 已罚碰撞只罚一次；非 CARLA collision 的 hazard 由 hazard monitor 判定。
- **Table 1（对比）**：Bench2Drive 220 routes/44 types、Fail2Drive 200/17、HiDrive 330/28（94 instantiations，无 SR）、Tail2Drive 75/75（SimLingo SR 6.7%；B2D 56.4%、F2D 51.8%）。Tail2Drive 需要新能力：异常运动预测、路面/净空判断、遵守指挥人员、怀疑常规信号（绿灯但警察示意停）、预判第二阶段、读路牌文字、地方规则、礼让、新资产、代际增长。
- **Table 4（6 策略；SR/DS/HM；outcome Hit/Disobeyed/Collided/Unfinished/Ok/other infractions；Bench2Drive DS/SR/HM）**：
  - **TF++ (C+L)** 1.3/37.9/2.6；45/27/2/0/1/2；B2D 87.0†/72.0†/78.8†
  - **TFv6 (C+L+R)** 5.3/42.3/9.5；39/27/0/5/4/1；B2D 95.2/86.8/90.8
  - **BridgeDrive (C+L)** 8.0/43.6/13.5；40/26/0/3/6/0；B2D 96.3/89.3/92.7
  - **SimLingo (C)** 6.7/42.4/11.5；39/29/1/1/5/4；B2D 85.1/67.3/75.1
  - **BLUE (C)** 8.0/42.1/13.4；39/27/3/0/6/6；B2D 90.6/76.2/82.8
  - **MCL-VLA (C)** 9.3/43.8/15.4；36/27/3/2/7/5；B2D 92.6/80.8/86.3
  - 文字：B2D SR 67.3–89.3% vs Tail2Drive 1.3–9.3%；DS 37.9–43.8；路线完成 57.1–61.0%；约一半撞 hazard（MCL-VLA 48% 至 TF++ 60%），违抗 35–39%；警察/工人/急救 46/48 次被违抗；9 次与其他 actor 碰撞（7 次其他交通）。补充 Table 6–7 列 75 场景×6 策略结果。
- **Table 5（CARLA 0.9.15→1.0，不变 checkpoint）**：TFv6 B2D 220 routes DS 93.9→90.9（−3.0±1.4）SR 80.5→75.9；TFv6 F2D 169 DS 83.4→84.0（+0.6±1.8）SR 79.3→77.5；SimLingo B2D 218 DS 87.5→80.7（−6.8±2.1）SR 72.0→56.4；SimLingo F2D 168 DS 78.0→68.5（−9.6±2.7）SR 69.0→51.8。文字：SimLingo 版本间掉 15–17 SR 点，但远小于到 Tail2Drive 的差距。
- **局限**：hard on purpose、只覆盖长尾；第一代 75 场景/12 镇且协作策展主观；oracle 为脚本规则（38 接触/37 行为），非穷尽；每场景 seed1 单次运行且 CARLA 同 seed 有执行差异；6 策略训练于 CARLA 0.9.15 未重训；需 CARLA 1.0+AdditionalMaps+content packs（外部 v1.0.0 asset）+Docker/NVIDIA GPU（A100 全 routes 已测；L40S CARLA+render ~4GB VRAM、BridgeDrive bf16 crash；V100 无渲染；H100 未测）；TF++ 用 detipped VLAAD-MIL；无真实车/安全认证；无 CARLA 0.9.16/B2D 0.0.4/fixed-rig 6V/S5/LEAD。

---

## 3. 代码/许可/审计/边界

1. **仓库内容**：`specs/`（75 YAML 场景规格 + README）、`scenarios/`（corner_scenario.py、family registry、30+ 族模块、prop_boxes/rider poses JSON）、`assets/sources/*.py`（15 prop generator）、`loop/compile_spec.py`、`gates/`（run_gates、speed_gate、chase_cam、policy_film、render_clips、traffic_contact、lb_entry、runtime_paths、start_render_server.sh）、`tools/`（run_tail2drive、run_single_seed_baseline、hazard_driving_score、evaluation_evidence、inventory、rescore_run、showcase_numbers、survey_town_c、validated_set、install_tail2drive_runtime）、`expert/`（corner_expert.py 48,950B、speed_scaled_expert.py；`*.npy` 限速表被排除）、`release/tail2drive-75/`（75 route XML、manifest.json/pack-manifest.json/sha256、Dockerfile、requirements.txt、RESULTS.md、README/RUNTIME、baseline CSV、standalone-runtime.patch）、`config/gates.yaml`、`docs/{assets.md,scoring.md}`、README/LICENSE/.github workflow。
2. **发布清单核对**：`release/tail2drive-75/manifest.json`：name Tail2Drive、revision `2026-12-17-75-routes`、size 75、seed1、75 个唯一 route id，75/75 route XML SHA-256 与 manifest 匹配。**论文/代码不一致记录**：manifest 16 个镇标签含 4 个 `*_Opt`（共 8 条）聚合后为论文 12 镇（Town_C 16）；manifest 类别计数为 **14/3/9/7/5/8/8/10/5/6**（"Unusual road users" 14、"Other road users' mistakes" 3、"Rail and runway crossings" 8、"Signals, closures and damaged roads" 10 等），与论文 Table 3 的 **13/4/9/7/5/7/8/11/5/6** 在 4 个标签上各差 1（总 75 不变）；引用时需注明按论文 Table 3 还是 release manifest。
3. **许可**：paper **CC BY-NC-ND 4.0**；repo code **Apache-2.0** LICENSE 11,358B（GitHub API Apache-2.0；README 声明 Apache 2.0）；release v1.0.0 content pack `carla-content-packs.tar.gz` 为外部 release asset（未下载，条款需另核）；CARLA 1.0/AdditionalMaps 和 Bench2Drive evaluator/违规规则各自条款；TF++/TFv6/BridgeDrive/SimLingo/BLUE/MCL-VLA 外部 checkpoint 各自许可，未包含；snapshot 无权重/数据/PDF/图片。
4. **CPU-only 审计（2026-12-18）**：arXiv v1 abs/HTML（7 表/4 图）+项目页 HTTP 200+GitHub clone/tree/release/source；snapshot 6 根文件+`code/` 274 文件/2,777,205B；**98 Python AST/33,625 行、77 YAML safe_load（75 specs+config gates+workflow）、75 XML route parse、6 JSON、1 shell `bash -n`、manifest 75/75 route SHA-256 通过**；静态 README/RESULTS/SCORING/Dockerfile/requirements 检查通过；仓库无单元测试套件；无 `__pycache__`/`.pyc`；`test_tail2drive_contract.py` 通过且 `cpu_check_output.txt` 与测试 stdout 完全一致。
5. **未运行/阻塞**：本机无 CARLA 1.0 server/AdditionalMaps/content packs/Docker image/NVIDIA GPU/外部策略 checkpoint，数据/权重未下载，`gates`/`compile_spec`/Docker build/benchmark/渲染未运行；没有 GPU/CUDA/CARLA；不能声称复现任何分数。
6. **边界**：CARLA 1.0 闭环长尾场景基准+场景编写/评估工具，不是 planner/策略权重/教师模型；非 CARLA 0.9.16/B2D 0.0.4/fixed-rig 6V/S5 work-zone/LEAD；不改 S7/S5 路线。

---

## 4. 对 S7/S5 的判断

**S7/S5：CARLA 1.0 协作式长尾闭环基准/场景编写与 oracle 评估 watchlist，不是部署候选/教师。**
- 可借鉴：逐代冻结的稀有场景集合与“无 B2D 对应”设计；oracle 编码必须行为+场景因子（hit 行人/车辆/其他、disobeyed 分档）计分；专家可解/裸 PDM-Lite 难/twin 路线的自动门禁；YAML spec→route/scenario/twin 编译与 manifest SHA-256；route 完成度、SR、DS、HM 并列与逐场景失败分析；新镇 Town_C（CARLA 1.0）与长尾场景覆盖分类。
- 不可直接用于 S7/S5：需 CARLA 1.0+AdditionalMaps 1.0（明确不支持 0.9.x）+content packs+Docker/NVIDIA GPU，非 S7 的 CARLA 0.9.16/Bench2Drive 0.0.4/fixed-rig 6V+5 radar/LiDAR；无训练策略权重/检查点；6 策略均为外部 checkpoint 且未在 Tail2Drive 重训；无 S5 work-zone teacher/采集集成；paper CC BY-NC-ND 4.0 禁止衍生/非商用，repo Apache-2.0 仅覆盖代码但 content pack/CARLA/策略条款独立；**不改 S7 AlignDrive→SparseDriveV2→HiP-AD 顺序、SafeDriveVLA fallback 或 S5 LEAD/CaRL 教师路线。**

---

## 5. 校验

`experiments/ad_models/test_tail2drive_contract.py` 已运行通过（CPU-only；无 GPU/CUDA/CARLA/权重/数据）：
- snapshot 6 根文件+`code/` 274 文件/2,777,205B（98 Python/33,625 行；76 YAML+1 YML；75 XML route；7 MD；6 JSON；2 CSV；1 SH；1 patch；Dockerfile；.sha256；.txt；LICENSE；.gitignore；.gitattributes；.dockerignore）；排除 website/ 320/135,887,563B + docs/img/ 3/5,574,987B + expert npy 2/2,152,060B；无媒体/数据/权重/PDF；无 `__pycache__`/`.pyc`。
- 98 Python AST、77 YAML safe_load、75 XML parse、6 JSON parse、1 shell `bash -n`、75/75 route SHA-256 通过；manifest 类别/镇计数差异已断言；`cpu_check_output.txt` 与测试 stdout 完全一致。
- 事实文件：`repos/ad_models/tail2drive/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md,commits.txt,cpu_check_output.txt}`。

---

## 6. 证明了什么 / 没证明什么

### 证明

- arXiv 2612.29206v1（2026-12-17，cs.CV+cs.RO，HTML 7 表/4 图，paper CC BY-NC-ND 4.0，8 作者 valeo.ai/Sorbonne/Université Grenoble Alpes）；项目页 HTTP 200；GitHub `valeoai/tail2drive` main commit `18f9a2fa4d93c8ffab31450279c33e4a12141ca2`（2026-12-17；API 138,694KB；3 stars/0 forks；Apache-2.0；3 commits；release v1.0.0；tree 635 entries/599 blobs/146,391,815B raw；snapshot 274 文件/2,777,205B）；98 Python AST/77 YAML/75 XML/6 JSON/1 shell/manifest 75/75 SHA-256 通过；manifest 与论文类别计数差异已记录；未实测。
- 75 条路线/场景设定、10 类/12 镇、38+37 oracle、DS×SR×HM 与场景因子、coding-agent 创建/门禁、Tables 1–5 数值、许可/边界与 S7/S5 watchlist；未实测。

### 没证明

- Tail2Drive 的 CARLA 1.0+AdditionalMaps 运行、content packs 下载/安装、Docker 构建、gates/compile_spec/run_tail2drive 执行、任何策略 checkpoint 推理/分数复现、Tables 1–7/图 1–4 复现、GPU/A100/L40S/V100/H100 实测；无 B2D 0.9.16/fixed-rig6V/S5/LEAD 集成或安全认证；**未实测**。
