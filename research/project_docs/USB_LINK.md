# 本机 ↔ 工作站 USB 高带宽链路可行性与实施方案

> 状态：**只读排查 + 可执行方案**。本文不修改任何系统配置、驱动、systemd、Docker、conda；
> 所有系统级命令仅作为「需用户批准」的示例列出，**未执行**。

---

## 1. 背景与目标带宽

| 场景 | 单步数据 | 目标吞吐 |
|---|---|---|
| 现有 1GbE（enp5s0 ↔ eno1） | ~104 MB/步 | 实测 TCP 0.76–0.90 Gbps（已达千兆线上限） |
| IVFC 慢速仿真 | 104 MB/步 | ~3 Gbps |
| IVFC 实时 20Hz | 104 MB/步 × 20 | ~16.6 Gbps（≈20 GB/s? 否，约 2.08 GB/s ≈ 16.6 Gbps） |

结论先行：**现有 1GbE 已跑满，无法靠调参再提升。** 要达到 3 / 10 / 25 Gbps 必须换物理链路。

---

## 2. 只读复查结果

### 2.1 本机（`debian`，只读执行 `tools/usb_inspect.sh`）

- `lsusb` 设备：hub（05e3:0610 / 05e3:0620）、摄像头（04f2:b828）、
  无线网卡（0489:e111）、PIXART 键鼠接收器（372e:103d）、ITE 设备（048d:c197）、
  各 USB root hub。**没有新增 USB 设备。**
- `ip -br addr`：`enp5s0 192.168.50.1/24`（UP）、`wlp4s0`、`docker0` 及若干 `br-*`。
  **没有 `usbX` / `rndis0` / `eth1` 等新接口。**
- `/sys/class/net/*/speed`：`enp5s0 = 1000`，虚拟接口为 `-1`。
- `lsmod`：**未加载** `rndis_host` / `cdc_ether` / `cdc_ncm` / `ax88179` / `asix` / `usbnet` / `r8152`。
- `lsusb -t`：Bus 004 是 USB 3.0（10000M）但只挂了一个 hub，没有网卡类（Class=Communications/
  CDC/Ethernet）设备。

### 2.2 工作站（`192.168.50.2`，已知事实）

- 接口仅 `eno1 192.168.50.2/24`（speed=1000）与 `docker0`，未见 usbX/rndis 接口。
- `lsusb`：Realtek USB3.0 读卡器、hub、键鼠等。**读卡器是 USB 存储（Mass Storage），不是网卡。**
- 本次排查中从本机 SSH 到工作站时认证失败（`Permission denied (publickey,password)`），
  无法再次只读确认。以下工作站结论沿用已知的只读检查事实；若需复核，请用户确认可用的
  SSH 方式后执行第 7 节的只读命令。

### 2.3 这根 USB 线到底被识别成了什么？

综合两端现象：**两端 `lsusb` 都没有出现任何新设备，也没有出现任何新的网络接口。**

| 可能性 | 判断 |
|---|---|
| 普通 USB A-to-A 数据线（两端都是主机、无芯片） | **最可能**。USB 是主从结构，两台主机用无芯片的 A-A 线直连不会枚举出设备，也不会形成网络。 |
| 充电线 / 仅电源线 | 可能。只会供电，不会枚举设备。 |
| 带芯片的 USB 直连桥接线（USB-to-USB 网线） | **不是**。这类线内部有桥接芯片，至少一端 `lsusb` 会出现新的 VID:PID 并生成 `usb0` 等接口。 |
| USB 转网卡（USB Ethernet 适配器） | **不是**。未出现 Class=Communications/Ethernet 设备。 |
| 手机 USB 共享网络（RNDIS/NCM gadget） | **不是**。未接手机，也未出现 rndis 接口。 |

**结论：当前这根线不能作为高带宽链路使用，甚至不能作为任何网络连接。** 它要么是无芯片的
A-A 线/充电线，要么没有插到能枚举设备的位置。要得到高带宽链路，必须增加有芯片的设备
（USB 转网卡）或让一侧变成 USB gadget 设备。

---

## 3. 速率理论上限（用于选型）

