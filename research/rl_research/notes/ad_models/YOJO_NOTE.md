# YoJo：低成本道路地图属性（限速/车道/道路类型）视频验证与人工确认修正（typed decision model 置信级联 + OCR 第二读者 + GPS/OSM；公开 MIT 代码/ODbL 地图 + CPU planner 复现；地图属性工具 watchlist）

更新：2026-12-16  
来源：arXiv **2612.13112v1**（2026-12-08；28 页/9 图/16 表；cs.AI 主类/cs.RO；paper **arXiv nonexclusive-distrib 1.0**；无 venue/录用声明）；公开 repo **`docilio/yojo`** commit **`76991fa80a99ae565b0c94197ffa8d792a42ff7f`**（2026-12-07，87 files；code **MIT**，`maps/` **ODbL**）；snapshot 48 files（22 Python AST 解析通过）+ **CPU-only planner 实验复现**；own drives C–F 视频/GPX/track/answers/OCR/hand labels/ledger 不在 git（称另行发布、链接待补）、未下载；Jev API 未调用；无 GPU/CARLA/权重；结果均论文报告（**未实测**，仅 planner 实验本地 CPU 运行）。  
结论先行：YoJo（You Only Jev Once）不是驾驶模型/规划器/CARLA 环境，而是**用单目行车视频 + 手机 GPS 核验/修正 OpenStreetMap 道路属性（主要量化验证限速）**的低成本工具：每帧一次 typed decision model（Jev）调用，回答固定 46 个声明选项问题（31 generic + 15 Yas Island location-specific，5 个 box），返回每个选项概率、无训练、换城市只改问题表；本地 OCR 对限速牌框作第二读者；置信级联 τ=0.9（p≥0.9 接受 typed，否则 OCR 可读则用 OCR，否则 unknown）；有 GPS 时把帧匹配到 20m 内同向 OSM way，将 p≥0.6 的限速牌读数沿路线 carry-forward 到下一个标志，只有 typed>0.9 + OCR 同值 + 车速一致才提议修改/填补，并须**人工逐条确认**后才编辑 OSM。论文报告：C–F 四次自驾（阿布扎比，日夜）54 个手工标注限速牌事件/45 个可读标志，扩展选项后 typed **33/33 在 >0.6 置信正确**（≥0.9 14/14、0.6–0.9 19/19、<0.6 1/12）；OCR 正确 27/45；级联 τ0.9 在 30 个标志给值、29 正确；OSM 对比 32 条有可读标志的已标注 way 仅 9 条一致，确认 **13 处真实地图错误**（C 6/D 2/E 5），人工确认后修正。公开 `planner/corrections.csv`（13 条）与 Yas Island 946 边图，CPU 复现 Table 10：修正影响 **18/946 边**（5,290 m 路，6/13 way），自由流 fallback 时间变化 −25%~+37%（中位 −5%）；最短路径 **4/300 随机 OD（1.3%）**、**10/150 经修正边（6.7%）**改变；但 fallback 中位仅为路由服务静态时长的 0.44，修正后路线的收益有限。边界：单一城市、小样本非盲标注、依赖私有 Jev API、夜间丢失 140km/h 高速标志、own drives/ledger 尚未入库；非 CARLA/fixed-rig 6V/S7 模型、无 S5 work-zone/LEAD 语义；**S7/S5 地图限速/属性置信审计与人确认修正工具 watchlist**（不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线）。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **YoJo: Low-Cost Verification and Correction of Road Map Attributes from Driving Video** |
| arXiv/状态 | **2612.13112v1**（2026-12-08；28 页/9 图/16 表；cs.AI 主类/cs.RO；paper **arXiv nonexclusive-distrib 1.0**；无 venue/录用声明） |
| 作者/单位 | Tiago Caldeira（Institute for Systems and Robotics, Instituto Superior Técnico, University of Lisbon）、Majid Khonji（Khalifa University）、Jorge Dias（Khalifa University）、Pedro U. Lima（Instituto Superior Técnico, University of Lisbon） |
| 代码/数据 | **公开 repo** `docilio/yojo` commit `76991fa80a99ae565b0c94197ffa8d792a42ff7f`（2026-12-07；87 files；code MIT © 2026 docilio；`maps/` ODbL © OpenStreetMap contributors）；snapshot 48 files（src 22 Python、questions 10 JSON、planner script+CSV、maps 5、paper TeX/bib/bbl、README/LICENSE/drives README；跳过二进制 preview/paper JPG）；**videos/GPX/tracks/answers/OCR/hand labels/ledger 不在 git**（README 称另行发布、链接待补），未下载；Jev API 未调用 |
| 依赖 | Jev typed decision model API（pinned `jev-1.14.0`，`TYPESAFE_API_KEY`，无 key 可 `--mock`）；Python numpy/pandas/opencv/matplotlib/networkx/osmnx/requests/pillow/rapidocr-onnxruntime/ultralytics/ffmpeg；phone GPS GPX |

