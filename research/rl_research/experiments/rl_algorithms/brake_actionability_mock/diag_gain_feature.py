"""Diagnostic: does the oracle policy actually use the brake-gain feature?

Train oracle seed0, then evaluate at true brake gain=5.0 while overriding only
the policy's gain feature to 2.5 / 5.0 / 7.5.  Identical behavior means the
policy ignores the feature (conditioning is not actionable).
"""
import sys
import numpy as np

sys.path.insert(0, ".")
import run  # noqa: E402


def main():
    model = run.train_ppo(0, "oracle")
    for fg in [2.5, 5.0, 7.5]:
        rets, progs, brakes, succ = [], [], [], 0
        for ep in range(5):
            env = run.BrakeGainWrapper(
                run.IVFCBellEnv(seed=123 + ep), gain=5.0, mode="oracle")
            env.feature_gain_override = fg
            obs, _ = env.reset(seed=123 + ep)
            ret, done = 0.0, False
            bs = []
            info = {}
            while not done:
                action, _ = model.predict(obs, deterministic=True)
                obs, reward, terminated, truncated, info = env.step(action)
                ret += reward
                bs.append(info["brake"])
                done = bool(terminated or truncated)
            rets.append(ret)
            progs.append(info["progress"])
            brakes.append(np.mean(bs))
            succ += int(info.get("success", False))
        print(f"GAIN_FEATURE_DIAG feature_gain={fg:.2f} reward={np.mean(rets):.2f} "
              f"success={succ}/5 progress={np.mean(progs):.2f} "
              f"brake_mean={np.mean(brakes):.4f}", flush=True)


if __name__ == "__main__":
    main()
