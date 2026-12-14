# LEAD/TFv6 训练可行性：3090 只能推理/小规模子集，不适合全量微调

更新：2026-12-12  
来源：`PCLA/pcla_agents/transfuserv6/lead/training/config_training.py`、`training/train.py`、项目内既有 4×H100 记录。只读；未跑训练/GPU。  
结论先行：LEAD/TFv6 的 CARLA 训练配置是 **batch 64、31 epochs、bf16、torch.compile、channel_last**，既有记录是 **4×H100**。按聚合显存粗略折算，RTX 3090 24GB 只能到 **~4–5 batch** 量级；31 epochs × 8,930 routes ≈ **276,830 route-epochs**。因此 **3090 只适合推理/小规模子集微调，不适合全量训练**。这是估算，不是实测。

---

## 1. 训练配置

`training/config_training.py`：

```python
def epochs(self):
    if self.carla_leaderboard_mode:
        return 31
    ...

def batch_size(self):
    if self.debug_mode:
        return 2
    return 64

use_mixed_precision_training = True   # bf16
use_zero_redundancy = False
prefetch_factor = 16
lr = 3e-4

def compile(self):
    return True

def channel_last(self):
    return True
```

- CARLA leaderboard 模式：**31 epochs**；
- 非 debug：**batch 64**；
- **bf16** 混合精度；
- **torch.compile**；
- **channel_last**；
- 无 ZeRO redundancy；
- prefetch 16。

---

## 2. 3090 粗算

既有记录：全量训练 **4×H100 80GB = 320GB** 聚合显存。

RTX 3090：**24GB**。

粗略 memory-only batch proxy：

```text
64 * 24 / 320 = 4.8
```

即 3090 可能在 **batch 4–5** 量级；实际还受 activation、sequence/queue、LiDAR/radar、编译缓存影响，可能更低。

训练量：

```text
31 epochs * 8,930 routes = 276,830 route-epochs
```

这不是“跑一晚”的规模。

CPU-only 校验：

```text
OK: LEAD/TFv6 training feasibility (CPU only).
  batch=64, epochs=31, bf16, compile, channel_last, prefetch=16
  4xH100 80GB = 320 GB; RTX 3090 = 24 GB
  rough memory-only batch proxy on 3090: 4.8
  31 epochs x 8930 routes = 276830 route-epochs
  => 3090 only inference/small subset; full fine-tune needs H100 cluster
```

注意：这是**粗略估算**，不是实测 batch/VRAM；没有跑训练。

---

## 3. 对 S5/S7 的结论

### S5 教师

- LEAD expert 仍然可用；
- 不需要训练学生；
- fixed-rig 只做记录；
- 传感器 rig 不匹配不影响教师控制。

### S7 学生

- 全量训练需要 H100 集群；
- 3090 只能：
  - 推理；
  - 小规模子集/LoRA 式 head 微调（如果架构支持）；
  - 单帧/短路线 smoke；
- 不建议把 LEAD/TFv6 作为 S7 首选；
- 传感器 rig 还需要 2L/4R → 1L/5R 适配（见 `LEAD_TFV6_SENSOR_GAP.md`）。

---

## 4. 参考

- `PCLA/pcla_agents/transfuserv6/lead/training/config_training.py`
- `PCLA/pcla_agents/transfuserv6/lead/training/train.py`
- `experiments/ad_models/test_lead_tfv6_train_feasibility.py`
- `LEAD_TFV6_SENSOR_GAP.md`、`SUMMARY.md`
