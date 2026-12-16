# FIDAGENT：LLM 生成 fuzz harness 的目标保真度（Autoware ROS2 自动驾驶软件栈；CC BY 4.0；paper-only 无 GitHub repo；AD software assurance watchlist）

更新：2026-12-16  
来源：arXiv **2612.19864v1**（2026-12-12；cs.SE/cs.AI；12 页/6 图/6 表；paper **CC BY 4.0**；abs 无 venue/acceptance）；作者 Md Wasiul Haque、Sagar Dasgupta、Mizanur Rahman（Dept. of Civil, Construction & Environmental Engineering, The University of Alabama）、Md Rayhanur Rahman（Dept. of Computer Science, The University of Alabama）；无 GitHub repo（检索仅无关项目）；论文 Data Availability 给出 anonymous.4open.science 复现包 URL（prompts/generated artifacts/execution logs/static analysis/audit scripts），**未下载/未核验**；snapshot 仅 4 元数据文件；无 Autoware build/LLM/fuzz/GPU/CARLA 本地运行（**未实测**）。  
结论先行：该文研究 **LLM 生成 fuzz harness 的 target fidelity**：编译成功不等于测试到目标代码，修复可能引入空实现或本地 stub 替代真实实现。**FIDAGENT** 框架把 LLM harness 生成/编译器引导修复与独立多级评估结合（source→compilation→binary provenance→runtime execution→crash attribution）。案例：**Autoware ROS 2 Humble** 自动驾驶软件栈；Clang 静态分析 185 packages/1,857 source files，发现 786 ROS interfaces 与 2,749 conditional sites；按加权 site priority s(x)=Σw_iφ_i(x)（P1≥8、P2 5–7）筛出 **740 个安全相关 target（34 packages/107 files）**；两个 open-weight LLM：**codestral:22b**（代码特化）与 **gpt-oss:20b**（推理型），pinned digests；两种 prompt：**static context**（target metadata+51 行源码窗口+明确 harness 要求）与 **metadata-only no-ctx**（5 target 字段/极简指令），另加确定性基线 scaffold（编译但不调用 target）；5 条件×740=**3,700 artifact sets（2,960 LLM）**。生成/修复：first-shot harness 用 target TU include paths/defs 做 object compilation；失败后最多 **R=3** 轮 compiler-guided repair，使用 Clang diagnostics 前12行，repair prompt 允许 minimal stubs；4,096-token budget；**object compilation 是唯一成功 oracle**，首个编译通过的 artifact 结束修复（即使没有 fuzzer entry point 或不再依赖 target）。Linking/fuzzing：通过后链接进 fuzz binary（**排除 Autoware object files/libraries**，故 linked binary 中 native Autoware 代码只能来自 headers），clang++14 + ASan+UBSan，libFuzzer 60s/linked harness。**Target-fidelity audit 六关**：G1 completeness（非空有效 libFuzzer entry point）、G2 compilation、G3 linkage、G4 presence（DWARF line tables 显示 target source file ft 向 binary 贡献机器码）、G5 execution（固定 seed/empty corpus 重跑显示 ft 中定义函数被覆盖）、G6 crash attribution（sanitizer stack 归因 workspace/harness/neither；workspace frame 只是候选需 triage，不等于确认 target 缺陷）；L1 file presence（G4）、L2 file execution（G5）、L3 function execution，L4 condition coverage 不在范围；指标 fidelity ratio `Φ=ΣG1..G5/linked harnesses`、vacuous-success rate `V`=成功编译最终 harness 中空文件比例、repair shift `Δφ`；source lexical provenance 检查 workspace headers/reopened target namespaces/local target function definitions/stub markers；人工抽检 6 个 flagged linked harness 均含本地 target 定义。结果（论文，未实测）：**RQ1 first-shot** 2,960 个中 **701 编译、2,259 失败**（依赖问题主导；missing ROS/Autoware deps）；first-shot 编译高估可用性：reasoning model+static context 的 473 个已记录成功中 **237 个为空文件**（输出截断）；static context 把 reasoning model 非空 first-shot 编译从 **69 提到 236**，但也会复制 target 实现而非调用。**RQ2 repair**：编译数 **701→1,575**，但其中 **654 个为空**（vacuous success）；非空修复越来越倾向本地定义 target、减少 Autoware includes（**stub convergence**）；linking 前测得 **72% local-definition rate**。**RQ3 target execution/crashes**：对 **652 个 linked LLM harnesses** +740 baseline 评估 G4–G6：**仅 2 个 linked LLM harness 含 target-file code（G4），仅 1 个执行 target-file code（G5），Φ=1/652≈0.15%**（Frenet-planner harness 达到 L3 执行 calculateLengthsAndYaws 但本地定义 input types 把点固定在原点仅点数受 fuzz 控制；YabLoc harness 过 G4 不过 G5，因在 float-vector 转换中先 crash）；reasoning model **289 个 linked static-context harnesses 无一含 Autoware code**（平均 188 coverage features 但 binary 无 Autoware code）；workflow 记录 **615 个 linked harness crash-free/disconfirmed** 缺乏依据（仅1个执行 target-file code）；166 个原始运行空 log；168/652 重跑进程 sanitizer 启动失败；**37 个原始 crash/57 个重跑 crash 均无 Autoware frame（G6）**，主要来自生成 harness/UB/OOM；复制 target code（如 applyMaxVelocity 边界检查）可产生原实现不可达的误导 crash；空非 void stub 可触发 UBSan crash 并被误归给未链接 target。有效性问题：内部（截断致空 first-shot；修复日志缺失；linking 排除 Autoware libs 偏好自包含替代；固定 seed/ASLR 关闭；lexical provenance 可能误分；DWARF/coverage 只证 file presence/execution 非 condition coverage/真实输入）、外部（单一 Autoware revision、两个本地模型、特定 prompts、4,096-token budget、≤3 修复轮；公共 Autoware 可能在训练数据；其他工具链需可比 instrumentation）、结论（描述性、启发式选 target、无统计声明）。**S7/S5 AD 软件保证/agentic testing watchlist**（非 AD planner/CARLA 环境/S7 fixed-rig6V/S5 teacher；不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线）。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **Are We Testing the Target or the Stub? A Study of LLM-Generated Fuzz Harnesses for Autonomous Driving Software Stack** |
| arXiv/状态 | **2612.19864v1**（2026-12-12；cs.SE/cs.AI；12页/6图/6表；paper CC BY 4.0；无 venue/acceptance） |
| 作者/单位 | Md Wasiul Haque、Sagar Dasgupta、Mizanur Rahman（Civil, Construction & Environmental Engineering, Univ. Alabama）；Md Rayhanur Rahman（Computer Science, Univ. Alabama） |
| 代码/数据 | **paper-only**：无 GitHub repo；论文 Data Availability 给 anonymous.4open.science replication package URL，未下载/未核验；无代码/权重/数据 |
| 依赖/运行 | Autoware ROS2 Humble、Clang static analysis、clang++14 ASan+UBSan、libFuzzer60s、DWARF、codestral:22b/gpt-oss:20b；无本地 build/LLM/GPU/CARLA |

