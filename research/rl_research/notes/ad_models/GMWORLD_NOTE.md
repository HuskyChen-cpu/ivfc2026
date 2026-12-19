# GMWorld（arXiv 2612.28461v1；Peking University Shenzhen Graduate School/Yinwang Intelligent Technology；单阶段联合生成六视角相机视频+LiDAR range-intensity：共享 30-block Wan2.1-T2V-1.3B DiT + VAEs + RGP（6-D Plücker G-PE + 32 log-spaced 2–100m candidates）/BGI（null candidate+cosine schedule）/RGR（training-only range feedback）+ X-Metric；nuScenes FID/FVD 2.72/8.83、MMD/JSD 0.13×10^-4/0.027、XMC 75.83；BEVFusion +12k 合成样本 mAP 68.52→69.06/NDS 71.38→71.71；paper arXiv nonexclusive-distrib 1.0；无公开代码/权重/项目页，GitHub 搜索 0，snapshot 4 metadata files only；S7/S5 相机-LiDAR 联合生成/跨模态一致性评估 watchlist）

更新：2026-12-18  
来源：arXiv **2612.28461v1**（提交 2026-12-17；cs.CV；comments **18 pages, 12 figures**；无 journal ref；HTML **11 表/12 图**（Tables 1–7 + S1–S4；Figures 1–4 + S1–S8）；PDF 未下载、页数未本地核验；paper **arXiv nonexclusive-distrib 1.0**）；8 作者 **Jinlong Wang**、**Yuang Jia**、**Junhong Lin**、**Linhui Wang**、**Siyuan Lu**、**Yaoyi Li**、**Lin Cheng**、**Wei Gao**；**Peking University, School of Electronic and Computer Engineering, Shenzhen Graduate School**（Jinlong Wang/Yuang Jia/Junhong Lin/Linhui Wang/Wei Gao 通讯 `gaowei262@pku.edu.cn`）；**Yinwang Intelligent Technology Co. Ltd.**（Siyuan Lu/Yaoyi Li/Lin Cheng）；无项目页/代码/权重 URL；abs/HTML 无外部 repo 链接；2026-12-18 GitHub 精确标题/GMWorld autonomous-driving 搜索 **0**；snapshot **4 元数据文件**（`ABSTRACT.md`、`FACTS.json`、`SOURCE.md`、`repo_audit.json`；无 `code/`、`cpu_check_output.txt`、`commits.txt`）；无代码/权重/数据/PDF 下载。

