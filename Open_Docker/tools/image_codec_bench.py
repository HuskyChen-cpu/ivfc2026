#!/usr/bin/env python3
"""本地图像/数组编码开销基准（不依赖新 pip 包，不联网，不改框架代码）。

背景：新分布式架构每步要把下列数组从本机发到工作站：
  - rgb_sequence: 4 x RGB uint8 (256, 512, 3)
  - bev_rgb:      1 x front 全分辨率 RGB (900, 1600, 3)，服务侧会裁成 384x1024
  - lidar_bev:    float32 (1, 256, 256)

对比编码方式（--mode）：
  png      : RGB 走 Pillow PNG，lidar 走 raw bytes；再 base64
  jpeg80   : RGB 走 Pillow JPEG quality=80，lidar 走 raw bytes；再 base64
  jpeg85   : RGB 走 Pillow JPEG quality=85，lidar 走 raw bytes；再 base64
  jpeg90   : RGB 走 Pillow JPEG quality=90，lidar 走 raw bytes；再 base64
  raw      : 所有数组直接 tobytes()；再 base64（当前“无 Pillow 回退”路径）
  zlib     : 所有数组 tobytes() 后 zlib(level=6) 压缩；再 base64
  all      : 依次跑上面所有可用模式

用法示例：
  python3 tools/image_codec_bench.py --iters 20 --mode all
  python3 tools/image_codec_bench.py --iters 20 --mode all --crop-bev
  python3 tools/image_codec_bench.py --iters 20 --crop-compare
  python3 tools/image_codec_bench.py --iters 20 --crop-compare --quant-levels 8 --noise-sigma 1
  python3 tools/image_codec_bench.py --iters 20 --mode all --json

--crop-compare 做 A/B 对照：A 传 900x1600 全分辨率 BEV（服务端裁剪），
B~F 在客户端先裁成顶部 384 行 + 水平居中 1024 列（1024x384 RGB）再编码，
并提供 RGB 帧 JPEG q85/q90 的混合/全量压缩方案。
"""

from __future__ import annotations

import argparse
import base64
import gzip
import io
import json
import sys
import time

try:
    import numpy as np
except ImportError:  # numpy 是必需项
    sys.stderr.write("ERROR: numpy is required but not importable.\n")
    raise

try:
    from PIL import Image  # type: ignore
    HAS_PIL = True
    PIL_VERSION = getattr(Image, "__version__", "unknown")
except Exception:  # 无 Pillow 时只跳过 PNG/JPEG
    Image = None  # type: ignore
    HAS_PIL = False
    PIL_VERSION = None

# 1GbE 实测 0.76~0.90 Gbps，取中值 0.85 Gbps 估算传输时间
LINK_GBPS = 0.85

# 各模式里 lidar_bev 的编码方式：png/jpeg/raw 走 raw，zlib 走 zlib
IMAGE_MODES = ("png", "jpeg80", "jpeg85", "jpeg90")
ALL_MODES = ("png", "jpeg80", "jpeg85", "jpeg90", "raw", "zlib")

# BEV 裁剪参数：front 全分辨率 900x1600 -> 顶部 384 行 + 水平居中 1024 列
BEV_CROP_H, BEV_CROP_W = 384, 1024
BEV_CROP_X0 = (1600 - BEV_CROP_W) // 2  # 288


def crop_bev_full(bev_full: "np.ndarray") -> "np.ndarray":
    """服务端 crop_array 的等价操作：顶部 384 行 + 水平居中 1024 列。"""
    return bev_full[:BEV_CROP_H, BEV_CROP_X0:BEV_CROP_X0 + BEV_CROP_W, :].copy()


