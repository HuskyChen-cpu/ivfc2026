# AD 论文索引（papers/ad_models）

更新：2026-12-11  
说明：只记录链接/摘要要点，不存放 PDF；需要时再下载。中文结论见 `notes/ad_models/`。

| 模型/主题 | 论文 | arXiv/会议 | 一句话 |
|---|---|---|---|
| TransFuser | Multi-Modal Fusion Transformer for End-to-End AD | <https://arxiv.org/abs/2104.09224> CVPR 2021 | 图像+LiDAR transformer 融合 |
| TransFuser++ | TransFuser: Imitation with Transformer-Based Sensor Fusion | <https://arxiv.org/abs/2205.15997> PAMI 2023 | 多分辨率融合，Longest6 强基线 |
| LEAD / TFv6 | LEAD: Minimizing Learner-Expert Asymmetry in E2E Driving | <https://arxiv.org/abs/2512.20563> CVPR 2026 | 缩小专家-学生不对称；B2D 95 DS |
| InterFuser | Safety-Enhanced AD Using Interpretable Sensor Fusion Transformer | <https://arxiv.org/abs/2207.14024> CoRL 2022 | 可解释中间特征 + 安全约束 |
| Think2Drive | Efficient RL by Thinking in Latent World Model | <https://arxiv.org/abs/2402.16720> ECCV 2024 | Dreamer 风格 MBRL，CARLA v2 |
| LMDrive | Closed-Loop E2E Driving with Large Language Models | <https://arxiv.org/abs/2312.07488> CVPR 2024 | 语言指令 + 多模态闭环 |
| Senna | Bridging LVLMs and E2E AD | <https://arxiv.org/abs/2410.22313> IJCV 2026 | 高层语言规划 + 低层轨迹 |
| Hydra-MDP | End-to-end Multimodal Planning with Multi-target Hydra-Distillation | <https://arxiv.org/abs/2406.06978> CVPR 2024 | 多教师蒸馏，NAVSIM |
| VAD | Vectorized Scene Representation for Efficient AD | <https://arxiv.org/abs/2303.12077> ICCV 2023 | 向量化场景，nuScenes |
| SparseDrive | E2E AD via Sparse Scene Representation | <https://arxiv.org/abs/2405.19620> ICRA 2025 | 稀疏感知 + 并行规划 |
| DriveLM | Driving with Graph Visual Question Answering | <https://arxiv.org/abs/2312.14150> ECCV 2024 | Graph VQA；PDM-Lite 来源 |
| ORION | Holistic E2E AD by Vision-Language Instructed Action Generation | <https://arxiv.org/abs/2503.19755> ICCV 2025 | QT-Former + LLM + planner；6×2 |
| SimLingo | Vision-Only Closed-Loop AD with Language-Action Alignment | <https://arxiv.org/abs/2503.09594> CVPR 2025 | 1B VLA，camera-only，B2D 86.55 |
| CaRL | Learning Scalable Planning Policies with Simple Rewards | <https://arxiv.org/abs/2504.17838> CoRL 2025 | LB2 PPO planner；longest6v2 DS 73 |
| PlanT | Explainable Planning Transformers via Object-Level Representations | <https://arxiv.org/abs/2210.14222> CoRL 2022 | object-level 车辆+route IL；无施工物 token |
| PlanT 2.0 | （后续） | <https://arxiv.org/abs/2511.07292> | PlanT 2.0；未核验 |
| Roach | End-to-End Urban Driving by Imitating a RL Coach | <https://arxiv.org/abs/2108.08265> ICCV 2021 | 特权 BEV RL coach → DAgger |
| CIRL | Controllable Imitative RL for Vision-based Self-driving | <https://arxiv.org/abs/1807.03776> ECCV 2018 | 早期 IL+RL，CARLA 0.8 |
| PDM-Lite | PDM-Lite: A Rule-Based Planner for CARLA Leaderboard 2.0 | [DriveLM report](https://github.com/OpenDriveLab/DriveLM/blob/DriveLM-CARLA/docs/report.pdf) | 规则特权专家，38 场景 |
| Bench2Drive | Towards Multi-Ability Benchmarking of Closed-Loop E2E AD | <https://arxiv.org/abs/2406.03877> NeurIPS 2024 | 220 路线 / 44 场景 benchmark |
| MindDrive | VLA via Online RL（ORION 后续） | <https://arxiv.org/abs/2512.13636> ECCV 2026 | 双 LoRA 在线 RL VLA；0.5B/3B；B2D 80.59 DS |

## 备注

- Hydra-MDP 论文是 NAVSIM，不是 CARLA；仓库无代码/权重。
- Senna/VAD/SparseDrive 是 nuScenes 开环，不要与 CARLA 闭环指标混用。
- Think2Drive 官方代码/权重未公开；CaRL 有复现。
- Bench2Drive 数据 CC-BY-NC-ND；只做评测对照。
