# S7 FOV mismatch：SafeDriveVLA/SimLingo 的 110° 前视比 fixed-rig 宽 2.26×

更新：2026-12-12  
来源：`sdk/ivfc_mkz_scene0061_rig.json`、SafeDriveVLA `team_code/config.py`、SimLingo `config_simlingo_base.py`、SparseDriveV2 `sparsedrive_b2d_agent.py`、ORION/MindDrive/Orion-Lite agent。只读；未跑 CARLA/GPU。  
结论先行：fixed-rig 前/侧相机水平 FOV 只有 **64.3–65.0°**，后视 **89.34°**；SafeDriveVLA/SimLingo 用 **110° 前视**，在 20m 处看到的水平宽度是 fixed-rig 的 **2.26×**。SparseDriveV2/ORION/MindDrive/Orion-Lite 的前/侧用 **70°**，只宽 **1.11×**；后视 110° vs 89.34° 宽 **1.44×**。resize/crop **不能加宽 FOV**，所以“单前视绕过 6V 缺口”仍有一个很大的前视分布差；6V 模型的 front/side FOV 反而更接近 fixed-rig。

---

## 1. fixed-rig FOV

| 相机 | 水平 FOV |
|---|---:|
| CAM_FRONT | 64.56° |
| CAM_FRONT_LEFT | 64.31° |
| CAM_FRONT_RIGHT | 64.79° |
| CAM_BACK | **89.34°** |
| CAM_BACK_LEFT | 64.96° |
| CAM_BACK_RIGHT | 64.84° |

---

## 2. 模型 FOV

| 模型 | 前/侧 FOV | 后视 FOV | 输入 |
|---|---:|---:|---|
| SafeDriveVLA | **110°**（单前视） | — | 1× 1024×512 |
| SimLingo | **110°**（单前视） | — | 1× 1024×512 |
| SparseDriveV2 | 70° | 110° | 6× 1600×900 |
| ORION | 70° | 110° | 6× 1600×900 |
| MindDrive | 70° | 110° | 6× 1600×900 |
| Orion-Lite | 70° | 110° | 6× 1600×900 |

---

## 3. 20m 处水平覆盖

`width = 2 * d * tan(FOV/2)`：

| 模型前视 | 20m 宽度 | 相对 fixed-rig |
|---|---:|---:|
| fixed-rig 64.56° | 25.27m | 1.00× |
| **110°**（SafeDriveVLA/SimLingo） | **57.13m** | **2.26×** |
| 70°（SparseDriveV2/ORION/MindDrive/Orion-Lite） | 28.01m | 1.11× |

后视：

| 后视 | 20m 宽度 | 相对 fixed-rig |
|---|---:|---:|
| fixed-rig 89.34° | 39.54m | 1.00× |
| 110°（SparseDriveV2/ORION/MindDrive/Orion-Lite） | 57.13m | 1.44× |

CPU-only 校验：

```text
OK: S7 FOV mismatch check (CPU only).
  fixed-rig front/side: 64.56 deg (sides 64.31-64.96)
  fixed-rig back:       89.34 deg
  front coverage at 20 m:
    110 deg (SafeDriveVLA/SimLingo):  57.13 m  (2.26x fixed)
     70 deg (SparseDriveV2/ORION/MindDrive/Orion-Lite):  28.01 m  (1.11x fixed)
     fixed:  25.27 m
  back 110 deg vs fixed 89.34: 57.13 m vs 39.54 m (1.44x)
  => resize cannot widen FOV; 110-deg models face a large fixed-rig distribution shift
```

---

## 4. 为什么不能靠 resize 解决

- resize 只改变像素密度，不改变 FOV；
- crop 只会让 FOV 更窄；
- fixed-rig 没有 110° 前视相机；
- 因此 SafeDriveVLA/SimLingo 的 110° 输入与 fixed-rig 64.56° 之间存在 **不可消除的几何分布差**；
- 可行路径只有：
  1. 用 fixed-rig 数据 fine-tune/LoRA；
  2. 加宽 fixed-rig 相机（硬件改动）；
  3. 接受降级，仅做 smoke/对照。

---

## 5. 对 S7 排序的影响

- **SafeDriveVLA** 仍是最容易先跑的单前视候选，但 110° vs 64.56° 是明显风险；不能只说“绕过 6V 缺口”。
- **SimLingo** 同样 110°，且原本就是 baseline，风险相同。
- **SparseDriveV2 / ORION / MindDrive / Orion-Lite** 的 front/side 70° 只宽 1.11×，几何上更接近 fixed-rig；代价是 6V 接口 + `bev`/标定。
- 后视 110° vs 89.34° 仍有 1.44×，需要单独验证。
- 所以 S7 选择不是“单前视一定优于 6V”；要同时看 **FOV 分布 + 接口成本 + 分数/延迟**。
- 当前建议：
  1. SafeDriveVLA 单帧 smoke 仍可先做，但必须记录 FOV 风险；
  2. SparseDriveV2 作为 6V 主候选，front/side FOV 更接近；
  3. ORION/MindDrive/Orion-Lite 作为 6V 对照；
  4. SimLingo 只作低成本 baseline。

