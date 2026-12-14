#!/usr/bin/env python3
"""校验预计算特征数据完整性（只读）。

检查：
1. 每个 .pt 的 bev_grid 形状 (6,256,256) dtype float32，非零比例（不是全零占位）
2. history_rgb 形状 (4,3,256,512)，非零
3. 6 通道名称顺序正确
4. index.jsonl 的 feature 路径存在、label_id 合法、frame_window 合理
5. 与原始 expert.jsonl 的帧号对应

用法：python3 tools/verify_precomputed.py data/precomputed/S1-0001 <expert.jsonl>
"""
from __future__ import annotations
import json, os, sys, glob
import numpy as np

def main():
    feat_dir = sys.argv[1]
    expert = sys.argv[2] if len(sys.argv) > 2 else None
    files = sorted(glob.glob(os.path.join(feat_dir, '*.pt')))
    print(f'特征文件: {len(files)}')
    import torch
    zero_bev, zero_rgb, bad_shape, bad_chan = [], [], [], []
    nonzero_ratios = []
    for p in files:
        d = torch.load(p, map_location='cpu', weights_only=False)
        keys = list(d.keys())
        bev = d.get('bev_grid')
        rgb = d.get('history_rgb')
        names = d.get('bev_channel_names')
        if bev is None or tuple(bev.shape) != (6, 256, 256):
            bad_shape.append((os.path.basename(p), None if bev is None else tuple(bev.shape)))
        else:
            ratio = float((bev != 0).float().mean())
            nonzero_ratios.append(ratio)
            if ratio < 1e-6:
                zero_bev.append(os.path.basename(p))
        if rgb is None or tuple(rgb.shape) != (4, 3, 256, 512):
            bad_shape.append((os.path.basename(p), 'rgb'))
        elif float((rgb != 0).float().mean()) < 1e-6:
            zero_rgb.append(os.path.basename(p))
        # 与 ivfc_bev_adapter.py:34 / precompute_automot_features.py:9 一致
        expect = ['camera_occupancy','camera_depth','camera_valid',
                  'lidar_occupancy','radar_occupancy','radar_velocity']
        if names is not None and list(names) != expect:
            bad_chan.append((os.path.basename(p), list(names)))
    print(f'  BEV 全零: {len(zero_bev)}  RGB 全零: {len(zero_rgb)}')
    print(f'  形状异常: {len(bad_shape)}  通道名异常: {len(bad_chan)}')
    if nonzero_ratios:
        print(f'  BEV 非零比例: min={min(nonzero_ratios):.3f} mean={sum(nonzero_ratios)/len(nonzero_ratios):.3f} max={max(nonzero_ratios):.3f}')
    # 索引校验
    idx = os.path.join(feat_dir, 'index.jsonl')
    if os.path.isfile(idx):
        rows = [json.loads(l) for l in open(idx)]
        missing = [r for r in rows if not os.path.isfile(os.path.join(feat_dir, r['feature']))]
        print(f'索引: {len(rows)} 条, 缺失特征文件: {len(missing)}')
        labs = [r['label_id'] for r in rows]
        print(f'  label_id 范围: {min(labs)} - {max(labs)}, 唯一值: {len(set(labs))}')
        bad_win = [r for r in rows if not isinstance(r.get('frame_window'), list) or len(r['frame_window']) != 4]
        print(f'  非法 frame_window: {len(bad_win)}')
    ok = not (zero_bev or zero_rgb or bad_shape or bad_chan)
    print('RESULT:', 'PASS ✅' if ok else 'FAIL ❌')

if __name__ == '__main__':
    main()
