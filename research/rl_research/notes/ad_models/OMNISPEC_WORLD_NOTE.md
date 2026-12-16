# OmniSpec-World：面向视觉融合的持续场景估计世界模型（港科大广州 Xilai Li/Lei Zhu；2.54B 3D block-causal DiT + Wan2.2-TI2V-5B 前缀 + CN-BDF 可靠度相位 + 模态非对称零相位恢复级联 + signed band-bounded readout；OmniDeg-Bench/TempWorld-Bench 传感器退化/blackout 持续估计；arXiv nonexclusive；代码 Apache-2.0 短声明、Scheme B 权重未下载；multispectral perception robustness/degraded-sensor world-state estimation watchlist）

更新：2026-12-16  
来源：arXiv **2612.24587v1**（2026-12-15 14:43:19 UTC；cs.CV；comments **22 页/11 图 + 项目页**；HTML 全文 **18 编号表（1–18）/11 图**；PDF 17,898KB 未下载、页数未本地核验；paper **arXiv nonexclusive-distrib 1.0**；无 venue/journal ref）；作者 Xilai Li、Lei Zhu（香港科技大学（广州））；项目页 `https://ixilai.github.io/OmniSpec-World/`；GitHub **`ixilai/OmniSpec-World`** commit **`2f3dfbaba46c6080253fc42a3858a8b78512dbb7`**（2026-12-16T06:47:08Z；main；**root LICENSE 为 783B 短式 Apache-2.0 声明**，Copyright 2026 Xilai Li and Lei Zhu, HKUST Guangzhou；GitHub API license Other/NOASSERTION；pyproject/README/MODEL_CARD 声明 Apache-2.0；DATA_LICENSES 明确原始数据集不重分发、外部条款独立；**权重不在 repo、未下载/未验证**：MODEL_CARD/README 声称 Scheme B 发布 ~130MB adapters/readout，与 Wan-AI/Wan2.2-TI2V-5B（Apache-2.0）配对，但 `scripts/download_weights.sh` 仅在有 huggingface-cli 时下载基础模型并打印手动放置/校验 SHA-256 指示，MODEL_CARD（48 行）未提供 README 所称 SHA-256 digest 值）；tree 120 entries/96 blobs/44,138,624B raw（含 project-page 资产 19.7MB PDF/figures、27 example PNGs、uv.lock 316KB；repo API size 80,065KB）；snapshot 6 根文件 + `code/` 50 选中文本/代码文件/191,652B（29 Python/3,280 行 AST 通过，5 YAML safe_load，5 pytest suites，8 scripts，benchmark/verify_ledger.py）；排除 project-page/examples/uv.lock/图片/PDF/权重/数据；无本地 GPU/torch/数据/CARLA 运行（**未实测**）。  
结论先行：该工作把**已配准的可见光+长波红外（RGB+LWIR）图像/视频融合**重构为**持续因果场景估计**，避免直接融合原始观测时传感器故障/blackout 与场景结构纠缠。核心为 **2.54B 参数的 3D block-causal 世界模型**：取 Wan2.2-TI2V-5B 的 20 个 block 前缀（2,540,852,096 未合并 / 2,521,846,656 合并活跃 DiT 参数），加 22,591,360 可训练 rank-16 LoRA + CN-BDF AdaLN（19,005,440 LoRA + 3,585,920 AdaLN）；冻结 705,804,588 参数 48 通道 Wan2.2-VAE + rank-4 因果热红外 encoder LoRA；15,180 参数 GPUReliabilityNet/Ridge 投影器（FFT 相位相关 dx/dy/scale/peak + 空间创新 stem + 7 分位数 → 96-D LayerNorm+SiLU；ridge λ=12 on `[1,z,|z|,z²]` + 6 mechanism heads）输出每传感器 corrupt energy/机制。**CN-BDF** 闭式相位律：`e=max(2δ−v,0)`，`φ=e/(1+e)`，死区 `2δ≤v ⇒ φ=0`；有效噪声比例 `k=1−a(1−k0)(1−φ)`，推理 k0=0；W=6 rolling clean-endpoint KV cache、K=8 Welford 后验轨迹。**模态非对称零相位恢复级联**：干净流（φ=0 且 β≤0.05）SHA-256 bit-exact 旁路 `r2^m=x_t^m`；退化流经两级 4-scale BoundedFiLMUNet（widths 48/96/192/256、depths 2/2/3/4、20/37 输入通道、34-D FiLM；9,484,229 参数）恢复，先局部清除干扰再全局散射/光照。**Signed band-bounded readout**（总 readout 9,515,461 参数）：5×5 binomial Gaussian bands、Sobel τ1=12、7×7 local std τ2=9、增益 1.15σ(g)∈(0,1.15)、逐点源包络 `C_j=max_m|B_j r2^m|+1e-4`、YCbCr gamut-safe 重建。输入需空间配准 RGB+LWIR（无 LiDAR/radar），可选 exposure_beta 0..1；输出 fused_rgb/fused_y/r2_rgb/r2_ir/world_rgb/world_ir/phase；流式推理严格因果 8 帧 chunk、4n+1 尾部 padding/原生裁剪、future_frames_accessed=0。结果（论文 HTML/README/MODEL_CARD，未实测）：**OmniDeg-Bench 216 对/9 退化** blind PSNRmax25.36/SSIM0.6338/SSIMmax0.8556/MS-SSIM0.8947/VIF0.3122/MI3.694/FMI0.5400/Qabf0.4956/Nabf0.1072/Q_M0.6855/Q_CV506.6（声称超过 oracle-prompted Text-IF 20.65 PSNR 的多尺度保真/感知质量）；**Track A 干净静态 1,958 对** PSNRmax31.12/SSIM0.7036/MI4.633/Qabf0.6483/Nabf0.0893；RefRT31 视频 26.63/0.742/Nabf0.050；VT-MOT118 视频 28.28/0.692/Nabf0.090；**Track B 2,105 天气对** 平均 18.52/0.6529/Nabf0.1469；**下游** FMB SegFormer-B0 mIoU **31.58%** vs Visible23.13/Thermal IR19.82/Simple Max21.10/EvoFuse20.22（+11.36pp over EvoFuse）；M3FD YOLOX AP **0.3027** vs VIS0.2309/IR0.2007/P2Fusion0.2214/EvoFuse0.2431；VT-MOT 16 帧 blackout 跟踪正 MOTA（1,780 GT boxes，+0.3382 blackout MOTA）；**世界模型控制**：16 帧 blackout 相对 No-World-Prior 平均 +5.00 dB（19.40 vs 14.40；EMA 19.85）；Adapting Wan2.2 rank-16 LoRA 将长时域 rollout MSE 降 78.2%；FMB Full Matched 31.58% vs w/o World Prior 30.02%；确定性零噪声回归损失 7.40 dB 干净热红外保真；**Table 11 运行**：H100 480×640 bf16 独立 readout 76.2ms/13.13FPS/0.95GiB，完整静态 266.1/269.0ms/8.75GiB，8 帧因果视频 165.1ms/frame/6.06FPS（H200 6.60FPS）/13.39GiB；训练复现 <22GiB on 1×24GB GPU；model card 建议 12GB 静态/16GB 视频。审计/边界/局限：代码/文档/配置静态审计通过；`test_omnispec_world_contract.py` 通过（29 Python/3,280 行 AST；5 YAML；manifest+verify_ledger PASS 2,370,551 evals；纯 NumPy/OpenCV corruption/blackout/AGC smoke；torch>=2.2/safetensors/huggingface_hub 缺失，5 个 pytest 套件未跑）；**weights 不在 repo 且未下载**，下载脚本缺 adapters 自动获取/无 SHA 值；root LICENSE 为短式 Apache-2.0（GitHub API NOASSERTION）；数据集外部学术/非商用条款；要求空间配准 RGB+LWIR（严重视差/FOV 不匹配会退化），blackout 估计是学习到的视觉场景估计而**非标定物理温度**，双传感器 blackout 不确定性累积；无 LiDAR/radar/planner/CARLA0.9.16/B2D0.0.4/fixed-rig 6V+LiDAR+5radar/S5 work-zone/LEAD。**S7/S5：multispectral perception robustness / degraded-sensor world-state estimation watchlist**（可借鉴：可靠性条件化的因果 VIS-IR 融合、模态非对称零相位精确旁路、signed band-bounded readout、W=6 rolling KV blackout imagination 与 streaming-outage 评测协议；**不是** S7 6V 部署候选或 S5 教师；不改 AlignDrive→SparseDriveV2→HiP-AD 顺序、SafeDriveVLA 单前视 fallback 或 S5 LEAD/CaRL 教师路线）。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **World Models for Visual Fusion: Persistent Scene Estimation under Sensor Degradation** |
| arXiv/状态 | **2612.24587v1**（2026-12-15；cs.CV；comments 22 页/11 图+项目页；HTML 18 编号表（1–18）/11 图；PDF 17,898KB 未下载、页数未本地核验；paper arXiv nonexclusive-distrib 1.0） |
| 作者/单位 | Xilai Li、Lei Zhu（香港科技大学（广州）） |
| 项目/代码 | https://ixilai.github.io/OmniSpec-World/ ；GitHub `ixilai/OmniSpec-World` commit `2f3dfbaba46c6080253fc42a3858a8b78512dbb7`（2026-12-16T06:47:08Z；main；root LICENSE 783B 短式 Apache-2.0 notice/API NOASSERTION；tree 120 entries/96 blobs/44,138,624B raw；snapshot code/ 50 文件/191,652B + 6 根文件；无权重/数据） |
| 权重/许可 | MODEL_CARD/README 声明 Scheme B ~130MB adapters/readout（22.59M LoRA+CN-BDF、15,180 reliability、9.52M readout、Track E readouts）配 Wan-AI/Wan2.2-TI2V-5B Apache-2.0；**权重未在 repo/未下载/未验证**；`scripts/download_weights.sh` 仅基础模型下载+手动放置说明；MODEL_CARD 无 SHA-256 hex 值；DATA_LICENSES 原始数据集不重分发 |
| 方法/评测 | 2.54B 3D block-causal 世界模型（20 层 Wan2.2-TI2V 前缀+LoRA/CN-BDF；frozen Wan2.2-VAE+rank4 thermal LoRA）；96-D reliability/Ridge；CN-BDF 闭式相位/死区；W=6 KV、K=8 后验；模态非对称零相位恢复级联（bit-exact 旁路）；signed band-bounded readout；配准 RGB+LWIR；8 帧因果 chunk/future=0；OmniDeg-Bench/weather/video/blackout/perception/transfer；torch>=2.2 未装，pytest 未跑 |

