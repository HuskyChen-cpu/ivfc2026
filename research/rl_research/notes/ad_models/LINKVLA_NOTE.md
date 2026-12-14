# LinkVLA：B2D 91.01/74.55 的单前视 VLA，但代码/权重尚未公开

更新：2026-12-12  
来源：论文 **Unifying Language-Action Understanding and Generation for Autonomous Driving**（arXiv **2603.01441**，CVPR 2026，Zhejiang University + Li Auto）。只读；未下载权重、未跑 CARLA/GPU。  
结论先行：LinkVLA 在 Bench2Drive 报告 **DS 91.01 / SR 74.55**，高于 SafeDriveVLA（87.29/68.18）和 SimLingo（85.07/67.27）；输入是**单前视**，因此不受 S7 6V 接口缺口影响。C2F 推理延迟 **48ms**（H20，**不含 CoT**），看起来非常适合 S7。但截至 2026-12-12 **没有找到官方代码/权重**，论文只写“Code will be released”；因此它目前只能进 watchlist，不能替代 SafeDriveVLA 做 smoke。

---

## 1. 基本信息

- 标题：Unifying Language-Action Understanding and Generation for Autonomous Driving。
- arXiv：**2603.01441**（2026-03-02）；CVPR 2026。
- 作者：Xinyang Wang、Qian Liu、Wenjie Ding、Zhao Yang、Wei Li、Chang Liu、Bailin Li、Kun Zhan、Xianpeng Lang、Wei Chen。
- 机构：浙江大学 CAD&CG、Li Auto。
- 代码/权重：**未找到官方仓库/权重**。论文写“Code will be released at [...]”，但 PDF/HTML 未给出可访问 URL；GitHub 搜索无官方 repo。
- License：论文是 arXiv perpetual non-exclusive license；**代码/权重 license 未知**。

---

## 2. 架构

- Backbone：**InternVL2-1B**（InternViT-300M-448px + Qwen2-0.5B-Instruct）。
- LoRA：rank 32，alpha 64。
- 输入：**单前视图像 + 语言/导航指令**；没有多相机、LiDAR、radar。
- 统一 token 空间：
  - 文本 token + 动作 token 合并为一个 codebook；
  - BEV 范围 `x∈[0,50]m`、`y∈[-30,30]m`；
  - log 变换 `k=5`，0.1 步长 → **56×101 = 5,656** 个动作 token；
  - 空间 soft-label：Gaussian，半径 R=10 cells，σ=1.2。
- 双向训练：
  - 动作生成 `p(A|V,L)`；
  - 动作理解 `p(L|V,A)`：从轨迹反推语言指令。
- C2F（coarse-to-fine）：
  1. 预测终点；
  2. 线性插值出粗轨迹；
  3. 并行 refine 全部 waypoint。
- 输出：每帧 **20 个几何 path token + 10 个 temporal waypoint token**。
- 训练：30 epochs，32×H20，batch 48，LoRA；训练成本较高。

---

## 3. B2D 结果

| Method | DS | SR (%) | Efficiency | Comfort | Multi-ability mean |
|---|---:|---:|---:|---:|---:|
| SimLingo | 85.07 | 67.27 | 259.23 | 33.67 | 67.28 |
| **LinkVLA** | **91.01** | **74.55** | 255.84 | 34.62 | **73.40** |
| SafeDriveVLA CMD | 87.29 | 68.18 | 263.51 | 31.34 | — |
| Orion | 77.74 | 54.62 | 151.48 | 17.38 | 54.72 |

注意：这些是论文报告值，**未在本机复现**；B2D 数据 CC BY-NC-ND，只做 held-out 评测。

---

## 4. 延迟：48ms 不含 CoT

论文 Table 2：

| Variant | Latency | DS |
|---|---:|---:|
| LinkVLA AR | 361ms | 90.66 |
| **LinkVLA C2F** | **48ms** | **91.01** |
| SimLingo | 34ms | 85.07 |
| Orion | 65ms | 77.74 |

关键 caveat：

- 48ms 是 **C2F 动作生成**的平均延迟；
- 论文明确说 **省略了 CoT 的计算成本**，因为 CoT 长度随 query 变化；
- 实际部署是先生成语言 rationale，再生成动作；端到端延迟会高于 48ms；
- 不能把 48ms 直接和 SafeDriveVLA 的 128-token 生成延迟对比，必须同口径实测。

---

## 5. 对 S7 的影响

### 如果代码/权重发布

- 单前视，**不受 6V 接口缺口影响**；
- B2D DS/SR 高于 SafeDriveVLA；
- 1B + LoRA，3090 可能可跑；
- 输出 20 path + 10 speed，和 SimLingo/SafeDriveVLA 类似，需要重采样到 6×2；
- 可能成为 S7 第一候选。

### 当前状态

- **没有官方代码/权重**；
- 没有可核对的 CARLA agent、sensor contract、target point 逻辑、PID；
- license 未知；
- 不能进提交镜像，不能替代 SafeDriveVLA 做 smoke。

因此排序暂不变：

1. SafeDriveVLA（可跑、Apache-2.0、单前视）
2. Orion-Lite（轻量备选，license 未声明）
3. MindDrive 3B / ORION 7B（6V 对照）
4. **LinkVLA（watchlist；等代码/权重）**

---

## 6. 与 SafeDriveVLA 的差异

| 项 | LinkVLA | SafeDriveVLA |
|---|---|---|
| 输入 | 单前视 | 单前视 |
| Backbone | InternVL2-1B + Qwen2-0.5B | InternVL3-1B |
| 动作表示 | 统一 text/action codebook，5656 tokens | 2048 action codebook + 20 path |
| 世界模型 | 无 | V-JEPA2 world model |
| 输出 | 20 path + 10 speed | 20 path + 10 action tokens |
| C2F | 终点 + 插值 + 并行 refine | 无 |
| 延迟 | 48ms（不含 CoT） | 未实测；128-token 生成 |
| 代码/权重 | **未公开** | 已公开（HF） |
| License | 未知 | Apache-2.0 |

---

## 7. 参考

- 论文：<https://arxiv.org/abs/2603.01441>
- CVPR 2026 PDF：<https://openaccess.thecvf.com/content/CVPR2026/papers/Wang_Unifying_Language-Action_Understanding_and_Generation_for_Autonomous_Driving_CVPR_2026_paper.pdf>
- `SAFEDRIVEVLA_NOTE.md`、`SAFEDRIVEVLA_BENCHMARKS.md`
- `SUMMARY.md` watchlist
