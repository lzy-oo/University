from rest_framework.decorators import action
from rest_framework.exceptions import PermissionDenied
from rest_framework.response import Response
from ..models import *
from ..serializers import *
from ..export_util import excel_response
from ..permissions_util import user_has_permission
from ..user_scope_util import scoped_usernames_for_operator
from .base import BaseReadOnlyViewSet


class LogViewSet(BaseReadOnlyViewSet):
    queryset = SysLog.objects.all().order_by('-create_time')
    serializer_class = SysLogSerializer
    action_permissions = {
        'list': 'log:view',
        'retrieve': 'log:view',
        'stats': 'log:view',
        'clear': 'log:clear',
    }

    def _scoped_usernames(self, request):
        uid = getattr(request.user, 'id', None)
        return scoped_usernames_for_operator(uid) if uid else set()

    def _apply_scope(self, request, qs):
        names = self._scoped_usernames(request)
        if names is not None:
            qs = qs.filter(username__in=names)
        return qs

    def get_queryset(self):
        return self._apply_scope(self.request, super().get_queryset())

    def get_object(self):
        obj = super().get_object()
        names = self._scoped_usernames(self.request)
        if names is not None and obj.username not in names:
            raise PermissionDenied('无权查看该日志')
        return obj

    def _filter_logs(self, request):
        qs = self._apply_scope(request, SysLog.objects.all().order_by('-create_time'))
        username = (request.query_params.get('username') or '').strip()
        module = (request.query_params.get('module') or '').strip()
        status = request.query_params.get('status')
        start = request.query_params.get('startTime') or request.query_params.get('start_time')
        end = request.query_params.get('endTime') or request.query_params.get('end_time')
        if username:
            qs = qs.filter(username__icontains=username)
        if module:
            qs = qs.filter(module=module)
        if status not in (None, ''):
            qs = qs.filter(status=int(status))
        if start:
            qs = qs.filter(create_time__date__gte=start[:10])
        if end:
            qs = qs.filter(create_time__date__lte=end[:10])
        return qs

    @action(detail=False, methods=['get'])
    def stats(self, request):
        names = self._scoped_usernames(request)
        return Response({
            'code': 200,
            'data': {'scoped': names is not None},
        })

    @action(detail=False, methods=['delete'])
    def clear(self, request):
        qs = self._apply_scope(request, SysLog.objects.all())
        deleted, _ = qs.delete()
        return Response({'code': 200, 'message': f'已清空 {deleted} 条日志'})

    @action(detail=False, methods=['get'])
    def export(self, request):
        uid = getattr(request.user, 'id', None)
        if not uid or not user_has_permission(uid, 'log:export'):
            return Response({'code': 403, 'message': '无权导出日志'}, status=403)
        qs = self._filter_logs(request)[:10000]
        headers = ['ID', '操作用户', '模块', '操作', '请求URL', '方法', 'IP', '耗时(ms)', '状态', '操作时间']
        status_map = {1: '成功', 0: '失败'}
        rows = []
        for log in qs:
            rows.append([
                log.id,
                log.username,
                log.module,
                log.operation,
                log.request_url,
                log.request_method,
                log.ip,
                log.duration,
                status_map.get(log.status, ''),
                log.create_time.strftime('%Y-%m-%d %H:%M:%S') if log.create_time else '',
            ])
        return excel_response('操作日志.xlsx', headers, rows)