---

## 2. 方法/结果（论文 HTML/README/MODEL_CARD，未实测）

- **方法/架构**：见上（20-block Wan2.2-TI2V-5B 前缀+CN-BDF AdaLN+rank-16 LoRA；frozen 48-ch Wan2.2-VAE+rank-4 thermal LoRA；96-D reliability/Ridge λ12；W=6 rolling KV；K=8 Welford posterior；BoundedFiLMUNet 级联；signed band-bounded readout；causal 8-frame chunks 4n+1）。
- **关键结果**：

| 结果（未实测） | 数值/内容 | 说明 |
|---|---|---|
| OmniDeg-Bench (216 pairs/9 degradations) | PSNRmax25.36/SSIM0.6338/SSIMmax0.8556/MS-SSIM0.8947/VIF0.3122/MI3.694/FMI0.5400/Qabf0.4956/Nabf0.1072/Q_M0.6855/Q_CV506.6 | best blind；超 oracle Text-IF 多尺度/感知质量 |
| Track A/B 干净与天气 | 干净静态1,958对 31.12/0.7036/Nabf0.0893；RefRT31 26.63/0.742/0.050；VT-MOT118 28.28/0.692/0.090；天气2,105对 18.52/0.6529/Nabf0.1469 | 单统一 checkpoint |
| 下游感知 | FMB SegFormer-B0 mIoU31.58% vs VIS23.13/IR19.82/EvoFuse20.22；M3FD YOLOX AP0.3027 vs VIS0.2309/IR0.2007/EvoFuse0.2214；VT-MOT blackout +0.3382 MOTA | 退化感知下游 |
| 控制/运行 | blackout +5.00dB over No-World-Prior（19.40 vs14.40；19.85 EMA）；LoRA rollout MSE −78.2%；H100 readout76.2ms/13.13FPS/0.95GiB、静态266.1/269.0ms/8.75GiB、视频165.1ms/6.06FPS（H200 6.60）/13.39GiB；训练<22GiB/24GB | 2.54B GPU 依赖 |
| 局限/许可 | 需空间配准 RGB+LWIR；blackout 非物理温度估计；双 blackout 不确定性累积；无 LiDAR/radar/planner/CARLA/B2D/S7/S5；weights 不在 repo 未下载/无 SHA 值；LICENSE 短式/API NOASSERTION；外部数据许可；torch 缺未跑 pytest | 未实测 |

