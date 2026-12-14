# 工作站远程 SSH（Cloudflare Tunnel）使用说明

## 1. 这是什么

通过 Cloudflare Tunnel 把工作站的 SSH（`localhost:22`）映射到一个固定公网域名，不需要公网 IP、不需要路由器端口映射。

- 公网入口：`ssh.shicaizaizao.me`
- 隧道名：`ivfc-workstation-ssh`
- 隧道 ID：`dc75ea18-a220-494e-85ec-44bd5d43a6e8`
- 工作站 systemd 用户服务：`cloudflared-ivfc.service`
- 本机 cloudflared：`/home/husky/IdeaProjects/ivfc2026/tools/cloudflared`
- 本机 SSH 配置：`/home/husky/IdeaProjects/ivfc2026/tools/ssh_config`

> 说明：本条链路走 Cloudflare 公网边缘，不依赖 `192.168.50.x` 有线直连。
> 已实测工作站侧 SSH 来源为 `127.0.0.1`（cloudflared 落地到 localhost:22）。

---

## 2. 从本机连接（最常用）

```bash
ssh -F /home/husky/IdeaProjects/ivfc2026/tools/ssh_config ws-remote
```

`ssh_config` 内容等价于：

```sshconfig
Host ws-remote
  HostName ssh.shicaizaizao.me
  User root1
  ProxyCommand /home/husky/IdeaProjects/ivfc2026/tools/cloudflared access ssh --hostname %h
  StrictHostKeyChecking accept-new
  ServerAliveInterval 30
  ConnectTimeout 30
```

如果隧道刚重启，**第一次连接可能超时**，再执行一次即可。

---

## 3. 从另一台联网电脑连接

1. 在该电脑安装 `cloudflared`（Linux/macOS/Windows 对应二进制）。
2. 执行：

```bash
ssh -o ProxyCommand="/path/to/cloudflared access ssh --hostname %h" \
    -o StrictHostKeyChecking=accept-new \
    root1@ssh.shicaizaizao.me
```

Windows PowerShell 可用：

```powershell
ssh -o "ProxyCommand=C:\path\to\cloudflared.exe access ssh --hostname %h" root1@ssh.shicaizaizao.me
```

需要该电脑能访问 Cloudflare 边缘（`*.argotunnel.com` / `ssh.shicaizaizao.me:443`）。

---

## 4. 重启后是否自动启动

当前配置：

| 项 | 值 |
|---|---|
| `systemctl --user is-enabled cloudflared-ivfc.service` | `enabled` |
| `systemctl --user is-active cloudflared-ivfc.service` | `active` |
| `loginctl show-user root1 -p Linger` | `Linger=yes` |
| 服务 `Restart=` | `always` |
| `cloudflared ... ingress validate` | `OK` |

结论：

- 工作站重启后，`systemd-logind` 会因 `Linger=yes` 启动 `user@1000.service`，进而启动 `cloudflared-ivfc.service`，**不需要 root1 登录桌面**。
- 网络未就绪时，`Restart=always` 会自动重试。
- 按用户要求**没有实际重启验证**；以上是基于 systemd 配置的静态确认。

限制：

- 依赖 `/home/root1/桌面/autocar/Open_Docker/tools/cloudflared` 和 `cloudflared-ssh.yml` 不被移动/删除。
- 依赖 `~/.cloudflared/cert.pem` 与隧道凭证 JSON 不被删除。
- 若 Cloudflare 侧隧道被删除/DNS 记录被删，服务会重试但无法建立入口。

---

## 5. 服务管理命令

在工作站执行（root1 用户）：

```bash
# 状态
systemctl --user status cloudflared-ivfc.service --no-pager

# 重启
systemctl --user restart cloudflared-ivfc.service

# 停止 / 启动
systemctl --user stop cloudflared-ivfc.service
systemctl --user start cloudflared-ivfc.service

# 开机自启开关
systemctl --user enable cloudflared-ivfc.service
systemctl --user disable cloudflared-ivfc.service

# 日志（实时）
journalctl --user -u cloudflared-ivfc.service -f

# 最近 100 行
journalctl --user -u cloudflared-ivfc.service -n 100 --no-pager
```

隧道状态（工作站）：

