from django.utils import timezone
from rest_framework.decorators import action
from rest_framework.exceptions import PermissionDenied
from rest_framework.response import Response
from rest_framework import status
from rest_framework.filters import SearchFilter
from ..models import *
from ..serializers import *
from .base import BaseViewSet
from ..dept_member_util import (
    approve_join_request,
    assign_users_to_department,
    is_protected_user,
    reject_join_request,
    remove_user_from_department,
    serialize_dept_member,
)
from ..dept_scope_util import (
    has_full_dept_access,
    is_dept_in_scope,
    managed_dept_ids_for_user,
    tree_roots_in_scope,
)


class DepartmentViewSet(BaseViewSet):
    queryset = SysDepartment.objects.select_related('parent', 'leader_user', 'leader_user__department').order_by('sort_order')
    serializer_class = SysDepartmentSerializer
    filter_backends = [SearchFilter]
    search_fields = ['dept_name', 'dept_code', 'leader_user__real_name', 'leader_user__nickname', 'leader_user__username', 'phone', 'email']
    action_permissions = {
        'list': 'dept:view',
        'retrieve': 'dept:view',
        'create': 'dept:add',
        'update': 'dept:edit',
        'partial_update': 'dept:edit',
        'destroy': 'dept:delete',
        'tree': 'dept:view',
        'leader_candidates': 'dept:view',
        'options': 'dept:view',
        'stats': 'dept:view',
        'users': 'dept:view',
        'unassigned_users': 'dept:view',
        'member_candidates': 'dept:view',
        'assign_members': 'dept:member:edit',
        'remove_member': 'dept:member:edit',
        'admins': 'dept:view',
        'update_admins': 'dept:admin:edit',
        'join_requests': 'dept:view',
        'join_options': 'dept:join:apply',
        'my_join_requests': 'dept:join:apply',
        'apply_join': 'dept:join:apply',
        'approve_join_request': 'dept:join:approve',
        'reject_join_request': 'dept:join:approve',
        'status': 'dept:edit',
        'sort': 'dept:edit',
        'batch_sort': 'dept:edit',
    }

    def _scope_ids(self, request):
        return managed_dept_ids_for_user(request.user.id)

    def get_queryset(self):
        qs = super().get_queryset()
        scope_ids = self._scope_ids(self.request)
        if scope_ids is not None:
            qs = qs.filter(id__in=scope_ids)
        return qs

    def get_object(self):
        obj = super().get_object()
        if not is_dept_in_scope(obj.id, self._scope_ids(self.request)):
            raise PermissionDenied('无权访问该部门')
        return obj

    def destroy(self, request, *args, **kwargs):
        dept = self.get_object()
        if dept.children.exists():
            return Response({'code': 400, 'message': '存在子部门，无法删除'}, status=400)
        if SysUser.objects.filter(department=dept).exists():
            return Response({'code': 400, 'message': '部门下存在用户，请先调整用户所属部门'}, status=400)
        return super().destroy(request, *args, **kwargs)

    @action(detail=False, methods=['get'])
    def tree(self, request):
        qs = SysDepartment.objects.all().order_by('sort_order')
        active_only = request.query_params.get('all') != '1'
        keyword = request.query_params.get('search', '').strip()
        scope_ids = self._scope_ids(request)

        if scope_ids is not None:
            qs = qs.filter(id__in=scope_ids)

        if keyword:
            matched = list(qs.filter(dept_name__icontains=keyword))
            ids = set()
            for d in matched:
                ids.add(d.id)
                p = d.parent
                while p:
                    if scope_ids is not None and p.id not in scope_ids:
                        break
                    ids.add(p.id)
                    p = p.parent
            qs = qs.filter(id__in=ids)

        if active_only:
            qs = qs.filter(status=1)

        dept_list = list(qs)
        if scope_ids is not None:
            root_depts = tree_roots_in_scope(dept_list, scope_ids)
        else:
            root_depts = [d for d in dept_list if d.parent_id is None]

        ctx = {'active_only': active_only}
        if scope_ids is not None:
            ctx['scope_ids'] = scope_ids
        return Response({
            'code': 200,
            'data': SysDepartmentSerializer(root_depts, many=True, context=ctx).data,
            'meta': {
                'scoped': scope_ids is not None,
                'full_access': scope_ids is None,
            },
        })

    @action(detail=False, methods=['get'], url_path='leader-candidates')
    def leader_candidates(self, request):
        from ..dept_leader_util import get_leader_candidates, _display_name

        dept_id = request.query_params.get('deptId') or request.query_params.get('dept_id')
        parent_id = request.query_params.get('parentId') or request.query_params.get('parent_id')
        dept = None
        parent = None
        scope_ids = self._scope_ids(request)
        if dept_id:
            dept = SysDepartment.objects.filter(pk=dept_id).first()
            if not dept:
                return Response({'code': 400, 'message': '部门不存在'}, status=400)
            if not is_dept_in_scope(dept.id, scope_ids):
                return Response({'code': 403, 'message': '无权访问该部门'}, status=403)
        elif parent_id:
            parent = SysDepartment.objects.filter(pk=parent_id).first()
            if not parent:
                return Response({'code': 400, 'message': '上级部门不存在'}, status=400)
            if not is_dept_in_scope(parent.id, scope_ids):
                return Response({'code': 403, 'message': '无权访问该部门'}, status=403)

        users = get_leader_candidates(dept=dept, parent=parent)
        data = [{
            'id': u.id,
            'username': u.username,
            'realName': u.real_name,
            'nickname': u.nickname,
            'displayName': _display_name(u),
            'departmentId': u.department_id,
            'departmentName': u.department.dept_name if u.department_id else '',
        } for u in users]
        return Response({'code': 200, 'data': data})

    @action(detail=False, methods=['get'])
    def options(self, request):
        depts = SysDepartment.objects.filter(status=1).order_by('sort_order')
        scope_ids = self._scope_ids(request)
        dept_list = list(depts)
        if scope_ids is not None:
            roots = tree_roots_in_scope(dept_list, scope_ids)
            ctx = {'active_only': True, 'scope_ids': scope_ids}
        else:
            roots = [d for d in dept_list if d.parent_id is None]
            ctx = {'active_only': True}
        return Response({
            'code': 200,
            'data': SysDepartmentSerializer(roots, many=True, context=ctx).data,
        })

    @action(detail=False, methods=['get'])
    def stats(self, request):
        scope_ids = self._scope_ids(request)
        if scope_ids is None:
            data = {
                'total': SysDepartment.objects.count(),
                'enabled': SysDepartment.objects.filter(status=1).count(),
                'disabled': SysDepartment.objects.filter(status=0).count(),
                'user_count': SysUser.objects.exclude(department__isnull=True).count(),
                'unassigned_count': SysUser.objects.filter(department__isnull=True).count(),
                'scoped': False,
            }
        else:
            scoped_qs = SysDepartment.objects.filter(id__in=scope_ids)
            data = {
                'total': scoped_qs.count(),
                'enabled': scoped_qs.filter(status=1).count(),
                'disabled': scoped_qs.filter(status=0).count(),
                'user_count': SysUser.objects.filter(department_id__in=scope_ids).count(),
                'unassigned_count': 0,
                'scoped': True,
            }
        return Response({'code': 200, 'data': data})

    @action(detail=False, methods=['get'], url_path='unassigned-users')
    def unassigned_users(self, request):
        if not has_full_dept_access(request.user.id):
            return Response({'code': 403, 'message': '无权查看未分配部门用户'}, status=403)
        users = SysUser.objects.filter(department__isnull=True).order_by('-status', 'id')
        op_id = request.user.id
        return Response({'code': 200, 'data': [serialize_dept_member(u, operator_id=op_id) for u in users]})

    @action(detail=True, methods=['get'])
    def users(self, request, pk=None):
        dept = self.get_object()
        users = SysUser.objects.filter(department=dept).order_by('-status', 'id')
        op_id = request.user.id
        return Response({'code': 200, 'data': [serialize_dept_member(u, operator_id=op_id) for u in users]})

    @action(detail=True, methods=['get'], url_path='member-candidates')
    def member_candidates(self, request, pk=None):
        from django.db.models import Q
        from ..user_scope_util import scoped_user_dept_ids

        dept = self.get_object()
        users = (
            SysUser.objects.filter(status=1)
            .exclude(department_id=dept.id)
            .select_related('department')
            .order_by('username')
        )
        scope_ids = scoped_user_dept_ids(request.user.id)
        if scope_ids is not None:
            users = users.filter(
                Q(department_id__isnull=True) | Q(department_id__in=scope_ids)
            )
        data = [{
            'id': u.id,
            'username': u.username,
            'nickname': u.nickname,
            'realName': u.real_name,
            'departmentId': u.department_id,
            'departmentName': u.department.dept_name if u.department_id else '',
        } for u in users if not is_protected_user(u)]
        return Response({'code': 200, 'data': data})

    @action(detail=True, methods=['put'], url_path='members')
    def assign_members(self, request, pk=None):
        from ..user_scope_util import is_user_in_scope, scoped_user_dept_ids

        dept = self.get_object()
        user_ids = request.data.get('userIds') or request.data.get('user_ids') or []
        if not isinstance(user_ids, list):
            return Response({'code': 400, 'message': 'userIds 须为数组'}, status=400)
        scope_ids = scoped_user_dept_ids(request.user.id)
        if scope_ids is not None and user_ids:
            for user in SysUser.objects.filter(id__in=user_ids):
                if user.department_id and not is_user_in_scope(user, scope_ids):
                    label = user.real_name or user.nickname or user.username
                    return Response({
                        'code': 403,
                        'message': f'无权调配其他部门用户「{label}」',
                    }, status=403)
        try:
            assign_users_to_department(dept, user_ids)
        except ValueError as exc:
            return Response({'code': 400, 'message': str(exc)}, status=400)
        return Response({'code': 200, 'message': '成员已更新'})

    @action(detail=True, methods=['delete'], url_path=r'members/(?P<user_id>[^/.]+)')
    def remove_member(self, request, pk=None, user_id=None):
        dept = self.get_object()
        try:
            remove_user_from_department(dept, int(user_id))
        except ValueError as exc:
            return Response({'code': 400, 'message': str(exc)}, status=400)
        return Response({'code': 200, 'message': '已移出部门'})

    @action(detail=True, methods=['get'])
    def admins(self, request, pk=None):
        dept = self.get_object()
        users = SysUser.objects.filter(dept_admin_relations__department=dept).order_by('username')
        op_id = request.user.id
        return Response({'code': 200, 'data': [serialize_dept_member(u, operator_id=op_id) for u in users]})

    @action(detail=True, methods=['put'])
    def update_admins(self, request, pk=None):
        dept = self.get_object()
        user_ids = request.data.get('userIds') or request.data.get('user_ids') or []
        if not isinstance(user_ids, list):
            return Response({'code': 400, 'message': 'userIds 须为数组'}, status=400)
        member_ids = set(SysUser.objects.filter(department=dept, id__in=user_ids).values_list('id', flat=True))
        if len(member_ids) != len(set(user_ids)):
            return Response({'code': 400, 'message': '管理员须为本部门成员'}, status=400)
        SysDepartmentAdmin.objects.filter(department=dept).delete()
        SysDepartmentAdmin.objects.bulk_create([
            SysDepartmentAdmin(department=dept, user_id=uid) for uid in user_ids
        ])
        return Response({'code': 200, 'message': '管理员已更新'})

    @action(detail=True, methods=['get'], url_path='join-requests')
    def join_requests(self, request, pk=None):
        dept = self.get_object()
        qs = SysDepartmentJoinRequest.objects.filter(department=dept).select_related('user').order_by('-create_time')
        status_param = request.query_params.get('status')
        if status_param not in (None, ''):
            qs = qs.filter(status=int(status_param))
        data = [{
            'id': r.id,
            'departmentId': r.department_id,
            'userId': r.user_id,
            'username': r.user.username,
            'nickname': r.user.nickname,
            'reason': r.reason,
            'status': r.status,
            'remark': r.remark,
            'createTime': r.create_time,
            'handleTime': r.handle_time,
        } for r in qs]
        return Response({'code': 200, 'data': data})

    @action(detail=False, methods=['get'], url_path='join-options')
    def join_options(self, request):
        """当前用户可申请加入的部门（已启用且开放申请）。"""
        depts = SysDepartment.objects.filter(status=1, allow_join=1).order_by('sort_order')
        data = [{
            'id': d.id,
            'deptName': d.dept_name,
            'deptCode': d.dept_code,
            'parentName': d.parent.dept_name if d.parent_id else '',
            'autoApprove': d.auto_approve,
        } for d in depts]
        return Response({'code': 200, 'data': data})

    @action(detail=False, methods=['get'], url_path='my-join-requests')
    def my_join_requests(self, request):
        user = request.user
        if not isinstance(user, SysUser):
            return Response({'code': 401, 'message': '未登录'}, status=401)
        qs = (
            SysDepartmentJoinRequest.objects.filter(user=user)
            .select_related('department')
            .order_by('-create_time')
        )
        data = [{
            'id': r.id,
            'departmentId': r.department_id,
            'deptName': r.department.dept_name,
            'reason': r.reason,
            'status': r.status,
            'remark': r.remark,
            'createTime': r.create_time,
            'handleTime': r.handle_time,
        } for r in qs]
        return Response({'code': 200, 'data': data})

    @action(detail=False, methods=['post'], url_path='join-requests')
    def apply_join(self, request):
        department_id = request.data.get('departmentId') or request.data.get('department_id')
        reason = (request.data.get('reason') or '').strip()
        if not department_id:
            return Response({'code': 400, 'message': '请选择部门'}, status=400)
        dept = SysDepartment.objects.filter(pk=department_id, status=1).first()
        if not dept:
            return Response({'code': 400, 'message': '部门不存在或已禁用'}, status=400)
        if not dept.allow_join:
            return Response({'code': 400, 'message': '该部门未开放加入申请'}, status=400)
        user = request.user
        if not isinstance(user, SysUser):
            return Response({'code': 401, 'message': '未登录'}, status=401)
        if is_protected_user(user):
            return Response({'code': 400, 'message': '当前账号不可申请变更部门'}, status=400)
        if user.department_id:
            return Response({'code': 400, 'message': '您已有部门，请先联系管理员移出'}, status=400)
        pending = SysDepartmentJoinRequest.objects.filter(
            user=user, department=dept, status=SysDepartmentJoinRequest.STATUS_PENDING,
        ).exists()
        if pending:
            return Response({'code': 400, 'message': '您已提交过申请，请等待审批'}, status=400)

        req = SysDepartmentJoinRequest.objects.create(
            department=dept,
            user=user,
            reason=reason,
        )
        if dept.auto_approve:
            try:
                approve_join_request(req, user, remark='自动审批')
            except ValueError as exc:
                return Response({'code': 400, 'message': str(exc)}, status=400)
            return Response({'code': 200, 'message': '已自动通过并加入部门', 'data': {'id': req.id, 'status': req.status}})

        return Response({
            'code': 200,
            'message': '申请已提交',
            'data': {'id': req.id, 'status': req.status},
        })

    def _deny_join_request_out_of_scope(self, request, req):
        if not is_dept_in_scope(req.department_id, self._scope_ids(request)):
            return Response({'code': 403, 'message': '无权审批该部门的申请'}, status=403)
        return None

    @action(detail=False, methods=['put'], url_path=r'join-requests/(?P<request_id>[^/.]+)/approve')
    def approve_join_request_action(self, request, request_id=None):
        req = SysDepartmentJoinRequest.objects.select_related('user', 'department').filter(pk=request_id).first()
        if not req:
            return Response({'code': 404, 'message': '申请不存在'}, status=404)
        denied = self._deny_join_request_out_of_scope(request, req)
        if denied:
            return denied
        remark = (request.data.get('remark') or '').strip()
        try:
            approve_join_request(req, request.user, remark=remark)
        except ValueError as exc:
            return Response({'code': 400, 'message': str(exc)}, status=400)
        return Response({'code': 200, 'message': '已通过申请'})

    @action(detail=False, methods=['put'], url_path=r'join-requests/(?P<request_id>[^/.]+)/reject')
    def reject_join_request_action(self, request, request_id=None):
        req = SysDepartmentJoinRequest.objects.filter(pk=request_id).first()
        if not req:
            return Response({'code': 404, 'message': '申请不存在'}, status=404)
        denied = self._deny_join_request_out_of_scope(request, req)
        if denied:
            return denied
        remark = (request.data.get('remark') or '').strip()
        try:
            reject_join_request(req, request.user, remark=remark)
        except ValueError as exc:
            return Response({'code': 400, 'message': str(exc)}, status=400)
        return Response({'code': 200, 'message': '已拒绝申请'})

    @action(detail=True, methods=['put'])
    def status(self, request, pk=None):
        dept = self.get_object()
        dept.status = request.data.get('status', dept.status)
        dept.save()
        return Response({'code': 200, 'message': '状态更新成功'})

    @action(detail=True, methods=['put'])
    def sort(self, request, pk=None):
        dept = self.get_object()
        dept.sort_order = request.data.get('sortOrder', 0)
        dept.save()
        return Response({'code': 200, 'message': '排序更新成功'})

    @action(detail=False, methods=['post'], url_path='batch-sort')
    def batch_sort(self, request):
        scope_ids = self._scope_ids(request)
        for item in request.data:
            dept_id = item['id']
            if not is_dept_in_scope(dept_id, scope_ids):
                return Response({'code': 403, 'message': '无权管理该部门'}, status=403)
            SysDepartment.objects.filter(id=dept_id).update(sort_order=item['sortOrder'])
        return Response({'code': 200, 'message': '批量排序成功'})