---

## 2. 方法/结果

- **YoJo pipeline**：每帧一次 typed call，固定 46 问题（31 generic：road/lanes 5、speed/signs 12、junctions 4、traffic 6、conditions 4；15 location-specific：12 destinations +3 landmarks；5 box）返回各选项概率与置信；无训练，换城市改问题表；每次调用按 request hash 记 ledger（model/state/questions/image hash、答案、延迟、token）。本地 YOLOv8n 可 gate/count；限速/方向牌 crop 由本地 RapidOCR（8% margin、3× upscale）作独立第二读者；级联 τ=0.9：typed p≥0.9 接受，否则 OCR 可读用 OCR，否则 unknown。**每张 sign crop 仍都 OCR**（防 140 km/h 在 0.91–0.96 被误读为 100）。
- **视频+GPS → OSM**：手机 GPS 1 Hz 与 GoPro 视频按停顿对齐（±1 s）；运动帧匹配 20m 内方向一致的 OSM way；p≥0.6 的标牌读数沿路线 carry-forward 至下一标志（高速出口换 class 结束）；提议修正/填补需 typed>0.9 + OCR 同值 + 车速一致；**人工看帧确认**后才编辑 OSM（survey edit）；主任务量化验证限速，车道/道路类型等为 exploratory；交通/需求/关键事件密度（1 车/路、无验证）为探索结果。
- **数据**：阿布扎比 6 条 drive：A/B 公开 YouTube 视频（无 GPS；A 389帧@5fps 360×640 高速日间；B 1,486帧@1fps 640×360/1080p Yas Island 日间）；C–F 自驾 GoPro HERO12+手机 GPS：C 日间 Yas Island 8.7km 1,252帧@2fps 最高1568px；D 日间 36.8km 2,939帧@2fps 768×432；E 夜间 16.7km 2,090帧@2fps；F 夜间同 D 路线 37.0km 2,856帧@2fps；GPS 覆盖约 99% 帧。七个阿布扎比区 OSM ~1,190km/4,770 ways；maxspeed 标注覆盖 48% 长度、lanes 41%（14,813 有向边 38%/27%）。

