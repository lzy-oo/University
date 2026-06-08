"""菜单结构维护：仪表盘为顶级目录，绑定组件可直接访问（无子菜单）。"""
from .models import SysMenu, SysRoleMenuRelation

DASHBOARD_PATH = 'dashboard'
WORKBENCH_PATH = 'workbench'


def ensure_dashboard_directory() -> SysMenu:
    """
    顶级「仪表盘」目录（menu_type=0），配置组件 path=dashboard，点击即进入页面。
    删除「数据概览」等子菜单及「工作台」。
    """
    _remove_workbench()

    # 清理旧版子菜单（如数据概览）
    SysMenu.objects.filter(path=DASHBOARD_PATH, menu_type=1).delete()

    dashboard, _ = SysMenu.objects.get_or_create(
        path=DASHBOARD_PATH,
        menu_type=0,
        defaults={
            'menu_name': '仪表盘',
            'component': 'dashboard/Dashboard',
            'icon': 'Odometer',
            'parent': None,
            'permission': '',
            'sort_order': 0,
            'visible': 1,
            'status': 1,
        },
    )
    dashboard.menu_name = '仪表盘'
    dashboard.component = 'dashboard/Dashboard'
    dashboard.icon = dashboard.icon or 'Odometer'
    dashboard.parent = None
    dashboard.menu_type = 0
    dashboard.sort_order = 0
    dashboard.visible = 1
    dashboard.status = 1
    dashboard.save()

    _merge_legacy_dashboard_roles(dashboard)
    return dashboard


def _merge_legacy_dashboard_roles(dashboard: SysMenu):
    """将曾挂在子菜单/工作台上的角色关联合并到仪表盘目录。"""
    legacy_ids = list(
        SysMenu.objects.filter(path=DASHBOARD_PATH).exclude(id=dashboard.id).values_list('id', flat=True)
    )
    workbench = SysMenu.objects.filter(path=WORKBENCH_PATH).first()
    if workbench:
        legacy_ids.append(workbench.id)

    for legacy_id in legacy_ids:
        role_ids = SysRoleMenuRelation.objects.filter(menu_id=legacy_id).values_list('role_id', flat=True)
        for role_id in role_ids:
            SysRoleMenuRelation.objects.get_or_create(role_id=role_id, menu_id=dashboard.id)
        SysRoleMenuRelation.objects.filter(menu_id=legacy_id).delete()

    SysMenu.objects.filter(id__in=legacy_ids).delete()


def _remove_workbench():
    workbench = SysMenu.objects.filter(path=WORKBENCH_PATH).first()
    if not workbench:
        return
    SysRoleMenuRelation.objects.filter(menu_id=workbench.id).delete()
    SysMenu.objects.filter(parent=workbench).delete()
    workbench.delete()


ensure_dashboard_under_workbench = ensure_dashboard_directory
