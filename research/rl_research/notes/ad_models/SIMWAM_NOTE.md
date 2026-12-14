# SimWAM：单前视 6B world-action，NAVSIM PDMS 91.9，A100 518ms，推理仍跑 5B video expert

更新：2026-12-15  
来源：arXiv **2608.07468v5**（2026-09-29）、论文 PDF、GitHub `H-EmbodVis/SimWAM` commit `1433ee7`。只读/CPU；未下载权重、未跑 CARLA/GPU。  
结论先行：SimWAM 用「视频预测只做训练监督 + isolated attention mask」让 action expert 在推理时不生成未来视频，NAVSIM navtest **PDMS 91.9**（IL 90.3 + hard-subset FlowGRPO RL 91.9）、视频 FVD **36.3**。但它是 **单前视（1×C）384×672、8 维 proprio、固定 T5 prompt cache** 的模型，**不是 fixed-rig 6V**；而且代码显示 `infer_action()` 推理时仍要 VAE 编码当前帧 + **完整 Wan2.2 5B video expert prefill**（总参数约 **6B**），A100 10 步 **518 ms**，约 S7 100ms 预算的 5.2×。另发现 **license 矛盾**：`LICENSE` 文件是 MIT，README badge 写 Apache-2.0，GitHub API 返回 `Other/NOASSERTION`。当前只进 S7 架构/RL 参考 watchlist，不替代 AlignDrive/SparseDriveV2/HiP-AD。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **SimWAM: A Simple World Action Model for End-to-End Autonomous Driving** |
| arXiv | **2608.07468v5**（2026-09-29，cs.CV） |
| 单位 | 华中科技大学（HUST）；东风研发总院（Dongfeng R&D Institute） |
| 作者 | Zongchuang Zhao, Xin Zhou, Tianyang Xu, Zhengyang Sun, Kaixuan Zhou, Yu Wu, Honglin Li, Dingkang Liang, Xiang Bai |
| 代码 | <https://github.com/H-EmbodVis/SimWAM>；commit `1433ee7e06a62bd8b89da74455df0d82bda7b726`（2026-09-28），repo 约 4.6 MB |
| 权重 | README 写明在 <https://huggingface.co/H-EmbodVis/SimWAM>：`SimWAM.pt`、`SimWAM-IL-step044400.pt`、`SimWAM-RL.pt`、`SimWAM-PAI-AV.pt`、`SimWAM-Waymo-IL.pt`、`SimWAM-Waymo-RL.pt`；**未下载** |
| License | `LICENSE` 文件：**MIT**（The SimWAM Authors，third-party 例外）；README badge：**Apache-2.0**；GitHub API metadata：**Other / NOASSERTION**；HF 权重 license **未核**（HF 超时） |

---

## 2. 架构与推理路径

- **Video expert**：Wan2.2-TI2V-5B video DiT（hidden 3072、30 层、24 heads）+ Wan2.2 VAE + T5 text encoder；初始化自 `Wan-AI/Wan2.2-TI2V-5B`。
- **Action expert**：轻量 flow-matching DiT，hidden 1024、30 层、24 heads、`action_dim=3`；论文 ablation 为 **1.02B** 参数。
- **总参数约 6B**（PhysicalAI 表列 6B；5B video + 1.02B action）。
- **Isolated attention mask**：future-frame tokens 与 action tokens 都只看 current observation，彼此不可见；视频预测只在训练时做 dense supervision。
- **训练**：IL 在 48×A100 上跑 100 epochs（NAVSIM，batch 192）；动作 RL 用 FlowGRPO：rank-16 LoRA（α=32，action expert attention）、8 candidates、10 去噪步中最后 3 步用 SDE、anchor weight 50、坐标权重 `[x,y,heading]=[0.2,1,1]`，只训练 IL PDMS<90 的 hard navtrain 子集，1×A100 跑 20k steps。
- **推理关键（代码级发现）**：`infer_action()` 并没有只跑 1B action DiT：
  1. VAE 编码当前前视图像 `input_image [1,3,H,W]`；
  2. `self.video_expert.pre_dit(...)` 跑**完整 Wan2.2 video DiT** 当前帧；
  3. `self.mot.prefill_video_cache(...)` 缓存 video K/V；
  4. action DiT 只在缓存 video K/V 上做若干步 flow denoising（`_predict_action_noise_with_cache`）。
  因此「不生成未来视频」成立，但**完整 ~6B 权重仍需加载，video expert 每帧至少 prefill 一次**；不是 1B 级轻量部署。

---

## 3. 输入 / 输出契约

### 输入

