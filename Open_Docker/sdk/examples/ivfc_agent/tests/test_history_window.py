# -*- coding: utf-8 -*-
"""历史帧窗口范式测试：训练 stride=10 与运行时对齐、warmup 降级不伪造帧。

全部使用合成 RGB 帧，不加载模型、不连工作站、不跑仿真。
"""
import json
import os
import sys
import tempfile
import unittest
import warnings
from unittest import mock

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
_EXAMPLES = os.path.dirname(os.path.dirname(_HERE))
if _EXAMPLES not in sys.path:
    sys.path.insert(0, _EXAMPLES)

from ivfc_agent.config import AgentConfig  # noqa: E402
from ivfc_agent.contracts import Observation  # noqa: E402
from ivfc_agent.sensors import ObservationBuffer  # noqa: E402


def _push_frames(buffer: ObservationBuffer, labels, dt: float = 0.05) -> None:
    """用像素值当帧号写入合成帧，便于直接断言选中的帧索引。"""
    for label in labels:
        rgb = np.full((16, 16, 3), label % 256, dtype=np.uint8)
        buffer.push(Observation(
            frame_id=int(label), simulation_time=int(label) * dt, dt=dt,
            cameras={'front': rgb},
        ))


def _labels(frames) -> list[int]:
    return [int(np.asarray(frame)[0, 0, 0]) for frame in frames]


class TestTrainingStrideAlignment(unittest.TestCase):
    """训练侧 rows[::10] 的 4 帧窗口与运行时选帧必须一致。"""

    def test_stride_10_matches_training_window(self):
        buffer = ObservationBuffer(model_image_size=(8, 8), max_frames=64)
        _push_frames(buffer, range(31))  # 1 + 3*10 帧，正好够一个训练窗口
        selected = buffer.rgb_sequence(count=4, stride=10)
        self.assertEqual(_labels(selected), [0, 10, 20, 30])
        self.assertEqual(buffer.last_history_indices, (0, 10, 20, 30))
        self.assertFalse(buffer.last_history_degraded)

        # 与 precompute_automot_features.collect_windows 的规则逐项对照。
        rows = list(range(31))
        sampled = rows[::10]
        anchor = len(sampled) - 1
        expected = sampled[anchor - 4 + 1:anchor + 1]
        self.assertEqual(_labels(selected), expected)

    def test_default_stride_is_10(self):
        """不传 stride 时也走训练默认 10，而不是旧的 5。"""
        buffer = ObservationBuffer(model_image_size=(8, 8), max_frames=64)
        _push_frames(buffer, range(31))
        self.assertEqual(_labels(buffer.rgb_sequence(count=4)), [0, 10, 20, 30])

    def test_runtime_windows_keep_10_step_spacing(self):
        buffer = ObservationBuffer(model_image_size=(8, 8), max_frames=64)
        _push_frames(buffer, range(40))
        selected = _labels(buffer.rgb_sequence(count=4, stride=10))
        self.assertEqual(selected, [9, 19, 29, 39])
        self.assertEqual(np.diff(selected).tolist(), [10, 10, 10])


