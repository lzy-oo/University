"""用户数据范围：与部门范围一致，非组织管理员仅可查看/维护本部门及下级用户。"""
from .dept_scope_util import has_full_dept_access, managed_dept_ids_for_user
from .menu_utils import is_super_admin_user
from .models import SysUser
from .permissions_util import user_has_permission


def has_full_user_access(user_id: int) -> bool:
    """总部/人力等可查看全公司用户（与 dept:edit 解耦，不因部门编辑权放开用户范围）。"""
    if not user_id:
        return False
    if is_super_admin_user(user_id):
        return True
    # dept:add|delete 仍视为组织级管理员，可查看全公司用户（如总部管理仅有 user:view）
    if has_full_dept_access(user_id):
        return True
    if user_has_permission(user_id, 'user:add'):
        return True
    if user_has_permission(user_id, 'user:delete'):
        return True
    if user_has_permission(user_id, 'user:import'):
        return True
    if user_has_permission(user_id, 'user:export'):
        return True
    return False


def scoped_user_dept_ids(user_id: int) -> set[int] | None:
    """None 表示可访问全公司用户；否则仅 department_id 落在集合内的用户。"""
    if has_full_user_access(user_id):
        return None
    return managed_dept_ids_for_user(user_id)


def is_user_in_scope(user: SysUser, scope_dept_ids: set[int] | None) -> bool:
    if scope_dept_ids is None:
        return True
    if not user.department_id:
        return False
    return user.department_id in scope_dept_ids


def scoped_usernames_for_operator(user_id: int) -> set[str] | None:
    """None 表示可看全公司用户相关日志/统计。"""
    scope_ids = scoped_user_dept_ids(user_id)
    if scope_ids is None:
        return None
    return set(
        SysUser.objects.filter(department_id__in=scope_ids).values_list('username', flat=True)
    )