| 字段 | SimWAM（NAVSIM 配置） |
|---|---|
| 相机 | **单前视 `cam_f0`**（`camera_layout: front`）；无 LiDAR/radar/其他相机 |
| 分辨率 | **384×672**（H×W），H/W 需为 16 倍数 |
| 图像归一化 | mean/std 0.5 → `[-1,1]` |
| 输入形状 | `[1,3,H,W]`，推理只用当前帧 |
| 自车状态 | **8 维 proprio**：ego velocity(2) + acceleration(2) + driving_command one-hot(4) |
| 命令标签 | `turn left / go straight / turn right / unknown`（4 维 one-hot） |
| 文本 | 固定 NAVSIM prompt（`use_dynamic_prompt: false`）；配置 `load_text_encoder: false`，需要**预计算 T5 context/mask cache**；缺 cache 直接报错 `Missing prompt cache` |
| checkpoint | eval 强制要求 `ckpt`（`ckpt must not be None`） |

### 输出

| 项 | 事实 |
|---|---|
| 形状 | **8 × 3**：`[x, y, heading]` |
| 频率/时长 | **2 Hz，4.0 s**（0.5s 间隔） |
| 坐标系 | 当前 ego frame 的 absolute poses（`trajectory_mode: absolute`） |
| 归一化 | `normalize_action: true`，反归一化常量：x bias -1.57/range 66.74；y bias -19.68/range 42；h bias -1.67/range 3.53 |
| 与 S7 对齐 | **前 6 个 waypoint 正好是 3 s @0.5s**，与 S7 `6×2 @0.5s` 时间间隔一致；需反归一化、丢掉 heading、核对 x/y 轴定义和横向符号（S7 执行层 +y=CARLA 右） |
| 对齐限制 | NAVSIM 坐标/相机 FOV 与 fixed-rig 不同；`lateral_sign_verified=false`，需单帧测试 |

---

## 4. 论文结果

| Benchmark | 结果 |
|---|---|
| NAVSIM navtest（1×C 384×672） | **PDMS 91.9**（IL 90.3，RL 91.9）；NC 98.5 / DAC 99.1 / EP 86.5 / TTC 96.1 / C 99.8 |
| Future-video generation | **FVD 36.3**（4s@2Hz；训练 video expert 质量，不是推理输出） |
| NAVSIM-v2 navtest | **EPDMS 90.2**（no RL） |
| NAVSIM-v2 navhard | **EPDMS 37.6**（two-stage，no RL） |
| WOD-E2E | val RFS 7.99 IL / **8.29 RL**；test RFS 7.77 IL / **7.84 RL**；test ADE@3s 1.22 / ADE@5s 2.69 |
| PhysicalAI-AV（1,000 clips） | 6B；ADE@3s **0.40** / FDE@3s **1.08**；ADE@4s **0.69** / FDE@4s **1.96**；IL only，65K samples |
| nuScenes zero-shot | avg L2 **0.96 m**（1/2/3s: 0.29/0.82/1.77）；avg collision **0.05%**（0.00/0.03/0.11） |

### 延迟（单 A100）

| 配置 | 延迟 | 备注 |
|---|---:|---|
| 384×672，10 steps | **518 ms** | 主设置，isolated mask |
| 384×672，5 steps | 297 ms | IL PDMS 90.1 |
| 384×672，20 steps | 968 ms | PDMS 90.2（饱和） |
| 384×672，1 step | 115 ms | IL PDMS 68.9（不够） |
| bidirectional / action→video mask | 1512 / 1499 ms | 需要未来视频 token，慢 ~3× |
| 192×352 / 768×1344 | 509 / 573 ms | 分辨率 ablation |

- S7 10Hz 预算 = **100 ms**；SimWAM 主设置 **518 ms ≈ 5.2×**；
- 即使 5 步 297ms 仍超；1 步 115ms 虽接近但 PDMS 掉到 68.9；
- **3090 / 8GB 本机延迟与显存未实测**；6B bf16 权重本身约 12GB，8GB 本机不可能，24GB 3090 需实测。

---

## 5. 代码级兼容性检查

测试：`experiments/ad_models/test_simwam_contract.py`（CPU-only，读取本地 config/source snapshot + `FACTS.json`）。  
快照：`repos/ad_models/simwam/`（commit `1433ee7` 的 LICENSE、README、NavSim config、patch 脚本、`simwam.py`、`navsim_dataset.py` 节选；源码/config 节选约 232 KB，含 FACTS/说明共约 250 KB）。

已验证：

