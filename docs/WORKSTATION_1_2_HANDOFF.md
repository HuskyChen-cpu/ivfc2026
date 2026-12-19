# 1号 / 2号工作站远程连接与有线网络交接文档

> 给后续接手对话/agent 使用。两台工作站都在实验室内网 `192.168.110.0/24`，远程 SSH 通过 Cloudflare Tunnel 暴露到固定公网域名；本机与 2号 另有 `192.168.50.0/24` 有线直连（最快、最稳）。

## 0. 命名与角色

| 名称 | 原主机名 | 登录用户 | 局域网 IP | 远程域名 | 隧道名 | 服务 |
|---|---|---|---|---|---|---|
| **1号工作站** | `root1-Precision-5820-Tower` | `root1` | `192.168.110.144` | `ssh.shicaizaizao.me` | `ivfc-workstation-ssh` | `cloudflared-ivfc.service` |
| **2号工作站** | `lenovo` | `lenovo` | `192.168.110.252` | `ws2.shicaizaizao.me` | `ivfc-workstation-2` | `cloudflared-ws2.service` |

（"原先是1号，新的是2号"。）

两台当前状态（已实测）：

- 1号：远程 SSH 正常，隧道 `active`，有线 `eno1` DHCP `192.168.110.144/24`，默认网关 `192.168.110.1`
- 2号：远程 SSH 正常，隧道 `active`，有线 `eno1` DHCP `192.168.110.252/24`，默认网关 `192.168.110.1`

---

## 1. 远程 SSH 连接方式

### 1.1 在本机（OpenCode 所在的这台电脑）

已有配置：`/home/husky/IdeaProjects/ivfc2026/tools/ssh_config`，内含两个别名：

```sshconfig
Host ws-remote
  HostName ssh.shicaizaizao.me
  User root1
  ProxyCommand /home/husky/IdeaProjects/ivfc2026/tools/cloudflared access ssh --hostname %h
  StrictHostKeyChecking accept-new
  ServerAliveInterval 30
  ConnectTimeout 30

Host ws2-remote
  HostName ws2.shicaizaizao.me
  User lenovo
  ProxyCommand /home/husky/IdeaProjects/ivfc2026/tools/cloudflared access ssh --hostname %h
  StrictHostKeyChecking accept-new
  ServerAliveInterval 30
  ConnectTimeout 30
```

连接 **1号**：

```bash
ssh -F /home/husky/IdeaProjects/ivfc2026/tools/ssh_config ws-remote
```

连接 **2号**：

```bash
ssh -F /home/husky/IdeaProjects/ivfc2026/tools/ssh_config ws2-remote
```

> **重要：外层隧道偶尔抖动**。表现为：
> ```
> Connection timed out during banner exchange
> Connection to UNKNOWN port 65535 timed out
> ```
> 这是 Cloudflare 隧道首包/冷启动超时，**重试 2–5 次通常就成功**。
> 建议执行多个命令时用重试循环，或先 `ssh ... 'echo OK'` 探活，再跑实际命令。

### 1.2 在另一台联网电脑

需要先安装 `cloudflared`（本机已有：`/home/husky/IdeaProjects/ivfc2026/tools/cloudflared`；其他电脑从 Cloudflare 官方或 GitHub 下载对应平台版本）。

**1号：**

```bash
ssh -o ProxyCommand="/path/to/cloudflared access ssh --hostname %h" \
    -o StrictHostKeyChecking=accept-new \
    root1@ssh.shicaizaizao.me
```

**2号：**

```bash
ssh -o ProxyCommand="/path/to/cloudflared access ssh --hostname %h" \
    -o StrictHostKeyChecking=accept-new \
    lenovo@ws2.shicaizaizao.me
```

### 1.3 两台工作站之间

- 1号可以无密码 SSH 到 2号：`root1@1号` 上执行 `ssh lenovo@192.168.110.252`
- 2号已授权本机公钥和 1号公钥；从 1号/本机都可以免密进入 2号
- 两台同属 `192.168.110.0/24`，局域网直连延迟约 0.2ms

