# KART（KAIST Cho Chun Shik Graduate School of Mobility；冻结 Alpamayo 2 Edge 的相机 rig 迁移低秩 KV-cache adapter：rank-32 低秩 K/V 修正 + rig 向量 FiLM，4.13M 参数/0.16% 模型，从模拟器渲染/闭环状态与模型自身 best-of-N 样本训练；跨 rig 场景分 car 0.953→van 0.904/bus 0.698/truck 0.775，truck test 0.670→0.732、bus test 0.657→0.710、truck ADE 4.07→2.56 (−37%)；paper arXiv nonexclusive-distrib 1.0；无公开代码/权重 repo（论文称 Code and adapter weights will be released），snapshot 4 metadata files only；S7/S5 rig-transfer/KV-adapter watchlist）

更新：2026-12-18  
来源：arXiv **2612.28003v1**（提交 2026-12-17；cs.CV 主类+cs.RO；comments **8 pages/7 figures/4 tables**；无 journal ref；HTML **4 表/7 图**；PDF 未下载、页数未本地核验；paper **arXiv nonexclusive-distrib 1.0**）；2 作者 HyunSeo Jang（hsjang@kaist.ac.kr）、Seung-Hyun Kong（skong@kaist.ac.kr，通讯作者），Cho Chun Shik Graduate School of Mobility, Korea Advanced Institute of Science and Technology (KAIST), Daejeon, Republic of Korea；**无项目页/代码 URL**；论文 Section V-A 称 **Code and adapter weights will be released**；2026-12-18 GitHub 精确标题/作者搜索 **total_count 0**；仅外部链接 AlpaSim、Alpamayo 2 Edge (HF)、PhysicalAI-AV、TruckDrive；snapshot **4 元数据文件**（无 `code/`、无 `cpu_check_output.txt`）；无代码/权重/数据/PDF 下载。

