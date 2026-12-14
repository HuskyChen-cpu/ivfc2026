# Bench2Drive license surface：GitHub CC BY-NC-ND vs HF Apache-2.0 冲突

更新：2026-12-14  
来源：官方 GitHub `Thinklab-SJTU/Bench2Drive` LICENSE（经 jsDelivr 读取）、GitHub API license 字段、HF `rethinklab/Bench2Drive` / `Bench2Drive-V0.0.4` / `Bench2Drive-Speed` 数据集卡。只读/CPU；未下载数据、未跑 CARLA/GPU。  
结论先行：**同一个 Bench2Drive 在两个发布面上给了不同 license**。官方 GitHub 仓库的 `LICENSE` 是 **CC BY-NC-ND 4.0**；HF Base 与 0.0.4 数据集卡却声明 **Apache-2.0**，正文写 “All assets and code are under the Apache 2.0 license unless specified otherwise”。这不是可以自行“取宽松”的冲突；在拿到上游书面澄清前，**继续按 CC BY-NC-ND 处理 Base/0.0.4 数据**，不混入 IVFC 训练、不衍生、不再分发。Bench2Drive-Speed 则明确是 CC BY-NC-ND 4.0。

---

## 1. 证据表

| 表面 | License | 证据 |
|---|---|---|
| GitHub `Thinklab-SJTU/Bench2Drive` LICENSE | **CC BY-NC-ND 4.0** | 文件首行 `Attribution-NonCommercial-NoDerivatives 4.0 International`；sha256 `0bb835f5…4bceda` |
| GitHub API `/repos/.../license` | **NOASSERTION** | API 不能自动识别 CC 文本，**不是**“无 license” |
| HF `rethinklab/Bench2Drive` | **apache-2.0** | cardData `license: apache-2.0`、tag `license:apache-2.0`；README 第 26 行 |
| HF `rethinklab/Bench2Drive-V0.0.4` | **apache-2.0** | README 第 2 行 `license: apache-2.0`、第 26 行同一句 |
| HF `rethinklab/Bench2Drive-Speed` | **cc-by-nc-nd-4.0** | cardData/tag 均为 CC BY-NC-ND 4.0 |

本地快照：

- `repos/ad_models/bench2drive_license/LICENSE_GITHUB.txt`（19,133 B）
- `repos/ad_models/bench2drive_license/HF_BASE_README.md`（2,096 B）
- `repos/ad_models/bench2drive_license/HF_004_README.md`（2,740 B）
- `repos/ad_models/bench2drive_license/FACTS.json`

---

## 2. 为什么不能按 Apache-2.0 放行

- 仓库 LICENSE 是项目方放的**法律文本**；HF 卡是元数据/说明。两者冲突时，保守解释应取更严格的一方。
- HF README 自己有 “unless specified otherwise”；GitHub LICENSE 就是 “otherwise”。
- 数据集卡可能只是模板/上传时选错 license，但这需要上游确认，不能由下游推断。
- 现有项目记录一直按 CC BY-NC-ND 处理（正确方向）；本轮补充的是**冲突证据**，不是把 license 改成 Apache。

---

## 3. 对 S7/S5 的直接影响

- **S7 评测**：用 B2D 闭环评测通常不涉及再分发；但仍按研究/评测用途，遵守 CC BY-NC-ND。
- **S5 教师/训练**：不要把 B2D 数据、由其衍生的标签/模型混入 IVFC 训练或提交镜像。
- **权重**：B2D 数据 license 不自动覆盖第三方模型权重；SparseDriveV2/HiP-AD/AlignDrive 的权重 license 仍各自审计。
- **对外提交**：若需要分发数据/衍生品，必须先拿到 Thinklab-SJTU 的书面澄清；在澄清前按 CC BY-NC-ND。

---

## 4. CPU-only 校验

```text
OK: Bench2Drive license-surface audit (CPU only).
  GitHub LICENSE: CC BY-NC-ND 4.0 (API says NOASSERTION)
  HF Base card:   apache-2.0
  HF 0.0.4 card:  apache-2.0
  HF Speed card:  cc-by-nc-nd-4.0
  conflict=True -> keep Base/0.0.4 restrictive until written clarification
  no redistribution/derivation/mixing into IVFC training
```

测试：`experiments/ad_models/test_b2d_license_surface.py`。

---

## 5. 证明了什么 / 没证明什么

### 证明

- GitHub LICENSE 文本是 CC BY-NC-ND 4.0；API 的 NOASSERTION 只是识别失败；
- HF Base/0.0.4 卡声明 Apache-2.0，且正文有 “unless specified otherwise”；
- Bench2Drive-Speed 是 CC BY-NC-ND 4.0；
- 两个发布面存在真实冲突，不能单方面按 Apache 放行。

### 没证明

- 哪一方在法律上最终有效；
- HF 上传者是否有权把数据改为 Apache-2.0；
- 上游是否会给书面澄清；
- 具体 route/clip 是否有个别例外；
- 任何法律结论。

---

## 6. 参考

- <https://github.com/Thinklab-SJTU/Bench2Drive>
- <https://huggingface.co/datasets/rethinklab/Bench2Drive>
- <https://huggingface.co/datasets/rethinklab/Bench2Drive-V0.0.4>
- <https://huggingface.co/datasets/rethinklab/Bench2Drive-Speed>
- `repos/ad_models/bench2drive_license/`
- `experiments/ad_models/test_b2d_license_surface.py`
- `SPARSEDRIVEV2_LICENSE_AUDIT.md`、`B2D_ASSET_BUDGET.md`
