"""CPU smoke: capped distance-aware brake prior + comfort metrics.

Round 149 showed the uncapped physics prior is accurate but not gentler:
at high brake gain it commands large brake and reaches high peak decel.
This probe caps the physics brake command and checks whether we can keep
100% success while reducing peak decel / brake-change rate.

Rule variants: fixed .5, physics target 60 with caps .30/.35/.40/.50,
physics target 62 with cap .40.  PPO + physics target 60 cap .40 at 20k x
5 seeds.  Synthetic mock only; CPU-only. Not CARLA.
"""
from __future__ import annotations

import os
import sys
import time
from pathlib import Path

import gymnasium as gym
import numpy as np
from stable_baselines3 import PPO
from stable_baselines3.common.vec_env import DummyVecEnv

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "mock_ivfc_env"))
from ivfc_mock_env import IVFCBellEnv  # noqa: E402

ALPHA = float(os.environ.get("ALPHA", "0.25"))
TRAIN_STEPS = int(os.environ.get("TRAIN_STEPS", "20000"))
EVAL_EPISODES = 20
EVAL_SEED0 = 123
STOP_START = 50.0
STOP_LIMIT = float(os.environ.get("STOP_LIMIT", "65.0"))
STOP_SPEED = float(os.environ.get("STOP_SPEED", "0.75"))
DT = 0.1
BRAKE_GRID = [2.5, 3.5, 5.0, 6.5, 7.5]


def base_action(obs):
    speed, lateral, heading, target_speed = obs[0], obs[1], obs[2], obs[3]
    throttle = float(np.clip(0.45 + 0.25 * (target_speed - speed), 0.0, 1.0))
    steer = float(np.clip(-0.4 * lateral - 0.8 * heading, -1.0, 1.0))
    return np.array([throttle, 0.0, steer], dtype=np.float32)


class BrakeTaskWrapper(gym.Wrapper):
    def __init__(self, env, brake_gain=5.0, prior="none", brake_bias=0.0,
                 stop_target=60.0, assumed_decel=2.5, brake_cap=1.0,
                 stop_start=STOP_START, stop_limit=STOP_LIMIT,
                 stop_speed=STOP_SPEED):
        super().__init__(env)
        self.brake_gain = float(brake_gain)
        self.prior = prior
        self.brake_bias = float(brake_bias)
        self.stop_target = float(stop_target)
        self.assumed_decel = max(float(assumed_decel), 0.1)
        self.brake_cap = float(np.clip(brake_cap, 0.0, 1.0))
        self.stop_start = float(stop_start)
        self.stop_limit = float(stop_limit)
        self.stop_speed = float(stop_speed)
        self.action_space = gym.spaces.Box(-1.0, 1.0, shape=(3,), dtype=np.float32)
        self._obs = None
        self._prev_progress = 0.0
        self._prev_steer = 0.0
        self._done = False

    def _set_cfg(self):
        self.env.cfg.max_decel = self.brake_gain

    def _modify_obs(self, obs):
        obs = np.asarray(obs, dtype=np.float32).copy()
        if self._prev_progress >= self.stop_start:
            obs[3] = 0.0
        return obs

    def reset(self, **kwargs):
        self._set_cfg()
        obs, info = self.env.reset(**kwargs)
        self._prev_progress = 0.0
        self._prev_steer = 0.0
        self._done = False
        self._obs = self._modify_obs(obs)
        return self._obs, info

    def _physics_brake(self):
        # Distance to the desired stop point.  On a real vehicle this is the
        # stop-line / lead-vehicle distance, not progress.
        d = max(self.stop_target - self._prev_progress, 0.5)
        v = max(float(self._obs[0]), 0.0)
        a_req = v * v / (2.0 * d)
        cmd = float(np.clip(a_req / self.assumed_decel, 0.0, 1.0))
        return min(cmd, self.brake_cap)

    def step(self, residual):
        base = base_action(self._obs)
        action = base + ALPHA * np.asarray(residual, dtype=np.float32)
        action[0] = np.clip(action[0], 0.0, 1.0)
        action[1] = np.clip(action[1], 0.0, 1.0)
        action[2] = np.clip(action[2], -1.0, 1.0)
        if self._prev_progress >= self.stop_start:
            if self.prior == "fixed" and self.brake_bias > 0.0:
                action[1] = np.clip(action[1] + self.brake_bias, 0.0, 1.0)
            elif self.prior == "physics":
                # At least the computed brake; a learned residual may add more.
                action[1] = max(action[1], self._physics_brake())
        obs, reward, terminated, truncated, info = self.env.step(action)
        progress = float(info["progress"])
        speed = float(info["speed"])
        success = (progress >= self.stop_start and speed <= self.stop_speed
                   and not info["off_road"])
        overshoot = (progress > self.stop_limit and not success)
        if progress >= self.stop_start:
            dsteer = abs(float(info["steer"]) - self._prev_steer)
            reward = (0.1 * (progress - self._prev_progress)
                      - 0.5 * speed
                      - 0.2 * abs(info["lateral"])
                      - 0.05 * abs(info["steer"])
                      - 0.05 * dsteer)
        if success:
            reward += 5.0
            terminated = True
        elif overshoot:
            reward -= 5.0
            terminated = True
        elif (terminated or truncated) and not success:
            if info["off_road"] or info["arrival"]:
                reward -= 5.0
        self._prev_progress = progress
        self._prev_steer = float(info["steer"])
        self._done = bool(terminated or truncated)
        self._obs = self._modify_obs(obs)
        info["success"] = success
        info["overshoot"] = overshoot
        info["stop_success"] = success
        info["done"] = self._done
        return self._obs, float(reward), terminated, truncated, info


