# SparseDriveV2 B2D 推理资产：全 HF repo 5.85 GiB，但 CARLA 闭环只要 0.862 GiB

更新：2026-12-14  
来源：HF `wenchaosun/SparseDriveV2` 元数据、`repos/ad_models/sparsedrivev2/team_code/sparsedrive_b2d_agent.py`、`projects/configs/sparsedrive_stage2.py`。只读/CPU；未下载权重、未跑 CARLA/GPU。  
结论先行：SparseDriveV2 的 HF repo 总共 **6,279,914,505 B / 5.85 GiB**，但 **CARLA 闭环推理**只需要 **stage2 checkpoint + 6 个 B2D anchor**，合计 **925,228,268 B / 0.862 GiB**。`b2d_infos_train.pkl`（3.11 GB）、`b2d_infos_val.pkl`（186 MB）、NAVSIM checkpoints（1.08 GB）和非 B2D trajectory（67 MB）不是 CARLA agent 的推理依赖。3090 staging 可以只拉 0.86 GiB 子集，避免 4.99 GiB 无关资产。

---

## 1. 全 repo 文件

| 文件 | 大小 | CARLA 推理需要？ |
|---|---:|---|
| `sparsedrive_small_b2d_stage2.pth` | **887,103,732 B** | **是** |
| `path_1m_pts_15_1024_b2d_new_ego.npy` | 245,888 B | **是** |
| `vel_seq_K256_t30.npy` | 6,272 B | **是** |
| `trajectory_1024_256_b2d.npz` | 37,749,272 B | **是** |
| `kmeans_det_900.npy` | 79,328 B | **是** |
| `kmeans_map_100.npy` | 32,128 B | **是** |
| `kmeans_motion_6.npy` | 11,648 B | **是** |
| `b2d_infos_train.pkl` | 3,113,168,056 B | 否（训练/离线） |
| `b2d_infos_val.pkl` | 186,099,275 B | 否（CARLA agent 不读；离线评分可能用） |
| `sparsedrive_navsimv1_92p2.ckpt` | 536,373,288 B | 否（NAVSIM） |
| `sparsedrive_navsimv2_90p3.ckpt` | 542,724,808 B | 否（NAVSIM） |
| `trajectory_1024_256.npz` | 67,109,400 B | 否（非 B2D 变体） |
| `path_1024.npy` | 1,228,928 B | 否（stage2 B2D config 未引用） |
| `velocity_256.npy` | 16,512 B | 否（stage2 B2D config 未引用） |
| `sparsedrive_small_b2d_stage1.pth` | 907,962,561 B | 否（stage2 推理） |
| README/.gitattributes | 3,409 B | 否 |

**CARLA 推理子集**：

```text
887,103,732 + 245,888 + 6,272 + 37,749,272 + 79,328 + 32,128 + 11,648
= 925,228,268 B = 0.862 GiB
```

全 repo：**6,279,914,505 B = 5.85 GiB**；子集节省 **5,354,686,237 B ≈ 4.99 GiB**。

---

## 2. 代码证据

`team_code/sparsedrive_b2d_agent.py`：

```python
cfg = Config.fromfile(self.config_path)
model = build_detector(cfg.model, ...)
checkpoint = load_checkpoint(model, self.ckpt_path, map_location='cpu', strict=True)
self.model = MMDataParallel(model, device_ids=[self.gpu_rank])
```

- 没有 `build_dataset`；
- 没有 `ann_file` / `b2d_infos` 引用；
- 只用 `cfg.test_pipeline` 和 `cfg.data_aug_conf`；
- **`strict=True`**：config 架构必须与 checkpoint 完全匹配，否则加载直接失败。

`projects/configs/sparsedrive_stage2.py`：

- `lat` anchor：`data/kmeans/path_1m_pts_15_1024_b2d_new_ego.npy`；
- `lon` anchor：`data/kmeans/vel_seq_K256_t30.npy`；
- `traj` anchor：`data/kmeans/trajectory_{lat_fut_mode}_{lon_fut_mode}_b2d.npz`；
- det/map/motion anchors：`data/kmeans/kmeans_det_900.npy`、`kmeans_map_100.npy`、`kmeans_motion_6.npy`；
- `ann_file` 只在 `data.train/val/test` 段出现，agent 不构建 dataset，所以不触发。

