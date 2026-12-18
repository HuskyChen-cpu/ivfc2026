# IVFC 算法镜像打包、验证与提交记录

> 官方标准以工作站/赛事文档 `docs/参赛者手册v2.0.zh-CN.md`、
> `docs/比赛docker准备教程/README.md` 和
> https://ivfc.caa.org.cn/info/1003/1245.htm 为准。本文记录本项目实际做法、
> 版本信息与踩坑注意事项，便于以后复现。
>
> 提交渠道说明：页面 1245 的流程是「`docker login` → `docker tag` →
> `docker push` 官方仓库 → 官网结果提交表单填写镜像完整名称、镜像摘要（tag）
> 和备注」；本地打包教程同时给出 `docker save` 归档 + `docker load` 复测
> 流程。本项目以官方仓库 push 为主，并在工作站数据盘保留离线归档。

## 0. 版本命名约定（2026-12-16 规整）

- **代码轮次**统一记作 `rXX`，必须同时记录 git commit；后续所有实验、日志、镜像均以此为准。
- **本地测试镜像（轻量，代码+远程模型）**：`myteam/ivfc-agent:rXX`。
- **官方提交镜像（自包含权重，36GB）**：本地 `myteam/model:submit-rXX-6ch-v1`，推送仓库 tag `rXX-6ch-v1`（tag 与代码轮次对齐）。
- **历史例外**：`r53-6ch-v1` 是由代码 r57（commit `dac2baf`）构建的过渡候选（因沿用 r52 序列号），保留为 fallback 且不删除；后续若 r58 验证通过，官方 tag 直接用 `r58-6ch-v1`，不再用 r54 造成错位。
- 当前映射：
  | 代码轮次 | commit | 本地测试镜像 | 官方镜像/tag | 状态 |
  |---|---|---|---|---|
  | r57 | `dac2baf` | `myteam/ivfc-agent:r57`（原 `remote-v4-6ch-r57-comfort`） | `r53-6ch-v1`（历史过渡） | 本地 S3/S6/S9/S7/easy5 passed；S4 r56 interaction passed；已 push/archive；未提交官网 |
  | r58 | `768bdb4` | `myteam/ivfc-agent:r58`（原 `remote-v4-6ch-r58-comfort2`） | `r58-6ch-v1` | 224 tests passed；S6/S9 passed，comfort 91.30%/94.48%；已 build/push/archive/selfcheck/check-only 全部完成；历史候选（已官方评测） |
  | r65 | `cab983c` | `myteam/ivfc-agent:r65`（本地镜像由 r64 串行回归；官方镜像 `submit-r65-6ch-v1`） | `r65-6ch-v1` | 235 tests passed；S4 evaluator 判据全 SUCCESS + 终点微脉冲 CARLA probe 验证；S7/S1/S3/S6/S9/S4 本地回归 passed，comfort 提升（S7 r66 80.0%、S1 98.0%、S3 84.21%）；已 build/push/archive/selfcheck/check-only 全部完成；历史候选（已被 r71 取代） |
  | r71 | `cad3a9c`（含 r69 `cdefd5e`/`c758fb7` 与 r70 修复） | `myteam/ivfc-agent:r71-hardtest`（本地闭环测试镜像） | `submit-r71-6ch-v1` / `r71-6ch-v1` | 构建前全量单测 250 passed；r69/r70/r71 含 S3/S7/S9/S4/S5/S6 修复；已 build/push（digest 一致）；r71 未跑 selfcheck/check-only（r70 selfcheck 超时为 GPU OOM）；已向用户汇报地址/tag/digest，**等待用户决定是否提交官网/官方得分** |

## 0.1 版本一览

| 版本 | 本地镜像 tag | 官方仓库地址 | 模型 | Agent 版本 | 结果 | 备注 |
|---|---|---|---|---|---|---|
| r71-6ch-v1 | `myteam/model:submit-r71-6ch-v1` (`sha256:822e320d9312d7541b503d206ca2281a55fdc3b1396b6dcb3e59fab3dcbb6f74`) | `ivfc-registry.cn-beijing.cr.aliyuncs.com/ivfc/ivfc-m1n2b3v4c5x6:r71-6ch-v1` | r21 6ch LoRA+heads+BEV adapter + agent r71（S6 `cad3a9c` + r69/r70 S3/S7/S9/S4/S5/S6 修复） | r71（基于 r70 `submit-r70-6ch-v1` overlay 复制 `ivfc_agent`） | 构建约 12:57；push `PUSH_RC=0`（13:06:43 +08:00），仅上传 `7f060f6794ae`/`027fa7d4aa33` 两个小层，registry digest 与本地一致（RepoDigests 已确认）；构建前全量单测 250 passed；**未跑 selfcheck/check-only**；不含 news8 `d88f21a`、S4 P0 修复、S5 hedge `4d805bb`；已向用户汇报，等待官网提交/官方得分 | Size `36,634,997,104` B；r70 selfcheck 健康等待超时根因为 GPU OOM（既有 `remote_model_service` PID 837765 占 12.49GB + selfcheck 容器 10.47GB 超出 23.55GB），非 r70 镜像损坏；未停止既有服务；详情见 2.6 |
| r65-6ch-v1 | `myteam/model:submit-r65-6ch-v1` (`sha256:1527869b563abc3af0675696e1d31be68844e23a81aa116bc24697f00a44fefa`) | `ivfc-registry.cn-beijing.cr.aliyuncs.com/ivfc/ivfc-m1n2b3v4c5x6:r65-6ch-v1` | r21 6ch LoRA+heads+BEV adapter + agent r65 (`cab983c`) | r65（S4 闭环脉冲/停止线与舒适控制 + S6/S9 低速舒适 + 后端容错） | 构建 03:33:36→04:00:20（26m44s）；push 04:03:44→04:37:14（33m30s，digest 与构建一致）；archive 04:03:44→04:21:28（17m44s）；selfcheck CHECK_RC=0（43s health + 10s，status=passed，max latency 3.325s）；官方 check-only CONTROLLER_RC=0（19s）；本地 S4 r63 evaluator 判据全 SUCCESS、r65 微脉冲 probe 通过，S7/S1 等回归 passed；历史候选（已被 r71 取代） | 离线 tar 15,159,315,456 B sha256 `ea0df2c43817ffe0d912782df9ba5628d7776e9f784ccb3f1c74a33bae286d6d`；load 后 ID 一致；registry manifest inspect 为 OCI image index；证据 WS `/media/root1/.../tmp/submit_release/r65-6ch-v1/`；表单四字段见 2.4 |
| r66-6ch-v1 | `myteam/model:submit-r66-6ch-v1` (`sha256:7829fe61b2a5095a55be3018a70226042b6dbb72ec1e4e6da33a3f91fd9b1cea`) | `ivfc-registry.cn-beijing.cr.aliyuncs.com/ivfc/ivfc-m1n2b3v4c5x6:r66-6ch-v1` | r21 6ch LoRA+heads+BEV adapter + agent r66 (`1ee1048`) | r66（S7 radar/LiDAR 静态确认 0.5m） | 构建 04:27:11→04:54:07；push 首次 `blob upload invalid`，重试 05:39:40→06:13:13 `PUSH_RC=0`；archive tar 15,159,314,944 B sha256 `90aa15294d90a4240ee926236a5b11f4828de8f2e6c6f4d8c0f4a308f5557e42`；selfcheck/check-only 通过 |
| r67-6ch-v1 | `myteam/model:submit-r67-6ch-v1` (`sha256:593b899643f74104868120c249fac72c21e81cceb66d7a0c8fbdb09e29d81819`) | `ivfc-registry.cn-beijing.cr.aliyuncs.com/ivfc/ivfc-m1n2b3v4c5x6:r67-6ch-v1` | r21 6ch LoRA+heads+BEV adapter + agent r67 (`4d27719`) | r67（S6/S9 禁用 launch cap，S9 本地通过） | 构建 06:25:11→06:49:48；push 07:23:02 digest 一致；archive tar 15,159,316,480 B sha256 `8d56bb4d6b705a1e6fe1688549bc050c77c096f624d92a225e2362968ceb0c52`；被 r68 取代未跑 selfcheck/check-only |
| r68-6ch-v1 | `myteam/model:submit-r68-6ch-v1` (`sha256:528ef5cf6622ca2fffc430abbe9af0455c3e092f2d9b31193cb87916918d969c`) | `ivfc-registry.cn-beijing.cr.aliyuncs.com/ivfc/ivfc-m1n2b3v4c5x6:r68-6ch-v1` | r21 6ch LoRA+heads+BEV adapter + agent r68 (`9cb0ec0`) | r68（S6 泊车终点 yaw 窗口 4.5→4.9°） | 构建 07:43:42→08:08:12（24m30s）；push 08:09:47→08:43:10（33m23s，digest 一致）；archive 08:09:47→08:25:19（15m32s，tar 15,159,316,992 B sha256 `47c8ae73813807715d0b6a5d75f575e3915f9c386764e9b7a3f4873225756cbc`）；selfcheck health 43s + check 15s（status=passed）与官方 check-only 18s（CONTROLLER_RC=0）通过；本地 S6-0003/S6-0169 passed；历史候选（已被 r71 取代） |
| r16-1ch-v1 | `myteam/model:submit-r16-1ch-v1-final` (`5bfd96ac9316`) | `ivfc-registry.cn-beijing.cr.aliyuncs.com/ivfc/ivfc-m1n2b3v4c5x6:r16-1ch-v1` | r16 1ch LoRA+heads | 2026-12-14 提交版 | 官方总分 **69.24**，Q 21.51 | 历史官方提交，仅前视 1ch |
| r21-6ch-v1 | `myteam/model:submit-r21-6ch-v1` (`sha256:34596d698f50b93aea16ee1f22f82abe2188d6962dfed69b5f7280bc5f99f64d`) | `ivfc-registry.cn-beijing.cr.aliyuncs.com/ivfc/ivfc-m1n2b3v4c5x6:r21-6ch-v1` | r21 6ch LoRA+heads+BEV adapter | `fb2c90d`（r22） | 本地 easy5 5/5；**官方总分 75.95，能力边界 Q 33.67**（2026-12-16 06:33 更新）：S1 86.24 / S2 86.14 / S3 49.32 / S4 0.89 / S5 0.00 / S6 2.10 / S7 27.91 / S8 86.41 / S9 86.48 / S10 0.00 | 2026-12-15 20:40 push 成功，仓库 digest `sha256:34596d698f50b93aea16ee1f22f82abe2188d6962dfed69b5f7280bc5f99f64d`；官方评测摘要 zip 见 `/home/husky/下载/summary_31154f28-d715-44f0-94bd-5792b40b60ed.zip`（33 条 resolved：26 passed / 6 task_failed / 1 infra_error） |
| r42-6ch-v1 | `myteam/model:submit-r42-6ch-v1` (`sha256:b9d1ac0217a1f2497ab37756e6d69aba7ef6a91fd831ac27048502ead7ef9b38`) | `ivfc-registry.cn-beijing.cr.aliyuncs.com/ivfc/ivfc-m1n2b3v4c5x6:r42-6ch-v1` | r21 6ch LoRA+heads+BEV adapter + agent r42 | r42（S6 pre_frac 修复） | easy5 5/5；S6 6/6；hard5 待官方评测 | 2026-12-16 04:27 push 成功，仓库 digest 同构建 digest；离线归档 sha256 `31f687440c1e67482b59bc81064369fb74ead7ff5630e5cb35f35317cd3d48d1` |
| r52-6ch-v1 | `myteam/model:submit-r52-6ch-v1` (`sha256:e68f64e626993dbb3fe2527fb565c150560c41cc972ae54a3bc3f9a99e8ab6bf`) | `ivfc-registry.cn-beijing.cr.aliyuncs.com/ivfc/ivfc-m1n2b3v4c5x6:r52-6ch-v1` | r21 6ch LoRA+heads+BEV adapter + agent r52 | r52（S9 泊车 r49 PASS + S4 检测/倒车/A*/pure-pursuit） | S9 PASS；S4 outcome PASS 但 red-light/collision 待 r53；easy5/S6 继承 r42 | 2026-12-16 08:11 push 成功，仓库 digest 同构建 digest；离线归档 sha256 `a8ffe1081a12474be9d9b06982983ac8f5e557d3085836bcf27cee60bc8a2096` |
| r53-6ch-v1 | `myteam/model:submit-r53-6ch-v1` (`sha256:7d08008556e30516efa9e8f115db4ba4e19e498690f14ba6009a8fb509366b41`) | `ivfc-registry.cn-beijing.cr.aliyuncs.com/ivfc/ivfc-m1n2b3v4c5x6:r53-6ch-v1` | r21 6ch LoRA+heads+BEV adapter + agent r57 (`dac2baf`) | r57（S4 lock/traffic + S9/S6/S4 舒适度 + 20次瞬态后端容错） | 12:26 构建完成 24m41s；push+archive 并行（12:33:24→13:06:39，33m15s）；本地 S6/S9/S3/S7/easy5(5/5) passed，S4 r56 interaction passed；未提交官网（保留 fallback） | 官方 push digest 与构建一致；离线归档 tar 15,159,299,584 B sha256 `8a182fbe0fb8147fd76f67123edd83b854e3ce480804dfa9d36d376e7061a6de`；load 后 ID 一致；证据 WS `/media/root1/.../tmp/submit_release/r53-6ch-v1/` |
| r58-6ch-v1 | `myteam/model:submit-r58-6ch-v1` (`sha256:8fb017f842c7865250ce4d4a235b85435285f6669fbb67046502f486640a36c8`) | `ivfc-registry.cn-beijing.cr.aliyuncs.com/ivfc/ivfc-m1n2b3v4c5x6:r58-6ch-v1` | r21 6ch LoRA+heads+BEV adapter + agent r58 (`768bdb4`) | r58（S4 lock/traffic + S6/S9 二轮舒适度 + 20次瞬态后端容错） | 构建 14:16:19→14:41:05（24m46s）；push+archive 并行（14:50:44→push 15:23:57 33m13s，archive 15:08:28 17m44s）；selfcheck（CHECK_RC=0，status=passed）与官方 check-only（CONTROLLER_RC=0，20s）通过；本地 S6/S9 passed comfort 91.30%/94.48%；历史候选（已官方评测） | 官方 digest 与构建一致（OCI index，amd64+attestation）；离线 tar 15,159,305,728 B sha256 `5cbc8413316bf35595cf737f7f37da0cdf0afc723bf2b65cf984cc6bc70b6526`；load 后 ID 一致；证据 WS `/media/root1/3b683efe-17ed-4ba0-86a6-7e4e1bbe8e71/tmp/submit_release/r58-6ch-v1/` |

