# DriveMoT：WAM 的即插即用训练期视觉专家（DINOv3 语义 / 度量深度监督中间未来表征，推理零开销）；NavHard 41.0→43.9 EPDMS、HUGSIM HD 50.2；无公开代码/权重、单前视非 S7 可部署

更新：2026-12-15  
来源：arXiv **2612.12541v1**（2026-12-08，26 页；cs.CV；paper **CC BY 4.0**；无 venue/录用声明；project page `jiamingliu-jeremy.github.io/DriveMoT`）、论文 PDF/项目页审计。**无公开 repo、无权重、未跑 CARLA/GPU/HUGSIM/NAVSIM**。  
结论先行：DriveMoT 在驾驶 WAM 的 **video/action MoT** 之外加一个 **plug-in visual expert**：它只读取选定 backbone blocks 的未来 states（通过 future-indexed registers），用冻结教师 **DINOv3 patch features**（语义）或 **DVGT-2 metric depth**（几何）监督 WAM 的中间未来表征；因为 backbone 从不读取 visual expert，**推理时可整体删除，零额外延迟/输入依赖**。video expert 从 **Wan2.2-TI2V-5B DiT** 初始化（30 blocks, 24×128 attention），action expert 同深度较窄；输入 5 帧前视 480×832@0.5s + umT5 instruction + ego speed/history，输出 8 未来帧 + 8 waypoints@0.5s（4s）。结果（论文，未复现）：NAVSIM navtest v1 PDMS **Base 91.5 / Depth 92.2 / DINO 92.1**；v2 EPDMS **90.9/91.3/91.4**；NavHard two-stage EPDMS **39.9/40.5/41.0**（+1000h PAI 无轨迹视频 DINO **43.9**，+7.1% rel）；HUGSIM zero-shot closed-loop HD **48.3/49.3/50.2**；nuScenes zero-shot L2 0.90m/碰撞 0.04%（DINO）；H100 3 Euler steps 复用 history KV **216ms/46.0 TFLOPs per decision**（重算 302ms/82.3）；训练 80k 视觉世界适配 + 50k 世界-动作，global batch 512。**审计**：项目页/论文无 GitHub/Hugging Face/代码/权重链接，**paper-only/project-page**；单前视 480×832、无 6V/LiDAR/radar；NAVSIM/HUGSIM（非 CARLA 3DGS）/nuScenes open-loop only，**无 CARLA/B2D 闭环、无 work-zone/S5**；216ms H100 非 20Hz、非 3090 实测；仅**方法/架构 watchlist**，不改 S7 6V 顺序或 S5 教师线。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **DriveMoT: A Mixture of Transformers with Plug-in Visual Experts for Driving World Action Modeling** |
| arXiv/状态 | **2612.12541v1**（2026-12-08；26 页；cs.CV）；paper **CC BY 4.0**；无 venue/录用声明；project page `https://jiamingliu-jeremy.github.io/DriveMoT` |
| 作者/单位 | Jiaming Liu*, Xin Ye*, Philip Jacobson, Sungheon Park, Liam Merino, Zhen Li, Yimeng Zhang, Burhan Yaman‡；**Uber AV Labs** |
| 代码/权重 | **未发现公开代码仓库或权重**：arXiv abs、论文和项目页均无 GitHub/Hugging Face/model/checkpoint 链接；项目页只有 arXiv/论文与作者主页链接；本轮为论文/项目页审计，无本地代码可运行 |
| 许可 | 论文 CC BY 4.0；无 repo LICENSE；基础 Wan2.2-TI2V-5B、DINOv3、DVGT-2、umT5 等按上游条款（未下载/未核） |

---

## 2. 方法/训练/输入输出/成本

