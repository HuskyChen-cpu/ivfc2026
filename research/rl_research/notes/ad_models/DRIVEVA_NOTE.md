# DriveVA：ECCV 2026 单前视 Wan2.2 视频-动作模型，NAVSIM PDMS 90.9；B2D 是开环 L2/碰撞而非闭环 DS/SR

更新：2026-12-15  
来源：arXiv **2604.04198v2**（2026-07-01）、ECCV 2026 论文、GitHub `xiaomi-mlab/DriveVA` commit `a6e6b225` 代码/config snapshot。只读/CPU；未下载权重、未跑 CARLA/GPU。  
结论先行：DriveVA 用 Wan2.2-TI2V-5B 视频生成先验 + 统一 DiT decoder 联合解码未来视频 latent 和轨迹 token（3D x/y/yaw），单前视 832×480，在 **NAVSIM v1 PDMS 90.9**（无 LiDAR），nuScenes zero-shot **avg L2 0.84m / collision 0.06%**。但需要纠正两点：① 论文/README 的 **Bench2Drive "zero-shot" 是开环 validation 轨迹 L2/碰撞**（avg L2 1.33m / collision 1.79%），代码 `b2d_planning_metrics.py` 只算 `plan_L2_*`/`plan_obj_box_col_*`，**不是 CARLA 闭环 220-route DS/SR**；② **repo LICENSE 是 Apache-2.0，但 arXiv 论文是 CC BY-NC-ND 4.0**，权重 license 未核，需澄清。另 repo 同时包含已调研的 UNIVERSE，不要重复计数。非 6V、无 CARLA agent、5B Wan2.2 较重；只进单前视视频-动作架构 watchlist。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **DriveVA: Video Action Models are Zero-Shot Drivers** |
| arXiv | **2604.04198v2**（2026-07-01；v1 2026-04-05） |
| 会议 | **ECCV 2026**（poster；proceedings pp. 315-335） |
| 作者 | Mengmeng Liu, Diankun Zhang, Jiuming Liu, Jianfeng Cui, Hongwei Xie, Guang Chen, Hangjun Ye, Michael Ying Yang, Francesco Nex, Hao Cheng |
| 单位 | University of Twente；Xiaomi EV；University of Cambridge；University of Bath |
| 论文 license | **CC BY-NC-ND 4.0**（arXiv abs page） |
| 代码 | <https://github.com/xiaomi-mlab/DriveVA>；commit `a6e6b225cca5288d8eaa9d2b23c3e0a588fb2e17`（2026-10-09），repo **Apache-2.0** |
| 权重 | README 链接 <https://huggingface.co/mengmengliu1998/DriveVA>；下载 `DriveVA.safetensors` 后改名为 `checkpoints/pdms90_9.safetensors`；基座 **Wan-AI/Wan2.2-TI2V-5B**；**未下载/未核** size/license/hash |
| 其他 | repo 同时包含 **UNIVERSE**（已单独调研；共享 `diffsynth`/Wan video 代码） |

---

## 2. 方法/输入输出

- **Backbone**：Wan2.2-TI2V-5B 视频生成模型（VAE + text encoder + DiT）；
- **统一 decoder**：DiT-based decoder **联合预测未来视频 latent 与动作序列 token**（视频-轨迹共享生成过程），不是松耦合“先想象后规划”；
- **视频延续**：用 continuation 策略做长时 rollout 一致性；
- **条件**：历史视频帧 + 语言指令/高层命令（Wan2.2 frozen text encoder 编码）；
- **轨迹**：3 维 `(x, y, yaw)`，flow matching；论文 setup 4 history frames + 8 future frames @2 FPS，**832×480**，H20 训练（batch 80 20k steps + 10k steps effective 640），推理 **2 sampling steps**；
- **代码 eval 配置**（与论文有出入，记录为需对齐项）：
  - `HEIGHT=480`、`WIDTH=832`、`TARGET_FPS=2`；
  - `NUM_HISTORY_FRAMES=5`、`MODEL_FUTURE_FRAMES=8`；
  - NAVSIM：`NUM_FUTURE_FRAMES=10`，`INFER_TRAJECTORY_ONLY=1`；
  - B2D：`NUM_FUTURE_FRAMES=8`，`NUM_INFERENCE_STEPS=3`；
  - 论文是 4 history / 8 future / 2 steps；
- **依赖**：requirements 含 torch>=2.0、diffusers、transformers、peft、safetensors、nuscenes-devkit、shapely、geopandas、hydra 等；vendored diffsynth；需要 Wan2.2 5B 基座 + DriveVA safetensors。

---

## 3. 结果与重要口径纠正

| Benchmark | 结果 |
|---|---|
| NAVSIM v1（单前视，无 LiDAR） | **PDMS 90.9**；NC 99.2 / DAC 97.5 / TTC 98.7 / Comf 100 / EP 83.5 |
| nuScenes zero-shot（NAVSIM 训练） | avg L2 **0.84 m**；avg collision **0.06%** |
| Bench2Drive "zero-shot"（论文 Table 2） | avg L2 **1.33 m**；avg collision **1.79%**（对比 DriveVLA-W0 avg L2 3.00m/collision 2.52%） |

### 关键发现：B2D 数字是**开环 planning metrics**

