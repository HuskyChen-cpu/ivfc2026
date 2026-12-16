# X-MOS：异构跨 LiDAR 移动目标分割（庆尚国立大学，ICRA 2026；多教师传感器感知蒸馏 + 128→16 伪线束课程；MIT 代码；LiDAR cross-sensor MOS watchlist）

更新：2026-12-16  
来源：arXiv **2612.10540v1**（2026-12-07；cs.RO 主类 + cs.CV；PDF **9 页/5 图/3 表**；paper **arXiv nonexclusive-distrib 1.0** + PDF accepted-version **© 2026 IEEE** personal use permitted，其他用途需 IEEE 许可；已发表 **2026 IEEE ICRA**，DOI **10.1109/ICRA57385.2026.11696227**，accepted version）；作者 Minjae Lee、Ilhwan Ha、Sang-Min Choi、Gun-Woo Kim*、Suwon Lee*（Dept. of Computer Science and Engineering, Gyeongsang National University, Jinju-si 52828, South Korea）；GitHub **`MinChoi0129/X-MOS`** commit **`f07b6d6f7b897b61da6b988134f3b9a4d0ded4eb`**（2026-11-24，Update citation；前一条 243c279 restructure；default main；**root LICENSE MIT**，Copyright (c) 2022 Benedikt Mersch & Cyrill Stachniss，沿用 4DMOS 基线；tree 59 blobs/0.12MB；snapshot `code/` 59 text/code 文件/0.12MB；无 checkpoint/权重/数据）；repo 内无权重，configs 引用外部 `checkpoints/helimos_*.ckpt`（未下载/核验）；无 torch/MinkowskiEngine/kiss_icp/GPU/HeLiMOS 数据本地运行（**未实测**）。  
结论先行：X-MOS 是**面向异构 LiDAR 的移动目标分割（MOS）跨传感器泛化框架**（非 planner/CARLA 环境）：基于非投影 4D 稀疏点云 **4DMOS**（MinkowskiEngine）；为 HeLiMOS 4 种传感器 **Ouster OS2-128（O，全向高密）、Velodyne VLP-16（V，全向稀疏 16 线）、Aeva Aeries II（A，固态高密）、Livox Avia（L，固态高密）**训练传感器专用 expert teacher；对稀疏 V 使用**多级自适应 teacher 生成器**：顺序 pseudo beam-down 阶段 **128→64→32→16** 线（目标线束 M=[64,32,16]，源簇 K=[128,64,32]，beam 内保留概率 p=0.5），得到 ready-to-learn pseudo 16-line 模型 MP16，再在真实 Velodyne 上微调为 V expert teacher；学生模型用 MP16 初始化，在全部 4 个传感器数据上训练，并把**传感器类型作为 privileged information**：teacher activator TA 按样本选择对应 expert teacher；loss `L_total = λ1 L_MOS(gt) + λ2 L_KD(teacher, student)`，λ1=0.3、λ2=0.7、温度 τ=3；最终学生参数量与基线相同，训练时间约 **5–6×** baseline。评测：HeLiMOS 4 传感器 train/val/test，moving points IoU/mIoU；Table I 单传感器/分组/All 基线；Table II MLA/学生蒸馏消融；Table III 零样本不微调迁移到 Apollo-Southbay（Velodyne VLS-128）、Sipailou Campus（Avia Livox）、SemanticKITTI（Velodyne HDL-64E）；RTX 4090。结果（论文，未实测）：**Table I 基线 HeLiMOS val/test mIoU**：Case001 Ouster **.786/.471**（O .706、V .086、Omni .396、A .570、L .523、Solid .547）；Case002 Velodyne .508/.286；Case003 Aeva .813/.608；Case004 Livox .853/.503；Case005 Omni .675/.540；Case006 Solid .844/.644；**Case007 All .831/.670**（O .776、V .386、Omni .581、A .795、L .723、Solid .759）。**Table II 消融**：Case008 Velodyne MLA Teacher Generation **.644/.634**（V test .499，较 Case002 .215 翻倍）；Case009 All+Sensor-Aware Weight Transfer（随机初始化）.825/.689；**Case010 All（Ours）.831/.717**（O .799、V .486、Omni .643、A .824、L .757、Solid .791），优于 All 基线 .670、random-init .689、attention .815/.636、average .810/.646。**Table III 零样本泛化**：Apollo-Southbay Velodyne VLS-128 test **.779**；Sipailou Campus Avia Livox val **.978**/test **.948**；SemanticKITTI Velodyne HDL-64E val **.432**/test **.569**（对比原 4DMOS 论文 * val .719/test .652；模型结构/训练配置不同仅作参考）。**代码级/CPU 检查**：30 Python/**2,469** 行（newline+1口径）AST 通过；16 YAML safe_load 通过；配置校验：`config/xmos/5_student.yaml` kd_mode=sensor_aware、lambda_ce .3/lambda_kd .7/temperature 3.0、keep_training_weights=checkpoints/helimos_mla_32to16.ckpt、O/A/L/V teacher 权重路径；`1_mla_128to64/2_mla_64to32/3_mla_32to16` distill_chain [128,64,32,16]/stage index 0/1/2、pseudo_beam_down True；`4_velodyne_teacher` 从 mla_32to16 微调；`config/test/full_range` max_range_mos=-1；纯 NumPy `tests/equivalence/make_synthetic_helimos.py`：ray_box 简单射线=[1, inf, inf]，frame0 scan shapes/moving counts Ouster (46080,3)/611、Velodyne (5760,3)/119、Aeva (10240,3)/564、Avia (5760,3)/126；`datasets/sensors.py` 注册 O/V/A/L index 0/1/2/3、TEACHER_KEYS (O,A,V,L)；无 torch/MinkowskiEngine/GPU/HeLiMOS/权重/CARLA。局限：训练时间 5–6×、学生参数量不变；仅验证 4DMOS 架构；对未见传感器规格（SemanticKITTI HDL-64E）零样本仍有限（FP/FN、val .432/test .569 低于参考 4DMOS 论文）；HeLiMOS 仅 4 传感器；未来 few-shot 未知传感器适配和其它架构。**S7/S5 异构 LiDAR 感知（MOS/跨传感器迁移）watchlist**（非 planner/CARLA0.9.16 闭环/S7 fixed-rig 部署/S5 教师；不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线）。  

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **X-MOS: A Heterogeneous Cross-LiDAR Generalization Framework for Moving Object Segmentation** |
| arXiv/发表 | **2612.10540v1**（2026-12-07；cs.RO/cs.CV；9 页/5 图/3 表；paper **arXiv nonexclusive-distrib 1.0** + PDF ©2026 IEEE personal-use；**2026 IEEE ICRA** DOI **10.1109/ICRA57385.2026.11696227** accepted version） |
| 作者/单位 | Minjae Lee、Ilhwan Ha、Sang-Min Choi、Gun-Woo Kim*、Suwon Lee*（Gyeongsang National University, Jinju-si, South Korea） |
| 仓库/许可 | `MinChoi0129/X-MOS` commit `f07b6d6...`（2026-11-24）；root **MIT** Copyright (c) 2022 Benedikt Mersch & Cyrill Stachniss（4DMOS 基线）；tree 59 blobs/0.12MB；snapshot code/ 59 文件/0.12MB；无 checkpoint/数据 |
| 依赖/数据 | 4DMOS + patched MinkowskiEngine；Docker CUDA12.8.1+torch2.7.1，requirements numpy<2/pytorch_lightning 2.5.1/kiss-icp 1.2.3/diskcache/pydantic/pyyaml；HeLiMOS（O/V/A/L）与 Apollo-Southbay/Sipailou/SemanticKITTI 外部数据；RTX 4090；未本地运行 |

---

## 2. 方法/结果（论文，未实测）

- **方法/协议**：见上（4DMOS/MinkowskiEngine；4 传感器 expert teachers；V 的 128→64→32→16 伪线束课程+真实 V 微调；MP16 初始化学生；sensor-aware 多教师蒸馏以传感器类型为 privileged info，λ1=.3/λ2=.7/τ=3；HeLiMOS 4 传感器+3 外部数据集零样本）。
- **结果表**：

| 结果（论文，未实测） | 数值/内容 | 说明 |
|---|---|---|
| Table I 基线 val/test mIoU | Ouster .786/.471；Velodyne .508/.286；Aeva .813/.608；Livox .853/.503；Omni .675/.540；Solid .844/.644；**All .831/.670**（O .776/V .386/Omni .581/A .795/L .723/Solid .759） | 单传感器 V test 仅 .086/.215，naive All 向高密传感器偏置 |
| Table II 消融 val/test | Case008 MLA teacher .644/.634（V .499）；Case009 random-init+sensor-aware weight transfer .825/.689；**Case010 ours .831/.717**（O .799/V .486/Omni .643/A .824/L .757/Solid .791）；Case011 attention .815/.636；Case012 average .810/.646 | 多级伪线束 teacher + 权重迁移 + sensor-aware 蒸馏协同 |
| Table III 零样本 | Apollo-Southbay Velodyne VLS-128 test **.779**；Sipailou Campus Avia Livox val **.978**/test **.948**；SemanticKITTI Velodyne HDL-64E val **.432**/test **.569**（4DMOS 原论文 * .719/.652） | 仅 HeLiMOS 训练、无微调；未见 64 线传感器时性能下降/FP/FN |
| 代码/边界 | 30 Python/2,469 行 AST+16 YAML；纯 NumPy synthetic generator 检查通过（Ouster 46080/611、Velodyne 5760/119、Aeva 10240/564、Avia 5760/126）；无 checkpoint/数据；train 5–6×；仅 4DMOS；非 CARLA/B2D/S7/S5 | 无 torch/MinkowskiEngine/GPU/数据本地运行 |

