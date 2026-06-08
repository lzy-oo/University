"""初始化默认菜单、超级管理员角色及 admin 用户关联。"""
from django.core.management.base import BaseCommand
from django.contrib.auth.hashers import make_password
from org_module.models import (
    SysUser, SysRole, SysMenu, SysPermission,
    SysUserRoleRelation, SysRoleMenuRelation, SysRolePermissionRelation,
    SysDepartment,
)

DEFAULT_MENUS = [
    {
        'menu_name': '仪表盘', 'path': 'dashboard', 'component': 'dashboard/Dashboard',
        'icon': 'Odometer', 'menu_type': 0, 'permission': '', 'sort_order': 0,
    },
    {
        'menu_name': '系统管理', 'path': 'system', 'component': '', 'icon': 'Setting',
        'menu_type': 0, 'sort_order': 1,
        'children': [
            {'menu_name': '用户管理', 'path': 'system/user', 'component': 'system/user/UserList', 'icon': 'User', 'menu_type': 1, 'permission': 'user:view', 'sort_order': 1},
            {'menu_name': '角色管理', 'path': 'system/role', 'component': 'system/role/RoleList', 'icon': 'UserFilled', 'menu_type': 1, 'permission': 'role:view', 'sort_order': 2},
            {'menu_name': '菜单管理', 'path': 'system/menu', 'component': 'system/menu/MenuTree', 'icon': 'Menu', 'menu_type': 1, 'permission': 'menu:view', 'sort_order': 3},
            {'menu_name': '权限管理', 'path': 'system/permission', 'component': 'system/permission/PermissionList', 'icon': 'Lock', 'menu_type': 1, 'permission': 'permission:view', 'sort_order': 4},
            {'menu_name': '部门管理', 'path': 'system/department', 'component': 'system/department/DeptTree', 'icon': 'OfficeBuilding', 'menu_type': 1, 'permission': 'dept:view', 'sort_order': 5},
            {'menu_name': '操作日志', 'path': 'system/log', 'component': 'system/log/LogList', 'icon': 'Document', 'menu_type': 1, 'permission': 'log:view', 'sort_order': 6},
            {'menu_name': '系统配置', 'path': 'system/config', 'component': 'system/config/ConfigList', 'icon': 'Tools', 'menu_type': 1, 'permission': 'config:view', 'sort_order': 7},
            {'menu_name': '字典管理', 'path': 'system/dict', 'component': 'system/dict/DictManage', 'icon': 'Collection', 'menu_type': 1, 'permission': 'dict:view', 'sort_order': 8},
        ],
    },
]

def _load_default_permissions():
    from org_module.permission_seed_util import flatten_permission_labels
    return flatten_permission_labels()


DEFAULT_PERMISSIONS = _load_default_permissions()


class Command(BaseCommand):
    help = '初始化默认菜单、角色、权限及 admin 关联'

    def handle(self, *args, **options):
        admin, _ = SysUser.objects.get_or_create(
            username='管理员',
            defaults={
                'nickname': '超级管理员',
                'real_name': '系统管理员',
                'password_hash': make_password('admin123'),
                'email': 'admin@example.com',
                'is_superuser': True,
                'status': 1,
            },
        )
        admin.nickname = '超级管理员'
        admin.real_name = '系统管理员'
        admin.is_superuser = True
        admin.status = 1
        admin.save(update_fields=['nickname', 'real_name', 'is_superuser', 'status'])

        role, _ = SysRole.objects.get_or_create(
            role_code='super_admin',
            defaults={'role_name': '超级管理员', 'description': '拥有全部权限', 'status': 1, 'sort_order': 0},
        )
        SysUserRoleRelation.objects.get_or_create(user=admin, role=role)

        from org_module.permission_seed_util import sync_permission_tree
        sync_permission_tree()
        perms = list(SysPermission.objects.all())
        for p in perms:
            SysRolePermissionRelation.objects.get_or_create(role=role, permission=p)

        if SysMenu.objects.exists():
            from org_module.menu_seed_util import ensure_dashboard_directory
            ensure_dashboard_directory()
            self.stdout.write(self.style.WARNING('菜单已存在：已校准「仪表盘」顶级目录（与系统管理同级）'))
        else:
            menu_ids = []
            for item in DEFAULT_MENUS:
                menu_ids.extend(self._create_menu_tree(item.copy()))
            for mid in menu_ids:
                SysRoleMenuRelation.objects.get_or_create(role=role, menu_id=mid)
            self.stdout.write(self.style.SUCCESS(f'已创建 {len(menu_ids)} 个菜单'))

        self.stdout.write(self.style.SUCCESS('初始化完成：用户名「管理员」/ 密码 admin123，角色 super_admin'))
        self.stdout.write('建议继续执行: python manage.py sync_demo_data  （对齐部门树与演示用户）')

    def _create_menu_tree(self, data, parent=None):
        children_data = data.pop('children', [])
        menu = SysMenu.objects.create(
            parent=parent,
            menu_name=data['menu_name'],
            path=data.get('path', ''),
            component=data.get('component', ''),
            icon=data.get('icon', ''),
            menu_type=data.get('menu_type', 0),
            permission=data.get('permission', ''),
            visible=1,
            status=1,
            sort_order=data.get('sort_order', 0),
        )
        ids = [menu.id]
        for child in children_data:
            ids.extend(self._create_menu_tree(child.copy(), parent=menu))
        return ids
