# SwiftWAM / Rolling Multi-Horizon Latent World-Action Models from Scratch for Real-Time Manipulation（arXiv 2612.29342v1；Peking University；Hao Chen/Guodong Lv/Kewei Zhang/Wenbo Huang/Yintianrun Zhang/Daquan Zhou†；from-scratch compact latent flow-matching WAM on frozen DINOv2/v3-S + Flan-T5 features；1-NFE rolling multi-horizon WM（dense near + sparse far slots）+ language-blind wrist Flow-IDM + feature canonicalization/full-episode memory + SwiftWAM-Async；RoboTwin 2.0 78.73% avg、LIBERO 96.2/81.1、MIKASA memory 51.4%；0.63B Async 15–30Hz/13.3–7.5ms on 1× RTX 4090；10 编号表/8 图，paper arXiv nonexclusive-distrib 1.0；官方 repo DAGroup-PKU/SwiftWAM MIT LICENSE 1,073B commit 290380e70a74072f8ff342f30addea7c7047852e；snapshot root 6 + code/ 42 files/690,691B；S7/S5 efficient WAM/robot manipulation watchlist；未实测）

更新：2026-12-19  
来源：arXiv **2612.29342v1**（提交 2026-12-17T18:34:37Z；cs.RO 主类+cs.AI；comments **23 pages, 8 figures, 10 tables. Project page: https://dagroup-pku.github.io/SwiftWAM/; Code: https://github.com/DAGroup-PKU/SwiftWAM**；无 journal ref；HTML **10 编号表/8 图**（Tables 1–10；Figures 1–8；11 `.ltx_tabular` 块/5 `<table>`/18 `<figure>`）；PDF 未下载、页数未本地核验；paper **arXiv nonexclusive-distrib 1.0**）；6 作者 Hao Chen、Guodong Lv、Kewei Zhang、Wenbo Huang、Yintianrun Zhang、Daquan Zhou†（Peking University；† 通讯；无邮箱打印）；项目页 **`https://dagroup-pku.github.io/SwiftWAM/`**（links code、HF `Laplx/SwiftWAM`、arXiv）；官方 repo **`https://github.com/DAGroup-PKU/SwiftWAM`**（**MIT** LICENSE 1,073B；`THIRD_PARTY.md` 列非 vendored 组件 RoboTwin 2.0/LIBERO/SAPIEN/CuRobo/robosuite/MuJoCo/DINOv2/DINOv3/Flan-T5/YCB/GSO/DTD；main commit **`290380e70a74072f8ff342f30addea7c7047852e`**，2026-12-18T08:43:29Z；created 2026-12-18T06:28:42Z；pushed 2026-12-18T08:45:02Z；API 32,188KB；1 commit/1 star/0 forks/0 open issues）；tree **64 entries/54 blobs/33,537,669B**（15 Python/4,077 lines、12 shell、1 JSON/327,479B、3 MD、3 SVG、HTML/CSS/JS/.nojekyll、TXT、TOML、.gitignore、LICENSE、6 MP4、3 PNG、3 JPG）；**curated snapshot root 6 + `code/` 42 files/690,691B**（排除 12 media **32,846,978B**；无权重/数据集；HF `Laplx/SwiftWAM` 仅链接未下载/未核验；**未实测**）。

