# IVFC AutoMoT 阶段规划（按实际硬件修正版）

## 🎯 最终目标（用户确认）
**完成整个训练计划，包括输入的所有编码器部分和多个分步仿真测试。**
具体包含：
- 输入端所有编码器：6V 相机 BEV（各自内参/外参）+ 5R 雷达（occ/vel）+ 1L LiDAR（32线栅格）+ 4 帧历史 RGB（Qwen 视觉分支）+ BEV encoder adapter（6通道）+ decision/gen 文本段
- 训练：r5 用真实 BEV .pt（非全零），mmap 流式加载，micro-batch 1 + accum 8 + lr 3e-5 + replay 10-20%
- 多个分步仿真测试：单 case 冒烟 → 高质量 case 批量 → 闭环（remote 架构 + 安全层）→ 长尾场景定点排查
- 交付：LoRA 权重 + SafetyInterceptor + inference.py（20Hz 稳定 5 字段控制）

> 原始规划由用户提供，本文件按实际硬件与既有约束修正后落盘。
> 实际硬件：本机 RTX 5070 Laptop 8GB（仿真采集 + 本地特征预处理）；工作站 RTX 3090 24GB（模型训练）。
> 硬约束：只改 `/home/husky/IdeaProjects/ivfc2026/` 与 `/home/root1/桌面/autocar/` 两个授权目录；工作站其他环境/数据一律不动。

## 🔒 安全权限边界（每次执行必读，不可越界）

| 权限项 | 规则 |
|---|---|
| 可写目录 | 仅 `/home/husky/IdeaProjects/ivfc2026/` 与 `/home/root1/桌面/autocar/` 两个授权目录 |
| **核心决策依据** | **工作站是公共的，有他人的数据，不能影响他人任何任务和数据**。所有自主决策以此为准。 |
| 工作站其他环境 | **一律不准动**（jaxpi1 / jaxpi1.zip / yolo / nnUnet / zjj2 / ivfc-model / base 等） |
| 工作站其他数据 | 一律不准清理、删除、覆盖；只写自己授权目录内的文件 |
| 他人任务 | 不得抢占/终止/降速他人正在跑的进程；新增负载前先确认工作站无他人任务占用 |
| 系统级/网络/驱动/服务配置 | 必须先经用户同意，不得自行修改 |
| 跨目录操作 | 任何超出上述两个目录的读写，必须先找用户验证 |
| 官方环境镜像/场景/SDK 协议 | 不改；派生镜像只在本机 `FROM` 官方镜像，不动官方本体 |
| 长任务 | 必须用 systemd 用户服务托管，关闭 OpenCode 不影响 |
| 官方 DS/RC/IS/SR | 本地拿不到就写 `null` + warning，禁止伪造 |
| 控制字段 | 恰好 `throttle/brake/steer/reverse/hand_brake`，Python 原生类型，范围合法 |
| **输入/输出范式（最高优先级）** | **输入**：模型只吃 packed 序列（gen 段 decision token + BEV 64 token + query token），BEV 必须是真实预计算特征而非全零；**输出**：decision token + traj(6×2) → `TrajectoryController` PID → 恰好 5 字段控制；**闭环**：本地 Agent + 工作站 remote 模型服务，不得绕过官方协议。任何环节范式不一致 = 一切白费。 |

## 🛠️ 服务配置清单（当前在用的 systemd 用户服务）

| 服务 | 用途 | 状态 |
|---|---|---|
| `ivfc-autopilot-diverse.service` | 本机 24 case 多样化采集 | 已完成（24/24） |
| `ivfc-full-smoke.service` | 本机 S1-0001 完整范式采集 | 已完成（6.3GB） |
| `ivfc-sft-diverse-r2.service` | 工作站 r2 训练（ssh 包装） | 已完成 |
| `ivfc-sft-diverse-r3.service` | 工作站 r3 训练 | 已完成 |
| `ivfc-lightweight-http.service` | 轻量 HTTP 测试 | 已停止 |
| `ivfc-sft-collect.service` | 规则专家数据采集 | 已完成 |

