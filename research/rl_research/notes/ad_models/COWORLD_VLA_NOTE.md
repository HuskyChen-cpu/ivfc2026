# CoWorld-VLA：NeurIPS 2026，四类世界专家 token + HMEF flow 规划，单前视 NAVSIM v1/v2 90.0；Apache-2.0 推理代码（flash-attn 硬依赖、HF 权重未核）

更新：2026-12-15  
来源：arXiv **2605.10426v3**（v1 2026-05-11，v3 2026-08-25；21 页；paper license arXiv nonexclusive-distrib 1.0）、论文 PDF、GitHub `AFARI-Research/CoWorld-VLA` commit `9fd2010d` 代码/docs/config snapshot（132 files，Apache-2.0）。只读/CPU；**HF checkpoint 不可达未验证、未下载权重、未跑 CARLA/GPU/模型**。  
结论先行：CoWorld-VLA 把互补世界信息显式编码成四类 planner-accessible **expert tokens**：语义交互（semantic interaction）、几何结构（geometric structure，VGGT context）、动态演化（dynamic evolution，V-JEPA2.1 context）、自车轨迹（ego trajectory）；统一注入 **Qwen3-VL-2B** 序列，再由 **Hierarchical Multi-Expert Fusion (HMEF)** flow/diffusion action head 在场景 context 条件下联合去噪生成连续未来轨迹。论文报告单帧、仅前视相机设置下 NAVSIM v1 **PDMS 90.0**、NAVSIM v2 **EPDMS 90.0**，未来视频生成 **FVD 32.7**（NeurIPS 2026 accepted，repo news 2026-09-25）。仓库以 **Apache-2.0** 发布推理代码、VLM feature cache builder 和 NAVSIM PDM eval；**训练代码未发布**，HF 权重 `hmq1211/CoWorld-VLA` 仅 README 声称发布（本环境 huggingface.co 超时，**未核验**）。代码级审计发现四个重要事实：① `Qwen3VLWrapper` **硬编码 `attn_implementation="flash_attention_2"`**，requirements 仅把 flash-attn 写成注释；② feature cache 只缓存 Qwen3-VL hidden states，**VGGT 和 V-JEPA2.1 ViT-G 外部编码器仍在推理时在线运行**，且缓存模式仍构建 Qwen3-VL wrapper，不是轻量缓存独立推理；③ 发布 eval/docs 只覆盖 **NAVSIM v1.1 PDM**，merge 脚本只聚合经典 PDM 字段、无 v2 EPDMS 字段，v2 90.0 为论文报告；④ 评测捕获单条异常后标 `valid=false, score=0.0`，但均值只统计 **valid 行**，会忽略失败场景。另：根 Apache-2.0 但 vendored VGGT/V-JEPA 代码带 Meta/Facebook 版权头引用上游 LICENSE，仓库未附 third-party LICENSE/NOTICE。单前视 `cam_f0` 512×1024 + 4 历史 ego pose + ego_status(8)，输出 8×3 @2Hz（4s）；无 6V/LiDAR/CARLA/B2D/work-zone；只进多专家世界 token + HMEF 融合规划方法 watchlist，不是 S7 可部署候选。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **CoWorld-VLA: Thinking in a Multi-Expert World Model for Autonomous Driving** |
| arXiv / 会议 | **2605.10426v3**（v1 2026-05-11，v3 2026-08-25；21 页）；**NeurIPS 2026 accepted**（repo news 2026-09-25，commit 2026-09-28；arXiv metadata 未列 venue）；paper license **arXiv nonexclusive-distrib 1.0** |
| 作者/单位 | Minqing Huang, Yujiao Xiang, Zihan Liang, Jiajie Huang, Jingqi Wang, Yuheng Zhou, Zhi Xu, Feiyang Tan, Hangning Zhou, Mu Yang, Gong Chen；Afari Intelligent Drive、电子科大、上海交大、北邮、东南大学、天津大学 |
| 代码/许可 | repo `AFARI-Research/CoWorld-VLA`，root **Apache-2.0**，commit `9fd2010d55137b376a271aad7cf1433637bbaefd`（2026-09-28T05:44:56Z “Add NeurIPS 2026 acceptance news”），13,154 KB / 13 stars / 132 files |
| 发布范围 | **推理代码 + VLM feature cache builder + NAVSIM PDM eval**；README/docs 明说 **training code will be released later**；权重 README 声称在 HF `hmq1211/CoWorld-VLA`（2026-05-19 news），但本环境访问 HF API/page 均超时，**size/hash/license/可加载性未验证，未下载** |
| 许可注意 | 根目录只有 Apache-2.0 LICENSE；vendored `models/vggt`、`models/vjepa2` 文件头为 Meta/Facebook copyright 并指向各自源树 LICENSE；未附第三方 LICENSE/NOTICE，再分发前需澄清 |

