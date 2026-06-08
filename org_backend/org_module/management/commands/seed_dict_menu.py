"""为已有系统补充字典管理菜单与权限（菜单已存在时跳过）。"""
from django.core.management.base import BaseCommand
from org_module.models import (
    SysMenu, SysPermission, SysRole, SysRoleMenuRelation, SysRolePermissionRelation,
)
from org_module.management.commands.seed_init import DEFAULT_PERMISSIONS

DICT_PERMS = [
    ('字典查看', 'dict:view'),
    ('字典新增', 'dict:add'),
    ('字典编辑', 'dict:edit'),
    ('字典删除', 'dict:delete'),
]

DICT_MENU = {
    'menu_name': '字典管理',
    'path': 'system/dict',
    'component': 'system/dict/DictManage',
    'icon': 'Collection',
    'menu_type': 1,
    'permission': 'dict:view',
    'sort_order': 8,
}


class Command(BaseCommand):
    help = '补充字典管理菜单与权限（适用于已初始化过的环境）'

    def handle(self, *args, **options):
        system = SysMenu.objects.filter(menu_name='系统管理', parent__isnull=True).first()
        if not system:
            self.stdout.write(self.style.ERROR('未找到「系统管理」菜单，请先执行 seed_init'))
            return

        from org_module.permission_seed_util import sync_permission_tree
        sync_permission_tree()
        perms = []
        for _name, code in DICT_PERMS:
            p = SysPermission.objects.filter(permission_code=code).first()
            if p:
                perms.append(p)

        menu = SysMenu.objects.filter(path='system/dict').first()
        if not menu:
            menu = SysMenu.objects.create(
                parent=system,
                menu_name=DICT_MENU['menu_name'],
                path=DICT_MENU['path'],
                component=DICT_MENU['component'],
                icon=DICT_MENU['icon'],
                menu_type=DICT_MENU['menu_type'],
                permission=DICT_MENU['permission'],
                sort_order=DICT_MENU['sort_order'],
                visible=1,
                status=1,
            )
            self.stdout.write(self.style.SUCCESS('已创建字典管理菜单'))
        else:
            self.stdout.write(self.style.WARNING('字典管理菜单已存在'))

        role = SysRole.objects.filter(role_code='super_admin').first()
        if role:
            SysRoleMenuRelation.objects.get_or_create(role=role, menu=menu)
            for p in perms:
                SysRolePermissionRelation.objects.get_or_create(role=role, permission=p)

        self.stdout.write(self.style.SUCCESS('字典菜单与权限已关联超级管理员，请重新登录或刷新菜单'))
