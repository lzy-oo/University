"""按部门组织架构初始化角色及菜单/权限关联。"""
from django.core.management.base import BaseCommand
from org_module.role_seed_data import DEPT_ROLES, sync_role_definitions


class Command(BaseCommand):
    help = '按部门管理场景初始化角色（总部管理、部门负责人、人力、财务、市场、研发人员等）'

    def handle(self, *args, **options):
        sync_role_definitions()
        self.stdout.write(self.style.SUCCESS(f'已同步 {len(DEPT_ROLES)} 个组织角色'))
        for spec in DEPT_ROLES:
            menus = spec.get('menus')
            perms = spec.get('permissions')
            m_desc = '全部菜单' if menus == 'all' else f'{len(menus or [])} 项菜单'
            p_desc = '全部权限' if perms == 'all' else f'{len(perms or [])} 项权限'
            self.stdout.write(f"  - {spec['role_name']} ({spec['role_code']}): {m_desc} / {p_desc}")
