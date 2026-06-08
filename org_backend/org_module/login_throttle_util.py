"""登录失败限流（基于 Django cache）。"""
from django.core.cache import cache

_FAIL_WINDOW_SEC = 300
_MAX_FAILS = 10
_LOCKOUT_SEC = 900


def _fail_key(ip: str, username: str) -> str:
    return f'login_fail:{ip}:{username}'


def _lock_key(ip: str, username: str) -> str:
    return f'login_lock:{ip}:{username}'


def check_login_allowed(ip: str, username: str) -> str | None:
    """被锁定时返回提示文案，否则 None。"""
    if cache.get(_lock_key(ip, username)):
        return '登录尝试过多，请 15 分钟后再试'
    return None


def record_login_failure(ip: str, username: str) -> None:
    key = _fail_key(ip, username)
    count = int(cache.get(key, 0)) + 1
    cache.set(key, count, _FAIL_WINDOW_SEC)
    if count >= _MAX_FAILS:
        cache.set(_lock_key(ip, username), 1, _LOCKOUT_SEC)
        cache.delete(key)


def clear_login_attempts(ip: str, username: str) -> None:
    cache.delete(_fail_key(ip, username))
    cache.delete(_lock_key(ip, username))