### 1.4 有线路径别名（本机 ssh_config）

本机与 2号之间有一条**专用有线直连**（不经过隧道、不依赖 1号）：`192.168.50.0/24`。本机 `enp5s0 = 192.168.50.1`，2号 `eno2 = 192.168.50.2`，网线直连两端，延迟约 0.2ms。这条路径最稳定，优先使用。

```bash
# 有线直连（推荐）：本机 enp5s0 ↔ 2号 eno2
ssh -F /home/husky/IdeaProjects/ivfc2026/tools/ssh_config ws2-lan

# 备用：本机 → (隧道) 1号 → 有线局域网 → 2号（当上面不通时用）
ssh -F /home/husky/IdeaProjects/ivfc2026/tools/ssh_config ws2-wired
```

对应配置：

```sshconfig
Host ws2-lan
  HostName 192.168.50.2
  User lenovo
  StrictHostKeyChecking accept-new
  ConnectTimeout 10

Host ws2-wired
  HostName 192.168.110.252
  User lenovo
  ProxyJump ws-remote
  StrictHostKeyChecking accept-new
  ServerAliveInterval 30
  ConnectTimeout 30
```

> 两者都已实测：`ws2-lan` 连续 5/5 成功（直连，无隧道抖动）；`ws2-wired` 走 1号 跳转也可用。

---

## 2. 有线网络状态与配置

### 2.1 当前状态（已配置完成）

两台都已经使用**有线 DHCP**，可以正常上网和解析 Cloudflare 域名：

**1号：**

```text
eno1  UP  192.168.110.144/24
default via 192.168.110.1 dev eno1 proto dhcp
NetworkManager 连接：有线连接 1 → eno1 (802-3-ethernet)
```

**2号：**

```text
eno1  UP  192.168.110.252/24        ← 接实验室路由器（上网 + 隧道）
eno2  UP  192.168.50.2/24           ← 接本机 enp5s0（专用直连 SSH）
default via 192.168.110.1 dev eno1 proto dhcp
```

2号使用 netplan 管理网络；`nmcli` 存在但当前没有 NM 连接条目，属正常。

> 两段网络互不干扰：`192.168.110.0/24` 是两台工作站上网/隧道的实验室网络；`192.168.50.0/24` 是本机与 2号 的**专用直连**（本机 `enp5s0=192.168.50.1` ↔ 2号 `eno2=192.168.50.2`），不经过路由器/隧道。

### 2.1.1 2号 eno2 直连配置（已持久化）

2号 `/etc/netplan/50-cloud-init.yaml`：

```yaml
network:
    ethernets:
        eno1:
            dhcp4: true
        eno2:
            dhcp4: false
            addresses: [192.168.50.2/24]
    version: 2
```

并写入 `/etc/cloud/cloud.cfg.d/99-disable-network-config.cfg`（内容 `network: {config: disabled}`），防止 cloud-init 在重启时覆盖 netplan。**未执行 `netplan apply`**（避免影响当前连接），当前 `eno2` 已用临时 `ip` 命令达到同样状态，重启后由 netplan 生效。

本机侧：`enp5s0 = 192.168.50.1/24`（NetworkManager 连接「有线连接 1」），无需网关，Wi-Fi 仍是默认路由。

> 交叉验证证据：`tcpdump -i eno2` 抓到来自 `192.168.50.1` 的 ARP/ICMP 双向流量；ping 10/10 通、0% 丢包、RTT 0.19ms；`ws2-lan` SSH 连续 5/5 成功。

### 2.2 检查有线是否正常

在对应工作站执行：

```bash
ip -br addr show eno1
ip route | head -3
ping -c 3 1.1.1.1
getent hosts api.cloudflare.com
```

期望：

```text
eno1 UP 192.168.110.x/24
default via 192.168.110.1 dev eno1 proto dhcp
ping 0% loss
api.cloudflare.com 可解析
```

