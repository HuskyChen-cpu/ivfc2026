# JEPA-SIM（arXiv 2612.27831v1；官方源码 repo 但无顶层 license/无权重；render-free 特征空间闭环驾驶仿真：预测冻结模型的多相机特征而非渲染 RGB，nuScenes/UniAD 0.165/0.340 m@0.5s→0.454/0.977 m@4.0s/28ms、OpenScene/LTF 0.293/0.743 m@0.5s/14ms、自研 60 场景闭环 ADE/FDE 0.848/2.545 vs 3DGS 0.964/2.945，6/7 指标最低且 ~8× 更快；paper arXiv nonexclusive-distrib 1.0；snapshot 6 根+code/ 157 文件/1,349,290B、137 Python/24,223 行 AST/1 YAML/1 JSON/check_release 通过、64 pytest passed（完整 checkout 65）；S7/S5 无渲染闭环评估 watchlist）

更新：2026-12-18  
来源：arXiv **2612.27831v1**（提交 2026-12-17；cs.CV；comments 25 pages including appendix + project page URL；无 journal ref；HTML **12 表/14 图**（Tables 1–5 + S1–S7；Figures 1–6 + S1–S8）；PDF 未下载、页数未本地核验；paper **arXiv nonexclusive-distrib 1.0**）；4 作者 Linqi Yang、Shengyi Chen、Mantang Guo、Xiaozhi Chen（arXiv abs/HTML 未印机构；GitHub 组织 ZYT-AIM，提交作者 ace.yang）；项目页 **`https://zyt-aim.github.io/jepa-sim/`**（HTTP 200，链接 arXiv、官方 repo、demo 回放、结果表）；官方 repo **`ZYT-AIM/jepa-sim`** main commit **`80dcdcc03077604d7f3d98b7ba94f93237de5e53`**（2026-12-18T02:26:05Z；4 commits；0 releases/0 tags；created 2026-12-16T03:08:26Z；pushed 2026-12-18T02:26:10Z；API 14,378KB；1 star/0 forks；license None；tree 198 entries/167 blobs/31 trees/2,212,242B raw）。备用 `MatlabChen/JEPA-SIM`（created 2026-11-23；0 stars；75,311KB；license None；UniAD/NAVSIM+pretrained predictors）未从论文/项目页链接，不视为官方。

