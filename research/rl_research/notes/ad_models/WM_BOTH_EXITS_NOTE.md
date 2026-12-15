# Can a Driving World Model Take Both Exits?：捷径证书、交互阈值与观测者误差（驾驶世界模型反事实可识别性审计；paper-only 无代码；评测/审计 watchlist）

更新：2026-12-16  
来源：arXiv **2612.20678v1**（2026-12-13；20 页/7 图/6 表；technical report；cs.CV 主类/cs.LG/cs.RO；paper **arXiv nonexclusive-distrib 1.0**；无 venue/acceptance）；作者 Tianyi Yang、Jiazhe Wang、Jianyun Xu（PDF 封面：Hello Robotaxi）；**paper-only 无公开 repo/代码/权重**（GitHub 标题检索 0；论文提到 companion 与 optional image program 但无代码 URL；私有地图/权重与原始专有视频受限）；无 nuScenes/Vista/openpilot/GPU/CARLA 运行；结果均论文报告（**未实测**）。  
结论先行：本文不是新驾驶模型/环境，而是针对驾驶模型/世界模型/规划器的**三阶段反事实可识别性审计（counterfactual identifiability audit）**：① **通道充分性（channel sufficiency）**——用受限预测器（不读图的固定长度路径规则/单图像坐标规则）与“相同输入、相反目标”的冲突样本对，推导连续公共通过证书（common-passing certificate）；② **决策交互（interaction）**——对四格决策表 `Y_rc = u + P r + Q c + J_rc`（`J = ¼ Σ rc Y_rc`）给出排除加性解释、四决策共同阈值及随机化/重复输入障碍的尖锐阈值定理；③ **观测者可靠性（observer reliability）**——对生成后/生成前的 Vista 视频编辑测试运动读取器（motion reader）响应、temporal-median 修复的误报/漏检权衡及固定支撑崩溃界。核心结果：私有 30 个 held-out 路口、7 相机历史下，一个**完全不读图的 30 m 路径规则在 29.67–82.49 m 全部行驶距离上都解出全部 60 个 paired histories（30/30 站点）**；Table 1 显示 paired-exit 与 factual accuracy 排名相反（Route 30m 60/30/错误 7.81 m vs Model native 0/0/4.52 m；30m 规则在 48/60 条历史上 factual error 更大，平均 +4.15 m，95% CI [+2.63,+5.92]）；公开 70 个 nuScenes 站点（31 Boston/39 Singapore）存在公共区间 **[12.76,14.87] m**，只用**单图像列 + 标定 + 请求路径**的 bus 规则通过 **70/70** 站点 near 四符号；相同检测框+相反目标在全部 70 站点击败任何确定性 box-only 预测器；仅由检测 key 决定的确定性规则最多可答对 1212 个单决策但 **0 个完整站点**。Vista 32 站点面板上 separation edit 在 25/32 起点同时 stop/go（随机控制 2）；840 个生成影片中，生成后加入物体改变 46/280 个 crossing 决策（0 unresolved），编辑初始图像改变 76；temporal median 将二值变化从 46 降至 17/280，却在 20 个站点（vs 17）错误排除对加性和的单调响应，在 70 个冻结相机上消除 44 个假 crossing，但真实 drive 漏检从 3 升到 9（净损失全部在夜间）；夜间站点 08/51 实际行驶 14.20/22.10 m、21 帧全不同，但拟合运动记录与静止重放逐比特相同，确定性读取器至少在一对中必错，最佳确定性读取器最多分对 52/54 对；双盲读者 κ=0.839 在 9/10 矛盾拼接上判断一致，而物理读取器认证 0/10；真实交通 51 个运动交通片段+22 个 clear controls 中，中央拟合从未越过 1 m 线（不给出自然发生率估计）。局限：私有地图/权重受限；公开起点仅一个数据集（nuScenes）；编辑输入可能离开训练分布；目标可能与路径命令冲突、无正式停车规则、绕开障碍可能算失败；失败本身不能确定原因，通过也不建立道路可用性；合成攻击只证明可能性非自然发生率。**S7/S5 反事实评测/世界模型审计 watchlist**（不是驾驶模型/规划器/CARLA 环境，不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线）。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **Can a Driving World Model Take Both Exits? Shortcut Certificates, Interaction Thresholds, and Observer Error** |
| arXiv/状态 | **2612.20678v1**（2026-12-13；20 页/7 图/6 表；technical report；cs.CV 主类/cs.LG/cs.RO；paper **arXiv nonexclusive-distrib 1.0**；无 venue/acceptance） |
| 作者/单位 | Tianyi Yang、Jiazhe Wang、Jianyun Xu（PDF 封面：Hello Robotaxi） |
| 代码/数据 | **paper-only 无公开 repo/代码/权重**（GitHub 标题检索 0；companion/optional image program 无 URL）；私有 WAM v5.2/地图/原始视频受限；nuScenes 图像按 CC BY-NC-SA 4.0/dataset terms（只引用不下载）；Vista/openpilot 外部组件条款独立；无运行 |
| 依赖 | nuScenes 公开起点/图像、openpilot v0.9.7、Vista 生成影片、私有 WAM v5.2/地图；无本地软件/数据下载 |

