from django.db.models import Q
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.filters import SearchFilter
from ..models import *
from ..serializers import *
from .base import BaseViewSet
from .permission_mixin import deny_without
from ..body_util import get_body_id_list, get_body_field


def _perm_has_descendant_in(node, allowed_set):
    for child in node.children.all():
        if child.id in allowed_set:
            return True
        if _perm_has_descendant_in(child, allowed_set):
            return True
    return False


def _expand_perm_ids_with_ancestors(perm_ids):
    result = set(perm_ids or [])
    for pid in list(result):
        node = SysPermission.objects.filter(id=pid).select_related('parent').first()
        while node and node.parent_id:
            result.add(node.parent_id)
            node = node.parent
    return result


class PermissionViewSet(BaseViewSet):
    queryset = SysPermission.objects.all().order_by('sort_order')
    serializer_class = SysPermissionSerializer
    filter_backends = [SearchFilter]
    search_fields = ['permission_name', 'permission_code']
    action_permissions = {
        'list': 'permission:view',
        'retrieve': 'permission:view',
        'create': 'permission:add',
        'update': 'permission:edit',
        'partial_update': 'permission:edit',
        'destroy': 'permission:delete',
        'manage_tree': 'permission:view',
        'flat_list': 'permission:view',
        'status': 'permission:edit',
        'sort': 'permission:edit',
        'batch_sort': 'permission:edit',
    }

    def _filter_queryset_for_tree(self, request):
        qs = SysPermission.objects.all()
        search = (request.query_params.get('search') or '').strip()
        perm_type = request.query_params.get('permissionType', '')
        status = request.query_params.get('status', '')

        if search:
            qs = qs.filter(
                Q(permission_name__icontains=search) | Q(permission_code__icontains=search)
            )
        if perm_type not in ('', None):
            qs = qs.filter(permission_type=int(perm_type))
        if status not in ('', None):
            qs = qs.filter(status=int(status))

        if search or perm_type not in ('', None) or status not in ('', None):
            return _expand_perm_ids_with_ancestors(qs.values_list('id', flat=True))
        return None

    @action(detail=False, methods=['get'], url_path='manage-tree')
    def manage_tree(self, request):
        allowed_ids = self._filter_queryset_for_tree(request)
        roots = SysPermission.objects.filter(parent__isnull=True).order_by('sort_order')
        if allowed_ids is not None:
            allowed_set = set(allowed_ids)
            root_ids = [
                r.id for r in roots
                if r.id in allowed_set or _perm_has_descendant_in(r, allowed_set)
            ]
            roots = roots.filter(id__in=root_ids)
        data = SysPermissionSerializer(
            roots, many=True,
            context={'is_tree': True, 'allowed_perm_ids': allowed_ids},
        ).data
        return Response({'code': 200, 'data': data})

    @action(detail=False, methods=['get'], url_path='flat-list')
    def flat_list(self, request):
        """角色分配等场景使用的扁平列表（仅启用项）。"""
        qs = SysPermission.objects.filter(status=1).order_by('sort_order')
        data = SysPermissionSerializer(qs, many=True, context={'is_tree': False}).data
        return Response({'code': 200, 'data': data})

    @action(detail=True, methods=['get', 'put'])
    def menus(self, request, pk=None):
        code = 'permission:view' if request.method == 'GET' else 'permission:edit'
        denied = deny_without(request, code)
        if denied:
            return denied
        perm = self.get_object()
        if request.method == 'GET':
            menu_ids = SysMenuPermissionRelation.objects.filter(permission=perm).values_list('menu_id', flat=True)
            return Response({'code': 200, 'data': {'menuIds': list(menu_ids)}})
        else:
            menu_ids = get_body_id_list(request.data, 'menuIds', 'menu_ids')
            SysMenuPermissionRelation.objects.filter(permission=perm).delete()
            SysMenuPermissionRelation.objects.bulk_create([
                SysMenuPermissionRelation(permission=perm, menu_id=mid) for mid in menu_ids
            ])
            return Response({'code': 200, 'message': '绑定成功'})

    @action(detail=True, methods=['put'])
    def status(self, request, pk=None):
        perm = self.get_object()
        perm.status = get_body_field(request.data, 'status', default=perm.status)
        perm.save(update_fields=['status'])
        return Response({'code': 200, 'message': '状态更新成功'})

    @action(detail=True, methods=['put'])
    def sort(self, request, pk=None):
        perm = self.get_object()
        perm.sort_order = get_body_field(request.data, 'sortOrder', 'sort_order', default=0)
        perm.save()
        return Response({'code': 200, 'message': '排序更新成功'})

    @action(detail=False, methods=['post'], url_path='batch-sort')
    def batch_sort(self, request):
        for item in request.data:
            SysPermission.objects.filter(id=item['id']).update(sort_order=item['sortOrder'])
        return Response({'code': 200, 'message': '批量排序成功'})
