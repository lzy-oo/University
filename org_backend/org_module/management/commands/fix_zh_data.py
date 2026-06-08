"""将用户、角色、权限名称规范为中文，并清理接口测试产生的英文脏数据。"""
import re
from django.core.management.base import BaseCommand
from django.contrib.auth.hashers import make_password
from org_module.models import (
    SysUser, SysRole, SysPermission, SysUserRoleRelation,
)
from org_module.management.commands.seed_init import DEFAULT_PERMISSIONS

# 角色编码 -> 中文名称
ROLE_ZH = {
    'super_admin': ('超级管理员', '拥有系统全部权限'),
    'admin': ('系统管理员', '管理系统日常配置'),
    'employee': ('普通员工', '各业务部门基层员工，仅个人中心'),
    'test_role_2': ('测试角色', '接口测试遗留角色，可删除'),
    'test_r_dyn': ('测试角色', '接口测试遗留角色'),
}

# 权限编码 -> 中文名称（含测试遗留编码）
PERM_ZH = {code: name for name, code in DEFAULT_PERMISSIONS}
PERM_ZH.update({
    'user:add_dyn': '用户新增',
    'user:add': '用户新增',
    'UserAdd': '用户新增',
})

# 接口测试产生的用户名模式（保留管理员）
TEST_USER_PATTERN = re.compile(
    r'^(reg_u_|test_u_|testuser_|chktest|regtest|reg_u|test_)',
    re.I,
)

# 演示用户（中文用户名）
DEMO_USERS = [
    {'username': '张三', 'nickname': '张三', 'real_name': '张三', 'email': 'zhangsan@example.com'},
    {'username': '李四', 'nickname': '李四', 'real_name': '李四', 'email': 'lisi@example.com'},
]


class Command(BaseCommand):
    help = '用户/角色/权限名称中文化，并清理测试脏数据'

    def handle(self, *args, **options):
        n_perm = self._fix_permissions()
        n_role = self._fix_roles()
        n_del_user, n_user = self._fix_users()
        self.stdout.write(self.style.SUCCESS(
            f'完成：权限更新 {n_perm} 条，角色更新 {n_role} 条，'
            f'删除测试用户 {n_del_user} 个，用户调整 {n_user} 个'
        ))
        self.stdout.write('管理员登录：用户名「管理员」密码 admin123（原 admin 已改为中文）')

    def _fix_permissions(self):
        count = 0
        for perm in SysPermission.objects.all():
            code = perm.permission_code
            if code in PERM_ZH:
                new_name = PERM_ZH[code]
            elif re.search(r'[A-Za-z]{3,}', perm.permission_name) and ':' in code:
                # 如 UserAdd、英文描述，按编码推断
                parts = code.split(':')
                action = parts[-1] if parts else ''
                action_map = {
                    'view': '查看', 'add': '新增', 'edit': '编辑',
                    'delete': '删除', 'clear': '清空', 'assign': '分配',
                }
                module_map = {
                    'user': '用户', 'role': '角色', 'menu': '菜单',
                    'permission': '权限', 'dept': '部门', 'log': '日志', 'config': '配置',
                }
                mod = module_map.get(parts[0], parts[0]) if parts else ''
                act = action_map.get(action, action)
                new_name = f'{mod}{act}' if mod else perm.permission_name
            else:
                continue
            if perm.permission_name != new_name:
                perm.permission_name = new_name
                perm.save(update_fields=['permission_name'])
                count += 1
        # 删除接口测试产生的临时权限编码
        deleted, _ = SysPermission.objects.filter(permission_code__contains='_dyn').delete()
        if deleted:
            self.stdout.write(self.style.WARNING(f'已删除测试权限 {deleted} 条'))
        return count

    def _fix_roles(self):
        count = 0
        for role in SysRole.objects.all():
            if role.role_code in ROLE_ZH:
                name, desc = ROLE_ZH[role.role_code]
            elif re.match(r'^test_', role.role_code):
                name, desc = '测试角色', '接口测试遗留'
            elif role.role_name and not re.search(r'[\u4e00-\u9fff]', role.role_name):
                name = '普通角色'
                desc = role.description or ''
            else:
                continue
            changed = False
            if role.role_name != name:
                role.role_name = name
                changed = True
            if desc and role.description != desc:
                role.description = desc
                changed = True
            if changed:
                role.save()
                count += 1
        return count

    def _fix_users(self):
        deleted = 0
        for user in SysUser.objects.all():
            if user.username in ('admin', '管理员'):
                continue
            if TEST_USER_PATTERN.match(user.username) or user.username.endswith('_dyn'):
                user.delete()
                deleted += 1

        # 管理员中文化（登录名改为中文）
        admin = SysUser.objects.filter(username__in=['admin', '管理员']).first()
        if admin:
            if admin.username == 'admin':
                # 避免与已有「管理员」冲突
                SysUser.objects.filter(username='管理员').exclude(pk=admin.pk).delete()
                admin.username = '管理员'
            admin.nickname = '超级管理员'
            admin.real_name = '系统管理员'
            admin.email = admin.email or 'admin@example.com'
            admin.is_superuser = True
            admin.status = 1
            admin.save()
            role = SysRole.objects.filter(role_code='super_admin').first()
            if role:
                SysUserRoleRelation.objects.get_or_create(user=admin, role=role)

        if admin:
            admin.department = None
            admin.save(update_fields=['department'])

        updated = 1 if admin else 0
        from org_module.models import SysDepartment

        dept_map = {
            '张三': SysDepartment.objects.filter(dept_name='研发中心').first(),
            '李四': SysDepartment.objects.filter(dept_name='前端组').first(),
        }

        default_role = SysRole.objects.filter(role_code='employee').first()
        if not default_role:
            default_role, _ = SysRole.objects.get_or_create(
                role_code='employee',
                defaults={'role_name': '普通员工', 'description': '各业务部门基层员工，仅个人中心', 'status': 1, 'sort_order': 55},
            )

        for item in DEMO_USERS:
            target_dept = dept_map.get(item['username'])
            u, created = SysUser.objects.get_or_create(
                username=item['username'],
                defaults={
                    'nickname': item['nickname'],
                    'real_name': item['real_name'],
                    'email': item['email'],
                    'telephone': '',
                    'password_hash': make_password('123456'),
                    'status': 1,
                    'department': target_dept,
                },
            )
            u.nickname = item['nickname']
            u.real_name = item['real_name']
            u.email = item.get('email', u.email)
            u.telephone = ''
            u.department = target_dept
            u.save()
            if default_role:
                SysUserRoleRelation.objects.filter(user=u).delete()
                SysUserRoleRelation.objects.create(user=u, role=default_role)
            updated += 1

        return deleted, updated
