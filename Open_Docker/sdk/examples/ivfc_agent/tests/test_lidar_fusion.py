# -*- coding: utf-8 -*-
"""双帧 LiDAR 对齐/融合单测：静止世界点在 ego 运动后应重合。"""
import os
import sys
import unittest

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
_EXAMPLES = os.path.dirname(os.path.dirname(_HERE))
if _EXAMPLES not in sys.path:
    sys.path.insert(0, _EXAMPLES)

from ivfc_agent.lidar_fusion import align_lidar, fuse_lidar, relative_transform  # noqa: E402


class TestLidarFusion(unittest.TestCase):
    def test_relative_transform_translation_only(self):
        trans, rot = relative_transform((0.0, 0.0, 0.0), (1.0, 0.0, 0.0))
        self.assertAlmostEqual(float(trans[0]), 1.0)
        self.assertAlmostEqual(float(rot), 0.0)

    def test_static_point_aligns_between_frames(self):
        # 世界点 (10,0,0)：帧1 ego 在原点 -> ego (10,0,0)；
        # 帧2 ego 前进 1 m -> ego (9,0,0)。
        prev = np.array([[10.0, 0.0, 0.0]])
        curr = np.array([[9.0, 0.0, 0.0]])
        trans, rot = relative_transform((0.0, 0.0, 0.0), (1.0, 0.0, 0.0))
        aligned = align_lidar(prev, trans, rot)
        self.assertTrue(np.allclose(aligned, curr, atol=1e-9))

    def test_rotation_and_translation_order(self):
        # prev 在原点朝向 0，curr 在 (0,1) 朝向 pi/2；
        # 世界点 (10,0) 在 curr ego 系应为 (-1,-10)。
        trans, rot = relative_transform((0.0, 0.0, 0.0), (0.0, 1.0, np.pi / 2))
        aligned = align_lidar(np.array([[10.0, 0.0, 0.0]]), trans, rot)
        self.assertTrue(np.allclose(aligned[0, :3], [-1.0, -10.0, 0.0], atol=1e-9))

    def test_intensity_column_is_preserved(self):
        prev = np.array([[10.0, 0.0, 0.0, 0.7]])
        aligned = align_lidar(prev, np.array([1.0, 0.0, 0.0]), 0.0)
        self.assertEqual(aligned.shape, (1, 4))
        self.assertAlmostEqual(float(aligned[0, 0]), 9.0)
        self.assertAlmostEqual(float(aligned[0, 3]), 0.7)

    def test_fuse_first_frame_and_concatenation(self):
        curr = np.array([[9.0, 0.0, 0.0], [8.0, 1.0, 0.5]])
        first = fuse_lidar(None, None, curr, (1.0, 0.0, 0.0))
        self.assertEqual(first.shape, curr.shape)
        fused = fuse_lidar(
            np.array([[10.0, 0.0, 0.0]]), (0.0, 0.0, 0.0),
            curr, (1.0, 0.0, 0.0))
        self.assertEqual(fused.shape[0], 3)


if __name__ == '__main__':
    unittest.main()
