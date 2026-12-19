# DangerWorld（NVIDIA/JHU/Toronto/Vector/Harvard/Stanford；Cosmos 3 可控安全关键驾驶世界模型：NominalWorld→DemonWorld（Nexar 不安全视频+rollout）→DangerJudge 过滤→DangerWorld（安全+过滤不安全，S:U=1:1/P:N=2:1），生成危险未来并构造 122 clips 安全评测基准与风险排序反事实恢复轨迹微调集；生成 FID 4.97/FVD 51.4/Danger 4.45/Plaus 6.66 最佳；6 策略开环 overlap@20 40→18%/43→9%/42→10%/42→34%/42→13%/11→5%，内部 292 场景闭环安全分全升（Epona 34.9→52.4、DriveVLA-W0 60.3→72.3、WorldDrive 49.0→65.4、DriveWAM 40.8→61.0、Qwen-Drive 63.0→65.8、Alpamayo 89.4→90.1）但多策略 progress 略降；paper CC BY 4.0；repo 为静态项目站+2 CSV、license None，snapshot 4 元数据文件；S7/S5 安全关键世界模型/安全微调 watchlist）

更新：2026-12-18  
来源：arXiv **2612.29367v1**（提交 2026-12-17；cs.RO 主类+cs.AI/cs.CV/cs.LG；comments `32 pages, 17 figures, Project Page: this https URL`；无 journal ref；HTML **6 表/17 图**；PDF 未下载、页数未本地核验；paper **CC BY 4.0**）；11 作者 Shuhong Zheng*、Sushant Veer、Thomas Tian、Han Qi*、Yulong Cao、Chaowei Xiao、Yan Wang、Igor Gilitschenski†、Boris Ivanovic†、Marco Pavone†、Xinshuo Weng†（*NVIDIA 实习期间；†共同指导；NVIDIA；University of Toronto / Vector Institute；Harvard University；Johns Hopkins University；Stanford University）；项目页 **`https://zsh2000.github.io/dangerworld/`**（2026-12-18 HTTP 200）；GitHub **`zsh2000/dangerworld`** 默认分支 `main`、commit **`e8e4801f91950e761b7296ccf6ca58dbc2fa0b2f`**（2026-12-17T03:17:56Z；created 2026-12-17T03:45:27Z；pushed 2026-12-17T14:50:38Z；API 41,365KB；0 stars/0 forks；**license None**；2 分支 main/gh-pages；main 1 commit；0 releases；tree 43 entries/39 blobs/43,491,450B raw = `dist/` 静态项目站 + DangerWorld.pdf 17,605,159B + 12 MP4 + images/fonts + README 1,907B + `data/open_loop.csv` 1,265B + `data/closed_loop.csv` 419B；无模型代码/权重/checkpoint/LICENSE）。

