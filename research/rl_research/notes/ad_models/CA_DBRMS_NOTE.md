# CA-DBRMs：碰撞避免驾驶行为参考模型（ATS 2026 breakout chapter；8 个 CA-DBRM 综述 + 法规/标准 + 可预防边界与验证挑战；paper-only 无代码；安全评测/法规 benchmark watchlist）

更新：2026-12-16  
来源：arXiv **2612.14304v1**（2026-12-09；16 页/2 图/2 表；cs.AI 主类/cs.CY/cs.HC/cs.RO；paper **arXiv nonexclusive-distrib 1.0**；ATS 2026 breakout-session chapter/preprint，PDF 元数据 `ATS26 CA-DBRM chapter - FINAL - preprint.docx`；无期刊/会议录用声明）；作者 Johan Engström*（Waymo LLC）、Gustav Markkula（Leeds University）、Amitai Bin-Nun（Waymo LLC）、Adrian Zlocki（fka）、Riccardo Donà（Joint Research Centre for the European Commission）、Sou Kitajima（JARI）、Hiroki Nakamura（JARI）、Lukas Brostek（cogniBIT）；*通讯；**paper-only 无本章代码/数据/权重**（GitHub 标题检索 0；综述讨论外部 CA-DBRM 的开源可用性但未随本章发布）；无本地运行；定性综述无定量实验（**未实测**）。  
结论先行：本文是 2026 Automated Transportation Symposium (ATS 2026) 上 CA-DBRM breakout session 的综述/立场章节（非驾驶模型/规划器/CARLA 环境）。**DBRM** 定义为用于评测 ADS 的驾驶行为基准模型；**CA-DBRM** 专门刻画交通冲突中的碰撞避免行为（如紧急制动/转向）；区分 **initiator** 与 **responder** 角色（本章聚焦 responder）。两类用途：① **碰撞避免行为要求验证**（认证/法规，如 UNECE R157；本章聚焦此类）与 ② **安全影响分析**。综述 **8 个 CA-DBRM**：Wang et al. merging、JAMA CCDM、Fuzzy Safety Driver Model (FSM)、BMW Stochastic Cognitive Model (SCM)、Waymo NIEON、Waymo Reference Driver (ReD)、Nuro fractional collision model (Roy-Singh et al.)、CogniBIT model；几乎全部使用启发式/机理组件，仅 CogniBIT 含神经网络；8 个均为人类参考模型，无非人类参考 CA-DBRM（更广义 DBRM 才有安全包络/RSS/可达集/交通规则/神经网络模型等）。Table 1 验证综述：多数验证避让行为（响应时间/幅度等），较少数验证碰撞频率，**仅 Roy-Singh et al. (Nuro) 验证部分碰撞严重度**；多数模型有公开代码，但**仅 Schumann et al. (Waymo ReD) 与 Wang et al. 共享验证数据**。Table 2 法规/标准：UN R157 ALKS 显式使用 JAMA CCDM+FSM（已生效）；EU 2022/1426 引用 R157（已生效）；**UN GTR No. 26 ADS 将于 2027 生效**，要求 ADS 安全水平至少等价于 competent and careful (C&C) human driver，但未指定具体模型、通过制造商 safety case 论证；JAMA Framework 4.0、China GB 44721-2026（2027 新车型强制）、UK AV Act 2024、US NHTSA（仅研究）、ISO 34502、IEEE 2846、UL 4600/ISO TS 5083、SAE J3330（制定中，统一 DBRM 共享语言）。CA-DBRM 的监管/评测用法是**可预防边界（preventable boundary）**：在场景参数范围内仿真 CA-DBRM（或 Monte Carlo）判断碰撞/伤害是否相对 C&C 基准可预防，并筛选“reasonable foreseeable × preventable”象限（Figure 2）中靠近边界的场景做测试；IEEE p2846 将 reasonably foreseeable 定义为 technically possible 且具有 credible/measurable occurrence rate，目前无共识客观判据；preventability 是相对基准（C&C 人或运动学安全包络）而非绝对物理可避性。开放挑战：① benchmark 定义（理想永不犯错 vs 偶尔失误的真实 C&C；多性能档位）；② 数据可追溯/透明；③ 适用范围；④ 行为完整性（制动/转向/缓解/交互；闭环在线重规划 vs 开环 ballistic；不确定性/他车交互；行为相似 vs 结果等价）；⑤ 可解释性（白盒机理 vs 黑盒数据驱动）；⑥ 验证与监管接受标准。CA-DBRM 仅覆盖碰撞避免，不覆盖冲突避免/预判、异常场景、极端天气、道路规则等；本章无定量实验。**S7/S5 安全评测/法规 benchmark watchlist**（非可部署模型/环境/教师，不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线）。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **Collision Avoidance Driving Behavior Reference Models (CA-DBRMs): An emerging safety tool for ADS researchers, developers and regulators** |
| arXiv/状态 | **2612.14304v1**（2026-12-09；16 页/2 图/2 表；cs.AI 主类/cs.CY/cs.HC/cs.RO；paper **arXiv nonexclusive-distrib 1.0**；ATS 2026 breakout-session chapter/preprint；PDF 元数据 `ATS26 CA-DBRM chapter - FINAL - preprint.docx`；无期刊/会议录用声明） |
| 作者/单位 | Johan Engström*（Waymo LLC）、Gustav Markkula（Leeds University）、Amitai Bin-Nun（Waymo LLC）、Adrian Zlocki（fka）、Riccardo Donà（Joint Research Centre for the European Commission）、Sou Kitajima（JARI）、Hiroki Nakamura（JARI）、Lukas Brostek（cogniBIT） |
| 代码/数据 | **paper-only 无本章代码/数据/权重**（GitHub 标题检索 0）；综述引用外部 CA-DBRM 代码/数据可用性混合，未随本章打包；无本地运行 |
| 依赖 | 无本地软件/数据依赖；引用 naturalistic/simulator 数据、UNECE 法规、IEEE p2846/SAE J3330；无下载 |

