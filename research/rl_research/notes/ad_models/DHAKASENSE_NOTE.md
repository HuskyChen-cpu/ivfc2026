# DhakaSense / A Multimodal Driving Dataset and Benchmark for Dense, Heterogeneous Traffic in Dhaka（arXiv 2611.35184v1；BRAC University；Mollah Md Saif/Hironmoy Roy Rudra/Zamiul Rashid/Debjoty Bhowmik/MD Rafid Khan/Md Golam Rabiul Alam/Md. Khalilur Rhaman；14 h 35 min/175 scenes real-world Dhaka driving；Livox Mid-360 LiDAR + stereo depth + six RGB cameras + GNSS/INS；8-class taxonomy（CNG auto-rickshaw/cycle rickshaw 单列）；nuScenes table format；density/illumination stratified 3D detection/segmentation/odometry/localization/depth/occupancy benchmark；HTML 6 图/26 编号表（comments 24 表）；paper CC BY-NC-SA 4.0；data CC BY-NC-SA 4.0 + toolkit GPL-3.0 + detector-arm labels CC BY-NC 4.0；anonymous.4open.science artifact，无公开 repo；snapshot root 4 metadata files only；S7/S5 dense heterogeneous traffic dataset/benchmark watchlist；未实测）

更新：2026-12-19  
来源：arXiv **2611.35184v1**（提交 2026-11-25T20:16:38Z；cs.CV 主类+cs.RO；comments **21 pages, 6 figures, 24 tables. Main paper with supplementary material as appendices**；无 journal ref；HTML **6 图/26 编号表**（Tables I–XXVI；comments 报 24 表）；PDF 未下载、页数未本地核验；paper **CC BY-NC-SA 4.0**）；7 作者 Mollah Md Saif、Hironmoy Roy Rudra、Zamiul Rashid、Debjoty Bhowmik、MD Rafid Khan、Md Golam Rabiul Alam、Md. Khalilur Rhaman（BRAC University, Dhaka；@bracu.ac.bd 邮箱打印；通讯未显式标）；artifact 链接 **`https://anonymous.4open.science/r/so_sleepy-C186`**（capture stack/annotation pipeline/benchmark toolkit；GPL-3.0；未下载/未审计）；**无公开 GitHub/HF repo（标题搜索 total_count 0）**；**snapshot root 4 metadata files only**（无 `code/`）。

