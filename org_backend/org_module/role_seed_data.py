"""
按组织架构（部门管理）预置角色：菜单与权限与职责对应。
部门树：总公司 → 研发中心（前端/后端/测试组）、市场营销部、人力资源部、财务部
"""
from .models import (
    SysMenu, SysPermission, SysRole, SysRoleMenuRelation, SysRolePermissionRelation,
    SysUserRoleRelation,
)

# menus: 'all' | 菜单 path 列表（自动包含上级目录）
# permissions: 'all' | 权限编码列表
DEPT_ROLES = [
    {
        'role_code': 'super_admin',
        'role_name': '超级管理员',
        'description': '系统最高权限，管理全部组织、用户与系统配置',
        'sort_order': 0,
        'menus': 'all',
        'permissions': 'all',
    },
    {
        'role_code': 'hq_manager',
        'role_name': '总部管理',
        'description': '总公司层级：维护全公司部门架构，查看用户与操作审计',
        'sort_order': 5,
        'menus': ['dashboard', 'system/department', 'system/user', 'system/log'],
        'permissions': [
            'dept:view', 'dept:add', 'dept:edit',
            'user:view', 'log:view', 'log:export',
        ],
    },
    {
        'role_code': 'dept_manager',
        'role_name': '部门负责人',
        'description': '业务部门负责人：查看组织架构、调配本部门成员、审批加入申请',
        'sort_order': 10,
        'menus': ['dashboard', 'system/department', 'system/user'],
        'permissions': [
            'dept:view', 'dept:member:edit', 'dept:join:approve',
            'user:view', 'user:edit',
        ],
    },
    {
        'role_code': 'hr_admin',
        'role_name': '人力资源管理员',
        'description': '人力资源部：组织架构、用户账号与角色查看/维护',
        'sort_order': 20,
        'menus': ['dashboard', 'system/department', 'system/user', 'system/role', 'system/log'],
        'permissions': [
            'dept:view', 'dept:add', 'dept:edit', 'dept:member:edit', 'dept:admin:edit', 'dept:join:approve',
            'user:view', 'user:add', 'user:edit', 'user:import', 'user:export',
            'role:view', 'role:assign', 'log:view',
        ],
    },
    {
        'role_code': 'finance_admin',
        'role_name': '财务管理员',
        'description': '财务部：系统运行参数与操作日志查看',
        'sort_order': 30,
        'menus': ['dashboard', 'system/config', 'system/log'],
        'permissions': ['config:view', 'config:edit', 'log:view', 'log:export'],
    },
    {
        'role_code': 'market_staff',
        'role_name': '市场人员',
        'description': '市场营销部：查看组织与用户基础信息',
        'sort_order': 40,
        'menus': ['dashboard', 'system/department', 'system/user'],
        'permissions': ['dept:view', 'user:view'],
    },
    {
        'role_code': 'data_analyst',
        'role_name': '数据分析员',
        'description': 'NL2SQL 自然语言查数：查询、历史、数据源与模型',
        'sort_order': 42,
        'menus': [
            'dashboard', 'nl2sql/query', 'nl2sql/history',
            'nl2sql/datasource', 'nl2sql/model',
        ],
        'permissions': [
            'nl2sql:view', 'nl2sql:run', 'nl2sql:export',
            'nl2sql:model', 'nl2sql:ds',
        ],
    },
    {
        'role_code': 'rd_staff',
        'role_name': '研发人员',
        'description': '研发中心及下属小组（前端/后端/测试）：个人中心，可申请加入部门',
        'sort_order': 50,
        'menus': [],
        'permissions': ['dept:join:apply'],
    },
    {
        'role_code': 'employee',
        'role_name': '普通员工',
        'description': '各业务部门基层员工：个人中心，可申请加入部门',
        'sort_order': 55,
        'menus': [],
        'permissions': ['dept:join:apply'],
    },
]

# 已废弃的角色编码（同步时迁移用户后删除）
LEGACY_USER_ROLE_CODE = 'user'

# 内置角色，不可删除
PROTECTED_ROLE_CODES = frozenset({'super_admin', 'employee'})

# 拥有仪表盘的角色（与菜单 dashboard 一致）
DASHBOARD_ROLE_CODES = frozenset({
    'super_admin', 'hq_manager', 'dept_manager', 'hr_admin', 'finance_admin', 'market_staff',
    'data_analyst',
})


def resolve_menu_ids(paths: list[str]) -> set[int]:
    """根据菜单 path 解析 ID，并自动包含上级目录（如 system、仪表盘）。"""
    result: set[int] = set()
    for path in paths:
        menu = SysMenu.objects.filter(path=path).order_by('menu_type').first()
        if not menu:
            continue
        node = menu
        while node:
            result.add(node.id)
            node = node.parent if node.parent_id else None
    return result


def sync_role_definitions():
    """创建/更新角色定义并同步菜单、权限关联。"""
    for spec in DEPT_ROLES:
        role, _ = SysRole.objects.update_or_create(
            role_code=spec['role_code'],
            defaults={
                'role_name': spec['role_name'],
                'description': spec['description'],
                'status': 1,
                'sort_order': spec['sort_order'],
            },
        )
        _sync_role_menus_perms(role, spec)

    retire_legacy_user_role()


def retire_legacy_user_role():
    """将仍绑定「user」角色的账号迁到 employee，并删除重复角色。"""
    legacy = SysRole.objects.filter(role_code=LEGACY_USER_ROLE_CODE).first()
    employee = SysRole.objects.filter(role_code='employee').first()
    if not legacy:
        return
    if employee:
        for rel in SysUserRoleRelation.objects.filter(role=legacy):
            if not SysUserRoleRelation.objects.filter(user=rel.user, role=employee).exists():
                SysUserRoleRelation.objects.create(user=rel.user, role=employee)
            rel.delete()
    SysRoleMenuRelation.objects.filter(role=legacy).delete()
    SysRolePermissionRelation.objects.filter(role=legacy).delete()
    legacy.delete()


def _sync_role_menus_perms(role: SysRole, spec: dict):
    SysRoleMenuRelation.objects.filter(role=role).delete()
    SysRolePermissionRelation.objects.filter(role=role).delete()

    menus = spec.get('menus')
    if menus == 'all':
        menu_ids = set(SysMenu.objects.values_list('id', flat=True))
    else:
        menu_ids = resolve_menu_ids(menus or [])

    for mid in menu_ids:
        SysRoleMenuRelation.objects.get_or_create(role=role, menu_id=mid)

    perms = spec.get('permissions')
    if perms == 'all':
        perm_qs = SysPermission.objects.all()
    else:
        perm_qs = SysPermission.objects.filter(permission_code__in=(perms or []))

    for p in perm_qs:
        SysRolePermissionRelation.objects.get_or_create(role=role, permission=p)