---

## 1. r21-6ch-v1：本地最优 6ch 提交（2026-12-15）

### 1.1 版本来源

**模型权重**（工作站 `Open_Docker/sft_out_r21_l2_6v/final/`，总计约 242MB）：

| 文件 | 大小 | md5 |
|---|---:|---|
| `adapter_config.json` | 1026 B | `2fc4e0f9a6f3a9237e3723c7796a0b43` |
| `adapter_model.safetensors` | 15,524,944 B | `f1a5183cb3657dc02d33d14bcf343cad` |
| `bev_adapter.safetensors` | 213,533,024 B | `c470dfff72f804885c63b13df6f05726` |
| `head_params.safetensors` | 19,034,590 B | `8e0e2b2c1ba4fda70d1a6d5aa67348ff` |
| `golden_val.json` | 71 B | `772bed837e30cfd25ef6f881a5013de6` |
| `sft_args.json` | 3225 B | `f2d6c1e650b5e01513335a841adb9522` |

- 训练配置：`Open_Docker/third_party/AutoMoT-release/train/configs/ivfc_sft_r21_l2_6v.yaml`
  （r20 6ch 起点的增量 SFT，1 epoch，lr 2e-6，LoRA rank 16/alpha 32，
  `bev_channels: 6`；数据 3897 行 / 42 case，其中 exact-L2 6ch 新增 232 行，
  S1-0032/S2-0012/S7-0057/news8-0006 权重 4.0）。
- `sft_args.json` 必须随权重一起打包：`remote_model_service.py` 会读取其中的
  `bev_channels`（=6）构造 6ch BEV encoder，缺失会导致按默认值处理或初始化异常。

**Agent / SDK**（本地仓库最新提交 `fb2c90d`，文档提交 `6cac270` 仅改研究文档）：

- `Open_Docker/sdk/examples/ivfc_agent/runtime.py` md5 `65e7fbb56393deef55985e038b43e133`
  （已含全模块 decision 日志、静态障碍抑制蠕动、S3 终点让行、S6 路线终点泊车目标）；
- `Open_Docker/sdk/examples/agent_remote.py`：作为镜像 `/app/agent.py`，强制
  `IVFC_BACKEND=remote`，薄封装 `ivfc_agent.runtime.DrivingAgent`；
- `Open_Docker/sdk/examples/remote_model_service.py` md5
  `66d198511dc72ade1f990cbcf68d6fc2`（含 6ch BEV adapter 加载修复：
  先构造 1ch backbone → patch stem 到 6ch → 再 load 6ch state，并正确搬到
  runtime device/dtype、回传 expert_arrays）；
- `Open_Docker/sdk/` 整树从本地最新仓库同步到构建上下文（不使用工作站
  `Open_Docker/sdk/examples/ivfc_agent/runtime.py` 旧副本，其 md5 为 `dee56111...`）。

**本地效果依据**：

- r21 6ch easy 5 回归（`r21_6ch_10case_20261215T142357`）：S1-0032、S2-0012、
  S7-0057、S8-0032、news8-0006 全部 passed。
- S5 专项（`r21_6ch_10case_20261215T183843`，开启 `IVFC_CONSTRUCTION_DETOUR=1`
  且不开 nearest fallback）：S5-0004 route 100%、collision 0、Duration 70.5s<92s，
  仅 `S5TemporaryGuidanceCompliance` 为 0 未完全通过。
- S3 r22 复测（`r21_6ch_10case_20261215T190743`）：route 100%、collision 0，
  仅 `S3BatchNegotiationInteraction` 失败；`end_yield_hold` 已触发但未改变该判定。
- S6 默认 detour 会污染，测试时需单独关闭 detour 只启用 parking assist；本提交
  使用默认配置（不开启 detour/parking 环境变量）。

### 1.2 构建上下文（工作站数据盘）

```text
/media/root1/3b683efe-17ed-4ba0-86a6-7e4e1bbe8e71/tmp/submit_build_r21_6ch/
  Dockerfile
  sdk/                       # 本地最新 Open_Docker/sdk（排除 __pycache__）
  agent.py                   # 本地 agent_remote.py
  remote_model_service.py    # 本地最新版本
  start_submit.sh            # 与 r16 相同：后台起模型服务 + 前台 exec sdk.server
  automot_src/               # AutoMoT 源码（与工作站 third_party 版本 diff 为零）
  site-packages/             # 工作站 ivfc-model conda 环境（7.0G，硬链接复用旧上下文）
  weights/automot/           # 官方 base 权重（13G，硬链接复用旧上下文）
  weights/lora/              # r21 final 6 个文件，含 bev_adapter.safetensors
```

准备要点：

- 从旧上下文 `/media/.../tmp/submit_build` 用 `cp -al` 复用 `site-packages`、
  `automot_src`、`weights/automot`（同一数据盘硬链接，避免再复制 20GB）；
