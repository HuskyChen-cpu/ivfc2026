# InteractVLA：imagined interaction 自提升 VLA，B2D 91.13/76.27，但无 code/weights

更新：2026-12-14  
来源：arXiv **2612.14504v1**（2026-12-09）、项目页 <https://interactvla.github.io/>。只读/CPU；未跑 CARLA/GPU、未下载代码/权重。  
结论先行：InteractVLA 用“imagined interaction”把动作条件未来转成多步 policy-induced experience，再用 GRPO 自提升；B2D official 220 **DS 91.13 ±0.14 / SR 76.27 ±0.67%**，NAVSIM v1 **93.2 PDMS**。但 **code/weights 未发布**，训练 Stage III 用 **32×A100 40GB**；它只是 paper-only 强参考，不是 S7 可部署候选。DS 只比 LinkVLA 91.01 高 0.12，SR 只比 BLUE 76.18 高 0.09，不是决定性领先。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | InteractVLA: Self-Improving Autonomous Driving through Imagined Interaction |
| arXiv | **2612.14504** |
| 提交 | 2026-12-09 |
| 项目页 | <https://interactvla.github.io/> |
| 作者 | Pin Tang 等 |
| 会议 | 未标注（arXiv preprint） |
| License | **arXiv.org perpetual non-exclusive license**；code/weights 未声明 |
| 代码/权重 | **arXiv/项目页均无公开链接** |

---

## 2. 方法

- 训练时 VLA 生成 action tokens，并预测 action-conditioned future transitions；
- **Asymmetric Action-Transition Dual Transformer**：action pathway + lightweight transition pathway 单次 forward；
- compact transition tokens 描述场景变化，不重建完整未来观测；
- interaction-aware feedback + interaction-specific return-to-go + **GRPO**；
- 推理时 **transition pathway、transition decoder、Reward Model 全部丢弃**，只留 vision encoder + VLA + action de-tokenizer。

核心思想：不是只用预测未来做 reasoning/候选筛选，而是把 imagined transitions 当作 **policy optimization 的经验**。

---

## 3. Bench2Drive（official 220，未 pin old/0.0.4）

| 方法 | DS | SR (%) | Effi | Comf |
|---|---:|---:|---:|---:|
| ORION | 77.74 | 54.62 | 151.48 | 17.38 |
| AutoVLA | 78.84 | 57.73 | 146.93 | 39.33 |
| AutoMoT | 89.42 | 74.09 | – | – |
| BLUE | 90.58 | 76.18 | – | – |
| LinkVLA | 91.01 | 74.55 | 255.84 | 34.62 |
| **InteractVLA** | **91.13 ±0.14** | **76.27 ±0.67** | **254.60** | **37.02** |

- 3 次独立 CARLA 随机种子评测；
- DS 比 LinkVLA 高 **0.12**，SR 比 BLUE 高 **0.09**；
- 论文表内第一，但不是数量级领先；且 route set 只写 official 220，未 pin old/0.0.4。

## 4. 其他指标

| Benchmark | 结果 |
|---|---:|
| NAVSIM v1 navtest PDMS | **93.2** |
| NAVSIM v2 navtest EPDMS | 91.7 |
| NAVHARD EPDMS | 41.2 |
| 5 s continued NAVSIM PDMS | **88.3**（Human 90.6；DynVLA 79.9） |

5 秒 continuation 是它的亮点：imagined interaction 让 policy 在自生成状态上继续规划。但这是 NAVSIM replay，不是 CARLA 闭环。

---

## 5. 训练/复现边界

- Stage III controlled comparison 用 **32× NVIDIA A100 40GB**；
- 没有 code/weights，无法在 3090 上复现；
- 即使只做推理，也需要模型权重、预处理、输出 adapter、CARLA agent；
- 论文的 B2D 结果不能直接和 0.0.4 表横比；
- 不是 S5 教师：没有施工场景语义/特权接口。

---

## 6. 对 S7/S5 的判断

- **不是 S7 部署候选**：no code/weights/no CARLA agent；
- **不是 S5 教师**；
- **可借鉴**：imagined interaction/GRPO 的训练范式，可能减少对额外专家数据的依赖；但复现成本 32×A100，不适合单 3090；
- 如果未来放开 code/weights，先查 license、模型规模、6V 输入契约、输出/控制接口，再做 3090 推理 smoke；
- 当前只进 watchlist。

---

## 7. CPU-only 校验

```text
OK: InteractVLA paper contract (CPU only).
  arXiv 2612.14504; imagined interaction + GRPO; no code/weights
  B2D official 220 (unpinned): DS 91.13 +/-0.14, SR 76.27 +/-0.67%
  LinkVLA 91.01/74.55, BLUE 90.58/76.18; not a decisive SR lead
  NAVSIM 93.2 PDMS; 5s 88.3; Stage III 32xA100
  watchlist only; not S7-deployable
```

事实文件：`repos/ad_models/interactvla/FACTS.json`。  
测试：`experiments/ad_models/test_interactvla_contract.py`。

---

## 8. 证明了什么 / 没证明什么

### 证明

- arXiv 2612.14504、项目页、无 code/weights 链接；
- B2D official 220：DS 91.13/SR 76.27/Effi 254.60/Comf 37.02（3 runs）；
- NAVSIM v1 93.2、v2 91.7、NAVHARD 41.2、5s 88.3；
- 训练 Stage III 32×A100。

### 没证明

- 本地复现任何指标；
- code/weights 是否/何时发布；
- 3090 推理可行性/显存/延迟；
- 6V fixed-rig 适配；
- 0.0.4 val 表现；
- license 授权。

---

## 9. 参考

- <https://arxiv.org/abs/2612.14504>
- <https://interactvla.github.io/>
- `repos/ad_models/interactvla/{SOURCE.md,FACTS.json}`
- `experiments/ad_models/test_interactvla_contract.py`
- `BLUE_NOTE.md`、`LINKVLA_NOTE.md`、`OPEN_LOOP_VS_CLOSED_LOOP.md`
