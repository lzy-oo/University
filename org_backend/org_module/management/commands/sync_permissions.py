"""将 permission_seed_util 中的标准权限树同步到数据库。"""
from django.core.management.base import BaseCommand

from org_module.models import SysPermission
from org_module.permission_seed_util import flatten_permission_labels, sync_permission_tree


class Command(BaseCommand):
    help = '同步标准权限树（业务模块标准权限，含部门细粒度权限）'

    def add_arguments(self, parser):
        parser.add_argument(
            '--assign-super-admin',
            action='store_true',
            help='为 super_admin 角色补全全部权限关联',
        )

    def handle(self, *args, **options):
        sync_permission_tree()
        total = SysPermission.objects.count()
        leaf = len(flatten_permission_labels())
        self.stdout.write(self.style.SUCCESS(
            f'权限树已同步：共 {total} 条（含 {leaf} 项操作权限 + 模块目录节点）'
        ))
        if options['assign_super_admin']:
            from org_module.models import SysRole, SysRolePermissionRelation
            role = SysRole.objects.filter(role_code='super_admin').first()
            if not role:
                self.stdout.write(self.style.WARNING('未找到 super_admin 角色，跳过权限分配'))
                return
            for p in SysPermission.objects.filter(status=1):
                SysRolePermissionRelation.objects.get_or_create(role=role, permission=p)
            self.stdout.write(self.style.SUCCESS('已为 super_admin 关联全部启用权限'))