结论先行：闭环驾驶仿真必须让观测随策略执行动作变化；3DGS/NeRF 渲染再编码既重复计算，又把重建伪影带入策略输入。**JEPA-SIM** 直接在冻结驾驶模型的特征接口上仿真：冻结图像编码器 `E` 生成真实图像特征（作历史与监督），预测器 `f_θ` 以特征历史、执行的自车运动 `a_t`（nuScenes 为相对位姿 Δx,Δy,Δψ）和相机空间投影的 agent 框/车道-路缘布局 `ℓ_{t+1}` 预测 `ẑ_{t+1}`；`E` 与下游 `H` 保持冻结，但 `H` 仍更新自身时序 memory。训练先 teacher-forced L1（Eq 4–5），再用自身预测历史做 rollout 微调（stop-gradient、预测落回历史；Eq 6–7），去除推理期真实图像刷新。架构为 8 个 frame-causal block/width 384/6 heads/GELU MLP ratio 4/RoPE；自研 7 相机 DINOv3 ViT-S/16+ 384ch（5 组、18,504 native positions→4,626 visual tokens/帧+2 condition tokens）；nuScenes/UniAD 2.0 预测 6 相机 4 级 FPN P3–P6（15×25 token 网格、9,000 tokens/帧，K=4@0.5s）；OpenScene/LTF 预测融合 BEV `[B,512,8,8]`（64 tokens/帧，K=4→256 tokens）。训练/数据：自研 15M clips（128 accelerators×3 clips；filled-layout 60k updates LR8.5e-4 warmup6k；sliding 8k updates LR2.8e-4 warmup1.4k K=8/F=8；延迟配置 update 3,000 cached Transformer-XL）；nuScenes 700 train scenes/28,130 keyframes（8 accelerators×1 clip；TF init 12k LR3e-4 + TF control 6k LR1e-4 + rollout 6k LR1e-4，F 2→4@1k→8@2k；checkpoint step 6,000）；OpenScene 96,031 五帧窗口/1,190 logs、152,431 cached BEV（8 accelerators；LR3e-4/warmup1,896/clip1 float32；checkpoint update 45,495，评估 autoregressive）。结果（论文 HTML v1，**未实测**）：nuScenes 150 val scenes/3,878 targets 在 0.5/1.5/2.5/4.0s：**JEPA-SIM Plan ADE/FDE 0.165/0.340、0.279/0.582、0.362/0.759、0.454/0.977（28ms/step）**，SplatAD 0.310/0.640→0.789/1.483（280ms），OmniRe 0.274/0.575→0.641/1.329（379ms），StreetGaussian 0.490/1.059→1.191/2.453（499ms），FlowSim AR 0.480/0.920→0.770/1.450，FlowSim VH 0.530/0.970→0.660/1.230（40ms）；10.0× faster than SplatAD，4s ADE/FDE 比 OmniRe 低 29.2%/26.5%、比 FlowSim VH 低 31.2%/20.6%、ADE 比 BEV warp 低 84.7%。OpenScene 11,774 targets/131 logs：**JEPA-SIM 0.293/0.743@0.5s、0.364/0.924@1.0s、0.421/1.073@1.5s（14ms）**，SplatAD 0.807/1.938（112ms），OmniRe 0.614/1.606（248ms），FlowSim VH 0.490/1.310→0.510/1.380（72ms），单步 BEV 预测 5.1× faster（14.14 vs 72.24ms）。自研 60 场景闭环对比同一冻结模型真实路测轨迹：**JEPA-SIM ADE/FDE/FVE/lat/lon/FYE/AYE = 0.848/2.545/1.037/0.244/0.721/3.51/1.77 m·m/s·m·m·°·°**，3DGS 0.964/2.945/1.255/0.292/–/3.88/2.01（361ms），3DGS+defloater 0.914/2.734/1.258/0.230/0.826/3.57/1.81（4,563ms）；6/7 指标最低（defloater lateral 0.230 更低），ADE/FDE −12.0%/−13.6%，~8.1×/102.3× faster。特征保真 Table 4：JEPA-SIM raw L1/cos 2.038/0.789@0.5s→2.461/0.687@4.0s vs SplatAD 2.970/0.563；Table 5 消融：去视觉 0.5s >2×、去布局 4s ADE +20.0%、Direct BEV 4s +78.0%/+73.8%、rollout 4s −14.3%/−14.4%、TF-only 4s 0.530/1.141。**审计要点：repo 为 source-only release，无顶层 LICENSE（README 明言 “No license for the original project code has been selected. Third-party components retain their own terms.”），无权重/数据；models/manifest.json 仅哈希元数据（v1.0.0 bundle 另发未下载）；check_release.py 0 findings；6/13 文档 CPU smoke 测试文件 64 passed/1 deselected（snapshot；完整 checkout 65 passed），其余 7 文件缺 torch 未跑。** 局限：依赖 encoder 接口与特权布局；agents 沿记录轨迹（非反应式）；特征无直接 RGB 检视、rollout 误差累积；模型自身记录轨迹一致性≠反事实物理保真/真实安全；自研仅 60 场景；非 CARLA0.9.16/B2D0.0.4/fixed-rig6V/S5/LEAD。**S7/S5：render-free 闭环仿真/特征观测预测 watchlist；不是策略/教师，does not change AlignDrive→SparseDriveV2→HiP-AD order、SafeDriveVLA fallback 或 S5 LEAD/CaRL teacher route。**

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **JEPA-SIM: Render-Free Closed-Loop Driving Simulation** |
| arXiv/状态 | **2612.27831v1**（2026-12-17；cs.CV；comments 25 pages including appendix + project page URL；无 journal ref；HTML **12 表/14 图**；PDF 未下载；paper **arXiv nonexclusive-distrib 1.0**） |
| 作者/单位 | Linqi Yang、Shengyi Chen、Mantang Guo、Xiaozhi Chen；arXiv abs/HTML v1 未印机构（GitHub 组织 ZYT-AIM；提交作者 ace.yang） |
| 项目/代码/许可 | 项目页 `https://zyt-aim.github.io/jepa-sim/`（HTTP 200）；官方 repo `https://github.com/ZYT-AIM/jepa-sim` main commit `80dcdcc03077604d7f3d98b7ba94f93237de5e53`（2026-12-18T02:26:05Z；created 2026-12-16T03:08:26Z；pushed 2026-12-18T02:26:10Z；API 14,378KB；1 star/0 forks；license None；4 commits；0 releases/0 tags；tree 198 entries/167 blobs/31 trees/2,212,242B raw）；snapshot 6 根+`code/` **157 文件/1,349,290B**（137 Python/24,223 行；6 MD；4 JS；2 CSS；1 HTML；1 JSON；1 YAML；3 TXT；2 dotfiles），排除 10 媒体（9 PNG+1 SVG，862,952B）；**无顶层 LICENSE，README 明言未选定原始项目代码 license**；含 UniAD Apache-2.0/V-JEPA 2 MIT 第三方法律文本 |
| 方法/评测 | 冻结编码器 `E` + 冻结驾驶模型 `H`；`f_θ` 从特征历史+执行运动+投影 agent/地图布局预测下一多相机特征；TF+rollout（stop-gradient）；nuScenes/UniAD、OpenScene/NAVSIM LTF、自研 7 相机 60 场景闭环；Plan ADE/FDE、执行一致性 7 指标、特征 L1/cos、延迟（不含规划/控制；PPU-ZW810E batch1 FP32 11,454 calls median） |