结论先行：端到端驾驶 VLA 换到另一辆车时，相机 rig（安装位置/视角）变化会导致严重闭环退化：论文把已发布 **Alpamayo 2 Edge (A2E)** 放到 AlpaSim 神经重建仿真器中，仅移动 6 个相机挂载点，**scene score 从 car 0.953 掉到 van 0.904、truck 0.775、bus 0.698**，at-fault 碰撞率从 0.030 升到 0.198/0.267。图像重投影（warp 回训练视角）与全动作专家/action-expert SFT 都不能恢复闭环分数（SFT 甚至 0.751、越野率升至 0.129；Das et al. adapt/FVS 也失败/0.578）。**KART** 不改基座权重，只给冻结动作专家读取的每层 cached keys/values 加一个低秩修正：`X~_l = X_l + [(X_l A_l) ⊙ (1+γ_l(c)) + β_l(c)] B_l`，其中 `A_l∈R^{D×r}`,`B_l∈R^{r×D}`（K/V 分开，rank `r=32`），`c∈R^4` 是前宽相机相对乘用车安装的偏移+下俯仰，经 2 层 MLP 生成 FiLM `γ_l,β_l∈R^r`；`B_l` 和 MLP 输出层零初始化使未训练 adapter 为恒等；**4.13M 参数（0.16% 模型）**，一次计算并就地加进 cache（兼容 captured CUDA graph），RTX PRO 6000 上 4.2ms/307ms、RTX 5080 加速调用 +2.8%。没有目标车记录也可训练：在 150 个训练场景中用模拟器把相机渲染到目标 rig 得 **1,717 rendered states**（truck、乘用车抬高 0.8m、truck 前视下俯 6° 三种 rig）+ 用已发布模型在目标 rig 闭环行驶得 **962 closed-loop states**；加 800 条 TruckDrive 记录共 **3,479 states**；1 epoch AdamW lr 3e-4、每 state 8 噪声样本、单 RTX PRO 6000 26 分钟；目标用**模型自身在模拟器中的 best-of-N 样本**（而非记录轨迹/参考路径；记录轨迹会学到 0.705/更差）。结果：加 truck 记录后 KART **truck validation 0.827 (+0.052)** vs released 0.775、at-fault 碰撞 0.119→0.059、TruckDrive ADE 4.07→2.56（−37%）、disjoint 4.67→2.69（−42%）；仅用模拟（无 truck 记录）0.821 (+0.046)、ADE 3.62；truck test scenes 0.670→0.732 (+0.062)、碰撞 0.144→0.096、恢复 27% 与乘用车 rig 差距；未见过的 bus validation 0.698→0.803 (+0.105)、bus test 0.657→0.710 (+0.054)、恢复 22%；真实乘用车 ADE 1.99→1.78（−0.21；摘要/结论另称仅模拟随机 rig 训练降 14%）。局限：只模拟相机安装位置，车身/动力学/盲区/控制器仍为乘用车；truck 动力学测试无显著变化；神经渲染在非记录视角退化；真实 truck 高速记录 ADE 2.56 仍高于恒速基线 2.31；乘用车 rig 上 adapter 反降 0.025；低速前碰/过早转弯仍存在；验证大多单次运行；推理链固定 nominal token；仅单一 VLA/单一模拟器；迁移到其他 VLA 未验证。**代码和 adapter 权重尚未发布、无 LICENSE/权重/数据**；paper arXiv nonexclusive-distrib 1.0。**S7/S5：相机 rig 迁移/低秩 KV-adapter watchlist；论文-only、Alpamayo 2 Edge+AlpaSim 特定，不是策略/教师，不改 AlignDrive→SparseDriveV2→HiP-AD 顺序、SafeDriveVLA fallback 或 S5 LEAD/CaRL 教师路线。**

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **KART: Key-Value Adapter for Rig Transfer to Generalize a Driving VLA Across Vehicle Platforms** |
| arXiv/状态 | **2612.28003v1**（2026-12-17；cs.CV+cs.RO；comments 8 pages/7 figures/4 tables；无 journal ref；HTML **4 表/7 图**；PDF 未下载；paper **arXiv nonexclusive-distrib 1.0**） |
| 作者/单位 | HyunSeo Jang（hsjang@kaist.ac.kr）、Seung-Hyun Kong（skong@kaist.ac.kr，通讯）；Cho Chun Shik Graduate School of Mobility, KAIST, Daejeon, Republic of Korea |
| 项目/代码/许可 | 无论文项目页/代码 URL；论文称 Code and adapter weights will be released；GitHub 精确标题/作者搜索 0 匹配（2026-12-18）；无公开 repo/commit/LICENSE/权重；paper arXiv nonexclusive-distrib 1.0；外部 AlpaSim/Alpamayo 2 Edge HF/PhysicalAI-AV/TruckDrive/in-house recordings 各自条款；snapshot **4 元数据文件**（无 code/、无 cpu_check_output.txt） |
| 方法/评测 | 冻结 Alpamayo 2 Edge（6 相机/22 帧/2s+20 ego poses@10Hz+导航文本；28 层 VLM+0.2B action expert；64 组 accel/curvature 经 10 步 flow matching→unicycle 6.4s；KV cache 是图像到轨迹唯一路径）；AlpaSim 闭环仅移动 6 相机（front wide x,z：car 1.9/1.3、van 2.6/2.0、bus 8.3/2.6、truck 5.0/3.0 m）；KART low-rank KV adapter rank32（4.13M/0.16%）+ rig FiLM（c∈R^4）+ 零初始化；无目标记录训练：150 场景 1,717 rendered states（3 rigs）+962 closed-loop truck states+可选 800 TruckDrive=3,479 states；best-of-N 模型自身样本；1 epoch AdamW lr3e-4/8 噪声样本/26min RTX PRO 6000；101 val/157 test scenes、TruckDrive 451 train/255 eval/875 instants/209 disjoint、in-house passenger 1,717 instants/27 seq；950×540；reasoning 固定 nominal token |

---

## 2. 方法/结果（论文 HTML v1，**未实测**）