```bash
/home/root1/桌面/autocar/Open_Docker/tools/cloudflared tunnel list
/home/root1/桌面/autocar/Open_Docker/tools/cloudflared tunnel info ivfc-workstation-ssh
```

---

## 6. 关键文件与权限

| 文件 | 作用 | 权限 |
|---|---|---|
| `/home/root1/桌面/autocar/Open_Docker/tools/cloudflared` | cloudflared 二进制 | 可执行 |
| `/home/root1/桌面/autocar/Open_Docker/tools/cloudflared-ssh.yml` | 隧道 ingress 配置 | `600` |
| `/home/root1/.cloudflared/cert.pem` | Cloudflare 登录证书 | `600` |
| `/home/root1/.cloudflared/dc75ea18-a220-494e-85ec-44bd5d43a6e8.json` | 隧道凭证 | `400` |
| `/home/root1/.config/systemd/user/cloudflared-ivfc.service` | 用户服务单元 | 普通 |
| `/home/husky/IdeaProjects/ivfc2026/tools/cloudflared` | 本机代理二进制 | 可执行 |
| `/home/husky/IdeaProjects/ivfc2026/tools/ssh_config` | 本机 SSH 快捷配置 | `600` |

**不要把 `cert.pem`、隧道 JSON、Cloudflare token 发到公开地方。**

---

## 7. 故障排查

### 连接超时 / banner exchange timed out

- 隧道刚重启时常见，**重试一次**。
- 检查服务：`systemctl --user is-active cloudflared-ivfc.service`
- 看日志：`journalctl --user -u cloudflared-ivfc.service -n 100 --no-pager`
- 检查隧道连接：`cloudflared tunnel info ivfc-workstation-ssh`

### DNS 解析失败（`api.cloudflare.com` / `server misbehaving`）

- 工作站外网（USB 网卡 `10.90.33.x`）断开或 DNS 未恢复。
- 检查：`getent hosts api.cloudflare.com`、`ip route`、`ping 10.90.33.141`。
- 网络恢复后服务会自动重连；必要时 `systemctl --user restart cloudflared-ivfc.service`。

### 连上了但登录失败

- 检查工作站 sshd：`systemctl is-active ssh`、`ss -ltnp | grep :22`。
- 检查是否被防火墙/其他安全策略拦截。

### 想确认走的是隧道而不是有线直连

本机：

```bash
ssh -G -F /home/husky/IdeaProjects/ivfc2026/tools/ssh_config ws-remote | grep -E 'hostname|proxycommand'
getent ahosts ssh.shicaizaizao.me
```

工作站（会话存续期间）：

```bash
ss -tnp | grep '127.0.0.1:22'
```

应看到 `cloudflared` 的 `127.0.0.1 ↔ 127.0.0.1:22` 连接。

---

## 8. 安全建议

- 这是公网可访问的 SSH 入口。工作站 sshd 的 `PasswordAuthentication` 未显式关闭，建议使用强密码。
- 更稳妥：后续改为仅密钥登录，并在 Cloudflare 侧加 Access 策略（需要账号配置）。
- 不要分享 `ssh.shicaizaizao.me` 给不相关的人。
- 定期检查 Cloudflare 隧道列表，删除不用的隧道。

---

## 9. 可选：完全卸载

在工作站执行（会中断远程 SSH，请先确保本地可直连）：

```bash
systemctl --user disable --now cloudflared-ivfc.service
rm -f /home/root1/.config/systemd/user/cloudflared-ivfc.service
systemctl --user daemon-reload
```

如需同时删除 Cloudflare 侧隧道与 DNS：

```bash
B=/home/root1/桌面/autocar/Open_Docker/tools/cloudflared
$B tunnel delete ivfc-workstation-ssh
```

> 删除隧道/凭证前先确认不再需要远程访问；`shicaizaizao` 旧隧道与本服务无关，不要误删。

---

## 10. 当前验证记录

- 隧道预检：DNS/UDP/TCP/API 全 PASS
- 隧道连接：已注册 Cloudflare 边缘连接
- 端到端测试：`ssh -F ... ws-remote` 返回 `root1-Precision-5820-Tower`、`root1`、服务 `active`
- 未执行重启验证（按用户要求）