结论先行：DhakaSense 面向 **南亚稠密、异构、常无车道线城市交通**：真实多模态 3D 驾驶数据集与 **密度/光照分层基准**（Dhaka, Bangladesh；14 h 35 min、175 scenes、下午至黄昏）。传感器 rig：**Livox Mid-360 5Hz LiDAR**、2× ZED 2i stereo depth、2× C922 Pro RGB（前斜）、RealSense D435i/D415 RGB-D（合计六路 RGB，720p@30fps rolling shutter）、u-blox ZED-F9P GNSS、SBG Ellipse-D（主 INS/PPK）、VectorNav VN-200 backup；8 类 taxonomy（Car、Bus、Truck、**CNG auto-rickshaw**⋆、**Cycle rickshaw**⋆、Bicycle、Motorcycle、Pedestrian）；人脸/车牌模糊。发布口径：raw sensor data 覆盖全部 175 scenes/14h35m/**7.49B LiDAR returns**；labels 覆盖已处理 **5 h** sessions/**813K 3D boxes**/**225M road-labelled points**（813K admitted 47.7%；893K withheld，415K review、461K rejected），采用 **nuScenes table format**（每个 LiDAR frame 均 keyframe，camera sweeps 介于其间）；road layer 含 camera road masks + per-point road labels；每 sequence 附 sensor-benchmark quality record。半自动标注流水线：YOLO11x COCO Arm A + YOLO11x RSUD20K 微调 Arm B + Nemotron 3 Nano Omni blind VLM 检查 + 固定 authority 合并 + SAM 3.1 masks/propagation + LiDAR painting + clustering/box fitting/tracking + quality gate/release writer + 异步 human pass；每 box 带 provenance/gate vector；5 个 released scenes 标注 **38.6 GPU-hours**（propagation 25.7h/67%、SAM 3.1 4.3h/11%、clustering/fit 3.4h/9%、tracking 4.1h/11%）。基准按 30m 内 road-user density（Low/Medium/High/Extreme）与 front-camera brightness（Day/Dusk/Night）分层；`dbench` 包装官方 nuScenes/KITTI metric kernels（detection 与 nuScenes devkit 对齐到 1e-6），每结果记录 benchmark definition SHA-256；任务：3D detection、point segmentation、odometry、localization、stereo depth、occupancy。结果（HTML v1，**未实测**）：四基准场景 F–I 共 29,379 instances/109,813 boxes（Pedestrian 49.5%/50,759 boxes、Car 25.0%、Motorcycle 8.9%、CNG auto-rickshaw 4.2%、Cycle rickshaw 3.8%、Bicycle 3.6%、Truck 2.9%、Bus 2.0%）；**Detection+segmentation Table XVIII**：CenterPoint mAP 37.5/33.1/38.2/46.1、NDS 35.9/33.5/35.9/41.5、mIoU 20.1/14.2/17.9/18.7；BEVFusion mAP 29.5/28.6/31.0/36.1、NDS 28.7/27.4/28.4/33.4、mIoU 10.7/8.4/9.9/9.4；PointPillars NDS 23.4/23.6/...；**earlier fused-cloud scenes Table XIV** held-in A：PointPillars mAP 13.7/NDS 21.0、CenterPoint 10.8/18.5、BEVFusion L+C 21.7/25.3（train1）、17.1/25.0（train5）；held-out B/C BEVFusion mAP 5.4/8.8、NDS 16.3/17.4（PointPillars 0.2/1.5 mAP；CenterPoint 0.1/2.1）；**density strata Table XXI NDS Low/Medium/High/Extreme**：CenterPoint 30.2†/36.2/35.6/36.5（Δρ raw 6.3/matched 4.1）、BEVFusion 23.4†/29.2/29.3/29.8（6.4/6.3）、PointPillars 21.9†/25.8/26.1/26.0（4.1/1.8）、TransFusion-L 19.7†/23.4/24.5/26.0（6.3/5.6）；**illumination NDS Day/Dusk/Night**：CenterPoint 35.2/35.3/37.2†、BEVFusion 30.0/28.8/27.8†、PointPillars 23.5/26.1/25.0†、TransFusion-L 25.2/24.1/23.7†；**range 0–20m/20–40m NDS**：CenterPoint 36.8/27.5、BEVFusion 30.1/23.7、PointPillars 26.3/23.1、TransFusion-L 25.2/20.3；**Odometry Table XXIII** KISS-ICP LiDAR ATE F/G/H/I 4.93/6.00/2.93/5.71 m，+PPK fusion 1.41/1.50/1.93/2.62 m；另有 GLIM L+I、stereo depth/localization/occupancy 表 XXIV–XXVI。**许可/发布 caveat**：paper **CC BY-NC-SA 4.0**；data **CC BY-NC-SA 4.0**；capture stack/annotation pipeline/benchmark toolkit **GPL-3.0**（anonymous.4open.science 链接，未审计）；fine-tuned detector arm 派生 labels inherit **CC BY-NC 4.0** 并 per-box 标记；**Roadmap 明确未完成**：human pass 未完成（CVAT tasks 已发但无 annotator 完成，所有 released box 均 pipeline output；65 个 double-annotation keyframes 未导入）；first session 11 scenes 仅 5 个 release、second session 4 个 annotated/benchmarked（其余导出未标注）；**无 route-disjoint split**、临时 split、无 leaderboard（与 Appendix G 称 splits route-disjoint 冲突）；density/illumination strata route confound；camera-only detectors/road segmenter/learned depth/localization/occupancy baselines 未跑；tracking 暂不发布（identity 中位持续 3 keyframes）；跨 release label bias；second-session stereo cloud 世界系/identity sensor/ego pose、point count 混 LiDAR+stereo；相机 latency 未测/intrinsics/extrinsics nominal；首日 base station 失 L1 为 code differential、lever arm 未测。**S7/S5 dense heterogeneous traffic dataset/density-stratified benchmark watchlist；非策略/教师；不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线；未实测**。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **DhakaSense: A Multimodal Driving Dataset and Benchmark for Dense, Heterogeneous Traffic in Dhaka** |
| arXiv/状态 | **2611.35184v1**（2026-11-25T20:16:38Z；cs.CV 主类+cs.RO；comments 21 pages/6 figures/24 tables；无 journal ref；HTML 6 图/26 编号表；paper CC BY-NC-SA 4.0） |
| 作者/单位 | Mollah Md Saif、Hironmoy Roy Rudra、Zamiul Rashid、Debjoty Bhowmik、MD Rafid Khan、Md Golam Rabiul Alam、Md. Khalilur Rhaman；BRAC University, Dhaka；@bracu.ac.bd 邮箱 |
| 项目/代码/许可 | 无独立项目页；artifact `https://anonymous.4open.science/r/so_sleepy-C186`（未审计）；无公开 GitHub/HF repo；data/paper CC BY-NC-SA 4.0、toolkit GPL-3.0、detector-arm labels CC BY-NC 4.0；snapshot root 4 metadata files only |
| 方法/评测 | 14h35m/175 scenes/7.49B LiDAR returns；813K boxes/225M road-labelled points（5h 已处理）；8-class taxonomy；nuScenes format；density/illumination stratified 3D detection/segmentation/odometry/localization/depth/occupancy；**未实测** |

