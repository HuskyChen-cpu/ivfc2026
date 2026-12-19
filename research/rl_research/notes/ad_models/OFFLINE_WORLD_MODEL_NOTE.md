# Offline Abstract World Model / Dream2Drive：F1TENTH 纯 LiDAR 离线抽象世界模型规划（arXiv 2612.27239v1；ESI Algiers；reward-free skill-conditioned TAWM（OPOSM 适配）：20-beam LiDAR、z16、T=9、CEM + map-free LiDAR reward；19 held-out maps×3 seeds 57 episodes：OPOSM+CEM 82.5% vs IQL 66.7%/PPO-LSTM 42.1%，lap 21.80s vs 77.11/99.31s；3 表/3 图，CC BY 4.0；作者代码 Dream2Drive MIT commit bbf0f22f（root6+code/ 53 files/362,820B，48 py/8719 lines）；S7/S5 离线 LiDAR world-model/CEM 规划 watchlist）

更新：2026-12-19  
来源：arXiv **2612.27239v1**（提交 2026-10-23、2026-12 公布；cs.RO 主类+cs.AI；无 comments；无 journal ref；HTML **3 表/3 图**（Tables 1–3；Figures 1–3）；PDF 未下载、页数未本地核验；paper **CC BY 4.0**）；单作者 Aimen Boukhari（École Nationale Supérieure d'Informatique (ESI), Algiers, Algeria；`mn_boukhari@esi.dz`）；作者代码 **https://github.com/aymen-000/Dream2Drive**（MIT，main commit **bbf0f22f89bb329fe79b9d79d7f40465fd9be0ba**，2026-10-22T01:56:23Z，8 commits，1 star/0 forks，API 12,267KB；README 称 paper coming soon）；无权重/HF/数据集 URL；snapshot **root 6 + code/**（`ABSTRACT.md`、`FACTS.json`、`SOURCE.md`、`repo_audit.json`、`commits.txt`、`cpu_check_output.txt` + `code/` 53 files/362,820B，48 Python/8,719 lines；排除原 repo `data/offline/*.csv` 9 个 ~13.1MB、`figs/*.png` 57、`figures/train_arch.jpg`、`notebook/*.ipynb` 2、`.git`）；无权重/数据 archive。