结论先行：现有驾驶世界模型主要在安全驾驶片段上训练，即使历史/ego 动作明显危险也偏向生成安全未来，因此难以用于安全评测或安全训练。**DangerWorld** 在 Cosmos 3 omnimodal 世界模型上建立可控安全关键世界模型：输入 8.4s@5FPS（9 历史帧+33 未来帧）、语言 meta-action 与安全标签 `{safe,dangerous}`，输出可控安全/危险未来视频。三阶段训练：**Stage I NominalWorld**（PAI 正常驾驶片段学动作条件动力学）→**Stage II DemonWorld**（仅在少量真实 Nexar 危险片段上微调，从正常历史 rollout 危险未来；VLM **DangerJudge** 过滤不合理解释/明显幻觉碰撞）→**Stage III DangerWorld**（真实安全 PAI + 过滤后的不安全片段联合训练，采用 S:U=1:1、PAI:Nexar P:N=2:1；48×H100 batch96）。生成危险视频后被移位历史帧 δ∈{10,15,20} 构造评测（122 clips；10/15 各 122、20 为 100；80 人工核验 judge clips；2,000 PAI clips 通用质量），用 Grounding DINO+UniDepthV2+Cosmos 3 inverse dynamics 恢复 BEV 轨迹，评 minGap/TTC/Overlap 与标准 ADE/FDE；并用 propose-then-select 风险排序（理想间距 2m+1s·closing speed，最低风险 5% 选舒适/少干预）为危险视频配对反事实安全恢复轨迹，微调 6 个现有策略（Epona/DriveVLA-W0/WorldDrive/DriveWAM/Qwen-Drive-1.0/Alpamayo 1.5 10B）。结果：DangerWorld **FID 4.97/FVD 51.4/MUSIQ 52.23/Danger 4.45/Plausibility 6.66** 全面最佳；微调后开环 overlap@20 降为 Epona 40→18%、DriveVLA-W0 43→9%、WorldDrive 42→10%、DriveWAM 42→34%、Qwen-Drive 42→13%、Alpamayo 11→5%，标准 ADE/FDE 基本保持；内部 292 场景 3DGS 闭环安全分全面上升（Epona 34.9→52.4、DriveVLA-W0 60.3→72.3、WorldDrive 49.0→65.4、DriveWAM 40.8→61.0、Qwen-Drive 63.0→65.8、Alpamayo 89.4→90.1），但除 Qwen-Drive 外 progress 略降；论文称不安全行为最高减少近 80%。仓库仅静态项目站+2 CSV（与 Table 2/3 一致），无代码/权重/许可；snapshot **4 元数据文件**。**S7/S5：安全关键世界模型/安全微调 watchlist；不是部署策略/教师，不改 AlignDrive→SparseDriveV2→HiP-AD 顺序、SafeDriveVLA fallback 或 S5 LEAD/CaRL 教师路线。**

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **DangerWorld for Safer Policy: Learning Safety-critical World Models for Safer Autonomous Driving Policies** |
| arXiv/状态 | **2612.29367v1**（2026-12-17；cs.RO+cs.AI/cs.CV/cs.LG；comments 32 页/17 图/Project Page；无 journal ref；HTML **6 表/17 图**；PDF 未下载；paper **CC BY 4.0**） |
| 作者/单位 | Shuhong Zheng*、Sushant Veer、Thomas Tian、Han Qi*、Yulong Cao、Chaowei Xiao、Yan Wang、Igor Gilitschenski†、Boris Ivanovic†、Marco Pavone†、Xinshuo Weng†；NVIDIA；University of Toronto / Vector Institute；Harvard University；Johns Hopkins University；Stanford University；*NVIDIA 实习、†共同指导 |
| 项目/代码/许可 | 项目页 `https://zsh2000.github.io/dangerworld/` HTTP 200；GitHub `zsh2000/dangerworld` main commit `e8e4801f91950e761b7296ccf6ca58dbc2fa0b2f`（2026-12-17T03:17:56Z；created 2026-12-17T03:45:27Z；pushed 14:50:38Z；API 41,365KB；0 stars/0 forks；license None；2 分支 main/gh-pages；main 1 commit；0 releases；tree 43 entries/39 blobs/43,491,450B raw：dist/ 静态页+media PDF 17.6MB/12 MP4/图片/字体+README 1,907B+data/open_loop.csv 1,265B+data/closed_loop.csv 419B）；snapshot **4 元数据文件**（无 `code/`、无 `cpu_check_output.txt`）；无权重/数据/PDF 下载 |
| 方法/评测 | Cosmos 3；8.4s@5FPS（9 历史+33 未来帧）；NominalWorld→DemonWorld→DangerJudge→DangerWorld；S:U=1:1/P:N=2:1；48×H100 batch96；122 clips 安全评测（δ=10/15/20；80 judge clips）+2,000 PAI clips；开环 minGap/TTC/Overlap+ADE/FDE；内部 292 场景 3DGS 闭环安全分/进度；6 策略微调；reasoner 多任务指令微调 |

---

## 2. 方法/结果（论文 HTML v1，**未实测**）