# --------------------------------------------------------------------------- #
# 合成数据：尽量接近真实（空间相关的渐变 + 噪声，稀疏 lidar）
# --------------------------------------------------------------------------- #
def _spatial_rgb(
    h: int,
    w: int,
    rng: "np.random.Generator",
    *,
    noise_sigma: float = 4.0,
    hf_amp: float = 12.0,
    quant_levels: int = 0,
) -> "np.ndarray":
    """生成 (h, w, 3) uint8：低频空间相关结构 + 适度高频噪声。

    全零/纯噪声都会让压缩率虚高；这里用 sin/cos 低频 + 线性梯度模拟
    车载相机图像的空间相关性，再叠加传感器噪声。
    ``quant_levels>0`` 时把像素量化到 N 个离散色阶，用于模拟 BEV 语义图
    那种大块平坦区域（真实请求约 364KB 对应 quant_levels=8, sigma=1）。
    """
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    base = (
        0.30 * (xx / w) * 255.0
        + 0.25 * (yy / h) * 255.0
        + 55.0 * np.sin(xx / 43.0) * np.cos(yy / 57.0)
        + hf_amp * np.sin(xx / 9.0 + yy / 11.0)
    )
    out = np.empty((h, w, 3), dtype=np.uint8)
    for c in range(3):
        noise = rng.normal(0.0, noise_sigma, size=(h, w)).astype(np.float32)
        v = np.clip(base + c * 13.0 + noise, 0, 255)
        if quant_levels > 0:
            step = 256.0 / quant_levels
            v = np.floor(v / step) * step
        out[..., c] = v.astype(np.uint8)
    return out


def _sparse_lidar(rng: "np.random.Generator") -> "np.ndarray":
    """生成稀疏非零的 float32 (1, 256, 256) lidar BEV。"""
    arr = np.zeros((1, 256, 256), dtype=np.float32)
    n = 2400
    ys = rng.integers(0, 256, size=n)
    xs = rng.integers(0, 256, size=n)
    arr[0, ys, xs] = rng.random(n).astype(np.float32) * 3.0
    return arr


def make_data(
    crop_bev: bool,
    seed: int = 1234,
    *,
    noise_sigma: float = 4.0,
    hf_amp: float = 12.0,
    quant_levels: int = 0,
):
    rng = np.random.default_rng(seed)
    kw = dict(noise_sigma=noise_sigma, hf_amp=hf_amp, quant_levels=quant_levels)
    rgb_sequence = [_spatial_rgb(256, 512, rng, **kw) for _ in range(4)]
    bev_shape = (384, 1024) if crop_bev else (900, 1600)
    bev_rgb = _spatial_rgb(bev_shape[0], bev_shape[1], rng, **kw)
    lidar_bev = _sparse_lidar(rng)
    return rgb_sequence, bev_rgb, lidar_bev


# --------------------------------------------------------------------------- #
# 编码原语：返回 base64 字符串，并记录原始字节数
# --------------------------------------------------------------------------- #
def _b64(buf: bytes) -> str:
    return base64.b64encode(buf).decode("ascii")


def encode_image(img: "np.ndarray", mode: str) -> str:
    if mode == "png":
        buf = io.BytesIO()
        Image.fromarray(img).save(buf, format="PNG")
        return _b64(buf.getvalue())
    if mode in ("jpeg80", "jpeg85", "jpeg90"):
        q = {"jpeg80": 80, "jpeg85": 85, "jpeg90": 90}[mode]
        buf = io.BytesIO()
        Image.fromarray(img).save(buf, format="JPEG", quality=q)
        return _b64(buf.getvalue())
    if mode == "raw":
        return _b64(np.ascontiguousarray(img).tobytes())
    if mode == "zlib":
        import zlib
        return _b64(zlib.compress(np.ascontiguousarray(img).tobytes(), level=6))
    raise ValueError(f"unknown image mode: {mode}")


def encode_lidar(arr: "np.ndarray", mode: str) -> str:
    raw = np.ascontiguousarray(arr).tobytes()
    if mode == "zlib":
        import zlib
        return _b64(zlib.compress(raw, level=6))
    # png/jpeg/raw 模式下 lidar 都走 raw+base64（与当前协议一致）
    return _b64(raw)


