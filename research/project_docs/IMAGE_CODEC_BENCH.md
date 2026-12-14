# 图像编码开销实测（IVFC 分布式架构）

> 本机 CPU 基准测试，只新增脚本/文档；未改任何框架代码、未改协议、未联网、未运行 Docker/仿真、未触碰工作站。
> 脚本：`tools/image_codec_bench.py`。运行解释器：`python3`（系统 Python，带 Pillow）。

## 1. 测试环境

| 项目 | 值 |
| --- | --- |
| CPU | AMD Ryzen 9 8945HX with Radeon Graphics（16C / 32T，最高 5.446 GHz） |
| 系统 Python | 3.14.6（Anaconda），numpy 2.4.6，**Pillow 12.3.0** |
| conda 环境 `ivfc2026` | Python 3.10.22，numpy 1.26.4，**无 Pillow** |
| 链路估算 | 0.85 Gbps（用户给的实测区间 0.76–0.90 Gbps 取中值） |
| 计时 | `time.perf_counter()`，预热 2 次不计入，20 次计时；p95 = numpy 95 分位 |
| 测试时负载 | `load average ≈ 3`（机器上有其他 CARLA/Python 任务），PNG/zlib 的毫秒数有少量抖动 |

**重要环境事实**：`remote_backend.py` 的 `encode_array(image=True)` 在 `import PIL` 失败时会静默回退到 `raw + base64`。
如果客户端实际跑在没有 Pillow 的 conda `ivfc2026` 环境里，当前协议发出的不是 PNG 而是 raw，body 会从 MB 级涨到约 8 MB（见下表 raw 行）。
本基准用系统 `python3` 跑，代表"有 Pillow"的路径。

## 2. 合成数据与方法

- `rgb_sequence`：4 × `(256, 512, 3)` uint8，低频 sin/cos 结构 + 线性梯度 + 高斯噪声（默认 σ=4，高频幅度 12）。
- `bev_rgb`：默认 front 全分辨率 `(900, 1600, 3)`；`--crop-bev` 时模拟客户端裁剪为 `(384, 1024, 3)`；
  `--crop-compare` 则**真实切** `bev_full[:384, 288:1312, :]`（顶部 384 行、水平居中 1024 列）。
- `lidar_bev`：`(1, 256, 256)` float32，2400 个稀疏非零点。其 raw+base64 固定约 **341 KB**，是常被忽略的固定开销。
- 纯噪声会让压缩率虚高，所以数据带明确空间相关结构；另提供 `--quant-levels 8 --noise-sigma 1`
  把像素量化为 8 个离散色阶，模拟语义 BEV 的块平坦区域（更接近真实请求的可压缩性）。
- 编码组合：`png`（Pillow PNG）、`jpeg80/85/90`（Pillow JPEG）、`raw`（tobytes）、`zlib`（zlib level 6）；
  非图像数组在 png/jpeg/raw 模式下走 raw+base64，zlib 模式下走 zlib+base64。
- 体积口径：base64 字符串总长度；JSON body = `json.dumps(...).encode('utf-8')` 的实际字节数（含 shape/dtype 等元数据，仅多约 0.5 KB）。
- 传输时间口径：`body_bytes × 8 / 0.85e9 × 1000` ms（不含 TCP 慢启动/握手，属乐观估计）。

## 3. 实测结果

### 3.1 当前行为：传 900×1600 全分辨率 BEV，`--iters 20 --mode all`

```
    mode   enc_mean   enc_p95  base64KB   jsonKB   gzipKB    tx_ms  total_ms
  jpeg80      3.694     3.757     562.6    563.1    177.1    5.427     9.121
  jpeg85      3.865     3.892     623.7    624.2    224.5    6.016     9.881
  jpeg90      4.198     4.236     753.0    753.5    323.1    7.262    11.460
     raw      4.001     4.085    8014.3   8014.8   5218.3   77.244    81.245
    zlib    139.475   141.655    6732.0   6732.5   5099.4   64.885   204.361
     png    223.096   226.748    4718.9   4719.4   3331.0   45.484   268.579
```

PNG 单步编码各数组均值：`rgb0=14.817 rgb1=14.735 rgb2=14.577 rgb3=14.755 bev_rgb=164.003 lidar_bev=0.197` ms。
**编码瓶颈是 BEV 的 900×1600 PNG（164 ms，占 73%）**，不是 4 帧小图。

### 3.2 客户端先裁成 384×1024，`--iters 20 --mode all --crop-bev`

