# IVFC 训练日志摘要（供分析）

生成时间：2026-12-01 00:39:48　来源：工作站 `Open_Docker/sft_train_r*.log` + `sft_data/*.yaml` （只读抓回到 `/tmp/opencode/trainlogs/`）

口径：`ce` = decision 词元交叉熵（generation 段）；`l1` = 轨迹回归损失；每 20 步打印一次，值为 grad_accum 内的平均。日志无时间戳，故不写训练耗时；日志缺失的指标写 `null`，不推测。

## 1. 总览

| run | 数据(行/case) | epochs / lr | batch×accum | 起点 LoRA | CE 首→末 (min) | L1 末 | val CE | 峰值显存 | 状态 |
|---|---|---|---|---|---|---|---|---|---|
| r1 | 455 / 1 | 1 / 1.0e-4 | 2×4 | base | 17.812→17.875 (16.500) | 0.498 | null | null | 完成 |
| r2 | 32166 / 24 | 1 / 1.0e-4 | 2×4 | base | 12.125→11.125 (9.531) | 0.005 | null | null | 完成 |
| r3 | 32166 / 24 | 1 / 1.0e-4 | 2×4 | base | 20.938→20.938 (19.812) | 0.005 | null | null | 完成 |
| r4 | 32166 / 24 | 1 / 1.0e-4 | 2×4 | base | 9.266→0.001 (0.000) | 0.007 | null | null | 完成 |
| r5 | 43 / 1 | 2 / 3.0e-5 | 1×8 | base | 15.934→12.682 (12.682) | 0.422 | null | 13.48 GiB | 完成 |
| r6_try | 86 / 2 | 3 / 3.0e-5 | 1×8 | sft_out_r5/final | 17.707→14.461 (14.461) | 0.242 | null | 12.58 GiB | 完成 |
| r6_auto | 397 / 8 | 3 / 3.0e-5 | 1×8 | sft_out_r5/final | 18.027→0.314 (0.302) | 0.060 | null | 12.58 GiB | 完成 |
| r6_batch1 | 2839 / 24 | 2 / 3.0e-5 | 1×8 | sft_out_r5/final | null→null (null) | null | null | null | 日志缺失 |
| r7 | 2485 / 24 | 2 / 3.0e-5 | 1×8 | sft_out_r5/final | 13.984→0.192 (0.063) | 0.091 | 0.569 | 12.58 GiB | 完成 |
| r8 | 3748 / 35 | 2 / 3.0e-5 | 1×8 | sft_out_r5/final | 17.885→0.855 (0.583) | 0.372 | null | 12.58 GiB | 运行中 |

> r6_batch1 的工作站日志 `sft_train_r6_batch1.log` 为 0 字节，该轮 CE 无法从日志核实；其 LoRA/BEV adapter 产物存在。本地 `r6_batch1.log` 只有特征进度，没有 loss。

> r8 数据文件名是 `r8_34cases_clean.jsonl`，实际统计到 35 个 case_id（源 case 编号差异），分析时按 35 case / 3748 行理解。

## 2. 每轮 CE/L1 采样曲线

每行格式：`e<epoch>: s<step> ce=<值> l1=<值>`，每 epoch 最多取 12 点（含首尾）。

### r1　数据=autopilot_sft.jsonl（455 行 / 1 case）

- e1: s20 ce=17.812 l1=0.109 | s40 ce=16.625 l1=0.110 | s60 ce=17.812 l1=0.102 | s80 ce=16.500 l1=0.207 | s100 ce=17.875 l1=0.122 | s120 ce=16.562 l1=0.096 | s140 ce=16.688 l1=0.040 | s160 ce=16.688 l1=0.074 | s180 ce=16.688 l1=0.071 | s200 ce=18.000 l1=0.453 | s220 ce=17.875 l1=0.498
- 汇总：步数=11（日志采样点）　最低 CE=16.5000 @ e1 s80　末 CE=17.8750　末 L1=0.4985

### r2　数据=autopilot_diverse_meta.jsonl（32166 行 / 24 case）

