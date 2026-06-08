"""权限树种子：按业务模块颗粒化（目录 + 菜单/接口权限）。"""
from .models import SysMenu, SysPermission

PERM_TYPE_MENU = 0
PERM_TYPE_API = 1

# (显示名, 动作, 类型0菜单1接口, HTTP方法提示, API路径)
def _api(resource: str, action: str) -> str:
    base = f'/api/{resource}/'
    if action == 'view':
        return f'GET {base}'
    if action == 'add':
        return f'POST {base}'
    if action == 'edit':
        return f'PUT {base}{{id}}/'
    if action == 'delete':
        return f'DELETE {base}{{id}}/'
    if action == 'assign':
        return f'PUT {base}{{id}}/'
    if action == 'clear':
        return f'DELETE {base}clear/'
    return base


PERMISSION_MODULES = [
    {
        'name': '用户管理', 'code': 'user', 'menu_path': 'system/user', 'sort_order': 10,
        'children': [
            ('用户查看', 'view', PERM_TYPE_MENU, _api('user', 'view')),
            ('用户新增', 'add', PERM_TYPE_API, _api('user', 'add')),
            ('用户编辑', 'edit', PERM_TYPE_API, _api('user', 'edit')),
            ('用户删除', 'delete', PERM_TYPE_API, _api('user', 'delete')),
            ('用户导出', 'export', PERM_TYPE_API, 'GET /api/user/export/'),
            ('用户导入', 'import', PERM_TYPE_API, 'POST /api/user/import-users/'),
        ],
    },
    {
        'name': '角色管理', 'code': 'role', 'menu_path': 'system/role', 'sort_order': 20,
        'children': [
            ('角色查看', 'view', PERM_TYPE_MENU, _api('role', 'view')),
            ('角色新增', 'add', PERM_TYPE_API, _api('role', 'add')),
            ('角色编辑', 'edit', PERM_TYPE_API, _api('role', 'edit')),
            ('角色删除', 'delete', PERM_TYPE_API, _api('role', 'delete')),
            ('角色分配', 'assign', PERM_TYPE_API, 'PUT /api/role/{id}/users/ · PUT /api/user/{id}/'),
        ],
    },
    {
        'name': '菜单管理', 'code': 'menu', 'menu_path': 'system/menu', 'sort_order': 30,
        'children': [
            ('菜单查看', 'view', PERM_TYPE_MENU, _api('menu', 'view')),
            ('菜单新增', 'add', PERM_TYPE_API, _api('menu', 'add')),
            ('菜单编辑', 'edit', PERM_TYPE_API, _api('menu', 'edit')),
            ('菜单删除', 'delete', PERM_TYPE_API, _api('menu', 'delete')),
        ],
    },
    {
        'name': '权限管理', 'code': 'permission', 'menu_path': 'system/permission', 'sort_order': 40,
        'children': [
            ('权限查看', 'view', PERM_TYPE_MENU, _api('permission', 'view')),
            ('权限新增', 'add', PERM_TYPE_API, _api('permission', 'add')),
            ('权限编辑', 'edit', PERM_TYPE_API, _api('permission', 'edit')),
            ('权限删除', 'delete', PERM_TYPE_API, _api('permission', 'delete')),
        ],
    },
    {
        'name': '部门管理', 'code': 'dept', 'menu_path': 'system/department', 'sort_order': 50,
        'children': [
            ('部门查看', 'view', PERM_TYPE_MENU, _api('department', 'view')),
            ('部门新增', 'add', PERM_TYPE_API, _api('department', 'add')),
            ('部门编辑', 'edit', PERM_TYPE_API, _api('department', 'edit')),
            ('部门删除', 'delete', PERM_TYPE_API, _api('department', 'delete')),
            ('成员调配', 'member:edit', PERM_TYPE_API, 'PUT /api/department/{id}/members/'),
            ('管理员设置', 'admin:edit', PERM_TYPE_API, 'PUT /api/department/{id}/admins/'),
            ('申请审批', 'join:approve', PERM_TYPE_API, 'PUT /api/department/join-requests/{id}/approve/'),
            ('申请加入', 'join:apply', PERM_TYPE_API, 'POST /api/department/join-requests/'),
        ],
    },
    {
        'name': '操作日志', 'code': 'log', 'menu_path': 'system/log', 'sort_order': 60,
        'children': [
            ('日志查看', 'view', PERM_TYPE_MENU, _api('log', 'view')),
            ('日志清空', 'clear', PERM_TYPE_API, _api('log', 'clear')),
            ('日志导出', 'export', PERM_TYPE_API, 'GET /api/log/export/'),
        ],
    },
    {
        'name': '系统配置', 'code': 'config', 'menu_path': 'system/config', 'sort_order': 70,
        'children': [
            ('配置查看', 'view', PERM_TYPE_MENU, _api('config', 'view')),
            ('配置新增', 'add', PERM_TYPE_API, _api('config', 'add')),
            ('配置编辑', 'edit', PERM_TYPE_API, _api('config', 'edit')),
            ('配置删除', 'delete', PERM_TYPE_API, _api('config', 'delete')),
        ],
    },
    {
        'name': '字典管理', 'code': 'dict', 'menu_path': 'system/dict', 'sort_order': 80,
        'children': [
            ('字典查看', 'view', PERM_TYPE_MENU, _api('dict-type', 'view')),
            ('字典新增', 'add', PERM_TYPE_API, _api('dict-type', 'add')),
            ('字典编辑', 'edit', PERM_TYPE_API, _api('dict-type', 'edit')),
            ('字典删除', 'delete', PERM_TYPE_API, _api('dict-type', 'delete')),
        ],
    },
    {
        'name': 'AI助手', 'code': 'ai', 'menu_path': None, 'sort_order': 88,
        'children': [
            ('AI助手使用', 'use', PERM_TYPE_API, 'POST /api/ai/chat/'),
        ],
    },
    {
        'name': 'NL2SQL分析', 'code': 'nl2sql', 'menu_path': 'nl2sql/query', 'sort_order': 90,
        'children': [
            ('NL2SQL查看', 'view', PERM_TYPE_MENU, 'GET /api/nl2sql/history/'),
            ('执行查询', 'run', PERM_TYPE_API, 'POST /api/nl2sql/query/execute/'),
            ('结果导出', 'export', PERM_TYPE_API, 'GET /api/nl2sql/history/{id}/export/'),
            ('模型配置', 'model', PERM_TYPE_API, 'GET /api/nl2sql/model/'),
            ('数据源配置', 'ds', PERM_TYPE_API, 'GET /api/nl2sql/datasource/'),
        ],
    },
]