- **A2E 结构/评测协议**：A2E 接 6 相机（front wide、front telephoto、2 cross、2 rear）最近 2s 的 22 帧、20 个历史 ego 位姿（10Hz）、导航指令；VLM 生成短 CoC 推理或 `<NOMINAL>`；0.2B 动作专家同深度、10 个 Euler flow-matching steps 生成 64 对加速度/曲率，unicycle 积分 6.4s；每层动作专家读 LM 缓存的 keys/values；KV cache 是相机图像到轨迹唯一通路。AlpaSim 神经重建仿真器闭环回放 PhysicalAI-AV：渲染模拟位姿图像→政策轨迹→MPC 跟踪→回放其他交通；每个 rig 通过移动 6 相机到平台挂载假设（仅前宽 x 后轴前距离/z 离地高度）：car (1.9,1.3)、van (2.6,2.0)、bus (8.3,2.6)、truck (5.0,3.0)m；内参、车身、动力学、控制器不变；每请求 0.2s 后交付轨迹；每个验证 101 场景、测试 157 场景；TruckDrive 真实重型卡车记录 451 训练场景、255 eval 场景/875 instants（209 disjoint；前视 60° FOV vs 120°）；in-house 真实乘用车 1,717 instants/27 sequences；推理链固定 nominal token；验证大多 1 run、测试 3 seeds。
- **KART adapter**：`X_l ∈ R^{S×D}`（D=1024）为第 l 层缓存 keys/values；rig `c∈R^4` = 前宽相机相对乘用车安装偏移+下俯仰；`X~_l = X_l + [(X_l A_l) ⊙ (1 + γ_l(c)) + β_l(c)] B_l`；`A_l∈R^{D×r}, B_l∈R^{r×D}` 对 keys/values 分开；2 层 MLP 输出 FiLM `γ_l,β_l∈R^r`；`B_l` 与 MLP 输出层零初始化；`r=32` → **4.13M 参数（0.16% 模型）**；每 call 算一次并就地加到 cache 缓冲（可配合 captured CUDA graph）；RTX PRO 6000 占 307ms 推理中的 4.2ms，RTX 5080 加速调用 +2.8%；**不对乘用车 rig 应用**。
- **无目标车记录的 states/训练**：rendered states：150 训练场景中 ego 沿记录路径、模拟器按目标 rig 渲染，1s 存一次输入，3 个 rig（truck、乘用车 rig 抬高 0.8m、truck 前视下俯 6°）得 **1,717 状态**；closed-loop states：已发布模型在目标 rig 驾驶训练场景，同样存输入，得 **962 truck 状态**；可选加入 **800 TruckDrive instants**；总 **3,479 状态**；1 epoch、AdamW lr 3e-4、每状态 8 个噪声样本、单 RTX PRO 6000 26 分钟。目标：**best-of-N** 使用模型自身在模拟器中的最佳样本（不是记录轨迹或参考路径）。
- **Table I cross-rig（released A2E；101 场景；scene score / Δ vs car / at-fault collision / AlpaSim score km）**：**Car 0.953 / – / 0.030 / 5.80**；**Van 0.904 / −0.049 / 0.069 / 2.41**；**Bus 0.698 / −0.255 / 0.267 / 0.55**；**Truck 0.775 / −0.178 / 0.198 / 0.80**。
- **Table II truck adaptation（score/Δ/collision/off-road；TruckDrive ADE all/disjoint/minADE6；params/recordings）**：released 0.775/–/0.119/0.079；4.07/4.67/2.65。Image reprojection 0.743/−0.032 [−0.112,+0.050]/0.158/0.069；3.65/4.17/2.48；0。Action expert SFT 0.751/−0.024 [−0.097,+0.049]/0.069/0.129；2.60/2.71/1.36；0.2B/yes。Action expert best-of-N 0.816/+0.041 [−0.005,+0.091]/0.069/0.079；3.61/4.02/2.62；0.2B/no。Das et al. adapt 0.758/−0.017 [−0.097,+0.066]/0.089/0.089；2.87/2.94/1.43；0.2B/yes。Das et al.+FVS 0.578/−0.198 [−0.294,−0.105]/0.168/0.139；2.23/2.64/1.70；0.2B+7.3M/yes。**KART sim only 0.821/+0.046 [−0.012,+0.106]/0.050/0.089；3.62/3.90/2.68；4.1M/no。KART with truck recordings 0.827/+0.052 [−0.006,+0.114]/0.059/0.069；2.56/2.69/1.42；4.1M/yes**。文字：test scenes KART 0.670→0.732 (+0.062 [+0.025,+0.103])、at-fault 0.144→0.096 (−0.049)、progress −0.010、恢复 27% [12%,42%] 乘用车差距；sim-only 0.670→0.712；真实 truck ADE 4.07→2.56 (−1.51,37%)、disjoint 4.67→2.69 (42%)，与全 action expert SFT (2.60/2.71) 相当；Das et al. ADE 更低 2.23 但闭环分数失败。
- **Table III unseen rigs/vehicles（released→KART；95% CI）**：Van 0.904→0.917 (+0.013 [−0.012,+0.045])；Van test 0.857→0.859 (+0.003)；**Bus 0.698→0.803 (+0.105 [+0.041,+0.175])**；**Bus test 0.657→0.710 (+0.054 [+0.017,+0.093])**（恢复 22% 差距）；open-loop ADE Van rendered 1.98→1.90 (−0.07)、Bus rendered 2.91→2.59 (−0.32)、**真实乘用车 1.99→1.78 (−0.21 [−0.24,−0.17])**（KART 加 truck 记录；摘要/结论称 simulation-only randomized-rig 在真实乘用车降 14%）。
- **Table IV 消融**：KART with truck recordings 2.56/2.69/0.827；reference paths as targets 2.66/2.95/0.705；without closed-loop states 2.74/2.89/0.822；released model 10% slower –/–/0.569。文字：无 rig condition score 0.837；rank 8 (1.03M) ADE 2.61；仅 truck 记录 2.50；在乘用车 rig 上 adapter 反降 0.025；低速前碰/过早转弯仍在；100 额外场景（仅一次 ≥5m/s 前碰）KART 0.700 vs 0.706。
- **局限**：只模拟相机位置，车身/动力学/盲区/控制器仍为乘用车（truck/bus 相机位于前保险杠前）；truck 动力学（7.3t、4.19m 轴距、0.25s 转向延迟）配置 delay-compensated controller 测试未显著改变；神经渲染远离记录视角退化；KART 高速 TruckDrive ADE 2.56 仍高于恒速基线 2.31；乘用车 rig −0.025；低速前碰/过早转弯持续；验证大多单次运行、几百分之一差异在 run 方差内（0.775 vs 0.800）；推理链固定 nominal token；单模型 Alpamayo 2 Edge/单模拟器；迁移到其他 VLA 未测；代码与 adapter 权重暂未发布；paper arXiv nonexclusive-distrib 1.0；外部数据集/模型/仿真器独立条款；无 CARLA0.9.16/B2D0.0.4/fixed-rig6V/S5/LEAD；无实车/安全认证。