---

## 3. 代码级审计/许可/边界

1. **可用性/许可**：GitHub `MinChoi0129/X-MOS` commit `f07b6d6...`（2026-11-24）root **MIT LICENSE**（Copyright (c) 2022 Benedikt Mersch & Cyrill Stachniss，来自 4DMOS）；README 说明 ICRA 2026、built on 4DMOS、Dockerfile 安装 CUDA12.8.1+torch2.7.1+patched MinkowskiEngine；论文 **arXiv nonexclusive-distrib 1.0 + PDF ©2026 IEEE accepted-version personal-use notice**，ICRA 2026 DOI；无 checkpoint/权重/数据在 repo（configs 引用 `checkpoints/helimos_*.ckpt` 外部路径）；HeLiMOS/Apollo-Southbay/Sipailou/SemanticKITTI/MinkowskiEngine 条款独立；`test_xmos_contract.py` 通过（CPU only）。
2. **CPU 检查**：30 Python/2,469 行（newline+1）AST、16 YAML safe_load、7 shell（scripts 5 + docker patch + tests/equivalence/run.sh）；配置检查 `5_student` sensor_aware/λ/temperature/teacher路径、3 个 MLA阶段 distill_chain/索引、Velodyne teacher、full_range max_range=-1、baseline/ablation 文件；纯 NumPy 合成 HeLiMOS 生成器 ray_box/scan 形状与 moving counts 检查；sensor registry O/V/A/L 检查；无 torch/MinkowskiEngine/kiss_icp/GPU/HeLiMOS/权重/数据。
3. **边界**：4DMOS 点云 MOS 感知，不含规划/控制/6×2/CARLA 环境；S7 fixed-rig 是 1×70m LiDAR+6V 1600×900+5 radar，不是 HeLiMOS Ouster/Velodyne/Aeva/Avia 同车 4 传感器；代码 MIT 但保留 4DMOS 版权，论文 IEEE accepted-version 个人使用条款；训练需 4DMOS+patched MinkowskiEngine CUDA 构建和 4 传感器数据/多阶段 checkpoint；无本地 GPU/权重/数据。

