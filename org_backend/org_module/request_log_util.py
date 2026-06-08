"""操作日志请求参数脱敏。"""
import re

_AUTH_PATH_PREFIXES = (
    '/api/user/login',
    '/api/user/register',
    '/api/user/update-password',
    '/api/user/force-change-password',
    '/api/user/reset-password',
)

_SENSITIVE_KEY_RE = re.compile(
    r'(password|old_?password|new_?password|password_hash|token|refresh)',
    re.I,
)


def safe_request_params(request) -> str:
    path = getattr(request, 'path', '') or ''
    for prefix in _AUTH_PATH_PREFIXES:
        if path.startswith(prefix):
            return '[敏感操作，参数已脱敏]'
    if not hasattr(request, 'data'):
        return ''
    try:
        data = request.data
        if isinstance(data, dict):
            redacted = {
                k: '[已脱敏]' if _SENSITIVE_KEY_RE.search(str(k)) else v
                for k, v in data.items()
            }
            return str(redacted)[:2000]
    except Exception:
        pass
    raw = str(getattr(request, 'data', ''))[:2000]
    if _SENSITIVE_KEY_RE.search(raw):
        return '[含敏感字段，已脱敏]'
    return raw
