# 远程 SSH / 出差网络质量测试（2026-12-12）

> 目的：出差前确认 `docs/REMOTE_SSH_CLOUDFLARE.md` 的 Cloudflare Tunnel 链路是否可用于远程办公。
> 测试期间为定位超时临时改过 cloudflared 协议，已恢复原配置；未改 sshd、未改网络配置。

## 1. 结论先行

- SSH 隧道**能连**，但**不稳定**：恢复原配置后当前边缘 **HKG**，
  3 次连接 2 成功、1 次 30s banner timeout；成功耗时 **6.2 / 10.8s**。
- 工作站外网是主要瓶颈：到 Cloudflare RTT **230–605ms**、抖动大、
  偶发 40% 丢包；官方测速下行约 **2.1Mbps**、上行约 **3.4Mbps**。
- 本机网络：到 Cloudflare **SJC**，RTT **232–360ms**，下行约 **17.4Mbps**、
  上行约 **3.3Mbps**。
- cloudflared 日志显示 **QUIC 反复超时/重连**，并尝试不可达的 IPv6 边缘；
  这是 SSH banner timeout 的直接原因。
- 隧道吞吐（当前 HKG）：1MB 下行 **0.065 MB/s**、512KB 上行 **0.035 MB/s**
  （含连接建立），两个方向都只有 1/2 成功。
- HTTP/2+IPv4、QUIC+IPv4 都试过，**比原配置更差**；已恢复 `QUIC + auto`，
  没有留下未验证的 systemd 改动。
- 结论：**SSH 命令 + 少量代码/配置够用，但必须重试 + tmux + 增量同步；
  大文件/数据集/权重/视频不够用。**

## 2. 本机网络

| 项 | 值 |
|---|---|
| 公网 IP | `222.88.73.6` |
| Cloudflare colo | `SJC` |
| 本机出口 | `wlp4s0` → `192.168.2.1` |
| ping 1.1.1.1 | 5/5，0% loss，RTT 232/280/360ms（min/avg/max） |
| 下载（Cloudflare speed） | **2,170,881 B/s ≈ 17.4 Mbps** |
| 上传（Cloudflare speed） | **417,486 B/s ≈ 3.3 Mbps** |

## 3. 工作站外网（经 192.168.50.2 直连测试）

| 项 | 值 |
|---|---|
| 公网 IP | IPv6 `2408:8421:...` |
| Cloudflare colo | `LAX` |
| 外网网卡 | `enx767b344e37cd`，10.90.33.119/24，网关 10.90.33.141 |
| 网卡错误/丢包 | RX/TX errors=0，dropped=0 |
| 网关 ping | 10/10，0% loss，avg **0.44ms** |
| 中国 DNS ping | 223.5.5.5，10/10，0% loss，avg **40.6ms** |
| Cloudflare ping | 1.1.1.1，首测 3/5（**40% loss**），复测 10/10、0% loss，RTT 230/322/606ms、mdev 103ms |
| 下载（Cloudflare speed） | **260,071 B/s ≈ 2.1 Mbps**（30s 上限，可能未跑满） |
| 上传（Cloudflare speed） | **419,440 B/s ≈ 3.4 Mbps** |

判断：

- 本机到路由器、工作站到网关/国内 DNS 都正常；
- 问题在**国际出口到 Cloudflare LAX**：高 RTT + 抖动 + 偶发丢包；
- 工作站外网下行只有约 2Mbps，是远程办公的硬上限。

## 4. Cloudflare SSH 实测

```bash
ssh -F /home/husky/IdeaProjects/ivfc2026/tools/ssh_config ws-remote
```

| 尝试 | 结果 | 耗时 |
|---|---|---:|
| 1 | 成功，返回 `root1-Precision-5820-Tower` | 14.1s |
| 2 | `Connection to UNKNOWN port 65535 timed out` | 30.0s |
| 3 | 成功 | 7.5s |

ControlMaster 复用测试：

- 主连接一次 `banner exchange timed out`，30s 失败；
- 因此本次未能稳定测出“复用后命令 RTT”。

隧道吞吐（含 SSH/Cloudflare 连接建立时间）：

