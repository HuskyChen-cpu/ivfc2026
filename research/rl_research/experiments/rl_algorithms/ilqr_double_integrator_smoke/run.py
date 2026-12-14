"""CPU smoke: iLQR trajectory optimization on a 2D double integrator with obstacle.

State x=[px,py,vx,vy], control u=[ax,ay] in [-1,1], dt=0.1:
  px' = px + dt*vx, py' = py + dt*vy, vx' = vx + dt*ax, vy' = vy + dt*ay
Start (0,0,0,0), goal (4,0,0,0), horizon N=60. Cost:
  running = ||pos-goal_pos||^2 + 0.1||vel||^2 + 0.05||u||^2
            + 20 * max(0, R - ||pos - obstacle||)^2   (obstacle (2,0.55), R=0.8)
  terminal = 20 * ||x - goal||^2
iLQR with Gauss-Newton obstacle Hessian, backward Riccati gains, forward line search,
control clipping to [-1,1]. Not a constrained QP / control-limited DDP exact solver;
not a benchmark; CPU only.
"""
from __future__ import annotations

import time

import numpy as np


DT = 0.1
N = 60
LIMIT = 1.0
START = np.array([0.0, 0.0, 0.0, 0.0])
GOAL = np.array([4.0, 0.0, 0.0, 0.0])
OBS = np.array([2.0, 0.55])
R_OBS = 0.8
W_POS = 1.0
W_VEL = 0.1
W_CTRL = 0.05
W_OBS = 20.0
W_TERM = 20.0
REG = 1e-2
ITERS = 45
INIT_SEEDS = (None, 0, 1, 2)  # None = zero initial controls

A = np.array([[1, 0, DT, 0], [0, 1, 0, DT], [0, 0, 1, 0], [0, 0, 0, 1]], dtype=float)
B = np.array([[0.5 * DT * DT, 0], [0, 0.5 * DT * DT], [DT, 0], [0, DT]], dtype=float)


def step(x, u):
    return A @ x + B @ u


def running_cost(x, u):
    pos = x[:2]
    vel = x[2:]
    c = W_POS * np.sum((pos - GOAL[:2]) ** 2) + W_VEL * np.sum(vel ** 2) + W_CTRL * np.sum(u ** 2)
    d = np.linalg.norm(pos - OBS) - R_OBS
    if d < 0.0:
        c += W_OBS * d * d
    return float(c)


def terminal_cost(x):
    return float(W_TERM * np.sum((x - GOAL) ** 2))


def cost_derivatives(x, u):
    pos = x[:2]
    vel = x[2:]
    lx = np.zeros(4)
    lxx = np.zeros((4, 4))
    lx[:2] = 2.0 * W_POS * (pos - GOAL[:2])
    lxx[:2, :2] = 2.0 * W_POS * np.eye(2)
    lx[2:] = 2.0 * W_VEL * vel
    lxx[2:, 2:] = 2.0 * W_VEL * np.eye(2)
    diff = pos - OBS
    dist = np.linalg.norm(diff)
    d = dist - R_OBS
    if d < 0.0:
        unit = diff / max(dist, 1e-8)
        lx[:2] += 2.0 * W_OBS * d * unit
        # Gauss-Newton positive semidefinite approximation.
        lxx[:2, :2] += 2.0 * W_OBS * np.outer(unit, unit)
    lu = 2.0 * W_CTRL * u
    luu = 2.0 * W_CTRL * np.eye(2)
    return lx, lu, lxx, luu


def terminal_derivatives(x):
    return 2.0 * W_TERM * (x - GOAL), 2.0 * W_TERM * np.eye(4)


def rollout(us):
    xs = [START.copy()]
    x = START.copy()
    for u in us:
        x = step(x, u)
        xs.append(x)
    xs = np.array(xs)
    total = sum(running_cost(xs[t], us[t]) for t in range(N)) + terminal_cost(xs[-1])
    return xs, float(total)