---

## 6. 参考

- `sdk/ivfc_mkz_scene0061_rig.json`
- `repos/ad_models/safedrive_vla/team_code/config.py`
- `PCLA/pcla_agents/simlingo/config_simlingo_base.py`
- `repos/ad_models/sparsedrivev2/team_code/sparsedrive_b2d_agent.py`
- `PCLA/pcla_agents/{orion,minddrive}/*_agent.py`
- `repos/ad_models/orion_lite/team_code/orion_b2d_agent.py`
- `experiments/ad_models/test_s7_fov_mismatch.py`
- `S7_MULTICAM_INTERFACE_GAP.md`、`SAFEDRIVEVLA_NOTE.md`、`SPARSEDRIVEV2_NOTE.md`

---

## 7. 2026-12-12 复核：论文标准输入与 VLA 相机敏感性

### 7.1 标准输入（论文/代码口径）

| 模型 | 论文 | 相机数 | 分辨率 | 相机 FOV | 额外输入 |
|---|---|---:|---|---|---|
| SimLingo | arXiv 2503.09594 | **1V 前视** | 1024×512；2×448×448 tile | **110°**（代码 `get_camera_intrinsics(...,110)`） | 2 target points 或 HLC、speed、prompt |
| SafeDriveVLA | arXiv 2610.20609 | **1V 前视** | 1024×512 | **110°** | 2 target points、speed、prompt |
| BLUE | arXiv 2606.08684 | **1V 前视** | 1024×512 | **110°**（SimLingo backbone） | 语言 gate + waypoints |
| SparseDriveV2（NAVSIM） | arXiv 2603.29163 | **3V**（l0/f/r0） | 256×512 | 未单列 | ego status |
| SparseDriveV2（Bench2Drive） | 同上附录 0.A | **6V** | **256×704** | 前/侧 70°，后 110° | **`bev` 512×512 RGB FOV50**、标定 |
| 官方 1ch AutoMoT | IVFC | **1V 前视** + 1ch LiDAR BEV | 1600×900 | 64.56° | BEV、route/target、speed |

关键更正：

- **Bench2Drive 闭环下 SparseDriveV2 是 6V**，不是 3V；3V 是 NAVSIM 配置。
- SparseDriveV2 的 **6 张相机图是 256×704**；`512×512` 是额外的 `bev` 伪相机（FOV50、z=50、pitch=-90），不是 6V 图像。
- 官方仿真环境确实发布 **6 张相机**；1ch 模型只用前视 1 张，是模型契约，不是环境限制。

### 7.2 VLA 对相机/FOV 变化并不免疫

AnyCamVLA（arXiv 2603.05868，IROS 2026）汇总的 LIBERO-Plus 相机扰动结果：

| 模型 | 原始成功率 | 相机扰动后 |
|---|---:|---:|
| OpenVLA | 76.5 | **1.1** |
| π0 | 94.2 | **15.8** |
| Nora | 87.9 | **4.0** |
| UniVLA | 95.2 | **4.3** |

相机是**最严重的扰动项**，比语言、光照、背景、布局都更致命。原因：VLA 直接在 2D RGB 上工作，缺少显式几何监督，容易过拟合训练时的相机配置。

AnyCamVLA 的做法是**冻结策略、只适配输入视角**：用前馈新视角合成把实时相机重渲染到训练视角，不需要微调。它能处理外参/焦距变化（最高 15cm、60°），但：

> **它不能恢复图像里不存在的 FOV。** 64.56° 的图没有 110° 的两侧内容，新视角合成只能外推/幻觉，不能可靠补出真实侧向目标。

因此：

- “语言视觉模型影响不大”只在**语义/语言任务**上部分成立；
- 对 **waypoint/几何/侧向目标**，FOV 仍是硬分布差；
- SimLingo/SafeDriveVLA 的前向只读 `camera_images + prompt`，**不读 `camera_intrinsics`**，模型无法知道实际 FOV，只会按训练时的 110° 解释像素；
- 想零微调适配，只能做**视角重渲染**（需要 3D/多视角信息），不能靠 resize/crop/pad 补 FOV。

### 7.3 对 S7 选型的结论

1. **环境是 6V**；如果任务允许 6 相机，SparseDriveV2 的 6V 路线在相机数和前/侧 FOV 上比 110° 单前视 VLA 更匹配 fixed-rig。
2. SparseDriveV2 的代价是 **6V 接口 + 6 路 256×704 预处理 + `bev` 512×512 RGB + 标定/lidar2ego 替换**，不是“只换输入张量”。
3. SafeDriveVLA/SimLingo/BLUE 的单前视路径仍有 **110° vs 64.56°（2.26×）** 的不可消除 FOV 差；可以先 smoke，但不能假设语言能力能补几何。
4. 任何“零微调外部适配”都要区分：
   - 格式/坐标系/单位/分辨率 → 可无损；
   - 视角/焦距变化且有重叠视野 → 可用 AnyCamVLA 类重渲染；
   - **FOV 变窄导致的信息缺失 → 不可恢复**，只能换相机、换 6V 模型或微调。
