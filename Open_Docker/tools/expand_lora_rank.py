#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""把 r11 的 rank16 LoRA 零填充扩到 rank32，功能等价、新增容量从零开始。

用法（工作站）：
  python tools/expand_lora_rank.py \
    --input  $WS/sft_out_r11/final \
    --output $WS/sft_out_r11_rank32/final \
    --rank 32 --alpha 64

原理：
  LoRA W' = W + (alpha/r) * B @ A
  r11: r=16, alpha=32 -> scale=2
  新:  r=32, alpha=64 -> scale=2
  对每个 lora_A [16,in] 补 16 行零；lora_B [out,16] 补 16 列零；
  初始 B_new @ A_new 与原 B @ A 完全一致，新增 rank 的梯度从 0 开始学。
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import sys

try:
    import torch
    from safetensors.torch import load_file, save_file
except ImportError as exc:  # pragma: no cover
    raise SystemExit("需要 torch + safetensors: %s" % exc)


def main(argv=None):
    """把低 rank LoRA adapter 零填充扩展到更高 rank，并改写配置。

    参数（命令行）:
        --input: 源 final 目录，需含 adapter_model.safetensors + adapter_config.json。
        --output: 目标目录；不存在会创建。
        --rank: 目标 rank（默认 32）。
        --alpha: 目标 lora_alpha（默认 64）。
    返回:
        0 成功（含 dry-run 和「已是目标 rank」两种情况）。
    边界/副作用:
        * 只扩不缩：old_rank > target 直接报错退出。
        * old_rank == target 时不复制文件，只打印提示后返回 0。
        * 只改 lora_A/lora_B 两个维度；其他张量（如 embedding/head）原样拷贝。
        * 删除 rank_pattern/alpha_pattern，避免 PEFT 按层覆盖与统一 rank 冲突。
    """
    p = argparse.ArgumentParser()
    p.add_argument('--input', required=True, help='r11 final 目录（adapter_model.safetensors + adapter_config.json + bev_adapter.safetensors）')
    p.add_argument('--output', required=True, help='新 rank 目录')
    p.add_argument('--rank', type=int, default=32)
    p.add_argument('--alpha', type=float, default=64.0)
    p.add_argument('--dry-run', action='store_true')
    a = p.parse_args(argv)

    model_path = os.path.join(a.input, 'adapter_model.safetensors')
    cfg_path = os.path.join(a.input, 'adapter_config.json')
    if not os.path.isfile(model_path) or not os.path.isfile(cfg_path):
        raise SystemExit('缺少 adapter_model.safetensors / adapter_config.json: %s' % a.input)
    cfg = json.load(open(cfg_path, encoding='utf-8'))
    old_rank = int(cfg.get('r', 0))
    old_alpha = float(cfg.get('lora_alpha', 0))
    if old_rank <= 0:
        raise SystemExit('adapter_config.json 没有有效 r: %r' % cfg.get('r'))
    if old_rank == a.rank:
        print('已经是 rank=%d，无需扩展' % a.rank)
        old_rank = a.rank
    if old_rank > a.rank:
        raise SystemExit('不能把 rank %d 缩到 %d' % (old_rank, a.rank))

    state = load_file(model_path)
    new_state = {}
    padded = 0
    for key, tensor in state.items():
        # LoRA 的两个因子形状约定：
        #   lora_A: [rank, in]   -> 补在 dim0（新增 rank 行，配零）
        #   lora_B: [out, rank]  -> 补在 dim1（新增 rank 列，配零）
        # 两处都在 rank 轴上补零，因此 B_new @ A_new == B_old @ A_old。
        if 'lora_A' in key and tensor.ndim == 2 and tensor.shape[0] == old_rank:
            pad = torch.zeros((a.rank - old_rank, tensor.shape[1]), dtype=tensor.dtype)
            new_state[key] = torch.cat([tensor, pad], dim=0).contiguous()
            padded += 1
        elif 'lora_B' in key and tensor.ndim == 2 and tensor.shape[1] == old_rank:
            pad = torch.zeros((tensor.shape[0], a.rank - old_rank), dtype=tensor.dtype)
            new_state[key] = torch.cat([tensor, pad], dim=1).contiguous()
            padded += 1
        else:
            new_state[key] = tensor
    cfg = dict(cfg)
    # r 与 alpha 同步放大，保持 scaling = alpha/r 不变（16/32=32/64=2）；
    # 否则等价性会被破坏，扩 rank 就等于偷偷改了学习率尺度。
    cfg['r'] = int(a.rank)
    cfg['lora_alpha'] = float(a.alpha)
    # 如果 PEFT 配置带了 pattern，保持简单：删除按层 rank 覆盖，统一 rank。
    cfg.pop('rank_pattern', None)
    cfg.pop('alpha_pattern', None)

    print('old rank=%s alpha=%s -> new rank=%d alpha=%s; tensors=%d padded=%d' % (
        old_rank, old_alpha, a.rank, a.alpha, len(new_state), padded))
    if a.dry_run:
        for key, tensor in list(new_state.items())[:4]:
            print(' ', key, tuple(tensor.shape))
        print('dry-run; 未写盘:', a.output)
        return 0
    os.makedirs(a.output, exist_ok=True)
    save_file(new_state, os.path.join(a.output, 'adapter_model.safetensors'))
    json.dump(cfg, open(os.path.join(a.output, 'adapter_config.json'), 'w', encoding='utf-8'),
              ensure_ascii=False, indent=2)
    # bev_adapter.safetensors 与源 LoRA 无 rank 关系，直接复制；
    # README.md 可选，避免覆盖时因缺失报错。
    for name in ('bev_adapter.safetensors', 'README.md'):
        src = os.path.join(a.input, name)
        if os.path.isfile(src):
            shutil.copy2(src, os.path.join(a.output, name))
    print('wrote', a.output)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