def _menu_by_path(path: str):
    return SysMenu.objects.filter(path=path).first()


def flatten_permission_labels():
    """(中文名, permission_code) 列表，供 seed_init / fix_zh_data 等使用。"""
    rows = []
    for mod in PERMISSION_MODULES:
        for name, action, _, _ in mod['children']:
            rows.append((name, f"{mod['code']}:{action}"))
    return rows


def sync_permission_tree():
    """创建/更新权限树，并关联菜单。"""
    for mod in PERMISSION_MODULES:
        menu = _menu_by_path(mod['menu_path']) if mod.get('menu_path') else None
        parent, _ = SysPermission.objects.update_or_create(
            permission_code=mod['code'],
            defaults={
                'permission_name': mod['name'],
                'permission_type': PERM_TYPE_MENU,
                'parent': None,
                'menu': menu,
                'api_path': '',
                'sort_order': mod['sort_order'],
                'status': 1,
            },
        )
        for i, (name, action, ptype, api_path) in enumerate(mod['children']):
            code = f"{mod['code']}:{action}"
            SysPermission.objects.update_or_create(
                permission_code=code,
                defaults={
                    'permission_name': name,
                    'permission_type': ptype,
                    'parent': parent,
                    'menu': menu,
                    'api_path': api_path,
                    'sort_order': i,
                    'status': 1,
                },
            )
