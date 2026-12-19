# FocusFormer3D（arXiv 2612.28607v1；University of Freiburg；冻结 objectness heatmap 引导四叉树自适应 patch + 硬 token 预算 + 打包变长 EVA-02 ViT + 逐 token SimFPN 等价重建；Sparse4Dv3 512×1536 tokens 3072→376（8.2×）/inference 756→224 ms（3.4×）/NDS 66.5→65.8；nuScenes tracking + Argoverse 2 150m；12 表/8 图；paper arXiv nonexclusive-distrib 1.0；项目页 Code (soon)/无 repo、GitHub 搜索 0，snapshot 4 metadata files only；S7/S5 camera-only 3D 检测/跟踪高分辨率 token 效率 watchlist）

更新：2026-12-18  
来源：arXiv **2612.28607v1**（提交 2026-12-17；cs.CV + cs.RO；无 comments field；无 journal ref；完整 HTML 855,343 bytes，**12 表/8 图**（Tables 1–12；Figures 1–8）；PDF 未下载、页数未本地核验；paper **arXiv nonexclusive-distrib 1.0**）；3 作者 Theo Zimmermann*、Markus Käppeler*、Abhinav Valada（University of Freiburg；* 共同一作）；项目页 https://focusformer3d.cs.uni-freiburg.de HTTP 200（48,335B；显示 arXiv (soon)、Video、Results、**Code (soon)**、BibTeX；无 GitHub/HF 链接）；论文称“We publicly release the code and trained models at focusformer3d.cs.uni-freiburg.de”，但 2026-12-18 项目页仍为 Code (soon)、无 repo 链接，GitHub 精确标题/FocusFormer3D 搜索 **total_count 0**；无代码/权重/数据/PDF 下载，snapshot **4 元数据文件**（`ABSTRACT.md`、`FACTS.json`、`SOURCE.md`、`repo_audit.json`；无 `code/`、`cpu_check_output.txt`、`commits.txt`）。