---

## 3. 代码级审计/许可/边界

1. **可用性/许可**：GitHub `ixilai/OmniSpec-World` commit `2f3dfbaba46c6080253fc42a3858a8b78512dbb7`（2026-12-16；main）；root LICENSE 为 783B 短式 Apache-2.0 声明（Copyright 2026 Xilai Li and Lei Zhu, HKUST Guangzhou；GitHub API Other/NOASSERTION）；pyproject/README/MODEL_CARD 声明 Apache-2.0；DATA_LICENSES 声明原始数据集不重分发、外部条款独立；Wan2.2-TI2V-5B 上游 Apache-2.0；snapshot 6 根文件 + code/ 50 文本/代码文件/191,652B（不含 project-page/examples/uv.lock/图片/PDF/权重/数据）；`test_omnispec_world_contract.py` 通过；无本地 GPU/权重/数据/CARLA。
2. **代码级检查**：29 Python/3,280 行 AST 通过；5 YAML safe_load 通过（world_2p54b_w6/readout_omnispec/inference_video_8f/inference_image/tempworld_bench）；manifest JSON 解析 + `benchmark/verify_ledger.py` PASS（2,370,551 累计评估；225 序列/16,658 对；176 unique videos）；纯 NumPy/OpenCV corruption/blackout/AGC smoke 通过（9 条件；IR blackout availability=0 暗帧均值~23/255；AGC gains [T,2]）；torch>=2.2/safetensors/huggingface_hub 未安装，5 个 pytest 套件（test_cn_bdf/test_band_bound/test_causality/test_streaming_cache/test_zero_phase_bypass）未运行；无模型/权重推理。
3. **权重审计**：MODEL_CARD/README 声称 Scheme B ~130MB adapters/readout（omnispec_world_w6_cnbdf_lora_3200.safetensors 22,591,360 params；omnispec_reliability_v3_calibrated.safetensors 15,180；omnispec_world_readout_ema_2400.safetensors 9,515,461；Track E readouts omnispec_readout_{mff,mef,mif}.safetensors）并与 Wan-AI/Wan2.2-TI2V-5B 配对；但权重不在 repo，`scripts/download_weights.sh` 仅尝试通过 huggingface-cli 下载 base 并打印手动放置/校验 SHA-256 指示；MODEL_CARD（48 行）中未发现 64-hex SHA 值，尽管 README 称有 SHA-256 records；未下载/未验证。
4. **边界**：配准 RGB+LWIR 图像/视频融合与退化/blackout 场景估计；非 AD planner/CARLA0.9.16/B2D/fixed-rig 6V+LiDAR/radar/S5 work-zone/LEAD；blackout 图像是学习估计而非标定温度；无 LiDAR/radar。