# --------------------------------------------------------------------------- #
# 统计辅助
# --------------------------------------------------------------------------- #
def mean(vals) -> float:
    return float(np.mean(vals))


def p95(vals) -> float:
    return float(np.percentile(vals, 95))


def transfer_ms(nbytes: int) -> float:
    """按 0.85 Gbps 估算传输 nbytes 字节的毫秒数。"""
    return nbytes * 8.0 / (LINK_GBPS * 1e9) * 1000.0


# --------------------------------------------------------------------------- #
# 单个模式跑 iters 次，汇总统计
# --------------------------------------------------------------------------- #
def bench_mode(
    mode: str,
    data,
    iters: int,
    warmup: int,
    *,
    bev_mode: str | None = None,
    lidar_mode: str | None = None,
) -> dict:
    """跑一个编码组合。

    mode      : 4 帧 RGB 的编码方式
    bev_mode  : BEV RGB 的编码方式（默认与 mode 相同）
    lidar_mode: lidar float32 的编码方式（默认 raw，zlib 场景显式传 zlib）
    """
    rgb_sequence, bev_rgb, lidar_bev = data
    bev_mode = bev_mode or mode
    # 纯 zlib 模式下 lidar 也压缩；其余模式 lidar 走 raw（与当前协议一致）
    lidar_mode = lidar_mode or ("zlib" if mode == "zlib" and bev_mode == "zlib" else "raw")
    combo = f"{mode}/{bev_mode}/{lidar_mode}"

    # 预热：排除首次 PIL import / codec 初始化的冷启动开销
    for _ in range(warmup):
        for f in rgb_sequence:
            encode_image(f, mode)
        encode_image(bev_rgb, bev_mode)
        encode_lidar(lidar_bev, lidar_mode)

    total_times = []
    rgb_times = [[] for _ in range(4)]
    bev_times = []
    lidar_times = []
    last_payload = None

    for _ in range(iters):
        t0 = time.perf_counter()
        parts = []
        for i, f in enumerate(rgb_sequence):
            t = time.perf_counter()
            parts.append(encode_image(f, mode))
            rgb_times[i].append((time.perf_counter() - t) * 1000.0)
        t = time.perf_counter()
        parts.append(encode_image(bev_rgb, bev_mode))
        bev_times.append((time.perf_counter() - t) * 1000.0)
        t = time.perf_counter()
        parts.append(encode_lidar(lidar_bev, lidar_mode))
        lidar_times.append((time.perf_counter() - t) * 1000.0)
        total_times.append((time.perf_counter() - t0) * 1000.0)

        # 复刻协议形状，度量真实 JSON body 体积
        last_payload = {
            "rgb_sequence": [
                {"format": mode, "shape": list(f.shape), "dtype": "uint8", "data": parts[i]}
                for i, f in enumerate(rgb_sequence)
            ],
            "bev_rgb": {"format": bev_mode, "shape": list(bev_rgb.shape), "dtype": "uint8", "data": parts[4]},
            "lidar_bev": {"format": lidar_mode, "shape": list(lidar_bev.shape), "dtype": "float32", "data": parts[5]},
        }

    assert last_payload is not None
    base64_bytes = sum(len(x["data"]) for x in last_payload["rgb_sequence"])
    base64_bytes += len(last_payload["bev_rgb"]["data"])
    base64_bytes += len(last_payload["lidar_bev"]["data"])

    body = json.dumps(last_payload, ensure_ascii=False).encode("utf-8")
    body_bytes = len(body)
    gzip_bytes = len(gzip.compress(body, compresslevel=6))

    enc_mean = mean(total_times)
    tx_ms = transfer_ms(body_bytes)
    return {
        "mode": mode,
        "combo": combo,
        "bev_shape": list(bev_rgb.shape),
        "encode_mean_ms": enc_mean,
        "encode_p95_ms": p95(total_times),
        "per_array_mean_ms": {
            "rgb0": mean(rgb_times[0]),
            "rgb1": mean(rgb_times[1]),
            "rgb2": mean(rgb_times[2]),
            "rgb3": mean(rgb_times[3]),
            "bev_rgb": mean(bev_times),
            "lidar_bev": mean(lidar_times),
        },
        "base64_bytes": base64_bytes,
        "json_body_bytes": body_bytes,
        "gzip_body_bytes": gzip_bytes,
        "transfer_ms": tx_ms,
        "total_ms": enc_mean + tx_ms,
        "iters": iters,
        "warmup": warmup,
    }