### 2.3 如果 2号有线不对/需要重配

2号当前是 DHCP。若它没拿到地址，先确认网线插在路由器 LAN 口且有链路：

```bash
cat /sys/class/net/eno1/carrier    # 1 表示有链路
```

然后检查网卡是否 up：

```bash
sudo ip link set eno1 up
sudo dhclient -v eno1
ip route
```

如果 2号使用 NetworkManager 管理（非当前状态），用：

```bash
nmcli connection show
sudo nmcli connection modify "<连接名>" ipv4.method auto ipv4.addresses "" ipv4.gateway "" ipv4.dns ""
sudo nmcli connection up "<连接名>"
```

如果 2号仍是 netplan：

```bash
sudo netplan apply
```

### 2.4 完成有线连接后的验证

按顺序执行：

```bash
# 1) 确认拿到 DHCP 地址和默认路由
ip -br addr show eno1
ip route | head -3

# 2) 确认外网与 DNS
ping -c 3 1.1.1.1
getent hosts api.cloudflare.com

# 3) 确认隧道服务
systemctl --user is-active cloudflared-ws2.service    # 2号
systemctl --user is-active cloudflared-ivfc.service   # 1号

# 4) 看隧道连接（应有 Registered tunnel connection）
journalctl --user -u cloudflared-ws2.service -n 50 --no-pager

# 5) 从本机验证
ssh -F /home/husky/IdeaProjects/ivfc2026/tools/ssh_config ws2-remote 'hostname'
ssh -F /home/husky/IdeaProjects/ivfc2026/tools/ssh_config ws-remote 'hostname'
```

网络恢复后如果隧道没自动重连，可手动：

```bash
systemctl --user restart cloudflared-ws2.service   # 2号
systemctl --user restart cloudflared-ivfc.service  # 1号
```

### 2.5 两台的重启自启状态

两台都满足“重启后自动启动”的配置：

| 项 | 1号 | 2号 |
|---|---|---|
| 服务 | `cloudflared-ivfc.service` | `cloudflared-ws2.service` |
| `is-enabled` | `enabled` | `enabled` |
| `Linger` | `Linger=yes` | `Linger=yes` |
| 服务 `Restart=` | `always` | `always` |
| 隧道传输协议 | `http2`（TCP 7844） | `http2`（TCP 7844） |

说明：

- `Linger=yes` → 开机后无需用户登录即可启动用户级 systemd 服务
- 网络未就绪时 `Restart=always` 会重试
- **不要重启验证**（按用户要求保持运行）；如需确认，用上面的 `systemctl --user is-enabled/is-active` 和日志检查
- 不要删除/移动 `/home/root1/桌面/autocar/Open_Docker/tools/cloudflared`、`/home/lenovo/bin/cloudflared`、两台的 `~/.cloudflared/` 配置和凭证

### 2.6 传输协议：已从 QUIC 切到 http2（两台都是）

2026-12-17 诊断结论：**实验室出口网络对 UDP/QUIC 不稳定**，导致隧道间歇性超时。

- 两台到网关 `192.168.110.1` 都是 0% 丢包，网卡无错误（`ip -s link` errors/dropped 均为 0）
- cloudflared 日志反复出现 `failed to dial to edge with quic: timeout`、`Application error 0x0 (remote)`
- cloudflared 自带预检明确给出：
  ```text
  UDP Connectivity  QUIC connection failed
  WARNING: Allow outbound QUIC traffic on port 7844 or use HTTP2.
  TCP Connectivity  HTTP/2 connection successful
  suggested_protocol=http2
  ```
- `1.1.1.1` ping 100% 丢包是路由器过滤 ICMP，**不是断网**（HTTP 正常，example.com/github 200）

已做的修改：在两台的 systemd 用户服务 `[Service]` 段加入

```ini
Environment=TUNNEL_TRANSPORT_PROTOCOL=http2
```