结论先行：将 **OPOSM**（Online Planning with Offline Skill Models）适配到 **F1TENTH 自动驾驶赛车**，只用原始 **LiDAR**、**无在线训练**、**无显式状态估计**：2D LiDAR 前向 FOV π、下采样 **20 beams**、截断 **Rmax=10m**；动作 `[δ_cmd,v_cmd]`（steer ±0.4 rad、speed ≤8 m/s）；全局 pose 不入网络；F1TENTH single-track 动力学（μ=1.0489、m=3.74kg、Iz=.04712kg·m²），dt .01s、20Hz 控制，LiDAR 噪声 σ=.01m。离线数据来自 Spielberg/Austin/Moscow Raceway（每图 ≤1000 episodes×30s，Pure Pursuit 4/5/6 m/s + noise σδ=.06 rad/σv=.5 m/s，**reward-free**）。共享 128-d LiDAR embedding 上：skill 后验 `q_φ(z|τ_0:T)`（biGRU 128，z∈R^16，仅训练）、skill 先验 `p_ω(z|o_0)`、闭环策略 `π_θ(a_t|o_t,z)`、**temporally abstract world model** `p_ξ(o_T|o_0,z)` 直接预测 **T=9** 步后的终端 LiDAR scan（无中间 rollout）；subtraj 10 obs/9 transitions；causal EM，Adam 1e-4（E/M）、batch128、clip5.0、>1e6 步。规划：**CEM** 在 whitened skill latent ε 上搜索（L=2、Nc=256、top 10% elites、Niter=5、init std1.0；一次 execute 1 skill=9 步后 replan；L 次调用覆盖 18 步）；**map-free LiDAR clearance reward** `Σ_l [1.0·mean(forward central 30%) − 0.2·|mean(left)−mean(right)| − 100·1(min scan<0.35m)]`；episode ≤300 skills/≤1 lap；无在线更新。结果（论文 HTML v1，**未实测**）：**Table 2** 19 held-out maps×3 seeds（57 episodes/method）：**PPO-LSTM 24/57（42.1%）**/collision 9/57（15.8%†）/lap 99.31±10.73s；**IQL 38/57（66.7%）**/19/57（33.3%）/77.11±13.61s；**OPOSM+CEM 47/57（82.5%）**/10/57（17.5%）/lap **21.80±14.40s**（†PPO-LSTM 多 stationary/timeout；README 取整 82%/67%/42%）。**Table 1** CEM 消融（15 held-out episodes）：Default 2/256/5/1 13/15（86.7%）/20.56±13.77s；Big pop 512 10/15（66.7%）/18.95±12.38s；L=1 12/15（80.0%）/20.51±13.30s；iter=2 12/15（80.0%）/20.55±13.39s；replan every 2 skills 11/15（73.3%）/19.55±13.63s。**Table 3** 设置：LiDAR 20/π/10m；steer .4/vmax 8；Pure Pursuit speeds 4/5/6；noise .06/.5；skill16/T9；hidden/embed/GRU 128；reward 1.0/.2/.35m/100；plan2/256/10%/5；batch128/lr1e-4/Adam/clip5。Fig 3 imagined LiDAR scans 重建轨道几何强一致。局限：仅 F1TENTH 仿真、无实车；纯 LiDAR 缺视觉；LiDAR reward 可偏好边界外开阔区/碰撞不安全；无 obstacles；单 checkpoint/3 seeds；**未实测**。**S7/S5 离线 reward-free LiDAR world model/CEM skill planning watchlist；非策略/教师；不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线**。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **Offline Abstract World Model for Autonomous Racing from LiDAR**（OPOSM 适配 F1TENTH；代码 Dream2Drive） |
| arXiv/状态 | **2612.27239v1**（2026-10-23；cs.RO 主类+cs.AI；无 comments；无 journal ref；HTML **3 表/3 图**；PDF 未下载；paper **CC BY 4.0**） |
| 作者/单位 | Aimen Boukhari — ÉSI, Algiers, Algeria；`mn_boukhari@esi.dz` |
| 项目/代码/许可 | 作者 repo **https://github.com/aymen-000/Dream2Drive** MIT commit **bbf0f22f89bb329fe79b9d79d7f40465fd9be0ba**（8 commits/1 star/0 forks/12,267KB）；无权重/HF/数据集 URL；snapshot root 6 + code/ 53 files/362,820B；paper CC BY 4.0；外部 F1TENTH Gym/racetracks/PyTorch/Gym/Gymnasium/SB3/Contrib 各自条款未下载 |
| 方法/评测 | F1TENTH 2D LiDAR-only（20 beams/π/10m）；OPOSM skill后验/先验/低层策略/TAWM（z16/T9/128）+ CEM（L2/Nc256/Niter5）+ map-free LiDAR reward；19 held-out maps×3 seeds；**未实测** |

---

## 2. 方法/结果（论文 HTML v1，**未实测**）

- **Observation/action/dynamics**：LiDAR 20 beams/FOV π/Rmax10m/噪声 .01m；`[δ_cmd,v_cmd]` δ∈±.4rad v∈[0,8]m/s；single-track μ1.0489/m3.74kg/Iz.04712kg·m²；dt.01s、20Hz；全局 pose 不入网络、无 reward learning。
- **Offline data**：Spielberg/Austin/Moscow Raceway；每图 ≤1000 episodes×30s；Pure Pursuit 4/5/6m/s + noise .06rad/.5m/s。
- **Model**：shared embed128；skill posterior qφ（biGRU128,z16；训练 only）；prior pω；low-level policy πθ（MLP128）；TAWM pξ(o_T|o_0,z) 预测 T=9 终端 LiDAR；subtraj 10 obs/9 transitions；causal EM Adam1e-4(E/M)、batch128、clip5、>1e6 steps。
- **Planning**：CEM whitened skill latents；L2/Nc256/top10%/Niter5/std1.0；1 skill=9 步后 replan；reward 见上；episode ≤300 skills/≤1 lap。
- **Table 2 held-out**：PPO-LSTM 24/57（42.1%）/col9/57（15.8%†）/lap 99.31±10.73s；IQL 38/57（66.7%）/19/57（33.3%）/77.11±13.61s；**OPOSM+CEM 47/57（82.5%）/10/57（17.5%）/21.80±14.40s**。
- **Table 1 ablation**：Default 13/15（86.7%）20.56s；Big pop 512 10/15（66.7%）18.95s；L=1 12/15（80.0%）20.51s；iter=2 12/15（80.0%）20.55s；replan every 2 skills 11/15（73.3%）19.55s。
- **Table 3 settings**：见上；Fig 3 imagined LiDAR scans 与真实轨道几何定性一致。
- **局限**：仅 F1TENTH 仿真、无实车；纯 LiDAR 无视觉；reward 可偏好边界外/碰撞不安全；无 obstacles；单 checkpoint/3 seeds；**未实测**。