---

## 2. 方法

- **四类 expert tokens**：
  - 语义交互 token：建模交互意图；
  - 几何结构 token：来自冻结 **VGGT** 几何 context；
  - 动态演化 token：来自冻结 **V-JEPA2.1** 动态 context；
  - 自车轨迹 token：编码行为目标。
  这些 token 在多源监督下压缩/对齐进 Qwen3-VL 序列，作为 planner 可直接使用的条件。
- **HMEF 规划器**：
  - 每个 action token 组经 BiTrans encoder 提取逐 step 特征，non-action + external JEPA/VGGT context 经 Perceiver 压缩成 scene context；
  - 共享 MMDiT 风格 denoiser 在 scene context 条件下联合去噪多专家轨迹，flow matching（x0 prediction），按 step softmax 融合专家权重；
  - 推理配置：**flow 10 steps**、`flow_shift=2.0`、`action_horizon=8`、hidden 512、expert 4 层、denoiser 10 层，bfloat16。
- **整体组件与训练**（论文；训练代码未发布）：
  - **Wan2.2-5B** video DiT 仅用于 Stage 1/2 未来视频生成/潜空间世界建模；论文 Limitations 明说 **Wan 不用于 Stage 3 或规划推理**（推理 config `use_wan: false`，不构建 Wan world model）；
  - **Qwen3-VL-2B** VLM；外部冻结 **VGGT**（输出 2048-dim，内部 resize 504×1008，2,048 tokens 后 36×72 pool）+ **V-JEPA2.1 ViT-G**（384×384，image 模式单当前帧；`encoder_num_frames=8` 但 `img_temporal_dim_size=1`，默认 `teacher_input_mode=image`）；
  - 三阶段：Stage1 8Hz NuPlan 未来视频 48k steps/batch192，64×A800 ~74h；Stage2 NAVSIM v1 多专家监督 40k steps（VLM lr 2e-5 / JEPA adaptor 1e-4 / 新模块 1e-5），32×A800 ~70h；Stage3 冻结 VLM 训练 action expert 60k steps/batch256 lr 2e-5，16×A800 ~20h；
  - 论文推理：视频生成 20 采样步；轨迹规划 10 步。
- **发布推理输入/输出契约（代码审计）**：
  - `AeActtokenVla`，bfloat16，`freeze_vlm: true`；`use_wan/use_jepa/use_vggt/use_traj: false`（Stage-2 分支关闭）；但 `vlm_conditioning` 仍启用全部 5 组 token（`non_action_tokens`、`jepa_action_tokens`、`vggt_action_tokens`、`wan_action_tokens`、`traj_action_tokens`），外加 external JEPA/VGGT context tokens；HMEF 将 jepa/vggt/wan/traj 4 组 action tokens 当 4 个专家；
  - 输入 **单前视 `cam_f0` 图像 512×1024**（1 帧历史图像；BGR→RGB、INTER_AREA、[-1,1]）+ 最近 **4 帧 ego pose**（历史轨迹 4×3→flatten 12）+ `ego_status` 8 维（4 维 driving command one-hot + 2 维 velocity + 2 维 acceleration）；`SensorConfig` 仅 `cam_f0=True`，其余 5 相机和 LiDAR 全部 False；
  - 轨迹 2Hz、未来 8 点（4s，局部 ego 坐标）；训练数据 `NAVSIM_INTERVAL_S=0.5`；输出经 empirical NAVSIM 范围归一化（x[-1.57,65.17], y[-19.68,22.32], heading[-1.67,1.86]）反归一化后返回 `Trajectory(poses)`（8×3；NAVSIM 评测内部插值，未本地跑）；
  - 默认 config：`use_cached_features: true`、`load_history_images_from_cache: true`、`vlm_feature_cache_dir: null`；`external_vggt_context.enabled: true`、`external_jepa_context.enabled: true`；需要环境变量 `COWORLD_VLM_MODEL_PATH`（Qwen3-VL-2B）、`COWORLD_VGGT_MODEL_PATH`、`COWORLD_VJEPA_CKPT`、`COWORLD_CHECKPOINT`；eval 通过 `OmegaConf` resolve 这些 env，缺 env 会报错。