结论先行：联合生成相机视频和 LiDAR 序列可用于 AD 数据增广与仿真测试；级联方案依赖中间输出，单阶段联合生成仍有跨模态对应歧义，且单模态 FID/FVD/MMD/JSD 不能衡量跨模态几何一致性。**GMWorld**：① **RGP**：G-PE 将每个 token 观测射线转到 LiDAR 坐标系 6-D Plücker（origin+unit direction）编码并加到 token feature；G-CG 沿 LiDAR 射线取 **32 个 2–100m log-spaced 距离**采样，逐 latent frame 投到相机视图，按投影计数 TopK 保留相机候选（C→L 最多 128 候选/query，L→C 最多 32/query），归一化为初始几何权重；② **BGI**：在共享 DiT joint self-attention 旁加残差路径，独立 LN/线性投影 query/key/value，L2 归一化 query/key 内积/温度 `τ_a`+几何权重 bias 后 softmax，加零值 **null candidate**（无可匹配时不强制迁移），按 flow-matching 时间 t 的 cosine schedule 调节消息强度（C→L 浅层 blocks {6,16}，L→C 深层 {24,28}）；③ **RGR**：仅训练时从 LiDAR 中间特征预测 range 分布（32 log-spaced bins、`H0=.35`、`σ0=12m`），将 range 中心投到相机候选并高斯核聚合支持度，反馈修正 BGI 候选权重/消息强度 `c_i`（随时间 t 增强）；detach 预测/输入，辅助 range 监督只更新 RGR head（`λ_r=.02`）；推理关闭 feedback（初始权重、`c_i=1`）；④ **X-Metric**：XPD（区域 range 分布）、XIA（局部 range 边界对齐）、XOC（局部 range 顺序）、XDAS（逐点几何一致性）、聚合 **XMC**，加 DAS；冻结 **UniDepthV2-ViT-L/14** + 真实 nuScenes val pair 拟合 log-range 校准；⑤ 训练/推理：camera VAE 从 Wan2.1 初始化，独立 LiDAR VAE 适配 2 通道 range-intensity（32×1024，重复 4×→128×1024+ULA；range/intensity 加权 L1+mean KL+range-only VGG16 LPIPS；50k steps LR5e-5）；联合 30-block Wan2.1-T2V-1.3B DiT（共享 flow-matching t），50k steps 训练+5k steps 几何模块联合 fine-tune（AdamW wd0、global batch8；baseline LR2e-5，几何 G-PE/BGI/RGR head LR5e-4、其余 2e-6）；推理 50 uniform Euler steps+CFG3.0；nuScenes 六视角 432×768+32×1024 2ch LiDAR range-intensity，17 帧@12Hz，以首帧+文本（Qwen3-VL-Plus 六视角描述+纯文本融合时间/天气/每相机摘要）+场景 layout 为条件。结果（论文 HTML v1，**未实测**）：**相机 FID/FVD 2.72/8.83**（UniDriveDreamer 2.81/11.44，FVD −22.81%；Genesis 4.24/16.95；UniScene 6.12/70.52）；**LiDAR MMD 0.13×10^-4/JSD 0.027**（UniDriveDreamer 0.27/0.039，MMD −51.85%；LiDARCrafter 0.42/0.031）；**XPD/XIA/XOC/XDAS/XMC 85.91/79.75/73.74/67.78/75.83、DAS 0.860**（UniDriveDreamer 83.46/78.14/72.68/62.48/72.89/0.933；XMC +2.94、XDAS +5.30、DAS −7.82%）；主消融 FID/FVD/MMD×10^-5/JSD×10^-1：baseline 3.264/14.336/2.068/.427 → +RGP 2.773/8.863/1.360/.294 → +BGI 2.731/8.694/1.279/.279 → +RGR 2.722/8.827/1.257/.272；layer placement Earlier 2.749/8.816/1.299/.284、Later 2.752/8.738/1.304/.279、Default {6,16}/{24,28} 2.722/8.827/1.257/.272；BGI w/o null 2.723/8.760/1.273/.278、constant schedule 2.729/9.031/1.246/.274、full 2.722/8.827/1.257/.272；**BEVFusion 3D 检测** real 68.52 mAP/71.38 NDS → +8k 68.98/71.63（+0.46/+0.25）→ +12k 69.06/71.71（+0.54/+0.33）。**审计 caveat：无代码/权重/生成数据/License；无训练 GPU/时间/参数量/延迟/FPS/显存数据；仅 nuScenes 离线生成/评测，无 CARLA/闭环/实车；无显式 Limitations 节；X-Metric 依赖 UniDepthV2-L/14+真实 val 校准；下游增益小、单 BEVFusion。** 边界：六视角相机+LiDAR 生成器，不是策略/规划器、非 CARLA0.9.16/B2D0.0.4、非 S7 fixed-rig 6V+5 radar/LiDAR、非 S5 work-zone/LEAD。**S7/S5 相机-LiDAR 联合生成/跨模态几何一致性评估/合成数据扩充 watchlist；不是策略/教师，does not change AlignDrive→SparseDriveV2→HiP-AD order、SafeDriveVLA fallback 或 S5 LEAD/CaRL teacher route。**

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **GMWorld: Geometry-Aware Multimodal Generation for Autonomous Driving** |
| arXiv/状态 | **2612.28461v1**（2026-12-17；cs.CV；comments **18 pages, 12 figures**；无 journal ref；HTML **11 表/12 图**；PDF 未下载；paper **arXiv nonexclusive-distrib 1.0**） |
| 作者/单位 | Jinlong Wang、Yuang Jia、Junhong Lin、Linhui Wang、Wei Gao（Peking University, School of Electronic and Computer Engineering, Shenzhen Graduate School；通讯 `gaowei262@pku.edu.cn`）；Siyuan Lu、Yaoyi Li、Lin Cheng（Yinwang Intelligent Technology Co. Ltd.） |
| 项目/代码/许可 | 无项目页/代码/权重 URL；abs/HTML 无外部 repo 链接；2026-12-18 GitHub 精确标题/GMWorld autonomous-driving 搜索 0；无 repo/commit/LICENSE；paper arXiv nonexclusive-distrib 1.0；外部 nuScenes、Wan2.1-T2V-1.3B、umT5、Qwen3-VL-Plus、UniDepthV2-ViT-L/14、UniDriveDreamer/BEVFusion/基线各自条款；snapshot 4 元数据文件 |
| 方法/评测 | 单阶段联合相机视频（6 视角 432×768）+LiDAR 2ch range-intensity（32×1024），17 帧@12Hz；共享 30-block Wan2.1-T2V-1.3B DiT；RGP/BGI/RGR；X-Metric（XPD/XIA/XOC/XDAS/XMC）+DAS；FID/FVD/MMD/JSD；BEVFusion 3D 检测；50k+5k steps、batch8、50 Euler steps；训练硬件/延迟未报告 |

