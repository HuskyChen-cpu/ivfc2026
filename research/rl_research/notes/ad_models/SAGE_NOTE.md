# SAGE：临时交通管制下施工区路径预测的视觉-语言+几何混合框架（University of Wisconsin–Madison；RD-YNet 120 几何候选 + SAGE-VLM Qwen3-VL-4B 轨迹意见 + MUTCD 图像空间谓词/有界干预 Z0；ROADWork 2,306 验证片段/187 recordings；ADE 11.79px/FDE 30.49px、硬违规 2.73→1.73%（−37%）、ADE −8.3%/FDE −12.0%；paper CC BY 4.0；project page + static site no root LICENSE，无实现代码/权重/数据；S5 work-zone 路径选择/VLM+几何+MUTCD 检查 watchlist）

更新：2026-12-17  
来源：arXiv **2610.31835v2**（v1 2026-10-22；v2 2026-11-05；cs.CV 主类+cs.RO；comments **26 页/9 图/9 表**；project page；无 journal ref；HTML 全文 **9 编号表/9 图**；PDF 未下载、页数未本地核验；paper **CC BY 4.0**）；作者 Jiaxi Liu、Keshu Wu、Weizhe Tang、Bofeng Cao、Sikai Chen、Xiaopeng Li、Steven T. Parker、Bin Ran（Department of Civil & Environmental Engineering, University of Wisconsin–Madison）；项目页 `https://hhjj233.github.io/SAGE-page/`；GitHub **`hhjj233/SAGE-page`** main 最新 commit **`6210575fab8d4bc48c53f8bbb42144e168eeb288`**（2026-11-04T03:35:01Z；created 2026-10-19；API size 17,116KB；**无根 LICENSE**/API None；tree **80 entries/63 blobs/14,450,154B raw**：23 jpg/20 png/4 mp4/11 json/1 md/1 html/1 txt/1 svg，仅静态项目页，无 ML 代码/权重/数据）；snapshot 4 元数据文件；项目页 `[Code]` 链接为空；论文 Data availability 称 candidate records、stored model outputs、SAGE-VLM adapter、evaluation scripts、checkpoint-identification manifest **“intended for release with the final publication”**（未下载/未验证）；未跑 GPU/模型/闭环/CARLA（**未实测**）。

