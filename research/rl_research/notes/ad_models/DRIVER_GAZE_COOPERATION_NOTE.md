# Driver Gaze Cooperation / Toward Implicit Cooperation Through Driver Gaze: An Exploratory Real-Traffic Study of Gaze-Based Driver Assistance（arXiv 2612.27416v1；TUM/BMW AG/Ulm University；真实交通 64 司机 within-subject crossover，13.9 km Munich 路线；GBC gaze-based cooperative L2 ADAS 四功能（gaze-coupled lane change、RbL 减速、acceleration adaptation、obstacle/delineator reaction suppression）vs 量产 BMW Neue Klasse L2；5/5 预期端点按设计方向变化、47/64=73.4% 偏好 GBC、10/14 gaze 指标等价、hard braking 19 vs 20；CC BY-NC-ND 4.0；无公开代码/权重/数据，GitHub 搜索 0，snapshot 4 metadata files only；AD L2 人机协同 watchlist；未实测）

更新：2026-12-19  
来源：arXiv **2612.27416v1**（提交 2026-12-16；eess.SY；无 comments/journal ref；HTML **11 表/3 图**（Tables I–IV + S.I–S.VII；Figs. 1–2 + Fig. S1）；PDF 未下载、页数未本地核验；paper **CC BY-NC-ND 4.0**（非商业/禁衍生）；HTML 脚注 manuscript received/revised/accepted 为 **[TO BE FILLED]**）；5 作者 Lukas Köning、Carlotta Mathiske、Marc Maubach、Bernhard Dehlink、Klaus Bogenberger（Technical University of Munich Chair of Traffic Engineering and Control；BMW AG；Ulm University Department of Human Factors；通讯邮箱 lukas.koening@tum.de 打印；BMW 伦理委员会批准、赫尔辛基宣言）；无项目/代码/数据/权重 URL；2026-12-19 GitHub 精确标题搜索 **total_count 0**；snapshot **4 元数据文件**（`ABSTRACT.md`、`FACTS.json`、`SOURCE.md`、`repo_audit.json`；无 `code/`、`cpu_check_output.txt`、`commits.txt`）；人类被试数据未公开；**未实测**。