然后 `systemctl --user daemon-reload && systemctl --user restart cloudflared-<服务>`。

修改后两台日志显示 `cloudflared will use 'http2' as primary protocol`，连接正常注册，无新的超时错误。

> 注意：重启隧道服务会断开当前正在使用的 SSH 会话（连接本身走该隧道），属正常现象，重连即可。

### 2.7 本机（OpenCode 电脑）Wi-Fi 也不稳

剩余 `banner exchange timed out` 的另一来源是本机 Wi-Fi：

```text
wlp4s0 → 192.168.2.1：50 包丢 5 包（约 10%），RTT avg 26ms / max 133ms
访问 api.cloudflare.com：10 次中 3 次超时
对比：ws1 5 次连接成功 2 次，ws2 成功 3 次（失败率相近 → 共性瓶颈在本机链路）
```

建议：靠近路由器 / 改用 5GHz / 插网线。在此之前首次连接超时属预期，重试即可。

---

## 3. 权限设置

**权限设置：保持和1号一样的权限。**

- 2号日常操作按 1号的权限策略执行；不要额外提权、不要改动无关系统服务
- 需要 sudo 时，沿用对应工作站的账号授权方式；不要把密码写入任何文档或交付物
- 不要停止 1号/2号既有服务，不要 kill 他人进程，不要修改实验室网络/驱动配置
- 远程操作只在授权项目目录内进行；需要跨目录读写先确认

---

## 4. 关键文件与配置

### 1号工作站

| 文件 | 说明 |
|---|---|
| `/home/root1/桌面/autocar/Open_Docker/tools/cloudflared` | cloudflared 二进制 |
| `/home/root1/桌面/autocar/Open_Docker/tools/cloudflared-ssh.yml` | 隧道 ingress 配置 |
| `/home/root1/.cloudflared/cert.pem` | Cloudflare 登录证书 |
| `/home/root1/.cloudflared/` | 隧道凭证 JSON |
| `/home/root1/.config/systemd/user/cloudflared-ivfc.service` | 用户服务 |
| `/home/root1/.ssh/id_ed25519` | 1号到 2号的密钥 |

### 2号工作站

| 文件 | 说明 |
|---|---|
| `/home/lenovo/bin/cloudflared` | cloudflared 二进制 |
| `/home/lenovo/.cloudflared/config.yml` | 隧道 ingress 配置 |
| `/home/lenovo/.cloudflared/cert.pem` | Cloudflare 登录证书 |
| `/home/lenovo/.cloudflared/aa6dbb16-36d3-4986-9604-ce1bb8cda2e3.json` | 隧道凭证 |
| `/home/lenovo/.config/systemd/user/cloudflared-ws2.service` | 用户服务 |
| `/etc/netplan/50-cloud-init.yaml` | `eno1` DHCP + `eno2` 静态 `192.168.50.2/24` |
| `/etc/cloud/cloud.cfg.d/99-disable-network-config.cfg` | 阻止 cloud-init 覆盖上面的 netplan |

### 本机（OpenCode 电脑）

| 文件 | 说明 |
|---|---|
| `/home/husky/IdeaProjects/ivfc2026/tools/cloudflared` | 本机代理二进制 |
| `/home/husky/IdeaProjects/ivfc2026/tools/ssh_config` | 含 `ws-remote` / `ws2-remote` / `ws2-wired` / `ws2-lan` 别名 |
| `/home/husky/IdeaProjects/ivfc2026/docs/WORKSTATION_1_2_HANDOFF.md` | 本文档 |
| `/home/husky/IdeaProjects/ivfc2026/docs/REMOTE_SSH_CLOUDFLARE.md` | 1号远程 SSH 详细说明（早期文档） |

---

## 5. 常见问题

### Q1：连接超时 `banner exchange timed out`