---

## 2. 方法/结果（论文 HTML v1，**未实测**）

- **架构**：`p_θ(X_C,X_L|C,G)`；C=首帧观测+文本+投影 layout，G=内外参/位姿；单阶段共享 flow-matching t；camera VAE 从 Wan2.1 预训练初始化；LiDAR VAE 初始化自 Wan2.1 适配 2 通道 range-intensity（32×1024，行/layout 重复 4×→128×1024+ULA，range/intensity 加权 L1+mean KL+range-only VGG16 LPIPS，50k steps LR5e-5）；layout latent 通道拼接、相机/LiDAR token 序列拼接进共享 30-block Wan2.1-T2V-1.3B DiT（保留 joint self-attention）。
- **RGP**：G-PE 将每个 token 观测射线转 LiDAR 坐标系 6-D Plücker 编码并加到 token feature；G-CG 沿 LiDAR 射线 32 个 2–100m log-spaced 距离采样，逐 latent frame 投到相机视图，TopK 保留候选（C→L 最多 128/query，L→C 最多 32/query），计数归一化为 `w_ij^0`。
- **BGI**：共享 DiT 旁残差；LN+独立线性投影 query/key/value；L2 归一化 query/key 内积/温度 `τ_a`+几何权重 bias 与学习到的 null candidate 分数一起 softmax（null 零值避免强制迁移）；消息强度按方向/时间 cosine schedule；C→L 浅层 {6,16}、L→C 深层 {24,28}，方向/层独立参数。
- **RGR**：中间 LiDAR 特征预测 range 分布（32 bin；`H0=.35`、`σ0=12m`）；range 中心投到相机候选，高斯核聚合支持度 `κ_ij`，与初始权重合成 refined 权重；反馈因子 `s(t)` 随 t 增强；refined 权重/可靠度 `c_i` 调制后续 BGI 匹配/消息；detach 预测/输入使辅助 range 监督只更新 RGR head（`λ_r=.02`）；推理关闭。
- **训练/推理**：flow-matching MSE（两模态，共享 t，独立噪声）+辅助 range 监督；联合 50k steps+几何模块 5k steps；AdamW wd0、global batch8；baseline LR2e-5，G-PE/BGI/RGR head LR5e-4、其余 2e-6；推理 50 Euler steps+CFG3.0；数据 nuScenes 六视角 432×768+LiDAR 32×1024 2ch，17 帧@12Hz，首帧+文本+layout 条件；文本为 Qwen3-VL-Plus 六视角描述+纯文本融合场景时间/天气/每相机摘要，供 umT5 条件。
- **X-Metric**：XPD/XIA/XOC/XDAS/XMC + DAS；UniDepthV2-ViT-L/14 冻结估图像几何；真实 nuScenes val pair 拟合 additive log-range 校准（≥128 对/≥3 帧，单帧权重≤半）；decoded LiDAR 按 4 行平均回 32×1024 再按 scan direction 反投影。
- **Table 1 相机**：FID/FVD：DriveDreamer 14.90/340.80；Panacea 16.96/139.00；Drive-WM 15.80/122.70；MagicDrive 16.20/–；DriveDreamer-2 11.20/55.70；MagicDrive-V2 20.91/94.84；X-Drive 17.37/–；UniScene 6.12/70.52；OmniGen 21.01/–；Genesis 4.24/16.95；UniDriveDreamer 2.81/11.44；**GMWorld 2.72/8.83**。
- **Table 2 LiDAR**：MMD×10^-4/JSD：LiDARVAE 11.00/–；LiDARGen 19.00/0.160；RangeLDM 1.90/0.054；LiDARCrafter 0.42/0.031；X-Drive 1.20/0.052；UniScene 1.53/0.072；OmniGen 2.94/0.105；UniDriveDreamer 0.27/0.039；**GMWorld 0.13/0.027**。
- **Table 3 跨模态**：XPD/XIA/XOC/XDAS/XMC/DAS：MagicDrive-V2+RangeLDM 67.26/66.35/53.08/41.85/54.79/1.781；UniScene 69.46/63.64/56.86/47.00/57.56/1.267；UniDriveDreamer 83.46/78.14/72.68/62.48/72.89/0.933；**GMWorld 85.91/79.75/73.74/67.78/75.83/0.860**；可用率 99.65% XPD/XDAS、99.37% XIA/XOC、99.79% clips。
- **Table 4/5/6**：主消融 baseline 3.264/14.336/2.068/.427 → +RGP 2.773/8.863/1.360/.294 → +BGI 2.731/8.694/1.279/.279 → +RGR 2.722/8.827/1.257/.272；placement Earlier 2.749/8.816/1.299/.284、Later 2.752/8.738/1.304/.279、Default {6,16}/{24,28} 2.722/8.827/1.257/.272；BGI w/o null 2.723/8.760/1.273/.278、constant schedule 2.729/9.031/1.246/.274、full 2.722/8.827/1.257/.272。
- **Table 7 下游**：BEVFusion real only mAP/NDS 68.52/71.38；+8k 68.98/71.63（+0.46/+0.25）；+12k 69.06/71.71（+0.54/+0.33）。
- **Supplement**：S1 Qwen3-VL-Plus prompt；S2 availability；S3 interaction scale（2 层 2.7417/8.7495/.1259/.0274；8 层 2.7170/8.6756/.1294/.0278；4 层 budget 64/16 2.7289/8.7425/.1273/.0275；256/64 2.7427/8.6591/.1276/.0279；default 4 128/32 2.7220/8.8267/.1257/.0272）；S4 RGR ablation（w/o feedback 2.7314/8.6935/.1279/.0279；w/o token-wise reliability 2.7221/8.7596/.1273/.0278；full 2.7220/8.8267/.1257/.0272）。
- **局限/审计**：无显式 Limitations 节；nuScenes-only 离线生成/评测、六视角相机+LiDAR、无 CARLA/闭环/实车；无公开代码/权重/生成数据/License；HTML 无训练 GPU/时间/参数量/延迟/FPS/显存；下游检测增益小（+12k +0.54 mAP/+0.33 NDS）且单 BEVFusion；X-Metric 依赖 UniDepthV2-L/14+真实 val 校准；RGR 仅训练/推理关闭；生成质量不证明闭环安全；无 CARLA0.9.16/B2D0.0.4/fixed-rig6V/radar/S5/LEAD；**未实测**。

