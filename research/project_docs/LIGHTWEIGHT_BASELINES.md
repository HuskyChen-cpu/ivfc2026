# IVFC 2026 轻量基线评估（比 AutoMoT 5.6B 更轻）

## 0. 边界与当前状态（先读这一段）

- **当前我们并没有在跑 AutoMoT 全量训练**。本机/工作站做的只是 AutoMoT 的**推理与数据流验证**（`model_smoke_test.py`、`--check-only`、闭环场景数据流报告）。因此“停掉全量训练”**不是当前动作**；真正要避免的是**继续在 AutoMoT 上投入大量训练时间/调参时间**。
- 本评估只新增 `docs/` 与 `tools/` 下的文件；不改框架代码、不 SSH 工作站、不启 Docker/systemd、不实际训练或仿真、不下载模型权重。
- 本文中的数字凡标“需实测”即公开资料未给出；不要拿 mock 自检的耗时当作模型延迟。

## 1. 推荐优先级（更新后）

| 优先级 | 方案 | 一句话理由 |
| --- | --- | --- |
| **P0** | **1.36M 紧凑控制策略**（JordyKieto） | 无 VLM、无微调、ONNX 现成、20 Hz 直出控制；最快让车动起来并验证闭环数据流 |
| **P1** | **Qwen 0.6B + 50 步 BC/GRPO 最小 VLA** | 只做接口验证，确认“图像+文本→动作工具调用→控制字典”链路；不追求完整驾驶 |
| **P2** | Latent TransFuser v6（LEAD / tfv6） | 传感器原生最匹配（camera+LiDAR+radar），但训练/数据/部署成本高，留作后续强基线 |
| **P3** | VLDrive（ReaFly，1.3B） | 比 7B VLM 轻、CARLA DS 有提升，但以相机/语言为主，与 IVFC 6V+5R+1L 不匹配 |
| **P4** | DriveVLA-RL | LoRA+闭环 RL 思路好，16.3 GB 显存仍属重型；RC 0.86→0.93 是训练后结果，试跑周期最长 |
| 后续可选 | VLA-RFT / SimpleVLA-RL | 仅登记为后续 RL 后训练候选，本轮不展开实现 |

---

## 2. P0：136 万参数紧凑控制策略（最高优先级）

### 2.1 公开地址（本轮**不下载**）

- 代码 / 论文 / 样本：<https://github.com/JordyKieto/carla-imitation-learning>
- 论文：<https://arxiv.org/abs/2609.17757>
- ONNX 与 Keras 权重：<https://huggingface.co/jordykieto/carla-imitation-learning>（文件 `policy.onnx` / `policy.keras`）
- 数据样本：<https://huggingface.co/datasets/jordykieto/carla-driving-demos>；仓库 `samples/` 含 60 帧（3 s）真实处理数据与 56 个窗口清单

### 2.2 参数量 / 显存 / 延迟

| 项目 | 数值 | 备注 |
| --- | --- | --- |
| 参数量 | **1,358,211（≈1.36M）** | 论文 Table/仓库 README 明确给出 |
| 权重大小 | ONNX 约 5–6 MB（按 1.36M×4 B 估算） | 需下载时确认；远小于 AutoMoT 13 GB |
| 显存 | 需实测；官方称 **CPU 推理即可** | 论文/README：“Driving inference runs fine on CPU” |
| 推理延迟 | 原生 **20 Hz**（CARLA `fixed_delta_seconds=0.05`）；单次 ONNX 延迟需实测 | 本仓库 mock 自检 20 帧约 27 ms（≈1.4 ms/帧），**仅为输入转换+mock 开销，非模型延迟** |

### 2.3 输入张量 / 归一化 / 输出（已从 README 与源码核实）

ONNX 输入名与形状（batch=1，全部 `float32`）：

| 输入名 | 形状 | 含义与归一化 |
| --- | --- | --- |
| `vision` | `(1,5,96,96,3)` | 前向 RGB，原 224×224 缩放到 96×96，**除以 255** → [0,1]；5 帧历史，间隔 0.05 s |
| `lidar` | `(1,5,64,64,1)` | LiDAR BEV 直方图： ego 系 `x∈[0,30] m, y∈[-10,10] m`，64×64，`H / (max(H)+1e-6)` 归一化 |
| `telemetry` | `(1,5,5)` | `[tanh(v/20), tanh(3.6v/72), tanh(|a|/5), tanh(v_f/20), tanh(v_l/20)]`；第 1、2 项**按原实现重复**；`v_f = vx cosψ + vy sinψ`，`v_l = -vx sinψ + vy cosψ`（CARLA 左手系，+y=右） |
| `waypoints` | `(1,5,25,3)` | 25 个车道中心点，间距 2 m；每点 `(x/d, y/d, min(d,50)/50)`，`d = sqrt(x²+y²)`；ego 系 |