---

## 2. 方法/结果（论文 HTML v1，**未实测**）

- **观测接口**：`z_t=E(o_t)`，`(τ_t,m_{t+1})=H(z_t,m_t,q_t)`，`ẑ_{t+1}=f_θ(ẑ_{t-K+1:t},a_t,ℓ_{t+1})`；Real 图像只初始化 predictor history + host memory，之后预测驱动 `H` 并回填 predictor history；filled agent boxes + lane/curb polylines 在目标位姿投影到各相机、平均池化/卷积 adapter + zero-init projection；`E`/`H` 冻结但 `H` 更新 memory；相机特征接口保留原生融合/时序 memory。
- **训练**：标准化特征 L1（Eq 4）；teacher-forced 所有前缀（Eq 5）；rollout 用自身预测滑窗+stop-gradient（Eq 6），`L_train=(L_TF+Σ_{k=2..F} d(ẑ_{t+k},z_{t+k}))/F`；所有目标仍为真实图像特征；`F=1` 退化 TF-only。
- **模型/数据**：8 blocks/width384/6heads/MLP1536/GELU/RoPE；自研 DINOv3 ViT-S/16+ 7 相机 5 组（front wide 24×120、front telephoto 24×56、side fisheyes 2×60×80、front/rear fisheyes 2×30×40、rear pinhole 38×60）、18,504 native positions→4,626 tokens/帧+2 condition tokens；15M clips/16 帧窗口@200ms/128 accelerators×3 clips/AdamW β(.9,.999) wd .04 clip5 bfloat16（filled 60k updates LR8.5e-4 warmup6k；sliding 8k LR2.8e-4 warmup1.4k K=8/F=8；延迟配置 update3k cached Transformer-XL）；nuScenes 6 相机 4 级 FPN P3–P6（native 116×200/58×100/29×50/15×25；patch 8/4/2/1→15×25，9,000 tokens/帧；K=4@0.5s；700 train scenes/28,130 keyframes；8 accelerators×1 clip；TF init12k LR3e-4、TF control6k LR1e-4、rollout6k LR1e-4、F 2→4@1k→8@2k；checkpoint step6000）；OpenScene LTF 融合 BEV `[B,512,8,8]`（64 tokens/帧，K=4=256；96,031 五帧窗口/1,190 logs/152,431 cached BEV；8 accelerators；LR3e-4/warmup1,896/clip1 float32；TF checkpoint update45,495，评估 autoregressive）。
- **Table 1 nuScenes（150 val scenes/3,878 targets/offset）**：SplatAD 0.310/0.640、0.701/1.303、0.758/1.425、0.789/1.483（280ms=render139+encode141）；OmniRe 0.274/0.575、0.562/1.128、0.617/1.242、0.641/1.329（379ms）；StreetGaussian 0.490/1.059→1.191/2.453（499ms）；BEV warp 0.570/1.048→2.965/5.058；FlowSim AR 0.480/0.920→0.770/1.450；FlowSim VH 0.530/0.970→0.660/1.230（40ms）；**JEPA-SIM 0.165/0.340、0.279/0.582、0.362/0.759、0.454/0.977（28ms）**；4s ADE/FDE 比 OmniRe 低 29.2%/26.5%、比 FlowSim VH 低 31.2%/20.6%、ADE 比 BEV warp 低 84.7%；10.0× faster than SplatAD。
- **Table 2 OpenScene（11,774 targets/131 logs）**：SplatAD 0.807/1.938（112ms）；OmniRe 0.614/1.606（248ms）；StreetGaussian 0.923/2.403（362ms）；FlowSim AR 0.380/1.000、0.490/1.310、0.550/1.470（60ms）；FlowSim VH 0.490/1.310、0.500/1.350、0.510/1.380（72ms）；**JEPA-SIM 0.293/0.743、0.364/0.924、0.421/1.073（14ms）**；0.5s ADE 比 FlowSim AR 低 22.9%，1.5s ADE/FDE 比 FlowSim VH 低 17.5%/22.2%；单步 BEV 14.14 vs 72.24ms（5.1×）。
- **Table 3 自研 60 场景闭环（vs 同模型真实路测执行）**：3DGS-in-house 0.964/2.945/1.255/0.292/–/3.88/2.01/361ms；3DGS+defloater 0.914/2.734/1.258/0.230/0.826/3.57/1.81/4,563ms；**JEPA-SIM 0.848/2.545/1.037/0.244/0.721/3.51/1.77/45ms**；6/7 指标最低（defloater lateral 0.230 更低）；ADE/FDE 比 3DGS 低 12.0%/13.6%，~8.1×/102.3× faster。
- **Table 4/5 与补充**：特征 raw L1/cos JEPA-SIM 2.038/0.789@0.5s→2.461/0.687@4.0s vs SplatAD 2.970/0.563 常数；夜间 SplatAD 渲染漏过路车，冻结 UniAD 从 JEPA-SIM 特征检测到（Fig6）。消融 0.5/1.5/2.5/4.0s：w/o visual 0.374/0.774…0.526/1.107；w/o layout 0.192/0.388…0.545/1.129；single-frame 0.174/0.356…0.464/0.993；w/o map 0.174/0.348…0.459/0.988；direct BEV 0.459/0.851…2.059/3.729；TF-only 0.164/0.340…0.530/1.141；Full 0.165/0.340…0.454/0.977；去视觉 0.5s >2×、去布局 4s ADE +20.0%、direct BEV 4s +78.0%/+73.8%、rollout 4s −14.3%/−14.4%。Table S5 自研 60 takeover clips：real-image TF 0.713/0.078/0.287/0.698，3DGS 1.269/0.130/0.570/1.338，JEPA single-step TF 0.743/0.083/0.312/0.736（距真实仅 0.030m ADE），autoregressive 1.259/0.133/0.563/1.306。S2/S4 优化配置、S6/S7 per-level 特征、S8 布局可视化；LLM usage：GPT-6 Astra via OpenAI Codex 辅助文稿/代码。
- **局限**：依赖 encoder 接口与特权场景布局；周围 agent 沿记录轨迹、非反应式；特征无直接 RGB 检查、rollout 误差累积；与记录真实执行的一致性≠反事实物理保真/真实安全；自研仅 60 场景且参考是同一模型记录轨迹；无 CARLA/6V radar+LiDAR/S5/LEAD；**未实测**。