def eval_policy(policy, brake_gain, prior, brake_bias=0.0,
                stop_target=60.0, assumed_decel=2.5, brake_cap=1.0,
                episodes=EVAL_EPISODES, seed0=EVAL_SEED0):
    rewards, progresses, final_speeds = [], [], []
    brake_means, speed_means = [], []
    max_decels, mean_dbrakes, max_dbrakes = [], [], []
    success = overshoot = timeout = offroad = 0
    for ep in range(episodes):
        env = BrakeTaskWrapper(
            IVFCBellEnv(seed=seed0 + ep), brake_gain=brake_gain,
            prior=prior, brake_bias=brake_bias, stop_target=stop_target,
            assumed_decel=assumed_decel, brake_cap=brake_cap)
        obs, _ = env.reset(seed=seed0 + ep)
        prev_speed = float(obs[0])
        ret, done = 0.0, False
        brakes, speeds, decels = [], [], []
        info = {}
        while not done:
            action, _ = policy.predict(obs, deterministic=True)
            obs, reward, terminated, truncated, info = env.step(action)
            ret += reward
            brakes.append(float(info["brake"]))
            speeds.append(float(info["speed"]))
            decels.append(max(0.0, (prev_speed - float(info["speed"])) / DT))
            prev_speed = float(info["speed"])
            done = bool(terminated or truncated)
        rewards.append(ret)
        progresses.append(float(info["progress"]))
        final_speeds.append(float(info["speed"]))
        brake_means.append(float(np.mean(brakes)))
        speed_means.append(float(np.mean(speeds)))
        max_decels.append(float(np.max(decels)) if decels else 0.0)
        db = np.abs(np.diff(brakes)) if len(brakes) > 1 else np.array([0.0])
        mean_dbrakes.append(float(np.mean(db)))
        max_dbrakes.append(float(np.max(db)))
        success += int(info.get("success", False))
        overshoot += int(info.get("overshoot", False))
        offroad += int(info.get("off_road", False))
        timeout += int(bool(info.get("done", False))
                       and not info.get("success", False)
                       and not info.get("overshoot", False)
                       and not info.get("off_road", False))
    return {
        "reward": float(np.mean(rewards)),
        "progress": float(np.mean(progresses)),
        "success": success,
        "overshoot": overshoot,
        "timeout": timeout,
        "offroad": offroad,
        "final_speed": float(np.mean(final_speeds)),
        "brake_mean": float(np.mean(brake_means)),
        "speed_mean": float(np.mean(speed_means)),
        "max_decel": float(np.mean(max_decels)),
        "mean_dbrake": float(np.mean(mean_dbrakes)),
        "max_dbrake": float(np.mean(max_dbrakes)),
    }


class ZeroResidual:
    def predict(self, obs, deterministic=True):
        return np.zeros(3, dtype=np.float32), None


RULE_VARIANTS = [
    ("fixed", 0.50, 60.0, 2.5, 1.00),
    ("physics", 0.00, 60.0, 2.5, 0.30),
    ("physics", 0.00, 60.0, 2.5, 0.35),
    ("physics", 0.00, 60.0, 2.5, 0.40),
    ("physics", 0.00, 60.0, 2.5, 0.50),
    ("physics", 0.00, 62.0, 2.5, 0.40),
]