---

## 3. 代码/许可/审计/边界

1. **代码可用性**：无公开 GMWorld repo/code/weights/generated data/project page；abs/HTML 无自有代码 URL/外部 repo 链接；2026-12-18 GitHub 精确标题/GMWorld autonomous-driving 搜索 0；snapshot 4 metadata files only。
2. **许可**：paper **arXiv nonexclusive-distrib 1.0**；无 repo/权重 LICENSE；外部 nuScenes、Wan2.1-T2V-1.3B、umT5、Qwen3-VL-Plus、UniDepthV2-ViT-L/14、UniDriveDreamer、BEVFusion、基线各自条款，未下载；无权重/数据/PDF。
3. **CPU-only 审计（2026-12-18）**：arXiv v1 abs/HTML（11 表/12 图）+ GitHub 精确标题/GMWorld 搜索审计；snapshot 4 metadata files only；无代码可执行；无 GMWorld/UniDriveDreamer/BEVFusion/nuScenes/Wan2.1/UniDepthV2/GPU/CUDA/CARLA 运行；无 caches；`test_gmworld_contract.py` 通过。
4. **边界**：相机+LiDAR 生成器，不是策略/规划器、非 CARLA0.9.16/B2D0.0.4、非 S7 fixed-rig 6V+5 radar/LiDAR、非 S5 work-zone/LEAD；不改 S7/S5 路线。

