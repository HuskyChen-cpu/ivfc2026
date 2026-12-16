# WAMderer：空间对齐的世界-动作模型与连贯 traversal 生成（KAIST AI/NAVER LABS，CARLA traversal 数据集+Plücker raymap/视频/深度联合生成；CC BY 4.0；repo 占位无 LICENSE/代码未发布；world-action coherence watchlist）

更新：2026-12-16  
来源：arXiv **2612.04359v1**（2026-12-02；cs.CV；PDF 36 页/9 表/23 图；paper **CC BY 4.0**；abs 无 venue/acceptance；项目页 `https://cvlab-kaist.github.io/WAMderer/`）；作者 Siyoon Jin、Dahyun Chung、Deokhwa Kim、Kwonyoung Kim、Seungryong Kim†、Somi Jeong†（KAIST AI；NAVER LABS）；GitHub **`cvlab-kaist/WAMderer`** commit **`e6080c8088bbd4fcad4231133b7508538e76c`**（2026-12-03，README: arXiv badge, citation, release plan）：**repo 仅占位**，tree 4 entries/3 blobs = README.md 5,240B + assets/architecture.png 709,726B + assets/rollout.gif 4,753,351B（约5.47MB）；**无根 LICENSE**（GitHub API license null）；README 徽章 **Code Coming Soon**；release plan 勾选 [x] project page/precomputed 3D demo、[x] paper，未勾选 [ ] inference code & pretrained checkpoint、[ ] interactive demo、[ ] CARLA traversal dataset & training code；无代码/权重/数据集下载；无 GPU/CARLA/推理（**未实测**）。  
结论先行：WAMderer 是**面向图像目标（goal image）的多模态世界-动作生成框架**（非 AD 规划器/控制器/CARLA 闭环环境）：给定稀疏 egocentric history/start 图像+goal image，联合生成 **相机运动（稠密 Plücker direction/moment raymaps）+ RGB 视频 + 辅助深度**。架构：基于预训练 **Cosmos-Predict2.5-2B** 视频 DiT（28 blocks、hidden 2048、16 heads、patch 2×2）+ 冻结 **Wan2.1 VAE**（77 帧 512×512 → latent 16×20×64×64；Vae temporal/spatial压缩4/8）；相机动作表示为 direction/moment Plücker raymaps（256×256 → latent 32×20×32×32）用同一 video VAE 编码；视觉与 camera-ray tokens **分开**、以共享 **3D RoPE**（空间分辨率比 ρ=2）与 shared self-attention 交互；联合 flow matching 预测 visual/camera-ray latents；goal-relative 辅助头在 final camera-ray 特征（空间平均+两层 MLP）预测归一化方向与剩余距离（5m 尺度）；goal appearance 增强：匹配 cross-weather CARLA 渲染（587 sequences 有 1–2 个有效对应）+ Qwen-Image-Edit-2509 4-step Lightning LoRA 五种变换（17,973 goal variants/2,363 sequences）+ conditioning-mode embedding；深度分支在 18th DiT block 后接 10 个 copy-initialized transformer blocks + DPT head（每 latent timestep 256×256 disparity），用 scale/shift-invariant depth loss+gradient loss；**geometry-guided residual consistency loss** 在压缩 latent 空间用 GT depth/poses 做跨视角 warp、visibility mask、stop-gradient；总损失 `LvFM+LaFM+λdepth Ldepth+λgoal Lgoal+λvcons Lvcons`。数据：**CARLA traversal dataset ~17.1K trajectories / 4.78M frames**（三个子集 Goal navigation、Appearance variation、Multi-route；5 towns/12 天气条件，10 个天气 preset 用于 cross-weather；**Town05 held out**；同步 RGB/度量深度/相机+body poses/goal-relative 标注）+ 精选真实世界 DL3DV-10K traversal-like 序列。评测：CARLA validation + 未见真实世界 **LookOut**；输入 4 帧历史+start+goal（t0+78）；输出 77 帧 512×512 16fps；指标 FVD16/FVDall、Goal SR、MEt3R 3D consistency、Action Faithfulness（predicted vs GT）、Video Motion Accuracy（DA3 recovered vs GT）、Video-Action Coherence（predicted vs DA3 recovered: CamMC/RotErr/TransErr/ATE-Len）、深度 AbsRel/δ1/δ1.5。结果（论文，未实测）：**Table1（CARLA/LookOut）WAMderer FVD16 261.2/328.0、FVDall 209.9/387.4、Goal SR 0.708/0.567；Action Faithfulness CamMC 0.278/0.353、TransErr 0.170/0.145、ATE/Len 0.032/0.041；Video Motion Accuracy CamMC 0.331/0.355、TransErr 0.243/0.169、ATE/Len 0.044/0.041；MEt3R 0.047/0.058**；Aether FVD16 333.9/340.5、FVDall 262.2/414.6、Goal SR 0.592/0.375、ActionFaith 0.646/0.455、0.569/0.342、0.102/0.090、VideoMotion 0.592/0.400、0.509/0.289、0.091/0.078、MEt3R 0.038/0.035；GT videos MEt3R 0.039/0.045。WAMderer FVD/SR/动作与视频运动误差优于 Aether，但 MEt3R 0.047/0.058 差于 Aether 0.038/0.035 与 GT 0.039/0.045。其他方法 Wan2.1-FLF2V-14B FVD16 597.7/565.4 SR0.183/0.233；Wan2.1-VACE-14B 562.3/488.9 SR0.142/0.183；Wan2.2-Fun-A14B-InP 361.1/376.9 SR0.267/0.292；VGGT-Ω+SEVA 511.0/514.8 SR0.733/0.450 MEt3R0.035/0.036；VGGT-Ω+VGGT-Diff 535.7/591.9 SR0.892/0.483 MEt3R0.034/0.033；NWM 1045.3/765.8 SR0.000/0.017 MEt3R0.025/0.024；DeepVerse 692.5/785.2 SR0.133/0.058 MEt3R0.036/0.029；LingBot-World 442.7/685.9 SR0.167/0.117；EgoWM 582.2/625.8 SR0.083/0.050。**Table2 深度/视频-动作一致性**：Aether AbsRel0.506/0.502、δ1 0.571/0.582、δ1.5 0.739/0.816、RotErr4.134/4.054、TransErr0.048/0.049、CamMC0.119/0.118、ATE/Len0.057/0.052；**WAMderer AbsRel0.175/0.190、δ1 0.801/0.707、δ1.5 0.903/0.847、RotErr1.864/1.862、TransErr0.018/0.016、CamMC0.052/0.062、ATE/Len0.022/0.023**。**Table3 消融 I→V**（joint FM+compact action token→spatially aligned action token→+goal aux→+depth prediction→+residual consistency Ours）：FVD16 329.74/289.62/246.31/261.90/261.17；FVDall384.11/253.62/238.73/225.71/209.88；SR0.467/0.542/0.633/0.667/0.708；ActionFaith RotErr11.59/10.33/8.73/8.09/7.89、ATE/Len0.053/0.038/0.037/0.032/0.032、CamMC0.432/0.346/0.309/0.279/0.278；Video-Action Coherence RotErr3.74/2.83/3.55/2.87/1.86、ATE/Len0.029/0.026/0.029/0.024/0.022、CamMC0.108/0.076/0.096/0.075/0.052；MEt3R0.096/0.061/0.067/0.052/0.047；PSNR15.129/15.744/16.590/16.585/16.646；LPIPS0.495/0.457/0.416/0.416/0.401。局限：固定长度 goal-conditioned traversals、goal image 仅在预测时域稍后；更远目标/替代目标规范/开放式生成未探索；几何一致性目标依赖训练时 depth/pose，限制到无几何标注视频的直接应用；未来 hierarchical subgoal/长路线/伪几何/自监督；repo 无 LICENSE/代码/权重/数据集未发布。**S7/S5 world-action/视频-动作一致性/CARLA traversal 数据集 watchlist**（非 planner/CARLA0.9.16 闭环/S7 fixed-rig6V/S5 teacher；不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线）。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **WAMderer: Spatially Grounded World-Action Model for Coherent Traversals** |
| arXiv/状态 | **2612.04359v1**（2026-12-02；cs.CV；36页/9表/23图；paper CC BY 4.0；无 venue/acceptance；项目页 `https://cvlab-kaist.github.io/WAMderer/`） |
| 作者/单位 | Siyoon Jin、Dahyun Chung、Deokhwa Kim、Kwonyoung Kim、Seungryong Kim†、Somi Jeong†（KAIST AI；NAVER LABS） |
| 仓库/许可 | `cvlab-kaist/WAMderer` commit `e6080c8...`（2026-12-03）；**repo 占位仅 README+2 图/视频资产，无根 LICENSE，Code Coming Soon；inference code/checkpoint/interactive demo/CARLA dataset/training code 未发布** |
| 依赖/数据 | Cosmos-Predict2.5-2B DiT+冻 Wan2.1 VAE+DPT depth+Qwen-Image-Edit-2509；CARLA traversal ~17.1K trajectories/4.78M frames；LookOut/DL3DV-10K/Aether/Depth Anything 3 等；无本地运行 |