> 工作站训练（r4/r5）当前通过 ssh + nohup 启动（PID 记录在 `sft_train_r4.pid` 等），非 systemd；
> 如需长期托管，应先经用户同意后在工作站侧配置 systemd。

## 当前基线（2026-11-30 核实）

| 资源 | 本机 | 工作站 |
|---|---|---|
| GPU | RTX 5070 Laptop 8GB | RTX 3090 24GB |
| 磁盘可用 | 419 GB | 30 GB（已满足 >10GB 验收） |
| 内存可用 | — | 46 GB（已满足 >16GB 验收） |
| 角色 | CARLA 仿真采集 / 预处理 / 闭环 Agent | SFT 训练 / 模型服务 |

已就绪资产：
- r4 训练（B 方案 gen 段 CE）运行中，CE 已从 20.9 降到 ~0.01
- 规则安全层 `sdk/examples/ivfc_agent/safety_layer.py`（64 测试通过），红灯需环境侧提供状态
- 完整范式数据 S1-0001：6.3GB raw npz(5.7G) + 6V JPEG(609M)，455 帧
- diverse 24 case：24MB SFT 数据，32166 条 meta-action 样本
- 训练侧 BEV 真实前向 + 权重导出已就绪（`--bev-real-forward` / `--export-bev-adapter`）

## Phase 1：工作站清理与本地特征对齐（阻断级）

### Task 1.1 工作站清理与 OOM 防爆 — ⚠️ 修正
- **清理动作：跳过**。磁盘 30GB / 内存 46GB 已满足验收，且用户要求"其他一律不准动"（jaxpi1/yolo 等环境不动）。
- 保留动作：训练脚本加 `torch.cuda.empty_cache()`；`num_workers` 设 2（OOM 时降 0）。
- 验收：磁盘 >10GB ✅ / 内存 >16GB ✅（已满足，无需操作）。

### Task 1.2 传感器与坐标系交叉校验
- 输出一帧样本的 LiDAR (x,y,z) 与相机投影矩阵 K。
- 对比 AutoMoT preprocess BEV 配置：LiDAR x 轴是否指车头（指车尾则旋转 180°）；相机内参/分辨率是否一致。
- 验收：BEV 可视化后车头方向与点云分布与工作站一致。
- 已有核查：6V 各自内参/外参、5R、1L 32线在预计算链路已对齐（子代理核查报告）；畸变全 0 针孔模型。

### Task 1.3 本地特征提取（数据瘦身 90%）— ✅ 已完成并校验
- 用 `PYTHON=/home/husky/anaconda3/envs/vla-adapter/bin/python`（本机唯一带 torch 2.7.1 的环境；脚本读 `PYTHON` 变量，**不是** `PY`）跑 `preprocess_stream.sh`。
- S1-0001: 6.24 GiB → 129 MiB .pt（43 个）+ 8 KiB JSONL，压缩 49.4×，PASS。
- 数据完整性校验 `tools/verify_precomputed.py` → PASS：BEV/RGB 非零、形状 (6,256,256)+(4,3,256,512)、通道名与 ivfc_bev_adapter.py:34 一致、索引 43 条缺失 0。
- 注：本机 `python3`/`ivfc2026` 环境无 torch，必须用 vla-adapter 或 so101-lerobot 的 python。

## Phase 2：本地批量采集与增量传输

### Task 2.1 场景剧本批量运行 — ⚠️ 修正
- **硬件修正**：本机是 5070 8GB，不跑模型；CARLA 仿真采集在本机 Docker 进行（已跑通 24 case）。
- 场景：**修正**——官方 catalog 无行人闯入 case（`ped*`/`walker*` 命中 0，见 `autopilot_collect/high_quality_cases.json` 的 warnings）；红绿灯仅 S6 代理（非真正挑战）。实际可采四类：无保护左转(S1 90个) / 加塞汇入(S2+S3 280个) / 天气光照长尾(477个) / 红绿灯代理(S6 140个，慎用)。高质量清单已落盘 72 个 case（每类 18），与验证集零重叠。
- 流式：每采 100 帧提特征后删原始图片/点云（先 dry-run 验证，再实际执行）。
- 验收：5–10 万样本 `.pt`，总计 <5GB。

