"""默认密码模板：批量导入留空时按配置生成，并标记须首次改密。"""
import re

from .models import SysConfig

# 支持占位符：{username}、{nickname}、{phone_last4}
_PLACEHOLDER_RE = re.compile(r'\{(\w+)\}')
_ALLOWED_KEYS = frozenset({'username', 'nickname', 'phone_last4'})

FALLBACK_PASSWORD = '123456'


def validate_password_strength(password: str) -> str | None:
    if len(password) < 6:
        return '密码长度不能少于6位'
    if not re.search(r'[A-Za-z]', password):
        return '密码必须包含字母'
    if not re.search(r'\d', password):
        return '密码必须包含数字'
    return None


def get_default_password_template() -> str | None:
    """配置启用且非空时返回模板字符串，否则 None。"""
    row = SysConfig.objects.filter(config_key='default_password', status=1).first()
    if not row:
        return None
    val = (row.config_value or '').strip()
    return val or None


def _phone_last4(telephone: str) -> str:
    digits = re.sub(r'\D', '', telephone or '')
    if len(digits) >= 4:
        return digits[-4:]
    return digits or '0000'


def resolve_password_from_template(
    template: str,
    *,
    username: str,
    nickname: str = '',
    telephone: str = '',
) -> str:
    """将模板中的占位符替换为当前行用户信息。"""
    mapping = {
        'username': username,
        'nickname': (nickname or username)[:64],
        'phone_last4': _phone_last4(telephone),
    }

    def repl(match: re.Match) -> str:
        key = match.group(1)
        if key not in _ALLOWED_KEYS:
            return match.group(0)
        return mapping[key]

    return _PLACEHOLDER_RE.sub(repl, template)


def resolve_import_default_password(
    *,
    username: str,
    nickname: str = '',
    telephone: str = '',
) -> tuple[str, bool]:
    """
    新建用户未指定密码时（批量导入留空 / 手工新增留空）：按系统配置生成密码。
    返回 (明文密码, 是否须首次登录改密)。
    配置未启用时用固定 123456，不强制改密。
    """
    template = get_default_password_template()
    if not template:
        return FALLBACK_PASSWORD, False
    password = resolve_password_from_template(
        template, username=username, nickname=nickname, telephone=telephone,
    )
    return password, True