结论先行：临时交通管制（TTC）将车辆引导穿过施工区，AV 需把可见设备（标志、锥桶渐变段、护栏）解释为连续可通过路径。几何预测器能产生多个可能路径，但选出符合临时管制的路径很困难。**SAGE（Semantic-to-Action Grounded Execution）**采用 read–decide–execute–check 共享候选池框架，把路径构造、路径偏好和控制合规解耦：① **RD-YNet 角色解耦生成器**：free-space 分支采样 60 个终点、TTC-conditioned 分支从全部 6 个 role maps 采样 60 个终点，各解码为 15 点路径，共 **120** 个候选；学习到的几何 ranker 打分；② **SAGE-VLM**：从 OneVL 的 ROADWork checkpoint 的 Qwen3-VL-4B 主网络初始化（去掉辅助 latent decoders），LoRA 微调所有语言模型线性层+vision tower；输入图像+5 个观测 waypoint（0–1000 网格）；用 MUTCD 结构化监督先输出 lane status、hazard side、passage decision、goal 和 15 点轨迹（reading+decision 中位 710ms，complete 3083ms）；③ **trajectory-as-opinion (TAO)**：候选到 SAGE-VLM 轨迹的距离给出 opinion rank，与几何分数融合 `s(j)=0.7·ρ(geometric)+0.3·ρ(distance)`；④ **MUTCD 图像空间谓词**：restricted-space intrusion (RSI>0)、channelization-boundary crossing (CBC>0)、hazard-side endpoint；**有界干预 Z0** 在不满足谓词时，用分数差 `Δs≤0.15`（归一化 rank，约18/120名）且平均位移 `D≤38.4px` 内的最高排名通过候选替换，Z0 无训练参数。评测：**ROADWork 真实美国施工区 2,306 validation episodes/187 recordings**（单目 RGB；2,086 human-filtered 用于 collision/hard-violation/score；137 safety-critical；1,295 described-side episodes 其 human demo 结束在别侧；一名标注员盲审全部 93 条 Z0 改动路径，与同 recording 未改动 episode 配对；95% CI 以 187 recording 做 10,000 次 bootstrap；设备锚定度量用 36 英寸 0.91m 桶标定，996/2,306 episodes 自拟合，其余用中位数；平面针孔假设）；无 CARLA/闭环/3D LiDAR。结果（论文 HTML/项目页，未实测）：**Table 3** **SAGE ADE 11.79px、FDE 30.49px、横向误差 0.108m、lane miss 3.08%、collision 0.77%、hard violations 1.73%、safety score 96.9、hazard-side 0.69%**；SAGE w/o VLM 12.85/34.63/0.109/3.26/0.86/2.73/95.9/1.47；SAGE w/o Z0 11.74/30.34/0.108/3.08/0.77/2.11/96.6/0.85；OneVL 12.74/29.02/0.114/3.26/0.77/2.83/96.5/2.63；LightEMMA† 14.42/47.55/0.104/4.21/1.34/5.08/94.5/2.78；OpenEMMA† 14.45/47.50/0.107/4.35/1.15/5.05/94.6/2.24；generic planner 14.06/35.08/0.133/3.78/1.01/2.40/95.9/1.16；constant velocity 21.51/59.76/0.174/6.68/2.06/6.57/93.1/–；Qwen2.5-VL-7B 25.81/64.90/0.196/6.99/2.01/6.66/91.8/0.54；Senna 18.73/54.24/0.145/5.54/1.88/6.36/93.3/1.24；Impromptu-VLA 17.26/52.24/0.126/4.51/1.44/5.18/94.2/1.85。相对 SAGE w/o VLM：**ADE −8.3%、FDE −12.0%、hard violations −37%（2.73→1.73%）、hazard-side 路径减半（1.47→0.69%）**；vs OneVL ADE 11.79 vs 12.74、FDE 30.49 vs 29.02、hard violations 1.73 vs 2.83；候选池 87% episodes 含距人类示范10px内路径，但 selection regret 占几何 ranker 误差 53%。**Tables 4–6**：TAO 改善全部4种 generator-selector 组合 ΔADE −0.73 到 −1.33 px（CI 不含0）；Table 5 SAGE vs w/o VLM ΔADE all −1.11 [−1.70,−0.51]、laterally departing 470 episodes −3.81 [−6.57,−0.94]、activity area −1.10、transition −1.41、channelized corridor −1.38、minimal control −0.52；Table 6 reading quality passage direction 91.2%、hazard side agrees 92.7%、opposite 5.2%。**Tables 7–8 Z0**：Γ 标记 13.1%→9.1%，RSI 8.2%→5.6%，CBC 2.0%→1.5%；93 条选择被改；177 条被标记选择中 hard violations 16.9%→12.4%、score 81.1→85.2；88 条盲审改动路径：corridor inconsistent 24/88→13/88（improved16/worsened5，paired −12.50pp [−21.11,−4.40]）、visible contact 25/88→13/88（improved16/worsened4，−13.64pp [−21.79,−6.02]）。**Table 9 延迟（RTX 6000 Ada batch1）**：role segmentation 2.8ms；RD-YNet 60候选 258–260ms；SAGE-VLM vision 34ms；reading+decision 710/867ms；goal 927/1077ms；complete 3083/3233ms；同 Qwen3-VL-4B 网络/代码 SAGE-VLM 3.06s vs OneVL trajectory 3.75s；OneVL 发布代码约30.5s（未启 KV cache）。审计/边界/局限：`test_sage_contract.py` 通过；paper/project-page/static-site only；`hhjj233/SAGE-page` 无根 LICENSE、仅静态资产、无 ML 代码/权重/数据；SAGE-VLM adapter/eval scripts/checkpoints 未发布；外部 ROADWork/Qwen3-VL-4B/OneVL/RD-YNet/Senna/Impromptu-VLA/LightEMMA/OpenEMMA 条款独立；无本地 GPU/模型/CARLA。局限：open-loop 2D ROADWork 与人类示范比较（单目 RGB；无闭环）；image-space/MUTCD 谓词只是代理，不构成法规合规或工程评估；设备锚定度量依赖桶标定/平面针孔；一名标注员审 88/93；仅美国 MUTCD；complete 输出约3.08s 非实时；无 S7 fixed-rig6V/CARLA0.9.16/B2D0.0.4/S5 runtime/LEAD。**S7/S5：S5 work-zone 路径选择 / VLM+几何+MUTCD 门控检查 watchlist**（对 S5 临时交通管制/施工区路径选择高度相关，可借鉴 VLM 轨迹作为几何候选意见、rank fusion、MUTCD 图像空间谓词与 bounded intervention；不是 S7 6V 模型或 S5 教师；不改 AlignDrive→SparseDriveV2→HiP-AD 顺序、SafeDriveVLA 单前视 fallback、S5 LEAD/CaRL 教师路线）。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **SAGE: A hybrid vision-language and geometry framework for work-zone pathway prediction under temporary traffic control** |
| arXiv/状态 | **2610.31835v2**（v1 2026-10-22/v2 2026-11-05；cs.CV/cs.RO；comments 26 页/9 图/9 表；project page；no journal ref；HTML 9 编号表/9 图；PDF 未下载；paper CC BY 4.0） |
| 作者/单位 | Jiaxi Liu、Keshu Wu、Weizhe Tang、Bofeng Cao、Sikai Chen、Xiaopeng Li、Steven T. Parker、Bin Ran（University of Wisconsin–Madison, Civil & Environmental Engineering） |
| 代码/许可 | 项目页 `https://hhjj233.github.io/SAGE-page/`；GitHub `hhjj233/SAGE-page` main commit `6210575fab8d4bc48c53f8bbb42144e168eeb288`（2026-11-04T03:35:01Z；API size 17,116KB；无根 LICENSE/API None；tree 80 entries/63 blobs/14,450,154B raw；静态 jpg/png/mp4/json/html/txt/svg，无 ML 代码/权重/数据）；`[Code]` 空；adapter/eval/checkpoints 拟随最终发表发布；snapshot 4 元数据文件 |
| 方法/评测 | RD-YNet free-space60+TTC60=120 候选；SAGE-VLM Qwen3-VL-4B+LoRA MUTCD 监督（lane status/hazard side/passage/goal/trajectory）；TAO rank fusion 0.7几何+0.3轨迹距离；MUTCD RSI/CBC/hazard-side 谓词+bounded Z0（Δs≤0.15，D≤38.4px）；2,306 ROADWork episodes/187 recordings |

