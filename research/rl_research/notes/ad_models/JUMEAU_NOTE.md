# JUMEAU：联合 BEV 地图-视角视频扩散的场景生成（arXiv 2612.29057v1；华为 Noah's Ark/巴黎古斯塔夫·埃菲尔大学/Mines Paris；24 通道 BEV map VAE + Wan 2.1 T2V-1.3B DiT 联合去噪；nuPlan map mIoU 87.45 / image FID 33.35 / alignment mAP 19.00；Waymo/nuScenes 无微调 mIoU 84.91/85.50；10 表/11 图，CC BY-NC-SA 4.0；无代码/权重/数据 URL，GitHub 搜索 0，snapshot 4 metadata files only；S7/S5 场景生成/地图-视频对齐 watchlist）

更新：2026-12-19  
来源：arXiv **2612.29057v1**（提交 2026-12-17；cs.CV；无 comments；无 journal ref；HTML **10 表/11 图**（Tables 1–10；Figures 1–11）；PDF 未下载、页数未本地核验；paper **CC BY-NC-SA 4.0**）；10 作者 Thang-Anh-Quan Nguyen（Noah's Ark, Huawei Paris Research Center；COSYS, Gustave Eiffel University）、Fusang Wang（Noah's Ark；Center for Robotics, Mines Paris - PSL）、Nathan Piasco/Luis Roldão/Moussab Bennehar/Dzmitry Tsishkou（Noah's Ark）、Laurent Caraffa（LASTIG, IGN-ENSG, Gustave Eiffel University）、Fabien Moutarde（Mines Paris - PSL）、Jean-Philippe Tarel/Roland Brémond（COSYS, Gustave Eiffel University）；HTML 未打印邮箱；无自有项目页/代码/权重/数据 URL（HTML 仅外部 DriveDreamer2/X-Scene GitHub 链接）；无自有 release 声明；2026-12-19 GitHub 精确标题/相关短语搜索 **total_count 0**；snapshot **4 元数据文件**（`ABSTRACT.md`、`FACTS.json`、`SOURCE.md`、`repo_audit.json`；无 `code/`、`cpu_check_output.txt`、`commits.txt`）；无代码/权重/数据/PDF 下载。

