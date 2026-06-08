"""初始化常用系统配置项。"""
from django.core.management.base import BaseCommand
from org_module.models import SysConfig

DEFAULT_CONFIGS = [
    {
        'config_key': 'site_name',
        'config_value': '组织架构管理系统',
        'config_type': 0,
        'description': '系统名称，显示在登录页与浏览器标题',
        'sort_order': 0,
    },
    {
        'config_key': 'system_version',
        'config_value': 'v2.0.0',
        'config_type': 0,
        'description': '系统版本号',
        'sort_order': 1,
    },
    {
        'config_key': 'site_logo',
        'config_value': '',
        'config_type': 0,
        'description': '系统 Logo 图片 URL',
        'sort_order': 2,
    },
    {
        'config_key': 'footer_text',
        'config_value': '© 组织架构管理系统',
        'config_type': 0,
        'description': '页面底部版权文案',
        'sort_order': 3,
    },
    {
        'config_key': 'default_password',
        'config_value': '{username}@Org26',
        'config_type': 0,
        'description': '手工新增/批量导入密码留空时按模板生成（{username}/{nickname}/{phone_last4}），启用后强制首次登录改密；禁用则用123456',
        'sort_order': 10,
    },
    {
        'config_key': 'session_timeout',
        'config_value': '30',
        'config_type': 1,
        'description': '会话超时时间（分钟）',
        'sort_order': 11,
    },
    {
        'config_key': 'enable_register',
        'config_value': 'false',
        'config_type': 2,
        'description': '是否开放用户自助注册',
        'sort_order': 12,
    },
    {
        'config_key': 'max_login_retry',
        'config_value': '5',
        'config_type': 1,
        'description': '登录失败最大重试次数',
        'sort_order': 13,
    },
    {
        'config_key': 'upload_max_size',
        'config_value': '10',
        'config_type': 1,
        'description': '文件上传大小上限（MB）',
        'sort_order': 14,
    },
    {
        'config_key': 'system_notice',
        'config_value': '{"enabled":true,"content":"欢迎使用组织架构管理系统"}',
        'config_type': 3,
        'description': '系统公告（JSON：enabled、content）',
        'sort_order': 20,
    },
]


class Command(BaseCommand):
    help = '初始化系统默认配置项'

    def add_arguments(self, parser):
        parser.add_argument('--force', action='store_true', help='已存在时更新描述与排序')

    def handle(self, *args, **options):
        force = options['force']
        created = updated = 0
        for item in DEFAULT_CONFIGS:
            obj, is_new = SysConfig.objects.get_or_create(
                config_key=item['config_key'],
                defaults={**item, 'status': 1},
            )
            if is_new:
                created += 1
            elif force:
                for k in ('description', 'sort_order', 'config_type'):
                    setattr(obj, k, item[k])
                if item['config_key'] == 'site_name' and obj.config_value in ('', 'OrgMgmt'):
                    obj.config_value = item['config_value']
                obj.status = 1
                obj.save()
                updated += 1
        self.stdout.write(self.style.SUCCESS(
            f'系统配置：新增 {created} 条，更新 {updated} 条，共 {SysConfig.objects.count()} 条'
        ))
