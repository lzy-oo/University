"""角色分配（菜单/权限/用户）安全校验。"""
from rest_framework.response import Response

from .menu_utils import allowed_menu_ids_for_user, is_super_admin_user
from .models import SysPermission, SysRole
from .permissions_util import user_has_permission

# 非超管禁止通过 API 修改成员/权限/菜单的角色
MUTATION_LOCKED_ROLE_CODES = frozenset({'super_admin'})


def deny_locked_role_write(request, role: SysRole):
    """内置超级管理员角色仅超管可改。"""
    uid = getattr(request.user, 'id', None)
    if role.role_code in MUTATION_LOCKED_ROLE_CODES and not is_super_admin_user(uid):
        return Response({'code': 403, 'message': '无权修改内置超级管理员角色'}, status=403)
    return None


def deny_excess_permissions(operator_id: int, perm_ids: list[int]):
    """操作者只能分配自身已拥有的权限（超管除外）。"""
    if is_super_admin_user(operator_id):
        return None
    perms = SysPermission.objects.filter(id__in=perm_ids, status=1).only('id', 'permission_code')
    for perm in perms:
        if not user_has_permission(operator_id, perm.permission_code):
            return Response({
                'code': 403,
                'message': f'无权分配权限「{perm.permission_code}」',
            }, status=403)
    return None


def deny_excess_menus(operator_id: int, menu_ids: list[int]):
    """操作者只能分配自身可访问的菜单（超管除外）。"""
    if is_super_admin_user(operator_id):
        return None
    allowed = allowed_menu_ids_for_user(operator_id)
    excess = set(menu_ids) - allowed
    if excess:
        return Response({'code': 403, 'message': '无权分配超出自身菜单范围的菜单项'}, status=403)
    return None
