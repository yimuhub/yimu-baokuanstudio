# SPDX-License-Identifier: BUSL-1.1
"""分布式状态与滑动窗口限流适配器（Redis / 内存双模 · V15.12.0）。

- 当配置 `YIMU_REDIS_URL` 且安装 `redis` 客户端时，通过 Redis Sorted Set 实现
  多 Worker 共享的精确滑动窗口限流与跨进程键值共享；
- 未配置 `YIMU_REDIS_URL` 时自动运行在本机线程安全内存模式，保持单机开箱即用。
"""
from __future__ import annotations

import os
import threading
import time
import uuid
from typing import Any

_LOCAL_LOCK = threading.Lock()
_LOCAL_KV: dict[str, tuple[str, float]] = {}
_REDIS_CLIENT: Any = None
_REDIS_URL_USED = ""


def redis_url() -> str:
    return (os.environ.get("YIMU_REDIS_URL") or "").strip()


def _get_redis():
    global _REDIS_CLIENT, _REDIS_URL_USED
    url = redis_url()
    if not url:
        return None
    if _REDIS_CLIENT is not None and _REDIS_URL_USED == url:
        return _REDIS_CLIENT
    try:
        import redis  # type: ignore[import-not-found]
        client = redis.from_url(url, decode_responses=True, socket_timeout=1.5)
        client.ping()
        _REDIS_CLIENT = client
        _REDIS_URL_USED = url
        return _REDIS_CLIENT
    except Exception:
        return None


def backend_info() -> dict[str, Any]:
    url = redis_url()
    client = _get_redis() if url else None
    return {
        "mode": "redis" if client is not None else "memory",
        "redis_configured": bool(url),
        "redis_connected": client is not None,
    }


def check_sliding_window(key: str, limit: int, weight: int = 1, window_sec: int = 60) -> tuple[bool, float]:
    """分布式 60s 滑动窗口限流检查。仅在 Redis 可用时跨 Worker 生效；返回 (allowed, retry_after)。"""
    client = _get_redis()
    if client is None or limit <= 0:
        return True, 0.0
    now = time.time()
    cutoff = now - float(window_sec)
    rkey = f"yimu:rl:{key}"
    try:
        pipe = client.pipeline()
        pipe.zremrangebyscore(rkey, 0, cutoff)
        pipe.zrange(rkey, 0, -1, withscores=True)
        _, entries = pipe.execute()
        cur_sum = 0
        oldest = now
        for member, score in (entries or []):
            oldest = min(oldest, float(score))
            try:
                cur_sum += int(str(member).rsplit(":", 1)[0])
            except Exception:
                cur_sum += 1
        if cur_sum + max(0, int(weight)) > limit:
            retry_after = max(1.0, float(window_sec) - (now - oldest))
            return False, retry_after
        token_member = f"{max(0, int(weight))}:{uuid.uuid4().hex[:10]}"
        pipe2 = client.pipeline()
        pipe2.zadd(rkey, {token_member: now})
        pipe2.expire(rkey, int(window_sec) + 5)
        pipe2.execute()
        return True, 0.0
    except Exception:
        return True, 0.0


def set_state(key: str, value: str, ttl_sec: int = 3600) -> bool:
    client = _get_redis()
    if client is not None:
        try:
            client.setex(f"yimu:st:{key}", max(1, int(ttl_sec)), str(value))
            return True
        except Exception:
            pass
    exp = time.time() + max(1, int(ttl_sec))
    with _LOCAL_LOCK:
        _LOCAL_KV[key] = (str(value), exp)
    return True


def get_state(key: str) -> str | None:
    client = _get_redis()
    if client is not None:
        try:
            val = client.get(f"yimu:st:{key}")
            if val is not None:
                return str(val)
        except Exception:
            pass
    with _LOCAL_LOCK:
        item = _LOCAL_KV.get(key)
        if not item:
            return None
        val, exp = item
        if time.time() > exp:
            _LOCAL_KV.pop(key, None)
            return None
        return val