| 链路/设备 | 理论信令速率 | 实际 TCP 吞吐（经验值） | 是否满足 |
|---|---|---|---|
| USB 2.0（480M） | 0.48 Gbps | 0.15–0.35 Gbps | 否 |
| USB 3.0 / 3.2 Gen1（5Gbps） | 5 Gbps | 2.5–3.5 Gbps | 勉强满足 3 Gbps，不满足 10/25 |
| USB 3.1 / 3.2 Gen2（10Gbps） | 10 Gbps | 6–8 Gbps | 满足 3 Gbps，接近但不稳定满足 10 |
| USB4 / Thunderbolt 3/4 | 20–40 Gbps | 15–30+ Gbps | 满足 10/25（需对应适配器） |
| USB 转 2.5GbE（RTL8156） | 2.5 Gbps | ~2.3 Gbps | **不足 3 Gbps** |
| USB 转 5GbE（RTL8157） | 5 Gbps | ~4.5 Gbps | 满足 3 Gbps |
| USB 转 10GbE（RTL8159 等） | 10 Gbps | ~6–8 Gbps | 满足 3，可能不满足 10 |
| PCIe/SFP+ 10G / 25G 网卡 | 10/25 Gbps | 9.4 / 23+ Gbps | 稳定满足 10/25 |

注意：单条 TCP 流受时延带宽积（BDP）与 CPU 限制，实测常用 `--parallel 4` 聚合多流，
并配合 socket buffer 调优（见第 6 节）。

---

## 4. 三种可行方案

### 方案 A（推荐）：两端各插 USB 转 2.5G/5G/10G 网卡，网线直连或经交换机

- 硬件：两端各一个 USB 3.0/3.1 接口的 USB 转网卡芯片：
  - RTL8156/8156B → 2.5GbE，VID:PID `0bda:8156`，驱动 `r8152`（内核 ≥5.10）；
  - RTL8157 → 5GbE，`0bda:8157`，驱动 `r8152`（较新内核）；
  - RTL8159 → 10GbE，`0bda:8159`，驱动 `r8152`（需较新内核）；
  - AX88179/AX88179B → 1GbE，`0b95:1790`/`1791`，驱动 `ax88179_178a`（仅 1G，意义不大）。
- 优点：对端系统改动最小（只是多了个网卡），稳定、可验证、可回退。
- 满足目标：5G/10G 网卡可满足 3 Gbps；若要稳定 10/25 Gbps，优先 PCIe/SFP+ 或 Thunderbolt，
  而非 USB 转网卡。
- 验证：插好后 `ip -br addr` 应出现新接口；用第 6 节命令打流。

### 方案 B：一侧配置为 USB gadget（RNDIS / ECM / NCM），另一端做主机

- 适用场景：其中一台设备有 **USB device 控制器**（Type-C 设备模式、或开发板如 RK3566/
  Raspberry Pi 4/5 的 USB-C/OTG 口）。普通台式机/笔记本的 USB-A/C 口几乎都是 host，不支持 gadget。
- 协议选择：
  - RNDIS：Windows 兼容性好，Linux 用 `rndis_host`；
  - ECM（`usb_f_ecm`）：简单、Linux 支持好；
  - NCM（`usb_f_ncm`）：吞吐最好，推荐用于 Linux↔Linux。
- 依赖：`dwc2`/`dwc3` gadget 驱动、`libcomposite`、`configfs` 挂载到 `/sys/kernel/config`，
  以及 `usb_f_ncm`/`usb_f_rndis` 模块。
- 速率限制：受 USB 链路限制。USB 2.0 gadget 实测 ~0.2–0.35 Gbps；USB 3.0 gadget + NCM
  实测 ~1–2 Gbps。**基本无法满足 3 Gbps，更不用说 10/25 Gbps。**
- 结论：仅作为「一侧不能加网卡」时的应急方案，不推荐作为高带宽主链路。

### 方案 C：USB 3.0 直连桥接线（带芯片的 USB-to-USB 网络桥接线）

- 形态：一头或两头带芯片盒的 A-to-A 线，插入后 `lsusb` 会出现特定 VID:PID，
  并生成 `usb0`/`ethX` 接口，常见走 `rndis_host`、`cdc_ether`、`cdc_ncm` 或厂商私有驱动。