---

## 2. 方法/结果（论文，未实测）

- **方法/协议**：见上（Plücker raymap/visual 分离 token+shared 3D RoPE ρ=2、joint flow matching、goal direction/distance head、cross-weather/edited goal augmentation、depth branch+DPT、latent residual consistency、CARLA/ LookOut 评测与 DA3 视频-动作一致性）。
- **结果表**：

| 结果（论文，未实测） | 数值/内容 | 说明 |
|---|---|---|
| Table 1 主对比 CARLA/LookOut | **WAMderer FVD16 261.2/328.0、FVDall 209.9/387.4、SR0.708/0.567、ActionFaith CamMC0.278/0.353/Trans0.170/0.145/ATE-Len0.032/0.041、VideoMotion0.331/0.355/0.243/0.169/0.044/0.041、MEt3R0.047/0.058**；Aether333.9/340.5/262.2/414.6/SR0.592/0.375/MEt3R0.038/0.035；GT MEt3R0.039/0.045 | WAMderer FVD/SR/动作/视频运动误差优于 Aether，但 MEt3R 差于 Aether/GT；其他方法 Wan/VGGT+SEVA/VGGT-Diff/NWM/DeepVerse/LingBot/EgoWM 见论文表 |
| Table 2 深度/视频-动作一致性 | WAMderer AbsRel0.175/0.190、δ1 0.801/0.707、δ1.5 0.903/0.847、RotErr1.864/1.862、TransErr0.018/0.016、CamMC0.052/0.062、ATE/Len0.022/0.023；Aether0.506/0.502、0.571/0.582、0.739/0.816、4.134/4.054、0.048/0.049、0.119/0.118、0.057/0.052 | 深度与预测/DA3 恢复相机轨迹一致性显著更好 |
| Table 3 消融 I→V | FVD16 329.74→289.62→246.31→261.90→261.17；FVDall384.11→253.62→238.73→225.71→209.88；SR0.467→0.542→0.633→0.667→0.708；ActionFaith RotErr11.59→10.33→8.73→8.09→7.89；Coherence RotErr3.74→2.83→3.55→2.87→1.86、ATE/Len0.029→0.026→0.029→0.024→0.022、CamMC0.108→0.076→0.096→0.075→0.052；MEt3R0.096→0.061→0.067→0.052→0.047；PSNR15.129→15.744→16.590→16.585→16.646；LPIPS0.495→0.457→0.416→0.416→0.401 | 空间对齐、goal aux、depth、residual consistency 各有贡献 |
| 局限/仓库 | 固定长度/近目标 goal-image traversal；geometry loss 依赖 GT depth/pose；更远目标/开放生成未探索；repo 无 LICENSE 占位，Code Coming Soon，code/checkpoint/dataset/training 未发布 | 生成式 world-action 研究非 AD planner/CARLA 闭环/S7 fixed-rig6V/S5；无本地 GPU/CARLA |

