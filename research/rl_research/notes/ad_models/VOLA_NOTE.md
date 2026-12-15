# VOLA：开放世界驾驶的 VLM 语义属性预测（Qwen3.5 图像 token + 边界感知解码器 → 7 级可行驶性/5 级脆弱性；WACV 2027；CARLA0.9.15 数据采集；无 LICENSE；开放世界风险属性感知 watchlist）

更新：2026-12-16  
来源：arXiv **2608.11777v2**（v2 2026-12-14，v1 2026-08-12；16 页/8 图/7 表；cs.CV；paper **arXiv nonexclusive-distrib 1.0**；comments **accepted to WACV 2027**）；作者 Yuchen Zhang、Yuan Gao（TUM AVS）、Sebastian Schmidt（TUM Data Analytics and ML）、Johannes Betz（TUM）；公开 repo **`TUM-AVS/VOLA`** commit **`936fec0b73e00689683f07edf6d022197acbbbb0`**（2026-12-14T15:48:39Z "link checkpoints"，49 files/656KB；**无 LICENSE 文件**，GitHub API license null）；snapshot 完整代码（34 Python AST 解析通过）+ **CPU-only CLI 默认值/rank mask 映射/相机内参检查**；checkpoints（HF `TUM-AVS/VOLA` main+ablation）、CARLA0.9.15 数据、StreetHazards/SMIYC/Cityscapes 数据未下载；无 torch/unsloth/CARLA/GPU 运行；结果均论文报告（**未实测**）。  
结论先行：VOLA 把开放世界驾驶感知从固定类别分割改成**稠密有序的行车属性预测**：每个像素预测 **7 级 drivability（可行驶性：当前车道6/可达车道5/不可达同向车道4/红灯规则阻挡3/路外2/对向1/障碍/墙/车/行人/不可行驶0）** 与 **5 级 vulnerability（碰撞后果脆弱性：背景0/障碍1/墙2/车辆3/行人等生物4）**；用 **Qwen3.5-4B** 的图像 token 隐状态（第 **19/32 ≈0.6 深度**，16×16 patch/2×2 merge ≈1/32 token 网格）直接作空间语义表示，无需自回归文本生成/SAM；轻量边界感知解码器（3 级上采样 1/32→1/4 融合零初始化 MobileViT-XXS RGB 特征，再 2 级 PointRend 1/4→1/1，**2^12=4096 点/级**）输出全分辨率属性图；训练用 sigmoid focal（γ2.0/α0.25）、LoRA lr1e-4/decoder lr5e-4、12 epochs/batch4。数据由 **CARLA 0.9.15**（Python3.7）同步模式 autopilot/Traffic Manager 采集：单前视相机 x=2.5m,z=1.5m,pitch−10°, **FOV90° 1280×720**，100 车+100 行人、变化天气，每 2s 模拟时间取帧、ego 位移<0.1m 跳过、每 town 最多 1200 帧；Town01–05+10HD，Town 级划分 train Town02–05 **3,752 帧**/val Town01 **736**/test Town10HD **200**；标签来自 CARLA 车道连通性/红灯 rule_block+语义分割相机，11 类转成 driv 0–6/vul 0–4 两张 rank mask，人工网页检查车道颜色。论文报告：在熟悉类别（CARLA val/test、Cityscapes）与强视觉分割器接近（CARLA test driv/vul mIoU **79.74/83.57**；Cityscapes 84.38/80.39），在**语义新颖异常**（StreetHazards/SMIYC AnomalyTrack）显著领先：vulnerability-rank 平均 recall **67.24 / 69.35**（摘要 69.4%），对比最佳 vision-only 57.1%、最佳 prompted VLM 53.9%；rank4（生物）SMIYC 77.52 vs ≤69.58。边界：只做**单帧属性预测，不做规划/动作**（论文明确说尚未把预测用于控制）；代码公开但**无 LICENSE**；训练需 Qwen3.5-4B+Unsloth/Transformers5.2/peft/bitsandbytes/GPU；仓库 `train.py` CLI 默认匹配论文 Table5 但 `roadseg/config.py` dataclass 默认不同（unsloth/Qwen3-VL-8B-Thinking 等）；非 S7 fixed-rig 6V/CARLA0.9.16 闭环 agent、无 S5 work-zone/LEAD；**S7/S5 开放世界风险属性/语义新颖性感知监控 watchlist**（不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线）。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **VOLA: Improving Open-World Driving by VLM-Based Semantic Attribute Prediction** |
| arXiv/状态 | **2608.11777v2**（v2 2026-12-14，v1 2026-08-12；16 页/8 图/7 表；cs.CV；paper **arXiv nonexclusive-distrib 1.0**；comments **accepted to WACV 2027**） |
| 作者/单位 | Yuchen Zhang、Yuan Gao（Professorship of Autonomous Vehicle Systems, Technical University of Munich）、Sebastian Schmidt（Data Analytics and Machine Learning Group, TUM）、Johannes Betz（TUM） |
| 代码/权重 | **公开 repo** `TUM-AVS/VOLA` commit `936fec0b73e00689683f07edf6d022197acbbbb0`（2026-12-14T15:48:39Z；49 files/656KB；**NO LICENSE**，GitHub API license null，LICENSE 404）；README 链接 HF `TUM-AVS/VOLA`（00_main_model/01_ablation_tap_layer/02_ablation_pointrend/03_ablation_loss）未下载；Qwen3.5-4B/MobileViT-XXS 基座未下载；CARLA/StreetHazards/SMIYC/Cityscapes 数据未下载；无 torch/unsloth/CARLA/GPU 运行 |
| 依赖/数据 | requirements: torch（未 pin，注释 tested cu121 安装匹配 CUDA）、numpy2.2.6、pillow12.1.1、unsloth2026.3.4、unsloth_zoo2026.3.2、transformers5.2.0、peft0.18.1、bitsandbytes0.49.2、accelerate1.13.0、safetensors0.7.0、trl0.24.0、wandb0.25.1；CARLA 数据采集需 CARLA 0.9.15 Python3.7 egg + numpy/opencv/matplotlib/pillow/tqdm/flask；外部条款独立 |

