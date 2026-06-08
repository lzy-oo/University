"""JWT 版本号：改密后递增以使旧 token 失效。"""
from .models import SysUser


def bump_token_version(user: SysUser) -> int:
    """递增版本并保存用户当前内存中的全部字段。"""
    user.token_version = int(getattr(user, 'token_version', 0) or 0) + 1
    user.save()
    return user.token_version