---

## 3. Staging 建议

最小 CARLA 闭环 staging：

```text
<sparsedrivev2_repo>/
  projects/configs/sparsedrive_stage2.py
  team_code/
  data/kmeans/
    path_1m_pts_15_1024_b2d_new_ego.npy
    vel_seq_K256_t30.npy
    trajectory_1024_256_b2d.npz
    kmeans_det_900.npy
    kmeans_map_100.npy
    kmeans_motion_6.npy
  ckpt/sparsedrive_small_b2d_stage2.pth
```

- anchor 路径是 **相对 repo/CWD 的 `data/kmeans/`**；不放在该位置就必须改 config 或建 symlink；
- checkpoint 路径由 `path_to_conf_file.split('+')[1]` 传入；
- 环境仍需要 mmcv/mmdet3d/torch 和 B2D/CARLA 依赖，本检查不覆盖；
- **不要**为了 CARLA 推理下载 `b2d_infos_train.pkl`（3.11 GB）。

如果要 **训练/微调** 或 **离线评分**，才需要 `b2d_infos_train.pkl` / `b2d_infos_val.pkl`；CARLA agent 本身不读。

---

## 4. CPU-only 校验

```text
OK: SparseDriveV2 B2D inference asset subset (CPU only).
  full HF repo: 6,279,914,505 B / 5.85 GiB
  CARLA eval subset: 925,228,268 B / 0.862 GiB
  checkpoint 887,103,732 B + 6 B2D anchors
  agent: Config + build_detector + strict load_checkpoint; no ann_file/build_dataset
  training/offline scoring may still need b2d_infos_*.pkl
```

元数据：`experiments/ad_models/sparsedrivev2_eval_assets.json`。  
测试：`experiments/ad_models/test_sparsedrivev2_eval_assets.py`。

---

## 5. 证明了什么 / 没证明什么

### 证明

- 全 HF repo 6.28 GB / 5.85 GiB；CARLA 推理子集 925,228,268 B / 0.862 GiB；
- agent 不构建 dataset、不读 `ann_file`/`b2d_infos`；
- 6 个 B2D anchor 是模型构造必需项；
- `strict=True` 加载；
- 训练/离线评分资产与 CARLA 推理资产可以分开。

### 没证明

- 本地加载 checkpoint/模型成功；
- CARLA 闭环可跑；
- 3090 显存/延迟；
- `b2d_infos_val.pkl` 在离线评分中的具体用途；
- 权重 license（仍按 `SPARSEDRIVEV2_LICENSE_AUDIT.md`：HF 权重无声明）。

---

## 6. 对 S7 的影响

1. **3090 staging 可减到 ~0.86 GiB**（不含代码/env/CARLA/B2D 数据），不必拉全 repo。
2. **strict=True** 仍是最大风险：config/checkpoint 必须来自同一发布；不要在未验证时改 head/anchor。
3. anchor 路径必须按 `data/kmeans/` 摆放；这是最容易踩的运行时错误。
4. 训练/离线评分另算：`b2d_infos_train.pkl` 3.11 GB、val 186 MB；如果只在 CARLA 闭环跑，不下载。
5. 权重 license 仍未解决；资产子集优化不改变 license 结论。

---

## 7. 参考

- <https://huggingface.co/wenchaosun/SparseDriveV2>
- `repos/ad_models/sparsedrivev2/team_code/sparsedrive_b2d_agent.py`
- `repos/ad_models/sparsedrivev2/projects/configs/sparsedrive_stage2.py`
- `experiments/ad_models/sparsedrivev2_eval_assets.json`
- `experiments/ad_models/test_sparsedrivev2_eval_assets.py`
- `S7_6V_CHECKPOINT_INVENTORY.md`、`SPARSEDRIVEV2_LICENSE_AUDIT.md`
