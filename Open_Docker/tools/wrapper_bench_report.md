# IVFC 数据加载 wrapper 基准报告（仅基准，未点火正式训练）

## 0. 结论速览

- 官方训练脚本 `ivfc_sft.py` 与 `third_party/**` **未做任何修改**；全部改动在 wrapper 中用 import / monkeypatch / runpy 风格完成。
- `iter_batches` 是**纯 Python 迭代器**，完全不经过 `DataLoader`，因此 `--num-workers 4` 从未真正生效；每步 BEV 特征由主线程 `torch.load` 读取。
- `mmap_features=true` 导致每个 `.pt` 建立内存映射后随机读盘，并触发 swap（2 GiB swap 长期占满）。
- wrapper 用 `DataLoader(num_workers=4, pin_memory=True, prefetch_factor=4, persistent_workers=True)` + 全量 BEV payload 内存缓存（关闭 mmap）替换原取数路径；**采样器语义保持不变**（仍为 `build_sample_weights` + `WeightedRandomSampler`）。

> 性能与显存数字见下文各节（基准完成后填充）。

## 1. 特征体积评估（预加载前）

| 项 | 数值 |
|---|---|
| JSONL 行数 | 9,127 |
| bev_feature 路径全部可解析 | 是（0 missing） |
| 唯一 .pt 文件数 | 9,127 |
| 单文件体积 | 3.00 MiB（bev_grid 6×256×256 float32 = 1.5 MiB + history_rgb 4×3×256×512 uint8 = 1.5 MiB + 元数据） |
| 总文件体积 | **26.76 GiB**（28,733,009,891 bytes） |
| 预加载后进程 RSS | 27.39 GiB（未触及 40 GiB 红线） |
| 是否触发分批回退 | 否（26.76 GiB + 模型约 7 GiB < 40 GiB） |

说明：任务书给的 12–20 GiB 估计偏低；实测每文件 3 MiB，全量 26.76 GiB。

## 2. torch inductor / compile_worker 排查

- `TORCHINDUCTOR_CACHE_DIR`：**原环境未设置**（运行进程 `/proc/<pid>/environ` 与 `~/.bashrc`、`ivfc-model-env.sh` 均无此项）。默认目录 `/tmp/torchinductor_root1` 存在但仅 4 KiB（11-29 旧文件），未保存本次编译产物。
- `torch.compile` 来源：训练代码本身没有 `torch.compile`；唯一调用在官方 `Automot/mot/modeling/automot/qwen3vl_navit.py:28`：`flex_attention = torch.compile(flex_attention)`，在模块导入时编译一次。
- 是否每步重编译：否。观测到 8 个 `torch/_inductor/compile_worker` 进程在训练进程启动时拉起，训练期间始终 0% CPU（空闲常驻），日志无重复编译输出；600 ms/step 的稳态开销来自 BEV 取数而非重编译。
- wrapper 处理：**不禁用 torch.compile**，只设置 `TORCHINDUCTOR_CACHE_DIR=$WS/.cache/torchinductor_wrapper`，让后续进程复用同一缓存目录。

## 3. 主基准：b2gc + wrapper（100 步）

配置：`train/configs/ivfc_sft_bench_b2gc.yaml`（batch_size=2, grad_accum=8，有效 batch 16，gradient_checkpointing=true），
wrapper 强制 `mmap_features=False`，`output_dir=sft_out_wrapper_bench`，跑到 100 步立即中断，**未保存 final 权重**。

| 指标 | wrapper (b2gc) | 原基准 b2gc | 变化 |
|---|---|---|---|
| ms/step（99 个完整间隔均值） | **540.7 ms** | 600 ms | **-9.9%** |
| ms/step（中位数） | 517.2 ms | — | — |
| GPU 利用率（训练窗口采样） | 26–52%，中位 ~43% | 启动期 1% / 270 MHz | GPU 真正跑起来了 |
| GPU SM 频率 | 1980 MHz（满载时钟） | 270 MHz | — |
| 显卡功耗 | ~220 W | 44 W（空闲） | — |
| nvidia-smi 显存占用 | ~14,870 MiB ≈ **14.5 GiB** | ~14.9 GiB | 基本一致 |
| `max_memory_allocated` 峰值 | **13.39 GiB**（step 50/100 官方守卫日志） | 13.39 GiB | 不变 |
| 主线程 RSS（预加载结束） | 27.39 GiB | — | — |
| 主线程 RSS（模型加载期峰值） | ~52 GiB（含 safetensors 文件映射页；系统 available 始终 ≥14 GiB） | — | 见下方说明 |
| 主线程 RSS（训练结束） | 34.65 GiB | — | — |
| DataLoader worker 进程数 | **5**（1 主 + 4 worker，ps 实测 18 个采样点均为 5） | 1（num_workers 失效） | 修复 |
| CPU（ps 生命周期平均，5 进程求和） | ~46–50% | — | — |
| 预加载命中 | 9127/9127，fallback 0 | — | — |
| swap | 2047 MiB 全程未增长 | 1 GB（mmap 引起） | 不再恶化 |

说明：
1. **ms/step 只降约 10%**：IO 等待被消除（GPU 从 1%/270MHz 变成 43%/1980MHz），但剩余 540 ms/step 已是 GPU/CPU 计算瓶颈（BEV 编码 + packed forward + 梯度检查点），继续优化取数收益有限。
2. RSS 在模型加载阶段一度超过 40 GiB，原因是 safetensors 的文件映射页计入进程 RSS；系统 available 始终 ≥14 GiB，swap 未增长，**没有 OOM 风险**。预加载阶段本身严格停在 27.39 GiB，未触发分批回退。
3. `ps` 的 RSS 求和数据（~175 GiB）包含了 4 个 worker 通过 fork 继承的 COW 共享页，**不是物理内存占用**，不能相加解读。
4. wrapper 末尾读到的 `max_memory_allocated()=11.79 GiB` 偏低，是因为官方 `CudaMemoryGuard.empty_cache()` 会调用 `reset_peak_memory_stats()`；真实峰值以 step 50/100 日志的 **13.39 GiB** 为准。

## 4. 显存上限探测：b8 / b8nogc（50–100 步）

（待填充）

## 5. 安全与边界

- 未修改 `third_party/**`、未修改 `ivfc_sft_r12.yaml`、未启动正式训练服务。
- b8 探测设 22.5 GiB 显存红线，前 10 步超限或 OOM 立即停止；不触碰仿真、8765/8766 服务。
- 所有输出目录均为 `sft_out_wrapper_*` 基准目录，不写入正式权重目录。