- 隧道冷启动或网络抖动，**重试 2–5 次**。
- 若反复出现：先确认两台隧道已是 `http2`（见 2.6），再检查本机 Wi-Fi 丢包（见 2.7）。
- 先试：`ssh ... 'echo OK'` 探活。
- 如果持续失败，检查对应工作站的外网/隧道：
  ```bash
  systemctl --user status cloudflared-ws2.service   # 2号
  journalctl --user -u cloudflared-ws2.service -n 100 --no-pager
  ```
- 如果工作站没有外网，检查有线 DHCP（见 2.2–2.3）。

### Q2：2号 `Permission denied (publickey,password)`

- 确认本机公钥已加入 2号 `~/.ssh/authorized_keys`。
- 已有授权：本机公钥、1号 `root1` 公钥。
- 不要改 sshd 配置；用密钥登录即可。

### Q3：隧道域名解析失败

- 工作站外网 DNS 问题；先在对应工作站执行 `getent hosts api.cloudflare.com`。
- 检查 `ip route` 是否有 `default via 192.168.110.1 dev eno1`。

### Q4：如何确认走的是 Cloudflare 隧道而不是直连？

本机：

```bash
ssh -G -F /home/husky/IdeaProjects/ivfc2026/tools/ssh_config ws2-remote | grep -E 'hostname|proxycommand'
getent ahosts ws2.shicaizaizao.me
```

工作站侧（会话存续期间）：

```bash
ss -tnp | grep '127.0.0.1:22'
```

应看到 `cloudflared` 的 `127.0.0.1 ↔ 127.0.0.1:22` 连接。

---

## 6. 给接手对话的建议执行顺序

1. **优先用有线直连**（最快、不依赖隧道）：
   ```bash
   ssh -F /home/husky/IdeaProjects/ivfc2026/tools/ssh_config ws2-lan 'hostname'
   ```
   若不通，再用 `ws2-wired`（经 1号）或 `ws2-remote`（Cloudflare 隧道）。
2. 先确认 1号、2号都可达（重试容忍）：
   ```bash
   ssh -F /home/husky/IdeaProjects/ivfc2026/tools/ssh_config ws-remote 'hostname'
   ssh -F /home/husky/IdeaProjects/ivfc2026/tools/ssh_config ws2-remote 'hostname'
   ```
3. 在 2号检查有线 DHCP 与外网（2.2）。
4. 确认 2号隧道服务 active，必要时重启（2.4）。
5. 按任务需要在 2号上操作；权限设置：保持和1号一样的权限。
6. 若网络/隧道有变更，更新本文件并保留验证输出。

---

## 7. 当前验证记录

- 1号：`ws-remote` 返回 `root1-Precision-5820-Tower`，服务 `active`，`eno1 192.168.110.144/24`，默认路由 DHCP
- 2号：`ws2-remote` 返回 `lenovo`，服务 `active`，`eno1 192.168.110.252/24`，默认路由 DHCP
- **有线直连**：本机 `enp5s0=192.168.50.1` ↔ 2号 `eno2=192.168.50.2`；`tcpdump` 抓到双向 ARP/ICMP；ping 10/10 通、0% 丢包、RTT 0.19ms；`ws2-lan` SSH 连续 5/5 成功
- 2号 netplan 已持久化 `eno2` 配置并禁用 cloud-init 网络覆盖（重启生效，当前已用临时命令达到同等状态）
- 2号隧道：`ivfc-workstation-2` ID `aa6dbb16-36d3-4986-9604-ce1bb8cda2e3`，已注册 Cloudflare 边缘连接
- 两台 `Linger=yes`，服务 `enabled`，`Restart=always`
- 两台隧道均已切换 `TUNNEL_TRANSPORT_PROTOCOL=http2`（原因见 2.6）；切换后 1号注册 4 条 `protocol=http2` 连接、2号预检 `suggested_protocol=http2` 且服务 active，均无新超时错误
- 本机 Wi-Fi `wlp4s0` 到网关约 10% 丢包（见 2.7），首次连接超时属已知现象，重试即可
- 未执行重启验证（按用户要求）

---

## 8. 2号工作站测试环境同步记录（2026-12-17）