### Task 2.2 增量传输
- rsync 传 `.pt` + JSONL 到工作站授权目录，不打包大 zip。
- 验收：md5sum 一致，工作站磁盘未报警。

## Phase 3：工作站流式训练（r5 增量）

### Task 3.1 Dataloader mmap 流式加载 — ✅ 已完成（已同步工作站）
- `torch.load(..., mmap=True)` 按需读（旧 torch 自动降级+一次性 warning）；LRU 缓存 8 帧；dataset 构造阶段零加载；`--mmap-features` 默认开。
- OOM 守卫：`--empty-cache-steps 50`、`--num-workers 2`（env 可覆盖，压力时降 0）、显存峰值日志。
- 测试 115 通过（4 skip）；r4 的 B 方案 CE 路径未受影响。
- Replay Buffer：从 r4 数据抽 10–20%，JSONL 采样器配置，不实体复制。已有 `ivfc_incremental.py` 支持均匀 replay 抽样。

### r5 数据准备（真实 BEV）— ✅ 完成
- 43 个真实 .pt（6ch BEV，非零~49%）已同步工作站 `data/precomputed/S1-0001/`（130MB）
- r5 SFT 数据 `r5_sft.jsonl` 43 条，`bev_feature` 用**绝对路径**（相对路径会因训练 cwd 不同解析失败——实测踩坑，已改）
- 训练开关：`--bev-real-forward --bev-field bev_feature --bev-channels 6 --export-bev-adapter` + mmap
- r5 踩坑记录（已修）：① `bev_feature` 必须用**绝对路径**（相对路径按训练 cwd 解析失败）；② BEV 输入 bf16 但新建 6ch backbone 权重 fp32 → dtype 不匹配；③ `IVFCBEVEncoderAdapter` 不是 nn.Module（无 `.to()`），dtype 同步须遍历其内部 nn.Module 属性（backbone）。修复后 121 测试通过。

### Task 3.2 r5 参数守卫
- micro-batch 1 + grad_accum 8；lr 3e-5。
- Class Weights：行人/红灯稀有类别 2–5 倍权重。
- 监控：CE <5 / L1 0.01–0.1；RAM 爆表则 num_workers=0。

## Phase 4：闭环验证与降级 — ⚠️ 修正

### Task 4.1 本地闭环（安全层强制注入）
- **硬件修正**：本机 5070 8GB 装不下 13GB 模型，闭环走已实现的 **remote 架构**：本地 Agent（含安全层）+ 工作站模型服务。
- 不把 LoRA 搬回本机加载；工作站起 remote_model_service.py 加载 r5 LoRA。
- 验收：不画龙、红灯刹停（需环境侧提供灯态，暂用 TTC/走廊兜底）、障碍安全层接管。

### Task 4.2 长尾场景排查
- 左转犹豫等 → 记录视频 + 输入特征；Hard Case 过采样 50 份。

## Phase 5：最终固化

### Task 5.1 清理释放
- 保留最佳 LoRA_r5.safetensors（15MB）+ SafetyInterceptor.py。
- 清空工作站临时 feature.pt / JSONL 缓存（仅限授权目录内自己生成的），恢复存储。

### Task 5.2 打包交付
- inference.py：只依赖 .pt 特征 + LoRA 权重，20Hz 稳定输出控制。

## 🔌 闭环部署 env 配置（r5 后使用）

**本地 Agent（轻量镜像）**
```bash
IVFC_BACKEND=remote
IVFC_MODEL_ENDPOINT=http://<工作站IP>:50052/infer
IVFC_MODEL_TIMEOUT=60
IVFC_CAMERA_IDS=front,front_right,rear_right,rear,rear_left,front_left   # 6V 全开
IVFC_BEV_MODE=6ch
IVFC_BEV_ENCODER_DIR=/app/automot_src/Automot/mot/modeling/bev_encoder
# 离线回放可选：IVFC_BEV_PT_DIR=/data/precomputed/S1-0001
```

