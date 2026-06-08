from rest_framework.decorators import action
from rest_framework.response import Response
from ..models import *
from ..serializers import *
from ..menu_utils import sidebar_menu_ids_for_user, is_super_admin_user
from ..permissions_util import user_has_permission
from .base import BaseViewSet


class MenuViewSet(BaseViewSet):
    queryset = SysMenu.objects.all().order_by('sort_order')
    serializer_class = SysMenuSerializer
    action_permissions = {
        'list': 'menu:view',
        'retrieve': 'menu:view',
        'create': 'menu:add',
        'update': 'menu:edit',
        'partial_update': 'menu:edit',
        'destroy': 'menu:delete',
        'options': 'menu:view',
        'status': 'menu:edit',
        'visible': 'menu:edit',
        'sort': 'menu:edit',
        'batch_sort': 'menu:edit',
    }

    def _can_manage_menus(self, user_id) -> bool:
        return bool(
            user_id and (
                is_super_admin_user(user_id)
                or user_has_permission(user_id, 'menu:view')
            )
        )

    def _serialize_menu_tree(self, menus, *, include_hidden: bool, allowed_ids=None):
        root_menus = [m for m in menus if m.parent_id is None]
        return SysMenuSerializer(
            root_menus,
            many=True,
            context={
                'allowed_menu_ids': allowed_ids,
                'is_tree': True,
                'include_hidden': include_hidden,
                'visible_only': not include_hidden,
                # 侧栏树须包含「已禁用」子项；仅「隐藏」项不返回
                'active_only': False,
            },
        ).data

    @action(detail=False, methods=['get'], url_path='manage-tree')
    def manage_tree(self, request):
        """菜单管理专用：含已隐藏/已禁用项，不依赖 all 查询参数。"""
        user_id = getattr(request.user, 'id', None)
        if not self._can_manage_menus(user_id):
            return Response({'code': 403, 'message': '无权查看全部菜单'}, status=403)
        menus = SysMenu.objects.all().order_by('sort_order')
        data = self._serialize_menu_tree(menus, include_hidden=True)
        return Response({'code': 200, 'data': data})

    @action(detail=False, methods=['get'])
    def tree(self, request):
        user_id = getattr(request.user, 'id', None)
        all_param = request.query_params.get('all', '')
        all_mode = str(all_param).lower() in ('1', 'true', 'yes')

        if all_mode:
            if not self._can_manage_menus(user_id):
                return Response({'code': 403, 'message': '无权查看全部菜单'}, status=403)
            menus = SysMenu.objects.all().order_by('sort_order')
            data = self._serialize_menu_tree(menus, include_hidden=True)
            return Response({'code': 200, 'data': data})

        if not user_id:
            return Response({'code': 401, 'message': '未登录'}, status=401)
        allowed_ids = sidebar_menu_ids_for_user(user_id)
        menus = SysMenu.objects.filter(id__in=allowed_ids, visible=1).order_by('sort_order')
        data = self._serialize_menu_tree(menus, include_hidden=False, allowed_ids=allowed_ids)
        return Response({'code': 200, 'data': data})

    @action(detail=False, methods=['get'])
    def options(self, request):
        menus = SysMenu.objects.filter(menu_type__in=[0, 1], visible=1, status=1).order_by('sort_order')
        return Response({'code': 200, 'data': SysMenuSerializer(menus, many=True).data})

    @action(detail=True, methods=['put'])
    def status(self, request, pk=None):
        menu = self.get_object()
        menu.status = request.data.get('status', menu.status)
        menu.save()
        return Response({'code': 200, 'message': '状态更新成功'})

    @action(detail=True, methods=['put'])
    def visible(self, request, pk=None):
        menu = self.get_object()
        val = request.data.get('visible', menu.visible)
        menu.visible = 1 if val in (1, '1', True) else 0
        menu.save(update_fields=['visible'])
        return Response({'code': 200, 'message': '显示状态更新成功'})

    @action(detail=True, methods=['put'])
    def sort(self, request, pk=None):
        menu = self.get_object()
        menu.sort_order = request.data.get('sortOrder', 0)
        menu.save()
        return Response({'code': 200, 'message': '排序更新成功'})

    @action(detail=False, methods=['post'], url_path='batch-sort')
    def batch_sort(self, request):
        for item in request.data:
            SysMenu.objects.filter(id=item['id']).update(sort_order=item['sortOrder'])
        return Response({'code': 200, 'message': '批量排序成功'})
