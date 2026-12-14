#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""r16: 把旧 r13_mixed (6ch BEV) 清洗成 1ch 数据，并与 r14_official 合并。

背景
----
旧 ``sft_data/r13_mixed.jsonl`` 的 .pt 是 6 通道 BEV::

    camera_occupancy, camera_depth, camera_valid,
    lidar_occupancy, radar_occupancy, radar_velocity

官方 AutoMoT 1ch 输入只需要第 4 通道（0-based index=3）``lidar_occupancy``。
旧 raw 已基本删除，不能重新提特征，只能从 6ch 里切出这一通道；``history_rgb``
(4,3,256,512) 原样保留。

本脚本做什么
------------
1. 读旧 ``r13_mixed.jsonl``，按 case 过滤：
   - S5 场景（当前无样本，仍显式排除）；
   - ``tools/autopilot_validation_set.json`` 里的 20 个固定验证 case；
   - r14 固定验证 case ``S1-0081, S2-0033, S7-0081``。
2. 旧 decision token 是 ``constant+straight`` 这类「纵向+横向」三段式，而当前
   r14 只有 ``accelerate/constant/left/right/stop``。本脚本逐槽位做语义归一化：
   - 横向 left/right 优先（转向类样本保留为 left/right）；
   - 否则 stop -> stop，accelerate -> accelerate，constant/slow -> constant。
   ``slow`` 当前 5 类里没有，统一映射为 constant，并单独统计，绝不静默丢弃。
   原始 token 保存在 ``decision_token_original`` 字段，便于人工复核。
3. 对每个旧 .pt：``torch.load`` -> 校验 shape/通道名/frame/case/NaN/全零 ->
   取 ``bev_grid[3:4]`` -> 写新 .pt（1ch、``bev_channel_names=['lidar_occupancy']``、
   保留 history_rgb/frame_id/history_frames/case_id/source）。
4. 与 ``r14_official.jsonl`` 按 ``(case_id, source_frame)`` 去重，**r14 行优先**。
   r14 的 .pt 通过硬链接（失败则复制）放进同一个输出目录，保证数据集自包含。
5. 按 case 划分 train/val；val 固定为 r14 的 3 个 case，旧行已整 case 排除。
6. 输出：
   - ``sft_data/r16_official_mixed.jsonl``
   - ``sft_data/r16_official_features/<case>/``
   - ``sft_data/r16_official_mixed.split.json``（含完整统计）
   - ``sft_data/r16_official_mixed.summary.json``（dry-run 也写，便于先看数）

只新增清洗产物，不删除、不覆盖旧数据/权重。

用法（远端工作站）::

    source ~/anaconda3/etc/profile.d/conda.sh && conda activate ivfc-model
    cd /home/root1/桌面/autocar/Open_Docker
    python tools/r16_clean_old_to_1ch.py --dry-run
    python tools/r16_clean_old_to_1ch.py --verify-samples 40

本地只跑 token 逻辑自检（不需要 torch）::

    python tools/r16_clean_old_to_1ch.py --token-self-test
