# PCLA 0.9.16 端口检查：ORION / MindDrive

更新：2026-12-11  
来源：`/home/husky/IdeaProjects/ivfc2026/PCLA/pcla_agents/{orion,minddrive}`（只读）。未加载权重、未跑 CARLA。  
结论先行：PCLA 本地端口已经修了两个 upstream 问题：**`bev` 伪相机缺失时的 KeyError** 和 **CARLA 0.9.16 GNSS latitude 符号翻转**。如果要在 IVFC 0.9.16 上试 MindDrive/ORION，应优先用 PCLA 端口，而不是 upstream `team_code`。

---

## 1. 已修问题

### 1.1 `bev` 伪相机可选

PCLA `orion_agent.py` / `minddrive_agent.py` 的 `tick()`：

```python
# upstream read input_data['bev'] unconditionally -> KeyError when
# IS_BENCH2DRIVE is not set / fixed-rig has no top-down camera.
bev = input_data['bev'][1][:, :, :3] if 'bev' in input_data else None
```

`save()` 也只 `if tick_data.get('bev') is not None:` 才写图。

对 IVFC 的意义：
- fixed-rig 没有 `bev` 伪相机，PCLA 端口**不会再 KeyError**；
- 不需要为了跑模型额外 spawn 512×512 top-down 相机（除非要做可视化）；
- 仍需要替换 `lidar2img/lidar2cam` 为 fixed-rig 标定，因为模型几何输入仍按 ORION/MindDrive 的相机标定。

### 1.2 CARLA 0.9.16 GNSS latitude 符号翻转

PCLA MindDrive `minddrive_agent.py` 增加：

```python
# CARLA 0.9.16 flipped the sign of the GNSS latitude relative to the route's
# _location_to_gps convention. gps_to_location() converts live reading into
# the same CARLA (x,y) frame as route waypoints; a flipped latitude mirrors
# the ego and the planner returns a bogus target point. Detect the sign once
# against the true ego pose (route start fallback) and correct live reading.
if not self._gnss_guard.calibrated:
    self._gnss_guard.calibrate(gps, self.gps_to_location, self._gnss_reference())
gps = self._gnss_guard.apply(gps)[:2]
```

对 IVFC 的意义：
- 0.9.16 下 GNSS 纬度符号与 0.9.15 相反，会镜像 ego、让 route planner 返回错误 target point；
- PCLA 端口已有一次性校准 + 修正逻辑，identity on 0.9.15；
- 这是 MindDrive/ORION 在 0.9.16 上能正常跑的关键补丁；upstream `team_code` 没有。

---

## 2. PCLA 端口入口/配置

| 模型 | Agent | PCLA config | 权重路径 |
|---|---|---|---|
| ORION | `PCLA/pcla_agents/orion/orion_agent.py` | `adzoo/orion/configs/orion_stage3_agent_fp16_pcla.py` | `./pcla_agents/orion_pretrained/pretrain_qformer/` |
| MindDrive | `PCLA/pcla_agents/minddrive/minddrive_agent.py` | `adzoo/minddrive/configs/minddrive_qwen25_3B_infer_pcla.py` | `./pcla_agents/minddrive_pretrained/llava-qwen2.5-3b` |

- MindDrive 0.5B 也有 `minddrive_qwen2_05B_infer_pcla.py`，权重 `minddrive_pretrained/llava-qwen2-0.5b`。
- 权重通过 `PCLA/pcla_functions/download_weights.py --agents orion minddrive` 下载；本轮未下载。

---

## 3. 仍需做的 IVFC 适配

即使有 PCLA 端口，仍需：

1. 6 相机图像尺寸 1600×900 与模型内部 `final_dim` 对齐；
2. **替换固定 rig 的 `lidar2img/lidar2cam`**；
3. fixed-rig 无 LiDAR/radar，模型也不用（ORION/MindDrive 是 camera+ego）；
4. 输出 6×2（ORION）/6×2+path（MindDrive）→ `TrajectoryController`；
5. `speed>5` 时 throttle=0、PID 参数等仍按原 agent；
6. 微调数据用 r16/S5，不混入 Bench2Drive 数据（CC-BY-NC-ND）。

---

## 4. 参考

- `PCLA/pcla_agents/orion/orion_agent.py`
- `PCLA/pcla_agents/minddrive/minddrive_agent.py`
- PCLA configs：`orion_stage3_agent_fp16_pcla.py`、`minddrive_qwen25_3B_infer_pcla.py`
- `PCLA/pcla_functions/download_weights.py`
- upstream：`team_code/orion_b2d_agent.py`、`team_code/minddrive_b2d_agent.py`
