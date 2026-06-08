"""初始化常用字典类型与字典数据。"""
from django.core.management.base import BaseCommand
from org_module.models import SysDictType, SysDictData

DEFAULT_DICTS = [
    {
        'dict_name': '用户性别',
        'dict_type': 'sys_user_gender',
        'description': '用户资料中的性别选项',
        'items': [
            {'dict_label': '未知', 'dict_value': '0', 'sort_order': 0, 'css_class': 'info'},
            {'dict_label': '男', 'dict_value': '1', 'sort_order': 1, 'css_class': ''},
            {'dict_label': '女', 'dict_value': '2', 'sort_order': 2, 'css_class': ''},
        ],
    },
    {
        'dict_name': '通用状态',
        'dict_type': 'sys_common_status',
        'description': '启用/禁用等通用状态',
        'items': [
            {'dict_label': '启用', 'dict_value': '1', 'sort_order': 1, 'css_class': 'success', 'is_default': True},
            {'dict_label': '禁用', 'dict_value': '0', 'sort_order': 2, 'css_class': 'danger'},
        ],
    },
    {
        'dict_name': '是否',
        'dict_type': 'sys_yes_no',
        'description': '是/否选项',
        'items': [
            {'dict_label': '是', 'dict_value': '1', 'sort_order': 1, 'css_class': 'success'},
            {'dict_label': '否', 'dict_value': '0', 'sort_order': 2, 'css_class': 'info'},
        ],
    },
    {
        'dict_name': '菜单类型',
        'dict_type': 'sys_menu_type',
        'description': '菜单管理中的菜单类型',
        'items': [
            {'dict_label': '目录', 'dict_value': '0', 'sort_order': 0},
            {'dict_label': '菜单', 'dict_value': '1', 'sort_order': 1},
            {'dict_label': '按钮', 'dict_value': '2', 'sort_order': 2},
        ],
    },
    {
        'dict_name': '操作类型',
        'dict_type': 'sys_oper_type',
        'description': '操作日志中的操作分类',
        'items': [
            {'dict_label': '新增', 'dict_value': 'add', 'sort_order': 1, 'css_class': 'success'},
            {'dict_label': '修改', 'dict_value': 'edit', 'sort_order': 2, 'css_class': 'primary'},
            {'dict_label': '删除', 'dict_value': 'delete', 'sort_order': 3, 'css_class': 'danger'},
            {'dict_label': '查询', 'dict_value': 'query', 'sort_order': 4, 'css_class': 'info'},
        ],
    },
    {
        'dict_name': '配置值类型',
        'dict_type': 'sys_config_type',
        'description': '系统配置项的数据类型',
        'items': [
            {'dict_label': '字符串', 'dict_value': '0', 'sort_order': 0},
            {'dict_label': '数字', 'dict_value': '1', 'sort_order': 1},
            {'dict_label': '布尔', 'dict_value': '2', 'sort_order': 2},
            {'dict_label': 'JSON', 'dict_value': '3', 'sort_order': 3},
        ],
    },
]


class Command(BaseCommand):
    help = '初始化系统字典类型与数据'

    def add_arguments(self, parser):
        parser.add_argument('--force', action='store_true', help='已存在时更新标签与排序')

    def handle(self, *args, **options):
        force = options['force']
        type_count = item_count = 0
        for block in DEFAULT_DICTS:
            dtype, created = SysDictType.objects.get_or_create(
                dict_type=block['dict_type'],
                defaults={
                    'dict_name': block['dict_name'],
                    'description': block.get('description', ''),
                    'status': 1,
                },
            )
            if created:
                type_count += 1
            elif force:
                dtype.dict_name = block['dict_name']
                dtype.description = block.get('description', '')
                dtype.status = 1
                dtype.save()

            for item in block['items']:
                obj, icreated = SysDictData.objects.get_or_create(
                    dict_type=dtype,
                    dict_value=item['dict_value'],
                    defaults={
                        'dict_label': item['dict_label'],
                        'sort_order': item.get('sort_order', 0),
                        'css_class': item.get('css_class', ''),
                        'is_default': item.get('is_default', False),
                        'status': 1,
                    },
                )
                if icreated:
                    item_count += 1
                elif force:
                    obj.dict_label = item['dict_label']
                    obj.sort_order = item.get('sort_order', 0)
                    obj.css_class = item.get('css_class', '')
                    obj.is_default = item.get('is_default', False)
                    obj.status = 1
                    obj.save()

        self.stdout.write(self.style.SUCCESS(
            f'字典初始化完成：新增类型 {type_count} 个，新增数据 {item_count} 条；'
            f'共 {SysDictType.objects.count()} 类型 / {SysDictData.objects.count()} 数据'
        ))