- **数据/模型**：Cosmos 3 omnimodal 世界模型；8.4s 片段@5FPS，9 历史帧+33 未来帧；meta-action 文本（longitudinal/lateral/lane 词表）条件化；安全标签 y∈{safe,dangerous}；输出 G(H,a,y)；训练 global batch 96、48 NVIDIA H100。
- **三阶段训练**：Stage I **NominalWorld** 在 PAI 正常驾驶片段上微调 Cosmos 3（配对历史/meta-action/未来视频）；Stage II **DemonWorld** 从 NominalWorld 仅在少量真实 Nexar 危险片段上微调，再在 PAI 正常历史上 rollout 危险未来；VLM **DangerJudge**（GPT-6 Sol judge，附录 prompt）过滤不合理/无法解释/幻觉碰撞，保留可信危险片段；Stage III **DangerWorld** 从 NominalWorld 在真实安全 PAI + 过滤后的不安全视频上带 meta-action/安全标签微调（S:U=1:1、P:N=2:1）。推理可控生成安全/危险未来。
- **安全评测基准**：从 PAI test set 生成并人工筛选 122 个有意义且合理的危险片段；历史窗移位 δ∈{10,15,20} 帧（10/15 各 122 场景；20 为 100，排除无法恢复碰撞的片段）；用 Grounding DINO 检测/关联 + UniDepthV2 深度/相机提升 + Cosmos 3 训练 inverse dynamics 恢复 ego 运动，转 world/BEV；评 minGap@δ、TTC@δ、Overlap@δ 及标准 ADE@3s/FDE@3s（nominal PAI test）；通用视频质量用 2,000 PAI test clips（FID/FVD/MUSIQ/Aesth/SubjC/BgC/Flick/Dyn）；安全视频质量用 80 人工核验含碰撞前兆 clips 由 VLM judge 打 Danger/Plausibility。
- **安全训练数据**：将生成危险视频历史移位；恢复场景动力学；从移位后 ego 状态提出候选安全轨迹（三次速度剖面：保持速度到紧急制动；横向偏移 {0,±0.5,±1,±1.5}m、过渡 {1.5,2,3,4}s；约束横向偏离≤1.5m、横向加速度≤3m/s²、横向 jerk≤5m/s³、横摆角速度≤0.5rad/s、转向≤0.35rad/转向率≤0.5rad/s，2.8m 轴距自行车模型）；按风险 `R(τ)=mean_t max(b_t-g_t,0)²` 排序，`b_t=2m+1s·c_t`（c_t 接近速度）；在最低风险 5% 内按舒适/继续前行/更少控制/更小偏离选轨迹作为监督；用 1:1 真实安全 PAI + 安全关键数据按官方配方微调策略（未在 PAI 训练的 checkpoint 先适配 PAI/单相机）。
- **闭环压力测试**：内部基准，用行车记录仪视频编辑 AlpaSim NuRec 3DGS 资产构造（计划另行开源）；292 场景：139 追尾、89 切入、21 弱势道路使用者、20 ego 变道、10 T-bone、10 对向转弯、3 其他转弯冲突；每场景 2.1s 记录驾驶后策略@10Hz 控制 6s；安全分=无 at-fault 碰撞/驶出路面的场景百分比（仅车尾接触不算 at-fault），progress=沿参考轨迹的归一化行进距离。
- **推理扩展**：在 Cosmos 3 reasoning tower 上用 GPT-5.6 Sol 标签/CoT 做碰撞前兆与安全预测多任务指令微调；conditional 模式在无碰撞前兆时纠正不合理用户安全标签并给 CoT，unconditional 模式直接预测安全标签+CoT。
- **Table 1 生成质量（FID/FVD/MUSIQ/Aesth/SubjC/BgC/Flick/Dyn/Danger/Plausibility）**：**DangerWorld 4.97/51.4/52.23/4.378/0.940/0.950/0.968/95.2/4.45/6.66**；Vista 7.53/93.7/43.10/4.442/0.918/0.939/0.978/94.1/1.89/5.58；Cosmos 3 text 5.57/67.9/48.86/4.338/0.948/0.955/0.973/88.1/1.85/5.86；Cosmos 3 action 6.06/66.3/48.34/4.340/0.945/0.952/0.971/90.6/1.45/5.63；Ctrl-Crash 23.15/155.2/43.21/4.155/0.953/0.963/0.981/71.7/2.78/6.10；AVD2 57.72/238.8/42.89/4.144/0.800/0.858/0.937/96.8/3.21/3.88。DangerWorld FID/FVD/MUSIQ/Dyn 最佳、Danger 4.45/Plausibility 6.66 最高；Ctrl-Crash Dyn 71.7 明显低。
- **Table 2 开环策略微调前后（ADE@3s/FDE@3s；minGap/TTC/Overlap@10、@15、@20）**：Epona 0.814/2.044;6.098/1.716/3%;1.573/0.984/34%;0.977/0.699/40% → 0.721/1.897;6.836/2.159/2%;2.366/1.203/24%;2.274/0.966/18%。DriveVLA-W0 0.548/1.589;5.548/1.783/6%;1.030/0.984/38%;0.449/0.539/43% → 0.540/1.552;7.027/2.391/4%;2.339/1.405/28%;3.462/1.296/9%。WorldDrive 0.876/2.082;6.560/1.946/4%;1.715/1.004/35%;0.896/0.600/42% → 0.700/1.833;7.355/2.482/5%;2.732/1.479/22%;3.342/1.181/10%。DriveWAM 0.412/1.248;5.939/2.007/5%;1.385/1.007/34%;0.661/0.569/42% → 0.395/1.155;5.981/2.053/5%;1.797/1.184/28%;1.170/0.680/34%。Qwen-Drive-1.0 0.411/1.257;6.103/1.782/4%;1.528/0.933/34%;0.535/0.602/42% → 0.380/1.149;7.328/2.223/3%;2.928/1.379/21%;2.688/1.099/13%。Alpamayo 1.5 10B 0.358/1.069;6.593/2.324/3%;2.983/1.624/18%;2.748/1.224/11% → 0.386/1.142;7.282/2.643/2%;3.648/1.946/12%;4.296/1.650/5%。所有策略安全指标改善（overlap@20 40→18%、43→9%、42→10%、42→34%、42→13%、11→5%；minGap/TTC 也升），标准 ADE/FDE 基本保持/可比（Alpamayo 0.358→0.386 略退、WorldDrive 0.876→0.700 提升）。
- **Table 3 闭环策略微调前后（安全分%/progress；内部 292 场景）**：Epona 34.9/0.764→52.4/0.747；DriveVLA-W0 60.3/0.765→72.3/0.751；WorldDrive 49.0/0.632→65.4/0.590；DriveWAM 40.8/0.747→61.0/0.675；Qwen-Drive-1.0 63.0/0.534→65.8/0.543；Alpamayo 1.5 10B 89.4/0.745→90.1/0.727；repo `data/closed_loop.csv` 与表一致。安全分均升（Qwen-Drive +2.8、DriveWAM +20.2、WorldDrive +16.4、DriveVLA-W0 +12.0、Epona +17.5、Alpamayo +0.7）；progress 除 Qwen-Drive 外略降。
- **Table 4 DemonWorld 必要性**：w/o DemonWorld 2.34/6.11/5.34/56.8/51.61/4.386/0.966 vs with 4.45/6.66/4.97/51.4/52.23/4.378/0.968（Danger/Plaus/FID/FVD/MUSIQ/Aesth/Flick）；仅 OOD Nexar 危险数据不足以教会在分布内正常历史上生成危险未来。
- **Table 5 数据配比**：采纳 S:U=1:1、P:N=2:1 得 4.45/6.66/52.23；1:1/1:1 4.05/6.64/51.29；2:1/1:1 3.54/6.29/51.68；1:2/1:1 3.89/6.31/50.57；1:1/1:2 4.16/5.94/51.84；增加安全数据（S:U=2:1）损害危险生成，过度强调 OOD Nexar（P:N=1:2）降低合理性。
- **Table A 推理器安全预测（held-out Nexar）**：single-task 准确率 82.8（safe P/R/F1 93.1/73.5/82.1；unsafe 75.2/93.6/83.4）vs multi-task 84.0（95.0/74.2/83.3；76.0/95.5/84.7）；多任务指令微调不损害且提升推理器。
- **局限**：论文无独立 Limitations 节（仅 Conclusion 与社会影响）；闭环 292 场景 3DGS 基准为内部，计划另行开源；安全基准小且人工策展（122 clips；δ=20 为 100；80 judge clips）；策略微调后闭环 progress 多数略降；依赖外部 Cosmos 3/PAI/Nexar/Grounding DINO/UniDepthV2/GPT-5.6 Sol/GPT-6 Sol/AlpaSim/NuRec/3DGS/6 策略权重未下载；48×H100/batch96；repo 静态站+2 CSV、license None、无代码/权重；paper CC BY 4.0；作者提示生成视频数字伪造/版权伦理风险；无 CARLA0.9.16/B2D0.0.4/fixed-rig6V/S5/LEAD；无实车/安全认证。