---

## 2. 方法/结果（论文，未实测）

- **方法/协议**：见上（FIDAGENT 生成/修复+六关 G1–G6 审计、740 targets×5 conditions=3,700 artifacts、2,960 LLM、R=3 修复、60s libFuzzer、linking 排除 Autoware libs、L1–L3 target fidelity）。
- **结果表**：

| 结果（论文，未实测） | 数值/内容 | 说明 |
|---|---|---|
| RQ1 first-shot | 2,960 中 **701 compile / 2,259 fail**；reasoning+static context 473 成功中 **237 空文件**（截断）；static context 非空 first-shot 69→236 | 依赖问题主导失败；编译高估可用性 |
| RQ2 repair | 编译 **701→1,575**，其中 **654 空**（vacuous success）；**72% local-definition rate** before linking；stub convergence | 修复增编译但引入空/stub 替代 |
| RQ3 target fidelity/crashes | **652 linked LLM harnesses：仅 2 含 target-file code(G4)、仅 1 执行(G5)，Φ=1/652≈0.15%**；reasoning 289 linked static-context 无一含 Autoware code（平均188 features）；615 crash-free disconfirmations 无依据；166 空 log/168 reexec startup failures；37/57 crashes 无 Autoware frame | Frenet-planner 达 L3 但输入被 stub；YabLoc G4 非 G5；copy target code/stub 可误导 crash |
| 威胁/局限 | 单一 Autoware revision/2本地模型/特定 prompts/4,096 tokens/≤3轮；linking 排除 Autoware libs；lexical provenance 可误分；DWARF/coverage 非 condition coverage/真实输入；描述性无统计声明 | 无 GitHub repo；anonymous replication package 未下载 |

---

## 3. 代码级审计/许可/边界

