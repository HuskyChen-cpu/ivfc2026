# -*- coding: utf-8 -*-
"""后端工厂：按配置创建并加载 rule / automot / remote 后端。

约定：工厂返回的是**已就绪**的后端（重型后端在这里完成权重加载），主运行时
不再重复调用 ``load()``，避免 13 GB 权重被加载两次。
"""
from __future__ import annotations

import os

from ..contracts import DrivingBackend
from .rule_backend import RuleBackend


def create_backend(settings) -> DrivingBackend:
    """按配置返回已加载的后端；不可用时按 ``fallback_on_error`` 降级。"""
    """创建后端；不可用时按配置降级到规则后端。

``remote`` 分支返回一个轻量代理：本机仍跑完整 Agent，只把模型输入送到
工作站的 ``remote_model_service`` 并取回 ``TrajectoryPrediction``。"""
    name = str(getattr(settings, 'backend', 'auto') or 'auto').strip().lower()

    if name == 'rule':
        backend = RuleBackend(settings)
        backend.load()
        return backend

    if name == 'remote':
        # 远端后端不在本机加载权重；工作站上的常驻服务负责 AutoMoT 推理。
        # 服务不可达时 load() 也不报错，交由 infer() -> policy fallback 处理。
        from .remote_backend import RemoteBackend
        backend = RemoteBackend(settings)
        backend.load()
        return backend

    if name == 'automot_agent':
        # AutoMoT 官方 agent 架构移植版：tick -> 推理 -> control_pid
        from .automot_agent_backend import AutomotAgentBackend
        backend = AutomotAgentBackend(settings)
        backend.load()
        return backend

    if name in ('automot', 'auto'):
        if name == 'auto' and not _automot_available(settings):
            backend = RuleBackend(settings)
            backend.load()
            return backend
        try:
            from .automot_backend import AutomotBackend
            backend = AutomotBackend(settings)
            backend.load()
            return backend
        except Exception as exc:  # noqa: BLE001 - 明确降级
            if bool(getattr(settings, 'fallback_on_error', True)):
                print('[factory] AutoMoT unavailable (%s); falling back to rule' % exc,
                      flush=True)
                backend = RuleBackend(settings)
                backend.load()
                return backend
            raise

    # 未知后端名：保守降级并打印警告。
    print('[factory] unknown backend %r; using rule' % name, flush=True)
    backend = RuleBackend(settings)
    backend.load()
    return backend


def _automot_available(settings) -> bool:
    """auto 模式下的轻量可用性判断：不导入 torch，不读大文件。"""
    model_path = getattr(settings, 'automot_model_path', '') or ''
    if not model_path or not os.path.isdir(model_path):
        return False
    if not os.path.isfile(os.path.join(model_path, 'config.json')):
        return False
    try:
        import torch  # noqa: F401
    except Exception:
        return False
    return True


__all__ = ['create_backend']