---

## 3. 代码/许可/审计/边界

1. **仓库内容**：`zsh2000/dangerworld` main 仅 1 commit（e8e4801...），静态项目站 `dist/`（HTML/CSS/JS/media：DangerWorld.pdf 17.6MB、12 MP4、图片、字体）+ README 1,907B + `.openai/hosting.json` 106B + `data/open_loop.csv` 1,265B + `data/closed_loop.csv` 419B；2 分支 main/gh-pages（gh-pages 54d4779864dd）；无模型/训练/评测代码，无权重/checkpoint/LICENSE；snapshot 仅 4 元数据文件（site/data/media 均未纳入）。
2. **许可**：paper **CC BY 4.0**；repo 无 LICENSE/GitHub API license None（仅静态站+2 CSV 数据）；外部 Cosmos 3/PAI/Nexar/Grounding DINO/UniDepthV2/GPT-5.6 Sol/GPT-6 Sol/AlpaSim/NuRec/3DGS/策略 checkpoints 各 own terms 未下载；生成视频风险在社会影响中提示。
3. **CPU-only 审计（2026-12-18）**：arXiv v1 abs/HTML（6 表/17 图）+项目页 HTTP 200+GitHub repo/tree/commits+repo data CSV 与 Tables 2–3 数值抽查一致；snapshot 4 元数据文件；无代码可执行；无 Cosmos 3/PAI/Nexar/AlpaSim/NuRec/3DGS/H100 训练/推理/渲染/judge；无 GPU/CUDA/CARLA；无 `__pycache__`/`.pyc`；`test_dangerworld_contract.py` 通过。
4. **边界**：世界模型+安全数据/策略微调/评测方法，非 planner/CARLA 闭环环境；8.4s@5FPS 前视视频世界模型（非 fixed-rig 6V+5 radar/LiDAR）；闭环 3DGS 内部基准非 CARLA0.9.16/B2D0.0.4；无 S5 work-zone/LEAD；不改 S7/S5 路线。

