"""Optional Redis cache helper.

Redis is a *soft* dependency: if ``REDIS_URL`` is unset or unreachable, every call
degrades gracefully (returns ``None`` / reports ``disabled``) instead of failing the
request. This keeps local/test runs zero-infrastructure while supporting Redis in prod.
"""

from __future__ import annotations

from functools import lru_cache

from app.core.config import get_settings
from app.core.logging import get_logger

log = get_logger("cache")

try:
    import redis as _redis  # type: ignore[import-untyped]
except ImportError:  # pragma: no cover
    _redis = None


@lru_cache
def _client():
    settings = get_settings()
    if not settings.redis_url or _redis is None:
        return None
    try:
        client = _redis.Redis.from_url(settings.redis_url, decode_responses=True)
        client.ping()
        return client
    except Exception as exc:  # noqa: BLE001 — cache must never break the app
        log.warning("redis_unavailable", error=str(exc))
        return None


def cache_status() -> str:
    settings = get_settings()
    if not settings.redis_url:
        return "disabled"
    return "ok" if _client() is not None else "unreachable"
