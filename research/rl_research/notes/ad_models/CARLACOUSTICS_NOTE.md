# CARLAcoustics：CARLA 客户端零 fork 空间 3D 音频引擎（Python API+OpenAL/FFmpeg；代码 MIT 已核，commit 395b350，100 files；音频资产含 CC BY-NC 3.0；Python3.12+CARLA0.9.16，Windows 测试，S7 Python3.8+0.9.15 不直接匹配）；仅 CARLA 环境/音频工具 watchlist，无 6V/雷达/规划/S5

更新：2026-12-15  
来源：arXiv **2612.14923v1**（2026-12-09，28 页/18 图/15 表；cs.SD 主类，交叉 cs.HC/cs.RO；paper **arXiv nonexclusive-distrib 1.0**；无 venue/录用声明）、论文 PDF/abs、公开 GitLab repo `https://git.ieem-ka.de/simulator-environments/carlaverse/carlacoustics` 静态/代码级审计（main HEAD `395b35094c815f5ee1a72d6cd9b1b4ef1b71fc67`，2026-12-10T14:44:16Z，100 tree entries；论文 Code and Data Availability pin main commit `0e0192a`，HEAD 更新）。无 CARLA server/音频设备/OpenAL 运行时/GPU 运行；未下载音频资产（仅审计/保存 15 个文本代码文件 + tree/commit）；论文结果未复现（**未实测**；仅纯 Python 坐标映射函数在 CPU 合约测试中执行）。  
结论先行：CARLAcoustics 是 **stock CARLA 的客户端侧模块化空间 3D 音频框架**：不改 CARLA/Unreal server 源码，通过 CARLA Python API 读取车辆/环境 telemetry（ego/周边车 pose、velocity、wheel、control、weather、map），用 **OpenAL Soft（PyOpenAL）+ SciPy + FFmpeg** 在独立客户端进程合成并空间化 combustion/EV 动力总成、胎路噪声、风噪、Doppler、语义地图环境声、天气、碰撞声、horn/blinker/siren/radio，以及两级 biquad 座舱滤波；`main.py` 支持 `--config/--demo/--spectator/--no-ambient/--log-ghosts`；`SoundEngine` 用 `carla.Client(host,port)` 连接 world，解析 ego `role_name=ego_vehicle` 或 attached RGB camera（10s timeout/0.25s poll，回退 ego/spectator），注册 `world.on_tick` callbacks 更新 listener/ego 控制，挂 `sensor.other.collision` 碰撞传感器，后台线程按 `update_rate=100Hz` 轮询 `world.get_actors()`，最多渲染最近 10 辆车（音频 render_distance 80m；vehicle_data_render_distance 100m），可选 CARLAverse federation ghost telemetry UDP port 8771；OpenAL 无音频设备时静默降级 `DummyAudioSource/DummyListener`。坐标变换：CARLA 左手系 (+X forward/+Y right/+Z up) → OpenAL 右手系 (+X right/+Y up/−Z forward)，`T(x,y,z)=(y,z,-x)` 应用于位置/速度/forward/up（本轮 CPU-only 用 snapshot `sound_engine/coords.py` 验证 cardinal 方向、朝向与欧氏距离不变性）。论文结果（未复现）：座舱滤波 RMSE **3.52 dB** over 100Hz–16kHz（与单 high-shelf 持平），45Hz peaking 把 40Hz–16kHz RMSE **4.65→4.08 dB**；Windows 11/Python3.12.14/RTX3070 Max-Q 上最多 50 spawned vehicles（10-vehicle render cap）时 client main-loop **5.13ms median/6.91ms p95**（软件步耗时，**非端到端音频延迟**）、background traffic refresh **14.2Hz**（N=50 时 58.19ms），进/出座舱 perspective 切换 **1.27ms/6.85ms**；探索性在线感知研究 **N=52**（固定顺序、前静音/后音频）：audio-enabled 对前静音 clip 的 out-of-view hazard identification 提高 **+96.2 pp（接近救护车）/+44.2 pp（超车卡车）**，纯音频 lateral localization 高于 chance，高速速度估计上移 **+1.96 coded units**（median signed error −2→0；exact-bracket 21.2%→34.6%，exact permutation p=0.0531）；静态通用 HRTF 前后歧义明显（oncoming-right exact maneuver 23.1%；headphones vs speakers lateral 89.7% vs 52.2%，Fisher p=0.0040；O1 exact 65.5% vs 30.4%，p=0.0255），无 steering/braking/gaze/生理/闭环驾驶指标。**代码级/许可/兼容性审计**：repo 为 **MIT 代码**（© 2025–2026 IEEM Karlsruhe UAS）；但 `sounds/SOUNDS_LICENSE.md` 资产许可分离：多数 CC0/MIT/CC BY 4.0，**1 个 `sounds/car/rolling_sound2_tire_dry_surface.wav` 为 CC BY-NC 3.0**（非商用，商业部署前须替换），另有 Pixabay Content License 资产（不可单独再分发）；论文 arXiv nonexclusive-distrib 1.0；依赖 `requirements.txt`：`carla`（未 pin）、`pygame-ce`、`numpy`、`scipy`、`loguru`、`Keyboard`、`pyopenal`、`pydub`、`matplotlib`、`git+https://git.ieem-ka.de/simulator-environments/carlaverse/carlaverse-tools.git` + 外部 FFmpeg；`.gitlab-ci.yml` 用 `python:3.12-slim` + libopenal1/ffmpeg/git-lfs、`ALSOFT_DRIVERS=null/SDL_AUDIODRIVER=dummy/QT_QPA_PLATFORM=offscreen` 跑 pytest（15 个 test_*.py 模块，测试 import carla/openal）；README 推荐 **Python 3.12 + CARLA 0.9.16**（称支持 Windows/Linux），论文测试/benchmark **只在 Windows 10/11 + Python3.12 + CARLA0.9.16**，原生 Linux 未 benchmark；代码通过运动学重建 RPM 规避 pre-0.9.16 不兼容的 per-actor powertrain telemetry RPC。**S7 6V 当前共同环境是 Python3.8 + CARLA0.9.15**：与 CARLAcoustics 的 Python3.12/CARLA0.9.16 推荐不匹配，需独立 Python3.12 客户端环境并显式验证 0.9.15/0.9.16（或升级 server）；Linux 未 benchmark、Keyboard 输入在 Linux 可能需 root（代码捕获 PermissionError 禁用轮询）；**audio-only HITL/VRU 环境工具，无 camera/LiDAR/radar 传感器仿真/无规划模型/无 S7 6V 接口/无 S5 work-zone 语义或教师**；仅 **CARLA 环境/音频工具 watchlist**，不改 S7 6V 顺序/SafeDriveVLA fallback，也不进入 S5 教师路线。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **CARLAcoustics: An Open-Source, Modular Approach to Dynamic Acoustic Generation for the CARLA Simulator** |
| arXiv/状态 | **2612.14923v1**（2026-12-09；28 页/18 图/15 表；cs.SD 主类，交叉 cs.HC/cs.RO）；paper **arXiv nonexclusive-distrib 1.0**；无 venue/录用声明 |
| 作者/单位 | Patrick Rebling, Lino Merz, Philipp Nenninger, Reiner Kriesten；Institute of Energy Efficient Mobility (IEEM), Karlsruhe University of Applied Sciences, Germany |
| 代码/文档 | GitLab `https://git.ieem-ka.de/simulator-environments/carlaverse/carlacoustics`（公开；main HEAD `395b35094c815f5ee1a72d6cd9b1b4ef1b71fc67` 2026-12-10，100 tree entries；论文 pin `0e0192a`）；docs `https://carlaverse.ieem-ka.de/latest/carlacoustics/`、API `https://simulator-environments.pages.ieem-ka.de/carlaverse/carlacoustics`；本快照存 15 个审计文本/代码文件 + `repo_tree.txt`/`commit.txt`（未拉取音频二进制） |
| 许可 | 代码 **MIT**（© 2025–2026 IEEM Karlsruhe UAS）；音频资产另按 `sounds/SOUNDS_LICENSE.md`：多数 CC0/MIT/CC BY 4.0，但 `sounds/car/rolling_sound2_tire_dry_surface.wav` 为 **CC BY-NC 3.0**，另有 Pixabay Content License 资产限制独立再分发；论文 arXiv nonexclusive-distrib 1.0；CARLA/OpenAL Soft/FFmpeg/carlaverse-tools 各自条款 |