| 结果（论文，未实测） | YoJo | 说明/对照 |
|---|---|---|
| 手工标注 C–F 限速牌（Table 6，扩展 10–140 km/h；54 事件/45 可读） | **33/33 >0.6 正确**：≥0.9 14/14、0.6–0.9 19/19、<0.6 1/12 | OCR 读 28/45 正确 27；级联 τ0.9 值 30/29 正确、τ0.6 36/35 正确；6 个无限速牌 crop 无 ≥0.9、2 个到 0.6（距离牌读 100）；首作者非盲标注、小样本 |
| OCR 一致性（Table 5，≥0.9 可读） | B 30/30、C 11/11、D 8/9、E 3/3、F 1/1 | D 单帧 80 读 60@0.91，下帧 80@0.99；扩展选项把可读 crop 一致性 47%→85%，无变差；B 640px 两个 140 误读 100，D 768px 全部 7 个 140 正确（0.49–0.80，转 OCR） |
| OSM 对比（Table 9） | 32 条有可读标志的 tagged way，9 一致，**13 处真实错误**（C 6/D 2/E 5，均人工确认） | C 60-tagged 次街实标 80（5 ways）、C 停车场入口 40→30、D 两处 60/40→80、E 40 街→60；C 另补 6 条未标注 way；D 高速 140 在 23.5/31.2km 一致；F 复验 D 两处；全部人工确认（C 有 2 条已 survey edit） |
| Planner 实验（Table 10，Yas Island） | **18/946** 边受影响（5,290m，6/13 修正 way）；fallback −25%~+37%（中位 −5%） | 最短路径 **4/300 随机（1.3%）**、**10/150 经修正边（6.7%）**变化；changed routes fallback 快1–3%；fallback 中位=服务静态时长0.44；scale1.96 使误差57%→29%；14/18 边修正使 fallback 更远离服务时间；10/14 changed routes 按服务时间更慢；Google Routes API 数据未再分发 |
| 本地 CPU 复现 | **rc0**：946 边、18 受影响（5,290m，6/13）、4/300（1.3%）、10/150（6.7%） | 无 `--baseline`/API，seed3，networkx3.6.1/pandas3.0.3/numpy2.4.6；只复现 Table 10 受影响边/路径变化，不含服务时延对比 |
| 成本/夜间（Appendix C/Table13/16、Table7） | 0.36s/帧46问；Jev API **0.00014 USD/帧**（640px/3,325 tokens）；C/D/E 0.33/0.45/0.32 USD；全研究25,019请求/85.3M tokens=2.82 USD | 本地 Qwen2.5-VL 7B 读 40/45 可读牌（多于 typed 34）但无置信，51 个可读/无限速事件给 49 值（40 正确=82%），median 18s/帧；D vs F 夜：可读限速牌70/km→23/km（1.9→0.6/km），限速事件30→5，7 个140km/h 夜间全部未读；场景答案/置信基本保持；YOLO 夜间灯色20/27 vs 日间 none |

---

## 3. 代码级审计/CPU检查/许可/边界

1. **Repo/snapshot**：git clone `docilio/yojo` commit `76991fa`（2026-12-07T19:41:59+04:00）；原 repo 87 files/20MB（含 .git；6MB preview JPG、2.5MB maps、1.6MB paper/figs、248KB src、92KB questions、12KB planner）；snapshot 存 48 selected files（3.1MB），22 Python 文件 AST 解析通过；`LICENSE` MIT © 2026 docilio；README 明确 code MIT、`maps/` ODbL；无视频/GPX/图片入库（`drives/` 仅 README）；`questions/` 10 JSON 可解析；`maps/graph_naive_map1.csv` 946 行；`planner/corrections.csv` 13 行（C6/D2/E5）；`paper/jev_video_v45.tex` 9 figure/16 table。
2. **CPU planner 运行**：`planner/yojo_planner_exp.py --map 1 --graphml <temp> --graph maps/graph_naive_map1.csv --corrections planner/corrections.csv --out <temp>/out --n-random 300 --n-forced 150 --seed 3`，rc0；输出 946 supernode edges、18 use corrected way（5290m，6/13）、random 4（1.3%）、through-corrected 10（6.7%）；未调用 Jev API、未使用 Google baseline。输出存 `cpu_check_output.txt`；测试 `test_yojo_contract.py` 每次重跑该 planner CPU 检查（约1s）。
3. **许可**：paper arXiv nonexclusive-distrib 1.0；repo code MIT 可复用（保留 LICENSE）；maps ODbL（署名+share-alike，单独条款）；paper LaTeX/问题 JSON/ledger 代码在 repo 内但 own drives 视频/标注/ledger 尚未发布；Jev API/CARLA/OSM/OpenCV/PyTorch 等上游条款独立；未下载数据/权重。
4. **局限**：道路地图属性验证/修正工具，**非驾驶模型/规划器/CARLA**；依赖私有 Jev API（外部服务，价格/行为/可用性可变，pinned jev-1.14.0），无离线权重；own drives/ledger/hand labels 尚未在 git；仅阿布扎比单城市、54事件/45标志小样本非盲标注、0.9 阈值取自同批素材、选项表出错后扩展（20/25/30 原被映射到40@0.99）；车速一致仅合理性非正确性；夜间高速140牌全丢；车道低置信分歧未编辑；planner 修正影响路径少（4/300、10/150）且 fallback 不建模路口/信号；交通/需求单样本无验证。

