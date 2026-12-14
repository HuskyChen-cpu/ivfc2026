# PufferLib install attempt (failed, Round 107)

**CPU/网络尝试，未安装成功；不是框架负面结论。**

## 命令

```bash
cd rl_research
envs/rl_envpool312/bin/pip index versions pufferlib
envs/rl_envpool312/bin/pip download --no-deps --dest /tmp/opencode/pufferlib_dl pufferlib
```

## 结果

- PyPI 最新：**pufferlib 3.0.0**（可用版本含 2.0.6 / 2.0.2 / 1.0.1 等）。
- `pip download` 在构建 wheel 阶段失败：
  - `RemoteDisconnected: Remote end closed connection without response`
  - `ERROR: Failed to build 'pufferlib' when getting requirements to build wheel`
- `pip show pufferlib`：未安装。
- 没有运行 PufferLib smoke；没有修改主项目/主训练/官方 SDK。

## 判断

- 失败发生在下载/构建依赖阶段，属于网络/构建环境问题，不能据此判断 PufferLib 不可用。
- 当前不优先重试：IVFC mock 不需要 PufferLib，CARLA 也没有原生支持；EnvPool throughput smoke 已足够验证“吞吐框架不加速 CARLA”的结论。
- 若要继续：重试、指定 `pufferlib==2.0.6`，或从 GitHub clone 后本地安装；仍应使用独立 venv。

## 日志

`install.log`。
