# src/industrial_task_service/health.py
"""D04：健康契约（R 级）——live 不碰 DB、ready 真探依赖、503 脱敏 + 优雅关闭。

填写规则：`[填空 N]` 处补上关键逻辑；填不出回看桥文档与对应单元。
占位 raise NotImplementedError 保证语法完整、可直接 import。
"""

import asyncio
import os
import socket
from dataclasses import dataclass
from typing import Protocol
from urllib.parse import urlparse


class ReadinessProbe(Protocol):
    """就绪探测端口（单元 5）：check() 抛异常 = 依赖不可用，返回 = 可用。"""

    def ping(self) -> None:
        # [填空 1] 端口声明（单元 5 简单案例）——只需签名，不需要实现体
        pass


@dataclass(frozen=True)
class HealthResponse:
    """健康响应值对象（单元 5）：status + body。"""

    # [填空 2] 两个字段：status: int / body: dict[str, str]（单元 5 简单案例）
    status_code: int
    body: dict[str, str]


class HealthService:
    """健康契约实现（单元 5 中等案例）。"""

    def __init__(self, probe: ReadinessProbe) -> None:
        # [填空 3] 存下 probe（注入：测试 Spy、生产真探）
        self.probe = probe

    def liveness(self) -> HealthResponse:
        # [填空 4] 返回 200 {"status": "ok"}——【不调 probe！】
        #           提示：live 是常量（测试 1 靠 SpyProbe.calls==0 断言）
        return HealthResponse(200,{"status": "ok"})

    def readiness(self) -> HealthResponse:
        # [填空 5] 真探：try: probe.check() → 200 ready
        #            except Exception → 503 not_ready（脱敏！异常详情只进日志）
        #           提示：单元 5 中等案例 + 测试 2/3
        try:
            self.probe.ping()
            return HealthResponse(200,{"status": "ready"})
        except Exception:
            return HealthResponse(503,{"status": "not_ready"})


class DatabaseUrlTcpProbe:
    """Probe DATABASE_URL ?????????? HealthService ???"""

    def __init__(self, *, timeout_s: float = 1.0) -> None:
        self._timeout_s = timeout_s

    def ping(self) -> None:
        database_url = os.environ.get("DATABASE_URL")
        if not database_url:
            raise RuntimeError("DATABASE_URL is not configured")
        parsed = urlparse(database_url)
        if not parsed.hostname:
            raise RuntimeError("DATABASE_URL has no hostname")
        with socket.create_connection(
            (parsed.hostname, parsed.port or 5432),
            timeout=self._timeout_s,
        ):
            pass


@dataclass
class ShutdownState:
    """关闭状态机（单元 9 简单案例）——注意可变（不是 frozen）。"""

    accepting: bool = True
    closed: bool = False

    def begin(self) -> None:
        # [填空 6] accepting = False（第一步：挂"暂停营业"牌）
        self.accepting = False


async def shutdown(worker: object, state: ShutdownState) -> None:
    """三步行退场（单元 9 中等案例）：begin → close → closed。"""
    # [填空 7] state.begin() → await worker.close() → state.closed = True
    #           顺序不能乱（先 closed 再 close = 假关闭）
    state.begin()
    await worker.close()
    state.closed = True


async def bounded_shutdown(
    worker: object, state: ShutdownState, timeout_s: float
) -> None:
    """带超时的关闭（单元 9 困难案例）：asyncio.timeout + finally 兜底。"""
    state.begin()
    try:
        # [填空 8] async with asyncio.timeout(timeout_s): await worker.close()
        #           超时 → TimeoutError 冒泡（失败信号，不静默）
        async with asyncio.timeout(timeout_s):
            await worker.close()

    finally:
        # [填空 9] state.closed = True（无论成败，状态落地）
        state.closed = True


class SpyProbe:
    """测试替身（单元 5 困难案例）：calls 计数 + error 注入。"""

    def __init__(self, error: Exception | None = None) -> None:
        self.calls = 0
        self.error = error

    def ping(self) -> None:
        # [填空 10] calls += 1；error 非 None 则 raise
        #           提示：单元 5 困难案例——测试 1（0 次调用）和测试 3（脱敏）都靠它
        self.calls+=1
        if self.error is not None:
            raise self.error