def run_rule():
    t0 = time.time()
    zero = ZeroResidual()
    for prior, bias, target, assumed, cap in RULE_VARIANTS:
        if prior == "fixed":
            tag = f"fixed_b{bias:.2f}"
        else:
            tag = f"physics_t{target:.0f}_a{assumed:.1f}_c{cap:.2f}"
        for gain in BRAKE_GRID:
            r = eval_policy(zero, gain, prior, brake_bias=bias,
                            stop_target=target, assumed_decel=assumed,
                            brake_cap=cap)
            print(f"BRAKE_CAP_RULE {tag} gain={gain:.2f} "
                  f"success={r['success']} overshoot={r['overshoot']} "
                  f"timeout={r['timeout']} offroad={r['offroad']} "
                  f"reward={r['reward']:.1f} progress={r['progress']:.1f} "
                  f"final_speed={r['final_speed']:.2f} "
                  f"brake_mean={r['brake_mean']:.4f} "
                  f"max_decel={r['max_decel']:.2f} "
                  f"mean_dbrake={r['mean_dbrake']:.4f} "
                  f"max_dbrake={r['max_dbrake']:.3f}", flush=True)
    print(f"BRAKE_CAP_RULE_DONE wall_s={time.time()-t0:.1f}", flush=True)


def train_ppo(seed, prior, brake_bias, stop_target, assumed_decel,
              brake_cap=1.0):
    np.random.seed(seed)
    vec = DummyVecEnv([lambda: BrakeTaskWrapper(
        IVFCBellEnv(seed=seed), prior=prior, brake_bias=brake_bias,
        stop_target=stop_target, assumed_decel=assumed_decel,
        brake_cap=brake_cap)])
    model = PPO(
        "MlpPolicy", vec, verbose=0, seed=seed, device="cpu",
        n_steps=512, batch_size=256, n_epochs=10, gamma=0.98,
        gae_lambda=0.95, clip_range=0.2, ent_coef=0.01, learning_rate=3e-4,
    )
    model.learn(total_timesteps=TRAIN_STEPS, progress_bar=False)
    return model


def run_ppo():
    prior = os.environ.get("PRIOR", "physics")
    bias = float(os.environ.get("BIAS", "0.5"))
    target = float(os.environ.get("TARGET", "60"))
    assumed = float(os.environ.get("ASSUMED", "2.5"))
    cap = float(os.environ.get("CAP", "0.40"))
    t0 = time.time()
    seeds = [int(s) for s in os.environ.get("SEEDS", "0,1,2,3,4").split(",")]
    for seed in seeds:
        model = train_ppo(seed, prior, bias, target, assumed, cap)
        print(f"BRAKE_CAP_PPO_TRAIN prior={prior} bias={bias:.2f} "
              f"target={target:.0f} assumed={assumed:.1f} cap={cap:.2f} "
              f"seed={seed} steps={TRAIN_STEPS} alpha={ALPHA} "
              f"wall_s={time.time()-t0:.1f}", flush=True)
        for gain in BRAKE_GRID:
            r = eval_policy(model, gain, prior, brake_bias=bias,
                            stop_target=target, assumed_decel=assumed,
                            brake_cap=cap)
            print(f"BRAKE_CAP_PPO prior={prior} bias={bias:.2f} "
                  f"target={target:.0f} assumed={assumed:.1f} cap={cap:.2f} "
                  f"seed={seed} gain={gain:.2f} success={r['success']} "
                  f"overshoot={r['overshoot']} timeout={r['timeout']} "
                  f"offroad={r['offroad']} reward={r['reward']:.1f} "
                  f"progress={r['progress']:.1f} "
                  f"final_speed={r['final_speed']:.2f} "
                  f"brake_mean={r['brake_mean']:.4f} "
                  f"max_decel={r['max_decel']:.2f} "
                  f"mean_dbrake={r['mean_dbrake']:.4f} "
                  f"max_dbrake={r['max_dbrake']:.3f}", flush=True)
        print(f"BRAKE_CAP_PPO_SEED_DONE prior={prior} cap={cap:.2f} "
              f"seed={seed} wall_s={time.time()-t0:.1f}", flush=True)
    print(f"BRAKE_CAP_PPO_ALL_DONE prior={prior} bias={bias:.2f} "
          f"target={target:.0f} assumed={assumed:.1f} cap={cap:.2f} "
          f"wall_s={time.time()-t0:.1f}", flush=True)


def main():
    mode = os.environ.get("MODE", "rule").lower()
    if mode == "rule":
        run_rule()
    elif mode == "ppo":
        run_ppo()
    else:
        raise SystemExit(f"unknown MODE={mode}")


if __name__ == "__main__":
    main()