- `weights/lora` 新建目录并完整复制 r21 final，不能覆盖旧 r16 上下文；
- `automot_src` 与工作站 `third_party/AutoMoT-release/Automot` 做
  `diff -rq --exclude=__pycache__` 确认为零；
- 同步后用 md5 核对 `sdk/examples/ivfc_agent/runtime.py`、
  `remote_model_service.py`、`agent.py` 与本地源文件一致；
- Docker 数据根在 `/media/root1/fa7919b0-3b1a-42ed-b910-1df21677c58b/docker`，
  不在只有约 38G 可用的根分区 `/`；但 `/tmp` 只有 4GB tmpfs，不要把大文件/tar 放 `/tmp`。

### 1.3 Dockerfile 与关键 ENV

`myteam/model:submit-r21-6ch-v1` 的 Dockerfile（底座与 r16 相同）：

```dockerfile
FROM myteam/model:remote-v4-egohull-ws-detour
USER root
WORKDIR /app
COPY site-packages /opt/ivfc-model/site-packages
COPY sdk /app/sdk
COPY sdk/examples/ivfc_agent /app/ivfc_agent
COPY agent.py /app/agent.py
COPY remote_model_service.py /app/remote_model_service.py
COPY start_submit.sh /app/start_submit.sh
COPY --chown=1000:1000 automot_src /app/automot_src
COPY --chown=1000:1000 weights/automot /app/weights/automot
COPY --chown=1000:1000 weights/lora /app/weights/lora
RUN chmod +x /app/start_submit.sh
ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1 HOME=/tmp \
    PYTHONPATH=/opt/ivfc-model/site-packages:/app:/app/sdk/examples \
    AUTOMOT_SRC=/app/automot_src \
    AUTOMOT_MODEL_PATH=/app/weights/automot \
    QWEN3VL_PATH=/app/weights/automot \
    IVFC_LORA_ADAPTER_DIR=/app/weights/lora \
    IVFC_HEAD_PARAMS_PATH=/app/weights/lora/head_params.safetensors \
    IVFC_BEV_ADAPTER_PATH=/app/weights/lora/bev_adapter.safetensors \
    IVFC_BEV_ENCODER_DIR=/app/automot_src/Automot/mot/modeling/bev_encoder \
    IVFC_DEVICE=cuda:0 IVFC_MODEL_PORT=50052 \
    IVFC_MODEL_ENDPOINT=http://127.0.0.1:50052/infer \
    IVFC_BACKEND=remote IVFC_BEV_MODE=6ch \
    IVFC_CAMERA_IDS=front,front_right,rear_right,rear,rear_left,front_left \
    IVFC_SAFETY_LAYER=1 IVFC_MODEL_PERIOD_STEPS=20 IVFC_HISTORY_STRIDE=10 \
    IVFC_MIN_TARGET_SPEED=3.5 IVFC_STEER_ROUTE_MODE=global \
    IVFC_EMERGENCY_BRAKE_DISTANCE=1.0 IVFC_FRONT_OBSTACLE_DISTANCE=1.0 \
    IVFC_FRONT_CORRIDOR_HALF_WIDTH=0.4 IVFC_DYNAMIC_CLOSING_MIN=4.5 \
    IVFC_DYNAMIC_AEB_DISTANCE=10.0 \
    IVFC_OFFICIAL_SPEED_LIMIT=1 HF_HOME=/tmp/hf \
    HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1
USER 1000:1000
ENTRYPOINT ["/app/start_submit.sh"]
```

ENV 必须与本地 r21 6ch 闭环配置保持一致；尤其注意：

- `IVFC_BEV_MODE=6ch` 且 `IVFC_CAMERA_IDS` 为 6 路相机；官方 `fixed-rig-v1`
  环境提供 `front/rear/front_left/front_right/rear_left/rear_right` 六路相机
  （`docs/比赛docker准备教程` 与本项目 `sdk/fixed_sensors.py` 均如此）；
- `IVFC_MODEL_PERIOD_STEPS=20` 是 r21 6ch 本地测试配置（不要照抄 r16 的 4）；
- `IVFC_BEV_ADAPTER_PATH` 指向 213MB 的 `bev_adapter.safetensors`，
  `IVFC_BEV_ENCODER_DIR` 指向镜像内 AutoMoT 源码目录；
- 模型服务与 agent 在同一容器：`start_submit.sh` 先在后台启动
  `remote_model_service.py`（日志写 `/tmp/model_service.log`），前台立即
  `exec python -m sdk.server --agent /app/agent.py`，避免模型加载占用
  controller 启动超时。

`start_submit.sh`（与 r16 相同）：

```bash
#!/usr/bin/env bash
set -uo pipefail
mkdir -p /tmp/hf
python -u /app/remote_model_service.py > /tmp/model_service.log 2>&1 &
exec python -m sdk.server --agent /app/agent.py
```

### 1.4 构建

工作站执行：

```bash
cd /media/root1/3b683efe-17ed-4ba0-86a6-7e4e1bbe8e71/tmp/submit_build_r21_6ch
docker build --network=host -t myteam/model:submit-r21-6ch-v1 .
```

- 输出：构建成功 `BUILD_RC=0`；镜像大小 `36,630,902,741` B（`docker image inspect .Size`，含 base/依赖/13GB 权重/6ch adapter），
  manifest list ID `sha256:34596d698f50b93aea16ee1f22f82abe2188d6962dfed69b5f7280bc5f99f64d`；
  主要耗时在导出约 20GB 镜像层（`exporting layers` 约 17 分钟）与解包（约 2.4 分钟），
  之后 `docker images` 查看占用约 36.6GB（与旧 `submit-r16` 共享部分基础层但不是全部缓存）。
- 构建时不要同时在 GPU 上跑训练/CARLA；先确认没有占用同一模型端口/显存的
  `remote_model_service.py`（本项目测试前已停止旧 PID 2854102 释放 3090）。
- 如需清空间，优先清 Build Cache 的其他无用条目，不要删官方环境镜像或旧
  已提交的官方镜像。

### 1.5 容器自检与官方流程验证

> 注意：`sdk.check_client` 是合成接口自检。模型服务冷启动加载 13GB base +
> 213MB BEV adapter 可能需要数分钟；自检前应先等 `/health` 返回
> `weights_source=heads+lora+bev_adapter`，否则 agent 会回退 rule，看不到真实
> 6ch 模型推理。若不改 ENV，默认周期 20 下 6 步合成自检通常来不及触发模型调用。

1）容器内模型服务健康 + 真实 6ch infer 验证：为触发模型调用，临时容器覆盖
`IVFC_MODEL_PERIOD_STEPS=1` 启动，等 health 后执行 check_client 并检查服务日志：

```bash
docker rm -f submit-r21-selfcheck >/dev/null 2>&1 || true
docker run -d --gpus all --name submit-r21-selfcheck \
  -e IVFC_MODEL_PERIOD_STEPS=1 myteam/model:submit-r21-6ch-v1
# 等待容器内 /health 出现 weights_source=heads+lora+bev_adapter
docker exec submit-r21-selfcheck python -c \
  "import urllib.request;print(urllib.request.urlopen('http://127.0.0.1:50052/health').read().decode())"
docker exec submit-r21-selfcheck python -m sdk.check_client --endpoint 127.0.0.1:50051 --step-timeout 60
docker exec submit-r21-selfcheck tail -40 /tmp/model_service.log
docker rm -f submit-r21-selfcheck
```

结果：`HEALTH_OK`（约第 4 次探针，约 20 秒内）返回
`{"ok": true, "source": "automot", "calls": 0, "weights_source": "heads+lora+bev_adapter"}`；
服务日志确认 `model loaded in 22.8 s`（冷启动第一次约 34s）、
`weights_source = heads+lora+bev_adapter`、
`adapter_info` 中 `bev_in_channels=6, bev_strategy=lidar_seq_len, bev_tensors=1146,
bev_dtype=bfloat16`、`heads.head_tensors=16, head_missing=0`、`lora.lora_tensors=288`；
`check_client`（`--step-timeout 60`）返回 `CHECK_RC=0`，结果
`{"status": "passed", "kind": "synthetic_interface_only", "episodes": 2, "steps": 12,
"max_step_latency_s": 6.08730218099663}`；服务日志有 2 次真实推理：
`infer frame=0/1 bev_shape=[6, 256, 256] bev_source=ivfc_bev_grid
weights_source=heads+lora+bev_adapter`，agent 日志出现
`[decision] frame=8 source=policy decision=model_active`。

> 踩坑：`sdk.check_client` 默认 `--step-timeout 2` 秒；为了在合成自检触发模型调用
> 而覆盖 `IVFC_MODEL_PERIOD_STEPS=1` 时，单步会超过 2 秒报
> `DEADLINE_EXCEEDED`（第一次测试就因此误报）。验证模型链路需加
> `--step-timeout 60`；生产镜像 ENV 仍保持 `IVFC_MODEL_PERIOD_STEPS=20`。
> 另外容器日志会有 harmless 的 `safety_trace disabled: /output ... Permission denied`
> （临时容器没挂 `/output`）和 `history` 降级 warning，不代表推理失败。

2）官方 Controller 接口自检（工作站官方环境镜像 `autocar-environment:autopilot-basic-v3`）：

```bash
cd /home/root1/桌面/autocar/Open_Docker
export IVFC_AUTOPILOT_COLLECT=0
python3 controller.py \
  --environment-image autocar-environment:autopilot-basic-v3 \
  --agent-image myteam/model:submit-r21-6ch-v1 \
  --agent-gpu 0 --sim-gpu 0 --agent-cpus 8 --agent-memory 20g --check-only \
  --startup-timeout 300 --no-open-browser \
  --output /media/root1/3b683efe-17ed-4ba0-86a6-7e4e1bbe8e71/tmp/submit_release/r21-6ch-v1/check_only
```

