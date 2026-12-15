# OverDrive：VLM 驾驶程序流式服务优化与轨迹新鲜度调度（Apache-2.0 代码，489 files，CPU core pytest 19/19 通过；单帧 1.5–1.9×/超 FlashDrive 1.20×，新鲜度 ≤3%→49–63%；CARLA 0.9.15 MindDrive 过期轨迹 DS 79→60；非 planner/非 S7 6V/S5，serving watchlist）

更新：2026-12-16  
来源：arXiv **2612.13518v1**（2026-12-08，17 页含参考文献与 2 页 proof appendix，17 图/4 表；cs.LG 主类，交叉 cs.DC/cs.RO；paper **arXiv nonexclusive-distrib 1.0**；无 venue/录用声明）、论文 PDF/abs、GitHub **`jzstark/OverDrive-Serving`**（**Apache-2.0**，commit `04c547f1340378baaf5d73b31b051a353199381f47fa3be69bd29e4ee0096867`，2026-12-08T15:03:38Z "Initial public release"，489 files/10,976,031 bytes）静态/代码级审计 + snapshot 内 **CPU-only pytest 19 passed**。未下载模型权重/数据集/CARLA 资产；无 GPU/CARLA/vLLM/TensorRT-LLM/SGLang 运行；运行期加速/新鲜度/CARLA 结果均为论文报告（**未实测**；仅 19 个 core CPU tests 实测）。  
结论先行：OverDrive 是面向**已有 VLM 驾驶程序**的**程序级 serving 优化/搜索与在线帧调度系统**（不是规划器/模型）：用统一声明语言描述程序 scopes（deployment/stream/frame/request/question/token）、values/stages/effects/states/future readers/observable outputs；`analyzer.py` 由声明自动推导可删除未用纯输出、hoist/reuse 不变量 stage、保留未来状态写者及产生 ancestry、在 effects 不完整/状态冲突时阻止复用、guarded initialization/prefix reuse 等决策；backend 声明真实可实现的工具配置与 ops（`run` 或拆分 `ingest/generate/advance`）；`search.py` 在开发输入上按组做结构引导搜索并冻结 shortlist；`qualifier.py` 在未见输入上用有限总体超几何上界（shortlist Bonferroni 校正）在 fidelity budget α 下筛最快候选；`planner.py` 根据阶段成本、相机周期 T、age budget B 选择 **every-m（m=1,2,4,8,16）/ ingestion-first / latest-ready** 服务计划，并拒绝跳过 Keep/history stage 或丢历史更新的计划；`executor.py` 每帧单 live lease（ingest→generate→advance 恰好一次），`runtime.py` 记录 source/publish 时间戳，`delivery.py` 用程序/spec、权重、backend 源码/build、已安装引擎模块哈希固定身份。论文在 **RTX 4090 24GiB** 上评测 5 个程序：**SimLingo**（单前视 CARLA agent direct/description 模式，记录 Town05 CARLA capture，PyTorchGraph，exact-output gate）、**MindDrive**（上游六相机 CARLA/Bench2Drive agent，时间记忆+两语言专家，PyTorchStream，Docker/CARLA 0.9.15，1% normalized RMS 轨迹 gate，20Hz capture stride 4=200ms）、**Impromptu**（Qwen2.5-VL-3B/Impromptu-VLA nuScenes 前视 171 JPEGs，vLLM/TensorRT-LLM/SGLang，63 个固定格式 token 前移 prefill，0.5m 平均偏差 gate）、**SafeAuto**（Video-LLaVA/BDD-X 视频 clip，每请求 3 问，PyTorch，exact answers；FP4 偏差过多）、**Alpamayo**（NVIDIA Alpamayo-1.5-10B 经 FlashDrive expert，四相机四帧窗口/流式 KV/diffusion action head，PhysicalAI-AV clips，相同文本+max XY≤5cm gate）。结果：单帧 **1.5–1.9×**（四个原程序），Alpamayo 超 FlashDrive expert **1.20×**（FlashDrive 本身比原 Alpamayo 快 4.3×；full benchmark 89/89 输出相同），流式每输入 **1.6–2.4×**；Impromptu Table2：tuned vLLM n-gram **849→499ms（1.70×）**、TensorRT-LLM 1.2.1 **1268→521ms（2.44×）**，171 图轨迹均在原模型 0.5m 内；新鲜度：abstract 声称 age-budget coverage 从**至多 3%→49–63%**，§7.3 称负载下比丢 stale frame 高 **11–24 个百分点**且每条轨迹与 full-history 处理一致（MindDrive 300ms budget：原程序从不满足；优化后 full call 167ms+history update 110ms；200ms 每帧 64–67%；150ms 每帧仅 2–3%，丢 stale 37–40% 但改轨迹，OverDrive 每帧更新历史+追上时生成达 **55–63%**；Alpamayo 5Hz 每帧 ≤1% 满足；400ms 每两帧生成高 11–13 点并复现全部 90 条 full-history 轨迹；500ms ingestion-first 高 15–24 点、轨迹变化≤2.03cm）；**CARLA 过期轨迹动机实验**：MindDrive 六条 Bench2Drive 路线，trajectory age 0→500ms 使 mean driving score **79→60**、总碰撞 **2→5**（单次 stale-age sweep，不是 OverDrive 完整闭环 DS 评测）；搜索/开销：SafeAuto 声明空间 5.69×10^18 配置，full-space 搜索 **9.2h**，小配置集 <19min；Table4 OverDrive 1074ms 初始/1057/1136ms cold starts vs greedy 1740/1696/—、SMAC 1657/1700/1604ms（200 queries, 14h cap, 32 dev inputs），三次均比最佳 baseline 快 **29–38%**，同 query cap/fidelity 比最佳 SMAC **1.41×**；107 个未见输入 α=2.5%/5% 交付 1136/1057ms vs SMAC 1604ms；在线 dispatch 额外 **11–417µs/frame**；论文称 core 1,894 行 Python、backend glue 60–216 行/引擎、entry code 39–235 行/程序、5 份描述 4–7 stages/≤10 values/149–345 行 JSON。**代码级审计**：repo root **Apache-2.0**；489 files/10.98MB；core `overdrive/pyproject.toml` Python≥3.8 **零第三方依赖**（含 analyzer/space/structure/evaluator/qualifier/planner/runtime/executor/delivery/worker/CLI/backends vllm,sglang,pytorch,pytorch_graph,pytorch_stream,flashdrive/tools）；harness core Python≥3.11 依赖 avh-sdk/pyarrow/duckdb/pandas/pyyaml（本地未安装/未跑）；harness SDK Python≥3.8 零依赖；snapshot 保存 65 个核心/文档/适配器/测试/描述文件 + tree/commits；在 snapshot `code/overdrive` 跑 `pytest tests/test_core.py` **19 passed in 18.00s**（CPU-only，fake backends/确定性 optimizer 流程，无 GPU/CARLA/权重）。**边界/风险**：serving 层非 planner；每个程序需 spec+entry binding+独立引擎/模型环境与上游权重；论文用 RTX 4090 24GiB 非 3090；示例/容器有硬编码 `/home/stark/...` 与绝对 Docker mount 需重绑；CARLA 仅上游 SimLingo 记录 Town05 capture + MindDrive Bench2Drive/CARLA 0.9.15，**非 CARLA 0.9.16/S7 fixed-rig 6V+radar/LiDAR**；fidelity 保证依赖声明的 `effects_complete`/`deviates` 阈值和抽样/qualified 未见输入总体，不等于安全认证；no S5 work-zone/教师；**S7/SafeDriveVLA serving freshness/latency 优化 watchlist**（age-budget coverage、history-preserving 调度、keep/history 约束、delivery identity、有限总体 fidelity 资格认证；CARLA stale-plan DS 79→60/碰撞 2→5 有直接警示），但不改 S7 6V 顺序/SafeDriveVLA fallback。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **OverDrive: Fast and Fresh Serving of Vision-Language Driving Programs on Camera Streams** |
| arXiv/状态 | **2612.13518v1**（2026-12-08；17 页含参考文献与 2 页 proof appendix；17 图/4 表；cs.LG 主类，交叉 cs.DC/cs.RO）；paper **arXiv nonexclusive-distrib 1.0**；无 venue/录用声明 |
| 作者/单位 | Jianxin Zhao、Mohammad Khoshkdahan、Jiawen Meng、Lei Wan、Alexey Vinel（Karlsruhe Institute of Technology, Germany）；Jon Crowcroft（University of Cambridge, UK） |
| 代码 | **Apache-2.0**：GitHub **`jzstark/OverDrive-Serving`** commit `04c547f1340378baaf5d73b31b051a353199381f47fa3be69bd29e4ee0096867`（2026-12-08T15:03:38Z，489 files/10,976,031 bytes；snapshot 65 文件 + repo_tree + commits + cpu_test_output） |
| 权重/数据 | **无 OverDrive 自身权重**；上游 SimLingo/MindDrive/Impromptu/SafeAuto/Alpamayo 权重、nuScenes/BDD-X/PhysicalAI-AV/Bench2Drive/CARLA 资产未下载 |

