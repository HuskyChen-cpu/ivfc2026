# BEV RGB 客户端预裁剪协议（`bev_pre_cropped`）

> 分布式调试用协议改动，未正式上线。本文只描述本机已实现的代码与两端同步要求。

## 1. 背景与裁剪定义

AutoMoT BEV encoder 的官方图像输入是 front `900x1600` RGB 的：

```python
rgb_crop = rgb[:384, (1600 - 1024) // 2 : (1600 - 1024) // 2 + 1024]  # 384x1024
```

即顶部 384 行、水平居中 1024 列。裁掉的像素本来就会被服务端丢弃，**零信息损失**。
基准实测（`docs/IMAGE_CODEC_BENCH.md`）：PNG 下 body -49%、总耗时 -52%。

## 2. 协议字段

请求 `POST /infer` 的 JSON 增加一个**可选布尔字段**：

| 字段 | 类型 | 位置 | 含义 |
| --- | --- | --- | --- |
| `bev_rgb` | 数组信封 | 请求 | 客户端已裁到 `[384,1024,3]`（新版客户端） |
| `bev_pre_cropped` | bool | 请求 | `true` = 服务端不要再裁剪/缩放 `bev_rgb`；缺失或 `false` = 旧行为 |
| `meta.bev_pre_cropped` | bool | 响应 | 服务端回显本次走的路径，便于 probe/日志确认 |

`decode_model_input()` 接受该字段：把它记录到返回实例的 `bev_pre_cropped` 属性上
（缺失按 `False`），**不改变其他字段的解码**；不会在解码端二次裁剪。

## 3. 两端版本要求

| 端 | 必须支持的文件 | 行为 |
| --- | --- | --- |
| 客户端（本机） | `sdk/examples/ivfc_agent/models/remote_backend.py` | `encode_model_input()` 先裁剪 `bev_rgb` 并置 `bev_pre_cropped=true`；已是 384x1024 时原样发送并同样标记 true |
| 服务端（工作站） | `sdk/examples/remote_model_service.py` | 读取 `bev_pre_cropped`；`true` 时校验 shape 恰为 `[384,1024,3]`，直接使用图像、不做额外裁剪；`meta` 回显 |

**两个文件必须同时更新到两端**才算完整启用新协议。`automot_backend.py` 的裁剪逻辑
**不改**，本地 `automot` 后端行为完全不变。服务端跳过裁剪的实现方式：新版服务对
`bev_pre_cropped=true` 的请求只做严格 shape 校验，不再调用任何裁剪步骤；传给
`AutomotBackend` 的图已是 384x1024，其内部裁剪的
`side = (1024 - 1024) // 2 = 0`，天然成为 no-op。

## 4. 兼容性矩阵

| 客户端 | 服务端 | 结果 |
| --- | --- | --- |
| 新（裁剪 + `true`） | 新（校验 shape + 跳过裁剪） | ✅ 正常；响应 `meta.bev_pre_cropped=true` |
| 新（裁剪 + `true`） | 旧（不认识该字段） | ✅ **不会出错**：旧服务忽略未知字段，收到 384x1024 图；其内部裁剪 `side=0` 是 no-op，模型输入与旧链路逐像素一致。只是没有 shape 校验、响应也没有 `meta` 回显 |
| 旧（全图，无字段） | 新 | ✅ 缺失字段按 `false`，保持旧行为：允许 900x1600 并由 `AutomotBackend` 裁剪，响应 `meta.bev_pre_cropped=false` |
| 旧 | 旧 | ✅ 原样行为 |

**旧服务端不认识该字段时会发生什么**：JSON 里的未知 key 被
`decode_model_input()` 忽略；图像已是 384x1024，旧 `AutomotBackend.infer()` 的
`h >= 384 and w >= 1024` 分支执行 `rgb[0:384, 0:1024, :3]`，等价于原样返回。
所以旧服务不需要升级也能正确推理，只是享受不到新服务的显式校验与回显。

**失败条件（仅新服务）**：`bev_pre_cropped=true` 但解码后的 `bev_rgb` shape 不是
`[384,1024,3]`（例如误发全图、通道数不对、`bev_rgb` 为 null）→ 返回 HTTP 400，
错误信息形如 `bev_pre_cropped=true requires bev_rgb shape [384,1024,3], got [...]`，
不会进入模型推理，本机 policy 按既有逻辑走 fallback。

## 5. 验收 / 复现

```bash
cd /home/husky/IdeaProjects/ivfc2026/Open_Docker
python -m py_compile sdk/examples/ivfc_agent/models/remote_backend.py \
  sdk/examples/remote_model_service.py sdk/examples/remote_model_probe.py \
  sdk/examples/ivfc_agent/tests/test_remote_backend.py
python -m unittest discover -s sdk/examples/ivfc_agent/tests -v
python - <<'PY'
import sys
sys.path.insert(0, 'sdk/examples')
import numpy as np
from ivfc_agent.contracts import ModelInput
from ivfc_agent.models.remote_backend import encode_model_input, decode_model_input
mi = ModelInput(0, 0.0, bev_rgb=np.zeros((900, 1600, 3), np.uint8))
p = encode_model_input(mi)
print(p['bev_rgb']['shape'], p['bev_pre_cropped'])
print(decode_model_input(p).bev_rgb.shape)
PY
# 联机探针（需工作站服务已启动；本机不做此步也可完成回环验证）
python sdk/examples/remote_model_probe.py --no-backend
```

探针会打印 `bev source shape -> envelope shape` 与 `bev_pre_cropped`，
响应里的 `meta.bev_pre_cropped` 用于确认服务端走了跳过裁剪的路径。