class TestWarmupDegradation(unittest.TestCase):
    """官方只给 2 帧 history 时在最旧侧填充，显式 warning + 降级标记。"""

    def test_two_frames_padded_oldest_side_with_warning(self):
        buffer = ObservationBuffer(model_image_size=(8, 8), max_frames=64)
        _push_frames(buffer, [0, 1])  # 模拟官方 Reset history 的 2 帧
        with self.assertWarns(RuntimeWarning) as caught:
            selected = buffer.rgb_sequence(count=4, stride=10)
        labels = _labels(selected)
        self.assertEqual(labels, [0, 0, 0, 1])  # [f1, f1, f1, f2]
        self.assertEqual(len(labels), 4)  # Base 模型输入恒为 4 帧
        self.assertEqual(buffer.last_history_indices, (0, 0, 0, 1))
        self.assertTrue(buffer.last_history_degraded)
        self.assertIn('history_degraded=true', str(caught.warning))

        # 同一个 buffer 只 warning 一次，避免每步刷屏。
        with warnings.catch_warnings(record=True) as caught_again:
            warnings.simplefilter('always')
            buffer.rgb_sequence(count=4, stride=10)
        self.assertEqual(caught_again, [])

    def test_three_frames_padded_with_oldest(self):
        """2 帧 history + 当前帧共 3 帧时同样在最旧侧补齐。"""
        buffer = ObservationBuffer(model_image_size=(8, 8), max_frames=64)
        _push_frames(buffer, [0, 1, 2])
        with self.assertWarns(RuntimeWarning):
            selected = buffer.rgb_sequence(count=4, stride=10)
        self.assertEqual(_labels(selected), [0, 0, 1, 2])
        self.assertEqual(buffer.last_history_indices, (0, 0, 1, 2))
        self.assertTrue(buffer.last_history_degraded)

    def test_degradation_state_resets_on_clear(self):
        buffer = ObservationBuffer(model_image_size=(8, 8), max_frames=64)
        _push_frames(buffer, [0, 1])
        with self.assertWarns(RuntimeWarning):
            buffer.rgb_sequence(count=4, stride=10)
        buffer.clear()
        self.assertFalse(buffer.last_history_degraded)
        self.assertEqual(buffer.last_history_indices, ())
        _push_frames(buffer, range(31))
        self.assertEqual(_labels(buffer.rgb_sequence(count=4, stride=10)),
                         [0, 10, 20, 30])
        self.assertFalse(buffer.last_history_degraded)

    def test_step_log_records_degraded_history(self):
        """runtime 把降级状态写入 step 遥测，而不是静默伪造 4 帧。"""
        if _HERE not in sys.path:
            sys.path.insert(0, _HERE)
        from test_runtime_fake import _reset_request, _step_request  # noqa: E402
        from ivfc_agent.runtime import DrivingAgent  # noqa: E402

        with tempfile.TemporaryDirectory() as tmp:
            env = {
                'IVFC_BACKEND': 'rule', 'IVFC_LOG_DIR': tmp,
                'IVFC_WARMUP_STEPS': '0', 'IVFC_MODEL_PERIOD_STEPS': '1',
                'IVFC_PRINT_EVERY_N': '1000',
            }
            with mock.patch.dict(os.environ, env):
                agent = DrivingAgent()
                agent.reset(_reset_request('history-window'))
                agent.run_step(_step_request(1))
                agent.close()
            with open(os.path.join(tmp, 'agent_events.jsonl'), encoding='utf-8') as fh:
                rows = [json.loads(line) for line in fh]
        step = next(row for row in rows if row['type'] == 'step')
        self.assertTrue(step['history_degraded'])
        self.assertEqual(step['history_indices'], [0, 0, 0, 0])
        self.assertTrue(step['telemetry']['history_degraded'])

    def test_runtime_skips_duplicate_stale_front_frames(self):
        """丢帧重放的旧 front 包不得重复写入 4 帧历史缓冲。"""
        if _HERE not in sys.path:
            sys.path.insert(0, _HERE)
        from test_runtime_fake import _reset_request, _step_request  # noqa: E402
        from ivfc_agent.runtime import DrivingAgent  # noqa: E402

        with tempfile.TemporaryDirectory() as tmp:
            env = {
                'IVFC_BACKEND': 'rule', 'IVFC_LOG_DIR': tmp,
                'IVFC_WARMUP_STEPS': '0', 'IVFC_MODEL_PERIOD_STEPS': '1',
                'IVFC_PRINT_EVERY_N': '1000',
            }
            with mock.patch.dict(os.environ, env):
                agent = DrivingAgent()
                agent.reset(_reset_request('history-dup'))
                task = {'task_id': 'news8-0137-navigation',
                        'instruction': 'follow the route'}
                first = _step_request(1)
                first['task'] = task
                agent.run_step(first)
                count = len(agent.buffer)
                self.assertEqual(count, 1)

                # frame 2 重复投递 frame 1 的旧 front 包（stale=1）。
                dup = _step_request(2)
                dup['task'] = task
                dup['sensors']['front'].update({
                    'frame_id': 1, 'timestamp': 0.05, 'stale': 1,
                    'delivery_frame_id': 2, 'delivery_timestamp': 0.10})
                agent.run_step(dup)
                self.assertEqual(len(agent.buffer), count)
                self.assertEqual(agent._history_skipped_frames, 1)

                # 延迟但前进的新帧（frame 2）仍应进入历史，不能冻结窗口。
                delayed_new = _step_request(3)
                delayed_new['task'] = task
                delayed_new['sensors']['front'].update({
                    'frame_id': 2, 'timestamp': 0.10, 'stale': 1,
                    'delivery_frame_id': 3, 'delivery_timestamp': 0.15})
                agent.run_step(delayed_new)
                self.assertEqual(len(agent.buffer), count + 1)

                # 再次回退到旧 frame 2 也要跳过。
                older = _step_request(4)
                older['task'] = task
                older['sensors']['front'].update({
                    'frame_id': 2, 'timestamp': 0.10, 'stale': 1,
                    'delivery_frame_id': 4, 'delivery_timestamp': 0.20})
                agent.run_step(older)
                self.assertEqual(len(agent.buffer), count + 1)
                self.assertEqual(agent._history_skipped_frames, 2)
                agent.close()


class TestConfigOverride(unittest.TestCase):
    """默认值对齐训练，env 可回退旧行为。"""

    def _from_clean_env(self):
        with mock.patch.dict(os.environ, {}, clear=False):
            os.environ.pop('IVFC_HISTORY_STRIDE', None)
            return AgentConfig.from_env()

    def test_default_stride_10_and_four_frames(self):
        cfg = self._from_clean_env()
        self.assertEqual(cfg.sensors.history_stride, 10)
        self.assertEqual(cfg.sensors.history_frames, 4)

    def test_env_override_and_backward_compatibility(self):
        with mock.patch.dict(os.environ, {'IVFC_HISTORY_STRIDE': '5'}):
            cfg = AgentConfig.from_env()
        self.assertEqual(cfg.sensors.history_stride, 5)  # 旧 0.25s 行为

        with mock.patch.dict(os.environ, {'IVFC_HISTORY_STRIDE': '0'}):
            cfg = AgentConfig.from_env()
        self.assertEqual(cfg.sensors.history_stride, 1)  # 非正值收敛到 1

        with mock.patch.dict(os.environ, {'IVFC_HISTORY_STRIDE': 'bad'}):
            cfg = AgentConfig.from_env()
        self.assertEqual(cfg.sensors.history_stride, 10)  # 非法值保持默认

    def test_runtime_uses_training_default(self):
        from ivfc_agent.runtime import DrivingAgent

        with mock.patch.dict(os.environ, {}, clear=False):
            os.environ.pop('IVFC_HISTORY_STRIDE', None)
            agent = DrivingAgent()
        self.assertEqual(agent.config.sensors.history_stride, 10)


if __name__ == '__main__':
    unittest.main()