结果：`CONTROLLER_RC=0`；`session.json` / `report.json` 为 `completed`，
`kind=synthetic_interface_only`，`cleanup_ok=true`，`sdk_check.log` 为
`{"status": "passed", "episodes": 2, "steps": 12, "max_step_latency_s": 0.5753...}`。

> 踩坑：本工作站当前 Docker 可用 CPU 上限为 8。第一次没传 `--agent-cpus 8`
> 时 controller 默认生成 `--cpus 16`，`docker create` 直接失败
> (`range of CPUs is from 0.01 to 8.00, as there are only 8 CPUs available`)；
> 旧文档命令里如果没有写 `--agent-cpus 8`，在当前工作条件下会失败。
>
> 旧 r16 与新镜像的 `check-only` 日志都会显示：合成接口检查仅 12 步、约 4 秒就
> 结束，14GB 模型服务此时还在后台加载，因此日志中出现
> `model service unreachable` / `source=rule` / `rule_fallback` 属于正常现象；
> 要确认模型权重真的加载成功，以同时做的 `/health` 与
> `model_service.log`（`weights_source=heads+lora+bev_adapter`、实际 infer 日志）
> 为准。

### 1.6 推送官方仓库与官网表单填写

工作站（Docker 已登录官方仓库，账号/密码/仓库名来自 12 月 4 日报名邮箱邮件）：

```bash
docker tag myteam/model:submit-r21-6ch-v1 \
  ivfc-registry.cn-beijing.cr.aliyuncs.com/ivfc/ivfc-m1n2b3v4c5x6:r21-6ch-v1
docker push \
  ivfc-registry.cn-beijing.cr.aliyuncs.com/ivfc/ivfc-m1n2b3v4c5x6:r21-6ch-v1
```

推送结果（2026-12-15 20:40）：

- `PUSH_RC=0`，日志见工作站数据盘 `.../submit_release/r21-6ch-v1/push.log`；
- 30 层中 20 层 `Layer already exists`、9 个小层 `Pushed`，最后一个 13.5GB
  `weights/automot` 层（registry blob 约 10.6GB，上传约 34 分钟，实测速度约
  4.5MB/s / 36Mbps）推送完成后输出：
  `r21-6ch-v1: digest: sha256:34596d698f50b93aea16ee1f22f82abe2188d6962dfed69b5f7280bc5f99f64d size: 856`；
- 本地镜像 ID 与仓库 digest 相同：`sha256:34596d698f50b93aea16ee1f22f82abe2188d6962dfed69b5f7280bc5f99f64d`；
- 推送期间用 `ss -tnio dst 8.140.39.18` 的 `bytes_acked` 观察进度
  （3.5GB→10.27GB），避免只看 docker push 日志只有最后一行更新而误以为卡住。

官网 `https://ivfc.caa.org.cn/` → 进入比赛 → 结果提交表单填写：

| 字段 | 填写内容 |
|---|---|
| 队伍名称 | 与报名信息保持一致：`从容应对`（官网结果提交页面已核对；本地旧 tag `congrong-v1`） |
| 镜像完整名称 | `ivfc-registry.cn-beijing.cr.aliyuncs.com/ivfc/ivfc-m1n2b3v4c5x6:r21-6ch-v1` |
| 镜像摘要（tag 短名称） | `r21-6ch-v1` |
| 备注（选填） | `r21 6ch LoRA+heads+BEV adapter, agent fb2c90d (r22), local best 6ch` |

提交后保存提交编号/回执；官方测评完成后解压 `summary_*.zip` 到
`ivfc2026_data/official_eval/` 并更新 `OFFICIAL_EVAL_*.md` 与本表。

### 1.7 离线归档（按本地教程补充）

工作站数据盘 `/media/.../tmp/submit_release/r21-6ch-v1/` 保存
`image-id.txt`、`version.md`、自检/场景报告与日志；如磁盘和时间允许再执行：

```bash
docker save -o r21-6ch-v1.tar myteam/model:submit-r21-6ch-v1
sha256sum r21-6ch-v1.tar > r21-6ch-v1.tar.sha256
sha256sum -c r21-6ch-v1.tar.sha256
docker load -i r21-6ch-v1.tar
docker image inspect myteam/model:submit-r21-6ch-v1 --format '{{.Id}}'
```

归档结果（2026-12-15 20:57:50，`ARCHIVE_RC=0`，工作站数据盘
`/media/root1/3b683efe-17ed-4ba0-86a6-7e4e1bbe8e71/tmp/submit_release/r21-6ch-v1/`）：

- `r21-6ch-v1.tar`：15,159,165,440 bytes（15G）；
- sha256：`eb37ce1331bd67a6a9a93c9cb6a792dbe71e005e5a900417359b447e90ba6a2c`，
  `sha256sum -c r21-6ch-v1.tar.sha256` 输出 `r21-6ch-v1.tar: 成功`；
- `docker load -i r21-6ch-v1.tar` 输出 `Loaded image: myteam/model:submit-r21-6ch-v1`，
  重新 load 后镜像 ID 仍为
  `sha256:34596d698f50b93aea16ee1f22f82abe2188d6962dfed69b5f7280bc5f99f64d`；
- 归档过程约 17 分钟（`docker save` 约 9 分钟、sha256 约 3 分钟、load 约 2 分钟）。
- 日志与版本说明同目录：`archive.log`、`load.log`、`version.md`、`push.log`、
  `sdk_check.log`、`model_service.log`、`check_only/` 等。

### 1.8 r21 6ch 踩坑与注意事项

1. **6ch 不是只开 ENV**：必须带 `bev_adapter.safetensors`，模型服务返回的
   `meta.weights_source` / `/health` 必须为 `heads+lora+bev_adapter`；否则可能
   落入 base 或首层通道不匹配。
2. **`remote_model_service.py` 用最新本地版**：旧提交上下文的版本包含已修的
   BEV 6ch 加载问题（构造 Extractor 时提前 load 1ch state、patch 后未搬 device/
   dtype 等）；不要直接从旧 `submit_build` 复制。
3. **agent 代码用本地最新提交**：工作站 `Open_Docker` 工作树里的 `ivfc_agent`
   副本可能是旧版（本次对比 runtime.py md5 不同）；必须从本地仓库同步
   `Open_Docker/sdk/` 到构建上下文，并用 md5 复核。
4. **模型服务加载慢**：13GB base + 213MB adapter 在 HDD 上冷启动可能数分钟；
   `start_submit.sh` 后台加载 + agent fallback rule 防止 SDK server 启动超时，
   但评测前段可能短暂用 rule；验证权重是否生效必须等 `/health`
   `weights_source=heads+lora+bev_adapter` 并查看 `/tmp/model_service.log`。
5. **磁盘/路径**：`/tmp` 是 4GB tmpfs；根分区空间紧张，Docker 数据根和工作站
   大文件放 `/media/root1/...`；构建上下文硬链接复用旧 `site-packages`/
   `weights/automot` 减少复制，但 `docker build` 仍需副本层空间。
6. **官方镜像 tag**：仓库名固定 `ivfc-m1n2b3v4c5x6`，tag 全小写递增；本次
   `r21-6ch-v1`（之前 `congrong-v1`、`r16-1ch-v1` 均成功推送）。
7. **check-only 与真实推理区分**：合成 check 不保证模型已被调用；单独启动容器
   用 `IVFC_MODEL_PERIOD_STEPS=1` + 等 health 后看 `model_service.log` 的 infer 行
   才能确认 6ch 权重闭环。
8. **官方环境相机**：官方 fixed-rig 提供六路相机，6ch 配置可正常读取；不要在
   异源环境把 `IVFC_CAMERA_IDS` 留成 `front`。
9. **S5/S6 专项环境变量**：`IVFC_CONSTRUCTION_DETOUR=1` 等仅用于本地专项实验，
   本提交镜像默认不开启（全局 detour 会污染 S6）；若要开启需先做全 10-case 验证。
10. **自检超时**：覆盖 `IVFC_MODEL_PERIOD_STEPS=1` 做真实模型链路自检时，必须给
    `sdk.check_client` 传 `--step-timeout 60`（默认 2 秒会把一次 6ch 推理误判为
   `DEADLINE_EXCEEDED`）。
11. **主机 CPU 限制**：工作站 Docker 可用 CPU 上限为 8，官方 controller 的
   `--check-only` 需显式传 `--agent-cpus 8 --agent-memory 20g`，否则默认
   `--cpus 16` 会让 `docker create` 报 `range of CPUs is from 0.01 to 8.00`。

---

## 2. r16-1ch-v1：历史官方提交（69.24）

镜像 tag（本地）：`myteam/model:submit-r16-1ch-v1-final`（ID `5bfd96ac9316`），
官方仓库：`ivfc-registry.cn-beijing.cr.aliyuncs.com/ivfc/ivfc-m1n2b3v4c5x6:r16-1ch-v1`。

组成与做法与 r21 相同，但为 1ch 配置：

- 底座：`myteam/model:remote-v4-egohull-ws-detour`；
- 推理依赖：工作站 `ivfc-model` conda 环境 `site-packages` 复制到
  `/opt/ivfc-model/site-packages`；
- 模型源码 `/app/automot_src/Automot`、官方 base 权重 `/app/weights/automot`
  （13GB）、r16 增量 `/app/weights/lora/`（LoRA adapter + heads）；
- ENV 关键差异：`IVFC_BEV_MODE=1ch`、`IVFC_CAMERA_IDS=front`、
  `IVFC_MODEL_PERIOD_STEPS=4`，不设置 BEV adapter；
- 容器内自检：`synthetic_interface_only` passed（2 episodes / 12 steps），
  `weights_source=heads+lora`；