- **即插即用 visual expert**：WAM 主干（video expert + action expert）联合去噪未来 video latents 与 ego trajectory；visual expert 在选定 blocks `S=(11,13,15,17,21)` 通过 future-indexed registers 读取 future video/action states，预测冻结教师输出：
  - **DriveMoT-DINO**：DINOv3 patch features（15×26），λvis=1.25；
  - **DriveMoT-Depth**：DVGT-2 metric depth（288×512），λvis=0.75。
  视觉专家只通过 `Lvis` 梯度塑形 backbone，backbone 从不读取 visual expert，故推理时可删掉，无额外参数/输入/延迟。
- **架构（Table 8）**：video expert 为 **Wan2.2-TI2V-5B DiT**，30 blocks，token dim 3072，FFN 14336，共享 attention 24 heads×128；action expert 同 30 blocks，dim 768，FFN 3584；visual expert 3120 registers，dim 1024/768，16/12 heads，MLP/DPT 预测头；frozen causal video VAE（16× spatial/4× temporal；latent 30×52，48ch；patch 2×2 → 390 tokens/latent frame）；frozen umT5（512×4096 instruction）。
- **输入/输出**：**5 帧前视相机 480×832，每 0.5s**（observed frames 1–5）+ umT5 instruction（512×4096）+ ego speed/history；训练目标 8 future frames @0.5s + **8 waypoints @0.5s（4s，normalized ego pose）**；无 LiDAR/radar、无环视。
- **训练两阶段**：global batch 512，flow-time sampling 1000 values μ=5，λa=1。Stage 1 visual world adaptation **80k steps**：`LFM,v + λvis Lvis`（video expert + visual expert，无 action expert/ego pose loss）；Stage 2 world-action training **50k steps**：加入 action expert（action-source projections zero-init），`Ltotal=LFM,v+λa LFM,a+λvis Lvis`；warmup 1k/2k，lr video/visual 1e-4、action 5e-5；VAE/text/teachers frozen。PAI 额外视频（最多 1,000h）在 stage 1 使用，轨迹标签可选（scaling study 显示无轨迹也能提升，DINO 41.0→43.9）。
- **推理**：3 Euler steps（无 CFG），history keys/values 在第一步计算后跨步复用（history tokens mask 不看 future/action）：**1×H100 batch1 216 ms / 46.0 TFLOPs per decision**（recomputed 302 ms / 82.3 TFLOPs；1.4× latency / 1.8× FLOP 降低）；visual expert 推理时省略；输出单条轨迹。

---

## 3. 结果（论文，未复现）

| Benchmark | DriveMoT-Base | DriveMoT-Depth | DriveMoT-DINO |
|---|---:|---:|---:|
| NAVSIM navtest v1 PDMS | **91.5** | **92.2** | **92.1** |
| NAVSIM navtest v2 EPDMS | **90.9** | **91.3** | **91.4** |
| NAVSIM-v2 navhard two-stage EPDMS | **39.9** | **40.5** | **41.0** |
| HUGSIM zero-shot closed-loop HD-Score（345 scenarios） | **48.3** | **49.3** | **50.2** |
| nuScenes zero-shot open-loop L2 / collision | 0.92 m / 0.06% | 0.90 m / 0.05% | **0.90 m / 0.04%** |

- NavHard：DriveMoT-DINO **41.0**（比最强对比 driving WAM PhysWAM 38.1 高 2.9 分，+7.6% rel）；+1,000h PAI 视频无轨迹监督 → **43.9**（+7.1% rel）；Base 在 1,000h 下 42.4（DINO 仍高 1.5）。
- navtest v1 子指标 DINO：NC98.8/DAC98.8/EP84.8/TTC98.5/C100.0；v2 DINO：NC98.9/DAC98.6/DDC99.8/TLC99.9/EP87.2/TTC98.7/LK98.4/HC98.3/EC87.0。
- 鲁棒性：low light/over-exposure/sensor noise/fog 下 PDMS 退化小于 SimWAM/DriveWAM（Fig.3/9）；视觉专家预测质量与历史 KV 复用消融见附录 C。

---

## 4. 代码级/审计/限制