---

## 2. 内容/结果（综述/立场章节，未实测）

- **综述范围**：CA-DBRM 定义、initiator/responder 角色、两类用途（行为要求验证 vs 安全影响分析）、8 个模型及公开验证/材料、当前验证方法挑战（缺少共识 ground-truth 人类碰撞避免行为数据；behavior-based vs purpose-based validation；hold-out/等价性检验等）、法规/标准、preventable boundary 操作化、未来开放问题。**无实验/数值 benchmark 结果**；Table 1/2 为定性汇总。
- **结果/汇总表**：

| 项（论文，未实测） | 内容 | 说明 |
|---|---|---|
| Table 1 8 个 CA-DBRM | Wang et al. merging（naturalistic；merging；open code+data）；JAMA CCDM（naturalistic+simulator+literature；rear-end/cut-in/cut-out；open code）；FSM（naturalistic；rear-end/cut-in/cut-out）；BMW SCM（naturalistic；rear-end/cut-in；open code）；Waymo NIEON（naturalistic；various）；Waymo ReD（simulator+naturalistic；rear-end/head-on/intersection merge；public research code+validation data）；Nuro model / Roy-Singh et al.（collision frequency naturalistic；various；部分 collision severity 验证）；CogniBIT（naturalistic avoidance behavior/frequency；various；closed-source） | 多数验证 avoidance behavior；较少数验证 collision frequency；**仅 Nuro 验证部分 collision severity**；多数有 open code；**仅 Waymo ReD 与 Wang et al. 共享 validation data**；仅 CogniBIT 含神经网络，其余 published versions 无；无 reviewed non-human CA-DBRM；多数论文 2024 年后 |
| Table 2 法规/标准 | UN R157 ALKS（L3 高速；显式 JAMA CCDM+FSM 场景分类；in force）；EU 2022/1426（L4 小批量；引用 R157 + 基础运动学 responder+统计参考；in force）；**UN GTR No. 26 ADS**（C&C 为目标安全等级，制造商 safety case 论证，无具体模型；**2027 生效**）；JAMA Framework 4.0（in force/ongoing）；China GB 44721-2026（C&C-equivalent benchmark；2027 新车型强制）；UK AV Act 2024（C&C 法定阈值，具体 DBRM 由 secondary legislation 确定，pending）；US NHTSA（无 type approval/C&C reference；research only）；ISO 34502（引用 R157 CCDM）；IEEE 2846（他车合理假设）；UL 4600/ISO TS 5083（模型作为 safety-case evidence）；SAE J3330（制定中，统一 DBRM 共享语言） | UN GTR No. 26 表述“ADS 在混合交通中至少达到 competent and careful human driver 的等效安全水平”，但未规定如何操作化；监管趋向 C&C，但模型/benchmark 共识仍缺 |
| 可预防边界 | 在给定 logical scenario 的参数范围上仿真 CA-DBRM（或 Monte Carlo 估概率），判断碰撞/冲突/伤害是否相对基准可预防；筛选 reasonably foreseeable × preventable 象限（Figure 2）靠近边界的场景 | IEEE p2846 “reasonably foreseeable” = technically possible + credible/measurable occurrence rate；无共识客观判据；preventability 非绝对物理可避免性；可裁剪过易/不可预防场景以聚焦测试 |
| 开放挑战（6 项） | ① benchmark 定义（ideal vs realistic C&C，罕见失误，多性能档位）；② 数据可追溯/透明；③ 适用范围客观判定；④ 行为完整性（braking/steering/mitigation/interaction；闭环在线重规划 vs 开环 ballistic；不确定性/他车交互；行为相似 vs 结果等价）；⑤ 可解释性（white-box 机理 vs black-box 数据驱动）；⑥ 验证与监管接受标准（human-likeness 如何评分、ground truth 数据获取/整理、标准化验证） | CA-DBRM 仅一个行为子域（碰撞避免），不含 conflict avoidance/预判、异常场景、极端天气、道路规则等；多数模型为白盒启发式/机理，数据驱动黑盒泛化强但可解释性弱 |

