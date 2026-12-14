"""CPU smoke: rule shield on dangerous mock policies (base_weak / random).

No PPO training. Evaluates shield off/on over 20 fixed episodes each.
Synthetic mock only.
"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "mock_ivfc_env"))
from ivfc_mock_env import IVFCBellEnv  # noqa: E402


def base_weak_action():
    return np.array([0.35, 0.0, 0.0], dtype=np.float32)


def random_action(rng):
    return np.array([rng.uniform(0.0, 1.0), rng.uniform(0.0, 1.0),
                     rng.uniform(-1.0, 1.0)], dtype=np.float32)


def shield_action(action, obs):
    throttle, brake, steer = [float(v) for v in action]
    speed, lateral, heading, target_speed = obs[0], obs[1], obs[2], obs[3]
    reasons = []
    if speed > target_speed + 0.5:
        new_t = min(throttle, 0.25)
        new_b = max(brake, 0.05)
        if new_t != throttle or new_b != brake:
            reasons.append("speed")
        throttle, brake = new_t, new_b
    if abs(lateral) > 1.2:
        new_s = float(np.clip(steer - 0.4 * np.sign(lateral), -1.0, 1.0))
        new_t = min(throttle, 0.4)
        if new_s != steer or new_t != throttle:
            reasons.append("lateral")
        steer, throttle = new_s, new_t
    if abs(lateral) > 1.7:
        new_t, new_b = 0.0, 1.0
        new_s = float(np.clip(-0.8 * np.sign(lateral), -1.0, 1.0))
        if (new_t, new_b, new_s) != (throttle, brake, steer):
            reasons.append("hard")
        throttle, brake, steer = new_t, new_b, new_s
    pre_t, pre_b = throttle, brake
    if throttle >= brake:
        brake = 0.0
    else:
        throttle = 0.0
    if (throttle, brake) != (pre_t, pre_b):
        reasons.append("mutex")
    return np.array([throttle, brake, steer], dtype=np.float32), reasons


def eval_policy(kind, use_shield, episodes=20, seed0=123):
    rets, progresses = [], []
    arrivals, offroads = 0, 0
    intervention_steps, total_steps = 0, 0
    action_deltas = []
    reason_counts = {"speed": 0, "lateral": 0, "hard": 0, "mutex": 0}
    for ep in range(episodes):
        env = IVFCBellEnv(seed=seed0 + ep)
        obs, _ = env.reset(seed=seed0 + ep)
        rng = np.random.default_rng(seed0 + ep + 10_000)
        done = False
        ret = 0.0
        while not done:
            raw = base_weak_action() if kind == "base_weak" else random_action(rng)
            if use_shield:
                shielded, reasons = shield_action(raw, obs)
                delta = float(np.sum(np.abs(shielded - raw)))
                if delta > 1e-6:
                    intervention_steps += 1
                    action_deltas.append(delta)
                for r in reasons:
                    reason_counts[r] += 1
            else:
                shielded = raw
            total_steps += 1
            obs, r, term, trunc, info = env.step(shielded)
            ret += r
            done = term or trunc
        rets.append(ret)
        progresses.append(info["progress"])
        arrivals += int(info["arrival"])
        offroads += int(info["off_road"])
    return (float(np.mean(rets)), float(np.mean(progresses)),
            arrivals, offroads, intervention_steps / max(total_steps, 1),
            float(np.mean(action_deltas)) if action_deltas else 0.0,
            reason_counts)


def main():
    for kind in ("base_weak", "random"):
        off = eval_policy(kind, use_shield=False)
        on = eval_policy(kind, use_shield=True)
        print(f"SHIELD_RESULT policy={kind} "
              f"off_reward={off[0]:.1f} off_progress={off[1]:.1f} "
              f"off_arrivals={off[2]} off_offroads={off[3]} "
              f"on_reward={on[0]:.1f} on_progress={on[1]:.1f} "
              f"on_arrivals={on[2]} on_offroads={on[3]} "
              f"intervention_rate={on[4]:.3f} mean_abs_delta={on[5]:.3f} "
              f"reasons={on[6]}", flush=True)


if __name__ == "__main__":
    main()