---

## 2. 方法/结果（论文 HTML/项目页，未实测）

- **方法/评测**：见上（read-decide-execute-check、RD-YNet、SAGE-VLM、TAO、MUTCD predicates/Z0、ROADWork 2D 协议、延迟）。

| 结果（未实测） | 数值/内容 | 说明 |
|---|---|---|
| Table 3 主结果 | SAGE ADE 11.79px/FDE 30.49/横向 .108m/lane miss 3.08%/collision .77%/hard viol 1.73%/score 96.9/hazard side .69%；w/o VLM 12.85/34.63/2.73/95.9/1.47；w/o Z0 11.74/30.34/2.11/96.6/.85；OneVL 12.74/29.02/2.83/96.5/2.63 | 相对 w/o VLM ADE−8.3%/FDE−12.0%/hard viol−37%/hazard side减半 |
| Tables 4–6 | TAO 改善4组合 ΔADE−0.73到−1.33；all ΔADE−1.11[−1.70,−0.51]；laterally departing −3.81[−6.57,−0.94]；reading direction91.2%/side92.7% | 候选87%含10px内路径、selection regret=53% ranker误差 |
| Tables 7–9 | Z0 flagged13.1→9.1%，RSI8.2→5.6%，CBC2.0→1.5%；93改动，hard viol16.9→12.4%，score81.1→85.2；human review88：corridor inconsistent24→13/88，visible contact25→13/88；reading710ms/complete3083ms；SAGE-VLM3.06s vs OneVL3.75s | 盲审、bounded intervention、RTX6000 Ada |
| 局限/许可 | open-loop 2D ROADWork US MUTCD proxies；单目 RGB；桶标定/平面针孔；一名标注员88/93；无代码/权重/数据/root LICENSE；3.08s非实时；无 CARLA/S7/S5/LEAD | 未实测 |