---

## 3. 代码级审计发现（关键）

1. **FlashAttention2 硬依赖**：`models/vlm/qwen3_vl.py` 的 `Qwen3VLWrapper.__init__` 硬编码 `Qwen3VLForConditionalGeneration.from_pretrained(..., attn_implementation="flash_attention_2")`；`requirements.txt` 只写注释 `# pip install flash-attn --no-build-isolation  # required for attn_implementation=flash_attention_2`。即使走 VLM feature cache，`build_world_model` 仍构造 `Qwen3VLWrapper`，因此必须安装可用的 flash-attn（3090/5070 环境兼容性未测）。另外 `requirements.txt` 仅写 `transformers>=4.45.0`，但代码 import `Qwen3VLForConditionalGeneration`（需要支持 Qwen3-VL 的更新版本；精确最低版本未本地验证），按宽松下界安装可能 import 失败。
2. **Cache 只缓存 Qwen hidden，不缓存 VGGT/JEPA**：`build_coworld_vlm_cache.py` 写 `hidden_*.bin`（Qwen3-VL `last_hidden`）+ token indices/ego/trajectory metadata；`_get_vlm_bag` 在 cached 分支提取 hidden 后仍追加 external JEPA/VGGT context，且二者 `enabled: true`，每个 scene 在线跑 VGGT aggregator 和 V-JEPA ViT-G。cached eval 仍需 Qwen3-VL-2B 路径、VGGT 权重、V-JEPA2.1 权重和当前 frame 图像；不是“只读缓存即可推理”。
3. **`skip_images` 选项未在 agent 启用**：`WorldModelFeatureBuilder` 有 `skip_images` 参数，但 `WorldModelNavsimAgent.get_feature_builders()` 从未传 `skip_images=True`；cached 路径仍解码 `cam_f0`（同时供 VGGT/JEPA 使用）。外部编码器是主要计算/显存开销，论文未报告推理延迟或 VRAM。
4. **发布 eval 仅覆盖 NAVSIM v1.1 PDM，不是 v2 EPDMS**：`eval/eval_navsim_pdm.py` 使用 `pdm_score`/`PDMSimulator`/`PDMScorer` 4s@0.1s proposal sampling，docs 要求安装 **NAVSIM v1.1**；`merge_pdm_eval_chunks.py` 的 `_METRIC_KEYS` 只有 score/NC/DAC/EP/TTC/comfort/DDC 等经典 PDM 字段，没有 NAVSIM v2 EPDMS 扩展字段（TLC/LK/HC/EC 等）或 v2 说明。README model zoo 的 v2 EPDMS 90.0 是论文数字；用发布脚本只能直接跑 v1 PDM；要复现 v2 需额外接 v2 eval。
5. **异常场景被排除出均值**：`eval_navsim_pdm.py` 对每个 token `try/except`，异常时 `score_row["valid"]=False`、`score_row["score"]=0.0`；rank 打印和 `merge_pdm_eval_chunks.py` 均只对 `valid` 行求均值（并单独输出 `valid_rows/total_rows`）。若大量场景失败（如 cache token miss、OOM、依赖缺失），报告的 mean 会偏高，必须检查有效场景数；不能只看 mean。
6. **第三方许可表面未闭合**：根 LICENSE 为 Apache-2.0，但 `models/vggt`/`models/vjepa2` 文件保留 Meta/Facebook 版权声明并写 “licensed under the license found in the LICENSE file in the root directory of this source tree”，仓库内无对应第三方 LICENSE/NOTICE；HF 权重 license 未核。再分发/提交镜像前需澄清。
7. **CPU 环境限制**：本机 Python 3.14 CPU 环境无 torch/transformers/omegaconf/timm/diffusers/safetensors 等；没有 import/前向/权重加载/NAVSIM 数据运行。所有验证为 snapshot 静态契约检查。

---

## 4. 结果（论文报告，未本地复现）

