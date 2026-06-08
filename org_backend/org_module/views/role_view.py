from rest_framework.decorators import action
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import SearchFilter
from ..models import *
from ..serializers import *
from .base import BaseViewSet
from ..body_util import get_body_id_list, get_body_field
from ..menu_utils import expand_menu_ids_with_ancestors
from ..role_seed_data import PROTECTED_ROLE_CODES
from ..permissions_util import user_has_any_permission
from ..role_assign_util import deny_excess_menus, deny_excess_permissions, deny_locked_role_write
from .permission_mixin import deny_without

SUPER_ADMIN_ROLE_CODE = 'super_admin'


def _deny_role_read(request):
    """查看角色关联（菜单/用户/权限）允许 role:view 或 role:assign。"""
    uid = getattr(request.user, 'id', None)
    if not uid or not user_has_any_permission(uid, 'role:view', 'role:assign'):
        return deny_without(request, 'role:view')
    return None


def _validate_super_admin_user_assignment(role: SysRole, user_ids: list[int]):
    """超级管理员角色：至少一名用户，且 is_superuser 账号不可移出本角色。"""
    if role.role_code != SUPER_ADMIN_ROLE_CODE:
        return None
    if not user_ids:
        return Response({'code': 400, 'message': '超级管理员角色至少需保留一名用户'}, status=400)
    required_ids = set(
        SysUser.objects.filter(is_superuser=True, status=1).values_list('id', flat=True)
    )
    missing = required_ids - set(user_ids)
    if missing:
        names = list(
            SysUser.objects.filter(id__in=missing).values_list('username', flat=True)
        )
        return Response({
            'code': 400,
            'message': f'以下超级管理员账号不可从本角色移除：{", ".join(names)}',
        }, status=400)
    return None


