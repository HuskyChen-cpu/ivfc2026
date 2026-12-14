"""CPU smoke: online brake-gain estimation + adaptive distance prior.

Round 150 found a fixed brake cap (.40) works in mock but is sensitive to
the true brake gain: cap .30 underbrakes at low gain, cap .50 is harsher at
high gain.  This probe estimates the effective brake gain online from
observed decel and executed brake, then uses the estimate in the distance
prior.  An oracle-gain rule is included as an upper bound.

Rule variants: fixed .5; oracle gain; adaptive initial gain 2.5/4.0/6.0,
cap .40/.50.  No PPO in this probe.  Synthetic mock only; CPU-only. Not CARLA.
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
                 initial_gain=4.0, gain_alpha=0.2, cut_throttle=False,
                 stop_delay_steps=0, delay_max=0, early_margin=0.0,
                 target_speed=6.0, comfort_lambda=0.0, comfort_threshold=3.0,
                 stop_start=STOP_START, stop_limit=STOP_LIMIT,
                 stop_speed=STOP_SPEED):
        super().__init__(env)
        self.brake_gain = float(brake_gain)
        self.prior = prior
        self.brake_bias = float(brake_bias)
        self.stop_target = float(stop_target)
        self.assumed_decel = max(float(assumed_decel), 0.1)
        self.brake_cap = float(np.clip(brake_cap, 0.0, 1.0))
        self.initial_gain = float(np.clip(initial_gain, 1.0, 9.0))
        self.gain_alpha = float(np.clip(gain_alpha, 0.0, 1.0))
        self.g_hat = self.initial_gain
        self.cut_throttle = bool(cut_throttle)
        self.stop_delay_steps = max(int(stop_delay_steps), 0)
        self.delay_max = max(int(delay_max), 0)
        self.early_margin = max(float(early_margin), 0.0)
        self.target_speed = float(target_speed)
        self.comfort_lambda = max(float(comfort_lambda), 0.0)
        self.comfort_threshold = float(comfort_threshold)
        self.stop_trigger = max(float(stop_start) - self.early_margin, 0.0)
        self._stop_steps = 0
        self._prev_brake = 0.0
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
        self.env.cfg.target_speed = self.target_speed

    def _modify_obs(self, obs):
        obs = np.asarray(obs, dtype=np.float32).copy()
        if (self._prev_progress >= self.stop_trigger
                and self._stop_steps >= self.stop_delay_steps):
            obs[3] = 0.0
        return obs

    def reset(self, **kwargs):
        self._set_cfg()
        obs, info = self.env.reset(**kwargs)
        self._prev_progress = 0.0
        self._prev_steer = 0.0
        self._prev_brake = 0.0
        self._stop_steps = 0
        if self.delay_max > 0:
            self.stop_delay_steps = int(np.random.randint(0, self.delay_max + 1))
        self.g_hat = self.initial_gain
        self._done = False
        self._obs = self._modify_obs(obs)
        return self._obs, info

    def _physics_brake(self):
        # Distance to the desired stop point.  On a real vehicle this is the
        # stop-line / lead-vehicle distance, not progress.
        d = max(self.stop_target - self._prev_progress, 0.5)
        v = max(float(self._obs[0]), 0.0)
        a_des = v * v / (2.0 * d)
        if self.prior in ("oracle_raw", "adaptive_raw"):
            # Simple distance law: no explicit drag compensation.  The gain
            # estimator for adaptive_raw learns the effective decel/brake.
            if self.prior == "oracle_raw":
                gain = max(self.brake_gain, 0.5)
            else:
                gain = max(self.g_hat, 0.5)
            cmd = float(np.clip(a_des / gain, 0.0, 1.0))
            return min(cmd, self.brake_cap)
        a_drag = 0.15 * v
        a_brake = max(a_des - a_drag, 0.0)
        if self.prior == "oracle":
            gain = max(self.brake_gain, 0.5)
        elif self.prior == "adaptive":
            gain = max(self.g_hat, 0.5)
        else:
            gain = max(self.assumed_decel, 0.5)
        cmd = float(np.clip(a_brake / gain, 0.0, 1.0))
        return min(cmd, self.brake_cap)

    def step(self, residual):
        active_stop = (self._prev_progress >= self.stop_trigger
                       and self._stop_steps >= self.stop_delay_steps)
        base = base_action(self._obs)
        if self.cut_throttle and active_stop:
            base[0] = 0.0
        action = base + ALPHA * np.asarray(residual, dtype=np.float32)
        action[0] = np.clip(action[0], 0.0, 1.0)
        action[1] = np.clip(action[1], 0.0, 1.0)
        action[2] = np.clip(action[2], -1.0, 1.0)
        if active_stop:
            if self.prior == "fixed" and self.brake_bias > 0.0:
                action[1] = np.clip(action[1] + self.brake_bias, 0.0, 1.0)
            elif self.prior in ("physics", "oracle", "adaptive",
                                "oracle_raw", "adaptive_raw"):
                # At least the computed brake; a learned residual may add more.
                action[1] = max(action[1], self._physics_brake())
        prev_speed = float(self._obs[0])
        prev_brake = float(self._prev_brake)
        obs, reward, terminated, truncated, info = self.env.step(action)
        progress = float(info["progress"])
        speed = float(info["speed"])
        if (self.prior in ("adaptive", "adaptive_raw")
                and prev_brake > 0.05 and prev_speed > 0.5):
            a_obs = max((prev_speed - speed) / DT, 0.0)
            if self.prior == "adaptive_raw":
                a_brake_obs = a_obs
            else:
                a_brake_obs = max(a_obs - 0.15 * prev_speed, 0.0)
            g_sample = float(np.clip(a_brake_obs / max(prev_brake, 0.05),
                                     1.0, 9.0))
            self.g_hat = float(np.clip(
                (1.0 - self.gain_alpha) * self.g_hat
                + self.gain_alpha * g_sample, 1.0, 9.0))
        self._prev_brake = float(info["brake"])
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
        if self.comfort_lambda > 0.0:
            decel = max(0.0, (prev_speed - speed) / DT)
            excess = max(0.0, decel - self.comfort_threshold)
            reward -= self.comfort_lambda * excess * excess
        if self._prev_progress >= self.stop_trigger:
            self._stop_steps += 1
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
                initial_gain=4.0, cut_throttle=False, stop_delay_steps=0,
                early_margin=0.0, target_speed=6.0,
                comfort_lambda=0.0, comfort_threshold=3.0,
                episodes=EVAL_EPISODES, seed0=EVAL_SEED0):
    rewards, progresses, final_speeds = [], [], []
    brake_means, speed_means = [], []
    max_decels, mean_dbrakes, max_dbrakes, g_hats = [], [], [], []
    success = overshoot = timeout = offroad = 0
    for ep in range(episodes):
        env = BrakeTaskWrapper(
            IVFCBellEnv(seed=seed0 + ep), brake_gain=brake_gain,
            prior=prior, brake_bias=brake_bias, stop_target=stop_target,
            assumed_decel=assumed_decel, brake_cap=brake_cap,
            initial_gain=initial_gain, cut_throttle=cut_throttle,
            stop_delay_steps=stop_delay_steps,
            early_margin=early_margin, target_speed=target_speed,
            comfort_lambda=comfort_lambda,
            comfort_threshold=comfort_threshold)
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
        g_hats.append(float(env.g_hat))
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
        "g_hat": float(np.mean(g_hats)),
    }


class ZeroResidual:
    def predict(self, obs, deterministic=True):
        return np.zeros(3, dtype=np.float32), None


RULE_VARIANTS = [
    ("fixed", 0.50, 60.0, 2.5, 1.00, 4.0),
    ("oracle", 0.00, 60.0, 2.5, 0.50, 4.0),
    ("adaptive", 0.00, 60.0, 2.5, 0.50, 4.0),
    ("adaptive", 0.00, 60.0, 2.5, 0.50, 2.5),
    ("adaptive", 0.00, 60.0, 2.5, 0.50, 6.0),
    ("adaptive", 0.00, 60.0, 2.5, 0.40, 4.0),
    ("oracle_raw", 0.00, 60.0, 2.5, 0.50, 4.0),
    ("adaptive_raw", 0.00, 60.0, 2.5, 0.50, 4.0),
    ("adaptive_raw", 0.00, 60.0, 2.5, 0.40, 4.0),
]


def run_rule():
    t0 = time.time()
    zero = ZeroResidual()
    for prior, bias, target, assumed, cap, init_gain in RULE_VARIANTS:
        if prior == "fixed":
            tag = f"fixed_b{bias:.2f}"
        else:
            tag = f"{prior}_t{target:.0f}_c{cap:.2f}_g{init_gain:.1f}"
        for gain in BRAKE_GRID:
            r = eval_policy(zero, gain, prior, brake_bias=bias,
                            stop_target=target, assumed_decel=assumed,
                            brake_cap=cap, initial_gain=init_gain)
            print(f"BRAKE_ADAPT_RULE {tag} gain={gain:.2f} "
                  f"success={r['success']} overshoot={r['overshoot']} "
                  f"timeout={r['timeout']} offroad={r['offroad']} "
                  f"reward={r['reward']:.1f} progress={r['progress']:.1f} "
                  f"final_speed={r['final_speed']:.2f} "
                  f"brake_mean={r['brake_mean']:.4f} "
                  f"max_decel={r['max_decel']:.2f} "
                  f"mean_dbrake={r['mean_dbrake']:.4f} "
                  f"max_dbrake={r['max_dbrake']:.3f} "
                  f"g_hat={r['g_hat']:.2f}", flush=True)
    print(f"BRAKE_ADAPT_RULE_DONE wall_s={time.time()-t0:.1f}", flush=True)


def train_ppo(seed, prior, brake_bias, stop_target, assumed_decel,
              brake_cap=1.0, initial_gain=4.0, cut_throttle=False,
              delay_max=0, early_margin=0.0, target_speed=6.0,
              comfort_lambda=0.0, comfort_threshold=3.0):
    np.random.seed(seed)
    vec = DummyVecEnv([lambda: BrakeTaskWrapper(
        IVFCBellEnv(seed=seed), prior=prior, brake_bias=brake_bias,
        stop_target=stop_target, assumed_decel=assumed_decel,
        brake_cap=brake_cap, initial_gain=initial_gain,
        cut_throttle=cut_throttle, delay_max=delay_max,
        early_margin=early_margin, target_speed=target_speed,
        comfort_lambda=comfort_lambda,
        comfort_threshold=comfort_threshold)])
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
    cap = float(os.environ.get("CAP", "0.50"))
    init_gain = float(os.environ.get("INIT_GAIN", "4.0"))
    cut = os.environ.get("CUT", "1") not in ("0", "false", "False")
    delay_max = int(os.environ.get("DELAY_MAX", "0"))
    early_margin = float(os.environ.get("EARLY_MARGIN", "0"))
    target_speed = float(os.environ.get("TARGET_SPEED", "6"))
    comfort_lambda = float(os.environ.get("COMFORT_LAMBDA", "0"))
    comfort_threshold = float(os.environ.get("COMFORT_THRESHOLD", "3.0"))
    eval_delays = [int(x) for x in os.environ.get("EVAL_DELAYS", "0").split(",")]
    t0 = time.time()
    seeds = [int(s) for s in os.environ.get("SEEDS", "0,1,2,3,4").split(",")]
    for seed in seeds:
        model = train_ppo(seed, prior, bias, target, assumed, cap,
                          initial_gain=init_gain, cut_throttle=cut,
                          delay_max=delay_max, early_margin=early_margin,
                          target_speed=target_speed,
                          comfort_lambda=comfort_lambda,
                          comfort_threshold=comfort_threshold)
        print(f"BRAKE_ADAPT_PPO_TRAIN prior={prior} bias={bias:.2f} "
              f"target={target:.0f} assumed={assumed:.1f} cap={cap:.2f} "
              f"init_gain={init_gain:.1f} cut={int(cut)} "
              f"delay_max={delay_max} early={early_margin:.1f} "
              f"speed={target_speed:.1f} comfort={comfort_lambda:.2f} "
              f"seed={seed} steps={TRAIN_STEPS} alpha={ALPHA} "
              f"wall_s={time.time()-t0:.1f}", flush=True)
        for delay in eval_delays:
            for gain in BRAKE_GRID:
                r = eval_policy(model, gain, prior, brake_bias=bias,
                                stop_target=target, assumed_decel=assumed,
                                brake_cap=cap, initial_gain=init_gain,
                                cut_throttle=cut, stop_delay_steps=delay,
                                early_margin=early_margin,
                                target_speed=target_speed,
                                comfort_lambda=comfort_lambda,
                                comfort_threshold=comfort_threshold)
                print(f"BRAKE_ADAPT_PPO prior={prior} bias={bias:.2f} "
                      f"target={target:.0f} assumed={assumed:.1f} cap={cap:.2f} "
                      f"init_gain={init_gain:.1f} cut={int(cut)} "
                      f"delay_max={delay_max} early={early_margin:.1f} "
                      f"speed={target_speed:.1f} comfort={comfort_lambda:.2f} "
                      f"eval_delay={delay} "
                      f"seed={seed} gain={gain:.2f} success={r['success']} "
                      f"overshoot={r['overshoot']} timeout={r['timeout']} "
                      f"offroad={r['offroad']} reward={r['reward']:.1f} "
                      f"progress={r['progress']:.1f} "
                      f"final_speed={r['final_speed']:.2f} "
                      f"brake_mean={r['brake_mean']:.4f} "
                      f"max_decel={r['max_decel']:.2f} "
                      f"mean_dbrake={r['mean_dbrake']:.4f} "
                      f"max_dbrake={r['max_dbrake']:.3f} "
                      f"g_hat={r['g_hat']:.2f}", flush=True)
        print(f"BRAKE_ADAPT_PPO_SEED_DONE prior={prior} cap={cap:.2f} "
              f"cut={int(cut)} delay_max={delay_max} "
              f"early={early_margin:.1f} speed={target_speed:.1f} "
              f"comfort={comfort_lambda:.2f} seed={seed} "
              f"wall_s={time.time()-t0:.1f}", flush=True)
    print(f"BRAKE_ADAPT_PPO_ALL_DONE prior={prior} bias={bias:.2f} "
          f"target={target:.0f} assumed={assumed:.1f} cap={cap:.2f} "
          f"init_gain={init_gain:.1f} cut={int(cut)} "
          f"delay_max={delay_max} early={early_margin:.1f} "
          f"speed={target_speed:.1f} comfort={comfort_lambda:.2f} "
          f"eval_delays={eval_delays} "
          f"wall_s={time.time()-t0:.1f}", flush=True)


CUT_VARIANTS = [
    ("oracle", 60.0, 0.50, 4.0),
    ("oracle_raw", 60.0, 0.50, 4.0),
    ("adaptive_raw", 60.0, 0.50, 4.0),
]


def run_cut():
    t0 = time.time()
    zero = ZeroResidual()
    for prior, target, cap, init_gain in CUT_VARIANTS:
        tag = f"{prior}_cut_t{target:.0f}_c{cap:.2f}_g{init_gain:.1f}"
        for gain in BRAKE_GRID:
            r = eval_policy(zero, gain, prior, stop_target=target,
                            brake_cap=cap, initial_gain=init_gain,
                            cut_throttle=True)
            print(f"BRAKE_ADAPT_CUT {tag} gain={gain:.2f} "
                  f"success={r['success']} overshoot={r['overshoot']} "
                  f"timeout={r['timeout']} offroad={r['offroad']} "
                  f"reward={r['reward']:.1f} progress={r['progress']:.1f} "
                  f"final_speed={r['final_speed']:.2f} "
                  f"brake_mean={r['brake_mean']:.4f} "
                  f"max_decel={r['max_decel']:.2f} "
                  f"mean_dbrake={r['mean_dbrake']:.4f} "
                  f"max_dbrake={r['max_dbrake']:.3f} "
                  f"g_hat={r['g_hat']:.2f}", flush=True)
    print(f"BRAKE_ADAPT_CUT_DONE wall_s={time.time()-t0:.1f}", flush=True)


DELAY_GRID = [0, 2, 5, 10, 15, 20]
DELAY_VARIANTS = [
    ("fixed", 0.50, 60.0, 1.00, 4.0),
    ("adaptive", 0.00, 60.0, 0.50, 4.0),
]


def run_delay():
    t0 = time.time()
    zero = ZeroResidual()
    for prior, bias, target, cap, init_gain in DELAY_VARIANTS:
        tag = f"{prior}_c{cap:.2f}" if prior != "fixed" else "fixed_b0.50"
        for delay in DELAY_GRID:
            for gain in BRAKE_GRID:
                r = eval_policy(zero, gain, prior, brake_bias=bias,
                                stop_target=target, brake_cap=cap,
                                initial_gain=init_gain, cut_throttle=True,
                                stop_delay_steps=delay)
                print(f"BRAKE_ADAPT_DELAY {tag} delay={delay} gain={gain:.2f} "
                      f"success={r['success']} overshoot={r['overshoot']} "
                      f"timeout={r['timeout']} offroad={r['offroad']} "
                      f"reward={r['reward']:.1f} progress={r['progress']:.1f} "
                      f"final_speed={r['final_speed']:.2f} "
                      f"brake_mean={r['brake_mean']:.4f} "
                      f"max_decel={r['max_decel']:.2f} "
                      f"mean_dbrake={r['mean_dbrake']:.4f} "
                      f"max_dbrake={r['max_dbrake']:.3f}", flush=True)
    print(f"BRAKE_ADAPT_DELAY_DONE wall_s={time.time()-t0:.1f}", flush=True)


EARLY_MARGINS = [0.0, 3.0, 6.0]
EARLY_DELAYS = [0, 10]
EARLY_VARIANTS = [
    ("fixed", 0.50, 1.00, 4.0),
    ("adaptive", 0.00, 0.50, 4.0),
]


def run_early():
    t0 = time.time()
    zero = ZeroResidual()
    for prior, bias, cap, init_gain in EARLY_VARIANTS:
        tag = "fixed_b0.50" if prior == "fixed" else f"adaptive_c{cap:.2f}"
        for early in EARLY_MARGINS:
            for delay in EARLY_DELAYS:
                for gain in BRAKE_GRID:
                    r = eval_policy(zero, gain, prior, brake_bias=bias,
                                    stop_target=60.0, brake_cap=cap,
                                    initial_gain=init_gain, cut_throttle=True,
                                    stop_delay_steps=delay,
                                    early_margin=early)
                    print(f"BRAKE_ADAPT_EARLY {tag} early={early:.1f} "
                          f"delay={delay} gain={gain:.2f} "
                          f"success={r['success']} overshoot={r['overshoot']} "
                          f"timeout={r['timeout']} offroad={r['offroad']} "
                          f"reward={r['reward']:.1f} progress={r['progress']:.1f} "
                          f"final_speed={r['final_speed']:.2f} "
                          f"brake_mean={r['brake_mean']:.4f} "
                          f"max_decel={r['max_decel']:.2f} "
                          f"mean_dbrake={r['mean_dbrake']:.4f} "
                          f"max_dbrake={r['max_dbrake']:.3f}", flush=True)
    print(f"BRAKE_ADAPT_EARLY_DONE wall_s={time.time()-t0:.1f}", flush=True)


SPEED_GRID = [4.0, 6.0, 8.0]
SPEED_DELAYS = [0, 5, 10]
SPEED_EARLY_MODES = ["none", "fixed6", "dynamic"]


def run_speed():
    t0 = time.time()
    zero = ZeroResidual()
    for speed in SPEED_GRID:
        for delay in SPEED_DELAYS:
            for mode in SPEED_EARLY_MODES:
                if mode == "none":
                    early = 0.0
                elif mode == "fixed6":
                    early = 6.0
                else:
                    early = speed * (delay * 0.1)
                for gain in BRAKE_GRID:
                    r = eval_policy(zero, gain, "adaptive", stop_target=60.0,
                                    brake_cap=0.50, initial_gain=4.0,
                                    cut_throttle=True, stop_delay_steps=delay,
                                    early_margin=early, target_speed=speed)
                    print(f"BRAKE_ADAPT_SPEED speed={speed:.1f} delay={delay} "
                          f"mode={mode} early={early:.1f} gain={gain:.2f} "
                          f"success={r['success']} overshoot={r['overshoot']} "
                          f"timeout={r['timeout']} offroad={r['offroad']} "
                          f"reward={r['reward']:.1f} progress={r['progress']:.1f} "
                          f"final_speed={r['final_speed']:.2f} "
                          f"brake_mean={r['brake_mean']:.4f} "
                          f"max_decel={r['max_decel']:.2f} "
                          f"mean_dbrake={r['mean_dbrake']:.4f} "
                          f"max_dbrake={r['max_dbrake']:.3f}", flush=True)
    print(f"BRAKE_ADAPT_SPEED_DONE wall_s={time.time()-t0:.1f}", flush=True)


SPEED_CAPS = [0.50, 0.60, 0.70]


def run_speed_cap():
    t0 = time.time()
    zero = ZeroResidual()
    for cap in SPEED_CAPS:
        for early in [0.0, 8.0]:
            for delay in [0, 10]:
                for gain in BRAKE_GRID:
                    r = eval_policy(zero, gain, "adaptive", stop_target=60.0,
                                    brake_cap=cap, initial_gain=4.0,
                                    cut_throttle=True, stop_delay_steps=delay,
                                    early_margin=early, target_speed=8.0)
                    print(f"BRAKE_ADAPT_SPEEDCAP cap={cap:.2f} early={early:.1f} "
                          f"delay={delay} gain={gain:.2f} "
                          f"success={r['success']} overshoot={r['overshoot']} "
                          f"timeout={r['timeout']} offroad={r['offroad']} "
                          f"reward={r['reward']:.1f} progress={r['progress']:.1f} "
                          f"final_speed={r['final_speed']:.2f} "
                          f"brake_mean={r['brake_mean']:.4f} "
                          f"max_decel={r['max_decel']:.2f} "
                          f"mean_dbrake={r['mean_dbrake']:.4f}", flush=True)
    print(f"BRAKE_ADAPT_SPEEDCAP_DONE wall_s={time.time()-t0:.1f}", flush=True)


def run_speed_adapt():
    t0 = time.time()
    zero = ZeroResidual()
    for speed in SPEED_GRID:
        cap = 0.70 if speed >= 7.5 else 0.50
        for delay in SPEED_DELAYS:
            early = max(6.0, speed * (delay * 0.1))
            for gain in BRAKE_GRID:
                r = eval_policy(zero, gain, "adaptive", stop_target=60.0,
                                brake_cap=cap, initial_gain=4.0,
                                cut_throttle=True, stop_delay_steps=delay,
                                early_margin=early, target_speed=speed)
                print(f"BRAKE_ADAPT_SPEEDADAPT speed={speed:.1f} cap={cap:.2f} "
                      f"early={early:.1f} delay={delay} gain={gain:.2f} "
                      f"success={r['success']} overshoot={r['overshoot']} "
                      f"timeout={r['timeout']} offroad={r['offroad']} "
                      f"reward={r['reward']:.1f} progress={r['progress']:.1f} "
                      f"final_speed={r['final_speed']:.2f} "
                      f"brake_mean={r['brake_mean']:.4f} "
                      f"max_decel={r['max_decel']:.2f} "
                      f"mean_dbrake={r['mean_dbrake']:.4f}", flush=True)
    print(f"BRAKE_ADAPT_SPEEDADAPT_DONE wall_s={time.time()-t0:.1f}", flush=True)


PARETO_CAPS = [0.50, 0.55, 0.60, 0.65, 0.70]
PARETO_EARLYS = [8.0, 10.0, 12.0]
PARETO_DELAYS = [0, 10]


def run_speed8_pareto():
    t0 = time.time()
    zero = ZeroResidual()
    for cap in PARETO_CAPS:
        for early in PARETO_EARLYS:
            for delay in PARETO_DELAYS:
                for gain in BRAKE_GRID:
                    r = eval_policy(zero, gain, "adaptive", stop_target=60.0,
                                    brake_cap=cap, initial_gain=4.0,
                                    cut_throttle=True, stop_delay_steps=delay,
                                    early_margin=early, target_speed=8.0)
                    print(f"BRAKE_ADAPT_SPEED8PARETO cap={cap:.2f} "
                          f"early={early:.1f} delay={delay} gain={gain:.2f} "
                          f"success={r['success']} overshoot={r['overshoot']} "
                          f"timeout={r['timeout']} offroad={r['offroad']} "
                          f"reward={r['reward']:.1f} progress={r['progress']:.1f} "
                          f"final_speed={r['final_speed']:.2f} "
                          f"brake_mean={r['brake_mean']:.4f} "
                          f"max_decel={r['max_decel']:.2f} "
                          f"mean_dbrake={r['mean_dbrake']:.4f}", flush=True)
    print(f"BRAKE_ADAPT_SPEED8PARETO_DONE wall_s={time.time()-t0:.1f}", flush=True)


def run_speed_adapt2():
    t0 = time.time()
    zero = ZeroResidual()
    for speed in SPEED_GRID:
        cap = 0.60 if speed >= 7.5 else 0.50
        early = 12.0 if speed >= 7.5 else 6.0
        for delay in SPEED_DELAYS:
            for gain in BRAKE_GRID:
                r = eval_policy(zero, gain, "adaptive", stop_target=60.0,
                                brake_cap=cap, initial_gain=4.0,
                                cut_throttle=True, stop_delay_steps=delay,
                                early_margin=early, target_speed=speed)
                print(f"BRAKE_ADAPT_SPEEDADAPT2 speed={speed:.1f} cap={cap:.2f} "
                      f"early={early:.1f} delay={delay} gain={gain:.2f} "
                      f"success={r['success']} overshoot={r['overshoot']} "
                      f"timeout={r['timeout']} offroad={r['offroad']} "
                      f"reward={r['reward']:.1f} progress={r['progress']:.1f} "
                      f"final_speed={r['final_speed']:.2f} "
                      f"brake_mean={r['brake_mean']:.4f} "
                      f"max_decel={r['max_decel']:.2f} "
                      f"mean_dbrake={r['mean_dbrake']:.4f}", flush=True)
    print(f"BRAKE_ADAPT_SPEEDADAPT2_DONE wall_s={time.time()-t0:.1f}", flush=True)


ENV_SPEEDS = [10.0, 12.0]
ENV_CAPS = [0.70, 0.80, 0.90, 1.00]
ENV_EARLY_MULTS = [1.0, 1.5]
ENV_DELAYS = [0, 10]
DELAY_EXT_EARLYS = [12.0, 18.0]
DELAY_EXT_DELAYS = [0, 10, 15, 20]


def run_envelope():
    t0 = time.time()
    zero = ZeroResidual()
    for speed in ENV_SPEEDS:
        for cap in ENV_CAPS:
            for mult in ENV_EARLY_MULTS:
                early = speed * mult
                for delay in ENV_DELAYS:
                    for gain in BRAKE_GRID:
                        r = eval_policy(zero, gain, "adaptive",
                                        stop_target=60.0, brake_cap=cap,
                                        initial_gain=4.0, cut_throttle=True,
                                        stop_delay_steps=delay,
                                        early_margin=early, target_speed=speed)
                        print(f"BRAKE_ADAPT_ENVELOPE speed={speed:.1f} "
                              f"cap={cap:.2f} mult={mult:.1f} early={early:.1f} "
                              f"delay={delay} gain={gain:.2f} "
                              f"success={r['success']} overshoot={r['overshoot']} "
                              f"timeout={r['timeout']} offroad={r['offroad']} "
                              f"reward={r['reward']:.1f} progress={r['progress']:.1f} "
                              f"final_speed={r['final_speed']:.2f} "
                              f"brake_mean={r['brake_mean']:.4f} "
                              f"max_decel={r['max_decel']:.2f} "
                              f"mean_dbrake={r['mean_dbrake']:.4f}", flush=True)
    for early in DELAY_EXT_EARLYS:
        for delay in DELAY_EXT_DELAYS:
            for gain in BRAKE_GRID:
                r = eval_policy(zero, gain, "adaptive", stop_target=60.0,
                                brake_cap=0.60, initial_gain=4.0,
                                cut_throttle=True, stop_delay_steps=delay,
                                early_margin=early, target_speed=8.0)
                print(f"BRAKE_ADAPT_DELAY_EXT early={early:.1f} delay={delay} "
                      f"gain={gain:.2f} success={r['success']} "
                      f"overshoot={r['overshoot']} timeout={r['timeout']} "
                      f"offroad={r['offroad']} reward={r['reward']:.1f} "
                      f"progress={r['progress']:.1f} "
                      f"final_speed={r['final_speed']:.2f} "
                      f"brake_mean={r['brake_mean']:.4f} "
                      f"max_decel={r['max_decel']:.2f} "
                      f"mean_dbrake={r['mean_dbrake']:.4f}", flush=True)
    print(f"BRAKE_ADAPT_ENVELOPE_DONE wall_s={time.time()-t0:.1f}", flush=True)


def main():
    mode = os.environ.get("MODE", "rule").lower()
    if mode == "rule":
        run_rule()
    elif mode == "ppo":
        run_ppo()
    elif mode == "cut":
        run_cut()
    elif mode == "delay":
        run_delay()
    elif mode == "early":
        run_early()
    elif mode == "speed":
        run_speed()
    elif mode == "speed_cap":
        run_speed_cap()
    elif mode == "speed_adapt":
        run_speed_adapt()
    elif mode == "speed8_pareto":
        run_speed8_pareto()
    elif mode == "speed_adapt2":
        run_speed_adapt2()
    elif mode == "envelope":
        run_envelope()
    else:
        raise SystemExit(f"unknown MODE={mode}")


if __name__ == "__main__":
    main()
