"""接口级权限校验（与角色-权限关联表一致）。"""
from .models import SysPermission
from .menu_utils import is_super_admin_user

# 拥有父权限时，视同具备下列子权限（向后兼容 dept:edit 全量管理能力）
PERMISSION_IMPLIES: dict[str, list[str]] = {
    'dept:edit': ['dept:member:edit', 'dept:admin:edit', 'dept:join:approve'],
}


def _direct_has_permission(user_id: int, permission_code: str) -> bool:
    return SysPermission.objects.filter(
        permission_code=permission_code,
        status=1,
        sysrolepermissionrelation__role__sysuserrolerelation__user_id=user_id,
        sysrolepermissionrelation__role__status=1,
    ).exists()


def user_has_permission(user_id: int, permission_code: str) -> bool:
    if not user_id or not permission_code:
        return False
    if is_super_admin_user(user_id):
        return True
    if _direct_has_permission(user_id, permission_code):
        return True
    for parent_code, implied in PERMISSION_IMPLIES.items():
        if permission_code in implied and _direct_has_permission(user_id, parent_code):
            return True
    return False


def user_has_any_permission(user_id: int, *permission_codes: str) -> bool:
    return any(user_has_permission(user_id, code) for code in permission_codes if code)