---

## 3. 代码/许可/审计/边界

1. **代码可用性**：作者 repo Dream2Drive MIT commit bbf0f22f89bb329fe79b9d79d7f40465fd9be0ba；snapshot root 6 + code/ 53 files/362,820B（48 py/8719 lines）；排除 data/offline CSV 9个 ~13.1MB、figs PNG 57、figures JPG 1、notebooks 2、.git；无权重/checkpoints；README 称 paper coming soon。
2. **许可**：paper **CC BY 4.0**；code **MIT**（LICENSE 1,071B Copyright (c) 2026 Aimen Boukhari）；外部 F1TENTH Gym/racetracks/PyTorch/Gym/Gymnasium/SB3/Contrib 各自条款未下载。
3. **CPU-only 审计（2026-12-19）**：48/48 Python AST OK；default.yaml PyYAML 解析（device cuda、batch128/lr1e-4；planning L2/pop256/elite.10/iters5；maps Spielberg/Austin/MoscowRaceway、1000 episodes、30s、speeds[4,5,6]、20Hz、20 beams；model z16/hidden128/gru128/embed128）；10 CUDA mentions/19 torch imports；local 有 numpy/pandas/yaml/matplotlib，缺 torch/gym/gymnasium/SB3/SB3-contrib；纯模块 `planning.reward`（get_distance((0,0),(3,4))=5.0, LidarStructuralReward import OK）与 `utils.normalization`（Normalizer mean[2,4]/std[1,2]/transform shape(1,2)）OK；snapshot 无 CSV/PT/PNG/JPG/IPYNB；无 torch/GPU/CUDA/Gym/F1TENTH/racing/CARLA 运行；无 caches；`test_offline_world_model_contract.py` 通过。
4. **边界**：F1TENTH 2D LiDAR-only 仿真赛车；无 CARLA0.9.15/0.9.16/B2D/fixed-rig6V/S5/LEAD；不改 S7/S5 路线。

---

## 4. 对 S7/S5 的判断

**S7/S5：offline reward-free skill-conditioned temporally abstract LiDAR world model、CEM latent skill planning、map-free LiDAR clearance reward、F1TENTH 离线 vs 在线 RL 基线 watchlist；不是部署策略/教师。**
- 可借鉴：纯 LiDAR 无全局 pose/无状态估计 skill 规划；TAWM 直接预测 macro-horizon 终端 scan（L 次调用覆盖 L×T 步）；CEM whitened skill search + map-free 不对称前后左清障 reward；同 130-d 输入 offline/online baseline 对比；CEM population/iterations/plan length/replan 消融；MIT 代码可复现（需补 f1tenth_gym/maps/torch/GPU）。
- 不可直接用于 S7/S5：仅 F1TENTH 2D LiDAR 仿真赛车，无 CARLA/城市/多传感器/固定 rig 6V+5 radar/S5/LEAD；纯 LiDAR；reward 有边界外/碰撞漏洞；无 obstacles/实车；默认 CUDA、本地缺 torch/gym/f1tenth_gym/maps；**未实测**。
- **does not change AlignDrive→SparseDriveV2→HiP-AD order, SafeDriveVLA fallback, or S5 LEAD/CaRL teacher route.**

---

## 5. 校验

`experiments/ad_models/test_offline_world_model_contract.py` 已运行通过（CPU-only；无 GPU/CUDA/权重/数据/CARLA）：
- snapshot **root 6**（`ABSTRACT.md`、`FACTS.json`、`SOURCE.md`、`repo_audit.json`、`commits.txt`、`cpu_check_output.txt`）+ **`code/` 53 files/362,820B**；无 `__pycache__`、`.pyc`、`.pytest_cache`。
- 关键事实、数值、代码审计、未实测、S7/S5 路线断言通过。