---

## 2. 方法/运行/结果

- **客户端架构**：无 CARLA server fork；`main.py` CLI（`--config/--demo/--spectator/--no-ambient/--log-ghosts`）加载 `configs/sound.yaml`（host localhost、port 2000、timeout 10s、blueprint `vehicle.mercedes.coupe_2020`、update_rate 100Hz、role_name `ego_vehicle`），经 `carlaverse_tools.ConfigManager` 创建 `SoundEngine(config, ego_vehicle=None, sound_actor=None)`；demo/spectator 模式创建 `carla.Client`、get_world/get_spectator，可 spawn 50 辆车+50 行人。
- **SoundEngine 关键行为**：`carla.Client/get_world`；ego 查找或 attached RGB camera 10s/0.25s 回退；`world.on_tick` 注册 listener update 与 ego control 回调（cleanup 时 remove）；`sensor.other.collision` 碰撞传感器 attach；后台线程 ~100Hz poll `world.get_actors()` 并按 `update_rate` pacing；最近 10 辆车渲染 cap、80m render_distance、100m vehicle_data_render_distance；`GhostInputs` 可选 UDP 8771 接收 CARLAverse ghost 状态；Windows 下将 `external/ffmpeg/bin` 加 PATH；无 OpenAL 设备时 `DummyAudioSource/DummyListener` 静默降级；Linux 键盘 `/dev/input` PermissionError 被捕获并禁用轮询。
- **音频合成/空间化**：运动学计算轮速/档位/主减速比重建 RPM（规避 pre-0.9.16 powertrain telemetry RPC 兼容问题）；combustion granular/pitch-shift、EV motor whine、胎路噪声、风噪、OpenAL Doppler、地图 semantic ambient zones、weather rain/wind、碰撞（软/中/硬/metal scrape/pedestrian/cyclist）、horn/blinker/siren/radio；two-stage biquad 座舱滤波（high-shelf −34dB/100Hz + 45Hz peaking resonance 4.5dB/q2）；坐标 `T(x,y,z)=(y,z,-x)`（CARLA 左手→OpenAL 右手）。
- **结果（论文，未复现）**：
  - 座舱校准：RMSE **3.52 dB** over 100Hz–16kHz（单/两 stage 同）；45Hz peak 使 40Hz–16kHz RMSE **4.65→4.08 dB**；含 filter-before-resampling drift 分析。
  - 运行（Windows 11, Python 3.12.14, RTX 3070 Max-Q 8GB）：最多 50 spawned vehicles（10-vehicle render cap），client main-loop **5.13ms median / 6.91ms p95**（software step，不是端到端音频延迟），background traffic refresh **14.2Hz**（N=50 时 58.19ms）；进出座舱 perspective switch **1.27ms / 6.85ms**；论文列出初始化开销与偶发 tail overrun。
  - 感知研究 **N=52**（探索性，固定先静音后音频顺序）：audio-enabled 相对前静音 out-of-view hazard ID **+96.2pp（ambulance）/+44.2pp（overtaking truck）**；side localization 高于 chance；高速速度估计上移 **+1.96 coded units**（median signed error −2→0，exact-bracket 21.2%→34.6%，exact permutation p=0.0531；44.2% 选高一档）；静态通用 HRTF 前后歧义（O2 exact 23.1%，headphones vs speakers lateral 89.7% vs 52.2%，Fisher p=0.0040；O1 exact 65.5% vs 30.4%，p=0.0255）；无 steering/braking/gaze/生理/闭环驾驶测量。