---

## 3. 代码级审计/许可/边界

1. **可用性**：GitHub `cvlab-kaist/WAMderer` commit `e6080c8...`（2026-12-03）tree 4 entries/3 blobs（README.md+architecture.png+rollout.gif ~5.47MB），无根 LICENSE，README "Code Coming Soon"，release plan仅勾选项目页/demo+paper，未发布 code/checkpoint/demo/CARLA dataset/training code；无代码/权重/数据下载；snapshot仅4元数据文件；`test_wamderer_contract.py` 通过；无 GPU/CARLA。
2. **许可**：paper **CC BY 4.0**；repo **无根 LICENSE**（GitHub API license null）；外部 Cosmos-Predict2.5-2B/Wan2.1 VAE/Qwen-Image-Edit/Depth Anything 3/Aether/VGGT/SEVA/NoMaD/CARLA/LookOut/DL3DV 条款独立。
3. **边界**：固定长度 goal-image traversal 生成式 world-action 模型与 CARLA traversal 数据集，非 AD 规划器/控制器/CARLA 闭环/S7 fixed-rig6V/B2D0.0.4/S5 work-zone/LEAD；无代码/权重/数据；生成依赖视频扩散采样和 GT depth/pose 训练监督。

---

## 4. 对 S7/S5 的判断