结论先行：现有 driving 视频扩散多依赖预定义 map layout，限制新场景合成。**JUMEAU** 用**统一多模态扩散框架联合生成 BEV map layout 与 perspective driving video**：地图表示为 64m×64m（ego 中心）、256×256 raster（0.25 m/px）的 **24 通道** BEV（lanes/roads/crosswalks/walkways/vehicles/pedestrians mask + 每类 10-d agent 属性 p/x,y,z/heading biternion/l,w,h/velocity）；**map VAE** 由 pretrained Wan 2.1 VAE 初始化（24 通道 I/O、3D causal conv、压缩 384=4×T/8²spatial/1.5×channel，两倍于 SLEDGE 的视频压缩效率；BCE mask 1+L1 attr 10+KL 1e-6；200k iter/batch16/AdamW 1e-4/4×H200 等效）；**DiT** 在冻结 image/map VAE latent 上以 Wan 2.1 T2V-1.3B 为骨干（冻结 T5），每 block 先 **inter-modal attention**（map↔image 同 timestep）再 intra-modal spatiotemporal self-attention、text cross-attention、FFN，配合 shared temporal compression 与 3D RoPE；rectified flow（logit-normal shift s=3、CFG dropout 10%、map+image velocity loss、AdamW 1e-4/wd1e-2、300k iter/batch32/4×H200 等效；推理 25 步/CFG 4.5）。二值 mask 条件化实现 map-to-image / image-to-map；map 编辑可控制 agent（增删/位姿/尺寸/速度）、road（删 crosswalk）、ego-action（直行/右转）、appearance；可微调迁移到 nuScenes/Waymo 风格。评测：nuPlan train/val、nuScenes/Waymo val 无微调 map VAE、nuScenes val 条件生成；MonoCoP（mAP@{0.5,1,2,4}m/BEV IoU/2D IoU）+ BEVFusion（road/crosswalk IoU）微调测 alignment。结果（论文 HTML v1，**未实测**）：**Table 2** map VAE mIoU **87.45**（R99.57/X95.04/S96.95/V92.72/P52.97；vehicle position error **0.1249m** vs SLEDGE 1.2486m；RGB VAE 86.29；SLEDGE 60.05）；**Table 3** image **FID 33.35/FVD 314.93**（UMGen 53.26/453.82；SLEDGE 无 image），map FID 40.04/FVD 207.98/Prec 60.66/Rec 58.40（UMGen 62.59/236.05/60.55/24.78）；**Table 4** vehicle boxes JSD .12、off-road **12.57%** 最接近 GT 10.82%、collision **4.17%** 次低（UMGen 3.86/off-road .72）；**Table 5** alignment Ours **mAP 19.00/BEV IoU 31.12/2D IoU 34.98/road 88.81/crosswalk 48.86**（UMGen 12.29/15.07/19.79/81.51/26.40；w/o multi-modal attn .20/2.33/3.03/60.79/3.46；w/o P.E. 2.88/11.25/12.99/80.24/37.03）；**Table 8** 无微调 Waymo mIoU **84.91** vs SLEDGE 54.19、nuScenes **85.50** vs 53.70；**Table 9** attribute rasterization MSE×10⁻² 1.57/.01/.44 vs box-fit 72.90/1.73/54.86；**Table 10** nuScenes 条件生成 image FID 26.62/FVD 242.91（DriveDreamer 52.60/452.00；WoVoGen 27.60/417.70），image-to-map vehicle F1 73.94/road 86.78/crosswalk 53.83（BEVFusion 54.06/85.73/44.35）。局限：行人像素少难重建、伪影传播；单一 latent 混合 road/agents，不能独立生成/操作（如 predefined road 上生成 agent 轨迹的 planning）；未来更长 horizon/多相机/map 作结构化 memory。paper **CC BY-NC-SA 4.0**（非商用/相同方式共享）；无代码/权重/数据；无 nuPlan/nuScenes/Waymo/Wan/H200/GPU/CARLA 运行；**未实测**。**S7/S5 联合 map-video 场景生成/map 控制编辑/跨数据集泛化 watchlist；非策略/教师；不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线**。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **JUMEAU: Joint Diffusion for Map-Ego Alignment in Urban Scene Generation** |
| arXiv/状态 | **2612.29057v1**（2026-12-17；cs.CV；无 comments；无 journal ref；HTML **10 表/11 图**；PDF 未下载；paper **CC BY-NC-SA 4.0**） |
| 作者/单位 | Thang-Anh-Quan Nguyen、Fusang Wang、Nathan Piasco、Luis Roldão、Moussab Bennehar、Dzmitry Tsishkou、Laurent Caraffa、Fabien Moutarde、Jean-Philippe Tarel、Roland Brémond — Noah's Ark, Huawei Paris Research Center；COSYS/LASTIG, Gustave Eiffel University；Center for Robotics, Mines Paris - PSL；HTML 未打印邮箱 |
| 项目/代码/许可 | 无自有项目页/代码/权重/数据 URL；HTML 仅外部 DriveDreamer2/X-Scene GitHub 链接；无自有 release 声明；2026-12-19 GitHub 搜索 0；snapshot 4 metadata files only；paper **CC BY-NC-SA 4.0**；外部 nuPlan/nuScenes/Waymo/py123D/Wan 2.1/UMGen/SLEDGE/ScenarioDreamer/MonoCoP/BEVFusion/DriveDreamer/WoVoGen/X-Scene 各自条款未下载 |
| 方法/评测 | 24-ch BEV map VAE（Wan 2.1 VAE 初始化，64m×64m/256×256）+ Wan 2.1 T2V-1.3B DiT（inter-modal attention + intra-modal spatiotemporal attention + 3D RoPE + rectified flow）；nuPlan/nuScenes/Waymo；FID/FVD/JSD/alignment/attribute recovery；**未实测** |

---

## 2. 方法/结果（论文 HTML v1，**未实测**）

