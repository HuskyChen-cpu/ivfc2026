# 远程 SSH 更快连接方案（2026-12-13）

> 当前链路：Cloudflare Tunnel `ssh.shicaizaizao.me` → 工作站 `eno1`（有线，0% 丢包）。
> 本机：WiFi/热点 `10.227.96.178`（到 Cloudflare LAX RTT 210–380ms，偶发丢包）。
> 结论：工作站侧已恢复；瓶颈主要在本机到 Cloudflare 边缘的国际链路。

## 1. 先判断瓶颈

```bash
# 本机到 Cloudflare
ping -c 10 1.1.1.1
curl -s -o /dev/null -w 'down=%{speed_download} time=%{time_total}\n' \
  'https://speed.cloudflare.com/__down?bytes=10000000'

# 隧道大包（最关键）
time ssh -F /home/husky/IdeaProjects/ivfc2026/tools/ssh_config ws-remote \
  'dd if=/dev/zero bs=1M count=1 2>/dev/null' | wc -c

# 本机/工作站可用工具
command -v tailscale zerotier-cli mosh wg frpc autossh rsync
ssh -F /home/husky/IdeaProjects/ivfc2026/tools/ssh_config ws-remote \
  'command -v tailscale zerotier-cli mosh wg frpc autossh rsync'
```

- 1MB 在几秒内完成：链路可用；
- 几十秒/超时：不要跑需要模型推理的闭环，先换网络。

## 2. 方案对比

| 方案 | 现状 | 优点 | 代价/限制 |
|---|---|---|---|
| **有线/手机热点/更好 WiFi** | 本机当前是 WiFi | 免费、立刻见效 | 需要现场网络 |
| **Tailscale** | 两端未安装 | 自动 NAT 穿透；直连失败走 DERP；SSH 直接用 `100.x` 地址 | 需要账号；两端安装/登录；DERP 可能仍绕路 |
| **ZeroTier** | 未安装 | 类似 Tailscale，可自建 moon | 需要网络 ID/账号 |
| **WireGuard/FRP + 香港/新加坡 VPS** | 无 VPS | 延迟最低、可控 | 需要 VPS、备案/安全配置 |
| **Mosh** | 未安装 | 高延迟/丢包下交互明显更顺 | UDP；**不能走当前 Cloudflare SSH 隧道**，需 Tailscale/直连/VPS |
| **Cloudflare HTTP/2/QUIC+IPv4** | 已试 | 无 | 实测比原配置更差，不再折腾 |
| **SSH ControlMaster + `-C`** | 已启用 | 减少重复握手；文本压缩 | 不解决大包/丢包 |

## 3. 推荐顺序

1. **先把本机换到稳定网络**：有线 > 5G/手机热点 > 酒店 WiFi。  
   本机 `enp5s0` 当前 NO-CARRIER；有网线优先插网线。
2. 用 `tools/push_ws.sh` 只推代码，`tools/ws_logs.sh` 只看日志尾部/摘要；**不要 scp 大日志/视频**。
3. 如果还要长期远程：
   - 装 **Tailscale**（两端），`tailscale up` 后用 `ssh root1@<tailscale-ip>`；
   - 测 `tailscale ping <ws>`，看是 direct 还是 DERP；
   - 若 DERP 仍慢，再考虑香港/新加坡 VPS + WireGuard/FRP。
4. **Mosh** 只在 Tailscale/直连可用后考虑；它不能穿过当前只转发 SSH 的 Cloudflare 隧道。

## 4. 代码 / 日志工作流

```bash
# 本地改完，只推代码/配置（增量，不传数据/权重/日志/视频）
cd /home/husky/IdeaProjects/ivfc2026
./tools/push_ws.sh --dry-run
./tools/push_ws.sh

# 远程看日志，不拉回本地
./tools/ws_logs.sh list
./tools/ws_logs.sh tail /tmp/opencode/r16_1ch_ws_local_3cases.log 200
./tools/ws_logs.sh grep 'error|timeout|emergency' /tmp/opencode/r16_1ch_ws_local_3cases.log
./tools/ws_logs.sh summary \
  /home/root1/桌面/autocar/Open_Docker/autopilot_collect/closed_loop_runs/.../closed_loop_summary.json

# 日志轮转（先 dry-run；--apply 只 gzip 14 天前 .log）
./tools/ws_logs.sh rotate
./tools/ws_logs.sh rotate --apply
```

## 5. 注意

- 工作站本机可以同时跑 CARLA + 模型（3090 24GB）；闭环应尽量在工作站本地跑，
  本地只负责改代码、发命令、看摘要。
- 不要把权重、数据集、`closed_loop_runs`、`runs`、视频放进 Git 或走 SSH 传输。
- 远程 SSH 配置：`tools/ssh_config`（ControlMaster/ControlPersist/ServerAlive）。
- 安全：出差前建议仅密钥登录 + Cloudflare Access；不要分享公网 hostname。