- 步骤：插入 → `lsusb` 读 VID:PID → 按 ID 找驱动（可能为 `rndis_host`/`cdc_ncm`/`ax88179_178a`）→
  加载驱动 → 配置两端 IP → 打流。
- 速率：USB 3.0 5Gbps 信令，实际 TCP ~2.5–3.5 Gbps；USB 3.1 Gen2 桥接可达 ~6–8 Gbps。
- 结论：若用户手里的线确实是这种带芯片的桥接线，则可用；**但从当前 `lsusb` 结果看不是**。
  请用户确认线材外观是否带芯片盒/是否为「USB 3.0 对拷线/桥接线」。

### 补充：手机 USB 网络共享（USB tethering）

- 手机做 RNDIS/NCM gadget，PC 侧加载 `rndis_host`/`cdc_ncm` 得到 `usb0`。
- 这是「PC ↔ 手机 ↔ 网络」而非「PC ↔ PC」直连，且吞吐通常只有 0.1–0.3 Gbps，
  **不适合本项目**。不纳入推荐方案。

---

## 5. 推荐落地顺序（按约束）

1. **确认线材**：如果这根线两端都是普通 USB-A 插头且中间无芯片盒 → 它不能组网，
   请改用方案 A（两端各插 USB 转 5G/10G 网卡）。
2. **工作站不准大改** → 优先方案 A：两端各插一个 USB 转网卡，驱动由内核提供（多数免驱），
   只需在两端给新接口配 IP（需批准）。
3. **只在允许改一侧 gadget 的前提下** → 方案 B 应急，但速率不足 3 Gbps，不作为主方案。
4. 若目标是稳定 10/25 Gbps → 放弃 USB，改用 PCIe 10G/25G 网卡或 Thunderbolt/USB4。

---

## 6. 带宽验证（使用 tools/usb_bwtest.py，纯 Python，无需 iperf3）

假设新网卡链路两端 IP 为 `192.168.60.1/24`（本机）、`192.168.60.2/24`（工作站）。
请先由用户批准并完成 IP 配置（见第 7 节），再执行以下只读/打流命令。

**A 端（监听，接收为准）：**
```bash
cd /home/husky/IdeaProjects/ivfc2026/Open_Docker
python3 tools/usb_bwtest.py --listen --bind 192.168.60.1 --port 5201 --duration 10
```

**B 端（连接，打流）：**
```bash
python3 tools/usb_bwtest.py --connect 192.168.60.1 --port 5201 --duration 10
```

**多流聚合（单流受 CPU/BDP 限制时）：**
```bash
# A 端
python3 tools/usb_bwtest.py --listen --bind 192.168.60.1 --parallel 4 --duration 10
# B 端
python3 tools/usb_bwtest.py --connect 192.168.60.1 --parallel 4 --duration 10
```

**反向（测上行/下行不对称）：**
```bash
# A 端
python3 tools/usb_bwtest.py --listen --bind 192.168.60.1 --reverse --duration 10
# B 端
python3 tools/usb_bwtest.py --connect 192.168.60.1 --reverse --duration 10
```

**判定标准（以接收端 `[TOTAL]` 为准）：**

| 目标 | 接收端聚合吞吐应达到 |
|---|---|
| 慢速仿真 3 Gbps | ≥ 3.0 Gbps（≈375 MB/s） |
| 实时 10 Gbps | ≥ 9.0 Gbps（≈1125 MB/s） |
| 实时 25 Gbps | ≥ 23 Gbps（≈2875 MB/s） |

若多流后仍达不到：检查 `ethtool <iface>` 协商速率、`/sys/class/net/<iface>/speed`、
CPU 占用、是否走错了 1GbE 路由（`ip route get 192.168.60.1`）、以及 socket buffer 上限
（`sysctl net.core.rmem_max` / `wmem_max`）。

**自检（仅本地回环 1 秒，不产生外部流量）：**
```bash
# 两个终端
python3 tools/usb_bwtest.py --listen --bind 127.0.0.1 --port 5202 --duration 1
python3 tools/usb_bwtest.py --connect 127.0.0.1 --port 5202 --duration 1
```

---

## 7. 需用户批准的系统级命令（仅示例，未执行）