"""
from __future__ import annotations

import argparse
import json
import math
import os
import random
import shutil
import sys
import time
from collections import Counter
from pathlib import Path
from typing import Any, Dict, Iterable, List, Mapping, Optional, Sequence, Tuple

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------
LIDAR_CHANNEL = "lidar_occupancy"
BEV_OLD_SHAPE = (6, 256, 256)
BEV_NEW_SHAPE = (1, 256, 256)
HISTORY_SHAPE = (4, 3, 256, 512)
TRAJ_STEPS = 6
ROUTE_POINTS = 20
DEFAULT_VAL_CASES = ("S1-0081", "S2-0033", "S7-0081")
DEFAULT_EXCLUDE_SCENES = ("S5",)
KNOWN_SCENES = ("S1", "S2", "S3", "S4", "S5", "S6", "S7", "S8", "S9", "news8")

# 旧 token 的纵向词 -> 当前 5 类。slow 没有对应类，按“减速但继续行驶”
# 语义归到 constant；如果以后训练配置增加 slow 类，改这里即可。
SPEED_MAP: Dict[str, str] = {
    "accelerate": "accelerate",
    "constant": "constant",
    "slow": "constant",
    "stop": "stop",
}
LATERAL_WORDS = {"straight", "left", "right"}


# ---------------------------------------------------------------------------
# Decision token normalization
# ---------------------------------------------------------------------------
class TokenError(ValueError):
    pass


def normalize_decision_token(raw: Any) -> Tuple[str, List[Tuple[str, str, str]]]:
    """把旧三段式 token 逐槽位归一化到 5 类。

    Returns
    -------
    normalized : str
        ``"constant, constant, stop"`` 形式。
    details : list[(raw_segment, normalized_class, rule)]
        rule 是 ``speed`` / ``slow_to_constant`` / ``direction`` /
        ``direction_over_speed`` 之一，用于统计和人工复核。
    """
    if not isinstance(raw, str) or not raw.strip():
        raise TokenError(f"decision_token 不是非空字符串: {raw!r}")
    segments = [seg.strip() for seg in raw.split(",")]
    if len(segments) != 3:
        raise TokenError(f"decision_token 应有 3 段，实际 {len(segments)}: {raw!r}")

    normalized: List[str] = []
    details: List[Tuple[str, str, str]] = []
    for segment in segments:
        words = [w.strip().lower() for w in segment.split("+") if w.strip()]
        if not words:
            raise TokenError(f"空 token 槽位: {raw!r}")
        speed: Optional[str] = None
        direction: Optional[str] = None
        unknown: List[str] = []
        for word in words:
            if word in SPEED_MAP:
                if speed is not None:
                    raise TokenError(f"一个槽位出现多个纵向词: {segment!r}")
                speed = word
            elif word in LATERAL_WORDS:
                if direction is not None:
                    raise TokenError(f"一个槽位出现多个横向词: {segment!r}")
                direction = word
            else:
                unknown.append(word)
        if unknown:
            raise TokenError(f"未知 token 词 {unknown!r}，槽位 {segment!r}，整串 {raw!r}")
        if direction in ("left", "right"):
            cls = direction
            rule = "direction_over_speed" if speed is not None else "direction"
        elif speed is not None:
            cls = SPEED_MAP[speed]
            rule = "slow_to_constant" if speed == "slow" else "speed"
        else:
            raise TokenError(f"槽位没有可识别语义: {segment!r}，整串 {raw!r}")
        normalized.append(cls)
        details.append((segment, cls, rule))
    return ", ".join(normalized), details


def token_self_test() -> int:
    cases = {
        "constant+straight, constant+straight, constant+straight":
            "constant, constant, constant",
        "accelerate+straight, constant+straight, constant+straight":
            "accelerate, constant, constant",
        "constant+straight, slow+straight, stop+straight":
            "constant, constant, stop",
        "constant+straight, constant+straight, constant+left":
            "constant, constant, left",
        "constant+straight, slow+right, stop+straight":
            "constant, right, stop",
        "left, left, left": "left, left, left",
        "stop": None,
    }
    for raw, expected in cases.items():
        if expected is None:
            try:
                normalize_decision_token(raw)
            except TokenError:
                continue
            print(f"[r16][self-test] FAIL: {raw!r} 应该报错")
            return 1
        got, details = normalize_decision_token(raw)
        if got != expected:
            print(f"[r16][self-test] FAIL: {raw!r} -> {got!r} != {expected!r}")
            return 1
    print(f"[r16][self-test] OK: {len(cases) - 1} 条 token 映射")
    return 0


# ---------------------------------------------------------------------------
# JSON / case helpers
# ---------------------------------------------------------------------------
def load_jsonl(path: Path) -> Tuple[List[Dict[str, Any]], List[str]]:
    rows: List[Dict[str, Any]] = []
    errors: List[str] = []
    with path.open("r", encoding="utf-8", errors="replace") as fh:
        for lineno, line in enumerate(fh, start=1):
            line = line.strip()
            if not line:
                continue
            try:
                row = json.loads(line)
                if not isinstance(row, dict):
                    raise ValueError("not a JSON object")
                rows.append(row)
            except Exception as exc:  # noqa: BLE001
                errors.append(f"{path}:{lineno}: {exc}")
    return rows, errors


def scene_of(case_id: str) -> str:
    return case_id.split("-", 1)[0]


def _case_id(value: Any) -> str:
    return str(value).strip() if value is not None else ""


def _frame_id(value: Any) -> Optional[int]:
    if value is None or isinstance(value, bool):
        return None
    try:
        frame = int(value)
    except (TypeError, ValueError):
        return None
    return frame if frame >= 0 else None


def load_case_set(path: Optional[Path]) -> set[str]:
    """读取固定验证集 JSON：支持 list / {'cases':[...]} / {'slots':{...}}。"""
    if path is None or not path.is_file():
        return set()
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except Exception:  # noqa: BLE001
        return set()
    out: set[str] = set()
    if isinstance(data, list):
        for item in data:
            if isinstance(item, str):
                out.add(item)
            elif isinstance(item, Mapping) and item.get("case_id"):
                out.add(str(item["case_id"]))
    elif isinstance(data, Mapping):
        cases = data.get("cases")
        if isinstance(cases, list):
            for item in cases:
                if isinstance(item, str):
                    out.add(item)
                elif isinstance(item, Mapping) and item.get("case_id"):
                    out.add(str(item["case_id"]))
        slots = data.get("slots")
        if isinstance(slots, Mapping):
            for value in slots.values():
                if isinstance(value, str) and value:
                    out.add(value)
    return out


def finite_points(value: Any, count: int, ndim: int = 2) -> bool:
    if not isinstance(value, (list, tuple)) or len(value) != count:
        return False
    for point in value:
        if not isinstance(point, (list, tuple)) or len(point) != ndim:
            return False
        for item in point:
            try:
                if not math.isfinite(float(item)):
                    return False
            except (TypeError, ValueError):
                return False
    return True


def validate_row_meta(row: Mapping[str, Any]) -> Tuple[Optional[int], List[str]]:
    """只校验 JSONL 字段，不读 .pt。返回 (source_frame, errors)。"""
    errors: List[str] = []
    case_id = _case_id(row.get("case_id"))
    if not case_id:
        errors.append("missing_case_id")
    frame = _frame_id(row.get("source_frame"))
    if frame is None:
        errors.append("bad_source_frame")
    if not row.get("prompt"):
        errors.append("empty_prompt")
    token = row.get("decision_token")
    if not isinstance(token, str) or not token.strip():
        errors.append("empty_decision_token")
    if not finite_points(row.get("traj"), TRAJ_STEPS):
        errors.append("bad_traj")
    if not finite_points(row.get("spatial_route_points"), ROUTE_POINTS):
        errors.append("bad_spatial_route")
    if not row.get("bev_feature"):
        errors.append("missing_bev_feature")
    return frame, errors


def resolve_path(value: Any, root: Path) -> Optional[Path]:
    if not value:
        return None
    path = Path(str(value)).expanduser()
    if not path.is_absolute():
        path = root / path
    return path


# ---------------------------------------------------------------------------
# .pt inspection / conversion
# ---------------------------------------------------------------------------
def _shape_of(value: Any) -> Optional[Tuple[int, ...]]:
    shape = getattr(value, "shape", None)
    if shape is None:
        return None
    try:
        return tuple(int(x) for x in shape)
    except (TypeError, ValueError):
        return None


def _finite(value: Any) -> bool:
    import torch  # local import: token self-test / --help 不依赖 torch

    if not torch.is_tensor(value):
        return False
    if not value.is_floating_point():
        return True
    return bool(torch.isfinite(value).all())


def _nonzero_fraction(value: Any) -> float:
    import torch

    if not torch.is_tensor(value) or value.numel() == 0:
        return 0.0
    return float((value != 0).float().mean())


def inspect_old_pt(path: Path, case_id: str, frame: int,
                   keep_payload: bool = False) -> Tuple[Dict[str, Any], Optional[Any]]:
    """加载并校验旧 6ch .pt；返回 (info, payload or None)。"""
    import torch

    info: Dict[str, Any] = {"ok": False, "reason": "", "path": str(path)}
    try:
        payload = torch.load(path, map_location="cpu", weights_only=True, mmap=True)
    except TypeError:
        payload = torch.load(path, map_location="cpu", weights_only=True)
    except Exception as exc:  # noqa: BLE001
        info["reason"] = f"load_error: {exc}"
        return info, None

    grid = payload.get("bev_grid")
    if _shape_of(grid) != BEV_OLD_SHAPE:
        info["reason"] = f"bad_grid_shape={_shape_of(grid)}"
        return info, None

    names = payload.get("bev_channel_names")
    if isinstance(names, (list, tuple)) and LIDAR_CHANNEL in [str(x) for x in names]:
        channel_index = [str(x) for x in names].index(LIDAR_CHANNEL)
    elif not names:
        channel_index = 3
        info["channel_name_missing"] = True
    else:
        info["reason"] = f"lidar_channel_not_found names={names!r}"
        return info, None
    if channel_index != 3:
        info["channel_index_unexpected"] = channel_index

    lidar = grid[channel_index]
    if _shape_of(lidar) != (256, 256):
        info["reason"] = f"bad_lidar_shape={_shape_of(lidar)}"
        return info, None
    if not _finite(lidar):
        info["reason"] = "nan_or_inf_lidar"
        return info, None

    history = payload.get("history_rgb")
    if _shape_of(history) != HISTORY_SHAPE:
        info["reason"] = f"bad_history_shape={_shape_of(history)}"
        return info, None
    if not _finite(history):
        info["reason"] = "nan_or_inf_history"
        return info, None

    nonzero = _nonzero_fraction(lidar)
    if nonzero <= 0.0:
        info["reason"] = "all_zero_lidar"
        return info, None
    history_nonzero = _nonzero_fraction(history)
    if history_nonzero <= 0.0:
        info["reason"] = "all_zero_history"
        return info, None

    payload_frame = _frame_id(payload.get("frame_id"))
    if payload_frame is not None and payload_frame != frame:
        info["reason"] = f"frame_mismatch payload={payload_frame} row={frame}"
        return info, None
    payload_case = _case_id(payload.get("case_id"))
    if payload_case and payload_case != case_id:
        info["reason"] = f"case_mismatch payload={payload_case} row={case_id}"
        return info, None

    info.update({
        "ok": True,
        "channel_index": channel_index,
        "lidar_nonzero_frac": nonzero,
        "history_nonzero_frac": history_nonzero,
        "history_dtype": str(history.dtype),
        "history_frames": payload.get("history_frames"),
    })
    return info, (payload if keep_payload else None)


def inspect_r14_pt(path: Path, case_id: str, frame: int) -> Dict[str, Any]:
    import torch

    info: Dict[str, Any] = {"ok": False, "reason": "", "path": str(path)}
    try:
        payload = torch.load(path, map_location="cpu", weights_only=True, mmap=True)
    except TypeError:
        payload = torch.load(path, map_location="cpu", weights_only=True)
    except Exception as exc:  # noqa: BLE001
        info["reason"] = f"load_error: {exc}"
        return info
    grid = payload.get("bev_grid")
    if _shape_of(grid) != BEV_NEW_SHAPE:
        info["reason"] = f"bad_grid_shape={_shape_of(grid)}"
        return info
    names = payload.get("bev_channel_names")
    if list(names or []) != [LIDAR_CHANNEL]:
        info["reason"] = f"bad_channel_names={names!r}"
        return info
    if not _finite(grid):
        info["reason"] = "nan_or_inf_lidar"
        return info
    nonzero = _nonzero_fraction(grid)
    if nonzero <= 0.0:
        info["reason"] = "all_zero_lidar"
        return info
    history = payload.get("history_rgb")
    if _shape_of(history) != HISTORY_SHAPE:
        info["reason"] = f"bad_history_shape={_shape_of(history)}"
        return info
    if not _finite(history):
        info["reason"] = "nan_or_inf_history"
        return info
    if _nonzero_fraction(history) <= 0.0:
        info["reason"] = "all_zero_history"
        return info
    payload_frame = _frame_id(payload.get("frame_id"))
    if payload_frame is not None and payload_frame != frame:
        info["reason"] = f"frame_mismatch payload={payload_frame} row={frame}"
        return info
    payload_case = _case_id(payload.get("case_id"))
    if payload_case and payload_case != case_id:
        info["reason"] = f"case_mismatch payload={payload_case} row={case_id}"
        return info
    info.update({"ok": True, "lidar_nonzero_frac": nonzero})
    return info


def save_old_1ch(payload: Any, channel_index: int, dest: Path) -> None:
    """从旧 6ch payload 切 1ch 并原子写入 dest。"""
    import torch

    grid = payload["bev_grid"][channel_index:channel_index + 1]
    history = payload["history_rgb"]
    out: Dict[str, Any] = {}
    for key, value in payload.items():
        if key in ("bev_grid", "bev_channel_names", "history_rgb"):
            continue
        if torch.is_tensor(value):
            out[key] = value.detach().clone().contiguous()
        else:
            out[key] = value
    out["bev_grid"] = grid.detach().clone().contiguous().float()
    out["bev_channel_names"] = [LIDAR_CHANNEL]
    out["history_rgb"] = history.detach().clone().contiguous()
    out["r16_clean"] = {
        "source": "r13_mixed_6ch",
        "source_channel": LIDAR_CHANNEL,
        "source_channel_index": int(channel_index),
    }
    dest.parent.mkdir(parents=True, exist_ok=True)
    tmp = dest.with_name(dest.name + ".tmp")
    torch.save(out, tmp)
    os.replace(tmp, dest)


def materialize_r14_feature(src: Path, dest: Path, mode: str) -> Path:
    """把 r14 的 1ch .pt 放入 r16 features；link 失败自动 copy。"""
    if mode == "reference":
        return src
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.is_file() and dest.stat().st_size == src.stat().st_size:
        return dest
    if mode == "link":
        try:
            if dest.exists():
                dest.unlink()
            os.link(src, dest)
            return dest
        except OSError:
            pass
    shutil.copy2(src, dest)
    return dest


def feature_dest(features_out: Path, case_id: str, frame: int) -> Path:
    safe_case = case_id.replace("/", "_").replace("..", "_")
    return features_out / safe_case / f"{safe_case}_frame_{frame:09d}.pt"


# ---------------------------------------------------------------------------
# Build
# ---------------------------------------------------------------------------
def _pct(values: Sequence[float]) -> Dict[str, float]:
    if not values:
        return {}
    ordered = sorted(values)
    n = len(ordered)
    def q(frac: float) -> float:
        idx = min(n - 1, max(0, int(round(frac * (n - 1)))))
        return float(ordered[idx])
    return {
        "min": round(ordered[0], 6),
        "p10": round(q(0.10), 6),
        "p50": round(q(0.50), 6),
        "mean": round(sum(ordered) / n, 6),
        "p90": round(q(0.90), 6),
        "max": round(ordered[-1], 6),
    }


def build(args: argparse.Namespace) -> Dict[str, Any]:
    root = Path(args.root).expanduser().resolve()
    old_path = resolve_path(args.old_jsonl, root)
    r14_path = resolve_path(args.r14_jsonl, root)
    out_path = resolve_path(args.out, root)
    features_out = resolve_path(args.features_out, root)
    assert old_path is not None and r14_path is not None
    assert out_path is not None and features_out is not None

    fixed_val_path = resolve_path(args.fixed_val_json, root)
    golden_val_path = resolve_path(args.golden_val_json, root)
    fixed_val = load_case_set(fixed_val_path)
    golden_val = load_case_set(golden_val_path)
    val_cases = [c.strip() for c in args.val_cases.split(",") if c.strip()]
    if len(val_cases) != 3:
        raise SystemExit(f"--val-cases 必须正好 3 个 case，实际 {val_cases}")
    extra_excluded = {c.strip() for c in args.exclude_cases.split(",") if c.strip()}
    exclude_scenes = {s.strip() for s in args.exclude_scenes.split(",") if s.strip()}

    warnings: List[str] = []
    started = time.time()

    # ---- load jsonl ----
    old_rows, old_errors = load_jsonl(old_path)
    r14_rows, r14_errors = load_jsonl(r14_path)
    if not old_rows:
        raise SystemExit(f"旧数据为空或不可读: {old_path}")
    if not r14_rows:
        raise SystemExit(f"r14 数据为空或不可读: {r14_path}")

    # ---- preflight decision tokens: 未知词直接报错，不能静默丢行 ----
    token_errors: List[str] = []
    for idx, row in enumerate(old_rows):
        frame, errors = validate_row_meta(row)
        if errors:
            token_errors.append(f"old line~{idx + 1} case={row.get('case_id')} meta_errors={errors}")
            continue
        try:
            normalize_decision_token(row.get("decision_token"))
        except TokenError as exc:
            token_errors.append(str(exc))
    if token_errors:
        preview = "\n".join(token_errors[:20])
        raise SystemExit(f"旧数据存在无法归一化的行，拒绝静默丢弃（前 20 条）:\n{preview}")

    # ---- r14 preflight (metadata + every .pt) ----
    r14_keys: set[Tuple[str, int]] = set()
    r14_meta_errors: List[str] = []
    r14_case_rows: Counter = Counter()
    for idx, row in enumerate(r14_rows):
        frame, errors = validate_row_meta(row)
        case_id = _case_id(row.get("case_id"))
        if errors or frame is None:
            r14_meta_errors.append(f"r14 line~{idx + 1} case={case_id} errors={errors}")
            continue
        r14_keys.add((case_id, frame))
        r14_case_rows[case_id] += 1
    if r14_meta_errors:
        preview = "\n".join(r14_meta_errors[:10])
        raise SystemExit(f"r14 元数据不合法（前 10 条）:\n{preview}")

    r14_probe_bad: List[Dict[str, Any]] = []
    r14_nonzero: List[float] = []
    for idx, row in enumerate(r14_rows, start=1):
        case_id = _case_id(row.get("case_id"))
        frame = _frame_id(row.get("source_frame"))
        src = resolve_path(row.get("bev_feature"), root)
        if frame is None or src is None or not src.is_file():
            r14_probe_bad.append({"row": idx, "case_id": case_id, "reason": "missing_file"})
            continue
        info = inspect_r14_pt(src, case_id, frame)
        if not info["ok"]:
            r14_probe_bad.append({"row": idx, "case_id": case_id, "reason": info["reason"]})
        else:
            r14_nonzero.append(float(info["lidar_nonzero_frac"]))
        if args.progress_every and idx % args.progress_every == 0:
            print(f"[r16] r14 preflight {idx}/{len(r14_rows)}", flush=True)
    if r14_probe_bad:
        preview = json.dumps(r14_probe_bad[:10], ensure_ascii=False)
        raise SystemExit(f"r14 official .pt 校验失败，拒绝继续（前 10 条）: {preview}")

    # ---- old case filter ----
    filter_counts: Counter = Counter()
    candidates: List[Tuple[Dict[str, Any], str, int]] = []
    meta_bad: List[Dict[str, Any]] = []
    for idx, row in enumerate(old_rows):
        case_id = _case_id(row.get("case_id"))
        frame, errors = validate_row_meta(row)
        if errors or frame is None:
            meta_bad.append({"line": idx + 1, "case_id": case_id, "errors": errors})
            continue
        scene = scene_of(case_id)
        if scene in exclude_scenes:
            filter_counts["excluded_scene"] += 1
            continue
        if case_id in fixed_val:
            filter_counts["fixed_validation_set"] += 1
            continue
        if case_id in set(val_cases):
            filter_counts["r14_val_case"] += 1
            continue
        if case_id in extra_excluded:
            filter_counts["extra_excluded"] += 1
            continue
        candidates.append((row, case_id, frame))

    # ---- dedupe: r14 优先；旧数据内部也按 key 去重 ----
    dedupe_r14 = 0
    dedupe_old = 0
    old_seen: set[Tuple[str, int]] = set()
    final_candidates: List[Tuple[Dict[str, Any], str, int]] = []
    for row, case_id, frame in candidates:
        key = (case_id, frame)
        if key in r14_keys:
            dedupe_r14 += 1
            continue
        if key in old_seen:
            dedupe_old += 1
            continue
        old_seen.add(key)
        final_candidates.append((row, case_id, frame))

    if not final_candidates:
        raise SystemExit("旧数据过滤/去重后为零行；拒绝构建空数据集")

    # ---- inspect + convert old .pt ----
    old_bad: Counter = Counter()
    old_bad_examples: List[Dict[str, Any]] = []
    channel_index_counts: Counter = Counter()
    old_nonzero: List[float] = []
    old_history_nonzero: List[float] = []
    converted_old_rows: List[Dict[str, Any]] = []
    old_case_rows: Counter = Counter()
    old_source_rows: Counter = Counter()
    old_scene_rows: Counter = Counter()
    expected_old_feature_bytes = 0
    usable_candidates: List[Dict[str, Any]] = []

    check_disk = (not args.dry_run) and (not args.skip_disk_check)
    estimated_feature_bytes = len(final_candidates) * 1_950_000
    if check_disk:
        features_out.mkdir(parents=True, exist_ok=True)
        free = shutil.disk_usage(features_out).free
        reserve = int(float(args.min_free_gb) * 1024 ** 3)
        if free < estimated_feature_bytes + reserve:
            raise SystemExit(
                f"磁盘空间不足: free={free / 1024**3:.1f}GiB "
                f"estimated={estimated_feature_bytes / 1024**3:.1f}GiB "
                f"reserve={args.min_free_gb}GiB；请换 --features-out 或清理空间")
        print(f"[r16] disk ok: free={free / 1024**3:.1f}GiB "
              f"estimated_write={estimated_feature_bytes / 1024**3:.1f}GiB", flush=True)

    t0 = time.time()
    for pos, (row, case_id, frame) in enumerate(final_candidates, start=1):
        src = resolve_path(row.get("bev_feature"), root)
        if src is None or not src.is_file():
            old_bad["missing_file"] += 1
            if len(old_bad_examples) < 10:
                old_bad_examples.append({"case_id": case_id, "frame": frame,
                                         "reason": "missing_file"})
            continue
        info, payload = inspect_old_pt(src, case_id, frame, keep_payload=not args.dry_run)
        if not info["ok"]:
            reason = str(info.get("reason", "bad_pt")).split(":", 1)[0]
            old_bad[reason] += 1
            if len(old_bad_examples) < 10:
                old_bad_examples.append({"case_id": case_id, "frame": frame,
                                         "reason": info.get("reason")})
            continue
        channel_index = int(info["channel_index"])
        channel_index_counts[str(channel_index)] += 1
        old_nonzero.append(float(info["lidar_nonzero_frac"]))
        old_history_nonzero.append(float(info["history_nonzero_frac"]))
        expected_old_feature_bytes += int(1_572_864 + 4 * 256 * 256 + 4096)
        old_case_rows[case_id] += 1
        old_scene_rows[scene_of(case_id)] += 1
        old_source_rows[str(row.get("source") or "unknown")] += 1
        usable_candidates.append(row)

        if not args.dry_run:
            dest = feature_dest(features_out, case_id, frame)
            try:
                save_old_1ch(payload, channel_index, dest)
            except Exception as exc:  # noqa: BLE001
                # 写入失败必须视为硬错误，避免 JSONL 引用不存在的文件。
                raise SystemExit(f"写 .pt 失败 {dest}: {exc}") from exc
            normalized, details = normalize_decision_token(row.get("decision_token"))
            merged = dict(row)
            merged["case_id"] = case_id
            merged["source_frame"] = frame
            merged["decision_token"] = normalized
            merged["decision_token_original"] = str(row.get("decision_token"))
            merged["scene"] = scene_of(case_id)
            merged["history_frames"] = info.get("history_frames")
            merged["bev_feature"] = str(dest)
            merged["id"] = f"{case_id}/{frame}"
            merged["r16_origin"] = "r13_mixed_6ch_lidar_ch3"
            merged["r16_old_bev_feature"] = str(src)
            merged["r16_token_rule"] = sorted({d[2] for d in details})
            converted_old_rows.append(merged)
        del payload
        if args.progress_every and pos % args.progress_every == 0:
            elapsed = max(1e-6, time.time() - t0)
            rate = pos / elapsed
            print(f"[r16] old {pos}/{len(final_candidates)} "
                  f"kept={sum(old_case_rows.values())} bad={sum(old_bad.values())} "
                  f"{rate:.1f} files/s", flush=True)

    if not old_case_rows:
        raise SystemExit("旧数据 .pt 全部校验失败，拒绝构建空数据集")

    # ---- r14 rows: link/copy features and rewrite paths ----
    converted_r14_rows: List[Dict[str, Any]] = []
    if not args.dry_run:
        for row in r14_rows:
            case_id = _case_id(row.get("case_id"))
            frame = _frame_id(row.get("source_frame"))
            assert frame is not None
            src = resolve_path(row.get("bev_feature"), root)
            assert src is not None and src.is_file()
            dest = feature_dest(features_out, case_id, frame)
            target = materialize_r14_feature(src, dest, args.r14_feature_mode)
            merged = dict(row)
            merged["case_id"] = case_id
            merged["source_frame"] = frame
            merged["bev_feature"] = str(target)
            if "bev_encoder_feature" in merged:
                merged["bev_encoder_feature"] = str(target)
            if "transfuser_feature" in merged:
                merged["transfuser_feature"] = str(target)
            merged.setdefault("scene", scene_of(case_id))
            merged["r16_origin"] = "r14_official_1ch"
            merged["r16_source_bev_feature"] = str(src)
            converted_r14_rows.append(merged)

    # ---- stats / token mapping (only usable old rows) ----
    token_map: Counter = Counter()
    segment_map: Counter = Counter()
    rule_counts: Counter = Counter()
    normalized_counts: Counter = Counter()
    token_scope: List[Mapping[str, Any]] = (usable_candidates if args.dry_run
                                            else converted_old_rows)
    for row in token_scope:
        raw = str(row.get("decision_token_original") or row.get("decision_token"))
        normalized, details = normalize_decision_token(raw)
        token_map[(raw, normalized)] += 1
        normalized_counts[normalized] += 1
        for seg, cls, rule in details:
            segment_map[(seg, cls)] += 1
            rule_counts[rule] += 1

    # ---- merged row counts ----
    if args.dry_run:
        merged_case_rows: Counter = Counter(old_case_rows)
        merged_case_rows.update(r14_case_rows)
        merged_scene_rows: Counter = Counter(old_scene_rows)
        for row in r14_rows:
            merged_scene_rows[scene_of(_case_id(row.get("case_id")))] += 1
        merged_source_rows: Counter = Counter(old_source_rows)
        for row in r14_rows:
            merged_source_rows[str(row.get("source") or "unknown")] += 1
        merged_rows = sum(merged_case_rows.values())
    else:
        merged_case_rows = Counter(old_case_rows)
        merged_case_rows.update(r14_case_rows)
        merged_scene_rows = Counter()
        merged_source_rows = Counter()
        for row in converted_old_rows + converted_r14_rows:
            merged_scene_rows[scene_of(_case_id(row.get("case_id")))] += 1
            merged_source_rows[str(row.get("source") or "unknown")] += 1
        merged_rows = len(converted_old_rows) + len(converted_r14_rows)

    missing_val = [c for c in val_cases if r14_case_rows.get(c, 0) <= 0]
    if missing_val:
        raise SystemExit(f"固定 val case 在 r14 中不存在: {missing_val}")
    missing_scenes = [s for s in KNOWN_SCENES if merged_scene_rows.get(s, 0) <= 0]

    train_cases = sorted(c for c in merged_case_rows if c not in set(val_cases))
    train_rows = sum(merged_case_rows[c] for c in train_cases)
    val_rows = sum(merged_case_rows[c] for c in val_cases if c in merged_case_rows)
    if train_rows + val_rows != merged_rows:
        raise SystemExit(f"split 行数不一致: train={train_rows} val={val_rows} total={merged_rows}")

    # ---- warnings ----
    if missing_scenes:
        warnings.append("合并后仍缺失场景: " + ", ".join(missing_scenes))
    old_scenes = set(old_scene_rows)
    r14_scenes = {scene_of(_case_id(r.get("case_id"))) for r in r14_rows}
    for scene in ("S4", "S5", "S9"):
        if scene not in old_scenes and scene not in r14_scenes:
            warnings.append(f"{scene}: 旧数据和 r14 均无样本")
    if "S6" in old_scenes and "S6" not in r14_scenes:
        s6_sources = {str(r.get("source")) for r in old_rows
                      if scene_of(_case_id(r.get("case_id"))) == "S6"}
        warnings.append(f"S6 仅来自旧数据，source={sorted(s6_sources)}；无 r14 S6 样本")
    golden_old = sorted({_case_id(r.get("case_id")) for r in old_rows
                         if _case_id(r.get("case_id")) in golden_val})
    if golden_old:
        golden_old_rows = sum(1 for r in old_rows
                              if _case_id(r.get("case_id")) in golden_val)
        if args.exclude_golden_val:
            warnings.append(
                "旧数据与 golden_val_cases 重叠，已按 --exclude-golden-val 整 case 排除: "
                f"cases={golden_old} old_rows={golden_old_rows}")
        else:
            warnings.append(
                "旧数据与 golden_val_cases 重叠（默认仍进入 train，未静默删除）: "
                f"cases={golden_old} old_rows={golden_old_rows}；"
                "如需严格隔离，请用 --exclude-golden-val 或自行排除")
    slow_segments = sum(v for (seg, cls), v in segment_map.items()
                        if any(w.strip() == "slow" for w in seg.split("+")))
    if slow_segments:
        warnings.append(f"slow 槽位 {slow_segments} 个统一映射为 constant"
                        "（当前 5 类无 slow；见 token segment 统计）")
    direction_over_speed = sum(v for (seg, cls), v in segment_map.items()
                               if ("left" in seg or "right" in seg)
                               and ("+" in seg))
    if direction_over_speed:
        warnings.append(f"{direction_over_speed} 个『纵向+横向』槽位按横向 left/right 归一化"
                        "（转向优先，避免 constant+left 被压成 constant）")
    if old_bad:
        warnings.append(f"旧 .pt 丢弃: {dict(old_bad)}")
    if meta_bad:
        warnings.append(f"旧 JSONL 元数据非法: {len(meta_bad)} 行（未进入候选）")
    warnings.append("旧行没有 conversations/image 字段；当前 ivfc_sft loader 只需要 "
                    "prompt/decision_token/traj/bev_feature/spatial_route_points，"
                    "history_rgb 保留在 .pt 内")
    if args.r14_feature_mode == "link":
        warnings.append("r14 .pt 以硬链接放入 r16 features（同文件系统时零额外占用；"
                        "失败自动复制）")

    stats: Dict[str, Any] = {
        "generated_at": time.strftime("%Y-%m-%d %H:%M:%S"),
        "elapsed_sec": round(time.time() - started, 1),
        "dry_run": bool(args.dry_run),
        "inputs": {
            "old_jsonl": str(old_path),
            "r14_jsonl": str(r14_path),
            "fixed_val_json": str(fixed_val_path) if fixed_val_path else None,
            "golden_val_json": str(golden_val_path) if golden_val_path else None,
            "fixed_val_cases": sorted(fixed_val),
            "golden_val_cases": sorted(golden_val),
            "val_cases": val_cases,
            "exclude_scenes": sorted(exclude_scenes),
            "exclude_cases": sorted(extra_excluded),
        },
        "old": {
            "rows_total": len(old_rows),
            "cases_total": len({_case_id(r.get("case_id")) for r in old_rows}),
            "metadata_bad": len(meta_bad),
            "metadata_bad_examples": meta_bad[:10],
            "case_filtered": dict(filter_counts),
            "rows_after_case_filter": len(candidates),
            "duplicate_with_r14": dedupe_r14,
            "duplicate_within_old": dedupe_old,
            "candidates_after_dedupe": len(final_candidates),
            "bad_pt": dict(old_bad),
            "bad_pt_examples": old_bad_examples,
            "usable_rows": sum(old_case_rows.values()),
            "usable_cases": len(old_case_rows),
            "per_case_rows": dict(sorted(old_case_rows.items())),
            "source_rows": dict(sorted(old_source_rows.items())),
            "scene_rows": dict(sorted(old_scene_rows.items())),
            "channel_index_counts": dict(channel_index_counts),
            "lidar_nonzero_frac": _pct(old_nonzero),
            "history_nonzero_frac": _pct(old_history_nonzero),
            "expected_feature_bytes": expected_old_feature_bytes,
        },
        "r14": {
            "rows": len(r14_rows),
            "cases": len(r14_case_rows),
            "per_case_rows": dict(sorted(r14_case_rows.items())),
            "lidar_nonzero_frac": _pct(r14_nonzero),
            "feature_mode": args.r14_feature_mode,
        },
        "merged": {
            "rows": merged_rows,
            "cases": len(merged_case_rows),
            "per_case_rows": dict(sorted(merged_case_rows.items())),
            "scene_rows": dict(sorted(merged_scene_rows.items())),
            "source_rows": dict(sorted(merged_source_rows.items())),
            "missing_scenes": missing_scenes,
        },
        "tokens": {
            "target_classes": ["accelerate", "constant", "left", "right", "stop"],
            "rule_counts": dict(rule_counts),
            "normalized_counts": dict(sorted(normalized_counts.items())),
            "raw_to_normalized": [
                {"raw": raw, "normalized": norm, "count": count}
                for (raw, norm), count in sorted(token_map.items(), key=lambda x: (-x[1], x[0]))
            ],
            "segment_map": [
                {"raw_segment": seg, "normalized": cls, "count": count}
                for (seg, cls), count in sorted(segment_map.items(), key=lambda x: (-x[1], x[0]))
            ],
        },
        "split": {
            "train_cases": train_cases,
            "val_cases": val_cases,
            "train_rows": train_rows,
            "val_rows": val_rows,
        },
        "warnings": warnings,
    }
    if args.token_stats_scope_note:
        stats["tokens"]["scope_note"] = args.token_stats_scope_note
    stats["split"]["rows_per_case"] = dict(sorted(merged_case_rows.items()))

    # ---- write outputs ----
    if not args.dry_run:
        features_out.mkdir(parents=True, exist_ok=True)
        all_rows = converted_old_rows + converted_r14_rows
        all_rows.sort(key=lambda r: (_case_id(r.get("case_id")),
                                     int(r.get("source_frame") or -1),
                                     str(r.get("r16_origin"))))
        out_path.parent.mkdir(parents=True, exist_ok=True)
        tmp_jsonl = out_path.with_name(out_path.name + ".tmp")
        with tmp_jsonl.open("w", encoding="utf-8") as fh:
            for row in all_rows:
                fh.write(json.dumps(row, ensure_ascii=False) + "\n")
        os.replace(tmp_jsonl, out_path)

        feature_files = sorted(p for p in features_out.rglob("*.pt") if p.is_file())
        logical_bytes = sum(p.stat().st_size for p in feature_files)
        old_bytes = 0
        r14_bytes = 0
        r14_linked_bytes = 0
        for row in converted_old_rows:
            old_bytes += os.path.getsize(row["bev_feature"])
        for row in converted_r14_rows:
            dest = Path(row["bev_feature"])
            src = Path(row["r16_source_bev_feature"])
            size = dest.stat().st_size
            r14_bytes += size
            try:
                if dest.stat().st_ino == src.stat().st_ino:
                    r14_linked_bytes += size
            except OSError:
                pass
        r14_copied_bytes = r14_bytes - r14_linked_bytes
        jsonl_bytes = out_path.stat().st_size
        stats["output"] = {
            "data_jsonl": str(out_path),
            "jsonl_bytes": jsonl_bytes,
            "features_dir": str(features_out),
            "feature_files": len(feature_files),
            "feature_bytes_logical": logical_bytes,
            "old_feature_bytes": old_bytes,
            "r14_feature_bytes": r14_bytes,
            "r14_linked_bytes": r14_linked_bytes,
            "r14_copied_bytes": r14_copied_bytes,
            "new_disk_bytes": old_bytes + r14_copied_bytes + jsonl_bytes,
        }
        stats["split"]["rows_per_case"] = dict(sorted(merged_case_rows.items()))

        split_path = out_path.with_suffix(".split.json")
        split_payload = {
            "data_jsonl": str(out_path),
            "features_dir": str(features_out),
            "rows": merged_rows,
            "cases": len(merged_case_rows),
            "train_cases": train_cases,
            "val_cases": val_cases,
            "train_rows": train_rows,
            "val_rows": val_rows,
            "rows_per_case": dict(sorted(merged_case_rows.items())),
            "scene_rows": dict(sorted(merged_scene_rows.items())),
            "source_rows": dict(sorted(merged_source_rows.items())),
            "missing_scenes": missing_scenes,
            "old_usable_rows": sum(old_case_rows.values()),
            "r14_rows": len(r14_rows),
            "warnings": warnings,
        }
        split_path.write_text(json.dumps(split_payload, ensure_ascii=False, indent=2) + "\n",
                              encoding="utf-8")
        stats["output"]["split_json"] = str(split_path)

        if args.verify_samples and args.verify_samples > 0:
            stats["verification"] = verify_output(
                out_path, features_out, args.verify_samples, args.seed,
                require_under=(args.r14_feature_mode != "reference"))
            if stats["verification"]["failures"]:
                raise SystemExit(f"随机 .pt 校验失败: {stats['verification']['failures'][:5]}")

    summary_path = resolve_path(args.summary_json, root)
    if summary_path is None:
        summary_path = out_path.with_suffix(".summary.json" if args.dry_run else ".stats.json")
    summary_path.parent.mkdir(parents=True, exist_ok=True)
    summary_path.write_text(json.dumps(stats, ensure_ascii=False, indent=2) + "\n",
                            encoding="utf-8")
    stats["summary_json"] = str(summary_path)

    print_summary(stats)
    return stats


# ---------------------------------------------------------------------------
# Output verification
# ---------------------------------------------------------------------------
def verify_output(out_path: Path, features_out: Path, count: int, seed: int,
                  require_under: bool = True) -> Dict[str, Any]:
    import torch

    rows, errors = load_jsonl(out_path)
    if errors:
        return {"checked": 0, "failures": [f"jsonl errors: {errors[:3]}"]}
    rng = random.Random(seed)
    sample = rng.sample(rows, min(count, len(rows)))
    failures: List[str] = []
    nonzero: List[float] = []
    for row in sample:
        path = resolve_path(row.get("bev_feature"), Path.cwd())
        case_id = _case_id(row.get("case_id"))
        frame = _frame_id(row.get("source_frame"))
        if path is None or not path.is_absolute() or not path.is_file():
            failures.append(f"{case_id}/{frame}: missing/relative bev_feature={row.get('bev_feature')}")
            continue
        if features_out not in path.parents and require_under:
            failures.append(f"{case_id}/{frame}: feature not under {features_out}: {path}")
        payload = torch.load(path, map_location="cpu", weights_only=True, mmap=True)
        grid = payload.get("bev_grid")
        history = payload.get("history_rgb")
        names = payload.get("bev_channel_names")
        if _shape_of(grid) != BEV_NEW_SHAPE:
            failures.append(f"{case_id}/{frame}: grid shape {_shape_of(grid)}")
            continue
        if list(names or []) != [LIDAR_CHANNEL]:
            failures.append(f"{case_id}/{frame}: channel names {names!r}")
        if _shape_of(history) != HISTORY_SHAPE:
            failures.append(f"{case_id}/{frame}: history shape {_shape_of(history)}")
        if not _finite(grid) or not _finite(history):
            failures.append(f"{case_id}/{frame}: NaN/Inf")
        frac = _nonzero_fraction(grid)
        nonzero.append(frac)
        if frac <= 0.0:
            failures.append(f"{case_id}/{frame}: all-zero lidar")
        if _nonzero_fraction(history) <= 0.0:
            failures.append(f"{case_id}/{frame}: all-zero history")
        pf = _frame_id(payload.get("frame_id"))
        if pf is not None and frame is not None and pf != frame:
            failures.append(f"{case_id}/{frame}: payload frame_id={pf}")
    result = {
        "checked": len(sample),
        "seed": seed,
        "failures": failures,
        "fail_count": len(failures),
        "lidar_nonzero_frac": _pct(nonzero),
        "examples": [str(resolve_path(r.get("bev_feature"), Path.cwd())) for r in sample[:5]],
    }
    print(f"[r16][verify] checked={len(sample)} failures={len(failures)} "
          f"lidar_nonzero={result['lidar_nonzero_frac']}", flush=True)
    if failures:
        for item in failures[:10]:
            print(f"[r16][verify] FAIL {item}", flush=True)
    return result


# ---------------------------------------------------------------------------
# Report
# ---------------------------------------------------------------------------
def _fmt_rows(counter: Mapping[str, int]) -> str:
    return ", ".join(f"{k}={v}" for k, v in sorted(counter.items()))


def print_summary(stats: Mapping[str, Any]) -> None:
    old = stats["old"]
    merged = stats["merged"]
    split = stats["split"]
    print("=" * 78, flush=True)
    print(f"[r16] mode={'DRY-RUN' if stats['dry_run'] else 'WRITE'}", flush=True)
    print(f"[r16] old rows={old['rows_total']} cases={old['cases_total']} "
          f"case_filtered={old['case_filtered']}", flush=True)
    print(f"[r16] old after filter={old['rows_after_case_filter']} "
          f"dedupe_r14={old['duplicate_with_r14']} dedupe_old={old['duplicate_within_old']} "
          f"candidates={old['candidates_after_dedupe']}", flush=True)
    print(f"[r16] old bad_pt={old['bad_pt']} usable={old['usable_rows']} "
          f"cases={old['usable_cases']}", flush=True)
    print(f"[r16] old scenes={old['scene_rows']} sources={old['source_rows']}", flush=True)
    print(f"[r16] old lidar nonzero={old['lidar_nonzero_frac']}", flush=True)
    print(f"[r16] tokens normalized={stats['tokens']['normalized_counts']}", flush=True)
    print(f"[r16] tokens rules={stats['tokens']['rule_counts']}", flush=True)
    print(f"[r16] merged rows={merged['rows']} cases={merged['cases']} "
          f"scenes={merged['scene_rows']}", flush=True)
    print(f"[r16] split train={split['train_rows']} rows/{len(split['train_cases'])} cases "
          f"val={split['val_rows']} rows/{split['val_cases']}", flush=True)
    print(f"[r16] missing scenes={merged['missing_scenes']}", flush=True)
    if stats.get("output"):
        out = stats["output"]
        print(f"[r16] output jsonl={out['data_jsonl']} "
              f"({out['jsonl_bytes'] / 1024**2:.1f} MiB)", flush=True)
        print(f"[r16] features={out['feature_files']} files "
              f"logical={out['feature_bytes_logical'] / 1024**3:.2f} GiB "
              f"new_disk={out['new_disk_bytes'] / 1024**3:.2f} GiB "
              f"(old={out['old_feature_bytes'] / 1024**3:.2f} GiB, "
              f"r14_linked={out['r14_linked_bytes'] / 1024**3:.2f} GiB)", flush=True)
    for warning in stats["warnings"]:
        print(f"[r16] warning: {warning}", flush=True)
    print(f"[r16] summary -> {stats.get('summary_json')}", flush=True)
    print("=" * 78, flush=True)


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------
def parse_args(argv: Optional[Sequence[str]] = None) -> argparse.Namespace:
    repo_root = Path(__file__).resolve().parent.parent
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--root", default=str(repo_root),
                        help="Open_Docker 根目录（默认脚本上一级）。")
    parser.add_argument("--old-jsonl", default="sft_data/r13_mixed.jsonl")
    parser.add_argument("--r14-jsonl", default="sft_data/r14_official.jsonl")
    parser.add_argument("--out", default="sft_data/r16_official_mixed.jsonl")
    parser.add_argument("--features-out", default="sft_data/r16_official_features")
    parser.add_argument("--summary-json", default=None,
                        help="统计 JSON 路径；默认放在输出 jsonl 旁边。")
    parser.add_argument("--fixed-val-json", default="tools/autopilot_validation_set.json")
    parser.add_argument("--golden-val-json", default="tools/golden_val_cases.json")
    parser.add_argument("--val-cases", default=",".join(DEFAULT_VAL_CASES))
    parser.add_argument("--exclude-scenes", default=",".join(DEFAULT_EXCLUDE_SCENES))
    parser.add_argument("--exclude-cases", default="",
                        help="额外整 case 排除，逗号分隔。")
    parser.add_argument("--exclude-golden-val", action="store_true",
                        help="同时排除 golden_val_cases 中的旧 case（默认不排除，只警告）。")
    parser.add_argument("--r14-feature-mode", choices=("link", "copy", "reference"),
                        default="link",
                        help="r14 .pt 放入 r16 features 的方式：硬链接/复制/仅引用原路径。")
    parser.add_argument("--dry-run", action="store_true",
                        help="只扫描并输出统计，不写 .pt / jsonl。")
    parser.add_argument("--verify-samples", type=int, default=20,
                        help="写完后随机抽查的 .pt 数量（0 关闭）。")
    parser.add_argument("--seed", type=int, default=20261210)
    parser.add_argument("--progress-every", type=int, default=500)
    parser.add_argument("--min-free-gb", type=float, default=3.0)
    parser.add_argument("--skip-disk-check", action="store_true")
    parser.add_argument("--token-stats-scope-note", default="",
                        help="写入 summary 的 token 统计口径说明。")
    parser.add_argument("--token-self-test", action="store_true",
                        help="只跑 token 归一化自检。")
    return parser.parse_args(argv)


def main(argv: Optional[Sequence[str]] = None) -> None:
    args = parse_args(argv)
    if args.token_self_test:
        raise SystemExit(token_self_test())
    if args.exclude_golden_val:
        golden = load_case_set(resolve_path(args.golden_val_json, Path(args.root)))
        existing = {c.strip() for c in args.exclude_cases.split(",") if c.strip()}
        args.exclude_cases = ",".join(sorted(existing | golden))
    if args.dry_run:
        args.token_stats_scope_note = (
            args.token_stats_scope_note or
            "dry-run: token 映射统计覆盖去重后全部候选行；最终 usable 行以 old.usable_rows 为准")
    build(args)


if __name__ == "__main__":
    main()