---

## 3. 代码级审计/许可/边界

1. **可用性/许可**：**paper + static project-page only**；项目页 `https://hhjj233.github.io/SAGE-page/`（`[Code]` 空）；GitHub `hhjj233/SAGE-page` main commit `6210575fab8d4bc48c53f8bbb42144e168eeb288`（2026-11-04T03:35:01Z；created 2026-10-19；API size 17,116KB；**无根 LICENSE**/API None；tree 80 entries/63 blobs/14,450,154B raw：23 jpg/20 png/4 mp4/11 json/1 md/1 html/1 txt/1 svg，静态项目页资产/视频，无 ML 代码/权重/数据）；论文 Data availability：candidate records、stored model outputs、SAGE-VLM adapter、evaluation scripts、checkpoint-identification manifest **intended for release with the final publication**（当前未发布/未下载/未验证）；外部 ROADWork/Qwen3-VL-4B/OneVL/RD-YNet/Senna/Impromptu-VLA/LightEMMA/OpenEMMA 条款独立；snapshot 4 元数据文件；`test_sage_contract.py` 通过；无 GPU/模型/CARLA。
2. **代码级边界**：无实现代码/配置/权重/数据，无法 AST/执行/复现；仅 arXiv HTML+项目页静态元数据与公开表格。
3. **边界**：施工区路径预测（open-loop 2D ROADWork、单目 RGB、MUTCD 图像空间谓词）；非 CARLA0.9.16/B2D0.0.4/fixed-rig6V+LiDAR+5radar/S5 runtime/LEAD 模型/教师。

---

## 4. 对 S7/S5 的判断

**S7/S5：S5 work-zone 路径选择 / VLM+几何+MUTCD 门控检查 watchlist，不是部署候选/教师。**
- 可借鉴：① 把 VLM 轨迹作为对完整几何候选池的“意见”而非直接执行 VLM 路径（rank fusion 0.7几何+0.3轨迹距离），用于 S5 施工区路径选择/候选重排；② MUTCD 结构化监督先输出 lane status/hazard side 再决策，并用图像空间谓词（RSI/CBC/hazard-side）做 bounded intervention Z0（仅接受分数差≤0.15、位移≤38.4px 内候选），hard violations 2.73→1.73%（−37%）、hazard-side 路径减半，Z0 无训练参数，适合作为安全过滤/后处理思路；③ 条件分析显示 laterally departing episodes 改善最大（ΔADE −3.81px），对施工区渐变段/变道场景有针对性；④ 公开项目页提供交互视图/表格和延迟分解（reading 0.71s/complete 3.06s），便于后续复现参照。
- 不可直接用于 S7/S5：paper/static project page only，无实现代码/SAGE-VLM adapter/权重/评估脚本（拟最终发表后发布）；open-loop 2D 单目 ROADWork 美国施工区评价，无闭环、无 3D LiDAR/多相机/雷达、无 CARLA0.9.16/B2D0.0.4；MUTCD 图像空间谓词只是代理，不等同法规合规；依赖 Qwen3-VL-4B/OneVL checkpoint 与 LoRA；complete 输出约3.08s 非实时；无 S5 runtime ConstructionObstacle/InvadingTurn/active_scenarios/LEAD；项目站点无 LICENSE；不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线。