输出：`controls (3,)` = **throttle [0,1]、brake [0,1]、steer [-1,1]**，推理后必须裁剪；再映射到 IVFC 控制字典
`{'throttle': float, 'brake': float, 'steer': float, 'reverse': False, 'hand_brake': False}`。
官方 ONNX 示例（来自 HF 模型卡，供 Step2 使用）：

```python
import numpy as np, onnxruntime as ort
session = ort.InferenceSession("policy.onnx")
feeds = {
    "vision":    np.zeros((1, 5, 96, 96, 3), np.float32),
    "lidar":     np.zeros((1, 5, 64, 64, 1), np.float32),
    "telemetry": np.zeros((1, 5, 5), np.float32),
    "waypoints": np.zeros((1, 5, 25, 3), np.float32),
}
throttle, brake, steer = session.run(["controls"], feeds)[0][0]
```

### 2.4 IVFC 6V+5R+1L 下用哪些传感器

| IVFC 通道 | 是否使用 | 处理方式 |
| --- | --- | --- |
| `front` 相机（6V 中的 1 路） | **用** | `ModelInput.rgb_sequence[-1]` → resize 96×96 → /255；保持 `IVFC_CAMERA_IDS=front`（本来就是默认值） |
| `front_left/front_right/rear/rear_left/rear_right` | **忽略** | 不解码、不进模型；`IVFC_CAMERA_IDS` 不要改成六路 |
| `lidar`（1L） | **用** | 直接用框架已算好的 `ModelInput.lidar_bev`（(1,256,256)），裁到 x∈[0,30]/y∈[-10,10] 再缩放为 64×64 并重新 max 归一化；不重新做点云直方图 |
| `radar_front/front_left/front_right/rear_left/rear_right`（5R） | **忽略** | 保持 `IVFC_RADAR_ALPHA=0`，框架默认跳过雷达 BEV（每步省几毫秒） |
| GPS / IMU / speedometer | **间接用** | 框架已融合进 `ModelInput.speed` 与 `ego_features(17,)`；从中还原 5 维遥测 |
| 导航路线 | **用** | `ModelInput.route_ego`（ego 系，35 点 @1 m）按弧长重采样成 25 点 @2 m，再编码 `(x/d,y/d,min(d,50)/50)` |

**已知不匹配（首轮可接受，但会影响控制质量）**

1. 原模型相机：90° FOV、装车 x=0.4 m/z=1.6 m、224²；IVFC `front` 有独立标定和裁剪，需 resize，会有畸变差。
2. 原 LiDAR：32 线、50 m、50k pts/s；IVFC LiDAR 60 m、200k pts/s，BEV  bin 值域不同（IVFC 每格 ≤0.2，已按 5 截断）。
3. 原 waypoints 来自 HD-map 车道图且用真值 ego 位姿；IVFC 用任务导航 dense route——是“路线”而非“车道中心”，路口行为可能不一致。
4. 原训练数据**没有**其他车辆/行人，且图像里有绿色调试 waypoint；IVFC 场景有交通参与者和不同天气，分布偏移明显。
5. 原位置编码是固定随机常量（Keras 构建时固化），不是可学习参数；复现时注意不要“修正”它。

### 2.5 与 IVFC 框架的适配工作量

- **最小改动路径**：新增一个 `DrivingBackend`（`load/infer/close`）返回 `TrajectoryPrediction`，工厂/策略/控制器全部复用；接口模板见 `tools/lightweight_adapter_template.py`。
- **需要新文件（需批准）**：把模板里的 `DirectControlAgent` 放进一个新入口文件（如 `agent_lightweight.py`），才能真正绕过 controller 的二次控制。
- 若只想零改框架：`MockLowParamBackend` 已能把控制量转成 `(6,2) traj + (20,2) route` 供 `AsyncPolicy` 使用，但**controller 会覆盖 steer**，只适合验证数据流/非零控制，不适合评价策略本身。
- 无需 VLM 微调、无需 LoRA/RL、无需下载 5.6B 权重。

### 2.6 LoRA / RL / 训练数据来源