def ilqr(us_init):
    us = np.clip(us_init.copy(), -LIMIT, LIMIT)
    xs, J = rollout(us)
    J0 = J
    iterations = 0
    for iterations in range(1, ITERS + 1):
        Vx, Vxx = terminal_derivatives(xs[-1])
        ks = np.zeros((N, 2))
        Ks = np.zeros((N, 2, 4))
        for t in range(N - 1, -1, -1):
            lx, lu, lxx, luu = cost_derivatives(xs[t], us[t])
            Qx = lx + A.T @ Vx
            Qu = lu + B.T @ Vx
            Qxx = lxx + A.T @ Vxx @ A + REG * np.eye(4)
            Quu = luu + B.T @ Vxx @ B + REG * np.eye(2)
            Qux = B.T @ Vxx @ A
            # Symmetrize.
            Quu = 0.5 * (Quu + Quu.T)
            k = -np.linalg.solve(Quu, Qu)
            K = -np.linalg.solve(Quu, Qux)
            ks[t] = k
            Ks[t] = K
            Vx = Qx + K.T @ Qu
            Vxx = Qxx + Qux.T @ K + K.T @ Qux + K.T @ Quu @ K
            Vxx = 0.5 * (Vxx + Vxx.T)

        improved = False
        for alpha in (1.0, 0.5, 0.25, 0.125, 0.0625):
            us_new = []
            x = START.copy()
            J_new = 0.0
            for t in range(N):
                k = ks[t] + Ks[t] @ (x - xs[t])
                u = np.clip(us[t] + alpha * k, -LIMIT, LIMIT)
                us_new.append(u)
                x = step(x, u)
                J_new += running_cost(x, u)
            J_new += terminal_cost(x)
            if np.isfinite(J_new) and J_new < J:
                us = np.array(us_new)
                xs, J = rollout(us)
                improved = True
                break
        if not improved:
            break
    return us, xs, float(J0), float(J), iterations


def make_init(seed):
    if seed is None:
        return np.zeros((N, 2))
    rng = np.random.default_rng(seed)
    raw = rng.normal(scale=0.3, size=(N, 2))
    # Smooth the random initialization a bit.
    kernel = np.ones(5) / 5.0
    smooth = np.stack([np.convolve(raw[:, i], kernel, mode="same") for i in range(2)], axis=1)
    return np.clip(smooth, -LIMIT, LIMIT)


def main():
    t0 = time.time()
    rows = []
    zero_us = np.zeros((N, 2))
    _, J_zero = rollout(zero_us)
    for seed in INIT_SEEDS:
        us_init = make_init(seed)
        _, J_init = rollout(us_init)
        us, xs, J0, J, iters = ilqr(us_init)
        goal_err = float(np.linalg.norm(xs[-1, :2] - GOAL[:2]))
        vel_err = float(np.linalg.norm(xs[-1, 2:]))
        min_obs_dist = float(min(np.linalg.norm(x[:2] - OBS) for x in xs))
        max_u = float(np.abs(us).max())
        finite = bool(np.isfinite(xs).all() and np.isfinite(us).all() and np.isfinite(J))
        rows.append((seed, J_init, J0, J, iters, goal_err, vel_err, min_obs_dist, max_u, finite))
        print(
            f"ILQR_SMOKE init={'zero' if seed is None else seed} J_init={J_init:.2f} "
            f"J_final={J:.2f} iters={iters} goal_pos_err={goal_err:.4f} "
            f"final_speed={vel_err:.4f} min_obs_dist={min_obs_dist:.4f} "
            f"max_abs_u={max_u:.3f} finite={finite}",
            flush=True,
        )
    arr = np.array([r[2:] for r in rows], dtype=float)
    print(
        f"ILQR_SUMMARY runs={len(rows)} zero_control_J={J_zero:.2f} "
        f"J_final_mean={arr[:, 1].mean():.2f} J_final_std={arr[:, 1].std():.2f} "
        f"iters_mean={arr[:, 2].mean():.2f} goal_err_mean={arr[:, 3].mean():.4f} "
        f"min_obs_dist_mean={arr[:, 5].mean():.4f} max_u_mean={arr[:, 6].mean():.3f} "
        f"wall_s={time.time()-t0:.2f}",
        flush=True,
    )
    print("ILQR_SMOKE_DONE", flush=True)


if __name__ == "__main__":
    main()