- e1: s20 ce=12.125 l1=0.516 | s1480 ce=11.094 l1=0.021 | s2940 ce=12.156 l1=0.039 | s4400 ce=12.219 l1=0.020 | s5860 ce=13.688 l1=0.041 | s7320 ce=18.562 l1=0.057 | s8780 ce=14.844 l1=0.025 | s10240 ce=15.406 l1=0.089 | s11700 ce=12.156 l1=0.015 | s13160 ce=9.656 l1=0.007 | s14620 ce=16.750 l1=0.207 | s16080 ce=11.125 l1=0.005
- 汇总：步数=804（日志采样点）　最低 CE=9.5312 @ e1 s9500　末 CE=11.1250　末 L1=0.0048

### r3　数据=autopilot_diverse_meta.jsonl（32166 行 / 24 case）

- e1: s20 ce=20.938 l1=0.500 | s1480 ce=20.875 l1=0.014 | s2940 ce=21.000 l1=0.037 | s4400 ce=21.000 l1=0.026 | s5860 ce=20.875 l1=0.034 | s7320 ce=20.438 l1=0.017 | s8780 ce=20.500 l1=0.030 | s10240 ce=21.062 l1=0.082 | s11700 ce=21.000 l1=0.018 | s13160 ce=21.125 l1=0.006 | s14620 ce=20.812 l1=0.204 | s16080 ce=20.938 l1=0.005
- 汇总：步数=804（日志采样点）　最低 CE=19.8125 @ e1 s140　末 CE=20.9375　末 L1=0.0055

### r4　数据=autopilot_diverse_meta.jsonl（32166 行 / 24 case）

- e1: s20 ce=9.266 l1=0.569 | s1480 ce=0.007 l1=0.016 | s2940 ce=0.001 l1=0.114 | s4400 ce=0.001 l1=0.018 | s5860 ce=0.002 l1=0.023 | s7320 ce=0.002 l1=0.025 | s8780 ce=0.001 l1=0.022 | s10240 ce=0.002 l1=0.070 | s11700 ce=0.000 l1=0.019 | s13160 ce=0.000 l1=0.005 | s14620 ce=0.003 l1=0.127 | s16080 ce=0.001 l1=0.007
- 汇总：步数=804（日志采样点）　最低 CE=0.0001 @ e1 s12880　末 CE=0.0005　末 L1=0.0066

### r5　数据=r5_sft.jsonl（43 行 / 1 case）

- e1: s20 ce=15.934 l1=0.342 | s40 ce=14.678 l1=0.362
- e2: s60 ce=13.069 l1=0.334 | s80 ce=12.682 l1=0.422
- 汇总：步数=4（日志采样点）　最低 CE=12.6821 @ e2 s80　末 CE=12.6821　末 L1=0.4225

### r6_try　数据=r6_try.jsonl（86 行 / 2 case）

- e1: s20 ce=17.707 l1=0.450 | s40 ce=17.506 l1=0.424 | s60 ce=17.328 l1=0.415 | s80 ce=17.105 l1=0.579
- e2: s100 ce=16.685 l1=0.443 | s120 ce=16.702 l1=0.399 | s140 ce=16.316 l1=0.391 | s160 ce=16.177 l1=0.397
- e3: s180 ce=15.525 l1=0.326 | s200 ce=15.812 l1=0.339 | s220 ce=15.257 l1=0.414 | s240 ce=14.461 l1=0.242
- 汇总：步数=12（日志采样点）　最低 CE=14.4614 @ e3 s240　末 CE=14.4614　末 L1=0.2422

### r6_auto　数据=r6_auto.jsonl（397 行 / 8 case）

- e1: s20 ce=18.027 l1=0.150 | s60 ce=17.264 l1=0.510 | s80 ce=17.102 l1=0.611 | s120 ce=16.686 l1=0.567 | s160 ce=15.893 l1=0.415 | s180 ce=15.723 l1=0.212 | s220 ce=14.832 l1=0.417 | s240 ce=14.945 l1=0.647 | s280 ce=13.686 l1=0.257 | s320 ce=12.955 l1=0.291 | s340 ce=12.612 l1=0.662 | s380 ce=11.660 l1=0.227
- e2: s400 ce=11.058 l1=0.267 | s440 ce=10.201 l1=0.186 | s460 ce=9.733 l1=0.196 | s500 ce=9.187 l1=0.414 | s540 ce=7.406 l1=0.226 | s580 ce=6.134 l1=0.266 | s600 ce=5.913 l1=0.212 | s640 ce=5.849 l1=0.583 | s680 ce=3.930 l1=0.181 | s720 ce=5.945 l1=0.860 | s740 ce=5.662 l1=0.922 | s780 ce=3.985 l1=1.213
- e3: s800 ce=5.219 l1=0.971 | s840 ce=5.180 l1=0.928 | s860 ce=0.837 l1=0.053 | s900 ce=5.339 l1=0.956 | s940 ce=2.236 l1=0.248 | s980 ce=0.438 l1=0.065 | s1000 ce=0.436 l1=0.937 | s1040 ce=0.405 l1=0.160 | s1080 ce=0.342 l1=0.061 | s1120 ce=2.218 l1=0.683 | s1140 ce=0.302 l1=0.826 | s1180 ce=0.314 l1=0.060
- 汇总：步数=59（日志采样点）　最低 CE=0.3022 @ e3 s1140　末 CE=0.3141　末 L1=0.0597

