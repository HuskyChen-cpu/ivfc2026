# PhyState / From RGB to Physics-Grounded 4D Latent World Models（arXiv 2612.28870v1；Stability AI/University of Illinois Urbana-Champaign；Yuqun Wu/Vikram Voleti/Mallikarjun Byrasandra Ramalinga Reddy/Henry Che/Wei Cao/Derek Hoiem/Shenlong Wang/Shimon Vainer/Mark Boss；4D-perception compact latent world model：DINOv3+4D query decoder tokenizer + 314M factorized space-time dynamics；predicts 3D point tracks/velocities/collisions；4D supervision not RGB reconstruction；5 encoders tested；Kubric/DROID 3D point flow/rope MPC；10 编号表/17 图，paper CC BY 4.0；官方 repo yuqunw/PhyState Stability AI Community License + DINOv3/CC BY-NC/Apache-2.0 third-party terms commit 320ac0fabe7d2071ba456e5cffb546c5825bfcbc；snapshot root 6 + code/ 30 files/217,804B；S7/S5 physics-grounded 4D latent world-model watchlist；未实测）

更新：2026-12-19  
来源：arXiv **2612.28870v1**（提交 2026-12-17T15:03:22Z；cs.CV；无 comments/journal ref；HTML **10 编号表/17 图**（Tables 1–10；Figures 1–17；14 `<table>`/27 `<figure>`）；PDF 未下载、页数未本地核验；paper **CC BY 4.0**）；9 作者 Yuqun Wu^1,2、Vikram Voleti^1、Mallikarjun Byrasandra Ramalinga Reddy^1、Henry Che^2、Wei Cao^1,2、Derek Hoiem^2、Shenlong Wang^2、Shimon Vainer^1、Mark Boss^1（Stability AI；University of Illinois at Urbana-Champaign；无邮箱打印）；项目页 **`https://phystate.github.io/`**；官方 repo **`https://github.com/yuqunw/PhyState`**（**LICENSE.md Stability AI Community License Agreement** 11,716B；GitHub API license NOASSERTION；`THIRD_PARTY_NOTICES.md` 14,299B；main commit **`320ac0fabe7d2071ba456e5cffb546c5825bfcbc`**，2026-12-18T00:21:14Z；created 2026-12-07T22:07:32Z；pushed 2026-12-18T08:56:40Z；API 1,777KB；1 commit/1 star/0 forks/0 open issues）；tree **31 files/1,952,297B**（22 Python/3,104 lines、5 MD、1 TOML、1 TXT、1 MP4、.gitignore、LICENSE.md、THIRD_PARTY_NOTICES.md）；**curated snapshot root 6 + `code/` 30 files/217,804B**（排除 `demo/example_box_bottle.mp4` **1,734,493B**；无权重/checkpoint/评测数据/DROID；**未实测**）。