- **Map 表示**：64m×64m ego-centered BEV raster 256×256（0.25m/px），C_M=24 通道：lanes/roads/crosswalks/walkways/vehicles/pedestrians 二值 mask + agent 属性（存在概率 p，中心 x,y,z，heading biternion cos/sin，box l,w,h，速度 v；每类 10-d）。Vectorize：阈值→contour→OpenCV polygon + DBSCAN（vehicle ε=1m，pedestrian ε=.5m）。
- **Map VAE**：Wan 2.1 VAE 权重初始化，改成 24 通道 I/O，3D causal conv；压缩 384=4×T×8²×1.5×C（SLEDGE 192 两倍）；loss BCE mask(1)+L1 attr(10)+KL(1e-6)；200k iter/batch16/AdamW 1e-4/4×H200 等效。
- **DiT**：冻结 image+map VAE，Wan 2.1 T2V-1.3B 骨干，冻结 T5；两模态 tokenize 后 concat；每 block inter-modal attention（同 timestep map↔image）+ intra-modal spatiotemporal self-attention + text cross-attn + FFN；shared temporal compression + timestep-wise multi-modal attention + 3D RoPE；rectified flow logit-normal shift s=3；CFG 10% text dropout；map+image velocity loss；AdamW 1e-4/wd1e-2，300k iter/batch32/4×H200 等效；推理 25 步/guidance 4.5。
- **Conditional**：二值 mask 拼到 latent 通道，conditioning stream 保持 clean；map-to-image / image-to-map；map 编辑（增删车、调整位置/朝向/尺寸/速度、删 crosswalk、ego 直行/右转、文本/风格微调换数据集）。
- **Eval**：nuPlan train/val（front camera+64m×64m BEV）；py123D 统一格式；Waymo/nuScenes val 无微调 map VAE；MonoCoP（mAP@{0.5,1,2,4}m、BEV/2D IoU）+ BEVFusion（road/crosswalk IoU）微调测 alignment；baselines UMGen、SLEDGE、ScenarioDreamer、RGB VAE、DriveDreamer、WoVoGen、BEVFusion。
- **Table 2 map VAE nuPlan val**（R/X/S/V/P IoU/mIoU/V,P reg m）：RGB VAE 82.17/84.95/95.78/95.70/72.83/86.29/-/-；SLEDGE 92.57/-/-/55.67/31.92/60.05/1.2486/.8836；**Ours 99.57/95.04/96.95/92.72/52.97/87.45/.1249/.2994**。
- **Table 3 nuPlan generation**（image FID/FVD；map FID/FVD/Prec/Rec）：SLEDGE -/-/44.28/-/59.82/48.28；UMGen 53.26/453.82/62.59/236.05/60.55/24.78；**Ours 33.35/314.93/40.04/207.98/60.66/58.40**。
- **Table 4 vehicle boxes**（表中行数值；text 确认 Ours off-road 12.57% 接近 GT 10.82%，collision 4.17% 次低）：SLEDGE .27/4.90/4.76/1.02/13.39/7.72；S. Dreamer .11/2.78/.61/.27/9.23/17.90；UMGen .25/2.49/.72/1.96/3.86/.72；**Ours .12/.65/.88/.67/4.17/12.57**。
- **Table 5 alignment**（MonoCoP vehicle mAP/BEV IoU/2D IoU；BEVFusion road/crosswalk IoU）：UMGen 12.29/15.07/19.79/81.51/26.40；**Ours 19.00/31.12/34.98/88.81/48.86**；w/o multi-modal attn .20/2.33/3.03/60.79/3.46；w/o P.E. 2.88/11.25/12.99/80.24/37.03；Table 7 oracle MonoCoP/BEVFusion 72.98/67.19/76.72/95.65/63.82。
- **Table 6 map VAE P/R**：vehicles @0.25/0.5/0.75/1/1.25/1.5m P 94.64/99.44/99.74/99.78/99.79/99.80、R 94.38/99.17/99.46/99.50/99.51/99.52；pedestrians P 78.95/93.73/95.42/95.92/96.24/96.52、R 66.62/79.09/80.51/80.94/81.21/81.44。
- **Table 8 跨数据集（仅 nuPlan 训练）**：Waymo SLEDGE mIoU 54.19 vs **Ours 84.91**（V reg 1.5204→.1598，P reg .8038→.2954）；nuScenes SLEDGE 53.70 vs **Ours 85.50**（V reg 1.9750→.1611，P reg .6573→.1833）。
- **Table 9 attribute recovery** MSE×10⁻²：rasterizing pos 1.57/heading .01/extent .44 vs box-fitting 72.90/1.73/54.86。
- **Table 10 conditional nuScenes**：DriveDreamer image FID 52.60/FVD 452.00；WoVoGen 27.60/417.70；BEVFusion image-to-map vehicle F1 54.06/BEV IoU 54.67/road 85.73/crosswalk 44.35；**Ours image FID 26.62/FVD 242.91、image-to-map 73.94/43.70/86.78/53.83**。
- **局限**：行人像素少→编码/重建差、伪影传播；单 latent 混合 road layout 与 agents，不能独立生成/操作（如 planning on predefined road）；未来更长 horizon、多相机、metric-scale occlusion-free map 作为 long-horizon 结构化 memory；**未实测**。