### r6_batch1　数据=r6_batch1.jsonl（2839 行 / 24 case）

- 无训练步日志（文件缺失或为空），曲线不可得。

### r7　数据=r7_clean.jsonl（2485 行 / 24 case）

- e1: s20 ce=13.984 l1=0.726 | s220 ce=12.667 l1=0.646 | s420 ce=10.057 l1=0.636 | s620 ce=6.563 l1=0.449 | s820 ce=3.046 l1=0.305 | s1020 ce=1.105 l1=0.422 | s1220 ce=0.787 l1=0.401 | s1420 ce=0.882 l1=0.468 | s1620 ce=0.766 l1=0.277 | s1820 ce=0.654 l1=0.068 | s2020 ce=0.465 l1=0.243 | s2220 ce=0.480 l1=0.157
- e2: s2240 ce=0.353 l1=0.141 | s2440 ce=0.292 l1=0.140 | s2640 ce=0.245 l1=0.083 | s2840 ce=0.370 l1=0.086 | s3040 ce=0.335 l1=0.188 | s3240 ce=0.189 l1=0.096 | s3460 ce=0.272 l1=0.078 | s3660 ce=0.417 l1=0.152 | s3860 ce=0.248 l1=0.073 | s4060 ce=0.117 l1=0.053 | s4260 ce=0.129 l1=0.037 | s4460 ce=0.192 l1=0.091
- 汇总：步数=223（日志采样点）　最低 CE=0.0628 @ e2 s4320　末 CE=0.1918　末 L1=0.0909
- validation e1: n=254 ce=0.9175 l1=0.2120 loss=1.1296
- validation e2: n=254 ce=0.5690 l1=0.1311 loss=0.7001

### r8　数据=r8_34cases_clean.jsonl（3748 行 / 35 case）

- e1: s20 ce=17.885 l1=0.502 | s140 ce=12.082 l1=0.549 | s260 ce=10.988 l1=0.424 | s380 ce=12.826 l1=0.811 | s500 ce=9.586 l1=0.883 | s620 ce=6.128 l1=0.272 | s760 ce=3.452 l1=0.825 | s880 ce=2.489 l1=0.099 | s1000 ce=1.192 l1=0.057 | s1120 ce=0.673 l1=0.072 | s1240 ce=0.583 l1=0.111 | s1360 ce=0.855 l1=0.372
- 汇总：步数=68（日志采样点）　最低 CE=0.5834 @ e1 s1240　末 CE=0.8550　末 L1=0.3723

## 3. 关键事件（原日志过滤，不改写）

### r1

- `梯度检查点: 已开启（use_reentrant=False）`
- `分组参数量: {'ue': {'total': 4445884512, 'trainable': 0}, 'ae': {'total': 1658618739, 'trainable': 7741440}, 'bev': {'total': 110440996, 'trainable': 110440996}, 'other': {'total': 17576904, 'trainable': 0}}`
- `micro-batch=2 grad_accum=4 effective_batch=8`

### r2

- `梯度检查点: 已开启（use_reentrant=False）`
- `分组参数量: {'ue': {'total': 4445884512, 'trainable': 0}, 'ae': {'total': 1658618739, 'trainable': 7741440}, 'bev': {'total': 110440996, 'trainable': 110440996}, 'other': {'total': 17576904, 'trainable': 0}}`
- `micro-batch=2 grad_accum=4 effective_batch=8`
- `已保存 LoRA adapter: 288 个张量 -> /home/root1/桌面/autocar/Open_Docker/sft_out_diverse_r2/final`