- **大硬盘**：`/dev/sda1`（7.3T ext4，LABEL=8TB，UUID `193d3558-015c-4548-9eb8-492d6c9d00db`，原有 ~3.9T 数据保留未动）已挂载到 `/media/lenovo/8TB` 并写入 `/etc/fstab`（`defaults,nofail,x-systemd.device-timeout=15s`）；新建项目目录 `/media/lenovo/8TB/ivfc/{docker,runs,data,tmp,logs,ivfc2026}`。挂载后可用约 3.0T。
- **Docker**：安装 Docker CE `29.10.2`（`download.docker.com/linux/ubuntu jammy`），`data-root=/media/lenovo/8TB/ivfc/docker`（`/etc/docker/daemon.json` 同 ws1 配置 nvidia runtime），`nvidia-container-toolkit 1.20.3`；`lenovo` 已加入 `docker` 组。registry 登录配置已从项目本机复制到 `/home/lenovo/.docker/config.json`（600，不写入仓库）。
- **注意 apt**：ws2 原有 `/etc/apt/sources.list.d/cuda-ubuntu2004-11-8-local.list` 指向无公钥的本地 CUDA 11.8 源，会让全局 `apt-get update` 失败；本次安装使用临时 `-o Dir::Etc::sourcelist=/tmp/ivfc_apt.list -o Dir::Etc::sourceparts=-` 绕过，未改动原系统源。
- **镜像名**：可用仓库前缀是 `ivfc-registry.cn-beijing.cr.aliyuncs.com/ivfc/ivfc-base`（不是 `ivfc/ivfc`）：
  - `ivfc-base:environment-public-v20261027`（carla-host）
  - `ivfc-base:vad_toturial_v1103`（算法范本 carla-vad）
- **代码路径**：本地工作树（不含 `.git`）同步到 `/media/lenovo/8TB/ivfc/ivfc2026`；建立软链 `/home/lenovo/ivfc2026` 和 `/home/lenovo/桌面/autocar/Open_Docker` 指向该目录。
- **磁盘注意**：ws2 根分区仅约 9.6G 初始可用，安装 Docker/NVIDIA 工具后约剩 4.6G；所有镜像/容器/数据集/大文件必须放 `/media/lenovo/8TB`，禁止写满根分区。

### 8.1 ws2 存储/网络修正与验证（2026-12-18 00:10）

- **根分区风险已修复**：Docker 29 默认 containerd image store 把镜像层写到 `/var/lib/containerd`（根分区只有 ~9G），拉取 30GB 环境镜像时根分区从 9.3G 掉到 5.9G；已将 `/var/lib/containerd` 清空（ws2 之前无 Docker/containerd 数据）并重定向为软链 `/var/lib/containerd -> /media/lenovo/8TB/ivfc/containerd`，重启 containerd/docker 后根分区恢复 ~9.3G 可用。
- **Docker DNS**：`/etc/docker/daemon.json` 增加 `"dns": ["223.5.5.5","119.29.29.29"]`，解决 ws2 `127.0.0.53 server misbehaving` 导致 pull 失败；注意重启 Docker 前确认 data-root 仍在 `/media/lenovo/8TB/ivfc/docker`。
- **拉取镜像必须用 `lenovo` 身份**（不要用 sudo/root 启动 pull，root 没有 `/home/lenovo/.docker/config.json` 会 `pull access denied`）；`lenovo` 身份 manifest 已确认可访问 `ivfc-registry.cn-beijing.cr.aliyuncs.com/ivfc/ivfc-base:{environment-public-v20261027,vad_toturial_v1103}`。
- **WS1 模型服务内网直连**：ws2 可直连 `http://192.168.110.144:50053/health`（ws1 `remote_model_service` 监听 0.0.0.0:50053），本地测试可直接用 `IVFC_MODEL_ENDPOINT=http://192.168.110.144:50053/infer`，不依赖 Cloudflare 模型隧道。
- **代码同步**：ws2 `/media/lenovo/8TB/ivfc/ivfc2026` 已更新到最新 HEAD（含 `s4_traffic.py` 3ba8858f.../`tests` f89c74c3...）；本地→ws2 通过单连接 base64 小文件传输最优，ws1→ws2 内网跳转 `ssh ws-remote "ssh lenovo@192.168.110.252"` 可用。