---

## 3. 代码级兼容性/许可审计（CPU-only 静态 + 纯坐标函数）

1. **仓库/快照**：公开 GitLab，默认分支 main，HEAD `395b350...`（2026-12-10T14:44:16Z “docs: add nico sander as contributor”），100 tree entries；快照保存 `LICENSE/README/requirements/AUTHORS/main.py/install.py/.gitlab-ci.yml/configs/sound.yaml/sound_engine/{coords,soundengine,ghostinputs,sourceregistry}.py/sounds/SOUNDS_LICENSE.md/tests/{test_spatial_coordinates,test_stage3_fixes}.py/repo_tree.txt/commit.txt`；音频资产未下载。
2. **Python/CARLA 依赖**：README 推荐 Python 3.12 + CARLA 0.9.16（Windows/Linux supported）；论文测试/benchmark 仅 Windows 10/11 + Python 3.12.14 + CARLA 0.9.16；原生 Linux 未 benchmark；`requirements.txt` 中 `carla` 未 pin，还依赖 `pygame-ce/numpy/scipy/loguru/Keyboard/pyopenal/pydub/matplotlib` + `carlaverse-tools` git repo + external FFmpeg；`.gitlab-ci.yml` 用 python:3.12-slim + libopenal1/ffmpeg/git-lfs + `ALSOFT_DRIVERS=null`/`SDL_AUDIODRIVER=dummy` 跑 pytest（15 test modules）；测试 import carla/openal 并初始化 OpenAL，因此本环境未跑 pytest/CARLA/音频设备。
3. **坐标级检查**：`sound_engine/coords.py` 无第三方 import；CPU-only 合约测试导入 snapshot 模块，验证 `(1,2,3)→(2,3,-1)`、forward/up orientation 映射与欧氏距离 5.0 不变。完整 CARLA/OpenAL 行为未执行。
4. **与 S7/S5 兼容性**：S7 6V 当前共同环境 Python3.8 + CARLA0.9.15（Round 99 环境矩阵）vs CARLAcoustics Python3.12 + CARLA0.9.16（Windows 测试）**不直接匹配**，需要单独 Python3.12 客户端环境并验证 CARLA 0.9.15/0.9.16 或切 server；客户端无 server fork 但会注册 on_tick + 轮询 actors/碰撞传感器，对主客户端/模拟器负载有额外占用；**无 camera/LiDAR/radar 传感器仿真、无规划模型/checkpoint、无 S7 6V 输入输出契约、无 S5 work-zone/LEAD 语义或教师**；**仅 CARLA 环境/音频工具 watchlist**，不改变 AlignDrive→SparseDriveV2→HiP-AD 顺序与 SafeDriveVLA fallback。
5. **许可注意**：代码 MIT，但音频资产混合许可，包含一个 **CC BY-NC 3.0** tire WAV（商业部署须替换）和 Pixabay Content License 资产（不可单独再分发）；论文 arXiv nonexclusive；上游 CARLA/OpenAL Soft/FFmpeg/carlaverse-tools 条款独立；未下载资产/权重。