```
    mode   enc_mean   enc_p95  base64KB   jsonKB   gzipKB    tx_ms  total_ms
  jpeg80      1.948     2.118     446.8    447.3     91.5    4.310     6.258
  jpeg85      2.017     2.175     475.4    475.9    113.6    4.586     6.604
  jpeg90      2.098     2.113     535.8    536.3    159.8    5.169     7.266
     raw      1.938     2.100    3925.3   3925.8   2452.5   37.836    39.774
    zlib     66.844    71.363    3168.1   3168.6   2399.8   30.538    97.381
     png    105.511   109.890    2389.9   2390.4   1567.6   23.038   128.549
```

PNG 各数组均值：`rgb0≈14.8×4 bev_rgb=45.694 lidar_bev=0.195` ms。
裁 BEV 让 PNG 编码 223→105 ms、body 4719→2390 KB、总耗时 269→129 ms。

### 3.3 A/B 场景对照（默认梯度+噪声），`--iters 20 --crop-compare`

```
                scenario    bev_shape   enc_ms  enc_p95    b64_KB   json_KB    tx_ms  total_ms  size_vs_A  time_vs_A
              A_full_png     900x1600  226.243  231.408    4718.9    4719.4   45.484   271.726      +0.0%      +0.0%
              B_crop_png     384x1024  106.843  112.529    2387.4    2387.8   23.013   129.856     +49.4%     +52.2%
    C_crop_rgbJ85_bevPNG     384x1024   47.583   50.549    1292.6    1293.0   12.462    60.045     +72.6%     +77.9%
    D_crop_rgbJ90_bevPNG     384x1024   48.956   52.339    1327.2    1327.6   12.795    61.751     +71.9%     +77.3%
           E_crop_allJ85     384x1024    2.004    2.203     475.1    475.6    4.583     6.587     +89.9%     +97.6%
           F_crop_allJ90     384x1024    2.121    2.203     535.3    535.8    5.163     7.284     +88.7%     +97.3%
              G_crop_raw     384x1024    1.994    2.240    3925.3    3925.8   37.836    39.829     +16.8%     +85.3%
              H_crop_zlib     384x1024   68.316   70.709    3117.7    3118.2   30.052    98.368     +33.9%     +63.8%

Crop effect (A -> B, PNG): body 2387.4 KB vs 4718.9 KB (-49.4%), encode 106.8 ms vs 226.2 ms (-52.8%), total 129.9 ms vs 271.7 ms (-52.2%).
```

含义：
- A = 当前行为（全分辨率 BEV，服务端裁剪）；B = 客户端裁剪后仍用 PNG；
- C/D = 客户端裁剪 + RGB 帧 JPEG q85/q90 但 BEV 仍 PNG（混合方案）；
- E/F = 客户端裁剪 + RGB 与 BEV 全部 JPEG q85/q90；
- G/H = 客户端裁剪 + raw / zlib。

### 3.4 更接近真实可压缩性的语义 BEV，`--crop-compare --quant-levels 8 --noise-sigma 1`

```
                scenario    bev_shape   enc_ms  enc_p95    b64_KB   json_KB    tx_ms  total_ms  size_vs_A  time_vs_A
              A_full_png     900x1600  102.354  107.592     772.6    773.1    7.451   109.805      +0.0%      +0.0%
              B_crop_png     384x1024   48.129   50.033     543.5    544.0    5.243    53.372     +29.7%     +51.4%
    C_crop_rgbJ85_bevPNG     384x1024   22.627   23.339     525.8    526.3    5.072    27.700     +31.9%     +74.8%
    D_crop_rgbJ90_bevPNG     384x1024   21.587   24.919     561.7    562.2    5.418    27.005     +27.3%     +75.4%
           E_crop_allJ85     384x1024    2.061    2.100     512.5    513.0    4.944     7.005     +33.7%     +93.6%
           F_crop_allJ90     384x1024    2.207    2.237     574.0    574.5    5.537     7.744     +25.7%     +92.9%
              G_crop_raw     384x1024    1.921    1.951    3925.3   3925.8   37.836    39.757    -408.1%     +63.8%
              H_crop_zlib     384x1024   36.610   38.100     221.8    222.3    2.143    38.752     +71.3%     +64.7%

Crop effect (A -> B, PNG): body 543.5 KB vs 772.6 KB (-29.7%), encode 48.1 ms vs 102.4 ms (-53.0%), total 53.4 ms vs 109.8 ms (-51.4%).
```

说明：数据量化的语义图里 zlib 反而给出最小 body（222 KB，稀疏 lidar + 平坦色块很适合 DEFLATE），
但编码要 36 ms，仍慢于 JPEG。此组 A 的 body 772 KB 比用户报告的 ~364 KB 大，主要因为我们保留了
`lidar_bev` 的 raw+base64（固定 ~341 KB）和小帧的噪声；**不影响相对结论**。

