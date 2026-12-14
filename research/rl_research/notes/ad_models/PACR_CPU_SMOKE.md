# PACR CPU smoke：released loss 在 S7 6×2 轨迹上可跑，straight=0，van/snow turn>0

更新：2026-12-14  
来源：`repos/ad_models/pacr/src/pacr/`（从 `lensfa-lzd/PACR` 快照的 `src/pacr`）、`experiments/ad_models/test_pacr_cpu_smoke.py`。**CPU-only**；`CUDA_VISIBLE_DEVICES=""`，未占 GPU、未跑 CARLA。  
结论先行：PACR 的 released loss 在 **S7 风格 6×2 waypoints** 上可以直接跑通：`[..., P, 2]`、P=4/6/30、batch/time `[2,3,6,2]→[2,3]`、float32/float64、backward 都正常；可行直线 loss=0，较激进 van/snow 转弯 loss≈**0.1565**、梯度≈**5.414**；非法 P/dtype/dt 会抛 `ValueError`。这证明 **6×2 输出形状/时间间隔契约兼容**，但不证明真实 S7 轨迹/车辆参数/训练收敛。

---

## 1. 环境

| 项 | 值 |
|---|---|
| Python | `/home/husky/anaconda3/envs/vla-adapter/bin/python` |
| torch | **2.7.1+cu128** |
| device | **cpu** |
| CUDA_VISIBLE_DEVICES | **""**（`torch.cuda.is_available()` False） |
| PACR source | `repos/ad_models/pacr/src/pacr/` |
| 线程 | `torch.set_num_threads(1)` |

不是 3090、不是 CUDA；只是 CPU 数值 smoke。

---

## 2. 测试与结果

| 测试 | 结果 |
|---|---|
| P=6 straight, passenger/dry | **0.0** |
| P=6 aggressive turn, passenger/dry | **0.0**（该样本在 envelope 内） |
| P=6 aggressive turn, van/snow | **0.1565182507** |
| van/snow turn grad abs sum | **5.4139814** |
| batch/time `[2,3,6,2]` | output **`[2,3]`**，mean 0.1565182 |
| P=4 / P=6 / P=30 straight | 全部 finite，0.0 |
| float64 van/snow turn | **0.1565182564**，dtype float64 |
| 4 vehicles ×3 roads | 全部 finite |
| P<4 | `ValueError` |
| last dim != 2 | `ValueError` |
| int dtype | `ValueError` |
| dt=0 | `ValueError` |

测试轨迹（ego frame，0.5s 间隔）：

```text
straight:
[[2.5,0],[5,0],[7.5,0],[10,0],[12.5,0],[15,0]]

aggressive turn:
[[2.5,0],[5,0],[7.5,0.2],[10,1.0],[12.5,2.8],[15,5.5]]
```

说明：

- straight 是 5 m/s 匀速直线，PACR=0；
- aggressive turn 对 passenger/dry 仍可行，但对 **van/snow** 超出 envelope，loss>0；
- 这与 PACR 的“只惩罚局部 rho>1”设计一致；
- 数值是 dummy trajectory 的 smoke，不是 CARLA 结果。

---

## 3. 对 S7 的意义

**兼容性：**

- S7 输出 6×2、0.5s 间隔，PACR 默认 `first_t=0.5, dt=0.5`，形状/时间契约匹配；
- `[...,P,2]` 支持 batch/time leading dims，适合训练时对多条轨迹/多帧求 loss；
- float32/float64 都支持；
- released `pyproject` 只要求 Python 3.8+/torch 2.4.1+；本地 torch 2.7.1 CPU 可跑。

**仍需验证：**

- 真实 S7 6×2 轨迹的 loss 分布/量级；
- IVFC 车辆参数（wheelbase、understeer、max steer/accel/jerk）与 PACR vehicle profile 的映射；
- `road` profile（dry/wet/snow）与 CARLA 天气/摩擦的对应；
- 训练时 loss weight=1.0 是否合适；
- 3090 训练/推理成本；
- 与 AlignDrive/SparseDriveV2/HiP-AD 的接口（输出是 ego-frame 还是 world-frame、是否含当前 pose）。

---

## 4. 限制

- 只在 CPU 上跑 released loss；
- 没有用真实 S7 轨迹/车辆参数；
- 没有训练/收敛实验；
- 没有 CARLA/闭环；
- 不能据此声称 PACR 在 IVFC 上有效，只能确认 **shape/grad/数值 smoke 通过**。

---

## 5. CPU-only 校验

```text
torch 2.7.1+cu128 cuda_available False
device cpu
P6 straight loss 0.0
P6 van/snow turn loss 0.15651825070381165 grad_abs_sum 5.4139814376831055
P6 passenger/dry turn loss 0.0
batch/time shape (2, 3) mean 0.15651823580265045
P4 straight loss 0.0
P6 straight loss 0.0
P30 straight loss 0.0
float64 van/snow turn loss 0.15651825637800276
vehicle/road grid ok: 4 vehicles x 3 roads
invalid input checks ok
OK: PACR CPU loss smoke (S7 6x2).
  P=4/6/30; batch [2,3,6,2] -> [2,3]; float32/float64
  feasible straight = 0; van/snow turn > 0; gradients finite
  no GPU/CARLA/weights
```

测试：`experiments/ad_models/test_pacr_cpu_smoke.py`。  
快照：`repos/ad_models/pacr/src/pacr/`。

---

## 6. 参考

- <https://github.com/lensfa-lzd/PACR>
- `PACR_NOTE.md`
- `repos/ad_models/pacr/{FACTS.json,pacr_loss.py,src/pacr/}`
- `experiments/ad_models/test_pacr_cpu_smoke.py`