# --------------------------------------------------------------------------- #
# 输出
# --------------------------------------------------------------------------- #
def _kb(nbytes: int) -> float:
    return nbytes / 1024.0


def print_human(results, crop_bev: bool, machine: dict, synth: dict) -> None:
    print("=" * 78)
    print("IVFC image/array codec benchmark (local CPU only)")
    print("=" * 78)
    print(f"CPU: {machine['cpu']}")
    print(f"Python: {machine['python']} | numpy: {machine['numpy']}")
    print(f"Pillow: {machine['pillow']} | link: {LINK_GBPS} Gbps")
    print(f"bev_rgb shape: {'384x1024 (client-cropped)' if crop_bev else '900x1600 (full)'}")
    print(f"iters: {results[0]['iters']} (warmup {results[0]['warmup']})")
    print(
        f"synthetic data: noise_sigma={synth['noise_sigma']} "
        f"hf_amp={synth['hf_amp']} quant_levels={synth['quant_levels']}"
    )
    if not HAS_PIL:
        print("NOTE: Pillow not available -> PNG/JPEG modes skipped; raw/zlib still measured.")
    print()

    for r in results:
        print(f"--- mode={r['mode']} ---")
        print(f"  encode total : mean {r['encode_mean_ms']:.3f} ms | p95 {r['encode_p95_ms']:.3f} ms")
        pa = r["per_array_mean_ms"]
        print(
            "  per-array    : "
            + " ".join(f"{k}={v:.3f}" for k, v in pa.items())
            + " ms (mean)"
        )
        print(
            f"  size         : base64 {_kb(r['base64_bytes']):.1f} KB | "
            f"json body {_kb(r['json_body_bytes']):.1f} KB | "
            f"gzip body {_kb(r['gzip_body_bytes']):.1f} KB"
        )
        print(
            f"  transfer     : {r['transfer_ms']:.3f} ms @ {LINK_GBPS} Gbps | "
            f"encode+transfer {r['total_ms']:.3f} ms"
        )
        print()

    print("=== summary (sorted by total ms) ===")
    print(f"{'mode':>8} {'enc_mean':>10} {'enc_p95':>9} {'base64KB':>9} {'jsonKB':>8} {'gzipKB':>8} {'tx_ms':>8} {'total_ms':>9}")
    for r in sorted(results, key=lambda x: x["total_ms"]):
        print(
            f"{r['mode']:>8} {r['encode_mean_ms']:>10.3f} {r['encode_p95_ms']:>9.3f} "
            f"{_kb(r['base64_bytes']):>9.1f} {_kb(r['json_body_bytes']):>8.1f} "
            f"{_kb(r['gzip_body_bytes']):>8.1f} {r['transfer_ms']:>8.3f} {r['total_ms']:>9.3f}"
        )