- 发布 checkpoint 是 **行为克隆（BC）**：Huber(throttle)+Huber(brake)+MSE(steer)，Adam lr 3e-3。
- 无 LoRA；仓库 `drive.py` 有实验性 DAgger（`G` 键）与 reward-weighted RL（`J` 键）模式，**但没有发布对应的 RL 权重**。
- 数据：CARLA 0.9.16，Town01/Town02，448 段 autopilot 录制，236,882 个 5 帧窗口（≈3.3 h，20 Hz）；89.5% 直行、5.9% 左转、4.7% 右转。
- 闭环“数小时无碰撞、跨镇迁移”是作者**观察性结果**，不是日志化的 benchmark 指标；不要当作保证。

### 2.7 最小闭环试跑命令清单

见 `docs/LIGHTWEIGHT_TRY_PLAN.md`（Step1–Step3），命令均可复制；本轮**不执行**下载/Docker/仿真。

---

## 3. P1：Qwen 0.6B + 50 步最小可行 VLA 基线（次优先，仅接口验证）

- **公开原型**：TRL 示例 `examples/grpo_carla/carla_vlm.py`，模型 `Qwen/Qwen3-0.6B`（示例默认 `Qwen/Qwen3.5-0.8B`），`--max-steps 50`；OpenEnv 环境 Space `sergiopaniego/carla_env`，场景 `trolley_micro_escape_exists`。
  - 地址：<https://github.com/huggingface/trl/tree/main/examples/grpo_carla>；模型 <https://huggingface.co/sergiopaniego/Qwen3-0.6B-carla-trolley-escape>
  - 动作是**离散工具调用**：`observe` / `emergency_stop` / `lane_change(left|right)`；每次动作推进 10 个仿真 tick，奖励来自环境 `rubric_reward`。
  - 注意：公开 50 步 demo 是 **GRPO（在线 RL）**，不是严格 BC。若按“50 步行为克隆”做，改为从同一环境录 50 条 `(相机图+场景文本) → 工具调用` 轨迹，用 TRL `SFTTrainer` 跑 50 steps。
- **参数/显存/延迟**：0.6B 级；显存与延迟**需实测**（推理约数 GB 级；GRPO 训练需要 ≥2 个 CARLA Space 并发，远高于 1.36M 方案）。
- **传感器匹配**：仅前向相机 + 文本状态（速度 km/h、附近 actor 距离、碰撞标志），**不原生匹配 6V+5R+1L**；无 LiDAR/radar 通道。
- **数据来源**：OpenEnv CARLA Space 自动生成的紧急避让/待转弯场景（行人出现、必须急刹或变道），**不是 IVFC 场景数据**。
- **与 IVFC 适配**：把工具调用映射成控制字典：`emergency_stop → brake=1`；`lane_change(left) → steer=-0.6, throttle=0.2`（按 IVFC `steer>0=右` 反号）；`observe → 保持上一控制`。只需接口验证，不追求完整驾驶。
- **训练命令骨架**（需批准后才可运行，本轮不执行）：

```bash
# GRPO 原型（需 ≥2 个 CARLA Space；会联网，本轮不执行）
python examples/grpo_carla/carla_vlm.py \
  --model Qwen/Qwen3-0.6B \
  --env-urls https://server1.hf.space https://server2.hf.space \
  --max-steps 50
```

```bash
# 若改做 50 步 BC：把录制的 JSONL 用 SFTTrainer 跑 50 steps（骨架）
python - <<'PY'
from datasets import load_dataset
from transformers import AutoModelForCausalLM, AutoTokenizer
from trl import SFTConfig, SFTTrainer
ds = load_dataset('json', data_files='carla_emergency_demos.jsonl', split='train')
model = AutoModelForCausalLM.from_pretrained('Qwen/Qwen3-0.6B', dtype='bfloat16')
tok = AutoTokenizer.from_pretrained('Qwen/Qwen3-0.6B')
trainer = SFTTrainer(model=model, args=SFTConfig(max_steps=50, output_dir='./qwen06b_bc50'),
                     train_dataset=ds, processing_class=tok)
trainer.train()
PY
```

- **接口验证做法（不训练也可做）**：加载公开 checkpoint 或随机权重，对一张合成前视图 + 文本 prompt 生成一次工具调用，走 `policy_output_to_control` 的上位映射得到五字段控制字典；只检查“有输出、字段合法、不抛异常”。

---

## 4. P2：Latent TransFuser v6（LEAD / tfv6）