---

## 4. 对 S7/S5 的判断

**S7/S5：异构 LiDAR 感知（MOS/跨传感器迁移）watchlist，不是部署候选/教师。**
- 可借鉴：① 传感器类型作为 privileged info 的多教师蒸馏，激活对应 expert teacher 避免异构点云相互干扰；② 低线束稀疏传感器用 128→64→32→16 多级 pseudo beam-down 课程生成 MP16 再微调；③ Table I/II 显示 naive all-sensor 训练会偏向高密 LiDAR（V test .386 vs ours .486），聚合 mIoU 掩盖稀疏传感器退化；④ 零样本外部数据集的局限（相似传感器 Apollo/Sipailou 好，未见 64 线 SemanticKITTI 差）；⑤ 许可证/4DMOS 版权/无权重审计。
- 不可直接用于 S7/S5：仅 LiDAR MOS 感知非 planner/控制/6×2/CARLA0.9.16；S7 70m LiDAR 与 HeLiMOS 4 传感器设置不同，需重投影/重训；无权重/数据，需 patched MinkowskiEngine CUDA + RTX 4090/训练 5–6×；论文 IEEE accepted-version 个人使用条款；**不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线**。

---

## 5. CPU-only 校验

`experiments/ad_models/test_xmos_contract.py` 已运行通过（CPU-only AST/YAML/纯 NumPy 合成检查；无 torch/MinkowskiEngine/GPU/数据/权重/CARLA）：

