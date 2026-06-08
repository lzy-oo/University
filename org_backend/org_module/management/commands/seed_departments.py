"""初始化示例部门组织架构。"""
from django.core.management.base import BaseCommand
from org_module.models import SysDepartment, SysUser

DEFAULT_DEPARTMENTS = [
    {
        'dept_name': '总公司',
        'phone': '010-88888888',
        'email': 'hq@example.com',
        'sort_order': 0,
        'children': [
            {
                'dept_name': '研发中心',
                'phone': '010-88888001',
                'email': 'rd@example.com',
                'sort_order': 10,
                'children': [
                    {'dept_name': '前端组', 'sort_order': 1},
                    {'dept_name': '后端组', 'sort_order': 2},
                    {'dept_name': '测试组', 'sort_order': 3},
                ],
            },
            {
                'dept_name': '市场营销部',
                'phone': '010-88888002',
                'email': 'market@example.com',
                'sort_order': 20,
            },
            {
                'dept_name': '人力资源部',
                'phone': '010-88888003',
                'email': 'hr@example.com',
                'sort_order': 30,
            },
            {
                'dept_name': '财务部',
                'phone': '010-88888004',
                'email': 'finance@example.com',
                'sort_order': 40,
            },
        ],
    },
]


class Command(BaseCommand):
    help = '初始化示例部门树（若已有部门则跳过，使用 --force 强制重建）'

    def add_arguments(self, parser):
        parser.add_argument('--force', action='store_true', help='清空后重建部门')

    def handle(self, *args, **options):
        if options['force']:
            SysUser.objects.update(department=None)
            SysDepartment.objects.all().delete()
            self.stdout.write(self.style.WARNING('已清空部门数据'))

        if SysDepartment.objects.exists() and not options['force']:
            self.stdout.write(self.style.WARNING('部门已存在，跳过（使用 --force 强制重建）'))
            return

        for item in DEFAULT_DEPARTMENTS:
            self._create_tree(item.copy())

        self._sync_demo_user_departments()

        total = SysDepartment.objects.count()
        self.stdout.write(self.style.SUCCESS(f'部门初始化完成，共 {total} 个部门'))

    def _sync_demo_user_departments(self):
        """部门重建后由 sync_demo_data 统一维护用户归属；此处仅保证管理员无部门。"""
        SysUser.objects.filter(username='管理员').update(department=None)

    def _create_tree(self, data, parent=None):
        children = data.pop('children', [])
        dept = SysDepartment.objects.create(
            parent=parent,
            dept_name=data['dept_name'],
            phone=data.get('phone', ''),
            email=data.get('email', ''),
            sort_order=data.get('sort_order', 0),
            status=1,
        )
        for child in children:
            self._create_tree(child.copy(), parent=dept)