---

## 2. 方法/系统契约

- **声明/分析**：spec 声明 scopes/stages/reads/writes/outputs/effects/effects_complete/states/future_readers/observable_outputs；binding 提供 frame→request、output→trajectory、`deviates`。`analyzer.py` 校验 scope/alias/value 环与 effect 完整性；产生 delete unused pure outputs、hoist/reuse invariant stages、retain future-state writer ancestry、blocked unsafe reuse、guarded init/prefix reuse、optional output work 决策。
- **搜索/资格**：`space.py`/`structure.py` 合并分析决策与 backend 工具设置；`search.py` 在开发输入上按组搜索、记录失败、冻结最快 shortlist；`qualifier.py` 在未见输入上以有限总体超几何 UCB（shortlist Bonferroni β/len(shortlist)）在 α 内交付最快候选；不满足则回退原程序。
- **计划/运行**：`planner.py` 候选 every-m（m=1,2,4,8,16）/ingestion-first（需 split ops）/latest-ready；有 Keep/history 时拒绝丢帧/跳过；按 arrival、CPU prepare 并行、GPU call 成本模拟并选择 coverage 最高且 CPU/GPU 跟得上的计划。`executor.py` 保证每 ingest 一次 advance 且单 live lease；`runtime.py` 记录 source/publish 时间戳；`delivery.py` 校验 program/spec、weights、backend source/build、installed modules 哈希；`worker.py` 用 JSON-lines `OD:` 协议在程序自身 Python/容器环境运行。
- **Backend/tools**：vLLM（bf16/fp8、template prefill、n-gram spec、window）、SGLang（bf16/fp8、template）、PyTorch（per-layer NF4/FP4、scales hoist、static/graph decode、prefix KV、feature reuse）、PyTorchGraph（unused head、fused LoRA、packed QKV/gate-up、position cache、CUDA graph/compile/KV）、PyTorchStream（fp16/compile/init guard/workers，split history update/trajectory）、FlashDrive。