结论先行：SwiftWAM 是**从零训练的轻量 latent world-action model**：冻结 **DINOv2-S/DINOv3-S** 主视图+wrist 特征、冻结 **Flan-T5-Large** 指令 embedding + proprioception；DiT-style flow-matching context encoder 读最近 4 帧+指令+wrist context，预测 **dense near slots + sparse far slots**（RoboTwin 13 slots `{1..8,16,24,32,48,64}`；LIBERO 11 slots `{1..8,16,24,32}`）；每个决策 **1-NFE rolling denoising step**；**language-blind wrist Flow-IDM** 仅看 near-term plan+主视图特征+wrist+proprioception 解码动作块（RoboTwin 768×6 127M ×3；LIBERO 512×4 39.5M ×3；COBOT 768×6 127M ×1；16 waypoints）；可选 **feature canonicalization**（t+0 干净渲染 slot；LIBERO 可选 512×8 canonicalizer）与 **full-episode history memory**；**SwiftWAM-Async** 用上一决策缓存 plan 解码动作，WM 在动作发出后更新。两阶段从零训练（RoboTwin WM 80k+60k、IDM 32k；LIBERO WM 160k+20k、IDM 48k；batch64）。结果（论文 HTML v1/README/项目页，**未实测**）：**RoboTwin 2.0 C2R**（50 tasks×100 episodes Easy/Hard）：Clean 83.92/11.96/**47.94**（Async 84.48/12.56/48.52）、+2D 85.82/36.08/**60.95**（Async 84.40/35.38/59.89）、+3D 85.36/72.10/**78.73**（Async 84.22/72.58/78.40）；π0.5<3D> 68.98/58.68/63.83；GAWM-X<3D> 81.80/65.42/73.61；0.61B SwiftWAM 83.20/70.70/76.95；GE-Act 2.0 85.01 avg。**LIBERO** Std/Plus：SwiftWAM 94.6/52.3（+2D 96.5/67.4；+Synth 96.2/81.1；Async 95.5/80.4）；multi-suite <Synth> PRO-Obj/PRO-Pos/PRO-Task/PRO-Sem/Para/Para†/LGX† 75.2/36.5/29.7/94.0/95.5/94.6/31.5（Async 75.1/36.0/28.7/93.1/97.1/94.7/31.0；π0.5<Synth> 82.9/68.3/62.4/97.4/95.0/97.0/71.3 仍更高）。**MIKASA-Robo-VLA** memory 14 tasks：SwiftWAM-Hist DINOv3-S All14 **51.4%**（GAR-Hid 66.4、GAR-Vis 64.9、Hid/Vis 1.02、RC-Long 12.3；DINOv2-S 44.0%）vs π0.5 30.3%/MME-VLA 35.1%。Table4：DINOv2-S→DINOv3-S RoboTwin avg/Hard 74.8/65.4→78.7/72.1（+3.9/+6.7）；3-IDM ensemble vs 1-IDM 74.3→78.1（+3.7）；canonicalization LIBERO Plus 2D +4.3/Synth +8.5。Table5 latency（B=1 p50 ms）：RoboTwin B20Z 1.23B sync 50.7/25.4、Async 37.5/36.7；LIBERO 0.85B sync 56.1/28.0、Async 42.9/26.8；RTX4090 real robot：0.89B 3-IDM BF16 4-step 7.5Hz 51.8/22.5；0.63B 1-IDM compile+Graph FP8 2-step **15Hz 13.3/17.0**；TensorRT FP8+dedup 1-step **30Hz 7.5/24.0**。Real COBOT MAGIC（双 Piper 臂、30Hz/120Hz、3 RealSense D435、单 24GB RTX4090）69 trials：Conveyor Block Stacking **60.0%（9/15）**；Serve Cards and Seeds **93.3%（14/15）** static / **62.5%（20/32）** dynamic hand；Bimanual Tabletop Cleanup **85.7%（6/7）**；FP8/TensorRT/dedup 将 action reversal 10.8%/3.9%→4.7%/0.6%。**CPU-only 审计（2026-12-19）**：15/15 Python AST OK（4,077 lines）；1/1 JSON parsed（327,479B）；pyproject TOML；12/12 shell `bash -n` OK；无 YAML/tests；本地缺 torch/transformers/h5py/scipy/trimesh/imageio；未跑训练/推理/real robot/RoboTwin/LIBERO/SAPIEN/CuRobo/B20Z/RTX4090/CUDA/CARLA；无 HF/权重/数据下载；无 caches。局限：**无论文独立 Limitations 节**；仅 RoboTwin/LIBERO/MIKASA 仿真操作 + 3 个真实双臂任务/69 trials，非通用真实操作或 AD/CARLA；~31k synthetic demo generator/feature roots/simulators/assets 外部未包含；DINOv3 权重 License gated；HF 权重未下载/未核验；**未实测**。**S7/S5 高效 WAM 架构/实时部署 watchlist；非策略/教师；不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线**。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **SwiftWAM: Rolling Multi-Horizon Latent World-Action Models from Scratch for Real-Time Manipulation** |
| arXiv/状态 | **2612.29342v1**（2026-12-17T18:34:37Z；cs.RO 主类+cs.AI；comments 23 pages/8 figures/10 tables + project page/code；无 journal ref；HTML 10 编号表/8 图；paper arXiv nonexclusive-distrib 1.0） |
| 作者/单位 | Hao Chen、Guodong Lv、Kewei Zhang、Wenbo Huang、Yintianrun Zhang、Daquan Zhou†；Peking University；无邮箱打印 |
| 项目/代码/许可 | 项目页 `https://dagroup-pku.github.io/SwiftWAM/`；HF `Laplx/SwiftWAM`（未下载/未核验）；官方 repo **DAGroup-PKU/SwiftWAM** **MIT** LICENSE 1,073B commit `290380e70a74072f8ff342f30addea7c7047852e`（1 commit/1 star/0 forks）；snapshot root 6 + code/ 42 files/690,691B；无权重/数据集 |
| 方法/评测 | from-scratch 1-NFE rolling WAM（DINOv2/v3-S + Flan-T5）+ language-blind wrist Flow-IDM + canonicalization/memory + Async；RoboTwin 78.73%、LIBERO 96.2/81.1、MIKASA 51.4%；0.63B 15–30Hz/13.3–7.5ms；real robot 60.0–93.3%/69 trials；**未实测** |

---

## 2. 方法/结果（论文 HTML v1/README，**未实测**）

- **Method**：frozen DINOv2/v3-S + Flan-T5 features；WM DiT flow-matching，近端 dense slots + 远端 sparse slots，1-NFE rolling；language-blind wrist Flow-IDM；feature canonicalization + full-episode history；Async decode/update overlap；两阶段从零训练。
- **Results**：RoboTwin Clean/2D/3D avg 47.94/60.95/78.73（Async 48.52/59.89/78.40）；LIBERO Std/Plus 94.6/52.3（2D 96.5/67.4；Synth 96.2/81.1）；MIKASA All14 51.4% vs π0.5 30.3%；real robot 60.0–93.3%/69 trials；0.63B Async 15–30Hz/13.3–7.5ms；ablation DINOv3 +3.9/+6.7、3-IDM +3.7、canon +4.3/+8.5。
- **局限**：无论文独立 Limitations 节；仅仿真/桌面操作+3 real tasks/69 trials；外部模拟器/生成器/features/HF 权重未下载；DINOv3 License；本地缺 torch；**未实测**。

---

## 3. 代码/许可/审计/边界

1. **代码可用性**：官方 repo **DAGroup-PKU/SwiftWAM** verified（MIT LICENSE 1,073B；main commit 290380e70a74072f8ff342f30addea7c7047852e；1 commit；tree 64 entries/54 blobs/33,537,669B；curated snapshot root 6 + code/ **42 files/690,691B** = 15 Python/4,077 lines、12 shell、1 JSON/327,479B、3 MD、3 SVG、HTML/CSS/JS、TXT/TOML/LICENSE；排除 12 media 32,846,978B；无权重/数据）。
2. **CPU-only 审计（2026-12-19）**：15/15 Python AST、1/1 JSON、pyproject TOML、12/12 shell `bash -n` 通过；repo 无 YAML/tests；本地缺 torch/transformers/h5py/scipy/trimesh/imageio；未跑训练/推理/real robot/RoboTwin/LIBERO/SAPIEN/CuRobo/B20Z/RTX4090/CUDA/CARLA；无 HF/权重/数据下载；无 caches；`test_swiftwam_contract.py` 通过。
3. **许可**：paper **arXiv nonexclusive-distrib 1.0**；repo **MIT**；THIRD_PARTY 列外部组件/资产各自许可；DINOv3 gated License；HF 权重未下载。
4. **边界**：仅机器人操作 WAM；非 AD/CARLA；无 CARLA0.9.15/0.9.16/B2D/fixed-rig6V/S5/LEAD；不改 S7/S5 路线。

---

## 4. 对 S7/S5 的判断

**S7/S5：高效 world-action model 架构/实时部署 watchlist；不是策略/教师。**
- 可借鉴：从零 compact latent WAM on frozen DINOv2/v3 features；dense near+sparse far slots 的 rolling multi-horizon 1-NFE 推理；language-blind wrist Flow-IDM 瓶颈（语言只经视觉 plan）；feature canonicalization/full-episode history memory；Async 解码-更新叠行；B20Z/RTX4090/FP8/TensorRT/dedup 延迟与 action reversal 评测。
- 不可直接用于 S7/S5：仅真机/仿真机器人操作（RoboTwin/LIBERO/MIKASA/COBOT MAGIC），无道路/车辆/6V/LiDAR/radar/CARLA；外部 simulators/assets/features/HF 权重未下载；DINOv3 License 限制；无独立 Limitations 节；**未实测**。
- **does not change AlignDrive→SparseDriveV2→HiP-AD order, SafeDriveVLA fallback, or S5 LEAD/CaRL teacher route.**

---

## 5. 校验

`experiments/ad_models/test_swiftwam_contract.py` 已运行通过（CPU-only；无 GPU/权重/数据/CARLA）：
- snapshot **root 6 + `code/` 42 files/690,691B**（`ABSTRACT.md`、`FACTS.json`、`SOURCE.md`、`repo_audit.json`、`commits.txt`、`cpu_check_output.txt`；排除 12 media 32,846,978B；无权重/数据集/缓存）。
- 关键事实、Tables 1–10、repo MIT/THIRD_PARTY/commit/文件数、15 AST/1 JSON/12 shell、HF 未核验、未实测、路线断言通过。
