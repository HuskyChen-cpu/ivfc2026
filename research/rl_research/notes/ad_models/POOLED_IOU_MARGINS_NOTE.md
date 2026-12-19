# Certifying Segmentation Performance Gains Under Benchmark Reweighting（arXiv 2612.28719v1；The University of Sydney/ANU；Trong Cuong Tran/Binh Minh Tran；pooled mIoU 在 bounded per-unit reweighting 下的 certified margins：feasible counterexamples + quadratic/paired lower-bound certificates + first-order screen + fixed-share/group-only contrasts；Cityscapes/MUSES/Foggy Driving/BDD100K/PASCAL VOC/COCO；40/135 pairwise rankings 可在 2× 下翻转、固定 group shares 仍 39、仅 group weights 6；631 eligible claims：254 refuted、342 controls、+28 paired（21 pairs）、7 open；HTML 50 编号表/6 图，paper arXiv nonexclusive-distrib 1.0；官方 repo cuongisme04/pooled-iou-margins MIT LICENSE 1,092B commit 0abf1cb480caeab9946919e3c5b6d2d2b445b00d；snapshot root 6 + code/ 171 files/5,580,751B；verify_release 106 checksums + 8/14 tests + recount28 + replay/check 全部 CPU-only 通过；code MIT + original docs/synthetic/results CC BY 4.0；external benchmarks not bundled；S7/S5 segmentation evaluation robustness/certification watchlist；未实测）

更新：2026-12-19  
来源：arXiv **2612.28719v1**（提交 2026-12-17T13:59:42Z；cs.CV；comments **103 pages including supplementary material, 6 figures, 50 tables. Code and verification records: https://github.com/cuongisme04/pooled-iou-margins/releases/tag/v2.0.0**；无 journal ref；HTML **50 编号表/6 编号图**（Tables 1–9 + S1–S41；Figures 1–4 + S1–S2）；PDF 未下载、页数未本地核验；paper **arXiv nonexclusive-distrib 1.0**（HTML 页脚 arXiv.org perpetual non-exclusive license））；2 作者 Trong Cuong Tran^1,*、Binh Minh Tran^1,2（1 School of Computer Science, The University of Sydney, Australia；2 Centre for Computational Biomedical Sciences, John Curtin School of Medical Research, The Australian National University, Australia；* Correspondence `ttra0551@uni.sydney.edu.au`）；官方 repo **`https://github.com/cuongisme04/pooled-iou-margins`**（root **MIT** LICENSE 1,092B Copyright (c) 2026 Trong Cuong Tran and Binh Minh Tran；`v2/NOTICE.md`：MIT 覆盖 original software（Python/C++），original documentation/synthetic examples/reported measurement rights 以 **CC BY 4.0** 提供；第三方 benchmarks/models/providers 不覆盖；main commit **`0abf1cb480caeab9946919e3c5b6d2d2b445b00d`**，2026-12-17T13:39:37Z；created 2026-12-13T18:42:30Z；pushed 2026-12-17T13:39:55Z；API 1,593KB；0 stars/0 forks/0 issues；2 commits；releases v1.0.0/v2.0.0 referenced）；tree **195 entries/171 blobs/5,580,751B**（96 Python；24 JSON；17 MD；16 CSV；5 TeX；2 SHA256SUMS；2 LICENSE；2 CITATION.cff；2 C++/inc；2 .sha256；2 TXT；1 .inc）；**curated snapshot root 6 + `code/` 171 files/5,580,751B**（exclusions none；无 weights/benchmark images/labels；**未实测**）。

