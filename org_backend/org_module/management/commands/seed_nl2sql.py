"""初始化 NL2SQL 菜单、权限关联与演示模型（业务库请用 seed_db_analysis）。"""

import copy

import os



from django.conf import settings

from django.core.management.base import BaseCommand



from org_module.models import (

    Nl2sqlAuditRule, Nl2sqlDatasource, Nl2sqlModel, Nl2sqlSemantic, SysMenu, SysRole,

    SysRoleMenuRelation, SysRolePermissionRelation, SysPermission,

)

from org_module.nl2sql_crypto import encrypt_secret

from org_module.nl2sql_ds_util import get_system_database_names

from org_module.permission_seed_util import sync_permission_tree



NL2SQL_MENUS = [

    {

        'menu_name': 'NL2SQL分析', 'path': 'nl2sql', 'icon': 'DataAnalysis', 'menu_type': 0,

        'sort_order': 15, 'children': [

            {'menu_name': '自然语言查询', 'path': 'nl2sql/query', 'component': 'nl2sql/Nl2sqlQuery',
             'icon': 'Search', 'permission': 'nl2sql:view', 'sort_order': 0},

            {'menu_name': '数据源管理', 'path': 'nl2sql/datasource', 'component': 'nl2sql/DataSourceList',
             'icon': 'Coin', 'permission': 'nl2sql:ds', 'sort_order': 1},

            {'menu_name': '模型配置', 'path': 'nl2sql/model', 'component': 'nl2sql/ModelList',
             'icon': 'Cpu', 'permission': 'nl2sql:model', 'sort_order': 2},

            {'menu_name': '查询历史', 'path': 'nl2sql/history', 'component': 'nl2sql/QueryHistory',
             'icon': 'Clock', 'permission': 'nl2sql:view', 'sort_order': 3},

        ],

    },

]



DEFAULT_AUDIT_RULES = [

    ('禁止系统库', Nl2sqlAuditRule.TYPE_TABLE_DENY, 'mysql,information_schema,performance_schema,sys', '禁止访问 MySQL 系统库'),

    ('禁止组织系统表', Nl2sqlAuditRule.TYPE_TABLE_DENY, 'sys_', '禁止查询组织架构系统表（sys_*）'),

    ('敏感字段', Nl2sqlAuditRule.TYPE_COLUMN_DENY, 'password,password_enc,api_key_enc', '禁止查询密码与密钥字段'),

    ('行数上限', Nl2sqlAuditRule.TYPE_MAX_ROWS, '500', '单次查询最多 500 行'),

]



REMOVED_NL2SQL_PATHS = ('nl2sql/semantic', 'nl2sql/board', 'nl2sql/audit')
REMOVED_NL2SQL_PERMISSIONS = ('nl2sql:semantic', 'nl2sql:board', 'nl2sql:audit')





def _ensure_menu_tree(items, parent=None):

    created = []

    for item in items:

        children = item.pop('children', None)

        path = item['path']

        defaults = {

            'menu_name': item['menu_name'],

            'icon': item.get('icon', ''),

            'menu_type': item.get('menu_type', 1),

            'component': item.get('component', ''),

            'permission': item.get('permission', ''),

            'sort_order': item.get('sort_order', 0),

            'visible': 1,

            'status': 1,

            'parent': parent,

        }

        menu, is_new = SysMenu.objects.get_or_create(path=path, defaults=defaults)

        if not is_new:

            for k, v in defaults.items():

                setattr(menu, k, v)

            menu.save()

        created.append(menu)

        if children:

            created.extend(_ensure_menu_tree(children, menu))

    return created





def _cleanup_obsolete_permissions():
    """移除已下线功能的 NL2SQL 权限（语义/看板/审计）。"""
    removed = 0
    for code in REMOVED_NL2SQL_PERMISSIONS:
        perm = SysPermission.objects.filter(permission_code=code).first()
        if not perm:
            continue
        SysRolePermissionRelation.objects.filter(permission=perm).delete()
        perm.delete()
        removed += 1
    return removed