---

## 4. 对 S7/S5 的判断

**S7/S5：multispectral perception robustness / degraded-sensor world-state estimation watchlist，不是部署候选/教师。**
- 可借鉴：① 把传感器故障/blackout 与场景表征解耦的因果世界模型重构（reliability-conditioned noise phase）；② 模态非对称零相位恢复级联：干净流 SHA-256 bit-exact 旁路，退化流局部干扰清除→全局散射/光照恢复；③ CN-BDF 闭式死区/相位律与 W=6 rolling clean-endpoint KV 的 blackout 想象；④ signed band-bounded readout 用源包络约束细节避免合成 halo；⑤ 明确的 source-isolation/dedup manifest 与 TempWorld-Bench blackout/AGC/four-way outage 协议、live verification ledger；⑥ 下游感知与跨任务 readout 评测。
- 不可直接用于 S7/S5：输入需空间配准可见光+LWIR，S7 fixed-rig 6V+LiDAR+5radar 无热红外相机；无 LiDAR/radar/交通语义/planner；无 CARLA0.9.16/B2D0.0.4/S5 work-zone/LEAD；权重不在 repo/未验证且 download 脚本缺 adapter 自动获取/SHA 值；2.54B 模型需 ~12GB 静态/~16GB 视频 GPU（H100 参考）；root LICENSE 仅短式声明/API NOASSERTION；数据集外部条款；blackout 非标定温度且双 blackout 不确定性增长；不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线。