class RoleViewSet(BaseViewSet):
    queryset = SysRole.objects.all().order_by('sort_order')
    serializer_class = SysRoleSerializer
    filter_backends = [DjangoFilterBackend, SearchFilter]
    search_fields = ['role_name', 'role_code', 'description']
    filterset_fields = ['status']
    action_permissions = {
        'list': 'role:view',
        'retrieve': 'role:view',
        'create': 'role:add',
        'update': 'role:edit',
        'partial_update': 'role:edit',
        'destroy': 'role:delete',
        'stats': 'role:view',
        # 用户管理页筛选/展示角色名：有 user:view 即可拉取下拉列表
        'all': ['role:view', 'user:view'],
        'batch': 'role:delete',
        'status': 'role:edit',
        'sort': 'role:edit',
        'batch_sort': 'role:edit',
    }

    def destroy(self, request, *args, **kwargs):
        role = self.get_object()
        if role.role_code in PROTECTED_ROLE_CODES:
            return Response({'code': 400, 'message': '内置角色不可删除'}, status=400)
        if SysUserRoleRelation.objects.filter(role=role).exists():
            return Response({'code': 400, 'message': '该角色下仍有用户，请先解除用户关联'}, status=400)
        return super().destroy(request, *args, **kwargs)

    @action(detail=False, methods=['get'])
    def stats(self, request):
        total = SysRole.objects.count()
        enabled = SysRole.objects.filter(status=1).count()
        linked_users = SysUserRoleRelation.objects.values('user_id').distinct().count()
        return Response({
            'code': 200,
            'data': {
                'total': total,
                'enabled': enabled,
                'linked_users': linked_users,
            },
        })

    @action(detail=False, methods=['get'])
    def all(self, request):
        roles = SysRole.objects.filter(status=1).order_by('sort_order')
        return Response({'code': 200, 'data': SysRoleSerializer(roles, many=True).data})

    @action(detail=False, methods=['post'])
    def batch(self, request):
        ids = request.data.get('ids', [])
        protected = SysRole.objects.filter(
            id__in=ids, role_code__in=PROTECTED_ROLE_CODES,
        ).values_list('role_code', flat=True)
        if protected:
            return Response({
                'code': 400,
                'message': f'以下内置角色不可删除：{", ".join(protected)}',
            }, status=400)
        if SysUserRoleRelation.objects.filter(role_id__in=ids).exists():
            return Response({'code': 400, 'message': '所选角色仍有关联用户，请先解除关联'}, status=400)
        SysRole.objects.filter(id__in=ids).delete()
        return Response({'code': 200, 'message': '批量删除成功'})

    @action(detail=True, methods=['put'])
    def status(self, request, pk=None):
        role = self.get_object()
        role.status = get_body_field(request.data, 'status', default=role.status)
        role.save()
        return Response({'code': 200, 'message': '状态更新成功'})

    @action(detail=True, methods=['get', 'put'])
    def menus(self, request, pk=None):
        if request.method == 'GET':
            denied = _deny_role_read(request)
        else:
            denied = deny_without(request, 'role:assign')
        if denied:
            return denied
        role = self.get_object()
        if request.method == 'GET':
            menu_ids = SysRoleMenuRelation.objects.filter(role=role).values_list('menu_id', flat=True)
            return Response({'code': 200, 'data': {'menuIds': list(menu_ids)}})
        else:
            denied = deny_locked_role_write(request, role)
            if denied:
                return denied
            menu_ids = expand_menu_ids_with_ancestors(
                get_body_id_list(request.data, 'menuIds', 'menu_ids')
            )
            denied = deny_excess_menus(request.user.id, menu_ids)
            if denied:
                return denied
            SysRoleMenuRelation.objects.filter(role=role).delete()
            SysRoleMenuRelation.objects.bulk_create([
                SysRoleMenuRelation(role=role, menu_id=mid) for mid in menu_ids
            ])
            return Response({'code': 200, 'message': '菜单权限分配成功'})

    @action(detail=True, methods=['get', 'put'])
    def users(self, request, pk=None):
        if request.method == 'GET':
            denied = _deny_role_read(request)
        else:
            denied = deny_without(request, 'role:assign')
        if denied:
            return denied
        role = self.get_object()
        if request.method == 'GET':
            user_ids = SysUserRoleRelation.objects.filter(role=role).values_list('user_id', flat=True)
            return Response({'code': 200, 'data': {'userIds': list(user_ids)}})
        else:
            denied = deny_locked_role_write(request, role)
            if denied:
                return denied
            user_ids = get_body_id_list(request.data, 'userIds', 'user_ids')
            denied = _validate_super_admin_user_assignment(role, user_ids)
            if denied:
                return denied
            SysUserRoleRelation.objects.filter(role=role).delete()
            SysUserRoleRelation.objects.bulk_create([
                SysUserRoleRelation(role=role, user_id=uid) for uid in user_ids
            ])
            return Response({'code': 200, 'message': '用户分配成功'})

    @action(detail=True, methods=['get', 'put'])
    def permissions(self, request, pk=None):
        if request.method == 'GET':
            denied = _deny_role_read(request)
        else:
            denied = deny_without(request, 'role:assign')
        if denied:
            return denied
        role = self.get_object()
        if request.method == 'GET':
            perm_ids = SysRolePermissionRelation.objects.filter(role=role).values_list('permission_id', flat=True)
            return Response({'code': 200, 'data': {'permissionIds': list(perm_ids)}})
        else:
            denied = deny_locked_role_write(request, role)
            if denied:
                return denied
            perm_ids = get_body_id_list(request.data, 'permissionIds', 'permission_ids')
            denied = deny_excess_permissions(request.user.id, perm_ids)
            if denied:
                return denied
            SysRolePermissionRelation.objects.filter(role=role).delete()
            SysRolePermissionRelation.objects.bulk_create([
                SysRolePermissionRelation(role=role, permission_id=pid) for pid in perm_ids
            ])
            return Response({'code': 200, 'message': '权限标识分配成功'})

    @action(detail=True, methods=['put'])
    def sort(self, request, pk=None):
        role = self.get_object()
        role.sort_order = get_body_field(request.data, 'sortOrder', 'sort_order', default=0)
        role.save()
        return Response({'code': 200, 'message': '排序更新成功'})

    @action(detail=False, methods=['post'], url_path='batch-sort')
    def batch_sort(self, request):
        sort_data = request.data
        for item in sort_data:
            SysRole.objects.filter(id=item['id']).update(sort_order=item['sortOrder'])
        return Response({'code': 200, 'message': '批量排序成功'})