---

## 3. 代码/许可/审计/边界

1. **代码可用性**：无公开 KART repo/code/adapter weights；arXiv v1 abs/HTML 无 GitHub/项目页 URL；论文 Section V-A 明确 “Code and adapter weights will be released”；2026-12-18 GitHub 精确标题/作者搜索 0 匹配；仅外部 AlpaSim/Alpamayo 2 Edge HF/PhysicalAI-AV/TruckDrive 链接；snapshot 4 元数据文件。
2. **许可**：paper **arXiv nonexclusive-distrib 1.0**；无代码/adapter 权重 LICENSE；外部 AlpaSim、Alpamayo 2 Edge 权重/checkpoint、PhysicalAI-AV 数据、TruckDrive 与 in-house 记录各自条款，未下载；无权重/数据/PDF。
3. **CPU-only 审计（2026-12-18）**：arXiv v1 abs/HTML（4 表/7 图）+ GitHub 搜索/代码发布声明审计；snapshot 4 元数据文件（`ABSTRACT.md`、`FACTS.json`、`SOURCE.md`、`repo_audit.json`）；无代码可执行；无 AlpaSim/Alpamayo 2 Edge/TruckDrive/GPU/CARLA 运行；无 `__pycache__`/`.pyc`；`test_kart_contract.py` 通过。
4. **边界**：冻结 VLA 相机 rig 适配方法/实验，不是 CARLA 环境/完整策略；非 S7 fixed-rig 6V+5 radar/LiDAR；非 S5 work-zone/LEAD；不改 S7/S5 路线。