### 8.2 ws2 已可跑测试（2026-12-18 00:35）

- **镜像**：已拉取 `ivfc-registry.cn-beijing.cr.aliyuncs.com/ivfc/ivfc-base:environment-public-v20261027`（image ID `sha256:1bb1e506...`，42.5GB，已额外 tag `competition-environment:public-v1`）；Docker Hub 在 ws2 被拒（connection refused），python 基础镜像改用 `docker.m.daocloud.io/library/python:3.10-slim-bookworm` 并 retag 为 `python:3.10-slim-bookworm`；pip 构建使用 Aliyun 源 `https://mirrors.aliyun.com/pypi/simple/`。
- **测试 agent 镜像**：已构建 `myteam/ivfc-agent:r83-ws2`（基于最新 `b9afc9b` 代码，370MB），Dockerfile 保存在 ws2 `/tmp/Dockerfile.remote.ws2`。
- **GPU**：`docker run --rm --gpus all` smoke test 成功，可见两张 RTX3090（GPU0/GPU1）。
- **真实模型**：ws2 内网直连 ws1 `http://192.168.110.144:50053/infer` 正常。
- **首轮双卡并行测试已启动**（`ws2_run_case.sh`，`running/run.sh`，不占用同一 lock）：
  - S4-0106：GPU0，`WALL_TIMEOUT=2400`，输出 `/media/lenovo/8TB/ivfc/runs/ws2_S4-0106_*`
  - S6-0169：GPU1，`WALL_TIMEOUT=1800`，输出 `/media/lenovo/8TB/ivfc/runs/ws2_S6-0169_*`
- **VAD 镜像**：`ivfc-base:vad_toturial_v1103` 首轮 8 次重试均因 ws2 host DNS（127.0.0.53）临时失败未完成，待 DNS 稳定后再补拉。

### 8.3 最终候选 f04270a 与三机并行验证（2026-12-18 01:30）

- 在 `b9afc9b` 上按 S4 审查继续修了 `f04270a`：`_hold_control` 全分支保留上游安全层 brake/hand_brake、`_cam_color_muted` 阻止已超时的静态假灯色重新粘回且不因短暂漏检清零计时、黄灯恢复 `dist_line<=1.2` 近线通过门、已 hold 车辆越线时继续制动而非恢复油门；全量单测 **295 passed, 1 skipped**。
- 测试镜像/环境：
  - 本地 `myteam/ivfc-agent:r84-hardtest`（s4_traffic sha `cd03295e...`），本地 S4-0106 WALL_TIMEOUT=3600 实跑中。
  - ws2 `myteam/ivfc-agent:r84-ws2`（image `sha256:196a56be...`，sha `cd03295e...`），GPU0 `news8-0145`（真实模型，WALL_TIMEOUT=1800）+ GPU1 `S4-0002`（真实模型，WALL_TIMEOUT=7200）并行中。
  - ws1 测试镜像 `myteam/ivfc-agent:ws1-r84`（基于 r76 官方镜像 overlay 最新 `ivfc_agent`，entrypoint 改为纯 `sdk.server` 并使用本机模型服务 `192.168.110.144:50053`；sha 已确认 `cd03295e...`），runner 在 `/media/root1/.../tmp/ws1_runner/Open_Docker`，S4-0106 真实模型（WALL_TIMEOUT=7200）实跑中，速度约 6.7x realtime，与本地相当。
- 官方 r77 候选尚未构建/推送；等上述闭环通过后基于 r76 做官方 overlay（保持原 entrypoint/ENV/start_submit.sh）并在 ws1 推送。