结论先行：论文研究固定 benchmark 上 **pooled mean IoU** 模型比较在 **bounded per-unit reweighting**（每张 image/frame/recording 的权重相对等权最多有界放宽，如 2× cap）下何时会翻转、何时能证明所需增益。关键区分三类扰动：**group share** 变化、仅 **group-only weights**（组内所有 unit 共权）、以及 **within-group per-observation variation**；对固定预测给出：① **feasible counterexamples**（搜索可行权重使原领先/要求增益失效）；② **quadratic lower bounds / integer certificates** 及 **paired quadratic lower bound**（对两模型 pooled 差值随权重比范围的下界/复用与 retune 限制）；③ **first-order screen**；④ winner vs complete order、positive interval vs positive margin（阈值 0/0.25/0.5/1/2 points）、fixed group shares 与 group-only 特例；⑤ 评测报告协议（required gain、unit、weight cap、group restriction、verified smallest-lead range、first loss threshold/bracket）。结果（HTML v1/README/repo checks，**未实测** private predictions）：跨 **Cityscapes/MUSES/Foggy Driving**（135 对 pairwise rankings），2× 权重可致 **40/135** 排名翻转；保持原 group proportions 仍允许 **39** 次翻转；仅改变 group weights 只有 **6** 次；primary panel 171 pairs（146 positive intervals）2× 下 50/171 leads 可翻转（含 25/146 positive intervals=17.1%），其余 121 positive 中 120 protected/1 open；恢复 VOC 9 比较后 25/155（16.1%）且 9 个均 protected；**Table 3 retrospective 2×**（P/R/O）：Cityscapes unrestricted 21/23/1、group-only 44/1/0、fixed-shares 21/23/1；MUSES 39/6/0、43/2/0、39/5/1；Foggy 34/11/0、42/3/0、34/11/0；三 panel 合 94/40/1、group 129/6/0、fixed 94/39/2。**631 eligible claims**（705 requests at 0/0.25/0.5/1/2 pts）：search refuted **254**；余 377 中 controls proved **342**、pairing proved **370**；paired bound 额外证明 **28**（21 pairs；7/141 signs=4.96%，21/490 positive margins=4.29%），解决 28/35（80%）open claims、占 631 的 4.4%；**Table 6** 合计 eligible 631/refuted 254/controls 342/additional 28/open 7（VOC 215/56/152/5/2；BDD100K 212/51/154/5/2；COCO 190/141/33/14/2；Decoder fits 14/6/3/4/1；Sign 141/53/79/7/2；Positive margin 490/201/263/21/5）；**Table 7** BDD100K SegFormer B3 over B2 best control 0.71194 / paired 1.42503 / feasible 1.43833（仅 pairing 证明 one-point）；VOC winner 1.00322/1.26415/1.29202（1.2 pts）；COCO winner −0.57511/−0.57511/0.21883/0.27759；Cityscapes loss change 0.14295/0.38631/0.38924（quarter point）；Cityscapes 三 matched fits 只有 paired bound 建立 quarter-point gain；五-seed 预注册测试中 counterexamples alone ruled out replacement。**CPU-only repo 验证（2026-12-19）**：`python3 -IB verify_release.py` PASSED（**106 file checksums match**；passed study/recount28、check26、intervals26、count25、decoder24、six_check --check、city23、city_check、city22 selftest/verify、check_coco、check_example、example/verify **8 tests 0.283s OK**、replay/check **14 tests 1.502s OK**、replay/test_check；checked 135 pairwise results、631 eligible claims、1,348 repeat requests、five-seed comparison；**no private benchmark predictions regenerated**）；`study/recount28.py` PASSED（Foggy Driving 3/1 original 3.08290865 / bootstrap low 1.13136206 / group lower 2.17943204 / fixed-share witness 0.60159991；counts 631/254/342/28/7；BDD100K 4/3 integers；caps 1.25–2.0；all 1348 requests）；`replay/check.py` PASSED（synthetic n=128/K=19/cap=2/doubled=53；error correlation 0.775560；original gap 2.08515292；feasible gap up 1.34427105；R down 1.26838008；I down 1.14333484 [38 positive leading minors]；P down 1.34404328 [38 positive leading minors]；margin 0/0.25/0.5/1 protected、2 loss）。局限：结论针对 fixed predictions on recorded observations；其他 benchmark 决策频率未知；Cityscapes/MUSES/Foggy Driving/BDD100K/VOC/COCO 条款外部（多为非商业研究）且未捆绑 images/labels/checkpoints；optional reconstruction 需授权原始 counts/checkpoints；非 AD/CARLA 策略/planner、无 fixed-rig6V/S5/LEAD；**S7/S5 segmentation evaluation robustness/certification watchlist；非策略/教师；不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线；未实测**。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **Certifying Segmentation Performance Gains Under Benchmark Reweighting** |
| arXiv/状态 | **2612.28719v1**（2026-12-17T13:59:42Z；cs.CV；comments 103 pages+supplement/6 figs/50 tables + code release v2.0.0；无 journal ref；HTML 50 编号表/6 图；paper arXiv nonexclusive-distrib 1.0） |
| 作者/单位 | Trong Cuong Tran^1,*、Binh Minh Tran^1,2；University of Sydney / ANU；* ttra0551@uni.sydney.edu.au |
| 项目/代码/许可 | 官方 repo **cuongisme04/pooled-iou-margins** **MIT** LICENSE 1,092B commit `0abf1cb480caeab9946919e3c5b6d2d2b445b00d`（2 commits/0 stars/0 forks；code MIT + original docs/synthetic/results CC BY 4.0）；snapshot root 6 + code/ 171 files/5,580,751B；无权重/benchmark data |
| 方法/结果 | bounded per-unit reweighting pooled mIoU certification；counterexamples + quadratic/paired lower bounds + first-order screen + fixed-share/group-only contrasts；40/135, 39, 6；631 eligible/254 refuted/342 controls/+28 paired/7 open；verify_release + recount28 + replay/check 通过；**未实测** |

