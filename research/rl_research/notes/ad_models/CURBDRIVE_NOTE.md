# CurbDrive：Orion-Lite 的轻量安全 plug-in，B2D 78.34→82.49，但 code 未发布

更新：2026-12-14  
来源：arXiv **2612.01597v1**（2026-12-01）abs/HTML。只读/CPU；未跑 CARLA/GPU、未下载代码/权重。  
结论先行：CurbDrive 是 USTB 的**轻量安全适配 plug-in**，冻结 6 层 planning decoder 的 1–4 层，只适配 5–6 层，用 late-stage bounded reliability fusion + gating + 15% relative norm cap。它在 **Orion-Lite** 上把 B2D 220-route **DS 78.34→82.49（+4.15）**、**Strict SR 50.45%→58.18%（+7.73 pp）**，碰撞 104→81（−22.1%），只增加 **+0.995% 参数 / +2.32% latency / +1.28% peak memory**。但：**code/weights 尚未发布**（论文说 publication 后公开），base Orion-Lite 的 license 仍未声明，route set 未 pin old/0.0.4。它是 S7 未来安全层的**参考候选**，不是现在的可部署模型。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | CurbDrive: Curbing Residual Perturbation via Late-Stage Bounded Reliability Fusion for Safe End-to-End Driving |
| arXiv | **2612.01597** |
| 提交 | 2026-12-01 |
| 作者/机构 | Linxuan Fang 等；University of Science and Technology Beijing |
| 会议 | 未标注（arXiv preprint） |
| License | **arXiv.org perpetual non-exclusive license**；code/weights 未声明 |
| 代码/权重 | **未发布**；论文称 publication 后公开 |
| Base | **Orion-Lite**（CVPRW 2026） |
| 输入 | Orion-Lite 6V + agent-level cues/forecasts + execution states |

---

## 2. 方法

- 6 层 planning decoder：**冻结 1–4 层**，只训练/适配 **5–6 层**；
- 在 Layer 1 注入 zero-initialized history/execution states；
- 在 Layer 5–6 注入 agent-level interaction/forecast readouts；
- **reliability gating** + explicit zero-target fallback；
- stop-gradient **15% relative L2-norm cap**；
- 两阶段 schedule：先对齐 adapter（native weights frozen），再联合适配 5–6 层；
- 目标是“bounded plug-in safety guardrail”，避免 early/mid fusion 的 query drift 和 outlier residual。

---

## 3. Bench2Drive 指标（official 220，未 pin old/0.0.4）

| 设置 | DS | Strict SR (%) | 说明 |
|---|---:|---:|---|
| Orion-Lite reported | 80.6 | 55.5 | 论文原报告 |
| Orion-Lite paired local | 78.34 | 50.45 | 官方 checkpoint，fixed seeds |
| **CurbDrive** | **82.49** | **58.18** | 同上 paired eval |

增益：

- DS **+4.15**（paired 95% bootstrap CI `[+1.55, +6.89]`）；
- Strict SR **+7.73 pp**；
- collisions **104→81（−22.1%）**；
- emergency braking **66.67%→78.33%**；
- overhead：**+0.995% params / +2.32% latency / +1.28% peak memory**。

评测设置：CARLA，official **220 routes**，traffic seed **0**，eval seed **90017**；54-route panel 上 11 个 ablation variant。论文只说 official 220，**没有 pin** old 220/0.0.4；不能假设是 0.0.4。

---

## 4. 对 S7/S5 的判断

- **不是独立 S7 模型**：它是 Orion-Lite 的 plug-in；没有 code/weights，不能直接跑；
- **潜在安全层参考**：如果 Orion-Lite 最终进 S7，CurbDrive 的 late-stage bounded fusion / risk-window braking 值得借鉴；
- **依赖 Orion-Lite license**：Orion-Lite 的 GitHub license 仍是 null/404，CurbDrive 也没有代码 license；不能进提交镜像；
- **固定 rig 兼容性未知**：agent-level cues/forecasts/execution states 是否可从 fixed-rig 6V/控制器拿到，未验证；
- **不是 S5 教师**：没有施工场景语义；
- 3090 上 +2.32% latency 的绝对值未测；Orion-Lite 本身 267ms/8GB 是论文数字，仍未本地实测。

---

## 5. 如果 code 发布，先查什么

1. LICENSE：CurbDrive 代码/权重是否可研究/商用/再分发；
2. Orion-Lite checkpoint 兼容性：是否绑定特定 release、是否需要 `strict=True`；
3. 输入契约：agent-level cues/forecasts/execution states 从哪来，fixed-rig 是否能提供；
4. 6V 相机顺序/K/crop 是否与 Orion-Lite 原生一致；
5. 3090 单卡延迟/显存，尤其 +2.32% latency 的绝对值；
6. 0.0.4 val 重跑：不能用论文的 220 数字直接比较。

---

## 6. CPU-only 校验

```text
OK: CurbDrive paper contract (CPU only).
  arXiv 2612.01597; Orion-Lite plug-in; code/weights not released
  B2D official 220 (unpinned): Orion-Lite 78.34/50.45 -> 82.49/58.18 Strict SR
  +4.15 DS / +7.73 pp SR / collisions 104->81 / +2.32% latency
  base Orion-Lite license undeclared; fixed-rig compatibility unverified
  watchlist / future safety plug-in only
```

事实文件：`repos/ad_models/curbdrive/FACTS.json`。  
测试：`experiments/ad_models/test_curbdrive_contract.py`。

---

## 7. 证明了什么 / 没证明什么

### 证明

- arXiv 2612.01597、USTB、Orion-Lite plug-in、code/weights 未发布；
- B2D official 220：Orion-Lite paired 78.34/50.45 → CurbDrive 82.49/58.18；
- +4.15 DS、+7.73 pp Strict SR、collisions 104→81、+2.32% latency；
- route set 未 pin old/0.0.4。

### 没证明

- 本地复现任何数字；
- code/weights 的 license 或发布时间；
- Orion-Lite checkpoint 兼容性；
- fixed-rig 6V/agent cue 可用性；
- 3090 绝对延迟/显存；
- 0.0.4 val 表现。

---

## 8. 参考

- <https://arxiv.org/abs/2612.01597>
- `repos/ad_models/curbdrive/{SOURCE.md,FACTS.json}`
- `experiments/ad_models/test_curbdrive_contract.py`
- `ORION_SIMLINGO_COMPAT.md`、`S7_6V_READINESS.md`
- <https://github.com/tue-mps/Orion-Lite>（base；license 未声明）
