"""Unit tests for synthetic r16 transition builder (no real data)."""
import numpy as np
from build_transitions import build_episodes, derive_control


def _row(case, frame, lateral=0.0, forward=2.0):
    traj = np.zeros((6, 2), dtype=np.float32)
    traj[:, 0] = np.arange(1, 7) * forward
    traj[:, 1] = np.linspace(0.0, lateral, 6)
    route = np.zeros((20, 2), dtype=np.float32)
    route[:, 0] = np.arange(1, 21) * 2.0
    return {"case_id": case, "frame_id": frame, "decision_token": "constant+straight",
            "traj": traj.tolist(), "spatial_route_points": route.tolist()}


def test_shapes_and_done():
    rows = [_row("S1", f) for f in range(6)]
    eps = list(build_episodes(rows, max_gap=5))
    assert len(eps) == 1 and len(eps[0]) == 5
    ts = eps[0]
    assert ts[-1].done and not ts[0].done
    assert ts[0].state.shape == (53,) and ts[0].action.shape == (3,)
    assert np.isfinite(ts[0].state).all() and np.isfinite(ts[0].action).all()
    assert (ts[0].action >= -1).all() and (ts[0].action <= 1).all()


def test_gap_splits_episode():
    rows = [_row("S1", 0), _row("S1", 1), _row("S1", 20), _row("S1", 21)]
    eps = list(build_episodes(rows, max_gap=5))
    assert len(eps) == 2
    assert [len(e) for e in eps] == [1, 1]
    assert all(e[-1].done for e in eps)


def test_steer_sign():
    traj = np.zeros((6, 2), dtype=np.float32)
    traj[:, 0] = 2.0
    traj[0, 1] = 0.5  # left of ego
    a = derive_control(traj)
    assert a[2] < 0  # steer negative to correct left offset
    assert 0.0 <= a[0] <= 1.0


def test_malformed_skipped():
    rows = [_row("S1", 0), {"case_id": "S1", "frame_id": 1, "traj": [[0, 0]]}]
    eps = list(build_episodes(rows))
    assert getattr(build_episodes, "skipped") == 1
    assert all(len(e) >= 1 for e in eps) or eps == []


if __name__ == "__main__":
    test_shapes_and_done()
    test_gap_splits_episode()
    test_steer_sign()
    test_malformed_skipped()
    print("ALL_TESTS_OK")