1. **可用性**：无 GitHub repo；GitHub 检索 FIDAGENT/title 无相关结果（仅无关 Wallace-Best/best）；论文 Data Availability anonymous.4open.science 复现包 URL 未下载/未核验；snapshot 仅4元数据文件；`test_fidagent_contract.py` 通过；无 build/LLM/fuzz/GPU/CARLA。
2. **许可**：paper **CC BY 4.0**；无公开 GitHub 代码/权重/数据许可；Autoware/ROS2/codestral:22b/gpt-oss:20b 条款独立。
3. **边界**：Autoware ROS2 软件栈 fuzz-harness 目标保真度研究，非 AD planner/模型/CARLA 环境/S7 fixed-rig6V/6×2/B2D0.0.4/S5 work-zone/LEAD；单一 Autoware revision/2本地模型/特定 prompts/4,096 tokens/3轮描述性案例；无代码/权重/数据。

---

## 4. 对 S7/S5 的判断

**S7/S5：AD 软件保证/agentic testing watchlist，不是部署候选/教师。**
- 可借鉴：① G1–G6 目标保真度门槛（非空入口/编译/链接/DWARF target-file presence/运行 target-file execution/sanitizer crash attribution）；② vacuous success 与 stub convergence 两类失败模式及 repair shift 度量；③ compile/link/runtime/crash 证据分离与人工抽检；④ 对 LLM 生成测试/工具链保持怀疑、以独立证据验证 target 是否真正执行；⑤ 明确单 revision/模型/prompt/budget/排除库的 validity threats。
- 不可直接用于 S7/S5：软件测试方法学非 planner/动作/CARLA0.9.16 闭环；无代码 repo；anonymous replication 未下载；无 fixed-rig6V/雷达/6×2/B2D/S5 work-zone/LEAD；**不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线**。

---

## 5. CPU-only 校验

`experiments/ad_models/test_fidagent_contract.py` 已运行通过（读 snapshot/论文/PDF/HTML/GitHub API 元数据事实，CPU only，无 GPU/CARLA/数据集/权重）：

```text
OK: FIDAGENT paper-only metadata/license contract check (CPU only).
  arXiv 2612.19864v1 (2026-12-12, cs.SE/cs.AI, 12 pages/6 figures/6 tables; CC BY 4.0; University of Alabama; no venue)
  paper-only: no GitHub repo; anonymous.4open.science replication package URL not downloaded/verified; snapshot 4 files; no code/weights/data; no GPU/CARLA
  method: FIDAGENT target-fidelity-centered evaluation of LLM fuzz harness generation+compiler-guided repair on Autoware ROS2 Humble; static analysis185 pkgs/1,857 files/786 ROS interfaces/2,749 conditional sites ->740 targets in34 pkgs/107 files; codestral:22b+gpt-oss:20b × static-context/no-ctx + deterministic baseline =3,700 artifact sets (2,960 LLM); R=3 repair rounds/4,096-token budget; clang++14 ASan+UBSan libFuzzer60s; linking excludes Autoware libs; six gates G1-G6 (completeness/compile/link/DWARF target-file presence/runtime target-file execution/sanitizer crash attribution), L1-L3
  results (paper): first-shot 701/2,960 compile/2,259 fail; 237/473 reasoning static-context successes empty from truncation; repair raises compiling 701→1,575 but654 empty vacuous success; stub convergence72% local-definition before linking; 652 linked LLM harnesses only two contain target-file code, one executes it Phi=1/652~0.15%; reasoning289 linked static-context none contains Autoware code (188 coverage features avg); 615 crash-free disconfirmations unsubstantiated; 166 empty logs/168 reexec startup failures; 37 original/57 reexec crashes none has Autoware frame; threats single revision/two models/specific prompts/4,096 tokens/3 rounds/linking excludes libs/descriptive no statistical claims
  caveats AD software assurance/agentic testing on Autoware ROS2 stack, not AD planner/CARLA environment/fixed-rig6V/6x2/B2D0.0.4/S5 work-zone/LEAD; no code repo; anonymous replication not downloaded; watchlist; not S7/S5; 未实测
```

事实文件：`repos/ad_models/fidagent/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md}`。

---

## 6. 证明了什么 / 没证明什么

### 证明

- arXiv 2612.19864v1、cs.SE/cs.AI、12页/6图/6表、CC BY4.0、作者/单位、无 venue；
- 无 GitHub repo；anonymous replication package URL 未下载/未核验；无代码/权重/数据；
- 方法/结果/威胁与无 CARLA/S7/S5 边界。

### 没证明

- GitHub repo/anonymous replication package 可复现、Autoware build/LLM harness generation/repair/clang14 ASan+UBSan/libFuzzer 复现、目标保真度结果复现、GPU/时间、S7/S5 迁移；未实测。

---

## 7. 参考

- <https://arxiv.org/abs/2612.19864>
- <https://arxiv.org/pdf/2612.19864v1>
- `repos/ad_models/fidagent/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md}`
- `experiments/ad_models/test_fidagent_contract.py`