---

## 3. 代码/许可/审计/边界

1. **代码可用性**：无自有项目页/代码/权重/数据 URL；HTML 仅外部 DriveDreamer2/X-Scene GitHub 链接；无自有 release 声明；2026-12-19 GitHub 搜索 total_count 0；snapshot 4 metadata files only。
2. **许可**：paper **CC BY-NC-SA 4.0**（非商用、相同方式共享）；无代码/权重 LICENSE；外部 nuPlan/nuScenes/Waymo/py123D/Wan 2.1/UMGen/SLEDGE/ScenarioDreamer/MonoCoP/BEVFusion/DriveDreamer/WoVoGen/X-Scene 各自条款未下载。
3. **CPU-only 审计（2026-12-19）**：arXiv v1 abs/HTML（10 表/11 图；无 comments）+ GitHub 搜索 0；snapshot 4 metadata files only；无代码可执行；无 nuPlan/nuScenes/Waymo/Wan 2.1/H200/GPU/CUDA/CARLA 运行；无 caches；`test_jumeau_contract.py` 通过。
4. **边界**：nuPlan/nuScenes/Waymo 离线联合 map-video 生成研究；无 CARLA0.9.15/0.9.16/B2D/fixed-rig6V/S5/LEAD；不改 S7/S5 路线。

---

## 4. 对 S7/S5 的判断

**S7/S5：joint BEV-map/perspective-video diffusion、24-ch map VAE 表示、inter-modal attention 对齐、map-controlled scene editing、image-to-map perception 与跨数据集泛化 watchlist；不是部署策略/教师。**
- 可借鉴：将 map 作为显式 raster 24-ch 表示（几何 mask + agent 属性像素）与视频 latent 共享时序压缩；inter-modal attention + 3D RoPE + masked conditional 训练实现联合生成/条件生成/图像到地图；map 编辑控制 ego/agent/road/appearance；跨数据集无微调 map VAE 泛化；alignment 用微调 MonoCoP/BEVFusion 量化；与 SLEDGE/UMGen 对比。
- 不可直接用于 S7/S5：仅 nuPlan/nuScenes/Waymo 离线场景生成，无 CARLA/闭环/规划/策略/教师；无真实多传感器/固定 rig 6V+5 radar/S5/LEAD；行人重建差、单 latent 不能独立控制 road/agents；paper **CC BY-NC-SA 4.0** 非商用限制；无公开代码/权重/数据（GitHub 搜索 0）；无本地 H200/GPU 复现；**未实测**。
- **does not change AlignDrive→SparseDriveV2→HiP-AD order, SafeDriveVLA fallback, or S5 LEAD/CaRL teacher route.**

---

## 5. 校验

`experiments/ad_models/test_jumeau_contract.py` 已运行通过（CPU-only；无 GPU/CUDA/权重/数据/CARLA）：
- snapshot 仅 4 个元数据文件（`ABSTRACT.md`、`FACTS.json`、`SOURCE.md`、`repo_audit.json`）；无 `code/`、`cpu_check_output.txt`、`commits.txt`、`__pycache__`、`.pyc`、`.pytest_cache`。
- 关键事实、数值、未实测、S7/S5 路线断言通过。