**S7/S5：world-action/视频-动作一致性与 CARLA traversal 数据集 watchlist，不是部署候选/教师。**
- 可借鉴：① camera-ray Plücker raymap 与 visual token 分离+shared 3D RoPE/attention 建模；② goal-relative direction/distance 监督与跨天气/编辑 goal augmentation；③ latent 空间 depth-guided residual consistency loss；④ 用 DA3 从生成视频恢复轨迹 vs 模型预测轨迹的视频-动作一致性指标与消融；⑤ 明确固定长度/近目标/GT depth-pose 依赖和 repo 无 LICENSE/未发布。
- 不可直接用于 S7/S5：无代码/权重/数据；repo 占位无 LICENSE；生成式 traversal 非 planner/控制器/6×2/闭环；CARLA 0.9.16/B2D0.0.4/fixed-rig6V/S5 work-zone/LEAD 均不涉及；**不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线**。

---

## 5. CPU-only 校验

`experiments/ad_models/test_wamderer_contract.py` 已运行通过（读 snapshot/论文/PDF/GitHub API 元数据事实，CPU only，无 GPU/CARLA/数据集/权重）：

```text
OK: WAMderer paper-only + repo-placeholder metadata/license contract check (CPU only).
  arXiv 2612.04359v1 (2026-12-02, cs.CV, 36 pages/9 tables/23 figures; CC BY 4.0; KAIST AI/NAVER LABS; no venue; project page)
  repo cvlab-kaist/WAMderer commit e6080c8088bbd4fcad4231133b7508538e76c (2026-12-03) placeholder only: tree 4 entries/3 blobs README.md+architecture.png+rollout.gif (~5.47MB), NO root LICENSE, README Code Coming Soon/release plan unchecked inference code/checkpoint/interactive demo/CARLA dataset/training code; snapshot 4 metadata files; no code/weights/data; no GPU/CARLA
  method: Cosmos-Predict2.5-2B DiT + frozen Wan2.1 VAE; separate camera-ray Plucker raymap/visual tokens shared 3D RoPE rho=2 + shared attention; joint flow matching; goal direction/distance MLP; appearance-robust goal augmentation (matched cross-weather 587 seq + Qwen-Image-Edit-2509 4-step Lightning LoRA five transforms 17,973 variants/2,363 seq); depth branch after 18th block ten copy-init transformer+DPT; latent residual consistency loss with GT depth/poses; CARLA traversal dataset ~17.1K trajectories/4.78M frames (three subsets/five towns/12 weather/Town05 held out)+DL3DV selected real; eval CARLA validation+LookOut 77 frames512x512
  results (paper): Table1 WAMderer FVD16 261.2/328.0, FVDall 209.9/387.4, SR0.708/0.567, ActionFaith CamMC0.278/0.353/Trans0.170/0.145/ATE-Len0.032/0.041, VideoMotion0.331/0.355/0.243/0.169/0.044/0.041, MEt3R0.047/0.058 vs Aether333.9/340.5/262.2/414.6/SR0.592/0.375/MEt3R0.038/0.035; Table2 depth AbsRel0.175/0.190 delta10.801/0.707 coherence RotErr1.864/1.862 vs Aether0.506/0.502,0.571/0.582,4.134/4.054; Table3 ablation I→V FVD16261.17 FVDall209.88 SR0.708 coherence1.86 MEt3R0.047
  caveats world-action traversal generation on CARLA validation+LookOut, not AD planner/CARLA closed-loop/fixed-rig6V/6x2/B2D0.0.4/S5 work-zone; GT depth/pose training dependency/fixed-length/close-goal; repo no LICENSE placeholder no code/weights/dataset; watchlist; not S7/S5; 未实测
```

事实文件：`repos/ad_models/wamderer/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md}`。

---

## 6. 证明了什么 / 没证明什么

### 证明

- arXiv 2612.04359v1、cs.CV、36页/9表/23图、CC BY4.0、作者/单位/项目页；
- GitHub `cvlab-kaist/WAMderer` 占位 repo（README+2资产、无 LICENSE、Code Coming Soon、code/checkpoint/dataset/training 未发布）；
- 方法/结果/消融/局限与无 CARLA 闭环/S7/S5 边界。

### 没证明

- 代码/权重/数据集可复现、视频扩散/深度/相机推理、FVD/Goal SR/coherence/ablation 复现、GPU/时间/显存、S7/S5 迁移；未实测。

---

## 7. 参考

- <https://arxiv.org/abs/2612.04359>
- <https://cvlab-kaist.github.io/WAMderer/>
- <https://github.com/cvlab-kaist/WAMderer>
- `repos/ad_models/wamderer/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md}`
- `experiments/ad_models/test_wamderer_contract.py`