---

## 2. 方法/结果（论文，未实测）

- **三阶段审计**：① **Stage I 通道充分性**：30 个 held-out 路口、全部 7 相机历史、固定初始噪声、配对 recorded + alternative requests（同一局部坐标系），私有模型 WAM v5.2（4 次联合去噪 action/video；steering 干预在第 7–20 层把 gated action/navigation 对 future-video 特征贡献乘 20）；成功条件：端点到请求折线距离 a≤4 m 且相对另一分支优势 b−a≥1.5 m，2 s horizon。公开：70 个新 nuScenes 地点 + 原 32 起点；bus 规则只用**单图像水平坐标+标定+投影路径**；marker 控件用合成纹理/尺度；② **Stage II 交互**：四格分解 `Y_rc = u + P r + Q c + J_rc`，Theorem 1 给出加性/单调解释排除与四决策阈值尖锐界（含 ℓ=min(|P|,|Q|)、L=max(|P|,|Q|)）；Theorem 2/3 给分布/随机预测器/重复输入最大期望正确决策界；③ **Stage III 观测者可靠性**：Vista 生成后加入物体 vs 生成前编辑初始帧、stop/go 与方向/数值路径控制、不同运动读取器（road reader/sparse tracker/post/ masked）、temporal median 修复、夜间静止重放与真实交通对照。

- **结果表**：

| 结果（论文，未实测） | 数值 | 说明 |
|---|---|---|
| Stage I 私有 camera-blind 30 m 路径规则 | **60/60 paired histories，30/30 站点，29.67–82.49 m** | 连续证书公共区间；development 29.20–55.86 m；survives 2 m corridor 31.67–80.49 m；不读图/不读速度/不读记录未来 |
| Table 1 私有（both histories / sites / mean factual endpoint error m） | Route 30 m **60/30/7.81**；Route current speed 8/3/11.64；Route steered length 28/8/4.84；Model native **0/0/4.52**；Model steered 16/2/3.66 | 排名相反：30 m 规则 paired-exit 全胜但 factual error 在 48/60 条历史上更大，平均惩罚 **+4.15 m**，paired 95% CI **[+2.63,+5.92]**；加 4 m factual endpoint 要求后 route 13 成功 vs steering 10，仍可在单一 hindsight-optimal station 允许 27 成功 |
| Stage I 公开 70 nuScenes 站点 | 公共区间 **[12.76,14.87] m**（w=2 m 仍成立；m=2 m 为 [13.43,14.87] m） | 原 32 站点无公共区间；单图像列 bus 规则通过 **70/70** near 四符号；相同检测框相反目标击败全部确定性 box-only 预测器（70 站点）；24 站点 distant object 场景 column 规则 420/560 单决策但 **0/70** 八格站点；加 apparent-width 阈值恢复 70 站点；marker 控件（Table 2）：column+width 0；fixed bottom row **67**（hindsight 367–401 px）；nominal camera 0；other-city camera 67；padding+fixed row 67；measured camera 70；仅检测 key 的确定性规则最多 1212 单决策但 **0** 完整站点（独立随机 ≤1/16/站点） |
| Stage II 理论 | Theorem 1：`inf‖Y−f(r)−g(c)‖∞ = |J|`；`inf‖Y−h(f(r)+g(c))‖∞ = (|J|−ℓ)+`；`max_t min_rc(Y_rc−t)=J−L` | 在 J>0 且 ℓ<J≤L 区域：排除所有加性得分的公共单调变换，但不存在公共阈值同时满足四决策；Theorem 2/3 给总变差/Wasserstein 下界与重复输入冲突描述；共享随机种子只允许 draw-level 检验，不单独限制结构 |
| Stage III Vista 生成控制 | separation edit 25/32 起点同时 stop/go vs 随机控制 2 | 方向类相对转弯需 5° + 1 m 横向；数值路径 12 相对转弯 vs 随机 1，但 **0** 起点到达两个绝对端点（只有 5/22 运动足够 pair 可在 hindsight 下做到）；road reader 在 original/fixed/projected 真实 drive MAE **1.88/5.44/3.65 m**，sparse tracker 无法解 41 个投影影片 |
| Stage III 观测者误差/编辑 | 生成后加物体改变 **46/280** crossing 决策（0 unresolved）；编辑初始图像改变 76；temporal median **46→17/280** | median 在 **20 vs 17** 站点错误排除对加性和的单调响应；在 70 冻结相机上去掉 44 个假 crossing，但真实 drive 漏检 **3→9**（净损失全在夜间）；夜间 08/51 实际行驶 **14.20/22.10 m**、21 帧全不同，但拟合 displacement/yaw/validity 与重复首帧逐比特相同；确定性读取器至少一对必错，最佳确定性读取器 ≤**52/54** crossing–replay 对；双盲读者 κ=**0.839**，9/10 矛盾拼接判断一致，物理读取器 **0/10**；真实交通 51 运动片段+22 clear controls 中央拟合从未越过 1 m 线（侧区 2 片段 >5.1 m；无自然发生率估计） |