---

## 2. 方法/结果（论文 HTML v1 + repo 验证，未实测）

- **Method**：固定 benchmark n units 的 pooled mIoU；每 unit score p_i 与 bounded weights w_i；区分 group share/group-only/within-group；feasible counterexample refute；quadratic lower bound（含 paired quadratic bound/retune limits）与整数证书；first-order screen；winner/complete order、positive interval/positive margin、fixed shares；报告协议。
- **Results**：40/135 reversals at 2×；fixed group shares 39；group-only 6；primary 171 pairs 50/171 leads reversable（25/146 positive=17.1%）；631 eligible：254 refuted/342 controls/+28 paired（21 pairs）/7 open；pairing 解决 35 open 中 28（80%）；Table 7 BDD100K one-point 0.71194→1.42503（feasible 1.43833）；Cityscapes quarter point 0.38631/0.38924；repo verify_release 106 checksums + 8+14 tests，recount28/replay check 通过。
- **局限**：fixed predictions on recorded observations；other benchmarks unknown；external non-commercial benchmark/model terms；no images/labels/checkpoints bundled；无 CARLA/AD policy；**未实测**。

---

## 3. 代码/许可/审计/边界

1. **代码可用性**：官方 repo **cuongisme04/pooled-iou-margins** verified（MIT LICENSE 1,092B；main commit 0abf1cb480caeab9946919e3c5b6d2d2b445b00d；2 commits；tree 195 entries/171 blobs/5,580,751B；curated snapshot root 6 + code/ **171 files/5,580,751B**；exclusions none；无 weights/images/labels）。
2. **CPU-only 审计（2026-12-19）**：`python3 -IB verify_release.py` PASSED（106 checksums；8 tests 0.283s；14 tests 1.502s；135 pairwise/631 claims/1,348 requests/five-seed）；`study/recount28.py` PASSED；`replay/check.py` PASSED（n=128/K=19/cap=2；I=1.14333484/P=1.34404328）；无 GPU/CUDA/CARLA/权重/数据下载；无 caches；`test_pooled_iou_margins_contract.py` 通过。
3. **许可**：paper arXiv nonexclusive-distrib 1.0；repo **MIT**（code）+ **CC BY 4.0**（original docs/synthetic/results）；external benchmarks/models 各自条款（多为非商业研究）。
4. **边界**：benchmark evaluation/statistical certification；非 AD policy/planner；无 CARLA0.9.15/0.9.16 B2D/fixed-rig6V/S5/LEAD；不改 S7/S5 路线。

---

## 4. 对 S7/S5 的判断

**S7/S5：segmentation benchmark evaluation robustness/certification watchlist；不是策略/教师。**
- 可借鉴：bounded per-unit reweighting 的 counterexample/quadratic lower bound/paired proof/first-order screen；group-share vs group-only vs within-group 分解；winner/order、positive interval/margin 报告；fixed-share retuning 限制；可复现 106-checksum + tests + synthetic replay 验证流程。
- 不可直接用于 S7/S5：仅 pooled mIoU 统计/benchmark 评测（非驾驶模型）；依赖外部非商业 benchmarks/models 与原始 counts/checkpoints；无 CARLA/fixed-rig/S5/LEAD；**未实测**。
- **does not change AlignDrive→SparseDriveV2→HiP-AD order, SafeDriveVLA fallback, or S5 LEAD/CaRL teacher route.**

---

## 5. 校验

`experiments/ad_models/test_pooled_iou_margins_contract.py` 已运行通过（CPU-only；无 GPU/权重/数据/CARLA）：
- snapshot **root 6 + `code/` 171 files/5,580,751B**（`ABSTRACT.md`、`FACTS.json`、`SOURCE.md`、`repo_audit.json`、`commits.txt`、`cpu_check_output.txt`；exclusions none；无权重/benchmark data/缓存）。
- 关键事实、Tables/claims 数字、repo MIT+CC BY 4.0/commit/文件数、verify_release/recount28/replay checks、未实测、路线断言通过。