def _cleanup_obsolete_menus():

    """移除已废弃菜单（智能分析目录、语义/看板/审计）。"""

    for path in ('analysis', *REMOVED_NL2SQL_PATHS):

        obsolete = SysMenu.objects.filter(path=path).first()

        if not obsolete:

            continue

        SysRoleMenuRelation.objects.filter(menu=obsolete).delete()

        obsolete.delete()





def _cleanup_org_module_datasources():

    """移除指向 Django 组织系统库的数据源（企业场景禁止用于分析）。"""

    forbidden = get_system_database_names()

    if not forbidden:

        return 0

    removed = 0

    for ds in Nl2sqlDatasource.objects.all():

        if ds.database_name.strip().lower() not in forbidden:

            continue

        Nl2sqlSemantic.objects.filter(datasource=ds).delete()

        ds.delete()

        removed += 1

    return removed





class Command(BaseCommand):

    help = '初始化 NL2SQL 菜单、权限与默认模型（业务数据源请执行 seed_db_analysis）'



    def handle(self, *args, **options):

        sync_permission_tree()

        menus = _ensure_menu_tree([copy.deepcopy(x) for x in NL2SQL_MENUS])

        _cleanup_obsolete_menus()
        removed_perms = _cleanup_obsolete_permissions()
        if removed_perms:
            self.stdout.write(self.style.WARNING(f'已移除废弃 NL2SQL 权限 ×{removed_perms}'))

        self.stdout.write(self.style.SUCCESS(f'NL2SQL 菜单节点：{len(menus)} 个'))



        role = SysRole.objects.filter(role_code='super_admin').first()

        if role:

            for m in menus:

                SysRoleMenuRelation.objects.get_or_create(role=role, menu=m)

            for p in SysPermission.objects.filter(permission_code__startswith='nl2sql:'):

                SysRolePermissionRelation.objects.get_or_create(role=role, permission=p)



        removed_ds = _cleanup_org_module_datasources()

        if removed_ds:

            sys_db = settings.DATABASES['default'].get('NAME', 'org_module')

            self.stdout.write(self.style.WARNING(

                f'已移除 {removed_ds} 个指向组织系统库（{sys_db}）的数据源'

            ))



        audit_new = 0

        for name, rtype, value, remark in DEFAULT_AUDIT_RULES:

            _, is_new = Nl2sqlAuditRule.objects.get_or_create(

                rule_name=name,

                defaults={'rule_type': rtype, 'rule_value': value, 'status': 1, 'remark': remark},

            )

            if is_new:

                audit_new += 1

        if audit_new:

            self.stdout.write(self.style.SUCCESS(f'已创建 {audit_new} 条默认审计规则'))



        if not Nl2sqlModel.objects.filter(model_purpose=Nl2sqlModel.PURPOSE_CHAT).exists():

            Nl2sqlModel.objects.create(

                model_name=os.environ.get('AI_MODEL', 'deepseek-chat'),

                provider=Nl2sqlModel.PROVIDER_REMOTE,

                api_base=os.environ.get('AI_API_BASE', 'https://api.deepseek.com'),

                api_key_enc=encrypt_secret(os.environ.get('AI_API_KEY', '')),

                model_purpose=Nl2sqlModel.PURPOSE_CHAT,

                temperature=0.1,

                max_tokens=2000,

                is_default=True,

                status=1,

                remark='seed_nl2sql 自动创建，请在模型配置中填写 DeepSeek API Key',

            )

            self.stdout.write(self.style.SUCCESS('已创建默认 DeepSeek 远程模型（请填写 API Key）'))



        self.stdout.write(self.style.SUCCESS('请重新登录以加载 NL2SQL 菜单与权限'))

        self.stdout.write(self.style.SUCCESS('业务分析库：python manage.py seed_db_analysis'))


