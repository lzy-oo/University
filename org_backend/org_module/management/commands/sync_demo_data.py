"""
将部门树、组织角色、演示用户一次性对齐。
用法: python manage.py sync_demo_data
"""
from django.core.management.base import BaseCommand
from django.contrib.auth.hashers import make_password
from django.core.management import call_command
from org_module.models import SysUser, SysRole, SysUserRoleRelation, SysDepartment
from org_module.role_seed_data import sync_role_definitions
from org_module.user_seed_data import DEMO_USERS, KEEP_USERNAMES, DEMO_USER_PASSWORD
from org_module.dept_leader_seed import DEPT_LEADER_BY_USERNAME
from org_module.menu_seed_util import ensure_dashboard_directory
from org_module.permission_seed_util import sync_permission_tree


class Command(BaseCommand):
    help = '同步演示数据：部门 8 项 + 组织角色 + 演示用户（覆盖各部门）'

    def handle(self, *args, **options):
        call_command('seed_departments', '--force')
        ensure_dashboard_directory()
        sync_permission_tree()
        sync_role_definitions()
        self._purge_extra_users()
        self._sync_demo_users()
        self._sync_department_leaders()
        self._print_summary()
        self.stdout.write(self.style.WARNING(
            f'演示账号默认密码：{DEMO_USER_PASSWORD}（管理员为 admin123）'
        ))

    def _purge_extra_users(self):
        for user in SysUser.objects.all():
            if user.username not in KEEP_USERNAMES:
                user.delete()

    def _sync_demo_users(self):
        for item in DEMO_USERS:
            dept = None
            if item.get('dept_name'):
                dept = SysDepartment.objects.filter(dept_name=item['dept_name']).first()
            role = SysRole.objects.filter(role_code=item['role_code']).first()

            is_super = item.get('is_superuser', False)
            pwd = make_password('admin123' if is_super else DEMO_USER_PASSWORD)

            user, _ = SysUser.objects.get_or_create(
                username=item['username'],
                defaults={
                    'nickname': item['nickname'],
                    'real_name': item['real_name'],
                    'email': item['email'],
                    'telephone': item.get('telephone', ''),
                    'password_hash': pwd,
                    'status': 1,
                    'department': dept,
                    'is_superuser': is_super,
                },
            )
            user.nickname = item['nickname']
            user.real_name = item['real_name']
            user.email = item['email']
            user.telephone = item.get('telephone', '')
            user.department = dept
            user.status = 1
            user.is_superuser = is_super
            if not is_super:
                user.password_hash = pwd
            user.save()

            if role:
                SysUserRoleRelation.objects.filter(user=user).delete()
                SysUserRoleRelation.objects.create(user=user, role=role)

    def _sync_department_leaders(self):
        for dept_name, username in DEPT_LEADER_BY_USERNAME.items():
            dept = SysDepartment.objects.filter(dept_name=dept_name).first()
            user = SysUser.objects.filter(username=username, status=1).first()
            if dept and user:
                dept.leader_user = user
                dept.save(update_fields=['leader_user_id'])

    def _print_summary(self):
        self.stdout.write(self.style.SUCCESS('演示数据已对齐：'))
        self.stdout.write(f'  部门 {SysDepartment.objects.count()} 个')
        for d in SysDepartment.objects.select_related('leader_user', 'parent').order_by('sort_order'):
            cnt = SysUser.objects.filter(department=d).count()
            parent = d.parent.dept_name if d.parent_id else '—'
            leader = ''
            if d.leader_user_id:
                u = d.leader_user
                leader = u.real_name or u.nickname or u.username
            self.stdout.write(f'    - {d.dept_name}（上级:{parent} 负责人:{leader or "—"} 人数:{cnt}）')
        self.stdout.write(f'  角色 {SysRole.objects.count()} 个')
        for r in SysRole.objects.order_by('sort_order'):
            self.stdout.write(f'    - {r.role_name} ({r.role_code})')
        self.stdout.write(f'  用户 {SysUser.objects.count()} 人')
        for u in SysUser.objects.order_by('id'):
            dept = u.department.dept_name if u.department_id else '—'
            roles = ', '.join(
                SysRole.objects.filter(sysuserrolerelation__user=u).values_list('role_name', flat=True)
            )
            self.stdout.write(f'    - [{u.id}] {u.username} / {dept} / {roles or "无角色"}')
