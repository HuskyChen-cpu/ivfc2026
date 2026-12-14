# -*- coding: utf-8 -*-
"""工作站模型冒烟测试：加载 AutoMoT 并用合成输入跑一次真实推理。

只依赖已传到工作站的代码和权重；不启动 CARLA / Docker / SDK 服务。

用法（在 autocar/Open_Docker 目录下）：
    source ~/anaconda3/etc/profile.d/conda.sh
    conda activate ivfc-model
    export AUTOMOT_SRC=/home/root1/桌面/autocar/Open_Docker/third_party/AutoMoT-release
    export AUTOMOT_MODEL_PATH=$AUTOMOT_SRC/Automot/checkpoints
    export QWEN3VL_PATH=$AUTOMOT_MODEL_PATH
    export IVFC_DEVICE=cuda:0
    python sdk/examples/ivfc_agent/tools/model_smoke_test.py
"""
import os
import sys
import time

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
_EXAMPLES = os.path.dirname(os.path.dirname(_HERE))
if _EXAMPLES not in sys.path:
    sys.path.insert(0, _EXAMPLES)

from ivfc_agent.config import AgentConfig  # noqa: E402
from ivfc_agent.contracts import ModelInput  # noqa: E402
from ivfc_agent.models.automot_backend import AutomotBackend  # noqa: E402


def _synthetic_input() -> ModelInput:
    """构造与官方推理链一致的合成输入。"""
    rgb = [
        np.full((256, 512, 3), 90 + 10 * i, dtype=np.uint8)
        for i in range(4)
    ]
    bev_rgb = np.zeros((900, 1600, 3), dtype=np.uint8)
    lidar_bev = np.zeros((1, 256, 256), dtype=np.float32)
    lidar_bev[0, 100:110, 120:130] = 0.2
    return ModelInput(
        frame_idx=0,
        timestamp=0.05,
        rgb_sequence=rgb,
        bev_rgb=bev_rgb,
        lidar_bev=lidar_bev,
        target_point=np.array([10.0, 0.0], dtype=np.float32),
        next_target_point=np.array([20.0, 0.0], dtype=np.float32),
        speed=5.0,
        route_ego=np.zeros((20, 2), dtype=np.float32),
        command='LANEFOLLOW',
        ego_pose=(0.0, 0.0, 0.0),
        remaining_distance=100.0,
    )


def main() -> int:
    cfg = AgentConfig.from_env()
    print('[smoke] src     =', cfg.model.automot_src)
    print('[smoke] checkpoint =', cfg.model.automot_model_path)
    print('[smoke] device  =', cfg.model.device, flush=True)

    backend = AutomotBackend(cfg.model)
    t0 = time.perf_counter()
    backend.load()
    print('[smoke] load %.1f s' % (time.perf_counter() - t0), flush=True)

    pred = backend.infer(_synthetic_input())
    print('[smoke] backend   =', pred.source)
    print('[smoke] traj      =', pred.traj.shape, pred.traj.dtype)
    print('[smoke] route     =', pred.route.shape, pred.route.dtype)
    print('[smoke] latency   = %.1f ms' % (pred.latency_s * 1000))
    print('[smoke] decision  =', pred.decision[:200])
    ok = (pred.traj.shape == (6, 2) and pred.route.shape == (20, 2)
          and np.isfinite(pred.traj).all() and np.isfinite(pred.route).all())
    backend.close()
    print('[smoke] RESULT:', 'PASS' if ok else 'FAIL')
    return 0 if ok else 1


if __name__ == '__main__':
    raise SystemExit(main())