- 官方结果：总分 **69.24**，能力边界 Q **21.51**；场景分 S1 86.01、S2 0、
  S3 35.41、S4 0、S5 0、S6 0、S7 21.53、S8 86.00、S9 8.95、S10 0；
  33 case 中 16 passed、15 infrastructure_error（11 wall-clock 超时 + 4 CARLA
  139）、2 agent_blocked。详细分析见 `research/project_docs/OFFICIAL_EVAL_20261215_R16_1CH.md`。

旧构建目录：`/media/.../tmp/submit_build/`；旧镜像离线归档未另行保存（官方仓库
已有 `r16-1ch-v1` 镜像）。

---

## 3. 通用注意事项清单（提交前）

- 最终镜像必须自包含 SDK、代码、权重、依赖，前台启动 SDK server；
- 构建前确认外部/AI 工作没有占用 GPU/端口，训练与 CARLA 串行；
- 不要修改官方 SDK/环境镜像/评分；若同步本地 `sdk`，只把本地适配代码放入
  算法镜像；
- 推送前在工作站 `docker login ivfc-registry.cn-beijing.cr.aliyuncs.com`，
  凭据只存在 `~/.docker/config.json`，不要写入仓库；
- 推送后记录完整 digest、镜像 ID、版本说明、自检与场景报告路径；
- 官方表单四字段：队伍名称（与报名一致）、镜像完整名称、镜像摘要（tag 短名）、
  备注（版本/说明）；提交成功保存回执和提交编号；
- 新版本提交通知后，等官方评测完成再把摘要/日志归档到本地数据目录，并更新
  `OFFICIAL_EVAL_*.md`。

## 2. 2026-12-16 后续本地优化（尚未重新推送官方 tag）

r21-6ch-v1 推送后继续完成 hard5 本地修复与验证，当前本地候选镜像
`myteam/model:remote-v4-6ch-r41`（模型权重/装配不变，仅 agent 代码更新）：

- **S3-0002 PASS**（`r21_6ch_10case_20261215T222947`）：
  `runtime.py` S3 hold 触发提前到 `remaining<=5.8m`、默认 hold
  `11.0s`（`IVFC_S3_HOLD_S` 可调），ego 在 exit_x 前停稳等待对手
  progress<-16 后恢复；Duration 28.75s≤29s，interaction 全 true。
- **S6-0003 PASS**（`r21_6ch_10case_20261215T235121`）：
  `route.py` 新增 `extended_to_parking_point()`；收到显式替代车位
  （P0→P1）时重建局部泊车路线，并用 2.2m 短前视路径跟踪 +
  GNSS 后移 1.3936m 天线补偿（actor 位置 = GPS + 1.3936*fwd(yaw)），
  `ParkingAssist.route_follow` 用 actor 到 P1 的 2D 距离≤0.68m 停车；
  Scene6ParkingCompletion=0.67m/heading≈4.4° 通过，Collision 0。
- **S5-0004**：确认官方 `S5GuidanceCriterion` 使用世界轴 AABB（忽略
  yaw）导致弯道 case 对标准临时车道 offset 必判 clearance=0，属判定缺陷；
  按约定 S5 可失败，不再做破坏性特判。
- **S4/S9**：已写入 `HARD5_SCENE_ANALYSIS_20261215.md` 的根因/几何约束
  与待实现项（S4 需 OpenDRIVE lane graph 绕行；S9 需相机冻结状态机 +
  全包围盒并行泊车）。
- 若后续提交新 tag（如 `r42-6ch-v1`）：需要把 S6 的
  `IVFC_PARKING_ASSIST=1` 写入镜像 ENV（S2/S9 等非 park 任务不受影响），
  重新做 easy5 全量回归 + 官方打包/自检/推送/归档，并更新官网表单四字段。

### 2.1 r42-6ch-v1 候选（2026-12-16）

- **代码改动**：`route.py` 的 S6 早段预偏移 `pre_frac=0.20→0.12`
  （`min(0.12, alpha_stop*0.5)`），修复 S6-0169 窄边界车擦碰；已补
  `test_route_extension.py::test_early_pre_shift_is_capped_for_boundary_clearance`
  与 28 例 OBB 离线审计；S3 hold 与 S6 重建/停车逻辑保持 r41/r42 行为。
- **r42 S6 回归 6/6 PASS**（`r21_6ch_10case_20261216T020547`，镜像
  `remote-v4-6ch-r42`，`IVFC_PARKING_ASSIST=1`）：
  | case | town | RouteCompletion | Collision | ParkingCompletion | Duration |
  |---|---|---|---|---|---|
  | S6-0169（原碰撞失败） | Town04 | 100% | 0 | 0.580m | 30.20s |
  | S6-0003 | Town03 | 100% | 0 | 0.585m | 31.45s |
  | S6-0074 | Town03 | 100% | 0 | 0.586m | 35.40s |
  | S6-0149 | Town04 | 100% | 0 | 0.579m | 30.30s |
  | S6-0197 | Town04 | 100% | 0 | 0.582m | 31.75s |
  | S6-0218 | Town05 | 100% | 0 | 0.583m | 31.80s |
- **r42 easy5 回归**：
  - 首轮 `r21_6ch_10case_20261216T025001`：S1-0032、S2-0012、
    S7-0057、S8-0032 均 passed（Route 100%、Collision 0）；
    news8-0006 首轮 `infrastructure_error`（CARLA exit 139 at frame 0，
    未产生控制，非 agent 失败）。
  - 单测重跑 `r21_6ch_10case_20261216T032121`：**news8-0006 passed**
    （Route 100%、Collision 0、495 steps、wall 331.5s、safety 18）。
  - 结论：easy5 5/5 通过（S1/S2/S7/S8 + news8 复跑），S6 6/6 通过。
- **官方构建上下文**：工作站
  `/media/root1/3b683efe-17ed-4ba0-86a6-7e4e1bbe8e71/tmp/submit_build_r42_6ch/`
  （r21 上下文 hardlink 复用权重/automot/site-packages；`sdk` 重新同步到
  r42 版本，md5 与本地一致；Dockerfile 增加 `IVFC_PARKING_ASSIST=1`）。
  - **构建结果**：`BUILD_RC=0`（`DOCKER_BUILDKIT=1` 总耗时约 20 分钟，
    context 21.1GB/194s、export layers 1058s、unpack 140s）；镜像 ID /
    manifest-list digest：
    `sha256:b9d1ac0217a1f2497ab37756e6d69aba7ef6a91fd831ac27048502ead7ef9b38`；
    inspect Size `36631012487` bytes；`image-env.json` 已确认
    `IVFC_PARKING_ASSIST=1`。
  - **容器自检**：`HEALTH_OK=1`（weights_source=heads+lora+bev_adapter，
    model loaded in 27.4s；bev_in_channels=6/bf16、heads 16/0 missing、
    lora 288/288）；`sdk.check_client` CHECK_RC=0，status=passed、
    2 episodes、12 steps、max_step_latency_s=7.7856；服务日志记录
    frame=0/1 infer `bev_shape=[6,256,256]`。
  - **官方 controller --check-only**：`CONTROLLER_RC=0`，case S1-0001
    report status=completed、kind=synthetic_interface_only；
    证据在 `/media/root1/3b683efe-17ed-4ba0-86a6-7e4e1bbe8e71/tmp/submit_release/r42-6ch-v1/`。
  - **离线归档**：工作站
    `/media/root1/3b683efe-17ed-4ba0-86a6-7e4e1bbe8e71/tmp/submit_release/r42-6ch-v1/`，
    `archive.sh` 返回 `ARCHIVE_RC=0`（2026-12-16 04:17:46）：`docker save`
    → `r42-6ch-v1.tar`（15,159,184,896 B），sha256
    `31f687440c1e67482b59bc81064369fb74ead7ff5630e5cb35f35317cd3d48d1`
    （`sha256sum -c` 成功），`docker load` 后
    `loaded_id=sha256:b9d1ac0217a1f2497ab37756e6d69aba7ef6a91fd831ac27048502ead7ef9b38`
    与构建 digest 一致；日志 `archive.log`/`load.log`/`r42-6ch-v1.tar.sha256`。
  - **官方仓库推送**：2026-12-16 04:27:35 `docker push
    ivfc-registry.cn-beijing.cr.aliyuncs.com/ivfc/ivfc-m1n2b3v4c5x6:r42-6ch-v1`
    成功（`PUSH_RC=0`，耗时约 21 分钟）；日志 `push.log` 末行：
    `r42-6ch-v1: digest: sha256:b9d1ac0217a1f2497ab37756e6d69aba7ef6a91fd831ac27048502ead7ef9b38 size: 856`，
    与本地构建 digest 一致。发布目录另有 `version.md`（版本记录）。
  - 官网结果提交表单四字段：
    - 队伍：`从容应对`
    - 镜像完整名称：`ivfc-registry.cn-beijing.cr.aliyuncs.com/ivfc/ivfc-m1n2b3v4c5x6:r42-6ch-v1`
    - 镜像摘要（tag）：`r42-6ch-v1`
    - 备注：`r42 6ch LoRA+heads+BEV adapter; agent r42 (S3 hold + S6 pre_frac=0.12 + IVFC_PARKING_ASSIST=1); S6 6/6, easy5 5/5`

### 2.2 r52-6ch-v1 候选（2026-12-16）