---

## 2. 方法/结果（论文 HTML v1，未实测）

- **Data/benchmark**：Dhaka 城市稠密异构交通；六路 RGB+LiDAR+stereo depth+GNSS/INS；8 类 taxonomy；nuScenes table format；每 keyframe 按 30m 内 density 与 brightness 分层；dbench + Robustness Score + matched-class degradation；标注 pipeline 双 detector arm + VLM check + SAM 3.1 + LiDAR painting + tracking/gate/human pass；5 scenes 38.6 GPU-hours（propagation 25.7h/67%）。
- **Results**：四基准场景 F–I CenterPoint mAP 37.5/33.1/38.2/46.1、NDS 35.9/33.5/35.9/41.5；BEVFusion mAP 29.5/28.6/31.0/36.1、NDS 28.7/27.4/28.4/33.4；PointPillars NDS 23.4/23.6/...；density strata CenterPoint 30.2†→36.5、BEVFusion 23.4†→29.8、PointPillars 21.9†→26.0、TransFusion-L 19.7†→26.0；illumination CenterPoint Night 37.2† vs BEVFusion Night 27.8†；KISS-ICP ATE 2.93–6.00 m、+PPK 1.41–2.62 m。
- **局限**：Roadmap 未完成 human pass、仅部分 scenes release、no route-disjoint split（与 Appendix G 冲突）、baselines pending、追踪暂缓、label bias/calibration/positioning caveats；**未实测**。

---

## 3. 代码/许可/审计/边界

1. **代码可用性**：**无公开 repo/code/data/weights**；仅论文 artifact 链接 `https://anonymous.4open.science/r/so_sleepy-C186`（未审计/未下载）；GitHub 搜索 total_count 0；paper-only snapshot root **4 metadata files only**（`ABSTRACT.md`、`FACTS.json`、`SOURCE.md`、`repo_audit.json`；无 `code/`、`commits.txt`、`cpu_check_output.txt`）。
2. **CPU-only 审计（2026-12-19）**：HTML 元数据/6 图/26 编号表解析；无代码可执行；无数据/权重下载；无 GPU/CUDA/CARLA；无 caches；`test_dhakasense_contract.py` 通过。
3. **许可**：paper/data **CC BY-NC-SA 4.0**；capture stack/annotation pipeline/benchmark toolkit **GPL-3.0**；fine-tuned detector-arm labels **CC BY-NC 4.0** per box；nuScenes/RSUD20K/OpenPCDet/SAM 3.1/YOLO11x/Nemotron 上游条款独立；非商业/ShareAlike 限制。
4. **边界**：真实交通数据集/分层基准；非 AD/CARLA 策略/planner；无 CARLA0.9.15/0.9.16 B2D/fixed-rig6V/S5/LEAD；不改 S7/S5 路线。

---

## 4. 对 S7/S5 的判断

**S7/S5：dense heterogeneous traffic dataset / density-stratified AD benchmark watchlist；不是策略/教师。**
- 可借鉴：8 类含 CNG auto-rickshaw/cycle rickshaw 的 taxonomy；nuScenes-format 多模态 rig（LiDAR+stereo+6 RGB+GNSS/INS）；密度（30m 内 road-user density）与光照分层 + matched-class degradation + Robustness Score；nuScenes/KITTI metric kernel 封装 `dbench`；低资源环境下 semiautomatic annotation pipeline 成本记录。
- 不可直接用于 S7/S5：真实 Dhaka 数据非 CARLA/fixed-rig 6V+5 radar；无公开 repo（anonymous artifact 未审计）；data/paper CC BY-NC-SA 4.0 + toolkit GPL-3.0 + labels CC BY-NC 4.0（非商业/ShareAlike/copyleft）；Roadmap 未完成；仅 dense traffic 数据/benchmark 参考；**未实测**。
- **does not change AlignDrive→SparseDriveV2→HiP-AD order, SafeDriveVLA fallback, or S5 LEAD/CaRL teacher route.**

---

## 5. 校验

`experiments/ad_models/test_dhakasense_contract.py` 已运行通过（CPU-only；无 GPU/权重/数据/CARLA）：
- snapshot **root 4 metadata files only**（`ABSTRACT.md`、`FACTS.json`、`SOURCE.md`、`repo_audit.json`；无 `code/`、`commits.txt`、`cpu_check_output.txt`）。
- 关键事实、26 编号表/6 图、dataset/benchmark 数值、CC BY-NC-SA/GPL/CC BY-NC 许可、Roadmap 未完成、无公开 repo、未实测、路线断言通过。
