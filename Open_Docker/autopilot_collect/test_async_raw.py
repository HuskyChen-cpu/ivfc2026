# -*- coding: utf-8 -*-
"""验证异步 level=1 raw 落盘：schema 兼容 + 数组逐位一致。"""
import io, tempfile, zipfile
from pathlib import Path
import numpy as np

import sys
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))


def test_npz_schema_and_bitwise():
    """自定义 zip+level1 写出的 npz 必须能被 np.load 读，数组逐位一致。"""
    from remote_agent import _save_raw_npz_for_test  # 由下方注入
    raise AssertionError('placeholder')


def test_manual_write_and_load():
    """直接复刻 worker 的写盘逻辑，验证与 np.savez_compressed 读出的数组一致。"""
    rng = np.random.default_rng(42)
    arrays = {
        'front': rng.integers(0, 255, (32, 48, 4), dtype=np.uint8),
        'lidar': rng.random((200, 4), dtype=np.float32) * 70,
        'radar_front': rng.random((20, 4), dtype=np.float32),
    }
    with tempfile.TemporaryDirectory() as td:
        p = Path(td) / '000000001.npz'
        with zipfile.ZipFile(str(p), 'w', zipfile.ZIP_DEFLATED, compresslevel=1) as zf:
            for sid, arr in arrays.items():
                buf = io.BytesIO()
                np.lib.format.write_array(buf, arr, allow_pickle=False)
                zf.writestr(sid + '.npy', buf.getvalue())
        got = np.load(str(p))
        assert set(got.files) == set(arrays)
        for sid in arrays:
            assert np.array_equal(got[sid], arrays[sid]), sid
    print('bitwise OK')


def test_level1_vs_level6_size():
    """level1 体积略大但数组一致。"""
    rng = np.random.default_rng(0)
    img = rng.integers(0, 255, (64, 96, 4), dtype=np.uint8)
    with tempfile.TemporaryDirectory() as td:
        p1, p6 = Path(td)/'l1.npz', Path(td)/'l6.npz'
        np.savez_compressed(str(p1), front=img)  # 默认 level 6
        with zipfile.ZipFile(str(p6), 'w', zipfile.ZIP_DEFLATED, compresslevel=1) as zf:
            buf = io.BytesIO(); np.lib.format.write_array(buf, img, allow_pickle=False)
            zf.writestr('front.npy', buf.getvalue())
        assert np.array_equal(np.load(str(p6))['front'], np.load(str(p1))['front'])
        print('size l1=%d l6=%d ratio=%.2f' % (p6.stat().st_size, p1.stat().st_size,
              p6.stat().st_size / p1.stat().st_size))


if __name__ == '__main__':
    test_manual_write_and_load()
    test_level1_vs_level6_size()
    print('ALL OK')