- `infer_bench2drive.py` 的 `--compute_planning_metrics` 帮助文本明确写 **"Compute Bench2Drive planning metrics (L2/collision) when annotation fields are available."**；
- `b2d_planning_metrics.py` 只输出：
  - `plan_L2_1s / 2s / 3s / avg`（预测 `xyh` 与 GT `xyh` 的 L2）；
  - `plan_obj_box_col_1s / 2s / 3s / avg`（栅格 occupancy 上的碰撞）；
- 输入是 `B2D_DATA_ROOT` + **ORION 预处理的 `b2d_infos_val.pkl` 验证标注**，不是 CARLA server/route XML/220 closed-loop rollout；
- 代码里没有 DS/SR/route completion/官方 closed-loop B2D evaluator；
- 因此 **不能把 DriveVA 的 B2D 标注成闭环 DS/SR**；它是 NAVSIM→B2D 验证集的 open-loop 泛化指标。与已有 UNIVERSE 条目一样，B2D 结果仅作开环参考。

---

## 4. 代码/许可级发现

- **license 冲突**：repo `LICENSE` 是 Apache-2.0，arXiv abs 是 **CC BY-NC-ND 4.0**；HF 权重 license 未核；采用/再分发前必须澄清；
- repo 还包含 UNIVERSE（已有单独记录），两模型共享大量 `diffsynth`/Wan2.2 代码与 checkpoint 路径，盘点时避免重复；
- README 要求同时下载 Wan2.2-TI2V-5B 基座和 DriveVA checkpoint（`pdms90_9.safetensors`），未核大小/显存；5B 视频模型对 3090/8GB 不友好，**未实测**；
- 论文 vs 代码 eval 默认（history/future/steps）不一致，若复现需先对齐（可能 config 含义不同：如 extra second/历史含当前帧），不能直接对比；
- 无 CARLA agent/closed-loop B2D；S7 无法直接 drop-in。

---

## 5. 对 S7/S5 的判断

**S7：单前视视频-动作架构参考，非 6V 主候选。**

- 单前视 832×480，丢弃 fixed-rig 其余 5 路相机；FOV/标定未对齐；
- Wan2.2 5B + 视频/动作联合生成，重；即使 `INFER_TRAJECTORY_ONLY=1` 仍需 Wan2.2 5B 主干；3090/8GB 延迟显存未测；
- 输出 3 维轨迹（8 future frames @2FPS），与 S7 6×2@0.5s 需 adapter 和坐标符号核对；
- B2D 结果不是闭环 DS/SR，不能用来支持 S7 闭环候选排序；
- 可借鉴：视频-动作共享 latent 生成、continuation 一致性、zero-shot 泛化训练；
- license 冲突 + 权重未核 → watchlist/架构参考。

**S5：训练方法参考。**

- 视频生成先验 + 联合轨迹解码对 dense 监督有参考价值；
- 无施工区/work-zone 评测，无 CARLA 闭环；不改变 S5 教师/采集路线。

---

## 6. CPU-only 校验

`test_driveva_contract.py` 已运行通过（读 snapshot + 论文 PDF/abs，CPU only）：

```text
OK: DriveVA paper/code/license/B2D-mode check (CPU only).
  ECCV 2026; arXiv 2604.04198v2; paper CC BY-NC-ND 4.0 vs repo Apache-2.0
  Wan2.2-TI2V-5B; single front 832x480; NAVSIM PDMS 90.9; nuScenes 0.84m/0.06%
  B2D numbers are open-loop planning L2 1.33m/collision 1.79% on validation annotations
  code b2d_planning_metrics only L2/plan_obj_box_col; no closed-loop DS/SR
  paper 4 history/8 future/2 steps vs eval configs 5 history/10 or 8 future/3 steps
  not 6V/CARLA closed-loop; HF weights unverified; no weights/GPU/CARLA
```

事实文件：`repos/ad_models/driveva/FACTS.json`、`repo_audit.json`。

---

## 7. 证明了什么 / 没证明什么

### 证明

- ECCV 2026、arXiv 2604.04198v2、作者/单位、paper CC BY-NC-ND 4.0 与 repo Apache-2.0 冲突；
- Wan2.2-TI2V-5B、统一 DiT decoder、3D trajectory、832×480、NAVSIM PDMS 90.9、nuScenes 0.84m/0.06%；
- B2D 指标是开环 L2/collision（代码脚本与 metrics 模块无 closed-loop DS/SR）；
- eval 配置与论文 setup 的 history/future/steps 差异；
- repo 亦含 UNIVERSE；HF 权重未下载/未核。

### 没证明

- 本地模型加载/推理/显存/延迟；
- HF 权重 license/size/hash；
- 论文与代码配置差异的实际影响（需 GPU 复现）；
- S7 fixed-rig 6V 适配/坐标符号；
- CARLA/B2D 闭环或 S5 work-zone 表现。

---

## 8. 参考

- <https://arxiv.org/abs/2604.04198>
- <https://github.com/xiaomi-mlab/DriveVA>（commit `a6e6b225`）
- <https://huggingface.co/mengmengliu1998/DriveVA>（未访问/未下载）
- `repos/ad_models/driveva/{FACTS.json,SOURCE.md,ABSTRACT.md,repo_audit.json,README.md,configs/,scripts/,infer_bench2drive.py,b2d_planning_metrics.py}`
- `experiments/ad_models/test_driveva_contract.py`