---

## 3. 代码/许可/审计/边界

1. **官方 repo**：`https://github.com/ZYT-AIM/jepa-sim`（项目页/README 链接），main `80dcdcc03077604d7f3d98b7ba94f93237de5e53`（2026-12-18T02:26:05Z；4 commits；0 releases/0 tags；created 2026-12-16T03:08:26Z；pushed 2026-12-18T02:26:10Z；API 14,378KB；1 star/0 forks；license None）；commits: 80dcdcc Link arXiv+BibTeX、06837a1 Link demos/source-only audit、e45a442 clarify checkpoint availability、68c11d0 initial release。备用 `MatlabChen/JEPA-SIM` 未从论文/项目页链接，不视为官方。
2. **快照**：6 根文件（`FACTS.json`、`repo_audit.json`、`ABSTRACT.md`、`SOURCE.md`、`commits.txt`、`cpu_check_output.txt`）+ `code/` **157 文件/1,349,290B**（137 Python/24,223 行；6 MD；4 JS；2 CSS；1 HTML；1 JSON；1 YAML；3 TXT；.gitattributes/.gitignore）；排除 10 媒体（9 PNG+1 SVG，862,952B）；无 symlink/权重/数据/视频/PDF；`models/manifest.json` 仅 bundle 元数据/哈希，无权重。
3. **许可**：paper arXiv nonexclusive-distrib 1.0；repo **无顶层 LICENSE**，README 明言 “No license for the original project code has been selected. Third-party components retain their own terms.”；GitHub API license None；内置 `licenses/UniAD-Apache-2.0.txt`、`licenses/V-JEPA2-MIT.txt`、`THIRD_PARTY_NOTICES.md`；外部 FlowSim（pin 98f794c）、NAVSIM/nuPlan、nuScenes、OpenScene、MMDetection3D/MMCV/MMEngine、SplatAD/OmniRe/StreetGaussians、Difix、timm、UniAD2.0_R101_nuScenes HF、LTF/FlowSim checkpoints、数据集各自条款；**无权重/数据**。
4. **CPU-only 审计（2026-12-18）**：137 Python AST（24,223 行）、1 YAML safe_load、1 JSON parse、`tools/check_release.py`（全 checkout 167 文件 0 findings；snapshot code 157 文件 0 findings）、`uniad/jepa_deps/jepa_layout_renderer.py` self-check PASS；6/13 文档 CPU smoke 测试文件完整 checkout **65 passed**；snapshot（排除媒体）**64 passed, 1 deselected**（`tools/test_release.py` image-digest 测试需被排除 PNG；test_release 16/17 selected、protocol 5、aggregation 2、merge 11、agreement 28、cost 2）；其余 7 文件缺 torch/torchvision 阻塞（ModuleNotFoundError；`navsim/test_parallel_helpers.py` 6 passed/5 failed）；`layout_adapter.py` 因缺 torch 未跑；无 GPU/CUDA/MMDetection3D/FlowSim/nuScenes/OpenScene/DINOv3/UniAD/LTF/CARLA；无 `__pycache__`/`.pyc`/`.pytest_cache`。
5. **边界**：无渲染特征空间闭环仿真评估框架/研究代码（UniAD/NAVSIM/自研），不是 S7 fixed-rig 策略、非 CARLA0.9.16/B2D0.0.4、非 S5 work-zone/LEAD；无权重/数据、无顶层 license；不改 S7/S5 路线。