结论先行：自动驾驶相机 3D 检测/跟踪受益于大预训练 ViT（EVA-02）+ 高分辨率输入，但计算/延迟大。**FocusFormer3D** 用**学到的 class-agnostic 深度加权 objectness heatmap** 引导**自适应四叉树 patch 划分**：目标区域细 patch、背景/近处大 patch，按最大 heatmap 响应递归分裂至深度 L，并以每相机图像**硬 token 预算 T**（best-first 分配热点）限制最坏延迟。叶子缩放到 ViT 原生 patch size p×p 后经 EVA-02 patch embedding 打包为变长序列（Morton 顺序、跨视角 block-diagonal attention mask；按叶子 level 插值 abs pos embedding + 连续位置 RoPE，而非窗口 padding）；轻量 frozen heatmap network（ViT-Adapter Spatial Prior Module 4-level pyramid 4–32/128ch + 上采样 3×3 conv/pixel shuffle/sigmoid；远距变异加第二 decoder）；**Token Neck** 用逐 token linear/pixel-shuffle 数学等价重建 SimFPN 稠密多尺度特征，neck 延迟 51.4→20.6 ms（−59.9%）、E2E 254.8→223.6 ms（−12.2%）且 NDS 不变；检测/跟踪头可直接用 Sparse4Dv3（streaming tracking-by-attention）或 StreamPETR。数据/训练：nuScenes/Argoverse 2 验证；Sparse4Dv3 训练配方（AdamW/cosine/500 warmup/mixed precision/EVA-02 ViT-L + COCO/Objects365；lr 2e-4（384×768 为 1.5e-4）/backbone 0.1×/clip5/drop path .3/batch32（384×768 与 Ar2 为 24）/100 epochs nuScenes、80 epochs Ar2@2Hz/queries 900→1800）；heatmap network 50 epochs/batch32/lr2e-4/δ=.1/foreground 2× loss weight；配置 L=4@384×768、L=5@512×1024/1536；nuScenes τ=.325/T=1024（384×768 为 T=512）；Ar2 τ=.30/T=768；far-range 1024×2048/L=6/T=2048/第二 heatmap decoder >50 m/per-level thresholds (.117,.118,.082,.041,.0036)；延迟单 RTX3090 batch1 FP32（Table1/3/4 TF32 matmul；Table2 SToRe3D protocol TF32 off+profiler）。结果（论文 HTML v1，**未实测**）：**Sparse4Dv3 512×1536→FocusFormer3D tokens 3072→376（8.2× fewer）/inference 756→224 ms（3.4×）/NDS 66.5→65.8（−0.7）/mAP 58.5→57.3**。Table 1：384×768 Sparse4Dv3 64.2/54.6（331.3/285.9/337.3 ms）→Focus 62.9/52.4（107.4[−67.6%]/65.0[−77.3%]/165.0[−51.1%]）；512×1536 66.5/58.5（755.9/700.7/773.1）→65.8/57.3（223.6[−70.4%]/173.1[−75.3%]/357.5[−53.8%]）；StreamPETR 384×768 59.6/50.9→Focus(StreamPETR) 61.0/51.7（127.6[−63.8%]/82.7[−74.2%]/180.2[−49.7%]）；Table 2 SToRe3D protocol：384×768 64.2/54.6/2.1 FPS/516.6 p99→62.9/52.4/5.5（+160.7%）/197.1（−61.9%）；512×1536 66.5/58.5/0.9/1134.5→65.8/57.3/3.1（+240.8%）/453.2（−60.0%）；Table 3 tracking 512×1536 AMOTA .657→.605（384×768 .608→.582）；Table 4 Ar2 150m：512×1024 Sparse4Dv3 24.1/31.8（900.4 ms）→Focus 22.4/29.7（230.2[−74.4%]）；far-range 1024×2048 24.8/32.9（525.3 ms）超 Far3D 1536×1536 23.9/31.6（4652.6 ms，~8.9× faster）。Table 5 消融（512×1536）：entropy split 59.12 NDS（−6.70）/+patch correction 59.30/token pruning 65.20（−0.62）/oracle heatmap 70.54（+4.72）/binary targets 63.30（−2.52）；Table 7 compute：384×768 Sparse4Dv3 5144 GFLOPs/1934MB vs Focus 942（−81.7%）/1791MB（−7.4%），512×1536 12954→2638（−79.6%）/4006→2658MB（−33.6%）；Table 6 reconstruction、Table 8 组件延迟、Table 11 range、Table 12 weather（rain 512×1536 70.8 NDS/63.1 mAP/0.705 AMOTA vs Sparse4Dv3 70.5/63.6/0.700；night 40.5/35.0/.547 vs 40.7/33.9/.569）。局限：heatmap supervision 面向 3D detection；未来 HD mapping/3D occupancy；oracle heatmap 超过 dense Sparse4Dv3；探索 heatmap 架构/更大预训练；class mean AP 57.3 vs 58.5（pedestrian/motorcycle/bus/cone 下降，truck/trailer/construction vehicle/barrier 升）；512×1024 Ar2 低于 Sparse4Dv3（−1.7 CDS/−2.1 mAP）；无 CARLA/闭环/实车；项目页 Code (soon)/无 repo/权重/代码；**未实测**。**S7/S5 camera-only 3D detection/tracking/objectness-guided token 效率/四叉树/打包 ViT/高分辨率远距感知 watchlist；非策略/教师；不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线；未实测**。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **Objectness-Guided Adaptive Patch Tokenization for Efficient 3D Object Detection and Tracking**（**FocusFormer3D**） |
| arXiv/状态 | **2612.28607v1**（2026-12-17；cs.CV + cs.RO；无 comments/journal ref；完整 HTML 855,343B，**12 表/8 图**；PDF 未下载；paper **arXiv nonexclusive-distrib 1.0**） |
| 作者/单位 | Theo Zimmermann*、Markus Käppeler*、Abhinav Valada — University of Freiburg；* 共同一作 |
| 项目/代码/许可 | 项目页 https://focusformer3d.cs.uni-freiburg.de HTTP 200（Code (soon)；无 GitHub/HF 链接）；论文称代码/模型将公开；2026-12-18 GitHub 精确标题/FocusFormer3D 搜索 0；snapshot 4 metadata files only；无代码/权重/数据/License；paper arXiv nonexclusive-distrib 1.0；外部 nuScenes/Argoverse 2/EVA-02/Sparse4Dv3/StreamPETR/SEPatch3D/ToC3D/SToRe3D/Far3D/APT/ViT-Adapter/SimFPN/CenterPoint 等各自条款 |
| 方法/评测 | 冻结 objectness heatmap 网络 + 自适应四叉树 patch（硬 token 预算）+ 打包变长 ViT（EVA-02 ViT-L）+ 逐 token SimFPN 等价重建 + Sparse4Dv3/StreamPETR 头；nuScenes detection/tracking、Argoverse 2 150 m；单 RTX3090 batch1 FP32；**未实测** |

---

## 2. 方法/结果（论文 HTML v1，**未实测**）