结论先行：PhyState 从 RGB 预测 **physics-grounded 4D future**（3D 何处、多快运动、何时碰撞），而非像素。Tokenizer=DINOv3 ViT-L/16 encoder（303M）+ **4D query decoder**（D4RT/Open-D4RT 式；32-ch bottleneck；709M）；dynamics=**314M factorized space-time transformer**（MIRA 式）预测未来 latents；Kubric 移动相机 6-frame autoregressive window（31k MOVi-F 式场景/29.5k train/1,500 val，24 frames@12fps 256×256，observe K=4）；DROID 机器人动作/夹爪运动经 2D rendered hint maps 条件化（1 frame→10 future frames，1–4 cameras）；可选 RGB decoder（RAEv2 派生，CC BY-NC；4D 输出/DROID 评测不需要）。Supervision：**4D tokenizer loss L_tok**（+可选 `L_cons` λ=.005/.01）vs RGB reconstruction `L_RGB`；测试 5 种 pretrained encoders（DINOv3、V-JEPA 2.1 F/C、VGGT-Ω、OpenD4RT、Wan2.2 VAE）。结果（HTML v1/README，**未实测**）：Table1 Kubric rollout：**PhyState APD47.2/Dir13.0/|a−g|2.56/±1%72.2/Rigidity58.4/Merging1.64/FID69.2** vs Video-latent 43.5/13.9/3.04/70.4/45.3/2.96/90.4（pretrained Cosmos-Edge 53.7/9.1/1.95/81.0/58.2/2.19/58.1 仍更强）。Table2：frozen DINOv3 tokenizer APD57.3→rollout 39.8；**finetuned DINOv3 66.0→47.2**（Rigidity 58.4/FID69.2）；V-JEPA2.1(F) 63.9→45.0、V-JEPA2.1(C) 66.1→47.8、VGGT-Ω 66.0→47.8（tokenizer Rigidity 63.1）、OpenD4RT 66.9→46.9；**good perception ≠ good forecasting**。Table3 supervision：frozen 57.3→39.8；L_tok 66.0→47.2；L_tok+L_RGB 66.0→47.3 但 recon FID 37.5 改善、rollout FID 74.4 更差、rigidity 56.9/merging 1.81；L_RGB+L_feat 57.4→40.6；L_tok+L_cons λ=.005 66.3→**48.0**（rigidity 60.9/FID69.0）。Table4 **PointWorld-DROID 3D point flow error (cm) all/static/moving**：PointWorld-S 1.63/1.46/1.99；PointWorld-L 1.30/1.21/1.71；Video-latent 1.65/0.94/2.31；**PhyState（RGB 465M+709M）1.30/0.88/1.91**（All 匹配 PointWorld-L，static 更优，moving 逊于 PointWorld-L 1.71）。Table5 DROID latent study：DINOv3 ft tokenizer 0.87/0.70/1.42→rollout 1.30/0.88/1.91 vs video-latent 0.95/0.74/1.71→1.65/0.94/2.31。Rope manipulation MPC（9 planning steps，48 candidates，world model 预测 rope points，执行最低 predicted Chamfer 候选并重规划；10 trials/model）：DINOv3 WM 在每个 Chamfer 阈值成功率均高于 video baseline，predicted cost 更贴近 measured cost。Table10 direct 4D readout 总体优于 RGB readout。**CPU-only 审计（2026-12-19）**：22/22 Python AST OK（3,104 lines）；pyproject TOML parsed（phystate；Python≥3.11；torch≥2.4/numpy/pillow/dinov3 git pin `346f38fe...`；demo/eval/download extras）；无 JSON/YAML/shell/tests；本地 numpy/PIL 有，torch/dinov3/trimesh/rtree/torch-fidelity/h5py/scipy 缺；未跑推理/Kubric/DROID/rope MPC/H200/CUDA/CARLA；无 HF/数据/权重下载；无 caches。许可：paper **CC BY 4.0**；repo **Stability AI Community License**（研究/非商业/年收入<$1M 有限商用；超过需 Enterprise License；AUP/attribution/可撤销；GitHub API NOASSERTION）；`dynamics.pt` 同；`tokenizer.pt` DINOv3 License；`rgb_decoder.pt` **CC BY-NC 4.0**；Open-D4RT/MIRA 部分 Apache-2.0；Kubric eval pack CC BY-SA 4.0；PointWorld-DROID NVIDIA 仅非商业；DROID CC BY 4.0。局限：consistency 分析仅合成 rigid-object Kubric；motion metrics 截止首次碰撞；velocity/collision 预测因数据稀缺未 enable 于 robotics；真实评测仅 DROID 3D point flow + rope MPC；无 AD/CARLA/道路/fixed-rig6V/S5/LEAD；HF 权重/评测数据/DROID/PointWorld-DROID 未下载/未核验；许可分层严格；本地缺 torch；**未实测**。**S7/S5 physics-grounded 4D latent world-model 表征/评测 watchlist；非策略/教师；不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线**。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **PhyState: From RGB to Physics-Grounded 4D Latent World Models** |
| arXiv/状态 | **2612.28870v1**（2026-12-17T15:03:22Z；cs.CV；无 comments/journal ref；HTML 10 编号表/17 图；paper CC BY 4.0） |
| 作者/单位 | Yuqun Wu、Vikram Voleti、Mallikarjun Byrasandra Ramalinga Reddy、Henry Che、Wei Cao、Derek Hoiem、Shenlong Wang、Shimon Vainer、Mark Boss；Stability AI/UIUC；无邮箱打印 |
| 项目/代码/许可 | 项目页 `https://phystate.github.io/`；HF `yuqun/PhyState`、`yuqun/PhyState-Eval`（未下载/未核验）；官方 repo **yuqunw/PhyState** **Stability AI Community License** LICENSE.md 11,716B + DINOv3/CC BY-NC/Apache-2.0 third-party terms commit `320ac0fabe7d2071ba456e5cffb546c5825bfcbc`（1 commit/1 star/0 forks）；snapshot root 6 + code/ 30 files/217,804B；无权重/数据集 |
| 方法/评测 | 4D perception compact latent（DINOv3+4D decoder + 314M dynamics）；predict 3D tracks/velocities/collisions；4D supervision vs RGB reconstruction；Kubric/DROID 3D point flow/rope MPC；**未实测** |

