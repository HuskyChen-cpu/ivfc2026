# SV-WAM：6V 环绕 world-action，NAVSIMv2 EPDMS 91.0，342ms H20，但无 code/CARLA

更新：2026-12-15  
来源：arXiv **2609.03602v3**（2026-11-02）、论文 PDF、项目页。只读/CPU；未下载权重、未跑 CARLA/GPU。  
结论先行：SV-WAM 是 **6V 环绕 world-action 模型**：future video 只做训练监督，推理时丢掉 video branch，只走 action-only planning；NAVSIMv2 **EPDMS 91.0（C×6）**，**342 ms on H20**，nuScenes zero-shot **0.89 m L2 / 0.16% collision**。它是 S7 6V 架构参考（视频监督但不生成视频、可行驶区域正则），但不是 CARLA/B2D 模型，**无 code/weights**，342ms 也高于 10Hz 控制周期。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **SV-WAM: An Efficient Surround-View World-Action Model for End-to-End Autonomous Driving** |
| arXiv | **2609.03602v3**（2026-11-02） |
| 单位 | CAS Institute of Automation；Chongqing Changan Technology；Civil Aviation University of China；Beihang；Guilin University of Electronic Technology |
| 作者 | Jinyang Wang, Shiwei Li, Junjian Wang, Zhiqiang Deng, Jianbin Gao, Yihang Zhao, Liu Liu, Yongjia Zhao, Jinlong Chen, Huirui Xu, Yifeng Pan, Kangwei Liu, Fan Ren, Ji Tao, Minghao Yang |
| 类型 | surround-view world-action model |
| code/weights | **未发布**（项目页只有 paper/videos） |
| License | arXiv.org perpetual non-exclusive |

---

## 2. 架构

- **6V 环绕输入**，不是单前视；
- future-video prediction 只作为 **dense training supervision**，不是推理输出；
- **action-centered causal mask**：action tokens 不能 attend future-video tokens；
- 部署时 **丢弃 video branch**，只做 action-only planning，保留 six-view conditioning；
- backbone：Wan2.2-TI2V-5B VAE + 30-block DiT（约 5B 参数）；
- **drivable-area compliance regularizer**：惩罚 vehicle-footprint corners 接近/越过 drivable boundary。

输入：

- 6 个 views，448×224/view；
- 4-frame six-view history；
- 无 LiDAR；
- 6 相机 NAVSIM rig，不是 IVFC fixed-rig。

---

## 3. NAVSIMv2 / nuScenes

| 配置 | EPDMS |
|---|---:|
| C×1（front only） | 89.3 |
| C×3（front-facing） | 90.5 |
| **C×6（surround）** | **91.0** |

- latency **342 ms on single H20**（preprocessed-input-to-trajectory）；
- 论文称 best EPDMS at lowest latency among compared world-action models；
- 6V 比 C×1 高 **1.7 EPDMS**，说明 surround coverage 有用；
- nuScenes zero-shot：**0.89 m avg L2 / 0.16% avg collision**；
- 这些是论文结果，未本地复现。

---

## 4. 对 S7/S5 的判断

**S7：6V 架构参考，不是 CARLA drop-in。**

- 6V 输入与 S7 fixed-rig 相机数一致，但 NAVSIM rig/FOV/分辨率不同；
- **训练时视频监督、推理时 action-only** 是降低 6V world model 延迟的好思路；
- drivable-area regularizer 对 S7 执行层/边界安全有参考价值；
- 但 342ms H20 仍高于 100ms（10Hz），3090 未测；
- 没有 CARLA/B2D closed-loop，没有 code/weights；
- 不能替代 AlignDrive/SparseDriveV2/HiP-AD；只进 architecture watchlist。

**S5：间接参考。**

- drivable-area regularizer 可用于施工区边界/锥桶区域约束；
- 但没有 work-zone 语义/评测，不改变 S5 教师/数据路线。

---

## 5. License/可用性

- 论文：arXiv.org perpetual non-exclusive；
- code/weights：**未发布**；
- 不能复现 91.0/342ms，也不能再分发；
- 当前只进 watchlist。

---

## 6. CPU-only 校验

```text
OK: SV-WAM contract (CPU only).
  6V NAVSIMv2; training-only future video; action-only inference
  EPDMS 91.0 (C×6); 342 ms H20; nuScenes 0.89 m/0.16%
  no code/weights; not CARLA/B2D; no GPU
```

事实文件：`repos/ad_models/svwam/FACTS.json`。  
测试：`experiments/ad_models/test_svwam_contract.py`。

---

## 7. 证明了什么 / 没证明什么

### 证明

- arXiv 2609.03602v3、CAS/Changan 等；
- 6V surround-view；training-only future video；action-centered causal mask；
- Wan2.2-TI2V-5B VAE + 30-block DiT；
- EPDMS 91.0 C×6 / 90.5 C×3 / 89.3 C×1；342ms H20；
- nuScenes zero-shot 0.89m/0.16%；
- drivable-area regularizer；
- 无 code/weights。

### 没证明

- 本地复现；
- CARLA/B2D closed-loop；
- 3090 latency/显存；
- fixed-rig 6V 适配；
- code/weights license。

---

## 8. 参考

- <https://arxiv.org/abs/2609.03602>
- <https://jinyangwang427.github.io/SV-WAM/>
- `repos/ad_models/svwam/{FACTS.json,SOURCE.md,ABSTRACT.md}`
- `experiments/ad_models/test_svwam_contract.py`