def run_scenarios(data_full, iters: int, warmup: int) -> tuple[list[dict], list[str]]:
    """A/B 对照：全分辨率 BEV vs 客户端裁剪后再编码；RGB 可选 JPEG q85/q90。"""
    rgb_sequence, bev_full, lidar_bev = data_full
    data_crop = (rgb_sequence, crop_bev_full(bev_full), lidar_bev)

    # (名称, 数据, RGB编码, BEV编码, lidar编码)
    specs = [
        ("A_full_png", data_full, "png", "png", "raw"),
        ("B_crop_png", data_crop, "png", "png", "raw"),
        ("C_crop_rgbJ85_bevPNG", data_crop, "jpeg85", "png", "raw"),
        ("D_crop_rgbJ90_bevPNG", data_crop, "jpeg90", "png", "raw"),
        ("E_crop_allJ85", data_crop, "jpeg85", "jpeg85", "raw"),
        ("F_crop_allJ90", data_crop, "jpeg90", "jpeg90", "raw"),
        ("G_crop_raw", data_crop, "raw", "raw", "raw"),
        ("H_crop_zlib", data_crop, "zlib", "zlib", "zlib"),
    ]

    results: list[dict] = []
    skipped: list[str] = []
    for name, data, rgb_mode, bev_mode, lidar_mode in specs:
        needs_pil = any(m in IMAGE_MODES for m in (rgb_mode, bev_mode))
        if needs_pil and not HAS_PIL:
            skipped.append(name)
            continue
        r = bench_mode(
            rgb_mode, data, iters, warmup, bev_mode=bev_mode, lidar_mode=lidar_mode
        )
        r["scenario"] = name
        results.append(r)
    return results, skipped


def print_scenarios(results: list[dict], skipped: list[str]) -> None:
    if not results:
        print("No scenario results (Pillow unavailable).", file=sys.stderr)
        return
    baseline = next((r for r in results if r["scenario"] == "A_full_png"), None)
    print("=" * 92)
    print("A/B scenario comparison: client-side BEV crop (top384 x centered1024) + optional RGB JPEG")
    print("=" * 92)
    if skipped:
        print(f"SKIPPED (Pillow unavailable): {', '.join(skipped)}")
    hdr = (
        f"{'scenario':>24} {'bev_shape':>12} {'enc_ms':>8} {'enc_p95':>8} "
        f"{'b64_KB':>9} {'json_KB':>9} {'tx_ms':>8} {'total_ms':>9} "
        f"{'size_vs_A':>10} {'time_vs_A':>10}"
    )
    print(hdr)
    for r in results:
        size_vs = time_vs = "-"
        if baseline is not None:
            size_vs = f"{(1 - r['base64_bytes'] / baseline['base64_bytes']) * 100:+.1f}%"
            time_vs = f"{(1 - r['total_ms'] / baseline['total_ms']) * 100:+.1f}%"
        shape = "x".join(str(x) for x in r["bev_shape"][:2])
        print(
            f"{r['scenario']:>24} {shape:>12} {r['encode_mean_ms']:>8.3f} "
            f"{r['encode_p95_ms']:>8.3f} {_kb(r['base64_bytes']):>9.1f} "
            f"{_kb(r['json_body_bytes']):>9.1f} {r['transfer_ms']:>8.3f} "
            f"{r['total_ms']:>9.3f} {size_vs:>10} {time_vs:>10}"
        )
    print()
    if baseline is not None:
        b = next((r for r in results if r["scenario"] == "B_crop_png"), None)
        if b is not None:
            print(
                "Crop effect (A -> B, PNG): "
                f"body {_kb(b['base64_bytes']):.1f} KB vs {_kb(baseline['base64_bytes']):.1f} KB "
                f"(-{(1 - b['base64_bytes'] / baseline['base64_bytes']) * 100:.1f}%), "
                f"encode {b['encode_mean_ms']:.1f} ms vs {baseline['encode_mean_ms']:.1f} ms "
                f"(-{(1 - b['encode_mean_ms'] / baseline['encode_mean_ms']) * 100:.1f}%), "
                f"total {b['total_ms']:.1f} ms vs {baseline['total_ms']:.1f} ms "
                f"(-{(1 - b['total_ms'] / baseline['total_ms']) * 100:.1f}%)."
            )
    print()