---

## 4. 对 S7/S5 的判断

**S7/S5：相机 rig 迁移 / 低秩 KV-cache adapter watchlist；不是部署候选/教师。**
- 可借鉴：冻结 VLA 的 KV-cache 低秩修正 + 连续 rig 参数 FiLM（c∈R^4 偏移/俯仰）实现平台迁移；零初始化保持恒等行为、rank-32 仅 4.13M 参数、就地修正兼容 CUDA graph；不依赖目标车记录，用模拟器 rendered states + 闭环 states + 模型自身 best-of-N 样本即可训练；对比 image reprojection/SFT/adapt/FVS 显示闭环评测不可由开环 ADE 替代；跨 rig 差距量化与恢复比例；低秩 adapter 在 unseen bus/真实乘用车上的泛化。
- 不可直接用于 S7/S5：论文-only，无代码/adapter 权重/License；基座为 Alpamayo 2 Edge（6 相机/22 帧/20 ego poses/导航文本，2.45B VLM+0.2B action expert）且只在 AlpaSim 神经重建仿真器；非 S7 fixed-rig 6V+5 radar/LiDAR 或 CARLA0.9.16/B2D0.0.4；只移动相机位置而保留乘用车车身/动力学/控制器，真实 truck ADE 仍高于恒速基线；低速碰撞/过早转弯未解；收益部分（truck test 0.670→0.732、bus 0.657→0.710），单 VLA/单模拟器、固定 nominal 推理 token、验证单 run；外部数据/权重/仿真器条款独立；无 S5 work-zone/LEAD、无实车/安全认证；**不改 S7 AlignDrive→SparseDriveV2→HiP-AD 顺序、SafeDriveVLA fallback 或 S5 LEAD/CaRL 教师路线。**

---

## 5. 校验

`experiments/ad_models/test_kart_contract.py` 已运行通过（CPU-only；无 GPU/CUDA/CARLA/权重/数据）：
- snapshot 仅 4 元数据文件：`repos/ad_models/kart/{ABSTRACT.md,FACTS.json,SOURCE.md,repo_audit.json}`；无 `code/`、无 `cpu_check_output.txt`；无权重/数据/PDF；无 `__pycache__`/`.pyc`。
- 断言覆盖 arXiv/许可/作者/KAIST/无 repo/GitHub 0 匹配/代码发布声明、Alpamayo 2 Edge/KV adapter 公式与 4.13M 参数、Tables I–IV 数值、局限与路线不变。

---

## 6. 证明了什么 / 没证明什么

### 证明

- arXiv 2612.28003v1（2026-12-17，cs.CV+cs.RO，8 pages/7 figures/4 tables，HTML 4 表/7 图，paper arXiv nonexclusive-distrib 1.0，2 作者 HyunSeo Jang/Seung-Hyun Kong，KAIST）；无项目页/代码 URL；论文称 Code and adapter weights will be released；GitHub 搜索 0 匹配；snapshot 4 元数据文件。
- A2E+AlpaSim 跨 rig 退化、KART 低秩 KV+FiLM adapter/训练 states/best-of-N、Tables I–IV 数值、局限与 S7/S5 watchlist；未实测。

### 没证明

- KART 代码/adapter 权重（未发布）、Alpamayo 2 Edge 推理/ADE/闭环复现、AlpaSim 渲染/闭环、TruckDrive/in-house 数据、Tables I–IV/图 1–7 复现、GPU 延迟/26 分钟训练、任何 CARLA0.9.16/B2D0.0.4/fixed-rig6V/S5/LEAD 集成或真实车/安全认证；**未实测**。