---

## 4. 对 S7/S5 的判断

**S7/S5：render-free 闭环仿真/特征观测预测 watchlist；不是部署候选/教师。**
- 可借鉴：用冻结驾驶模型的中间特征作为仿真接口，绕过 RGB 渲染+重编码；执行运动+投影布局条件化与预测历史 rollout 训练；闭环评估协议（同一模型真实图 plan 一致性、真实执行一致性、特征保真、延迟）；明确区分 open-loop log 一致性与闭环执行一致性；与 SplatAD/OmniRe/FlowSim 对比及 visual/layout/rollout/direct-BEV 消融。
- 不可直接用于 S7/S5：仅 UniAD(nuScenes)/camera-only LTF(OpenScene)/自研 7 相机；不是 S7 fixed-rig 6V+5 radar/LiDAR 或 CARLA0.9.16/B2D0.0.4；依赖特权场景布局和记录 agent 轨迹（非反应式交通）；无 CARLA/S5/LEAD；repo 仅源 release、无顶层 license、无权重/数据；训练自研 128 accelerators×3 clips、公共适配器 8 accelerators；推理单 GPU；需 PyTorch/MMDetection3D/FlowSim+NAVSIM 栈；**未实测**。
- **does not change AlignDrive→SparseDriveV2→HiP-AD order, SafeDriveVLA fallback, or S5 LEAD/CaRL teacher route.**