---

## 4. 对 S7/S5 的判断

**S7/S5：安全关键驾驶世界模型/安全微调/评测 watchlist，不是部署候选/教师。**
- 可借鉴：安全标签可控的视频世界模型（safe/dangerous）+ meta-action 条件；NominalWorld→DemonWorld→DangerJudge→DangerWorld 三阶段解决不安全数据稀缺与 OOD；VLM judge 过滤幻觉危险片段；从生成视频恢复 BEV 轨迹（检测/深度/inverse dynamics）评 minGap/TTC/Overlap；用风险函数（2m+1s·close speed 理想间距）与舒适/少干预选反事实安全恢复轨迹做策略微调；multi-task reasoning 预测 safety label/CoT；生成视频+恢复轨迹作为安全压力测试资源。
- 不可直接用于 S7/S5：无公开代码/权重/checkpoint，repo 仅静态站+2 CSV、license None；依赖外部 Cosmos 3/PAI/Nexar/GPT-5.6/GPT-6 Sol/AlpaSim/NuRec/3DGS 与 6 策略权重未下载；安全评测仅 122 clips（100 at δ20）+80 judge clips，人工策展；闭环为内部 292 场景 3DGS（非 CARLA 0.9.16/B2D 0.0.4/fixed-rig 6V+5 radar/LiDAR/S5 work-zone/LEAD）；progress 多数策略下降；48×H100 成本高；无实车/安全认证；生成视频数字伪造/版权风险；**不改 S7 AlignDrive→SparseDriveV2→HiP-AD 顺序、SafeDriveVLA fallback 或 S5 LEAD/CaRL 教师路线。**

---

## 5. 校验

`experiments/ad_models/test_dangerworld_contract.py` 已运行通过（CPU-only；无 GPU/CUDA/CARLA/权重/数据）：
- snapshot 仅 4 元数据文件：`repos/ad_models/dangerworld/{ABSTRACT.md,FACTS.json,SOURCE.md,repo_audit.json}`；无 `code/`、无 `cpu_check_output.txt`；无权重/数据/PDF；无 `__pycache__`/`.pyc`。
- 断言覆盖 arXiv/许可/作者/项目页/静态站 repo（main e8e4801...、43 entries/39 blobs/43,491,450B、data CSV 1,265B/419B、license None）、三阶段方法、Tables 1–5/A 数值、局限与路线不变。

---

## 6. 证明了什么 / 没证明什么

### 证明

- arXiv 2612.29367v1（2026-12-17，cs.RO+cs.AI/cs.CV/cs.LG，32 页/17 图，HTML 6 表/17 图，paper CC BY 4.0，11 作者 NVIDIA/Toronto/Vector/Harvard/JHU/Stanford）；项目页 HTTP 200；GitHub `zsh2000/dangerworld` main commit `e8e4801...`（2026-12-17；API 41,365KB；0 stars/0 forks；license None；2 分支、1 commit、0 releases；tree 43 entries/39 blobs/43,491,450B raw；静态站+2 CSV，无模型代码/权重）；snapshot 4 元数据文件。
- Cosmos 3 三阶段训练/推理扩展、122 clips 基准/292 场景闭环协议、Tables 1–5/A 数值、局限与 S7/S5 watchlist；未实测。

### 没证明

- DangerWorld 训练/推理/渲染（无代码与权重，Cosmos 3/NominalWorld/DemonWorld/DangerWorld 均外部）、PAI/Nexar/Grounding DINO/UniDepthV2/GPT-5.6 Sol/GPT-6 Sol/AlpaSim/NuRec/3DGS/6 策略复现、Tables 1–5/A/图1–17 复现、48×H100 训练/推理成本、闭环 292 场景复现、真实车/安全认证、任何 CARLA0.9.16/B2D0.0.4/fixed-rig6V/S5/LEAD 集成；**未实测**。
