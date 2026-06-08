"""部门成员归属与负责人联动。"""
from django.utils import timezone

from .models import (
    SysDepartment,
    SysDepartmentAdmin,
    SysDepartmentJoinRequest,
    SysRole,
    SysUser,
    SysUserRoleRelation,
)


PROTECTED_USERNAMES = frozenset({'admin', '管理员'})


def is_protected_user(user: SysUser) -> bool:
    if user.is_superuser or user.username in PROTECTED_USERNAMES:
        return True
    super_role_ids = SysRole.objects.filter(role_code='super_admin').values_list('id', flat=True)
    if super_role_ids and SysUserRoleRelation.objects.filter(user=user, role_id__in=super_role_ids).exists():
        return True
    return False


def clear_leader_if_needed(dept: SysDepartment, user_id: int) -> None:
    if dept.leader_user_id == user_id:
        dept.leader_user = None
        dept.save(update_fields=['leader_user_id'])


def user_role_payload(user: SysUser) -> list[dict]:
    roles = SysRole.objects.filter(sysuserrolerelation__user=user).order_by('sort_order')
    return [{'id': r.id, 'role_name': r.role_name, 'role_code': r.role_code} for r in roles]


def serialize_dept_member(user: SysUser, *, operator_id: int | None = None) -> dict:
    from .menu_utils import is_super_admin_user

    payload = {
        'id': user.id,
        'username': user.username,
        'nickname': user.nickname,
        'real_name': user.real_name,
        'telephone': user.telephone,
        'email': user.email,
        'status': user.status,
        'roles': user_role_payload(user),
    }
    if operator_id and is_super_admin_user(operator_id):
        payload['is_superuser'] = user.is_superuser
    return payload


def assign_users_to_department(dept: SysDepartment, user_ids: list[int]) -> None:
    users = list(SysUser.objects.filter(id__in=user_ids, status=1))
    if len(users) != len(set(user_ids)):
        raise ValueError('存在无效或已禁用的用户')
    for user in users:
        if is_protected_user(user):
            raise ValueError(f'用户「{user.username}」受保护，不可调整部门')
        if user.department_id and user.department_id != dept.id:
            old = user.department
            if old:
                clear_leader_if_needed(old, user.id)
        user.department = dept
        user.save(update_fields=['department_id'])


def remove_user_from_department(dept: SysDepartment, user_id: int) -> None:
    user = SysUser.objects.filter(id=user_id, department=dept).first()
    if not user:
        raise ValueError('用户不在该部门')
    if is_protected_user(user):
        raise ValueError('受保护用户不可移出部门')
    clear_leader_if_needed(dept, user.id)
    SysDepartmentAdmin.objects.filter(department=dept, user=user).delete()
    user.department = None
    user.save(update_fields=['department_id'])


def approve_join_request(req: SysDepartmentJoinRequest, handler: SysUser, remark: str = '') -> None:
    user = req.user
    dept = req.department
    if req.status != SysDepartmentJoinRequest.STATUS_PENDING:
        raise ValueError('申请已处理')
    if user.department_id and user.department_id != dept.id:
        raise ValueError('申请人已有部门，请先移出后再审批')
    if is_protected_user(user):
        raise ValueError('受保护用户不可通过申请变更部门')
    user.department = dept
    user.save(update_fields=['department_id'])
    req.status = SysDepartmentJoinRequest.STATUS_APPROVED
    req.remark = remark or req.remark
    req.handler = handler
    req.handle_time = timezone.now()
    req.save(update_fields=['status', 'remark', 'handler_id', 'handle_time'])


def reject_join_request(req: SysDepartmentJoinRequest, handler: SysUser, remark: str = '') -> None:
    if req.status != SysDepartmentJoinRequest.STATUS_PENDING:
        raise ValueError('申请已处理')
    req.status = SysDepartmentJoinRequest.STATUS_REJECTED
    req.remark = remark
    req.handler = handler
    req.handle_time = timezone.now()
    req.save(update_fields=['status', 'remark', 'handler_id', 'handle_time'])