---

## 5. 校验

`experiments/ad_models/test_jepasim_contract.py` 已运行通过（CPU-only；无 GPU/CUDA/CARLA/权重/数据）：
- snapshot 6 根+`code/` 157 文件/1,349,290B（137 Python/24,223 行；6 MD；4 JS；2 CSS；1 HTML；1 JSON；1 YAML；3 TXT；2 dotfiles）；排除 10 媒体；无权重/数据/视频/PDF/symlink；无 `__pycache__`/`.pyc`/`.pytest_cache`。
- 137 Python AST、1 YAML、1 JSON、`check_release.py`、layout renderer self-check、6 文件 64 pytest passed/1 deselected（snapshot；完整 checkout 65）；`cpu_check_output.txt` 与测试 stdout 完全一致。
- 断言覆盖 paper/项目页/repo/commit/无顶层 license/无权重/manifest/README/docs/表格数值/局限/路线不变。

---

## 6. 证明了什么 / 没证明什么

### 证明

- arXiv 2612.27831v1（2026-12-17，cs.CV，25 pages incl appendix，HTML 12 表/14 图，paper arXiv nonexclusive-distrib 1.0，4 作者，无机构）；项目页 HTTP 200 链接官方 repo；GitHub ZYT-AIM/jepa-sim main 80dcdcc...（2026-12-18，4 commits，0 releases，API 14,378KB，1 star/0 forks，license None，tree 198 entries/167 blobs/2,212,242B raw）；snapshot 157 文件/1,349,290B；README 未选定顶层 license；无权重/数据；CPU 137 AST/1 YAML/1 JSON/check_release/64 tests pass（完整 checkout 65）；未实测。
- JEPA-SIM 方法、训练、Tables 1–5/S1–S8 数值、延迟、局限与 S7/S5 watchlist；未实测。

### 没证明

- 任何 GPU/CUDA/MMDetection3D/FlowSim/NAVSIM/nuScenes/OpenScene/DINOv3/UniAD/LTF 运行、权重加载、训练/推理、图 1–6/S1–S8 或 Tables 1–5/S1–S7 复现、延迟复测、CARLA0.9.16/B2D0.0.4/fixed-rig6V/S5/LEAD 集成或真实车/安全认证；**未实测**。