- 参数量/显存/延迟：ResNet34 版标注 **60M**（<https://huggingface.co/ln2697/tfv6>），RegNetY-032 full 版需实测；推理显存/延迟需实测；论文训练用 **4×L40S 约一周**。
- 传感器：**原生 camera + LiDAR + radar**，是四个方案里最接近 IVFC 6V+5R+1L 的；论文最佳配置为 140°/360° 相机 + LiDAR + 4 路雷达（每路 75 detections）。IVFC 有 6 相机 + 5 雷达 + 1 LiDAR，数量上够，但相机 FOV/数量、雷达_points 格式、坐标系（CARLA 左手系 vs NAVSIM ISO 8855，需翻 y 与 yaw）都要适配。
- LoRA/RL：纯模仿学习（LEAD 专家数据，73 h），无 LoRA/RL 后训练；数据 8,930 条路线 / 43 场景 / 12 镇（分支 `cvpr2026`）。
- 适配工作量：**高**（LEAD 数据格式、训练管线、坐标转换、Waymo/NAVSIM 变体），建议在 P0/P1 数据流稳定后再评估。
- 优先级理由：性能上限最高（Bench2Drive DS 95、Longest6 v2 DS 62），但“最快能试”不是它。

## 5. P3：VLDrive（ReaFly）

- 参数量：**1.3B**（TinyLLaMA/4 层 LLaMA*）；显存/延迟需实测。
- 传感器：视觉 token 为主（多相机 + LiDAR 数据出现在其 LMDrive 训练集中，但方法贡献是视觉剪枝/记忆/指令注意力），**不原生消费 5 路雷达**；6V+5R+1L 匹配度低。
- LoRA/RL：无；训练数据是 LMDrive 官方 64K 指令驾驶片段（8 个 CARLA 镇），语言 grounding。
- 效果：论文给出 tiny/short/long 距离 DS 相对提升 15.4%/16.8%/7.6%，LangAuto DS 43.8（TinyLLaMA 1.3B）。
- 适配工作量：中高（需要语言指令、CARLA Leaderboard 风格 agent，且不接 IVFC 轨迹/控制协议）。
- 优先级理由：比 7B VLM 轻、可后续做语言接地实验，但本轮目标“先让车动起来”不需要语言链。

## 6. P4：DriveVLA-RL

- 参数量：冻结 Impromptu-VLA 主干（约 7B 级，具体以论文为准）+ 少量 LoRA 参数；**显存 16.3 GB**（用户提供；公开 IEEE 摘要亦给出 RC 0.93、碰撞率 0.19）；推理延迟需实测。
- 传感器：VLA 主干以相机为主，**不原生匹配 6V+5R+1L**（雷达/LiDAR 需另接编码器）。
- LoRA/RL：**是**——冻结主干、只训 LoRA 的闭环 RL，这是它相对全量微调的优势；训练数据来源为 CARLA 闭环交互（论文/摘要未给出公开数据集名，需读全文确认）。
- 适配工作量：高（需要 Impromptu-VLA 权重、闭环 RL 环境、LoRA 训练栈；16.3 GB 已接近 AutoMoT 量级）。
- 效果：RC 0.86→0.93（用户提供），属于训练后结果，**不是下载即可用的权重**。
- 优先级理由：思路值得跟进，但本轮“最快能试、能验证数据流”不匹配；放在最后。
- 来源：<https://ieeexplore.ieee.org/document/11733571/>

## 7. 后续可选（本轮不展开）

- **VLA-RFT**、**SimpleVLA-RL**：作为 VLA 后训练/RL 候选登记；等 P0 数据流链路稳定、且获得预算后再单独评估。本轮不做实现、不列命令。

## 8. 参考链接

- 1.36M：<https://github.com/JordyKieto/carla-imitation-learning> · <https://arxiv.org/abs/2609.17757> · <https://huggingface.co/jordykieto/carla-imitation-learning>
- Qwen 0.6B / TRL：<https://github.com/huggingface/trl/tree/main/examples/grpo_carla> · <https://huggingface.co/sergiopaniego/Qwen3-0.6B-carla-trolley-escape>
- TFv6：<https://github.com/autonomousvision/lead>（分支 `cvpr2026`） · <https://huggingface.co/ln2697/tfv6> · <https://arxiv.org/abs/2512.20563>
- VLDrive：<https://github.com/ReaFly/VLDrive> · <https://arxiv.org/abs/2511.06256>
- DriveVLA-RL：<https://ieeexplore.ieee.org/document/11733571/>