---

## 3. 论文结果与代码级审计

| 领域 | 结果 | 备注 |
|---|---|---|
| 单帧/流式加速 | 四原程序 **1.5–1.9×**；Alpamayo 超 FlashDrive expert **1.20×**；流式 **1.6–2.4×** | FlashDrive 比原 Alpamayo 快 4.3×；89/89 paired 输出一致 |
| Impromptu engines（171 图） | tuned vLLM n-gram **849→499ms（1.70×）**；TensorRT-LLM **1268→521ms（2.44×）** | 171 图轨迹均在原模型 0.5m 内 |
| 新鲜度 | abstract **≤3%→49–63%**；负载下比丢 stale 高 11–24 点且轨迹与 full-history 一致 | MindDrive 150ms 每帧 2–3%/丢 stale 37–40% 改轨迹/OverDrive 55–63%；Alpamayo 400ms 复现全部 90 条轨迹，500ms 变化≤2.03cm |
| CARLA 过期轨迹动机 | MindDrive 六条 Bench2Drive 路线 age 0→500ms：mean DS **79→60**，碰撞 **2→5** | 单次动机 sweep，不是 OverDrive 闭环 DS 复现 |
| SafeAuto 搜索（Table4） | OverDrive 1074/1057/1136ms vs greedy 1740/1696/—、SMAC 1657/1700/1604ms | 200 queries/14h/32 dev inputs；比最佳 baseline 快 29–38%，比 SMAC 1.41× |
| 搜索/开销 | SafeAuto 5.69×10^18 配置 9.2h；小配置 <19min；在线 dispatch 11–417µs/frame | 论文 core 1,894 行 Python；glue 60–216 行；entry 39–235 行 |

- **代码审计**：489 files/10,976,031 bytes，Apache-2.0；core Python≥3.8 零三方依赖，harness core Python≥3.11 依赖 avh-sdk/pyarrow/duckdb/pandas/pyyaml（未安装/未跑）；snapshot 65 文件；`pytest tests/test_core.py` **19 passed in 18.00s**（CPU-only）。REPRODUCING 称 `make check` 37 项（含 `scripts/streaming/test_frame_program.py`）；本审计仅运行 test_core 19 项。
- **代码观察**：analyzer 阻止未知 effects reuse/保留 future-state writer ancestry；planner 拒绝 latest-ready/history-drop 与 Keep-skip；qualifier UCB 保守；executor 强制单 lease/每 ingest 一次 advance；delivery 哈希身份；examples/container 硬编码 `/home/stark` 与绝对 mount；tests 只 import fake VLLM metadata、不 import 引擎。
- **局限**：非 planner；每个程序独立环境/权重（vLLM 0.10.0/torch2.7.1；TensorRT-LLM 1.2.1/py3.12/torch2.9.1+cu130；SimLingo torch2.2.0/FA2 2.7.0/CARLA0.9.15；MindDrive Docker/CARLA0.9.15/mmcv/CUDA ext；SafeAuto torch2.0.1+cu118/bnb0.41；Alpamayo FlashDrive cu128/torch2.9.1）；论文 RTX 4090 24GiB 非 3090；CARLA 仅上游 SimLingo 记录 Town05+MindDrive B2D/CARLA0.9.15，非 CARLA 0.9.16/S7 fixed-rig 6V+radar/LiDAR；fidelity 依赖声明 effects/`deviates` 阈值/抽样总体；无安全认证、无 S5。