---

## 2. 方法/结果

- **模型（Table5/`train.py` CLI 默认）**：Qwen3.5-4B（32层；tap layer **19 ≈ round(0.6×32)**，由层扫描选出；16×16 patch/2×2 merge≈1/32 网格；短 system+user prompt 通过因果 attention 条件化 image tokens）；边界感知解码器：decoder width **256**，3 段 dense upsample 1/32→1/4 融合零初始化 **MobileViT-XXS** RGB 特征（RGB skip **64**，fine-feature **128**），再加 **2 段 PointRend** 1/4→1/1（每段 **2^12=4096 点**，oversample3/importance0.75）；每属性 1×1 head，输出 **7 driv/5 vuln** rank；无自回归文本生成/无 SAM。训练：sigmoid focal **γ2.0/α0.25**，LoRA lr1e-4，decoder lr5e-4，3% warmup cosine min0.1×，wd0.01，dropout0.1，**epochs12**，batch4，seed42，max_image_pixels921600（1280×720），scale_jitter_max2.0，head_type nominal。
- **CARLA 采集/数据**：CARLA **0.9.15**（Python3.7 egg，`start_collection.sh`）；同步模式、autopilot ego 经 Traffic Manager；100 vehicles/100 walkers、变化天气；**单前视相机** x=2.5,z=1.5,pitch−10°, **FOV90° 1280×720**（另有 depth/semantic/instance 相机供标签）；每 2s 模拟时间存帧、ego 位移<0.1m 跳过、每 town 最多 1200 帧；Town01/02/03/04/05/Town10HD。标签：车道连通性/红灯 rule_block + 语义相机 → 11 类（current/reachable/not_reachable/opposite/rule_block/off_road/obstacles/walls/vehicles/pedestrians/non_drivable）→ `c_attribute_masks.py` 映射 driv rank0–6：`[6,5,4,1,3,2,0,0,0,0,0]`、vul rank0–4：`[0,0,0,0,0,0,1,2,3,4,0]`；网页人工修车道颜色；**Town 级划分** train Town02 –05 = **3,752 帧**、val Town01 = **736**、test Town10HD = **200**。外部评测：Cityscapes（driv 折叠为 3 组、vul 5 级）+ StreetHazards/SMIYC AnomalyTrack（异常像素 vulnerability-rank recall / non-drivable recall）。

