# PCLA agents.json / 变体 / 传感器包清单

更新：2026-12-11  
来源：`PCLA/agents.json`、`PCLA/pcla_bridge/samples/sensor_packs/README.md`、`index.json`（只读；未下载权重）。  
用途：S7 smoke / S5 对照时，先按 registry 选对 agent 变体、配置和传感器包，避免猜错名字。

---

## 1. S7 相关变体

| PCLA agent key | Agent 文件 | 权重/配置 | Sensor pack |
|---|---|---|---|
| `orion_base` | `pcla_agents/orion/orion_agent.py` | `orion_pretrained/Orion.pth` | `orion_base+minddrive_05b+minddrive_3b`（6 相机 + IMU/GPS/SPEED） |
| `minddrive_05b` | `pcla_agents/minddrive/minddrive_agent.py` | `minddrive_pretrained/minddrive_rltrain.pth` | 同上 |
| `minddrive_3b` | `pcla_agents/minddrive/minddrive_agent.py` | `minddrive_pretrained/minddrive_3b_rltrain.pth` | 同上 |
| `simlingo_simlingo` | `pcla_agents/simlingo/agent_simlingo.py` | `simlingo_pretrained/checkpoints/epoch=013.ckpt/pytorch_model.pt` | `simlingo_simlingo`（rgb_0 + imu/gps/speed） |
| `tfv6_4cameras` | `pcla_agents/transfuserv6/lead/inference/sensor_agent.py` | `transfuserv6_pretrained/4cameras_resnet34` | `tfv6_4cameras+noradar+visiononly`（6V + 2L + 4R + IMU/GPS/SPEED） |
| `tfv6_resnet` | 同上 | `transfuserv6_pretrained/tfv6_resnet34` | 同上 |
| `tfv6_regnet` | 同上 | `transfuserv6_pretrained/tfv6_regnety032` | 同上 |
| `tfv6_noradar` | 同上 | `transfuserv6_pretrained/noradar_resnet34` | 同上（仍需 pack 的传感器配置） |
| `tfv6_visiononly` | 同上 | `transfuserv6_pretrained/visiononly_resnet34` | 同上 |
| `tfv6_notown13` | 同上 | `transfuserv6_pretrained/town13heldout_resnet34` | 同上 |

> PCLA 的 agent key 是 `<family>_<variant>`，例如 `minddrive_3b`、`orion_base`、`tfv6_4cameras`。sensor pack 名称可能与 agent key 不同（ORION/MindDrive 共用）。

---

## 2. 传感器包对应

| pack | 传感器 |
|---|---|
| `orion_base+minddrive_05b+minddrive_3b` | 6× CAM_FRONT/LEFT/RIGHT/BACK/LEFT/RIGHT + IMU/GPS/SPEED |
| `simlingo_simlingo` | rgb_0 + imu/gps/speed |
| `tfv6_4cameras+noradar+visiononly` | rgb_1..6 + lidar1/2 + radar1..4 + imu/gps/speed |
| `tt_tt` | 4× RGB 1600×900 FOV150 + LiDAR + IMU/GPS/SPEED |
| `carl_*` / `wor_*` / `lav_*` / `if_if` | 各自旧 rig；本轮不展开 |

- PCLA sensor pack 是 **PCLA 原生 rig**，不是 IVFC fixed-rig-v1；不能把 pack 数据当成固定 rig 数据。
- 对 IVFC 适配仍需按 `SENSOR_CONTRACTS.md` 重映射/替换标定。

---

## 3. 对 S7 smoke 的建议

1. 先 `python pcla_functions/download_weights.py --list` 确认 agent 可用；
2. 按需下载 `--agents minddrive orion simlingo tfv6`（一次不要全下，注意磁盘）；
3. 用 registry key 跑 PCLA bridge：
   - `minddrive_3b`（首选，3B，B2D 80.59）
   - `orion_base`（7B，备选）
   - `simlingo_simlingo`（1B，camera-only）
   - `tfv6_4cameras`（强基线）
4. 验证 PCLA 端口：
   - `bev` 可选（无 top-down 相机不 KeyError）；
   - MindDrive `_gnss_guard` 修 0.9.16 latitude；
   - 仍需 fixed-rig `lidar2img/lidar2cam` 替换。
5. 不要用 `BasicAgent`/`PDM-Lite`/`teleop` 作为新方法；只做对照。

---

## 4. 备注

- `agents.json` 是 PCLA 的 canonical registry；新增 agent 时需同步 `download_weights.py` 的 `AGENT_PRETRAINED_FOLDERS`。
- `tfv6` 的 `4cameras`/`noradar`/`visiononly` 变体共享同一 sensor pack；权重 config 不同。
- 所有 PCLA 权重下载/加载属于磁盘/GPU 操作，需与主训练协调；本轮未下载。

---

## 5. 参考

- `PCLA/agents.json`
- `PCLA/pcla_bridge/samples/sensor_packs/README.md` / `index.json`
- `PCLA/pcla_functions/download_weights.py`
- `PCLA_WEIGHTS_INVENTORY.md`