### r3

- `梯度检查点: 已开启（use_reentrant=False）`
- `分组参数量: {'ue': {'total': 4445884512, 'trainable': 0}, 'ae': {'total': 1658618739, 'trainable': 7741440}, 'bev': {'total': 110440996, 'trainable': 110440996}, 'other': {'total': 17576904, 'trainable': 0}}`
- `micro-batch=2 grad_accum=4 effective_batch=8`
- `已保存 LoRA adapter: 288 个张量（BEV adapter 未导出）-> /home/root1/桌面/autocar/Open_Docker/sft_out_diverse_r3/final`

### r4

- `梯度检查点: 已开启（use_reentrant=False）`
- `分组参数量: {'ue': {'total': 4445884512, 'trainable': 0}, 'ae': {'total': 1658618739, 'trainable': 7741440}, 'bev': {'total': 110440996, 'trainable': 110440996}, 'other': {'total': 17576904, 'trainable': 0}}`
- `micro-batch=2 grad_accum=4 effective_batch=8`
- `已保存 LoRA adapter: 288 个张量（BEV adapter 未导出）-> /home/root1/桌面/autocar/Open_Docker/sft_out_diverse_r4/final`

### r5

- `梯度检查点: 已开启（use_reentrant=False）`
- `分组参数量: {'ue': {'total': 4445884512, 'trainable': 0}, 'ae': {'total': 1658618739, 'trainable': 7741440}, 'bev': {'total': 110440996, 'trainable': 110440996}, 'other': {'total': 17576904, 'trainable': 0}}`
- `micro-batch=1 grad_accum=8 effective_batch=8`
- `显存守卫: empty_cache_steps=50, num_workers=2（IVFC_NUM_WORKERS 可覆盖）, mmap_features=True, bev_cache_size=8`
- `已保存 LoRA adapter: 288 个张量（BEV adapter 已导出）-> /home/root1/桌面/autocar/Open_Docker/sft_out_r5/final`

### r6_try

- `已加载上一轮 LoRA: /home/root1/桌面/autocar/Open_Docker/sft_out_r5/final`
- `梯度检查点: 已开启（use_reentrant=False）`
- `分组参数量: {'ue': {'total': 4445884512, 'trainable': 0}, 'ae': {'total': 1658618739, 'trainable': 7741440}, 'bev': {'total': 110440996, 'trainable': 0}, 'other': {'total': 17576904, 'trainable': 0}}`
- `class weights: 6 个 token id 被赋权: {22243: 0.5, 46670: 3.0, 73145: 0.5, 77559: 3.0, 109147: 5.0, 110501: 4.0}`
- `micro-batch=1 grad_accum=8 effective_batch=8 save_steps=2000`
- `显存守卫: empty_cache_steps=50, num_workers=2（IVFC_NUM_WORKERS 可覆盖）, mmap_features=True, bev_cache_size=8`
- `已保存 LoRA adapter: 288 个张量（BEV adapter 已导出）-> /home/root1/桌面/autocar/Open_Docker/sft_out_r6_try/final`

### r6_auto

- `已加载上一轮 LoRA: /home/root1/桌面/autocar/Open_Docker/sft_out_r5/final`
- `梯度检查点: 已开启（use_reentrant=False）`
- `分组参数量: {'ue': {'total': 4445884512, 'trainable': 0}, 'ae': {'total': 1658618739, 'trainable': 7741440}, 'bev': {'total': 110440996, 'trainable': 0}, 'other': {'total': 17576904, 'trainable': 0}}`
- `class weights: 6 个 token id 被赋权: {22243: 0.5, 46670: 3.0, 73145: 0.5, 77559: 3.0, 109147: 5.0, 110501: 4.0}`
- `micro-batch=1 grad_accum=8 effective_batch=8 save_steps=2000`
- `显存守卫: empty_cache_steps=50, num_workers=2（IVFC_NUM_WORKERS 可覆盖）, mmap_features=True, bev_cache_size=8`
- `已保存 LoRA adapter: 288 个张量（BEV adapter 已导出）-> /home/root1/桌面/autocar/Open_Docker/sft_out_r6_auto/final`

### r6_batch1

- 无匹配事件行。

### r7