1. **无公开代码/权重可审计**：committed snapshot 只有元数据；项目页 `jiamingliu-jeremy.github.io/DriveMoT` 无 GitHub/HF/model 链接，论文无 code/weight release URL；无本地运行。
2. **单前视、无 6V/LiDAR/radar**：5 帧前视 480×832 + umT5 instruction + ego speed/history；8 future frames + 8 waypoints；非 S7 fixed-rig 6V 1600×900 + LiDAR/radar；论文 Limitations 自述仅前视，未来计划扩展 surround-view。
3. **非 CARLA 闭环**：NAVSIM v1/v2 + HUGSIM（非 CARLA 3DGS 闭环）+ nuScenes open-loop zero-shot；无 CARLA/B2D/F2D agent/controller，无 work-zone/S5。
4. **成本/依赖**：Wan2.2-TI2V-5B DiT + action/visual experts，80k+50k steps global batch512，H100 216ms/decision；无 3090/VRAM 报告；基础模型/教师权重/训练数据未核；未实测。

---

## 5. 对 S7/S5 的判断

**S7：方法/架构 watchlist，不是部署候选。**
- 可借鉴：在 WAM 中间 future states 上加 **training-only visual expert**，用冻结 DINOv3 语义特征/度量深度教师监督（无需人工标注、不改变推理图、不加延迟）；额外无轨迹驾驶视频可用于 visual world adaptation。
- 不可部署：无公开 code/weights、单前视 480×832、无 6V/LiDAR/radar、216 ms H100/decision（非 20 Hz）、训练 80k+50k steps batch512；不改变 AlignDrive→SparseDriveV2→HiP-AD 顺序和 SafeDriveVLA fallback。
- **S5**：无 work-zone/S5 教师或 CARLA harness。

---

## 6. CPU-only 校验

`experiments/ad_models/test_drivemot_contract.py` 已运行通过（读 snapshot + 论文/项目页事实，CPU only，无 CARLA/GPU/HUGSIM/权重）：

```text
OK: DriveMoT paper/project-page/license/contract check (CPU only).
  arXiv 2612.12541v1 (2026-12-08, 26 pages, CC BY 4.0, no venue; Uber AV Labs)
  no public repo/code/weights found; project page links only paper/author pages
  Wan2.2-TI2V-5B DiT video expert + narrower action expert; training-only DINOv3/depth visual expert (blocks 11,13,15,17,21)
  5 front frames 480x832 @0.5s + umT5 + ego speed -> 8 future frames + 8 waypoints @0.5s (4s)
  NAVSIM v1 91.5/92.2/92.1; v2 90.9/91.3/91.4; navhard 39.9/40.5/41.0 (43.9 +1k h); HUGSIM HD 48.3/49.3/50.2
  H100 3-step reused history 216ms/46.0 TFLOPs; 80k+50k steps batch512; no CARLA/6V/S5; method watchlist
```

事实文件：`repos/ad_models/drivemot/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md}`。

---

## 7. 证明了什么 / 没证明什么

### 证明

- arXiv 2612.12541v1、26 页、8 作者/Uber AV Labs、无 venue、paper CC BY 4.0；
- 无公开 code/repo/weights 链接（项目页/论文审计）；
- 即插即用 training-only visual expert 设计、Wan2.2-TI2V-5B 架构/训练设置/输入输出/推理成本；
- 论文结果口径（NAVSIM/navhard/HUGSIM/nuScenes）及无 CARLA/6V/S5 边界。

### 没证明

- 任何本地/他人代码可运行性、权重存在/可访问/许可、复现结果、3090 VRAM/延迟、CARLA/S5 可迁移性。

---

## 8. 参考

- <https://arxiv.org/abs/2612.12541>
- <https://jiamingliu-jeremy.github.io/DriveMoT/>
- `repos/ad_models/drivemot/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md}`
- `experiments/ad_models/test_drivemot_contract.py`