- **Heatmap**：class-agnostic 深度加权 objectness heatmap；Spatial Prior Module of ViT-Adapter encoder（4-level pyramid strides 4–32、128ch、1×1 lateral、top-down bilinear add、learned channel collapse/upscale、3×3 conv 4ch + pixel shuffle 到 half-res + sigmoid；第二 decoder 用于远距 >50 m）；GT target：投影 8 个 3D box 角点到各相机、2D box 缩放 0.8、像素值 `H=2σ(δ d̄)−1`（d̄=mean 相机帧深度，δ=.1；far-to-near overwrite）；heatmap network 50 epochs/batch32/lr2e-4/foreground 2× weight+小/细类加权。
- **Quadtree/packed ViT**：base cell `p·2^{L-1}`（p=16，L=4→128）；cell 内 max heatmap > τ 则四分裂至最大深度 L；硬 token 预算 T/camera，best-first 先分热点；叶子 resize 到 p×p 后 EVA-02 patch embedding；位置显式：abs pos embedding 按 level bicubic 插值、RoPE 用连续叶子坐标；跨视角 sequence packing + block-diagonal attention mask（避免 window padding）；Token Neck 逐 token 计算 1×1/LayerNorm/GELU、转置卷积→linear+pixel shuffle、2×2 stride2 conv→linear、最后 scatter dense multi-scale features 等价 SimFPN；head Sparse4Dv3 / StreamPETR（detection/tracking-by-attention）。
- **Config/training**：Sparse4Dv3 recipe AdamW/cosine/500 warmup/mixed precision；EVA-02 ViT-L 预训练 COCO/Objects365；lr 2e-4（384×768 1.5e-4），backbone 0.1×，clip5，drop path .3，batch32（384×768/Ar2 24）；100 epochs nuScenes/80 epochs Ar2@2Hz；Ar2 queries 900→1800；L=4@384×768，L=5@512×1024/512×1536；nuScenes τ=.325/T=1024（384×768 T=512）；Ar2 τ=.30/T=768；far-range 1024×2048/L=6/T=2048/second decoder >50 m/per-level τ (.117,.118,.082,.041,.0036)；延迟单 RTX3090 batch1 FP32；Table1/3/4 TF32 matmul，Table2 TF32 off+profiler。
- **Table 1/2**：见上 headline；Table 1 384×768 Focus 62.9/52.4（107.4/65.0/165.0 ms）vs Sparse4Dv3 64.2/54.6（331.3/285.9/337.3 ms）；512×1536 Focus 65.8/57.3（223.6/173.1/357.5）vs Sparse4Dv3 66.5/58.5（755.9/700.7/773.1）；StreamPETR 384×768 59.6/50.9→Focus(StreamPETR) 61.0/51.7（127.6/82.7/180.2）；StreamPETR 512×1536 62.5/54.8→Focus(StreamPETR) 62.5/53.9（319.2/217.1/412.5）；Table 2 SToRe3D protocol 384×768 5.5 FPS(+160.7%)/p99 197.1(−61.9%) vs Sparse4Dv3 2.1/516.6；512×1536 3.1 FPS(+240.8%)/453.2(−60.0%) vs 0.9/1134.5。
- **Table 3 tracking**：Sparse4Dv3 384×768 AMOTA .608/.962/recall .688/MOTA .541 vs Focus .582/.997/.664/.512；512×1536 Sparse4Dv3 .657/.880/.725/.591 vs Focus .605/.991/.683/.535；StreamPETR 384×768 .559→Focus(StreamPETR) .575；512×1536 .601→.605。
- **Table 4 Argoverse 2 150m**：Sparse4Dv3 512×1024 24.1 CDS/31.8 mAP（900.4/828.0/976.8 ms）→Focus 22.4/29.7（230.2[−74.4%]/162.3[−80.4%]/310.2[−68.2%]）；Far3D 1536×1536 23.9/31.6（4652.6/4481.7/4692.2）→Focus far-range 1024×2048 **24.8/32.9**（525.3/442.3/753.7，~8.9× faster）；StreamPETR 640×960 19.0/25.7→SEPatch3D-fast 18.5/25.3/SEPatch3D-faster 18.1/24.8。
- **Table 5/6/7/8**：Table5 entropy split 59.12(−6.70)/47.63(−9.70)/AMOTA .488(−.165)/190.9ms；+patch correction 59.30/47.84/.505；token pruning 65.20(−.62)/56.20(−1.13)/.647；oracle heatmap 70.54(+4.72)/65.39(+8.06)/.718；binary targets 63.30(−2.52)/53.01(−4.32)/.593；Table6 neck 51.4→20.6ms(−59.9%)/E2E 254.8→223.6ms(−12.2%) NDS 65.82 不变；Table7 384×768 Sparse4Dv3 336.7M/5144 GFLOPs/1934MB→Focus 338.6M/942(−81.7%)/1791MB(−7.4%)；512×1536 12954→2638(−79.6%)/4006→2658MB(−33.6%)；Table8 E2E 757.9→230.4ms（3.3×）；ViT-L blocks 649.9→123.5ms（5.3×）；MLP 310.4→40.9ms（7.6×）；heatmap 28.2/encoder 18.1/decoder 10.0ms。
- **Table 11/12**：Ar2 512×1024 <50m 46.7 mAP/36.0 CDS vs Sparse4Dv3 49.2/38.4，50–150m 8.1/5.6 vs 9.4/6.6；far-range 1024×2048 <50m 49.1/38.1，50–150m 11.9/8.3，full 32.9/24.8；rain 512×1536 70.8 NDS/63.1 mAP/.705 AMOTA vs 70.5/63.6/.700；night 40.5/35.0/.547 vs 40.7/33.9/.569；day 65.3/56.6/.654 vs 66.2/58.2/.672；class-wise mean AP 57.3 vs 58.5（pedestrian/motorcycle/bus/traffic cone 下降，truck/trailer/construction vehicle/barrier 上升）。
- **局限**：heatmap supervision 面向 3D object detection；未来 online vectorized HD mapping/3D occupancy prediction；oracle heatmap 超过 dense Sparse4Dv3；探索替代 heatmap 架构/更大规模预训练；无 CARLA/闭环/实车；代码/权重未发布（项目页 Code soon）；**未实测**。