def main() -> int:
    parser = argparse.ArgumentParser(description="Local image/array codec cost benchmark")
    parser.add_argument("--mode", default="all", help="png|jpeg80|jpeg90|raw|zlib|all (default: all)")
    parser.add_argument("--iters", type=int, default=20, help="timed iterations (default: 20)")
    parser.add_argument("--crop-bev", action="store_true", help="simulate client-side BEV crop to 384x1024")
    parser.add_argument("--json", action="store_true", help="emit JSON instead of human table")
    parser.add_argument("--warmup", type=int, default=2, help="excluded warmup iterations (default: 2)")
    # 高级旋钮：默认梯度+噪声；--quant-levels 8 --noise-sigma 1 模拟真实 ~364KB 的语义 BEV
    parser.add_argument("--noise-sigma", type=float, default=4.0, help="RGB noise sigma (default: 4.0)")
    parser.add_argument("--hf-amp", type=float, default=12.0, help="high-freq sin amplitude (default: 12.0)")
    parser.add_argument("--quant-levels", type=int, default=0, help="quantize RGB to N levels, 0=off (default: 0)")
    parser.add_argument(
        "--crop-compare",
        action="store_true",
        help="run A/B scenarios: full BEV vs client-side crop to 1024x384 (+ optional RGB JPEG q85/q90)",
    )
    args = parser.parse_args()

    if args.iters < 1:
        parser.error("--iters must be >= 1")

    machine = {
        "cpu": _cpu_name(),
        "python": sys.version.split()[0],
        "numpy": np.__version__,
        "pillow": PIL_VERSION if HAS_PIL else "NOT AVAILABLE",
    }
    synth = {
        "noise_sigma": args.noise_sigma,
        "hf_amp": args.hf_amp,
        "quant_levels": args.quant_levels,
        "seed": 1234,
    }

    base = {
        "machine": machine,
        "synthetic_data": synth,
        "crop_bev": args.crop_bev,
        "link_gbps": LINK_GBPS,
    }

    if args.crop_compare:
        # 对照实验始终从 front 全分辨率 BEV 出发，再真实裁剪
        data_full = make_data(
            False,
            noise_sigma=args.noise_sigma,
            hf_amp=args.hf_amp,
            quant_levels=args.quant_levels,
        )
        results, skipped = run_scenarios(data_full, args.iters, args.warmup)
        if args.json:
            print(json.dumps({**base, "skipped_scenarios": skipped, "results": results},
                             indent=2, ensure_ascii=False))
        else:
            print_scenarios(results, skipped)
        return 0

    if args.mode == "all":
        modes = list(ALL_MODES)
    else:
        modes = [args.mode]

    skipped = []
    usable = []
    for m in modes:
        if m in IMAGE_MODES and not HAS_PIL:
            skipped.append(m)
        else:
            usable.append(m)

    data = make_data(
        args.crop_bev,
        noise_sigma=args.noise_sigma,
        hf_amp=args.hf_amp,
        quant_levels=args.quant_levels,
    )
    results = [bench_mode(m, data, args.iters, args.warmup) for m in usable]

    if args.json:
        print(
            json.dumps(
                {
                    **base,
                    "skipped_modes": skipped,
                    "results": results,
                },
                indent=2,
                ensure_ascii=False,
            )
        )
    else:
        if skipped:
            print(f"SKIPPED (Pillow unavailable): {', '.join(skipped)}", file=sys.stderr)
        print_human(results, args.crop_bev, machine, synth)
    return 0


def _cpu_name() -> str:
    try:
        with open("/proc/cpuinfo", "r", encoding="utf-8") as fh:
            for line in fh:
                if line.startswith("model name"):
                    return line.split(":", 1)[1].strip()
    except OSError:
        pass
    return "unknown"


if __name__ == "__main__":
    raise SystemExit(main())