---

## 4. 对 S7/S5 的判断

**S7：CARLA 环境/音频工具 watchlist，非 AD 模型/规划器/部署候选。**
- 可借鉴/用途：零 fork 客户端侧空间音频可用于 CARLA HITL/VRU 仿真真实感、听觉告警/遮挡外 hazard 线索研究；未来可扩展虚拟麦克风阵列/machine-hearing 或低速 AVAS 告警（论文列为未来工作）。坐标映射与无音频设备静默降级可作为 CARLA 客户端模块化范例。
- 不可直接用于 S7：音频-only、无 6V/LiDAR/radar/规划接口；Python3.12+CARLA0.9.16 与 S7 当前 Python3.8+CARLA0.9.15 不匹配、Linux 未 benchmark、依赖未 pin；无 3090/闭环/音频延迟实测；无 S5；**不改 S7 6V 顺序/SafeDriveVLA fallback**。
- **S5**：无 S5 work-zone/LEAD `ActiveScenario`/`InvadingTurn`/`ConstructionObstacle` 语义或教师证据；`construction_noise.wav` 仅通用环境声资产。

---

## 5. CPU-only 校验

`experiments/ad_models/test_carlacoustics_contract.py` 已运行通过（读 snapshot/论文/仓库事实 + 纯 Python 坐标映射函数，CPU only，无 CARLA/OpenAL/音频设备/GPU/资产下载）：