> **以下所有命令均未执行。** 任何一条要真正运行前，请先得到用户明确批准；
> 工作站侧尤其禁止未经许可修改。命令中的 `<iface>`、`<VID>:<PID>` 请按实际 `lsusb`/`ip` 结果替换。

### 7.1 通用只读复核（两端都可执行，安全）
```bash
lsusb
lsusb -t
ip -br addr
ip -br link
for i in /sys/class/net/*; do echo "$i $(cat $i/speed 2>/dev/null)"; done
lsmod | grep -E 'rndis|cdc_ether|cdc_ncm|ax88179|asix|usbnet|r8152'
dmesg | tail -40
```
工作站复核方式（需用户确认可用 SSH 登录方式后）：
```bash
ssh <user>@192.168.50.2 'lsusb; ip -br addr; for i in /sys/class/net/*; do echo "$i $(cat $i/speed 2>/dev/null)"; done; lsmod | grep -E "rndis|cdc_ether|cdc_ncm|ax88179|asix|usbnet|r8152"'
```

### 7.2 方案 A：USB 转网卡（需批准）
```bash
# 插入网卡后先只读确认
lsusb                       # 应看到 0bda:8156 / 0bda:8157 / 0bda:8159 / 0b95:179x 等
ip -br link                 # 找到新接口，例如 enx00e04c...
# 若内核未自动加载驱动（需批准）
sudo modprobe r8152
sudo modprobe ax88179_178a
# 配置新链路 IP（需批准）—— 使用独立的 192.168.60.0/24，避免与现有 50.0/24 冲突
sudo ip addr add 192.168.60.1/24 dev <iface>      # 本机
sudo ip link set <iface> up
# 工作站（需批准，且用户确认允许改动）
sudo ip addr add 192.168.60.2/24 dev <iface>
sudo ip link set <iface> up
# 查询协商速率（只读）
ethtool <iface> | grep -E 'Speed|Duplex'
```

### 7.3 方案 B：USB gadget RNDIS/ECM/NCM（需批准，仅 gadget 侧）
```bash
# 加载模块（需批准）
sudo modprobe libcomposite
sudo modprobe usb_f_ncm      # 或 usb_f_rndis / usb_f_ecm
# 挂载 configfs（若未挂载，需批准）
sudo mount -t configfs none /sys/kernel/config
# 然后用 configfs 创建 gadget（函数/配置/UD 绑定）——涉及系统配置，需用户批准后再写具体步骤
# 主机侧加载对应驱动（需批准）
sudo modprobe rndis_host     # RNDIS
sudo modprobe cdc_ncm        # NCM/ECM
sudo modprobe cdc_ether
# gadget 侧配置 IP（需批准）
sudo ip addr add 192.168.60.2/24 dev usb0
sudo ip link set usb0 up
```

### 7.4 性能调优（需批准，谨慎）
```bash
# 增大 socket buffer 上限（需批准，影响全局）
sudo sysctl -w net.core.rmem_max=268435456
sudo sysctl -w net.core.wmem_max=268435456
sudo sysctl -w net.ipv4.tcp_rmem='4096 87380 268435456'
sudo sysctl -w net.ipv4.tcp_wmem='4096 65536 268435456'
# 增大网卡 ring（需批准）
sudo ethtool -G <iface> rx 1024 tx 1024
```

### 7.5 明确禁止（本子代理不会做，也未做）
- `modprobe` / `rmmod` 任何模块；
- `ip addr/link/route` 任何写操作；
- `ethtool -G/-s` 任何写操作；
- 修改工作站任何文件、网络配置、驱动、conda、systemd、Docker；
- 修改本机 systemd 服务 `ivfc-dist-view.service`；
- 触碰 `remote_model_service.py` / `remote_backend.py`；
- 联网下载驱动；运行长仿真或 kill 进程。

---

## 8. 本次新增文件

| 文件 | 用途 |
|---|---|
| `tools/usb_bwtest.py` | 纯 Python TCP 带宽测试（`--listen`/`--connect`/`--parallel`/`--reverse`），打印 MB/s 与 Gbps |
| `tools/usb_inspect.sh` | 只读收集本机 USB/网络信息 |
| `docs/USB_LINK.md` | 本文档：结论、三方案、需批准命令、验证方法 |