| 结果（论文，未实测） | 数值 | 说明 |
|---|---|---|
| 视觉分割基线（Table2，mIoU driv/vul） | CARLA val VOLA **80.87/87.15**；CARLA test **79.74/83.57**；Cityscapes **84.38/80.39** | CARLA test：SegFormer79.50/80.82、UperNet74.85/85.45、DeepLabV3+74.02/72.84、Mask2Former73.50/83.97；Cityscapes 上 UperNet/Mask2Former 等接近或更高，说明熟悉场景视觉分割器已强 |
| 语义新颖异常（Table2，vulnerability-rank recall 均值） | StreetHazards VOLA **67.24**（rank1 78.94/rank2 79.22/rank3 55.88/rank4 **54.91**）；SMIYC VOLA **69.35**（rank1 38.25/rank3 92.27/rank4 **77.52**） | best vision-only：UperNet SH58.73、SegFormer SMIYC57.05；DeepLabV3+55.37/48.80；Mask2Former51.89/43.63；摘要 69.4% vs 57.1% best vision-only/53.9% best prompted VLM；SMIYC rank4 77.52 vs max69.58；SH rank4 54.91 vs max48.10 |
| Prompted VLM 分割器（Table3，零样本无属性训练） | CARLA test mIoU VOLA **79.74/83.57** vs LISA30.79/55.72、GSVA26.46/40.14、OVSeg10.41/26.75、PSALM9.95/32.32、F-LMM6.58/36.33、CorrCLIP3.77/48.23 | SH anomaly driv/vul recall：VOLA99.11/67.24 vs LISA91.57/44.41、OVSeg71.83/45.97、F-LMM28.23/54.60、PSALM21.80/41.13、GSVA34.83/42.70、CorrCLIP12.92/41.95；SMIYC VOLA98.63/69.35 vs LISA69.43/53.90 等；零样本 prompting 不能产生可靠稠密属性图 |
| 消融（Table4/Fig3/Fig4） | loss CARLA val mIoU/rank-MAE：CORAL64.77/81.49（0.2548/0.0324）、CORN78.53/83.95（0.2251/0.0299）、sigmoid focal **80.87/87.15（0.2250/0.0298）** | 层扫描最佳均值在层19（≈60% 深度）；vulnerability 对层不敏感、drivability 更依赖深度；PointRend 在所有测试预算优于 bilinear（+0.30@2^13 到 +1.71@2^12），选 2^12=4096；prompt 影响见附录B |
| 边界/局限 | 单帧、仅 2 属性（drivability/vulnerability）；**不做规划/动作**（论文：VOLA predicts how each region should be treated, but it does not yet act on those predictions；future work 与 planning 耦合） | 标签由 CARLA0.9.15 自动+人工车道修正生成；实际只在 StreetHazards/SMIYC 异常像素上测 semantic novelty；无 S7/S5 闭环 |

---

## 3. 代码级审计/CPU 检查/许可/边界

1. **Repo/snapshot**：TUM-AVS/VOLA commit `936fec0b73e00689683f07edf6d022197acbbbb0`（2026-12-14T15:48:39Z "link checkpoints"，49 files/656KB）；snapshot 全代码 `code/`（train.py、roadseg/24 文件、carla_collection/20 文件含 web app/templates/static、README、requirements、.gitignore、start_collection.sh）；34 Python 文件 AST 解析通过；`repo_tree.txt` 49 行；无 weight/data 文件；**无 LICENSE 文件**（GitHub API license null；LICENSE/LICENSE.md/LICENSE.txt 404）。
2. **CPU 检查**：`train.py` 可在无 torch 下 import 并 `_parse_args([])`，确认 CLI 默认匹配论文 Table5（Qwen/Qwen3.5-4B、epochs12、batch4、lr1e-4/decoder-lr5e-4、decoder-channels256、rgb-skip64、points-per-step4096、fine-encoder mobilevit、head-type nominal、focal-gamma2.0、focal-alpha0.25、llm-tap-ratio0.6、seed42、max-image-pixels921600、decoder-upsample8）；同时确认 `roadseg/config.py` dataclass 默认是开发/旧默认（`unsloth/Qwen3-VL-8B-Thinking`、epochs10、batch1、head_type corn、decoder_channels128、points_per_step2048、fine_encoder cnn），直接 `TrainingConfig()`/checkpoint fallback 无 `model_name` 时会偏离论文运行。合成 11 类 mask 运行 released `carla_collection/c_attribute_masks.py`，验证 driv/vul 映射与 class≥11 拒绝；`projection.build_intrinsic_matrix(1280,720,90)` 得 fx=fy=640,cx=640,cy=360；输出见 `cpu_check_output.txt`；`test_vola_contract.py` 每次重跑这些 CPU 检查（`sys.dont_write_bytecode` 防缓存）；无 torch/unsloth/CARLA/权重/数据。
3. **许可/可用性**：paper arXiv nonexclusive-distrib 1.0（WACV 2027 accepted）；**repo 无 LICENSE**（不可假定可复用/再分发，需联系作者/待补）；HF checkpoints 未下载且条款未核；Qwen3.5-4B/MobileViT-XXS/timm/CARLA0.9.15/StreetHazards/SMIYC/Cityscapes 上游条款独立；requirements 需 unsloth/transformers5.2/peft/bitsandbytes/accelerate + GPU（4B VLM LoRA），本机 8GB/无 torch 不可跑。
4. **局限**：非驾驶规划器/CARLA0.9.16 闭环 agent；单前视 1280×720 FOV90 相机安装位置固定（x2.5,z1.5,pitch−10），非 S7 fixed-rig6V/radar/LiDAR，无动作/轨迹输出，无 S5 work-zone/LEAD；数据集需 CARLA0.9.15 Python3.7 + 网页人工修正；外部异常基准仅两套像素级；无时间序列/时序一致性；无 planning 反馈。