| 方向 | 尝试 | 结果 | 耗时 | 有效吞吐 |
|---|---|---:|---:|---:|
| 1MB 下行 | 1 | timeout | 45.0s | — |
| 1MB 下行 | 2 | 成功 | 14.3s | **0.070 MB/s ≈ 0.56 Mbps** |
| 512KB 上行 | 1 | timeout | 45.0s | — |
| 512KB 上行 | 2 | 成功 | 27.0s | **0.019 MB/s ≈ 0.15 Mbps** |

注意：连接建立本身要 7–14s，上表吞吐被连接时间拉低；但 512KB 用 27s
仍然说明**不适合大文件/高交互远程办公**。

隧道状态：

```text
NAME: ivfc-workstation-ssh
ID: dc75ea18-a220-494e-85ec-44bd5d43a6e8
CONNECTOR b7d15468-...
EDGE: 1xlax05, 1xlax07, 2xlax13
protocol: quic
```

cloudflared 日志关键错误：

```text
Failed to dial a quic connection ... network is unreachable   # IPv6 边缘
Failed to dial a quic connection ... timeout: no recent network activity
Connection terminated ... timeout: no recent network activity
Retrying connection in up to 32s
```

### 4.1 协议/边缘切换实验（22:15–22:25）

为排除 QUIC/IPv6 问题，做了单变量切换；每次先备份 unit，失败可回滚。

| 配置 | 边缘 | SSH 成功 | 成功耗时 | 1MB 下行 | 512KB 上行 |
|---|---|---|---:|---:|---:|
| 原始 `QUIC + auto` | LAX | 2/3 | 7.5–14.1s | 0.070 MB/s（1/2） | 0.019 MB/s（1/2） |
| `HTTP/2 + IPv4` | SJC | **1/3** | 11.4s | 0.050 MB/s（1/1） | 0.009 MB/s（1/2） |
| `QUIC + IPv4` | — | **1/3** | 12.5s | 失败 | — |
| 恢复 `QUIC + auto`（当前） | **HKG** | 2/3 | 6.2 / 10.8s | 0.065 MB/s（1/2） | **0.035 MB/s**（1/2） |

结论：

- HTTP/2、QUIC+IPv4 都没有改善，反而更差；已**恢复原始 `QUIC + auto`**，
  没有留下未验证的 systemd 改动。
- 恢复后 Cloudflare 选到 **HKG（香港）** 边缘，比 LAX 近，上传从 0.019
  提升到 0.035 MB/s，但仍有 1/3 连接超时。
- 瓶颈仍是工作站国际出口的高 RTT/抖动/偶发丢包；换协议治不了。

## 5. 建议（按优先级）

1. **不再切 HTTP/2 / QUIC+IPv4**：实测都比原配置差；当前保留
   `QUIC + auto`、边缘 HKG。若后续再试，必须先备份 unit、单变量、
   失败立即回滚。
2. **SSH 持久化**：
   - `ControlMaster auto` + `ControlPath` + `ControlPersist 10m`；
   - `ServerAliveInterval 15`、`ServerAliveCountMax 3`；
   - 远程始终用 `tmux`/`screen`，断线不丢任务；
   - 可用 `autossh` 自动重连。
3. **传输**：大文件用 `rsync -z --partial --progress`，不要直接 `scp` 大文件；
   SSH 加 `-C` 压缩。
4. **更近的中继**：当前虽是 HKG，但仍有 1/3 超时。若长期出差，考虑
   - 香港/新加坡 VPS + FRP/WireGuard；
   - Tailscale/ZeroTier 选择更近的 DERP；
   - 或把工作站外网换成更稳定的有线/5G 路由。
5. **安全**：当前 sshd 未显式关闭密码登录；出差前建议
   - 仅密钥登录；
   - Cloudflare Access 策略；
   - 不分享 `ssh.shicaizaizao.me`。

## 6. 复测命令

```bash
# 本机 → Cloudflare
ping -c 10 1.1.1.1
curl -s -o /dev/null -w 'down=%{speed_download} total=%{time_total}\n' \
  'https://speed.cloudflare.com/__down?bytes=10000000'

# 工作站（直连 192.168.50.2）
ssh root1@192.168.50.2 'ping -c 10 1.1.1.1; ip -s link show enx767b344e37cd'

# Cloudflare SSH
ssh -F /home/husky/IdeaProjects/ivfc2026/tools/ssh_config ws-remote hostname

# 隧道日志
ssh root1@192.168.50.2 \
  'journalctl --user -u cloudflared-ivfc.service -n 100 --no-pager'
```