---

## 4. 对 S7/S5 的判断

**S7/S5：地图限速/属性置信审计 + 人工确认 OSM 修正工具 watchlist，不是部署候选。**
- 可借鉴：① typed 声明选项+概率/置信与独立 OCR 级联（p≥0.9 接受/低置信转 OCR/否则 unknown），并保留高置信的 OCR 复核；② 把感知证据落到 OSM way 与 GPS 车速一致性，只有三条件满足才提议、人工逐条确认后编辑；③ 置信/日志/ledger 可审计，CPU 可复现 planner 下游影响检查；④ 对“选项外值高置信误映射”“夜间文本丢失”的边界记录清楚。
- 不可直接用于 S7：非 6V fixed-rig/CARLA0.9.16 驾驶模型或规划器；无 LiDAR/radar；依赖私有 Jev API；own drives/ledger 未发布；单城市/小样本；无 S5 work-zone/LEAD 语义；**不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线**。

---

## 5. CPU-only 校验

`experiments/ad_models/test_yojo_contract.py` 已运行通过（读 snapshot/论文/代码事实 + 重跑 released planner CPU 检查，无 GPU/CARLA/Jev API/视频/GPS/权重）：

```text
OK: YoJo paper/repo/map-attribute + planner CPU reproduction contract check (CPU only).
  arXiv 2612.13112v1 (2026-12-08, 28 pages/9 figures/16 tables, cs.AI primary/cs.RO; arXiv nonexclusive-distrib 1.0; no venue; Univ Lisbon/Khalifa Univ)
  repo docilio/yojo commit 76991fa (2026-12-07, 87 files; code MIT, maps ODbL); snapshot 48 files/22 Python AST-parsed; Jev API not called
  method 46-question typed decision model (Jev API, no training) + OCR second reader/cascade tau0.9 + GPS/OSM map matching + human-confirmed edits
  results: 33/33 speed-limit sign readings >0.6 correct (extended options 14/14 >=0.9,19/19 0.6-0.9); 9/32 tagged ways agree, 13 real map errors confirmed
  released planner CPU-reproduced (no baseline/API): 946 edges, 18 affected (5290m,6/13 ways), routes 4/300 (1.3%) random + 10/150 (6.7%) through-corrected
  map-attribute tool not CARLA/planner/fixed-rig6V/S5; proprietary Jev API; drives/ledger not in git; single city/small non-blind labels/night loss; watchlist; 未实测
```

事实/代码文件：`repos/ad_models/yojo/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md,commits.txt,repo_tree.txt,cpu_check_output.txt,code/...}`。

---

## 6. 证明了什么 / 没证明什么

### 证明

- arXiv 2612.13112v1、28页/9图/16表、arXiv nonexclusive-distrib 1.0、作者/单位；repo commit 76991fa、87 files、code MIT + maps ODbL、snapshot 48 files/22 Python AST；
- 46 问题 typed 调用 + OCR 级联 + GPS/OSM 匹配 + 人工确认流程；论文结果/Table6/9/10/成本/夜间；
- planner CPU 实验复现 946/18/4/10 数字；own drives/ledger 不在 git、Jev API 依赖、无 CARLA/fixed-rig/S5 边界。

### 没证明

- Jev API 推理/真实性/校准；视频/GPX/answers/OCR/hand labels/ledger 内容；OSM 编辑后的实时效果；S7 fixed-rig 或 S5 work-zone 迁移；未实测。

---

## 7. 参考

- <https://arxiv.org/abs/2612.13112>
- <https://github.com/docilio/yojo>
- `repos/ad_models/yojo/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md,code/...}`
- `experiments/ad_models/test_yojo_contract.py`
