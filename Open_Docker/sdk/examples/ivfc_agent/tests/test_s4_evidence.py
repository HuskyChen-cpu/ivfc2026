"""Unit tests for the S4 camera work-zone band detector."""
import unittest

import numpy as np

from ivfc_agent.s4_evidence import S4ClosureDetector, S4EvidenceConfig


class TestS4Evidence(unittest.TestCase):
    def test_orange_barrier_band_triggers_after_confirmation(self):
        det = S4ClosureDetector(S4EvidenceConfig(confirm_frames=3))
        img = np.zeros((900, 1600, 3), dtype=np.uint8)
        img[:, :, 2] = 40  # dark bluish background
        img[480:490, 620:980] = (230, 120, 30)  # orange barrier band
        trig = []
        for _ in range(4):
            t, tel = det.update(img)
            trig.append(t)
        self.assertEqual(trig, [False, False, True, True])
        self.assertTrue(tel['triggered'])
        self.assertGreaterEqual(tel['best_run_px'], 200)

    def test_small_orange_object_and_empty_road_do_not_trigger(self):
        det = S4ClosureDetector(S4EvidenceConfig(confirm_frames=1))
        img = np.zeros((900, 1600, 3), dtype=np.uint8)
        img[480:490, 720:760] = (220, 110, 20)  # too-short object
        t, tel = det.update(img)
        self.assertFalse(t)
        self.assertFalse(tel['triggered'])
        t2, _ = det.update(None)
        self.assertFalse(t2)


if __name__ == '__main__':
    unittest.main()