---

## 4. 对 S7/S5 的判断

**S7：serving freshness/latency 优化 watchlist，不是部署候选/非 planner。**
- 可借鉴：① **age-budget coverage** 指标与 stale trajectory 安全警示（MindDrive 0→500ms DS 79→60、碰撞 2→5）；② **every-m / ingestion-first / latest-ready** 调度与 Keep/history 防护（S7 异步 remote backend/超时 stale action 设计）；③ 有限总体 UCB fidelity 资格认证、delivery 身份哈希/隔离 lease；④ Impromptu vLLM/TensorRT-LLM 加速手段（template prefill/FP8/spec decode）对 SafeDriveVLA/Orion-Lite serving 的参考。
- 不可直接用于 S7：无 S7 fixed-rig 6V 1600×900+LiDAR/radar 适配；CARLA 仅上游 SimLingo/MindDrive CARLA 0.9.15（非 0.9.16/S7）；需要上游 checkpoint/权重和独立 GPU 环境（本地未装/未下载）；RTX 4090 测量非 3090；**不改 AlignDrive→SparseDriveV2→HiP-AD 顺序或 SafeDriveVLA fallback**。
- **S5**：无 S5 work-zone/LEAD 场景语义/教师证据；MindDrive stale-plan 实验是通用 Bench2Drive 路线。

---

## 5. CPU-only 校验

`experiments/ad_models/test_overdrive_contract.py` 已运行通过（读 snapshot/论文/代码事实 + CPU core pytest 记录，CPU only）：

```text
OK: OverDrive paper/repo/core-contract check (CPU only).
  arXiv 2612.13518v1 (2026-12-08, 17 pages/17 figures/4 tables, cs.LG; arXiv nonexclusive-distrib 1.0; no venue; KIT/Cambridge)
  code Apache-2.0: jzstark/OverDrive-Serving commit 04c547f... (2026-12-08, 489 files/10,976,031 bytes); snapshot 65 files + tree + CPU test
  core pytest overdrive/tests/test_core.py: 19 passed in 18.00s (CPU only); core Python>=3.8 zero third-party deps
  serving/search/runtime for 5 VLM driving programs (SimLingo/MindDrive/Impromptu/SafeAuto/Alpamayo) on one RTX 4090; per-program envs/checkpoints not downloaded
  single-frame 1.5-1.9x / 1.20x over FlashDrive / streams 1.6-2.4x; Impromptu vLLM 849->499ms, TRT 1268->521ms; freshness <=3%->49-63%
  CARLA stale-plan motivation: MindDrive six B2D routes age 0->500ms DS 79->60, collisions 2->5; CARLA 0.9.15 upstream, not S7 6V+radar/S5
  not planner; no S7 fixed-rig 6V+radar/CARLA0.9.16 integration; serving-freshness watchlist; 未实测 (except 19 CPU core tests)
```

事实/代码文件：`repos/ad_models/overdrive/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md,commits.txt,repo_tree.txt,cpu_test_output.txt,code/...}`。

---

## 6. 证明了什么 / 没证明什么

### 证明

- arXiv 2612.13518v1、17 页/17 图/4 表、cs.LG/KIT/Cambridge、无 venue、paper arXiv nonexclusive-distrib 1.0；
- GitHub repo commit 04c547f、Apache-2.0、489 files/10.98MB、65-file snapshot、core Python≥3.8 零依赖、CPU core tests 19/19 passed；
- 5 个驾驶程序声明/绑定/后端、1.5–1.9×/1.20× FlashDrive/1.6–2.4× 流式、Impromptu vLLM/TensorRT 配对、freshness 3%→49–63%、CARLA stale DS 79→60、搜索 9.2h/1.41×、在线 dispatch 11–417µs/frame 等论文结果；
- 非 S7 fixed-rig 6V+radar/CARLA0.9.16/S5、无模型权重下载/无 GPU/CARLA 运行的边界。

### 没证明

- 权重复现/完整 37 项 `make check`/GPU/CARLA 端到端服务；S7 fixed-rig 6V+radar/SafeDriveVLA 适配；3090 延迟/新鲜度；S5 迁移；未实测（除 19 个 CPU core tests）。

---

## 7. 参考

- <https://arxiv.org/abs/2612.13518>
- <https://github.com/jzstark/OverDrive-Serving>
- `repos/ad_models/overdrive/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md,code/...}`
- `experiments/ad_models/test_overdrive_contract.py`