---

## 3. 代码/许可/审计/边界

1. **代码可用性**：项目页 focusformer3d.cs.uni-freiburg.de HTTP 200（48,335B），显示 Code (soon)，无 GitHub/HF/repo 链接；论文称公开代码/模型但未提供可用 repo；2026-12-18 GitHub 精确标题/FocusFormer3D 搜索 total_count 0；snapshot 4 metadata files only（无 `code/`、`cpu_check_output.txt`、`commits.txt`）。
2. **许可**：paper **arXiv nonexclusive-distrib 1.0**（HTML "arXiv.org perpetual non-exclusive license"）；无代码/权重 LICENSE；外部 nuScenes/Argoverse 2/EVA-02/Sparse4Dv3/StreamPETR/SEPatch3D/ToC3D/SToRe3D/Far3D/APT/ViT-Adapter/SimFPN/CenterPoint 等各自条款未下载。
3. **CPU-only 审计（2026-12-18）**：arXiv v1 abs/完整 HTML（855,343B；12 表/8 图）+ 项目页 HTTP 200 + GitHub 搜索 0；snapshot 4 metadata files only；无代码可执行；无 FocusFormer3D/EVA-02/Sparse4Dv3/nuScenes/Argoverse2/GPU/CARLA 运行；无 caches；`test_focusformer3d_contract.py` 通过。
4. **边界**：nuScenes/Argoverse 2 离线 camera-only 3D detection/tracking 效率方法，非 CARLA/闭环/策略/教师、非 S7 fixed-rig 6V+5 radar/S5/LEAD；不改 S7/S5 路线。

---

## 4. 对 S7/S5 的判断

**S7/S5：camera-only 3D 检测/跟踪的 objectness-guided 自适应 patch/四叉树 token 化、高分辨率远距感知效率 watchlist；不是部署策略/教师。**
- 可借鉴：冻结轻量 heatmap 预测 objectness 深度加权图 → 四叉树局部 patch size + 硬 token 预算限制最坏延迟；打包变长 ViT + 连续位置 RoPE/block-diagonal mask；逐 token 等价 SimFPN 重建降 neck 延迟；Sparse4Dv3/StreamPETR 双骨干泛化；nuScenes/Argoverse 2 + 远距 1024×2048 配置与 class/range/weather 消融；相对 dense Sparse4Dv3 E2E −67.6%/−70.4% 延迟、GFLOPs −81.7%/−79.6% 的准确率-效率报告。
- 不可直接用于 S7/S5：仅相机 3D 检测/跟踪（无规划/CARLA/闭环/实车）；nuScenes/Argoverse 2 离线验证；无公开代码/权重/数据（Code soon，no repo）；heatmap 未覆盖 HD map/occupancy；512×1024 Ar2 低于 Sparse4Dv3、夜间/certain classes 退化；单 RTX3090 延迟非本机；无 fixed-rig 6V/S5 work-zone/LEAD；无本地复现；**未实测**。
- **does not change AlignDrive→SparseDriveV2→HiP-AD order, SafeDriveVLA fallback, or S5 LEAD/CaRL teacher route.**

---

## 5. 校验

`experiments/ad_models/test_focusformer3d_contract.py` 已运行通过（CPU-only；无 GPU/CUDA/权重/数据/CARLA）：
- snapshot 仅 4 个元数据文件（`ABSTRACT.md`、`FACTS.json`、`SOURCE.md`、`repo_audit.json`）；无 `code/`、`cpu_check_output.txt`、`commits.txt`、`__pycache__`、`.pyc`、`.pytest_cache`。
- 关键事实、数值、未实测、S7/S5 路线断言通过。