- [x] `LICENSE` 文件文本是 MIT；README badge 是 Apache-2.0；二者矛盾，GitHub API 为 NOASSERTION；
- [x] 模型配置：Wan2.2-TI2V-5B video expert（3072/30L）+ action DiT（1024/30L，action_dim 3），isolated mask，`load_text_encoder: false`；
- [x] 数据配置：`camera_layout=front`，`future_action_horizon=8`，`state_dim=8`，`trajectory_mode=absolute`，`normalize_action=true`，`use_dynamic_prompt=false`；
- [x] task 覆盖：384×672，100 epochs；
- [x] GRPO task：384×672、KL 权重 `[0.2,1,1]`、warm start `SimWAM.pt`；
- [x] 源码：`infer_action()` 仍调用 VAE 编码 + `video_expert.pre_dit()` + `prefill_video_cache()`，且无未来视频生成；
- [x] 源码：front-only SensorConfig、`cam_f0.image`；proprio = velocity+acceleration+driving_command；4 类命令标签；缺 prompt cache 报错；norm 常量存在；
- [x] eval 入口要求 `CKPT`，navtest auto 用 `action_only`，调用 `model.infer_action`；
- [x] 输出 `8×3 @2Hz`，前 6 个点时间间隔与 S7 `6×2 @0.5s` 对齐；但横向符号未验证；
- [x] 论文指标/延迟/参数与 `FACTS.json` 一致。

```text
OK: SimWAM contract/license/source check (CPU only).
  single front camera 384x672; 8-dim proprio; 8x3 @2Hz (first 6 = S7 3s)
  NAVSIM PDMS 91.9 (IL 90.3 + RL); FVD 36.3; A100 518ms/10 steps
  inference still runs Wan2.2 5B video prefill + action DiT (~6B total)
  license discrepancy: LICENSE MIT vs README Apache-2.0; HF weights unverified
  fixed-rig 6V=False; CARLA/B2D=False; no weights/GPU/CARLA
```

---

## 6. 对 S7/S5 的判断

**S7：架构/RL 参考，不是 6V 主候选。**

- **不是 6V**：只用单前视 `cam_f0`，丢掉 fixed-rig 其余 5 路相机；FOV/外参也没有对齐；不能替代 AlignDrive/SparseDriveV2/HiP-AD；
- **输入契约**：需要构造 8 维 proprio（vel/acc/4 维 command one-hot）和预计算 T5 prompt cache；S7 6 相机管线目前不提供这些；
- **输出**：8×3 @2Hz 的前 6 点可直接对齐 S7 6×2 @0.5s 的时间轴，但需要反归一化、去 heading、核 x/y 轴与 +y 右符号；
- **算力**：6B 权重 + 推理仍跑 5B video prefill，A100 518ms；3090 24GB/延迟未测，8GB 本机不可行；
- **license**：LICENSE 文件与 README badge 矛盾、HF 权重 license 未核，采用前必须澄清；
- **借鉴点**：训练期 future-video 监督、isolated mask、hard-subset FlowGRPO LoRA 是 S7 后续 RL/正则化参考；不能当 drop-in。

**S5：方法参考，无直接 work-zone 评测。**

- hard-subset RL + 坐标加权 anchor（纵向降权）可借鉴到 S5 施工区难例微调；
- 单前视无环绕，不解决施工区侧向感知；无施工区/work-zone 评测；
- 不改变 S5 教师/数据路线。

---

## 7. 证明了什么 / 没证明什么

### 证明

- arXiv 2608.07468v5、HUST + 东风、code commit `1433ee7`；
- 单前视 384×672、8-dim proprio、8×3 @2Hz、8 点 4s；
- Wan2.2 5B video expert + 1.02B action DiT（总 6B）；isolated mask；
- 推理不生成未来视频，但 `infer_action` 仍跑 VAE + video expert prefill；
- NAVSIM PDMS 91.9（IL 90.3 + RL 91.9）、FVD 36.3、NAVSIMv2 90.2/37.6、WOD-E2E、PhysicalAI 0.40/1.08、nuScenes zero-shot 0.96m/0.05%；
- A100 518ms/10 步，5 步 297ms，1 步 115ms（PDMS 68.9）；
- license 文件 MIT vs README badge Apache-2.0 矛盾；HF 未验证。

### 没证明

- 权重未下载，未本地加载/推理/复现；
- 无 CARLA/B2D 闭环；无 fixed-rig 6V；
- 3090 延迟/显存未测；
- S7 6V→单前视裁剪/FOV 影响未测；
- 输出横向符号映射未实测；
- HF 权重 license/大小/hash 未核。

---

## 8. 参考

- <https://arxiv.org/abs/2608.07468>
- <https://github.com/H-EmbodVis/SimWAM>（commit `1433ee7`）
- <https://huggingface.co/H-EmbodVis/SimWAM>（README 链接；本机访问超时）
- `repos/ad_models/simwam/{FACTS.json,SOURCE.md,ABSTRACT.md,LICENSE,README.md,configs/,experiments/,src/}`
- `experiments/ad_models/test_simwam_contract.py`