---

## 2. 方法/结果（论文 HTML v1/README，**未实测**）

- **Method**：4D tokenizer（DINOv3 ViT-L/16 303M + D4RT-style query decoder 709M，32-ch bottleneck）+ 314M space-time dynamics transformer；Kubric moving camera/DROID action-hinted rollout；optional RGB decoder（CC BY-NC）。
- **Results**：Kubric rollout APD47.2/Rigidity58.4/FID69.2 vs video-latent 43.5/45.3/90.4；finetuned DINOv3 tokenizer 66.0→47.2；4D supervision L_tok 优于 RGB reconstruction；PointWorld-DROID 1.30/0.88/1.91 cm vs video-latent 1.65/0.94/2.31；rope MPC DINOv3 WM 每个阈值更高。
- **局限**：仅合成 rigid Kubric/DROID point flow/rope MPC；motion 截止首次碰撞；velocity/collision 未用于 robotics；无 AD/CARLA；HF/数据未下载；Stability AI/DINOv3/CC BY-NC/PointWorld 许可严格；本地缺 torch；**未实测**。

---

## 3. 代码/许可/审计/边界

1. **代码可用性**：官方 repo **yuqunw/PhyState** verified（LICENSE.md Stability AI Community License 11,716B + THIRD_PARTY_NOTICES；main commit 320ac0fabe7d2071ba456e5cffb546c5825bfcbc；1 commit；tree 31 files/1,952,297B；curated snapshot root 6 + code/ **30 files/217,804B** = 22 Python/3,104 lines、5 MD、1 TOML、1 TXT、LICENSE.md、THIRD_PARTY；排除 demo/example_box_bottle.mp4 1,734,493B；无权重/数据）。
2. **CPU-only 审计（2026-12-19）**：22/22 Python AST、pyproject TOML parsed；无 JSON/YAML/shell/tests；本地缺 torch/dinov3/trimesh/rtree/torch-fidelity/h5py/scipy；未跑推理/Kubric/DROID/rope MPC/H200/CUDA/CARLA；无 HF/权重/数据下载；无 caches；`test_phystate_4d_latent_contract.py` 通过。
3. **许可**：paper **CC BY 4.0**；repo **Stability AI Community License**（<$1M 有限商用/研究；企业需 Enterprise；AUP/可撤销）；`dynamics.pt` 同；`tokenizer.pt` DINOv3 License；`rgb_decoder.pt` **CC BY-NC 4.0**；Open-D4RT/MIRA Apache-2.0；Kubric eval CC BY-SA 4.0；PointWorld-DROID NVIDIA 非商业。
4. **边界**：仅 4D latent world model（Kubric/DROID/rope MPC）；非 AD/CARLA；无 CARLA0.9.15/0.9.16/B2D/fixed-rig6V/S5/LEAD；不改 S7/S5 路线。

---

## 4. 对 S7/S5 的判断

**S7/S5：physics-grounded 4D latent world-model 表征/评测 watchlist；不是策略/教师。**
- 可借鉴：4D perception tokenizer/query decoder + space-time dynamics；4D supervision 而非 RGB reconstruction；perception 强≠forecasting 强的多 encoder 对照；3D tracks/velocities/collisions 输出与 Kubric/DROID/rope MPC 评测；direct vs RGB read-out 对比；许可分层风险提示。
- 不可直接用于 S7/S5：仅合成 rigid Kubric/DROID 3D point flow/rope MPC；无道路/车辆/6V/LiDAR/radar/CARLA；HF 权重/评测数据未下载；Stability AI Community License/DINOv3/CC BY-NC/PointWorld 非商业限制；**未实测**。
- **does not change AlignDrive→SparseDriveV2→HiP-AD order, SafeDriveVLA fallback, or S5 LEAD/CaRL teacher route.**

---

## 5. 校验

`experiments/ad_models/test_phystate_4d_latent_contract.py` 已运行通过（CPU-only；无 GPU/权重/数据/CARLA）：
- snapshot **root 6 + `code/` 30 files/217,804B**（`ABSTRACT.md`、`FACTS.json`、`SOURCE.md`、`repo_audit.json`、`commits.txt`、`cpu_check_output.txt`；排除 demo mp4 1,734,493B；无权重/数据集/缓存）。
- 关键事实、Tables 1–10、repo Stability AI license/DINOv3/CC BY-NC/commit/文件数、22 AST/TOML、HF 未核验、未实测、路线断言通过。