---

## 4. 对 S7/S5 的判断

**S7/S5：开放世界感知/风险属性（drivability/vulnerability）OOD 安全监控 watchlist，不是部署候选。**
- 可借鉴：① 把“类别未知”转成可操作的行车属性（能否驶过、碰撞多严重）而非仅 unknown 标志；② 直接读取 VLM 中间层 image tokens（层19/32）避免文本生成，边界感知解码器+PointRend 细化；③ 语义新颖性评测（StreetHazards/SMIYC）与层/PointRend/损失消融；④ CARLA0.9.15 单前视采集+11类→rank mask 管线（Town级划分避免同街泄漏）可作 S7/S5 合成数据标签参考。
- 不可直接用于 S7：不是 planner/动作模型/CARLA0.9.16 闭环，无轨迹/控制输出；单相机 1280×720 FOV90 非 fixed-rig 6V；无 LICENSE（不可复用/再分发）；HF 权重/数据未下载；训练需 4B VLM+unsloth/bitsandbytes/GPU；无 S5 work-zone；**不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线**。

---

## 5. CPU-only 校验

`experiments/ad_models/test_vola_contract.py` 已运行通过（读 snapshot/论文/代码事实 + 34 Python AST + CLI/config/mask 脚本/相机内参 CPU 检查，无 GPU/CARLA/torch/权重/数据）：

```text
OK: VOLA paper/repo/mask-pipeline/config contract check (CPU only).
  arXiv 2608.11777v2 (v1 2026-08-12/v2 2026-12-14, 16 pages/8 figures/7 tables, cs.CV, WACV 2027 accepted; arXiv nonexclusive-distrib 1.0)
  repo TUM-AVS/VOLA commit 936fec0 (2026-12-14, 49 files, NO LICENSE/GitHub API null); snapshot full code/34 Python AST-parsed; checkpoints HF/data not downloaded
  method Qwen3.5-4B layer19/32 image tokens + MobileViT-XXS boundary decoder + 2-stage PointRend (2^12=4096 pts/stage) -> 7-rank drivability + 5-rank vulnerability; sigmoid focal γ2/α0.25
  CARLA0.9.15 single front cam x2.5,z1.5,pitch-10 FOV90 1280×720; train Town02-05 3752/val Town01 736/test Town10HD 200; 34 Python AST + CLI defaults vs Table5 + synthetic 11-class rank masks + K(1280,720,90) CPU checked
  results: CARLA test mIoU79.74/83.57; novel-object vuln mean67.24 StreetHazards/69.35 SMIYC (69.4 vs57.1/53.9); config.py dataclass defaults stale vs CLI; no planner/action; open-world risk-attribute perception watchlist; 未实测
```

事实/代码文件：`repos/ad_models/vola/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md,commits.txt,repo_tree.txt,cpu_check_output.txt,code/...}`。

---

## 6. 证明了什么 / 没证明什么

### 证明

- arXiv 2608.11777v2、16页/8图/7表、WACV 2027 accepted、arXiv nonexclusive-distrib 1.0、作者/单位；
- repo commit936fec0/49 files/无 LICENSE/34 Python AST；CLI 默认匹配 Table5、config dataclass 默认偏离、rank mask 映射、K 检查；
- Qwen3.5-4B layer19 + MobileViT-XXS + PointRend 设计、CARLA0.9.15 单前视采集/数据划分、mIoU/异常 recall/消融数字；
- 无 planner/动作、无 LICENSE、权重/数据未下载、无 S7/S5 兼容边界。

### 没证明

- HF 权重/数据可用性与复现；CARLA0.9.15 采集/训练/推理；外部 StreetHazards/SMIYC 测试；S7 fixed-rig 或 S5 work-zone 迁移；未实测。

---

## 7. 参考

- <https://arxiv.org/abs/2608.11777>
- <https://github.com/TUM-AVS/VOLA>
- <https://huggingface.co/TUM-AVS/VOLA>（checkpoints 未下载）
- `repos/ad_models/vola/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md,code/...}`
- `experiments/ad_models/test_vola_contract.py`