- **局限**：综述/breakout 章节，无新模型/代码/数据/定量实验；模型清单可能不完全；验证状态只报告是否做过，不代表 validity 程度；引用外部模型/数据可用性混合且未本地验证；法规生效时间与条款为论文报告。

---

## 3. 代码级审计/许可/边界

1. **可用性**：**paper-only**；GitHub 标题检索 0；snapshot 仅 4 元数据文件；`test_ca_dbrms_contract.py` 静态检查通过；无代码/数据/权重可运行；无 GPU/CARLA。
2. **许可**：paper arXiv nonexclusive-distrib 1.0；无本章代码/数据许可；外部 CA-DBRM/数据/法规文本条款独立且未下载。
3. **边界**：安全评测方法/监管综述（非模型/规划器/CARLA 环境）；无传感器/动作/route 接口；无 S7 fixed-rig6V/S5 work-zone 语义；不是 S5 教师或 S7 部署候选。

---

## 4. 对 S7/S5 的判断

**S7/S5：安全评测/法规 benchmark watchlist，不是部署候选/教师。**
- 可借鉴：① 用 CA-DBRM/可预防边界组织 scenario-based 安全评测与失败边界分析（聚焦 reasonably foreseeable × preventable 象限）；② 区分 behavior-based（行为相似）与 purpose-based（可预防性结果）验证及对应 ground-truth/验证数据透明要求；③ 在 safety case/评测报告中记录模型假设、数据来源、验证覆盖和适用范围；④ 关注 UN GTR No. 26（2027）、UN R157、ISO 34502、IEEE 2846、SAE J3330 等术语与监管趋势。
- 不可直接用于 S7/S5：无模型/代码/数据/CARLA 集成；主要针对碰撞避免，不覆盖施工区/冲突避免/道路规则等；无 S5 work-zone/LEAD、无 S7 fixed-rig6V；**不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线**。

---

## 5. CPU-only 校验

`experiments/ad_models/test_ca_dbrms_contract.py` 已运行通过（读 snapshot/论文/元数据事实，CPU only，无 GPU/CARLA/权重/数据）：

```text
OK: CA-DBRMs paper/metadata/license contract check (CPU only).
  arXiv 2612.14304v1 (2026-12-09, 16 pages/2 figures/2 tables, cs.AI primary/cs.CY/cs.HC/cs.RO; arXiv nonexclusive-distrib 1.0; ATS 2026 breakout-session chapter/preprint; Waymo/Leeds/JRC/JARI/cogniBIT/fka)
  paper-only: no CA-DBRM chapter repo/code/data/weights (GitHub title search 0); no GPU/CARLA/weights/data
  content 8 CA-DBRMs (Wang et al./JAMA CCDM/FSM/BMW SCM/Waymo NIEON/Waymo ReD/Nuro/CogniBIT), validation/materials Table 1, regulations/standards Table 2 (UN R157/EU 2022/1426/UN GTR No.26 2027/China GB 44721-2026/UK AV Act 2024/US NHTSA/ISO 34502/IEEE 2846/SAE J3330)
  conclusions preventable-boundary testing via CA-DBRM simulation; reasonably foreseeable/preventable quadrant; open challenges benchmark definition/data traceability/scope/behavioral completeness/interpretability/validation; qualitative review no experiments
  caveats no code/model/data; no CARLA/S7 fixed-rig6V/S5 work-zone; cited CA-DBRMs mixed open-code; safety-evaluation watchlist; 未实测
```

事实文件：`repos/ad_models/ca_dbrms/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md}`。

---

## 6. 证明了什么 / 没证明什么

### 证明

- arXiv 2612.14304v1、16 页/2 图/2 表、ATS 2026 breakout chapter/preprint、arXiv nonexclusive-distrib 1.0、作者/单位、无期刊/会议录用；
- paper-only 无本章代码/数据/权重（GitHub 检索 0）；
- 8 个 CA-DBRM 综述/验证与材料状态、法规/标准表、可预防边界操作化、6 项开放挑战与无 CARLA/S7/S5 边界。

### 没证明

- 任何外部 CA-DBRM 代码/数据复现、定量验证/排序、CA-DBRM 与 S7/S5 集成、CARLA 实验；未实测。

---

## 7. 参考

- <https://arxiv.org/abs/2612.14304>
- `repos/ad_models/ca_dbrms/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md}`
- `experiments/ad_models/test_ca_dbrms_contract.py`