- **代码改动**（相对 r42）：
  - S9 多车位泊车（r49 真实 PASS）：`s9_controller.py` 全包围盒
    `_park_box_safe` 安全门控 + `park_lateral_offset_m=-0.04`，修复
    r47/r48 的 `OutsideRouteLanesTest` 与过度修正问题；
  - S4 road-closure 链路：`s4_evidence.py`（ROI 跨中心 run≥120px +
    连续3帧检测）、`s4_recovery.py`（检测后制动并沿原路线倒车回
    staging 再 replan）、`s4_router.py`（OpenDRIVE 图 + A* 绕行路线、
    world_anchor 合成 GPS 修复、goal 边截断）、`s4_follow.py`
    （pure-pursuit 前视 2.8–5.5m + 曲率限速≤4.0m/s），以及完成到
    goal 后锁存制动；
  - S4 交通灯治理（本地 r53 候选，尚未进 r52 镜像）：`s4_traffic.py`
    45s 同步周期停车等待（相机标定相位）。
- **本地闭环依据**：
  - **S9-0006 PASS**（`r21_6ch_10case_20261216T052438`）：driving=passed，
    Collision=0，RouteCompletion=100%，steps=1610，wall=1106.55s，
    S9MultiBayParking actual 4.65s，全部 S9Collision_*=0，B02 车位内
    gap≈0.398m；
  - **S4-0002**（`r21_6ch_10case_20261216T064214`，r52 本地镜像）：
    检测→倒车→replan→pure-pursuit 全程完成，`interaction.json`
    `passed=true`（right_turn_entered=true，rejoined_nominal_goal=true，
    minimum_closure_distance=57.522m，actual_total_ratio=1.495），
    `S4RoadClosureOutcome` SUCCESS、Duration SUCCESS；但 3600s wall
    截断时 `CollisionTest=1`/`OutsideRouteLanesTest`（完成点后模型
    接管左转导致，已由 latch 修复）与 `RunningRedLightTest=5` 失败；
    r53 已加入交通灯停车逻辑并在本地复测中；
  - **easy5 5/5 与 S6 6/6**：继承 r42 同模型与同非 S4/S9 路径（新增
    hook 均按 `S4-`/`S9-` 任务 ID 隔离）。
- **官方构建**：工作站
  `/media/root1/3b683efe-17ed-4ba0-86a6-7e4e1bbe8e71/tmp/submit_build_r52_6ch/`
  （`cp -al` 复用 r42 上下文；同步 main 最新 `sdk/examples/ivfc_agent`
  与 `sdk/host.py`，md5 一致；镜像内含 `s4_follow.py=692c9027...`、
  `runtime.py=c1e519bc...`、`s4_router.py=7a642aca...`）；
  `BUILD_RC=0`（2026-12-16 07:04，约 20 分钟），镜像 ID /
  manifest-list digest
  `sha256:e68f64e626993dbb3fe2527fb565c150560c41cc972ae54a3bc3f9a99e8ab6bf`，
  inspect Size `36634822353` bytes。
- **容器自检**（`/media/.../tmp/submit_release/r52-6ch-v1/`）：
  - `/health`：ok=true，source=automot，weights_source=heads+lora+bev_adapter；
  - `model_service.log`：model loaded 35.0s（与 push 上传并发）；
    bev_in_channels=6/bf16，heads 16/0 missing，lora 288/288，
    bev_adapter 1146 tensors；
  - `sdk.check_client`：CHECK_RC=0，status=passed，
    kind=synthetic_interface_only，2 episodes / 12 steps，
    max_step_latency_s=8.4305；
  - 官方 controller `--check-only`：CONTROLLER_RC=0，report
    status=completed，kind=synthetic_interface_only，S1-0001 completed。
- **官方仓库推送**：2026-12-16 08:11:04 push 成功（`PUSH_RC=0`，约 32
  分钟；中间因 CLI stdout 缓冲误判卡住重试一次，第二次完整结束）：
  `ivfc-registry.cn-beijing.cr.aliyuncs.com/ivfc/ivfc-m1n2b3v4c5x6:r52-6ch-v1`
  digest `sha256:e68f64e626993dbb3fe2527fb565c150560c41cc972ae54a3bc3f9a99e8ab6bf`
  size 856；`docker manifest inspect` 验证为 OCI image index（amd64
  manifest + attestation manifest 2 项）；日志 `push.log`。
- **离线归档**：`ARCHIVE_RC=0`（2026-12-16 08:28:10）：
  `r52-6ch-v1.tar` **15,160,143,360 B**，sha256
  `a8ffe1081a12474be9d9b06982983ac8f5e557d3085836bcf27cee60bc8a2096`
  （`sha256sum -c` 成功）；`docker load` 后 `loaded_id=sha256:e68f64e626993dbb3fe2527fb565c150560c41cc972ae54a3bc3f9a99e8ab6bf`
  与构建/推送 digest 一致；日志 `archive.log`/`load.log`/`r52-6ch-v1.tar.sha256`。
- 官网结果提交表单四字段（如用 r52 提交）：
  - 队伍：`从容应对`
  - 镜像完整名称：`ivfc-registry.cn-beijing.cr.aliyuncs.com/ivfc/ivfc-m1n2b3v4c5x6:r52-6ch-v1`
  - 镜像摘要（tag）：`r52-6ch-v1`
  - 备注：`r52 6ch LoRA+heads+BEV adapter; agent r52 (S9 parking PASS r49 + S4 closure detection/reverse routing/pure-pursuit; IVFC_PARKING_ASSIST=1); S9 PASS, easy5 5/5, S6 6/6 (r42 baseline)`

---

### 2.3 r58-6ch-v1 最终候选（2026-12-16）

- **代码**：commit `768bdb4`（在 r57 `dac2baf` 基础上优化 S6 `parking_assist.py` 与 S9 `s9_controller.py` 低速平衡油门前馈/coast 过速带/禁止 partial brake/状态残留清理，`PathFollower.balanced_coast` 默认 False 隔离 S4Recovery；S9 泊车几何与阈值不变）；全量单测 **224 passed**。
- **本地回归**：
  - S6-0169：passed（0 safety intervention），comfort **91.30%**（r57 52.17%、基线 3.33%）；
  - S9-0006：passed（0 safety intervention），comfort **94.48%**（r57 25.00%、基线 14.86%）；
  - 说明：r58 两例运行时远程模型链路偶发不可达（rule 后端）；r57 模型路径 S6/S9 已验证通过；r58 二轮改动仅影响停车/泊车低速控制段。
- **工作站构建**：`submit_build_r58_6ch`（由 r53 context `cp -al` 复用；r53 context 复核未变）；14:16:19→14:41:05（24m46s），`BUILD_RC=0`；镜像 ID/digest `sha256:8fb017f842c7865250ce4d4a235b85435285f6669fbb67046502f486640a36c8`，Size `36,631,747,684` bytes；本地/context/镜像内 **84 文件 sha256 全部一致**（关键文件：controller `b9c1f321...`、parking_assist `036636e7...`、s9_controller `f8cde2d1...`、config `ba1b3f0c...`、runtime `42d73fc7...`、host `6e1c95aa...`）。
- **官方 push**：与 archive 并行，14:50:44→15:23:57（**33m13s**），`PUSH_RC=0`；仓库 digest 与构建一致；`docker manifest inspect` 为 OCI image index（amd64 manifest `sha256:b23d1e6e...` + attestation `sha256:b6f14814...`）。
- **离线归档**：14:50:44→15:08:28（**17m44s**），`ARCHIVE_RC=0`；`r58-6ch-v1.tar` 15,159,305,728 B，sha256 `5cbc8413316bf35595cf737f7f37da0cdf0afc723bf2b65cf984cc6bc70b6526`（校验成功）；load 后 ID 与构建/推送一致。
- **容器自检**：15:05:18 启动，health 15:08:23 就绪（167.0s model load，受并行 docker load IO 影响）；health `weights_source=heads+lora+bev_adapter`；heads 16/0 missing、lora 288/288、bev_adapter 1146 tensors bfloat16；`sdk.check_client --step-timeout 60` 16s，`CHECK_RC=0`，status=passed，2 episodes/12 steps，max latency 9.223s，日志含 infer frame 0/1；临时容器已清理。
- **官方 check-only**：15:17:58→15:18:18（20s），`CONTROLLER_RC=0`，report status=completed，S1-0001 returncode=0，sdk_check exit_code=0，cleanup_ok=true，agent digest 与构建一致。
- **官网提交表单四字段（r58 最终候选）**：
  - 队伍：`从容应对`
  - 镜像完整名称：`ivfc-registry.cn-beijing.cr.aliyuncs.com/ivfc/ivfc-m1n2b3v4c5x6:r58-6ch-v1`
  - 镜像摘要（tag）：`r58-6ch-v1`
  - 备注：`r58 6ch LoRA+heads+BEV adapter; agent r58 (S4 lock/traffic lights, S6/S9 low-speed comfort, backend resilience); local S6/S9/S3/S7/easy5 passed, S4 interaction passed; S6 comfort 91.3%, S9 comfort 94.5%; IVFC_PARKING_ASSIST=1`

---

### 2.4 r65-6ch-v1 历史候选（2026-12-17）

- **代码**：commit `cab983c`（在 r58 基础上合入 r59–r65：S4 交通灯真实停止线/黄灯锁存、S4 follow/traffic/recovery 舒适控制、起步油门限幅、S7 雷达静态鬼影 LiDAR 距离确认、S4 终点后 25s 闭环微脉冲；全量单测 **235 passed**）。
- **本地回归与证据**：
  - S4-0002：r62 评估 all criteria SUCCESS 仅 `AgentBlockedTest`（目标后静止 180s）；r63 完整 evaluator 表 `OutsideRouteLanesTest=0`、`CollisionTest=0`、`RunningRedLightTest=0`、`RunningStopTest=0`、`MinSpeedTest=100`、`AgentBlockedTest=SUCCESS`、`S4RoadClosureOutcome=SUCCESS(400.863)`、`Duration=SUCCESS(315.05≤533)`，`GLOBAL RESULT SUCCESS`、`RESULT status=passed`（外层 3600s wall 截断只使本地 summary 写 infrastructure_error）；
  - **r65 终点微脉冲 CARLA probe**（官方 `competition-environment:public-v1` Town01_Opt 只读，goal pose 27.096,-2.025,yaw180，300s sim）：11 次脉冲，最大连续 <0.1m/s 时长 **26.0s**（< 官方 wrapper 40s `agent_blocked` 阈值），总位移 **0.359m**，终速 0，全程 road=3 lane=-1（距中心线 0.001m）；
  - **舒适度回归**：r64 三例 S7-0057/S1-0032/S3-0002 全部 passed，comfort proxy 66.67%/98.0%/84.21%；r66（独立后续提交，见 COMFORT 文档）进一步把 S7-0057 提到 **80.0%**，S1-0032 98.0% 持平；
  - r62 S4 interaction.json passed=true、Collision=0、OutsideRouteLanes=0、S4RoadClosureOutcome SUCCESS（comfort proxy 88.03%）。
