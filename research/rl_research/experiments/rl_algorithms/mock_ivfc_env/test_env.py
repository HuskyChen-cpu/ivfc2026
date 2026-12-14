"""Unit tests for the mock IVFC env (no CARLA, no GPU)."""
import numpy as np
from ivfc_mock_env import IVFCBellEnv


def test_interface():
    env = IVFCBellEnv(seed=0)
    obs, info = env.reset(seed=0)
    assert obs.shape == (10,) and obs.dtype == np.float32
    assert env.action_space.shape == (3,)
    total = 0.0
    for _ in range(50):
        obs, r, term, trunc, info = env.step(env.action_space.sample())
        assert obs.shape == (10,) and np.isfinite(obs).all()
        assert np.isfinite(r)
        assert info["cost"] in (0.0, 1.0)
        total += r
        if term or trunc:
            break
    print("test_interface OK total_reward=", round(total, 3))


def test_action_postprocess():
    env = IVFCBellEnv(seed=0)
    env.reset(seed=0)
    # Both throttle and brake positive -> only one survives.
    _, _, _, _, info = env.step(np.array([0.9, 0.8, 0.0], dtype=np.float32))
    assert info["throttle"] == 0.0 or info["brake"] == 0.0
    # Steer rate limit: first step max 0.2 from 0, then another +0.2.
    env.reset(seed=0)
    _, _, _, _, i1 = env.step(np.array([0.0, 0.0, 1.0], dtype=np.float32))
    _, _, _, _, i2 = env.step(np.array([0.0, 0.0, 1.0], dtype=np.float32))
    assert abs(i1["steer"]) <= 0.2001, i1["steer"]
    assert abs(i2["steer"] - i1["steer"]) <= 0.2001
    print("test_action_postprocess OK", i1["steer"], i2["steer"])


def test_determinism():
    a = IVFCBellEnv(seed=1)
    b = IVFCBellEnv(seed=1)
    oa, _ = a.reset(seed=1)
    ob, _ = b.reset(seed=1)
    assert np.allclose(oa, ob)
    rng = np.random.default_rng(0)
    for _ in range(20):
        act = rng.uniform(a.action_space.low, a.action_space.high).astype(np.float32)
        oa, ra, ta, tra, _ = a.step(act)
        ob, rb, tb, trb, _ = b.step(act)
        assert np.allclose(oa, ob) and abs(ra - rb) < 1e-6 and ta == tb and tra == trb
    print("test_determinism OK")


if __name__ == "__main__":
    test_interface()
    test_action_postprocess()
    test_determinism()
    print("ALL_TESTS_OK")