---

## 5. CPU-only 校验

`experiments/ad_models/test_sage_contract.py` 已运行通过（CPU-only 读 snapshot/论文 HTML/项目页/GitHub 静态站点元数据，无实现代码/权重/数据/GPU/模型/闭环）：

```text
OK: SAGE paper/HTML/project-site metadata/license contract check (CPU only).
  arXiv 2610.31835v2 (v1 2026-10-22/v2 2026-11-05; cs.CV/cs.RO; comments 26 pages, 9 figures, 9 tables; project page; no journal ref; HTML 9 numbered tables/9 figures; PDF not downloaded; paper CC BY 4.0; UW–Madison; 8 authors)
  paper-only + static site hhjj233/SAGE-page main commit 6210575fab8d4bc48c53f8bbb42144e168eeb288 (2026-11-04T03:35:01Z; API size 17,116KB; NO root LICENSE/API None; tree 80 entries/63 blobs/14,450,154B raw; jpg/png/mp4/json/html/txt/svg only; no ML code/weights/data); Code link empty; adapter/eval/checkpoints intended for release with final publication; snapshot 4 metadata files; no GPU/model/CARLA run
  method: RD-YNet 60 free-space+60 TTC-conditioned=120 15-point candidates + geometric ranker; SAGE-VLM Qwen3-VL-4B (OneVL ROADWork ckpt) + LoRA MUTCD-structured read/decision/goal/trajectory; TAO rank fusion 0.7 geometric+0.3 distance-to-VLM-path; MUTCD image-space predicates RSI/CBC/hazard-side + bounded Z0 (≤0.15 score gap, ≤38.4px displacement); 2,306 ROADWork validation episodes/187 recordings
  results (paper/project page, 未实测): Table3 SAGE ADE11.79/FDE30.49/lateral.108m/lane miss3.08%/collision.77%/hard viol1.73%/score96.9/hazard side.69%; w/o VLM12.85/34.63/2.73/95.9/1.47; w/o Z0 11.74/30.34/2.11/96.6/.85; OneVL12.74/29.02/2.83/96.5/2.63; generic planner14.06/35.08/2.40/95.9/1.16; relative to w/o VLM ADE-8.3%/FDE-12.0%/hard violations-37%/hazard side halved; Table4 TAO -0.73 to -1.33; Table5 all -1.11[-1.70,-0.51]; reading+decision710ms/complete3083ms; SAGE-VLM3.06s vs OneVL3.75s
  caveats: open-loop 2D ROADWork US MUTCD proxies only, monocular RGB, no closed-loop/CARLA/3D LiDAR; drum calibration metric frame; one annotator 88/93; code/weights not public now; site no LICENSE; no S7/S5/fixed-rig/B2D0.0.4/LEAD; S5 work-zone pathway selection watchlist; not S7/S5 deployable/teacher; 未实测
```

事实文件：`repos/ad_models/sage/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md}`。

---

## 6. 证明了什么 / 没证明什么

### 证明

- arXiv 2610.31835v2、cs.CV/cs.RO、v1 2026-10-22/v2 2026-11-05、comments 26 页/9 图/9 表、project page、no journal ref、HTML 9 编号表/9 图、PDF 未下载、paper CC BY 4.0、UW–Madison 8 作者；
- 项目页 `hhjj233/SAGE-page` commit 6210575...、无根 LICENSE、tree 80/63/14,450,154B、静态站点无 ML 代码/权重/数据、`[Code]` 空、adapter/eval/checkpoints 拟最终发表发布；
- 方法/Table 1–9 关键结果/局限；`test_sage_contract.py` 通过；未实测。

### 没证明

- 实现代码/SAGE-VLM adapter/checkpoints/ROADWork 评估脚本、2,306 episodes 路径预测/延迟/干预复现、Table 1–9 数值复现、闭环/CARLA/S7/S5/LEAD 迁移。**未实测**。