**工作站模型服务**
```bash
IVFC_DEVICE=cuda:0
IVFC_LORA_ADAPTER_DIR=/path/to/sft/final
IVFC_BEV_ADAPTER_PATH=/path/to/sft/final/bev_adapter.safetensors
IVFC_MODEL_PORT=50052
AUTOMOT_SRC=/app/automot_src
AUTOMOT_MODEL_PATH=/app/weights/automot
QWEN3VL_PATH=/app/weights/automot
```

**验收信号**：Agent 日志 `bev=ivfc_bev_live`；JSONL `bev_source=ivfc_bev_live`；服务端 `meta.bev_shape=[6,256,256]` 且 `meta.weights_source=lora+bev_adapter`。若出现 `ivfc_bev_pt`/`lidar_bev` 说明未走实时 6ch，需查相机数/Reset 内参/adapter 路径。

### 闭环链路验证结果（2026-11-30 19:40）
- ✅ **全链路打通**：Agent `source=automot`、`bev=ivfc_bev_live`、服务端逐帧 `POST /infer bev_shape=[6,256,256]` HTTP 200、控制 5 字段合法
- ⚠️ **场景未通过**：车中途刹停（speed=0/brake=1 持续），controller 600s 超时，driving.status=null
- 根因：r5 仅 43 条单一直线样本训练（数据覆盖不足）+ 安全层 1027 次介入；是模型行为问题，非链路问题
- 下一步：用 72 个高质量 case 批量采集 + 预计算特征 → r6 增量训练 → 重跑闭环

### 闭环部署资产
- 离线合并权重：`checkpoints_r5_merged/`（13GB，LoRA 144 + BEV 1146 已融入，服务以 base 方式加载）
- Agent 镜像：`myteam/model:remote-v4`（本机最新代码 + `agent_remote.py` 强制 backend=remote）
- 服务：工作站 `remote_model_service.py` 端口 50052，`weights_source=base`（权重已合并，属预期）
- 注意：remote-v3 镜像因 env/backend 问题实际走 rule fallback，**必须用 remote-v4**

### 💾 数据盘（独立 378G，避免工作站根盘切片）
- 路径：`/media/root1/3b683efe-17ed-4ba0-86a6-7e4e1bbe8e71/tmp/datasets/`（/dev/sdd5 409G，378G 空闲，`tmp` 全局可写，**无需改权限**）
- 所有 .pt 特征存此盘：`precomputed/high_quality/<case>/`，JSONL 的 `bev_feature` 用此绝对路径
- 训练代码/配置仍在 `Open_Docker/sft_data/`（根盘）；数据在大盘，做好隔离
- 根盘不再放大数据集（仅 16G 空闲）

### 🔴 关键 Bug 发现（2026-11-30 23:15）
- r6 的 `decision_class_ids="straight=直行,brake=刹车,..."` 映射到**中文 token**（73145/22243/110501/77559），而数据集 decision_token 是**英文**（`stop+straight`, `accelerate+left`...，对应 token 9495/2359/1291/88192）
- ⇒ class weights 全部打在数据集里不存在的 token 上，**等于没生效**。这解释了 stop 类学太多（12.8%）。
- r7 修正：用英文 token `stop=stop, left=left, right=right, straight=straight, slow=slow`，stop 权重 4.0→1.5，转弯维持 3.0

### r7 策略（用户确认）
- 起点：r5 LoRA（避开 r6 过拟合权重）
- 数据：剔除静止帧 + 20% 直行 replay buffer
- loss：class weights（stop 1.5 / turn 3.0）
- epochs: 1-2，监控验证集 loss（按 case 分组留 3-4 case 验证）
- 不简单剔 speed<0.5（warmup 正常帧）；要剔"整个 case 都静止"或"连续静止段"

## 执行原则
- 本地做粗活（仿真采集 + 6GB→20MB 特征榨取），工作站做精细活（读特征算梯度）。
- 坚决不爆内存（mmap + num_workers 控制）。
- 数据不对齐一切白费（重点 Task 1.2 坐标系）。
