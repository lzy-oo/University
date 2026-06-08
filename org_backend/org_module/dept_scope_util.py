"""部门数据范围：非组织管理员仅可管理负责/任职/任管理员部门及其下级。"""
from .menu_utils import is_super_admin_user
from .models import SysDepartment, SysDepartmentAdmin, SysUser
from .permissions_util import user_has_permission


def has_full_dept_access(user_id: int) -> bool:
    """总部/人力等可维护全组织树的角色（dept:add|delete；dept:edit 仅范围内生效）。"""
    if not user_id:
        return False
    if is_super_admin_user(user_id):
        return True
    if user_has_permission(user_id, 'dept:add'):
        return True
    if user_has_permission(user_id, 'dept:delete'):
        return True
    return False


def _managed_root_ids(user: SysUser) -> set[int]:
    roots: set[int] = set()
    roots.update(
        SysDepartment.objects.filter(leader_user_id=user.id).values_list('id', flat=True)
    )
    roots.update(
        SysDepartmentAdmin.objects.filter(user_id=user.id).values_list('department_id', flat=True)
    )
    if user.department_id:
        roots.add(user.department_id)
    return roots


def collect_descendant_ids(root_ids: set[int]) -> set[int]:
    """根部门及其全部下级。"""
    if not root_ids:
        return set()
    all_ids = set(root_ids)
    queue = list(root_ids)
    while queue:
        parent_id = queue.pop()
        for child_id in SysDepartment.objects.filter(parent_id=parent_id).values_list('id', flat=True):
            if child_id not in all_ids:
                all_ids.add(child_id)
                queue.append(child_id)
    return all_ids


def managed_dept_ids_for_user(user_id: int) -> set[int] | None:
    """
    返回用户可管理的部门 ID 集合。
    None 表示全量访问（超管 / dept:add|delete）。
    """
    if has_full_dept_access(user_id):
        return None
    user = SysUser.objects.filter(id=user_id).only('id', 'department_id').first()
    if not user:
        return set()
    roots = _managed_root_ids(user)
    return collect_descendant_ids(roots)


def is_dept_in_scope(dept_id: int, scope_ids: set[int] | None) -> bool:
    if scope_ids is None:
        return True
    return dept_id in scope_ids


def tree_roots_in_scope(departments: list[SysDepartment], scope_ids: set[int]) -> list[SysDepartment]:
    """在范围内将「上级不在范围内」的节点提升为树顶。"""
    scoped = [d for d in departments if d.id in scope_ids]
    return [
        d for d in scoped
        if d.parent_id is None or d.parent_id not in scope_ids
    ]