结论先行：探索性真实交通研究比较 **GBC（gaze-based cooperative ADAS）** 与 **Baseline（BMW Neue Klasse 量产 Level 2 包）**。Baseline 含全共享纵向/横向控制的 ACC+LKA、打转向灯触发的城市变道辅助（不检查注视）、红绿灯启停辅助；注视仅用于注意力监测。GBC 增加 4 个注视依赖功能（参数/阈值/加速度水平保密；不满足注视条件时同 Baseline，唯 RbL 路口含初始非注视依赖减速；司机可用踏板/方向盘覆盖；无特定 HMI 指示注视反应）：① 注视耦合转向触发的自动变道；② 需让行的右方优先（RbL）路口减速；③ 加速自适应（红绿灯/环岛）；④ 施工 delineator 区抑制反应（Baseline 总会减速）。研究：65 招募、1 因眼动追踪不可靠排除→**64 分析**（44 男/20 女；24–60 岁 M=42.4 SD=9.5；驾龄 24.8 年；年里程 14,336 km；ACC 92.2%/LKA 89.1%/变道辅助 75.0% 经验；全部 BMW 员工，ADAS 开发员工排除）；within-subject crossover（32 Baseline 先/32 GBC 先），熟悉驾驶后在同一条 **13.9 km Munich 公共道路**（~30 min；多/单车道、住宅区、6 个 RbL 路口、3 环岛、27 红绿灯、1 段 delineator；晴/雨；交通略变）各驾一次；安全员随车；车内后视镜 DMS 眼动 67 Hz 重采样至 10 Hz、车辆数据 10 Hz；被试事先不知注视功能与变体，无 HMI 指示；问卷。结果（论文 HTML v1，**未实测**）：**RQ1 全部 5 个端点按设计方向变化**（BH-FDR 后）：变道定向力矩比例 **28.2→73.7%**（d_av +1.58 large，p<.001；logistic GEE OR 7.1 [4.4,11.5]）；环岛 p95 出口加速度 1.564→1.646 m/s²（+0.19 negligible，p=.009）；红绿灯 p95 起步加速度 2.159→2.340 m/s²（+0.42 small，p<.001）；delineator 减速 **11.775→7.508 km/h**（−0.88 large，p<.001）；RbL <20 km/h 无司机制动平均减速度 0.053→0.225 m/s²（+0.79 medium，p<.001）。**RQ2 注视行为**：14 项差异均不显著；**TOST 等价 10/14**（6/7 guiding fixation + 4/7 complementary；未建立：变道 guiding fixation、control-glance rate 及 2 项 complementary）。**RQ3 司机评价**：仅 UEQ-S Original（0.391→0.813，p=.008）与 Novel（0.922→1.359，p=.007）显著；Trust/acceptance/exciting 达 TOST 等价，全部 7 项非劣；pragmatic composite 与 perceived safety 既无差异也未等价；**GBC 偏好 47/64=73.4%**（95% CI [61.5,82.7]，p<.001），在 driver-intention involvement（79.4%，p=.007）、faster reaction（75.0%，p=.017）、more frequent speed adaptation（72.7%，p=.011）显著，naturalness（65.3%）与 earlier distance-change reaction（59.3%）不显著；HMII 5 构造校正后无差异（p≥.470）、均未等价。**RQ4 安全**：hard braking **19 vs 20 事件**（2.184 vs 2.300 events/100 km；rate ratio 1.055，95% CI [0.554,2.010]；Cohen's g +0.022 negligible）；敏感性 rate ratio 0.925–1.672，CI 均含 1；安全代理（Table IV）环岛 PET 6.738→7.025 s（p=.676，TOST .112，NI .011）、停放车辆横向间距 0.983→0.990 m（p=.605）、红绿灯最小 THW 2.939→3.036 s（p=.605）、跟车最小 THW 2.102→2.103 s（p=.605）；两种条件均无安全员介入。**RQ5 觉察**：62/64（96.9%）注意到差异；49/64 识别至少一个功能（RbL 57.8%、加速自适应 37.5%、变道 35.9%、障碍抑制 1.6%）；仅 3/64（4.7%）把变道归因于注视，其余功能 0 归因。结论：注视驱动的隐式协同在真实交通中**可行且被偏好**，但需进一步评估个体功能、意图识别可靠性与可理解性。局限：功能捆绑（含 RbL 非注视依赖初始减速），无激活日志/意图参考，无法分离单功能贡献/误触发/意图识别；64 名 BMW 员工、单条 Munich 路线、多为非临界交通、探索性样本；部分评价指标不确定；人类被试数据未公开；无代码/数据；无 CARLA/规划/控制；**未实测**。**S7/S5 L2 ADAS 人机协同/注视输入/真实交通评测方法 watchlist；非策略/教师；不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线**。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **Toward Implicit Cooperation Through Driver Gaze: An Exploratory Real-Traffic Study of Gaze-Based Driver Assistance** |
| arXiv/状态 | **2612.27416v1**（2026-12-16；eess.SY；无 comments/journal ref；HTML 11 表/3 图；paper CC BY-NC-ND 4.0） |
| 作者/单位 | Lukas Köning、Carlotta Mathiske、Marc Maubach、Bernhard Dehlink、Klaus Bogenberger — TUM Chair of Traffic Engineering and Control / BMW AG / Ulm University Human Factors；通讯邮箱打印；BMW 伦理委员会批准 |
| 项目/代码/许可 | 无项目/代码/数据/权重 URL；GitHub 搜索 0；snapshot 4 metadata files only；paper CC BY-NC-ND 4.0；无 repo/LICENSE |
| 方法/评测 | 真实交通 within-subject crossover；64 司机；13.9 km Munich；GBC 四注视功能 vs BMW Neue Klasse L2 baseline；RQ1–RQ5；**未实测** |