```text
OK: CARLAcoustics paper/repo/code-level compatibility check (CPU only).
  arXiv 2612.14923v1 (2026-12-09, 28 pages, cs.SD; arXiv nonexclusive-distrib 1.0; no venue; IEEM Karlsruhe UAS)
  GitLab repo commit 395b350... (2026-12-10; 100 tree entries; paper pinned 0e0192a); code MIT, assets mixed incl CC BY-NC 3.0/Pixabay
  client-side Python/OpenAL/FFmpeg spatial audio for stock CARLA 0.9.16; no server modification; coords T(x,y,z)=(y,z,-x) verified CPU-only
  config: localhost:2000, update_rate100Hz, render80m/100m, 10-vehicle cap, spectator modes, UDP ghost_feed 8771, collision sensor
  runtime paper: 5.13ms median/6.91ms p95 main-loop at N=50 (not end-to-end audio), 14.2Hz refresh, cabin 3.52dB RMSE; N=52 perception
  S7 stack Python3.8+CARLA0.9.15 vs README/test Python3.12+CARLA0.9.16 Windows-only-tested; audio-only/no CARLA/6V/S5/planner; env tooling watchlist
```

事实/代码文件：`repos/ad_models/carlacoustics/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md,LICENSE,README.md,requirements.txt,main.py,configs/sound.yaml,sound_engine/*,tests/*,repo_tree.txt,commit.txt}`。

---

## 6. 证明了什么 / 没证明什么

### 证明

- arXiv 2612.14923v1、28 页/18 图/15 表、4 作者/IEEM、无 venue、paper arXiv nonexclusive-distrib 1.0；
- 公开 GitLab 代码可访问、commit/HEAD/100 tree entries、MIT 代码 + 音频资产混合许可（含 CC BY-NC 3.0/Pixabay）、requirements/CI/Python3.12+CARLA0.9.16/Windows 测试/原生 Linux 未 benchmark；
- 客户端架构、telemetry/callbacks/collision sensor/ghost feed/10-vehicle cap/OpenAL 静默降级；坐标变换纯函数通过 CPU 检查；
- 论文座舱校准/运行/感知研究数字与音频-only、无 S7/S5 接口/兼容性边界。

### 没证明

- CARLA 0.9.15/0.9.16 实际联调、Python3.8 兼容性、Linux 实跑、端到端音频延迟、真实 HITL 驾驶收益；pytest/CI 未跑（需 carla/pyopenal/OpenAL/FFmpeg/carlaverse-tools/音频资产）；未做 S7/S5 集成；未实测。

---

## 7. 参考

- <https://arxiv.org/abs/2612.14923>
- <https://git.ieem-ka.de/simulator-environments/carlaverse/carlacoustics>
- <https://carlaverse.ieem-ka.de/latest/carlacoustics/>
- `repos/ad_models/carlacoustics/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md,...}`
- `experiments/ad_models/test_carlacoustics_contract.py`