- **局限**：私有地图/权重受限；公开起点仅一个数据集（nuScenes）；编辑输入可能离开训练分布；部分 target 与路径命令冲突、没有正式 stop rule、绕开障碍可能算失败；失败不能单独识别原因；passing 不能建立 roadworthiness；合成攻击只证明可能性不提供自然发生率；通过 companion/optional image program 重建需要额外获取 nuScenes 副本与私有权重/数据。

---

## 3. 代码级审计/许可/边界

1. **可用性**：**paper-only**；GitHub 标题检索 0；论文提到 companion/optional image program 但无 URL/发布证明；snapshot 仅 4 元数据文件；`test_wm_both_exits_contract.py` 静态检查通过；无 nuScenes/Vista/openpilot/GPU/CARLA。
2. **许可**：paper arXiv nonexclusive-distrib 1.0；无代码/数据许可；nuScenes 图像 CC BY-NC-SA 4.0/dataset terms、Vista/openpilot 外部组件条款独立且未下载；私有 WAM/地图/视频受限。
3. **边界**：评测/定理型审计（无策略/动作/传感器接口）；不是 planner/controller/CARLA0.9.16 闭环环境/S7 fixed-rig6V/S5 work-zone；不能直接作为部署模型或教师。

---

## 4. 对 S7/S5 的判断

**S7/S5：反事实评测/世界模型审计 watchlist，不是部署候选/教师。**
- 可借鉴：① 对 WAM/video world model/规划 benchmark 增加 paired-request 测试与“相同输入、冲突目标”shortcut controls；② 用四格交互阈值区分加性/单调解释与真正交互，报告单决策正确数之外的完整站点/面板通过数；③ 检查观测者/运动读取器误差、生成后编辑效应和静止重放歧义；④ 公开可复现的 certificate/bounds 审计思路（不依赖私有影像的 companion，但本地无代码）。
- 不可直接用于 S7/S5：不是驾驶模型/规划器/CARLA 环境；无代码/权重/数据；公开起点仅 nuScenes；私有 WAM v5.2/地图与 raw footage 受限；无 fixed-rig6V/S5 work-zone/LEAD；**不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线**。

---

## 5. CPU-only 校验

`experiments/ad_models/test_wm_both_exits_contract.py` 已运行通过（读 snapshot/论文/元数据事实，CPU only，无 GPU/CARLA/nuScenes/Vista/openpilot/权重/数据）：

```text
OK: Can a Driving World Model Take Both Exits? paper/metadata/license contract check (CPU only).
  arXiv 2612.20678v1 (2026-12-13, 20 pages/7 figures/6 tables, technical report, cs.CV/cs.LG/cs.RO; arXiv nonexclusive-distrib 1.0; no venue; Hello Robotaxi)
  paper-only: no public repo/code/weights (GitHub title search 0; companion/optional image program no URL); private WAM v5.2/maps restricted; no nuScenes/Vista/openpilot/GPU/CARLA
  method three-stage counterfactual identifiability audit: channel sufficiency + four-cell interaction thresholds/theorems + observer reliability/Vista edits
  results private camera-blind 30m route rule 60/60 paired histories across 29.67–82.49m; public 70 nuScenes sites common interval [12.76,14.87]m and one-column bus rule 70/70; Vista edits 46/280→median 17/280, misses 3→9; night identical motion records
  caveats private maps/weights restricted, one-dataset public starts, edited inputs OOD, no formal stop rule, failure not cause-identifying, passing not roadworthiness; evaluation audit watchlist; 未实测
```

事实文件：`repos/ad_models/wm_both_exits/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md}`。

---

## 6. 证明了什么 / 没证明什么

### 证明

- arXiv 2612.20678v1、20 页/7 图/6 表、technical report、arXiv nonexclusive-distrib 1.0、作者/单位、无 venue；
- paper-only 无 repo/代码/权重（GitHub 检索 0；companion 无 URL）；
- 三阶段审计方法、Theorem 1–4 关键界、私有/公开实验数值、Vista/观测者误差结果、局限与无 CARLA/S7/S5 语义边界。

### 没证明

- 代码/权重复现、nuScenes/Vista/openpilot 执行、私有 WAM v5.2 复现、VRAM/延迟、S7/S5 迁移；未实测。

---

## 7. 参考

- <https://arxiv.org/abs/2612.20678>
- `repos/ad_models/wm_both_exits/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md}`
- `experiments/ad_models/test_wm_both_exits_contract.py`