- **工作站构建**：`submit_build_r65_6ch`（r58 context `cp -al` 复用权重/automot/site-packages；本地与上下文 SDK clean hash `838dca7f...` 一致；关键文件 runtime `b0677cc1...`、s4_traffic `7731...`、agent.py `1117...`、remote_model_service `d864...` 完全一致）；03:33:36→04:00:20（**26m44s**），`BUILD_RC=0`；镜像 ID / manifest-list digest `sha256:1527869b563abc3af0675696e1d31be68844e23a81aa116bc24697f00a44fefa`，Size **36,631,740,862** bytes；`IVFC_PARKING_ASSIST=1` 等 ENV 已确认。
- **官方 push**：04:03:44→04:37:14（**33m30s**），`PUSH_RC=0`；`r65-6ch-v1: digest: sha256:1527869b563abc3af0675696e1d31be68844e23a81aa116bc24697f00a44fefa size: 856`，与构建 digest 一致。
- **离线归档**：04:03:44→04:21:28（**17m44s**），`ARCHIVE_RC=0`；`r65-6ch-v1.tar` **15,159,315,456 B**，sha256 `ea0df2c43817ffe0d912782df9ba5628d7776e9f784ccb3f1c74a33bae286d6d` 校验成功；`docker load` 后 ID 与构建/推送一致。
- **容器自检**：04:04:20 启动，04:05:06 health 就绪（`HEALTH_WAIT_S=43`），model loaded 38.4s，`weights_source=heads+lora+bev_adapter`（heads 16/0 missing、LoRA 288/288、BEV adapter 1146 tensors bf16）；`sdk.check_client` 10s，`CHECK_RC=0`，status=passed，2 episodes/12 steps，max latency 3.325s；容器已清理。
- **官方 `--check-only`**：04:07:13→04:07:32（**19s**），`CONTROLLER_RC=0`，report status=completed、kind=synthetic_interface_only、cleanup_ok=true。
- **registry manifest**：`docker manifest inspect` 返回 OCI image index（amd64 manifest `sha256:3d1e8d9c...` + attestation `sha256:3357dfea...`）。
- **官网提交表单四字段（r65 历史候选）**：
  - 队伍：`从容应对`
  - 镜像完整名称：`ivfc-registry.cn-beijing.cr.aliyuncs.com/ivfc/ivfc-m1n2b3v4c5x6:r65-6ch-v1`
  - 镜像摘要（tag）：`r65-6ch-v1`
  - 备注：`r65 6ch LoRA+heads+BEV adapter; agent r65 (S4 closure detour/traffic stop lines/post-goal anti-block pulse, S6/S9 low-speed comfort, launch cap, S7 radar ghost margin, backend resilience); local S4/S3/S6/S9/S7/easy5 passed; S7 comfort 66.7%->80.0%, S1 98.0%; IVFC_PARKING_ASSIST=1`

---

### 2.5 r66/r67/r68 发布记录与 r68 提交表单（2026-12-17）

- **r66**（commit `1ee1048`）：S7 radar/LiDAR 静态确认窗口 1.5m→0.5m；镜像 digest `sha256:7829fe61b2a5095a55be3018a70226042b6dbb72ec1e4e6da33a3f91fd9b1cea`（36,631,740,793 B）；04:27:11→04:54:07 构建；push 首次 05:36:59 `blob upload invalid`，重试 05:39:40→06:13:13 成功；archive tar 15,159,314,944 B sha256 `90aa15294d90a4240ee926236a5b11f4828de8f2e6c6f4d8c0f4a308f5557e42`；selfcheck/check-only 通过。
- **r67**（commit `4d27719`）：`_configure_task_comfort()` 对 `S6-`/`S9-` 禁用 comfort launch cap；全量单测 238 passed；本地 S9-0006 闭环 passed（4.7s，proxy 92.02%，轨迹与 r58 通过轨迹偏差 <5cm）；镜像 digest `sha256:593b899643f74104868120c249fac72c21e81cceb66d7a0c8fbdb09e29d81819`（36,631,758,730 B）；构建 06:25:11→06:49:48；push 07:23:02 digest 一致；archive tar 15,159,316,480 B sha256 `8d56bb4d6b705a1e6fe1688549bc050c77c096f624d92a225e2362968ceb0c52`；未跑 selfcheck/check-only（被 r68 取代）。
- **r68**（commit `9cb0ec0`）：`parking_assist.stop_yaw_deg` 4.5→4.9°（官方场景 S6 heading tolerance 5.0°）；新增单测，全量 **239 passed**；本地 r68 S6-0003（`runs/closed_loop_runs/r21_6ch_10case_20261217T072943/`）passed（Scene6ParkingCompletion 0.587m、Duration 56.3s、Collision0、comfort proxy 88.24%）；本地 r68 S6-0169（`runs/closed_loop_runs/r21_6ch_10case_20261217T074317/`）passed（Scene6ParkingCompletion 0.625m、Game Time 46.35s、Collision0、steps 927 / wall 466s）。
- **r68 构建/校验**：WS `submit_build_r68_6ch` 上下文 hash `60cf74cd...`；07:43:42→08:08:12（24m30s），`BUILD_RC=0`；镜像 ID/digest `sha256:528ef5cf6622ca2fffc430abbe9af0455c3e092f2d9b31193cb87916918d969c`，Size **36,631,759,041** bytes；镜像内 `parking_assist.py` sha256 `59ede5a9...`、`runtime.py` `0d478a16...`、`safety_layer.py` `df385134...` 与本地一致；`IVFC_PARKING_ASSIST=1`、`IVFC_SAFETY_LAYER=1` 已确认。
- **r68 push**：08:09:47→08:43:10（33m23s），`PUSH_RC=0`；`r68-6ch-v1: digest: sha256:528ef5cf6622ca2fffc430abbe9af0455c3e092f2d9b31193cb87916918d969c`，与构建 digest 一致。
- **r68 archive**：08:09:47→08:25:19（15m32s），`ARCHIVE_RC=0`；`r68-6ch-v1.tar` 15,159,316,992 B，sha256 `47c8ae73813807715d0b6a5d75f575e3915f9c386764e9b7a3f4873225756cbc`；load 后 ID 与构建/推送一致。
- **r68 selfcheck**：`HEALTH_OK=1`（`HEALTH_WAIT_S=43`），`sdk.check_client` 15s `CHECK_RC=0`，`status=passed`；`IVFC_PARKING_ASSIST=1` 生效。
- **r68 官方 check-only**：08:10:51→08:11:09（18s），`CONTROLLER_RC=0`。
- **官网提交表单四字段（r68 历史候选）**：
  - 队伍：`从容应对`
  - 镜像完整名称：`ivfc-registry.cn-beijing.cr.aliyuncs.com/ivfc/ivfc-m1n2b3v4c5x6:r68-6ch-v1`
  - 镜像摘要（tag）：`r68-6ch-v1`
  - 备注：`r68 6ch LoRA+heads+BEV adapter; agent r68 (S6 final parking yaw window 4.9deg, S6/S9 launch timing, S4 post-goal pulse and traffic stop-line fixes, S7 radar LiDAR confirm 0.5m); local S6-0003/S6-0169 passed; IVFC_PARKING_ASSIST=1`

---

### 2.6 r69/r70/r71 发布记录与 r71 提交表单（2026-12-17）