---

## 4. 对 S7/S5 的判断

**S7/S5：相机-LiDAR 联合生成/射线几何先验/跨模态一致性 X-Metric/合成数据扩充 watchlist；不是部署候选/教师。**
- 可借鉴：单阶段共享 DiT 联合生成相机+LiDAR；共享观测射线 6-D Plücker 几何位置编码+多距离候选图显式跨模态对应；BGI 双向交互+null candidate+方向/时间 schedule；RGR 训练期 range 分布可靠性反馈（推理关闭）；X-Metric 从粗到细评估跨模态几何一致性（XPD/XIA/XOC/XDAS/XMC）补单模态指标盲区；生成样本用于下游 3D 检测增广。
- 不可直接用于 S7/S5：无公开代码/权重/生成数据/License；仅 nuScenes 六视角 432×768+LiDAR 32×1024 2ch 离线生成，非策略/规划器、非 CARLA0.9.16/B2D0.0.4、非 S7 fixed-rig 6V+5 radar/LiDAR；需 Wan2.1-T2V-1.3B 30-block DiT/umT5/Qwen3-VL-Plus/UniDepthV2-L/14/预训练 VAE/nuScenes + 50k+5k steps batch8、50 Euler steps；训练 GPU/时间/延迟/参数未报告；无闭环/实车；无 S5 work-zone/LEAD；**未实测**。
- **does not change AlignDrive→SparseDriveV2→HiP-AD order, SafeDriveVLA fallback, or S5 LEAD/CaRL teacher route.**

---

## 5. 校验

`experiments/ad_models/test_gmworld_contract.py` 已运行通过（CPU-only；无 GPU/CUDA/CARLA/权重/数据）：
- snapshot 仅 4 元数据文件：`repos/ad_models/gmworld/{ABSTRACT.md,FACTS.json,SOURCE.md,repo_audit.json}`；无 `code/`、`cpu_check_output.txt`、`commits.txt`；无权重/数据/PDF；无 `__pycache__`/`.pyc`。
- 断言覆盖 arXiv/许可/作者/单位/无 repo/GitHub 搜索 0、Tables 1–7/S1–S4 关键数值、审计 caveat、局限、S7/S5 路线不变。

---

## 6. 证明了什么 / 没证明什么

### 证明

- arXiv 2612.28461v1（2026-12-17，cs.CV，18 pages/12 figures，HTML 11 表/12 图，paper arXiv nonexclusive-distrib 1.0，8 作者 Peking University/Yinwang）；无项目页/代码/权重/外部 repo 链接；GitHub 精确标题/GMWorld 搜索 0；snapshot 4 元数据文件；未实测。
- GMWorld 单阶段联合生成、RGP/BGI/RGR/X-Metric、Tables 1–7/S1–S4 数值、无 latency/硬件数据 caveat、局限与 S7/S5 watchlist；未实测。

### 没证明

- 任何 GMWorld/UniDriveDreamer/BEVFusion/nuScenes/Wan2.1/UniDepthV2/GPU 运行、权重/数据加载、训练/推理、Tables 1–7/S1–S4 或 Figures 1–4/S1–S8 复现、延迟/FPS/显存/参数量复测、任何 CARLA0.9.16/B2D0.0.4/fixed-rig6V/S5/LEAD 集成或真实车/安全认证；**未实测**。