## 4. 结论

1. **编码成本**：PNG 是大头。全分辨率 BEV 单张 164 ms，裁后 46 ms；4 帧 256×512 PNG 各约 15 ms。
   JPEG q85 全部图像仅 2.0 ms（裁后）/3.9 ms（全分辨率），比 PNG 快 **约 50–100 倍**。
   raw 最快（~2 ms）但体积最大；zlib 最慢（67–139 ms）。
2. **传输 vs 编码主导性**（0.85 Gbps）：
   - PNG 全分辨率：编码 223 ms vs 传输 45 ms → **编码主导**（约 5:1）。
   - PNG 裁剪后：编码 106 ms vs 传输 23 ms → **仍编码主导**。
   - 真实平坦数据 PNG：编码 102 ms vs 传输 7.5 ms → **编码压倒性主导**（约 14:1）。
   - JPEG q85 裁剪后：编码 2.0 ms vs 传输 4.6 ms → **传输略主导**；此时继续降体积仍有收益。
   - raw 裁剪后：编码 1.9 ms vs 传输 37.8 ms → **传输主导**。
3. **客户端裁剪的收益**：PNG 下 body -49%、总耗时 -52%（默认数据）；语义图下 body -30%、总耗时 -51%。
   叠加 JPEG q85 后总耗时相对当前行为下降 **约 90%**（271.7 → 6.6 ms，默认数据）。
   结论：**强烈建议客户端先裁剪到 384×1024 再编码**，且裁掉的是服务端本来就要丢弃的像素，零信息损失。
4. **编码格式推荐**：
   - 首选 **JPEG quality=85**（E：裁后 475 KB / 6.6 ms 总耗时），速度快、体积比 PNG 小 80%。
   - 但 JPEG 有损：BEV 若是语义分割/离散色块，需先验证 BEV encoder 的精度容忍度。
   - 保守方案 **C**（BEV 用 PNG 保无损、RGB 帧用 JPEG85）：1293 KB / 60 ms，仍比当前行为省 78% 时间。
   - 若客户端环境是没有 Pillow 的 conda env，当前协议会回退 raw（8 MB / 81 ms），**必须先解决 Pillow 可用性**。
5. **gzip 整体 HTTP body**（已测体积，未测 CPU 开销）：PNG body 减 29%（4719→3331 KB），
   JPEG85 减 64%（624→225 KB）。若服务端框架已开启 gzip，可作为零协议改动的补充优化；
   但 JSON 里的 base64 已对 zlib 不友好，收益有限。
6. **zlib 不推荐**：CPU 编码 67–139 ms，比 JPEG 慢两个数量级；只在"语义块图 + 稀疏 lidar"下体积最小，
   性价比不如 JPEG，除非带宽极低且 CPU 空闲。

## 5. 协议影响（已实现：客户端预裁剪）

"客户端先裁剪、仍用 PNG" 已落地，详见 **`docs/BEV_PRE_CROP_PROTOCOL.md`**：

- 客户端 `encode_model_input()` 先把 `bev_rgb` 裁成 384×1024，并置
  `bev_pre_cropped=true`；已是该尺寸时不重复裁剪，同样标记 true；
- 服务端 `remote_model_service.py` 读取该字段：`true` 时校验 shape 恰为
  `[384,1024,3]`，直接使用图像、不再额外裁剪；`false`/缺失保持旧行为；
- 两端必须同步这两个文件。旧服务端忽略未知字段后，其内部裁剪对 384×1024 图
  是 `side=0` 的 no-op，**不会二次裁剪出错**，只是没有显式校验与 `meta` 回显；
- `automot_backend.py` 未改动，本地 `automot` 后端行为不变。

JPEG（`encode_array(image=True)` 支持 quality 参数）**尚未实现**，本轮只做零信息
损失的预裁剪；上面的 E/F 行仍是后续可选优化，需要额外的有损精度验证与两端同步。

## 6. 复现命令

```bash
cd /home/husky/IdeaProjects/ivfc2026/Open_Docker
python3 tools/image_codec_bench.py --iters 20 --mode all
python3 tools/image_codec_bench.py --iters 20 --mode all --crop-bev
python3 tools/image_codec_bench.py --iters 20 --crop-compare
python3 tools/image_codec_bench.py --iters 20 --crop-compare --quant-levels 8 --noise-sigma 1
python3 tools/image_codec_bench.py --iters 20 --mode all --json
```
