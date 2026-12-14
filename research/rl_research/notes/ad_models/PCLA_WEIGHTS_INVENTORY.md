# PCLA 预训练权重清单（HF dataset）

更新：2026-12-11  
来源：`PCLA/pcla_functions/download_weights.py` + HF dataset `MasoudJTehrani/PCLA` 文件列表（只读；未下载权重）。  
用途：确认哪些 agent 有可直接加载的 checkpoint，避免重复找权重；实际下载前需确认磁盘/带宽。

---

## 1. 下载机制

- 脚本：`PCLA/pcla_functions/download_weights.py`
- HF repo：`MasoudJTehrani/PCLA`，type=`dataset`
- 用法：
  ```bash
  python pcla_functions/download_weights.py --list
  python pcla_functions/download_weights.py --agents minddrive orion tt
  ```
- 使用 `huggingface_hub.snapshot_download`，支持断点续传；下载到 `pcla_agents/<folder>_pretrained/`。

---

## 2. Top-level 预训练目录

HF dataset 顶层文件夹（2026-07-21 文件列表）：

| 目录 | 对应 agent | 备注 |
|---|---|---|
| `carl_pretrained` | carl / carlv11 / roach / plant variant | 含 CaRL_PY_0_0 等 |
| `interfuser_pretrained` | if | `interfuser.pth.tar` |
| `lav_pretrained` | lav | 11 个文件 |
| `lmdrive_pretrained` | lmdrive | 7B LLaMA/LLaVA/Vicuna + R50 vision encoder |
| `minddrive_pretrained` | minddrive | Qwen2-0.5B / Qwen2.5-3B + pretrain_qformer |
| `neat_pretrained` | neat | aim_mt_bev/sem/sem_depth |
| `orion_pretrained` | orion | `Orion.pth` + pretrain_qformer |
| `plant2_pretrained` | plant2 | 3 个 `epoch=029_final_*.ckpt` |
| `plant_pretrained` | plant | 4 个 `last-v*.ckpt` |
| `simlingo_pretrained` | simlingo | `checkpoints/epoch=013.ckpt/pytorch_model.pt` |
| `transfuserv3_pretrained` | tfv3 | geometric/late fusion 多 seed |
| `transfuserv4_pretrained` | tfv4 | LAV 等多配置 |
| `transfuserv5_pretrained` | tfv5 | all_towns 等 |
| `transfuserv6_pretrained` | tfv6 | 4cameras_resnet34 等 25 个文件 |
| `tt_pretrained` | tt | `thinktwice.pth` |
| `wor_pretrained` | wor / lbc | leaderboard/nocrash 权重 |

---

## 3. 对后续测试的意义

- **S7 候选**：
  - MindDrive：`minddrive_pretrained`（Qwen2.5-3B / Qwen2-0.5B）可下载；
  - ORION：`orion_pretrained/Orion.pth` + `pretrain_qformer`；
  - SimLingo：`simlingo_pretrained/checkpoints/epoch=013.ckpt/pytorch_model.pt`；
  - TFv6：`transfuserv6_pretrained/4cameras_resnet34`（与 PCLA sensor pack 对应）。
- **S5 教师**：LEAD expert 不需要权重；CaRL 的 `carl_pretrained` 有；PDM-Lite 代码内。
- **ThinkTwice**：`tt_pretrained/thinktwice.pth`（515MB strict load）。
- **PlanT/PlanT 2.0**：`plant_pretrained` / `plant2_pretrained`；仍无施工物 token，不做 S5 教师。

---

## 4. 注意事项

- 文件列表只有名字，没有大小；下载前先确认磁盘/带宽（LMDrive 7B、TFv6 多 seed、CaRL 文件很多）。
- 这些是 PCLA 兼容权重，不一定与官方 HF 名称完全一致；以 `download_weights.py` 映射为准。
- 下载/加载属于 GPU/磁盘操作，需与主训练协调；本轮未下载。

---

## 5. 参考

- `PCLA/pcla_functions/download_weights.py`
- HF dataset：<https://huggingface.co/datasets/MasoudJTehrani/PCLA>
- `REPOS.md` / `licenses/LICENSE_LOG.md`