| 项 | 结果 |
|---|---|
| NAVSIM v1 PDMS | **90.0**（NC 99.1 / DAC 97.0 / TTC 96.5 / Comf 100 / EP 84.0） |
| NAVSIM v1 + ReCogDrive action expert | 89.1 PDMS |
| NAVSIM v2 EPDMS | **90.0**（bug fix 前 EPDMS* 86.2；NC 99.1 / DAC 97.0 / DDC 99.6 / TLC 99.9 / EP 87.8 / TTC 98.5 / LK 97.7 / HC 98.2 / EC 86.2） |
| 未来视频生成 FVD（NAVSIM） | **32.7** |
| 6 seeds 推理稳定性 | PDMS 89.980±0.013，EPDMS 89.985±0.014（同一 checkpoint，非独立训练 seed） |
| 学得专家权重 | dynamic ~0.35、trajectory ~0.31、semantic ~0.19、geometric ~0.15 |
| 延迟 / VRAM / CARLA/B2D | **论文未报告**；无 B2D/CARLA agent；无训练代码 |

---

## 5. 对 S7/S5 的判断

**S7：方法 watchlist（多专家世界 token + HMEF flow 融合），不是可部署候选。**

- 单前视 `cam_f0` 512×1024，camera-only；无 6V/FOV/K/外参，也无 LiDAR/radar/CARLA agent/B2D；
- 推理依赖 Qwen3-VL-2B + 在线 VGGT + V-JEPA2.1 ViT-G + hardcoded flash-attn；训练 3 阶段 16–64×A800，训练代码未发布；HF 权重不可达未验证；无延迟/VRAM，3090 未测，8GB 本机不跑；
- 根 Apache-2.0 但 vendored VGGT/V-JEPA license 与 HF 权重 license 未闭环；
- 可借鉴：四类世界 token 分解 + 多源监督 + HMEF flow 多专家融合 + 未来视频预训练辅助；不替代 AlignDrive/SparseDriveV2/HiP-AD；
- 无 work-zone/S5。

**S5：方法参考。**

- 世界表示 token 分解与多专家 flow 融合可借鉴到 S5 规划/教师蒸馏；无 work-zone/S5 评测，无本地 CARLA/GPU；不改变 LEAD/PDM-Lite 路线。

---

## 6. CPU-only 校验

`test_coworld_vla_contract.py` 已运行通过（读 snapshot + 论文事实，CPU only）：

```text
OK: CoWorld-VLA paper/code/license/contract check (CPU only).
  arXiv 2605.10426v3, NeurIPS 2026 accepted; repo Apache-2.0 commit 9fd2010d (inference/cache/eval; training unreleased)
  HF hmq1211/CoWorld-VLA unverified (timeout); vendored VGGT/V-JEPA Meta headers w/o bundled third-party license
  single cam_f0 512x1024 + 4 ego poses; Qwen3-VL-2B + online VGGT/V-JEPA2.1 ViT-G + HMEF 10-step 8x3
  hardcoded flash-attn; cache saves only Qwen hidden; eval only v1.1 PDM + valid-only mean; v2 EPDMS paper-only
  NAVSIM v1 90.0 / v2 90.0 / FVD 32.7 paper-reported; no 6V/CARLA/work-zone; method watchlist
```

事实文件：`repos/ad_models/coworld_vla/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md,README.md,LICENSE,configs/,eval/,datasets/,models/,scripts/,training/,docs/}`。

---

## 7. 证明了什么 / 没证明什么

### 证明

- arXiv 2605.10426v3、NeurIPS 2026 accepted（repo news/commit）、作者/单位、paper license；repo commit `9fd2010d`、Apache-2.0、132 files、inference/cache/eval 范围、训练代码未发布；
- 方法/四类 expert tokens/HMEF flow/三阶段训练/论文 v1 90.0、v2 90.0、FVD 32.7；
- 配置/输入/模型结构/flash-attn 硬编码/cache 作用域/skip_images 未用/v1.1 eval merge 字段/异常场景均值逻辑/vendor license 表面；
- 无本地权重/GPU/模型/数据运行。

### 没证明

- HF checkpoint 是否可访问、大小/hash/license、state dict 可加载性；
- 实际推理延迟/显存、3090/5070 可运行性；flash-attn 在目标环境的 wheel 兼容性；
- NAVSIM v1/v2 分数本地复现；NAVSIM v2 EPDMS 与发布脚本的端到端兼容性；
- CARLA/B2D/fixed-rig 6V/S5 work-zone 适配。

---

## 8. 参考

- <https://arxiv.org/abs/2605.10426>
- <https://github.com/AFARI-Research/CoWorld-VLA>（commit `9fd2010d`）
- <https://huggingface.co/hmq1211/CoWorld-VLA>（本环境不可达，未核验）
- `repos/ad_models/coworld_vla/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md,...}`
- `experiments/ad_models/test_coworld_vla_contract.py`
