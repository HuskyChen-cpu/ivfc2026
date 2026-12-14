# SparseDriveV2 license surface：B2D 代码 MIT、main Apache、权重无声明

更新：2026-12-14  
来源：`swc-17/SparseDriveV2` 的 `bench2drive`/`main` 分支 LICENSE/README、HF `wenchaosun/SparseDriveV2` model card/API、upstream `swc-17/SparseDrive` LICENSE。只读/CPU 审计；未下载权重、未跑 CARLA/GPU。  
结论先行：之前说“分支 license 不一致”需要更精确：**`bench2drive` 分支的 LICENSE 是 MIT（c) 2024 swc-17），与 upstream SparseDrive 的 MIT 完全相同**；`main` 分支是 Apache-2.0。**HF 权重没有任何 license 元数据**，README/模型卡也没有声明。所以：**B2D 代码按 MIT 使用是合理的；但权重的 license 仍未声明**，不能把代码 MIT 自动扩展到权重。提交前要么拿到作者书面确认，要么优先选 license 更清楚的 AlignDrive（MIT）/HiP-AD（Apache）。

> 本 note 是工程风险审计，不是法律意见。

---

## 1. 证据

| 项 | 事实 |
|---|---|
| `bench2drive` 分支 `LICENSE` | **MIT License**，`Copyright (c) 2024 swc-17` |
| upstream `swc-17/SparseDrive` `LICENSE` | **MIT License**，同样的 `Copyright (c) 2024 swc-17`；与 B2D 分支逐字节相同 |
| `main` 分支 `LICENSE` | **Apache License 2.0** |
| B2D README | 无 license 段落 |
| main README | 无 license 段落 |
| HF model card frontmatter | 仅 `pipeline_tag: robotics`，**无 license** |
| HF API `cardData` | `{pipeline_tag: robotics}`，**无 license 字段** |
| HF tags | `robotics`, `arxiv:2603.29163`, `region:us`，**无 license tag** |
| 权重文件 | `sparsedrive_small_b2d_stage1.pth` / `stage2.pth`，无 license 旁注 |

本地快照：

- `LICENSE` = B2D MIT；
- `LICENSE_bench2drive.txt` = B2D MIT（与 `LICENSE` 相同）；
- `LICENSE_main_apache.txt` = main Apache-2.0；
- `upstream_sparsedrive_LICENSE.txt` = upstream MIT；
- `hf_model_metadata.json` / `hf_readme.md` / `readme_bench2drive.md` / `readme_main.md`。

---

## 2. 解释

- **代码**：B2D 分支 MIT 与 upstream SparseDrive MIT 一致，说明 MIT 不是临时误放；`main` Apache-2.0 是另一个分支的选择。若只用 B2D 分支代码，保留 MIT LICENSE + upstream 版权声明是合理基线。
- **权重**：HF 模型卡/README/API 都没有 license；代码的 MIT 不自动覆盖模型权重。  
  这是当前真正的 blocker，而不是“B2D 分支一定不能用”。
- **数据**：Bench2Drive 数据是 CC-BY-NC-ND（另见第 7 条红线）；SparseDriveV2 权重是否可商用/可再分发仍未声明。
- **提交镜像**：AlignDrive（MIT）和 HiP-AD（Apache-2.0）的代码/权重链条更清楚；SparseDriveV2 需要额外确认权重条款。

---

## 3. 建议动作

1. 若继续 SparseDriveV2：固定 `bench2drive` commit `e42ea59d`，保留 `LICENSE` + upstream MIT notice；**不要**把 `main` 的 Apache-2.0 当作 B2D 分支条款。
2. 向作者确认 **HF 权重的 license**（是否 MIT/Apache/仅研究）；确认前不要把权重放进提交镜像。
3. 若提交时间紧，优先 AlignDrive（MIT）或 HiP-AD（Apache-2.0）；SparseDriveV2 只做本地研究/对照。
4. 不要把“代码 MIT”写成“模型 MIT”；文档里分开写 code license 与 weight license。

---

## 4. CPU-only 校验

```text
OK: SparseDriveV2 license surface (CPU only).
  B2D LICENSE: MIT (c) 2024 swc-17
  B2D LICENSE == upstream SparseDrive LICENSE (byte-identical)
  main LICENSE: Apache-2.0
  HF cardData: no license field
  HF tags: no license tag
  READMEs: no license section
  => code MIT is plausible; weight license is undeclared
```

测试：`experiments/ad_models/test_sparsedrivev2_license_audit.py`。

---

## 5. 证明了什么 / 没证明什么

### 证明

- B2D 分支 LICENSE 是 MIT，且与 upstream SparseDrive MIT 逐字节相同；
- main 分支是 Apache-2.0；
- HF 权重/模型卡/README 没有 license 声明；
- 之前“分支不一致”应细化为“代码分支 MIT/Apache 不同 + 权重无声明”。

### 没证明

- 权重是否可商用/可再分发；
- B2D 代码是否包含未标注的第三方 Apache 代码；
- 作者对 weight license 的意图；
- 法律结论。

---

## 6. 参考

- `repos/ad_models/sparsedrivev2/{LICENSE,LICENSE_bench2drive.txt,LICENSE_main_apache.txt,upstream_sparsedrive_LICENSE.txt}`
- `repos/ad_models/sparsedrivev2/{hf_model_metadata.json,hf_readme.md,readme_bench2drive.md,readme_main.md}`
- <https://github.com/swc-17/SparseDriveV2>
- <https://huggingface.co/wenchaosun/SparseDriveV2>
- `experiments/ad_models/test_sparsedrivev2_license_audit.py`
- `SPARSEDRIVEV2_NOTE.md`、`S7_6V_CHECKPOINT_INVENTORY.md`