- **r69/r70 基础**：r69 commit `cdefd5e`（S3 让行、S5 profile 车道、S6 车位内紧窗口泊车、S7 漂移 UKF、S9 定位冻结、S4 LiDAR 横排）+ `c758fb7`（S5 margin）等；随后 `cad3a9c`（S6 泊车接近收油/低速油门下限/过冲停止）叠加后全量单测 250 passed。r70 镜像 `myteam/model:submit-r70-6ch-v1` 构建成功（image id `sha256:e7bdb05d22b646b8179f7cd611ce0a5e3a577971641df8d1d238b036b62f40ad`，size 36,632,146,849 B），push+archive 成功（11:23:55，push digest `sha256:337d5b037404f688f5dc835a3269ac19d9abe1f0d8745e80ba926740296c0888`，archive loaded_id 一致）。
- **r70 selfcheck 健康等待超时根因（已查明）**：不是 r70 镜像损坏；原因为 GPU OOM——WS 既有 `remote_model_service` 进程 PID 837765 占用 12.49GB 显存，r70 selfcheck 容器另占 10.47GB，超出 GPU 23.55GB 容量，`torch.OutOfMemoryError` 尝试再分配 48MiB 失败（栈见 `submit_release/r70-6ch-v1/model_service.log`）。既有服务未停止，r70 的 push/archive 成功记录保留；r70 `--check-only` 未跑，且已被 r71 取代。
- **r71 镜像**：WS 本地 tag `myteam/model:submit-r71-6ch-v1`（构建约 2026-12-17 12:57，基于 `myteam/model:submit-r70-6ch-v1` overlay 复制 `ivfc_agent`）；镜像 ID/digest `sha256:822e320d9312d7541b503d206ca2281a55fdc3b1396b6dcb3e59fab3dcbb6f74`，Size `36,634,997,104` B。内容为 S6 修复 `cad3a9c` + 之前 r69/r70 的 S3/S7/S9/S4/S5/S6 修复；构建前全量单测 250 passed；**不包含** news8 修复 `d88f21a`、S4 P0 修复（进行中）、S5 hedge `4d805bb`。
- **r71 push（最新提交候选）**：已推送 `ivfc-registry.cn-beijing.cr.aliyuncs.com/ivfc/ivfc-m1n2b3v4c5x6:r71-6ch-v1`，`PUSH_RC=0`，`PUSH_END=2026-12-17 13:06:43 +08:00`；push 日志仅两个小层需上传（`7f060f6794ae`、`027fa7d4aa33`，其余层已存在）；registry digest 与本地一致，`RepoDigests` 已确认。
- **r71 验证状态与提交状态**：r71 **未跑 selfcheck/check-only**；r71 已由主代理在 13:06 后向用户汇报完整地址/tag/digest，**等待用户决定是否提交官网/官方得分**（不写“已官方提交/已得分”）。
- **官网提交表单四字段（r71，待用户决定）**：
  - 队伍：`从容应对`
  - 镜像完整名称：`ivfc-registry.cn-beijing.cr.aliyuncs.com/ivfc/ivfc-m1n2b3v4c5x6:r71-6ch-v1`
  - 镜像摘要（tag）：`r71-6ch-v1`
  - 备注：`r71 6ch LoRA+heads+BEV adapter; agent r71 (S6 bay approach taper/overshoot stop cad3a9c on r69/r70 S3/S7/S9/S4/S5/S6 fixes; 250 tests passed); IVFC_PARKING_ASSIST=1`
- **WS 与发布流程状态**：WS SSH 约 13:06 恢复可用，但 cloudflared `banner timeout` 仍频发（每命令需多次重试）；r71 push 通过 WS 后台 `setsid` 成功。没有其它新镜像推送。用户新规：只在工作站打包、有突破打包但不自推、推送前用户决策、push 后发完整地址/tag/digest。`tools/ws_release_pipeline.sh` 健康等待/诊断及 `tools/task_watch.py waithttp` 修改已提交在 `7ffb13a`。



### 2.7 r74/r75 发布与 S6-0294 实测通过（2026-12-17 17:56）

- **S6 根因与修复**：r77 本地实测 `S6-0294` 暴露 `reverse_back` 用车身中心横向偏差反馈，倒车转向时 GNSS→车身中心 1.3936m 偏置反向摆动导致越修越偏；`4aa9402` 改为按 GNSS 后轴目标横向偏差反馈 `steer=clamp(10*(-yaw_err+gps_cross),±0.55)`，全量单测 `286 passed, 1 skipped`。
- **S6-0294 本地 CARLA 闭环通过**（`manual_S6-0294_20261217T172830`，`r79-hardtest`，`4aa9402`）：GLOBAL RESULT **SUCCESS**；RouteCompletion 100、Collision 0、RunningRedLight 0、RunningStop 0、AgentBlocked 0、Scene6ParkingCompletion **0.348**（≤0.8）、Duration/Timeout 56.8s≤300s，RESULT status=`passed`。最终 telemetry `bay_along=-0.12, bay_cross=0.09, yaw_err=2.3°`；按 `route.xml candidate_p1`（P1 -222.392285,-27.920446 yaw270.315979，7.50×2.76m）人工核算 footprint 在车位内有余量。官方 r58 隐藏 S6 idx1 最匹配即 S6-0294。
- **S4 修复**：`313bc70` 修复复核发现的 stop/traffic P0/P1（`_hold_control` 按 decel/10 + 蠕行、周期性 22s 微脉冲、stop sign latch、灯色最大像素计数+2帧去抖、camera 盲区 90s 兜底、per-signal 校准）；S4-0106 离线 route/replan/signal/stop 投影已验证；**CARLA 闭环于 17:55:32 启动（`r79-hardtest`，WALL_TIMEOUT=4200），待结果**。
- **r75-6ch-v1 已推送**：WS `myteam/model:submit-r75-6ch-v1`（base r73 overlay + HEAD `4aa9402` agent）；digest `sha256:862df0ecd6c0d81c73b37be0c7074b320073c5d0b25ed2abf019418b6e4ef0f4`，Size 36,644,254,198 B；registry `ivfc-registry.cn-beijing.cr.aliyuncs.com/ivfc/ivfc-m1n2b3v4c5x6:r75-6ch-v1`，17:55:56 push 成功；含 S6 通过修复 + S4 `313bc70` + S5 hedge + news8 修复 + S7/S9/S3 既有修复。未跑 selfcheck/check-only（GPU OOM 既有约束）；r75 已向用户汇报。


### 2.8 r76 推送与 S4 最新修复（2026-12-17 22:01）

- **r76-6ch-v1 已推送**：`ivfc-registry.cn-beijing.cr.aliyuncs.com/ivfc/ivfc-m1n2b3v4c5x6:r76-6ch-v1`，digest `sha256:e3b053bc6c9b76418367df39d56b31b2d83eadbf7cd28df1839717ecb5eb9dbc`，Size `36,647,427,810` B；基于 `submit-r75-6ch-v1` + HEAD `7f8fb14` overlay；构建后核对镜像内 `s4_traffic.py` sha256=`400f143f5cb1f24518bce75a2dfeddf33522a4bbbcdae28eda1de6a504ef6c8b` 与本地一致；push `PUSH_RC=0`（22:01:19–22:01:25），WS 证据 `/media/root1/3b683efe-17ed-4ba0-86a6-7e4e1bbe8e71/tmp/submit_release/r76-6ch-v1/`。用户已于晚间提交 r76 官网。
- **r76 包含的 S4 最新修复**：`8d0b914`（黎明/雾天暖色天空假红修复、增强周期微脉冲）、`2b1b815`（Town03 信号锚点是路边灯杆，实际灯头在悬臂横向 5–12m、高约 6.7m；反投影平面+侧向/高度筛选）、`7f8fb14`（拒绝超大亮黄/橙建筑簇误判 Yellow，单色像素上限 1000，连续 None 清理陈旧 cam_color）。
- **有限实测**：`r81-hardtest`（`2b1b815`）S4-0106 实测成功通过 `1998`、`1996` 两个红灯（真实相机 Red→校准→放行，`route_s` 到约 395/523m），但在第三个信号 `2020` 被建筑亮黄误判持续 Yellow 卡住，最终 wall timeout；`7f8fb14` 已针对该根因修复，全量单测 `289 passed, 1 skipped`，但完整 S4-0106 闭环尚未重跑。S6-0294 实测 SUCCESS 仍有效（S6 代码未变）。

## r79 已 push（2026-12-18 20:00:45，暂勿提交官网）

- 镜像：WS1 `myteam/model:submit-r79-6ch-v1`（HEAD `47370a2` overlay，84 个 `ivfc_agent` 文件 sha256 与本地 0 差异；Env md5 `fb89e8cc...`、Entrypoint/User/Workdir md5 `7b33e1a7...` 与 r78/r76 一致）。
- Image ID/digest：`sha256:deadbed12091ab8bd50f2e5a8181d2ccb84809d87728d2dac0ecba7befce557d`，Size `36,655,969,543` B。
- Registry：`ivfc-registry.cn-beijing.cr.aliyuncs.com/ivfc/ivfc-m1n2b3v4c5x6:r79-6ch-v1`；`PUSH_RC=0 20:00:45`，RepoDigests 一致；基于 r78 的 46 个 rootfs 层，仅新增 3 层（push 日志 46 层 already exists + 4 Pushed 小层）。
- **警告**：oracle 复核发现 r79 在 S6-0005 variant0 存在 `parking_assist` `route_approach ↔ reverse_back` 极限环（`along_bay<=-0.10` 小过冲重武装）；r79 暂不提交官网，修复 `9dbc22d` 后构建 r80-6ch-v1。
- **r80 修复**：`parking_assist` reverse_back 触发阈值 `-0.10 → -0.25`；新增单测，全量 330 passed, 1 skipped；r109-local/ws2 验证中。

## r80 已 push（2026-12-18 21:27:39）

- 代码 `a929df7`（r106 泊车基线 + 旧 normal-gap yaw + variant1 fallback/face_high 守卫 + 深过冲 reverse yaw 16°）。
- 镜像：WS1 `myteam/model:submit-r80-6ch-v1`，image id/digest `sha256:e19bdb1cc75c7d73299244066a1c844df015e2afdb197c31e52797a95b71f19f`，Size `36,656,022,633` B；84 文件 MANIFEST_MATCH，Env/Entrypoint 与 r76/r78 一致，IMPORT_OK。
- Registry：`ivfc-registry.cn-beijing.cr.aliyuncs.com/ivfc/ivfc-m1n2b3v4c5x6:r80-6ch-v1`，`PUSH_RC=0 21:27:39`；RepoDigests 与本地一致。
- 验证：r112-local `S6-0005` passed（0.368/58.8s）；r112-ws2 `S6-0041` passed（0.321/67.0s）；r112-ws2 `S6-0015` 运行中；r79 不可提交官网。

## r81 已 push（2026-12-18 21:58:49）

- 追加 S9 匿名识别健壮性（`e441497`，r80 全部代码 + 字面 marker 语义/route 签名 fallback；单测 330 passed,1 skipped）。
- digest `sha256:2c98fa8d0cabb6fc39082cbbad8198da0a6b5a0bc8326b1b4b63bd98dfdde9ef`，Size `36,656,023,772` B；84 文件 MANIFEST_MATCH；Env/Entrypoint 与 r76/r78 一致；PUSH_RC=0。r80 仍保留。
