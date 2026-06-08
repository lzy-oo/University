"""部门负责人候选与归属校验。"""
from .models import SysDepartment, SysUser


def _display_name(user: SysUser) -> str:
    return (user.real_name or user.nickname or user.username).strip()


def leader_allowed_department_ids(dept: SysDepartment | None, parent: SysDepartment | None = None) -> set[int]:
    """负责人须属于本部门或直属上级部门。"""
    allowed: set[int] = set()
    if dept:
        allowed.add(dept.id)
        if dept.parent_id:
            allowed.add(dept.parent_id)
    elif parent:
        allowed.add(parent.id)
    return allowed


def get_leader_candidates(dept: SysDepartment | None = None, parent: SysDepartment | None = None):
    allowed = leader_allowed_department_ids(dept, parent)
    if not allowed:
        return SysUser.objects.none()
    return (
        SysUser.objects.filter(status=1, department_id__in=allowed)
        .select_related('department')
        .order_by('real_name', 'nickname', 'username')
    )


def validate_leader_for_department(leader_user: SysUser | None, dept: SysDepartment | None, parent: SysDepartment | None = None):
    if not leader_user:
        return None
    if leader_user.status != 1:
        return '负责人账号已禁用'
    allowed = leader_allowed_department_ids(dept, parent)
    if not allowed:
        return '请先选择上级部门后再指定负责人'
    if leader_user.department_id not in allowed:
        return '负责人须为本部门或直属上级部门的成员'
    return None
