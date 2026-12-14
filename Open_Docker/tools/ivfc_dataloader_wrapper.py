#!/usr/bin/env python3
"""IVFC 数据加载 wrapper —— 不修改任何 AutoMoT 官方文件。

修复 ivfc_sft.py 的 CPU/IO 数据加载瓶颈（600 ms/step）：

  1. 强制 ``--no-mmap-features``；用 torch.load 把 ``bev_feature`` 指向的 .pt
     预加载进进程内字典缓存。预加载前评估总大小，严格监控 RSS（上限 40GB），
     超限则回退为分批/按需加载。
  2. 原 ``iter_batches`` 是纯 Python 迭代器，``num_workers`` 完全失效；
     wrapper 用标准 ``torch.utils.data.DataLoader`` 替换它：
     num_workers>0 / pin_memory=True / prefetch_factor=4 / persistent_workers=True。
  3. **采样逻辑不变**：仍由官方 ``build_sample_weights`` 生成权重，再用
     ``WeightedRandomSampler(replacement=True)``，与官方 ``rng.choices`` 等价。
  4. 100 步基准上限，不写最终权重到正式目录，输出目录固定为 sft_out_wrapper_bench。
  5. 只设置 TORCHINDUCTOR_CACHE_DIR，不禁用 torch.compile。

用法（工作站，从 AutoMoT-release 目录执行）::

  cd $WS/third_party/AutoMoT-release
  python -u $WS/tools/ivfc_dataloader_wrapper.py \
      --config train/configs/ivfc_sft_bench_b2gc.yaml --bench-steps 100
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time

WS = "/home/root1/桌面/autocar/Open_Docker"
TRAIN_DIR = os.path.join(WS, "third_party", "AutoMoT-release", "train")
OUT_DIR = os.path.join(WS, "sft_out_wrapper_bench")
DATA_JSONL = os.environ.get(
    "IVFC_WRAPPER_DATA_JSONL", os.path.join(WS, "sft_data", "r12_mixed.jsonl"))
INDuctor_DIR = os.path.join(WS, ".cache", "torchinductor_wrapper")
METRICS_PATH = os.path.join(WS, "tools", "wrapper_bench_metrics.json")

# torch.compile 缓存：只设置目录，绝不禁用 compile。
os.environ.setdefault("TORCHINDUCTOR_CACHE_DIR", INDuctor_DIR)
os.makedirs(INDuctor_DIR, exist_ok=True)
print("[wrapper] TORCHINDUCTOR_CACHE_DIR=%s" % os.environ["TORCHINDUCTOR_CACHE_DIR"], flush=True)

import torch  # noqa: E402  (缓存目录须在 import torch 之前设置)
from torch.utils.data import DataLoader, WeightedRandomSampler, RandomSampler  # noqa: E402


def _rss_gb() -> float:
    """当前进程 RSS（GiB）；/proc 优先，psutil 兜底。"""
    try:
        with open("/proc/self/statm") as f:
            pages = int(f.read().split()[1])
        return pages * os.sysconf("SC_PAGE_SIZE") / (1024.0 ** 3)
    except Exception:
        try:
            import psutil
            return psutil.Process().memory_info().rss / (1024.0 ** 3)
        except Exception:
            return 0.0


def _patch_timm() -> None:
    """沿用 train_offline_wrapper.py：timm 不走网络下载 pretrained 权重。"""
    try:
        import timm
    except ImportError:
        return
    orig = timm.create_model

    def _create(*a, **kw):
        if kw.get("pretrained"):
            kw["pretrained"] = False
        return orig(*a, **kw)

    timm.create_model = _create
    print("[wrapper] timm.create_model -> pretrained=False", flush=True)


# ---------------------------------------------------------------------------
# BEV payload 内存缓存（核心）
# ---------------------------------------------------------------------------
_RAM: dict = {}                 # 绝对路径 -> 已解码 payload dict
_STATS = {
    "rows": 0, "valid_paths": 0, "unique_paths": 0,
    "file_bytes": 0, "preloaded": 0, "preloaded_bytes": 0,
    "fallback_ondemand": 0, "rss_after_preload_gb": 0.0,
    "rss_peak_preload_gb": 0.0, "batched_fallback": False,
}
_HARD_GB = 40.0
_SOFT_GB = 30.0                 # 预加载阶段软上限：给模型加载留 ~10GB headroom
_BATCH_FILES = 250


def assess_and_preload(data_jsonl: str, hard_gb: float, soft_gb: float) -> None:
    """先评估 .pt 总体积，再分批 torch.load 进内存；RSS 超限时回退按需加载。"""
    import torch  # noqa: F811

    paths = []
    with open(data_jsonl, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            row = json.loads(line)
            ref = row.get("bev_feature")
            paths.append(ref)
    valid = [p for p in paths if isinstance(p, str) and os.path.isfile(p)]
    missing = len(paths) - len(valid)
    uniq = sorted(set(valid))
    sizes = [os.path.getsize(p) for p in uniq]
    total_bytes = sum(sizes)
    _STATS.update({
        "rows": len(paths), "valid_paths": len(valid), "missing_paths": missing,
        "unique_paths": len(uniq), "file_bytes": total_bytes,
        "file_gib": round(total_bytes / 1024.0 ** 3, 2),
    })
    print("[wrapper] 特征体积评估: rows=%d valid=%d missing=%d unique=%d "
          "total=%.2f GiB (avg %.2f MiB/file)" % (
              len(paths), len(valid), missing, len(uniq),
              total_bytes / 1024.0 ** 3,
              total_bytes / max(1, len(uniq)) / 1024.0 ** 2), flush=True)

    # 预估：文件体积 + Python/torch 基线；超过软上限就走分批并提前停止。
    projected = total_bytes / 1024.0 ** 3 + _rss_gb()
    if projected > soft_gb:
        print("[wrapper] 预估预加载后 RSS %.1f GiB > 软上限 %.1f GiB，启用分批预加载"
              % (projected, soft_gb), flush=True)
        _STATS["batched_fallback"] = True

    t0 = time.perf_counter()
    for i in range(0, len(uniq), _BATCH_FILES):
        chunk = uniq[i:i + _BATCH_FILES]
        for p in chunk:
            if p in _RAM:
                continue
            payload = torch.load(p, map_location="cpu", weights_only=True)
            _RAM[p] = payload
            _STATS["preloaded"] += 1
            _STATS["preloaded_bytes"] += os.path.getsize(p)
        rss = _rss_gb()
        _STATS["rss_peak_preload_gb"] = max(_STATS["rss_peak_preload_gb"], rss)
        done = min(i + _BATCH_FILES, len(uniq))
        if done % 1000 < _BATCH_FILES or done == len(uniq):
            print("[wrapper] preload %d/%d rss=%.2f GiB" % (done, len(uniq), rss), flush=True)
        if rss >= soft_gb or rss >= hard_gb:
            print("[wrapper] RSS %.2f GiB 达到上限（soft=%.1f hard=%.1f），%d/%d 已缓存，"
                  "其余回退按需加载" % (rss, soft_gb, hard_gb, done, len(uniq)), flush=True)
            _STATS["batched_fallback"] = True
            break
    _STATS["rss_after_preload_gb"] = round(_rss_gb(), 2)
    print("[wrapper] 预加载完成: %d/%d, %.2f GiB payload, RSS=%.2f GiB, 耗时 %.1fs" % (
        _STATS["preloaded"], len(uniq), _STATS["preloaded_bytes"] / 1024.0 ** 3,
        _STATS["rss_after_preload_gb"], time.perf_counter() - t0), flush=True)


# ---------------------------------------------------------------------------
# 对官方函数的 monkeypatch（全部在内存中进行，不改磁盘上的官方文件）
# ---------------------------------------------------------------------------

class BenchDone(Exception):
    """基准步数跑满：直接中断训练，跳过 validation / final save。"""


class VRamLimit(Exception):
    """显存红线触发（前 10 步峰值超限）：立刻停止，绝不让工作站卡死。"""


_BENCH_STEPS = 100
_NUM_WORKERS = 4
_VRAM_LIMIT_GB = 0.0          # 0 = 不启用；b8 探测设为 22.5
_STEP_TS: list = []


def _patch_all() -> None:
    if TRAIN_DIR not in sys.path:
        sys.path.insert(0, TRAIN_DIR)
    import ivfc_sft
    import ivfc_model_adapter

    # (a) mmap 强制关闭：无论 YAML / CLI 怎么写。
    _orig_parse = ivfc_sft.parse_args

    def _parse(argv=None):
        args = _orig_parse(argv)
        args.mmap_features = False
        args.save_steps = 0
        args.output_dir = OUT_DIR
        return args

    ivfc_sft.parse_args = _parse

    # (b) BEV 读取走内存字典；未命中的走普通 torch.load（分批/按需回退）。
    def _load_from_ram(path, *, loader=None, mmap=True, cache_size=None, use_cache=True):
        key = os.fspath(path)
        payload = _RAM.get(key)
        if payload is not None:
            return payload
        _STATS["fallback_ondemand"] += 1
        payload = torch.load(key, map_location="cpu", weights_only=True)
        if _rss_gb() < _HARD_GB:
            _RAM[key] = payload
            _STATS["preloaded"] += 1
            _STATS["preloaded_bytes"] += os.path.getsize(key)
        return payload

    ivfc_model_adapter.load_bev_payload = _load_from_ram

    # (c) iter_batches -> 标准 DataLoader，采样器语义保持不变。
    def _iter_batches(dataset, batch_size, epochs, seed=42, weights=None, num_samples=None):
        global _STEP_TS
        n = len(dataset)
        total = int(num_samples or n)
        if weights is not None:
            # 与官方 build_sample_weights + WeightedRandomSampler(replacement=True) 等价
            sampler = WeightedRandomSampler(list(weights), num_samples=total, replacement=True)
        else:
            g = torch.Generator()
            g.manual_seed(int(seed))
            sampler = RandomSampler(dataset, generator=g)
        loader = DataLoader(
            dataset,
            batch_size=int(batch_size),
            sampler=sampler,
            num_workers=max(1, int(_NUM_WORKERS)),
            pin_memory=True,
            prefetch_factor=4,
            persistent_workers=True,
            collate_fn=getattr(dataset, "collate", None),
            drop_last=False,
        )
        count = 0
        try:
            for epoch in range(int(epochs)):
                for batch in loader:
                    yield epoch, batch
                    count += 1
                    if _BENCH_STEPS > 0 and count >= _BENCH_STEPS:
                        raise BenchDone("benchmark reached %d steps" % _BENCH_STEPS)
        finally:
            # persistent_workers=True 时显式关闭，避免残留 worker 进程
            try:
                loader._shutdown_workers()
            except Exception:
                pass

    ivfc_sft.iter_batches = _iter_batches

    # (d) 每步打时间戳，用于计算 ms/step（含 backward / optimizer / 取数）。
    _orig_step = ivfc_sft.SFTTrainer.training_step

    def _timed_step(self, batch):
        _STEP_TS.append(time.perf_counter())
        if _VRAM_LIMIT_GB > 0 and len(_STEP_TS) <= 11:
            peak = torch.cuda.max_memory_allocated() / (1024.0 ** 3)
            if peak > _VRAM_LIMIT_GB:
                raise VRamLimit("step %d 前峰值显存 %.2f GiB > %.1f GiB 红线" % (
                    len(_STEP_TS), peak, _VRAM_LIMIT_GB))
        out = _orig_step(self, batch)
        if _VRAM_LIMIT_GB > 0 and len(_STEP_TS) <= 10:
            peak = torch.cuda.max_memory_allocated() / (1024.0 ** 3)
            if peak > _VRAM_LIMIT_GB:
                raise VRamLimit("step %d 峰值显存 %.2f GiB > %.1f GiB 红线" % (
                    len(_STEP_TS), peak, _VRAM_LIMIT_GB))
        return out

    ivfc_sft.SFTTrainer.training_step = _timed_step
    print("[wrapper] monkeypatch 完成: mmap=False, RAM BEV cache, DataLoader workers=%d, "
          "WeightedRandomSampler 保持, bench_steps=%d" % (_NUM_WORKERS, _BENCH_STEPS), flush=True)
    return ivfc_sft


def main(argv=None) -> int:
    global _BENCH_STEPS, _NUM_WORKERS, _HARD_GB, _SOFT_GB, _VRAM_LIMIT_GB
    argv = list(sys.argv[1:] if argv is None else argv)
    wp = argparse.ArgumentParser(add_help=False)
    wp.add_argument("--bench-steps", type=int, default=100)
    wp.add_argument("--wrapper-workers", type=int, default=4)
    wp.add_argument("--wrapper-rss-gb", type=float, default=40.0)
    wp.add_argument("--wrapper-soft-gb", type=float, default=30.0)
    wp.add_argument("--wrapper-vram-limit-gb", type=float, default=0.0)
    wp.add_argument("--wrapper-skip-preload", action="store_true",
                    help="显存探测用：跳过 27GB 预加载，BEV 走按需 torch.load（仍关闭 mmap）")
    known, rest = wp.parse_known_args(argv)
    _BENCH_STEPS = int(known.bench_steps)
    _NUM_WORKERS = max(1, int(known.wrapper_workers))
    _HARD_GB = float(known.wrapper_rss_gb)
    _SOFT_GB = min(float(known.wrapper_soft_gb), _HARD_GB - 8.0)
    _VRAM_LIMIT_GB = float(known.wrapper_vram_limit_gb)

    # 官方参数透传；强制关闭 mmap，输出目录与 save_steps 由 parse_args patch 锁定。
    rest = [a for a in rest if a not in ("--mmap-features", "--no-mmap-features")]
    rest.append("--no-mmap-features")

    _patch_timm()
    if known.wrapper_skip_preload:
        _STATS.update({"skipped_preload": True, "fallback_ondemand": 0})
        print("[wrapper] 显存探测模式：跳过全量预加载，BEV 走按需 torch.load（mmap 仍关闭）",
              flush=True)
    else:
        assess_and_preload(DATA_JSONL, _HARD_GB, _SOFT_GB)
    ivfc_sft = _patch_all()

    t_start = time.perf_counter()
    bench_done = False
    vram_stop = False
    error = None
    peak_vram = 0.0
    try:
        ivfc_sft.main(rest)
    except BenchDone:
        bench_done = True
    except VRamLimit as exc:
        vram_stop = True
        error = str(exc)
    except KeyboardInterrupt:
        error = "KeyboardInterrupt"
    except Exception as exc:  # noqa: BLE001 - 基准需要把异常写进报告
        if "out of memory" in str(exc).lower() or type(exc).__name__ == "OutOfMemoryError":
            vram_stop = True
        error = "%s: %s" % (type(exc).__name__, exc)
        import traceback
        traceback.print_exc()
    try:
        peak_vram = torch.cuda.max_memory_allocated() / (1024.0 ** 3)
    except Exception:
        pass

    wall = time.perf_counter() - t_start
    intervals = [b - a for a, b in zip(_STEP_TS, _STEP_TS[1:])] if len(_STEP_TS) > 1 else []
    avg_ms = (sum(intervals) / len(intervals) * 1000.0) if intervals else None
    med_ms = sorted(intervals)[len(intervals) // 2] * 1000.0 if intervals else None
    metrics = {
        "bench_done": bench_done,
        "vram_stop": vram_stop,
        "error": error,
        "steps_measured": len(_STEP_TS),
        "intervals": len(intervals),
        "avg_ms_per_step": round(avg_ms, 1) if avg_ms else None,
        "median_ms_per_step": round(med_ms, 1) if med_ms else None,
        "wall_seconds_total": round(wall, 1),
        "wall_ms_per_step": round(wall / max(1, len(_STEP_TS)) * 1000.0, 1),
        "peak_vram_gib": round(peak_vram, 2),
        "vram_limit_gb": _VRAM_LIMIT_GB,
        "rss_end_gb": round(_rss_gb(), 2),
        "num_workers": _NUM_WORKERS,
        "data": _STATS,
    }
    out_path = METRICS_PATH
    if _VRAM_LIMIT_GB > 0:
        out_path = METRICS_PATH.replace(".json", "_vram.json")
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(metrics, f, ensure_ascii=False, indent=2)
    print("[wrapper][BENCH RESULT] " + json.dumps(metrics, ensure_ascii=False), flush=True)
    print("[wrapper] metrics -> %s" % out_path, flush=True)
    return 0 if (bench_done or vram_stop) else 1


if __name__ == "__main__":
    sys.exit(main())