- `已加载上一轮 LoRA: /home/root1/桌面/autocar/Open_Docker/sft_out_r5/final`
- `梯度检查点: 已开启（use_reentrant=False）`
- `分组参数量: {'ue': {'total': 4445884512, 'trainable': 0}, 'ae': {'total': 1658618739, 'trainable': 7741440}, 'bev': {'total': 110440996, 'trainable': 0}, 'other': {'total': 17576904, 'trainable': 0}}`
- `class weights(by substring): 20 条真实 decision 文本，13 个 token id 被赋权；命中={'straight': 18, 'turn': 12, 'slow': 7, 'stop': 5}`
- `按 case 划分验证集: cases=['S1-0093', 'S1-0126', 'S2-0143'] train_rows=2231 val_rows=254`
- `micro-batch=1 grad_accum=8 effective_batch=8 save_steps=2000`
- `显存守卫: empty_cache_steps=50, num_workers=2（IVFC_NUM_WORKERS 可覆盖）, mmap_features=True, bev_cache_size=8`
- `已保存 LoRA adapter: 288 个张量（BEV adapter 已导出）-> /home/root1/桌面/autocar/Open_Docker/sft_out_r7/final`

### r8

- `已加载上一轮 LoRA: /home/root1/桌面/autocar/Open_Docker/sft_out_r5/final`
- `梯度检查点: 已开启（use_reentrant=False）`
- `分组参数量: {'ue': {'total': 4445884512, 'trainable': 0}, 'ae': {'total': 1658618739, 'trainable': 7741440}, 'bev': {'total': 110440996, 'trainable': 0}, 'other': {'total': 17576904, 'trainable': 0}}`
- `class weights(by substring): 22 条真实 decision 文本，13 个 token id 被赋权；命中={'straight': 20, 'turn': 14, 'slow': 9, 'stop': 6}`
- `按 case 划分验证集: cases=['S1-0011', 'S1-0083', 'S2-0011'] train_rows=3565 val_rows=183`
- `micro-batch=1 grad_accum=8 effective_batch=8 save_steps=2000`
- `显存守卫: empty_cache_steps=50, num_workers=2（IVFC_NUM_WORKERS 可覆盖）, mmap_features=True, bev_cache_size=8`

## 4. r7（24 case） vs r8（34/35 case）对比

| 指标 | r7 | r8 |
|---|---|---|
| 数据行 / case | 2485 / 24 | 3748 / 35 |
| 验证集划分 | 按 case 划分验证集: cases=['S1-0093', 'S1-0126', 'S2-0143'] train_rows=2231 val_rows=254 | 按 case 划分验证集: cases=['S1-0011', 'S1-0083', 'S2-0011'] train_rows=3565 val_rows=183 |
| epochs / lr | 2 / 3.0e-5 | 2 / 3.0e-5 |
| 起点 LoRA | sft_out_r5/final | sft_out_r5/final |
| class weights | straight=0.5,turn=3.0,stop=1.5,slow=1.0 | straight=0.5,turn=3.0,stop=1.5,slow=1.0 |
| 子串赋权 | true | true |
| 决策 token | stop=stop,straight=straight,left=left,right=right,slow=slow | stop=stop,straight=straight,left=left,right=right,slow=slow |
| CE 首→末(min) | 13.9844 → 0.1918（min 0.0628） | 17.8848 → 0.8550（min 0.5834） |
| 末 L1 | 0.0909 | 0.3723 |
| 验证 CE/L1 | 0.5690 / 0.1311 | null |
| 峰值显存 | 12.58 GiB | 12.58 GiB |

**解读要点**：

- r8 数据多 ~50%，同一绝对 step 对应的训练进度更靠前；比较应看“epoch 进度比例”而不是相同 step。
- 两轮的验证 case 不同（r7: S1-0093/S1-0126/S2-0143；r8: S1-0011/S1-0083/S2-0011），验证 CE **不可直接横向比较**，只能看各自 train→val 的 gap 趋势。
- r6 的 `decision_class_ids="直行/刹车/左转"` 映射到中文 token，与实际英文 decision 文本全部落空（权重打空）；r7/r8 改用子串匹配英文 token，日志中可见命中统计，这是 r7 起始 CE 显著低于 r6 的主要原因之一。
- r8 日志为运行中快照，末值会随训练继续变化；本文件的步级全量数据在 `/home/husky/IdeaProjects/ivfc2026/docs/training_steps.csv`，可自行画图。