```text
OK: X-MOS code-level/metadata/license + pure-NumPy synthetic contract check (CPU only).
  arXiv 2612.10540v1 (2026-12-07, cs.RO/cs.CV, 9 pages/5 figures/3 tables; arXiv nonexclusive-distrib 1.0 + IEEE ICRA 2026 accepted-version © 2026 IEEE personal-use notice; Gyeongsang National University; DOI 10.1109/ICRA57385.2026.11696227)
  repo MinChoi0129/X-MOS commit f07b6d6f7b897b61da6b988134f3b9a4d0ded4eb (2026-11-24); root LICENSE MIT Copyright (c) 2022 Benedikt Mersch & Cyrill Stachniss (4DMOS); tree 59 blobs/0.12MB; snapshot code/ 59 files/0.12MB; no weights/checkpoints/data; no GPU/torch/MinkowskiEngine
  method: 4DMOS/MinkowskiEngine sensor-specific expert teachers Ouster OS2-128 O/Velodyne VLP-16 V/Aeva Aeries II A/Livox Avia L; multi-level pseudo beam-down 128->64->32->16 (M=[64,32,16],K=[128,64,32],p0.5) to MP16; sensor-aware multi-teacher distillation using sensor type as privileged info (lambda .3/.7,temp3), 5-6x training time same params
  results (paper): TableI baselines All .831/.670 (O .776,V .386,Omni .581,A .795,L .723,Solid .759); TableII Case010 ours val .831 test .717 (O .799,V .486,Omni .643,A .824,L .757,Solid .791) vs random-init .689/attention .636/average .646; TableIII zero-shot Apollo-Southbay .779, Sipailou Livox .978/.948, SemanticKITTI HDL-64E .432/.569 (4DMOS original .719/.652)
  CPU checks: 30 Python/2,469 lines AST-pass; 16 YAML parse; stage/student/full-range config checks; pure-NumPy synthetic HeLiMOS generator ray_box and frame0 scan shapes/moving counts (Ouster 46080/611, Velodyne 5760/119, Aeva 10240/564, Avia 5760/126); sensor registry checks; no torch/MinkowskiEngine/GPU/data/checkpoint/CARLA
  caveats paper IEEE personal-use/accepted-version terms; repo MIT preserves 4DMOS copyright; 4DMOS/MinkowskiEngine/HeLiMOS external; perception MOS only, not CARLA0.9.16/B2D/fixed-rig6V/S5/planner; LiDAR cross-sensor MOS watchlist; not S7/S5; 未实测
```

事实文件：`repos/ad_models/xmos/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md,commits.txt,cpu_check_output.txt}` + `code/`（59 text/code 文件）。

---

## 6. 证明了什么 / 没证明什么

### 证明

- arXiv 2612.10540v1、cs.RO/cs.CV、9 页/5 图/3 表、arXiv nonexclusive + IEEE ICRA 2026 accepted-version 个人使用、DOI；
- GitHub commit `f07b6d6...`、root MIT（保留 4DMOS 2022 版权）、snapshot 59 text/code 文件、无权重/数据；
- CPU AST/YAML/纯 NumPy synthetic generator/sensor registry 检查通过；无 torch/MinkowskiEngine/GPU/data；
- 论文 Table I–III 结果、局限与无 CARLA0.9.16/B2D/S7/S5 边界。

### 没证明

- HeLiMOS/Apollo/Sipailou/SemanticKITTI 数据下载、权重/checkpoint（repo 无）、mIoU/零样本复现、4DMOS+MinkowskiEngine GPU 训练/推理、S7 LiDAR 迁移、S5 work-zone；未实测。

---

## 7. 参考

- <https://arxiv.org/abs/2612.10540>
- <https://doi.org/10.1109/ICRA57385.2026.11696227>
- <https://github.com/MinChoi0129/X-MOS>
- `repos/ad_models/xmos/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md,commits.txt,cpu_check_output.txt}`
- `experiments/ad_models/test_xmos_contract.py`
