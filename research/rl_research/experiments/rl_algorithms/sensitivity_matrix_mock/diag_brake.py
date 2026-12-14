"""Diagnostic: how much brake does the nominal residual policy use?"""
import sys
import numpy as np

sys.path.insert(0, ".")
import run  # noqa: E402


def main():
    model = run.train_nominal(0)
    for params, name in [
        (run.NOMINAL, "nominal"),
        (dict(run.NOMINAL, max_decel=2.5), "decel2.5"),
        (dict(run.NOMINAL, max_decel=7.5), "decel7.5"),
    ]:
        brakes, throttles, speeds, rets = [], [], [], []
        for ep in range(5):
            env = run.SensitivityWrapper(run.IVFCBellEnv(seed=123 + ep), **params)
            obs, _ = env.reset(seed=123 + ep)
            done, ret = False, 0.0
            while not done:
                action, _ = model.predict(obs, deterministic=True)
                obs, reward, terminated, truncated, info = env.step(action)
                brakes.append(info["brake"])
                throttles.append(info["throttle"])
                speeds.append(info["speed"])
                ret += reward
                done = bool(terminated or truncated)
            rets.append(ret)
        print(
            f"BRAKE_DIAG cond={name} reward={np.mean(rets):.2f} "
            f"brake_mean={np.mean(brakes):.4f} brake_max={np.max(brakes):.3f} "
            f"throttle_mean={np.mean(throttles):.3f} speed_mean={np.mean(speeds):.2f}",
            flush=True,
        )


if __name__ == "__main__":
    main()