---

## 5. CPU-only 校验

`experiments/ad_models/test_omnispec_world_contract.py` 已运行通过（CPU-only 读 snapshot/论文 HTML/GitHub 代码文档 config/manifest/license，无权重/数据/GPU/CARLA）：

```text
OK: OmniSpec-World paper/HTML/GitHub code/doc/license/manifest static contract check (CPU only).
  arXiv 2612.24587v1 (2026-12-15, cs.CV, comments 22 pages/11 figures + project page; HTML 18 numbered tables/11 figures; PDF 17,898KB not downloaded; paper arXiv nonexclusive-distrib 1.0; HKUST Guangzhou Xilai Li/Lei Zhu)
  repo ixilai/OmniSpec-World commit 2f3dfbaba46c6080253fc42a3858a8b78512dbb7 (2026-12-16T06:47:08Z; main); root LICENSE 783B short-form Apache-2.0 notice (Copyright 2026 Xilai Li and Lei Zhu, HKUST Guangzhou; GitHub API NOASSERTION); pyproject/README/MODEL_CARD declare Apache-2.0 for code/TempWorld-Bench tools; DATA_LICENSES raw datasets not redistributed; tree 120 entries/96 blobs/44,138,624B raw incl project-page assets + 27 example PNGs + uv.lock; snapshot 6 root files + code/ 50 selected text/code files/191,652B (29 Python/3,280 lines, 5 YAML, 5 pytest suites, 8 scripts) excluding images/PDF/uv.lock; no weights/datasets
  weights NOT in repo/not downloaded: MODEL_CARD/README declare Scheme B ~130MB adapters/readout (22,591,360 Stage-1 LoRA+CN-BDF AdaLN; 15,180 GPUReliabilityNet; 9,515,461 Stage-2 EMA readout; Track E readouts) paired with Wan-AI/Wan2.2-TI2V-5B Apache-2.0; scripts/download_weights.sh only tries base via huggingface-cli if present and prints manual adapter placement/SHA-256 verification; MODEL_CARD (48 lines) has no 64-hex SHA digest despite README 'SHA-256 records' claim
  method: 2.54B (2.522B active merged) 3D block-causal visual-fusion world model: 20-block Wan2.2-TI2V-5B prefix + rank-16 LoRA/CN-BDF AdaLN; frozen 705.8M Wan2.2-VAE + rank-4 causal thermal encoder LoRA; 96-D GPUReliabilityNet/Ridge (FFT phase correlation+quantiles; lambda12 on [1,z,|z|,z^2]+6 mechanism heads); CN-BDF phi=e/(1+e), dead zone 2delta<=v; W=6 rolling clean-endpoint KV; K=8 Welford posterior; modality-asymmetric zero-phase cascade (BoundedFiLMUNet widths48/96/192/256 depths2/2/3/4, 34-D FiLM; bit-exact clean bypass); signed band-bounded readout (5x5 binomial bands, Sobel tau12, 7x7 std tau9, gain 1.15*sigma, envelope +1e-4, YCbCr); registered RGB+LWIR; causal 8-frame chunks 4n+1 tail pad/native crop, future_frames_accessed=0
  results (paper HTML/README/MODEL_CARD, 未实测): OmniDeg-Bench 216 pairs PSNRmax25.36/SSIM0.6338/SSIMmax0.8556/MSSSIM0.8947/VIF0.3122/MI3.694/FMI0.5400/Qabf0.4956/Nabf0.1072/QM0.6855/QCV506.6; clean stills PSNRmax31.12/SSIM0.7036/MI4.633/Qabf0.6483/Nabf0.0893; RefRT31 26.63/0.742/Nabf0.050; VT-MOT118 28.28/0.692/Nabf0.090; Track B mean18.52/0.6529/Nabf0.1469; FMB SegFormer-B0 mIoU31.58% vs VIS23.13/IR19.82/EvoFuse20.22; M3FD YOLOX AP0.3027 vs VIS0.2309/IR0.2007/EvoFuse0.2214; blackout +5.00dB over No-World-Prior (19.40 vs14.40; 19.85 EMA); LoRA adaptation cuts rollout MSE78.2%; H100 still266.1/269.0ms 8.75GiB, video165.1ms/frame 6.06FPS 13.39GiB (H200 6.60FPS), isolated readout76.2ms/13.13FPS/0.95GiB
  CPU checks: 29 Python/3,280 lines AST-pass; 5 YAML safe_load pass; manifest JSON + verify_ledger.py PASS (225 seq/16,658 pairs; 4,392 frames; 1,958 stills; 149 videos/131,475 frames; 2,105; 216; 2,265; 2,596; 205; 176 unique; 2,370,551 evals); NumPy/OpenCV corruption/blackout/AGC smoke pass (9 OmniDeg conditions; IR blackout availability=0 + dark-frame ~23/255; AGC gains [T,2]); torch>=2.2/safetensors/huggingface_hub absent so 5 pytest suites NOT run; no model/weights/datasets/GPU/CARLA
  caveats: registered RGB+LWIR only (no LiDAR/radar; S7 fixed-rig has no thermal camera); blackout outputs are non-radiometric learned visual estimates, dual blackout uncertainty grows; datasets external/noncommercial terms; weights unavailable/unverified; short-form LICENSE/API NOASSERTION; 2.54B needs ~12/16GB GPU; multispectral perception robustness/degraded-sensor world-state estimation watchlist; not S7/S5; 未实测
```

事实文件：`repos/ad_models/omnispec_world/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md,commits.txt,cpu_check_output.txt}` + `code/`（50 文件/191,652B）。

---

## 6. 证明了什么 / 没证明什么

### 证明

- arXiv 2612.24587v1、cs.CV、2026-12-15、comments 22 页/11 图+项目页、HTML 18 表格/11 图、PDF 未下载、paper arXiv nonexclusive-distrib 1.0、HKUST Guangzhou Xilai Li/Lei Zhu；
- GitHub `ixilai/OmniSpec-World` commit `2f3dfbaba46c6080253fc42a3858a8b78512dbb7`、tree 120 entries/96 blobs/44,138,624B raw、root LICENSE 783B 短式 Apache-2.0/API NOASSERTION、DATA_LICENSES 不重发数据集、权重不在 repo/下载脚本/SHA 值缺失；
- 代码/配置/文档/测试存在与静态审计内容；29 Python AST、5 YAML、manifest+verify_ledger PASS、NumPy/OpenCV smoke；方法/结果/局限；未实测。

### 没证明

- 权重/模型推理、Table1–18 数值复现、H100 时间/显存、数据集与训练-评测流水线实际运行、5 个 torch pytest 套件、S7/S5/CARLA 迁移。**未实测**。
