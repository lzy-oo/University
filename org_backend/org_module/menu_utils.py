"""按用户角色过滤可访问菜单。"""
from .models import SysMenu, SysRole, SysRoleMenuRelation, SysUser


def user_role_codes(user_id: int) -> list[str]:
    return list(
        SysRole.objects.filter(sysuserrolerelation__user_id=user_id)
        .values_list('role_code', flat=True)
    )


def is_super_admin_user(user_id: int) -> bool:
    user = SysUser.objects.filter(id=user_id).only('is_superuser').first()
    if user and user.is_superuser:
        return True
    return 'super_admin' in user_role_codes(user_id)


def allowed_menu_ids_for_user(user_id: int) -> set[int]:
    if is_super_admin_user(user_id):
        return set(SysMenu.objects.values_list('id', flat=True))

    ids = set(
        SysRoleMenuRelation.objects.filter(
            role__sysuserrolerelation__user_id=user_id,
            role__status=1,
        ).values_list('menu_id', flat=True)
    )
    expanded: set[int] = set()
    menu_map = {m.id: m for m in SysMenu.objects.filter(id__in=ids)}
    for mid in ids:
        m = menu_map.get(mid)
        while m:
            expanded.add(m.id)
            if not m.parent_id:
                break
            m = SysMenu.objects.filter(id=m.parent_id).first()
    return expanded


def _walk_menu_chain(menu: SysMenu, check):
    node = menu
    while node:
        if not check(node):
            return False
        if not node.parent_id:
            break
        node = SysMenu.objects.filter(id=node.parent_id).first()
    return True


def is_menu_visible_in_sidebar(menu: SysMenu) -> bool:
    """侧栏是否展示：自身及上级均为「显示」即可（可不启用）。"""
    return _walk_menu_chain(menu, lambda n: n.visible == 1)


def is_menu_routable(menu: SysMenu) -> bool:
    """是否可点击进入：显示 + 启用，且上级链均满足。"""
    return _walk_menu_chain(menu, lambda n: n.visible == 1 and n.status == 1)


def sidebar_menu_ids_for_user(user_id: int) -> set[int]:
    """侧栏展示的菜单（含已禁用但可见的项）。"""
    allowed = allowed_menu_ids_for_user(user_id)
    menus = SysMenu.objects.filter(id__in=allowed)
    return {m.id for m in menus if is_menu_visible_in_sidebar(m)}


def routable_menu_ids_for_user(user_id: int) -> set[int]:
    """可注册路由、允许访问的菜单。"""
    allowed = allowed_menu_ids_for_user(user_id)
    menus = SysMenu.objects.filter(id__in=allowed)
    return {m.id for m in menus if is_menu_routable(m)}


# 兼容旧名
def is_menu_nav_active(menu: SysMenu) -> bool:
    return is_menu_routable(menu)


def navigable_menu_ids_for_user(user_id: int) -> set[int]:
    return routable_menu_ids_for_user(user_id)


def expand_menu_ids_with_ancestors(menu_ids) -> list[int]:
    """勾选子菜单时自动包含上级目录 ID。"""
    result = set(menu_ids or [])
    for mid in list(result):
        node = SysMenu.objects.filter(id=mid).first()
        while node and node.parent_id:
            result.add(node.parent_id)
            node = node.parent
    return list(result)