---

## 2. 方法/结果（论文 HTML v1，**未实测**）

- **Design**：GBC 四功能（gaze-coupled lane change、RbL decel、acceleration adaptation、delineator/obstacle reaction suppression）vs 量产 L2 Baseline；参数保密；司机可覆盖；无 HMI 指示。
- **Study**：64 分析司机（65 招募 1 排除；44M/20F；BMW 员工，ADAS 开发排除）；13.9 km 路线（6 RbL/3 环岛/27 红绿灯/1 delineator）；10 Hz vehicle + 67Hz→10Hz DMS；32/32 顺序平衡。
- **Results**：Table I 5/5 端点按预期方向：变道 28.2→73.7%、环岛 1.564→1.646 m/s²、红绿灯 2.159→2.340 m/s²、delineator 11.775→7.508 km/h、RbL 0.053→0.225 m/s²；14 gaze 指标无差异、10/14 等价；73.4% 偏好 GBC；hard braking 19 vs 20（RR 1.055 [0.554,2.010]）；安全代理无劣势、无安全员介入；62/64 注意差异、仅 3/64 归因变道于注视。
- **局限**：功能捆绑（含非注视 RbL 初始减速）、无激活日志、BMW 员工/单路线/探索性样本；部分指标不确定；人类数据未公开；无代码；无 CARLA；**未实测**。

---

## 3. 代码/许可/审计/边界

1. **代码可用性**：无公开 repo/项目页；abs/HTML 无自有代码/数据 URL；GitHub 搜索 total_count 0；snapshot 4 metadata files。
2. **许可**：paper **CC BY-NC-ND 4.0**（非商业/禁衍生）；无 repo/LICENSE；外部 BMW 量产 ADAS/车辆/DMS、问卷与文献各自条款未下载。
3. **CPU-only 审计（2026-12-19）**：abs/HTML 11 表/3 图；无代码可执行；无实车/DMS/被试数据/统计脚本/GPU/CARLA 运行；无 caches；`test_driver_gaze_cooperation_contract.py` 通过。
4. **边界**：仅真实交通 L2 ADAS 人机协同观察研究；无 CARLA0.9.15/0.9.16/B2D/fixed-rig6V/S5/LEAD；不改 S7/S5 路线。

---

## 4. 对 S7/S5 的判断

**S7/S5：L2 ADAS 人机协同/注视作为早期意图输入/真实交通评测方法 watchlist；不是策略/教师。**
- 可借鉴：gaze 在踏板/转向动作前提供早期意图信号；四类注视耦合功能（变道、RbL 让行、加速自适应、施工区反应抑制）；within-subject crossover + TOST 等价/非劣 + 安全代理/hard braking + 觉察/归因的完整人因评测；警示功能捆绑/无激活日志导致单功能因果难分离；评价指标（偏好 vs 信任/接受度）需区分。
- 不可直接用于 S7/S5：真实交通人因研究、非算法策略/规划器/CARLA；需 BMW iX3 量产 ADAS+专用软件+DMS+64 人类司机+伦理审批；无公开代码/数据/权重；CC BY-NC-ND 4.0；无 CARLA/fixed-rig6V/S5/LEAD；**未实测**。
- **does not change AlignDrive→SparseDriveV2→HiP-AD order, SafeDriveVLA fallback, or S5 LEAD/CaRL teacher route.**

---

## 5. 校验

`experiments/ad_models/test_driver_gaze_cooperation_contract.py` 已运行通过（CPU-only；无 GPU/权重/数据/CARLA）：
- snapshot **4 元数据文件**（`ABSTRACT.md`、`FACTS.json`、`SOURCE.md`、`repo_audit.json`）；无 `code/`、`cpu_check_output.txt`、`commits.txt`；无 caches。
- 关键事实、Table I–IV、无代码审计、CC BY-NC-ND 4.0、未实测、路线断言通过。
