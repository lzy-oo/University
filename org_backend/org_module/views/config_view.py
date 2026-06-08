from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.decorators import action
from rest_framework.filters import SearchFilter
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from ..models import *
from ..serializers import *
from .base import BaseViewSet
from .permission_mixin import deny_without

# 内置配置键，禁止删除
PROTECTED_CONFIG_KEYS = frozenset({
    'site_name', 'system_version', 'site_logo', 'footer_text', 'default_password',
})
SENSITIVE_CONFIG_KEYS = frozenset({'default_password'})
BRANDING_CONFIG_KEYS = ('site_name', 'site_logo', 'footer_text')
BRANDING_DEFAULTS = {
    'site_name': '组织架构管理系统',
    'site_logo': '',
    'footer_text': '© 组织架构管理系统',
}


class ConfigViewSet(BaseViewSet):
    queryset = SysConfig.objects.all().order_by('sort_order', 'id')
    serializer_class = SysConfigSerializer
    filter_backends = [DjangoFilterBackend, SearchFilter]
    search_fields = ['config_key', 'config_value', 'description']
    filterset_fields = ['status', 'config_type']
    action_permissions = {
        'list': 'config:view',
        'retrieve': 'config:view',
        'create': 'config:add',
        'update': 'config:edit',
        'partial_update': 'config:edit',
        'destroy': 'config:delete',
        'stats': 'config:view',
        'batch': 'config:delete',
        'sort': 'config:edit',
        'batch_sort': 'config:edit',
        'upload_logo': 'config:edit',
    }

    @action(detail=False, methods=['get'])
    def stats(self, request):
        total = SysConfig.objects.count()
        enabled = SysConfig.objects.filter(status=1).count()
        by_type = {}
        for t, label in [(0, 'string'), (1, 'number'), (2, 'boolean'), (3, 'json')]:
            by_type[label] = SysConfig.objects.filter(config_type=t).count()
        return Response({
            'code': 200,
            'data': {
                'total': total,
                'enabled': enabled,
                'disabled': total - enabled,
                'by_type': by_type,
            },
        })

    @action(detail=False, methods=['post', 'delete'], url_path='upload-logo')
    def upload_logo(self, request):
        """上传或清除系统 Logo，写入 site_logo 配置。"""
        if request.method == 'DELETE':
            row = SysConfig.objects.filter(config_key='site_logo').first()
            if row and row.config_value:
                from ..site_logo_util import delete_site_logo_file
                delete_site_logo_file(row.config_value)
                row.config_value = ''
                row.save(update_fields=['config_value'])
            return Response({'code': 200, 'message': 'Logo 已清除', 'data': {'url': ''}})

        from ..site_logo_util import delete_site_logo_file, save_site_logo

        upload = request.FILES.get('file')
        if not upload:
            return Response({'code': 400, 'message': '请选择图片文件'}, status=400)
        try:
            url = save_site_logo(upload)
        except ValueError as exc:
            return Response({'code': 400, 'message': str(exc)}, status=400)

        row, _ = SysConfig.objects.get_or_create(
            config_key='site_logo',
            defaults={
                'config_value': url,
                'config_type': 0,
                'description': '系统 Logo 图片 URL',
                'sort_order': 2,
                'status': 1,
            },
        )
        if row.config_value and row.config_value != url:
            delete_site_logo_file(row.config_value)
        row.config_value = url
        row.status = 1
        row.save(update_fields=['config_value', 'status'])
        return Response({'code': 200, 'message': 'Logo 上传成功', 'data': {'url': url}})

    @action(detail=False, methods=['get'], url_path='public-branding', permission_classes=[AllowAny])
    def public_branding(self, request):
        """登录页/侧栏品牌信息，无需登录。"""
        rows = {
            r.config_key: r.config_value
            for r in SysConfig.objects.filter(config_key__in=BRANDING_CONFIG_KEYS, status=1)
        }
        return Response({
            'code': 200,
            'data': {
                'site_name': rows.get('site_name') or BRANDING_DEFAULTS['site_name'],
                'site_logo': rows.get('site_logo') or BRANDING_DEFAULTS['site_logo'],
                'footer_text': rows.get('footer_text') or BRANDING_DEFAULTS['footer_text'],
            },
        })

    @action(detail=False, methods=['get'], url_path='by-key')
    def by_key(self, request):
        key = request.query_params.get('key', '')
        code = 'config:edit' if key in SENSITIVE_CONFIG_KEYS else 'config:view'
        denied = deny_without(request, code)
        if denied:
            return denied
        try:
            config = SysConfig.objects.get(config_key=key, status=1)
            return Response({'code': 200, 'data': SysConfigSerializer(config).data})
        except SysConfig.DoesNotExist:
            return Response({'code': 404, 'message': '配置不存在'}, status=404)

    @action(detail=False, methods=['post'])
    def batch(self, request):
        ids = request.data.get('ids', [])
        protected = SysConfig.objects.filter(
            id__in=ids, config_key__in=PROTECTED_CONFIG_KEYS
        ).values_list('config_key', flat=True)
        if protected:
            return Response({
                'code': 400,
                'message': f'以下内置配置不可删除：{", ".join(protected)}',
            }, status=400)
        SysConfig.objects.filter(id__in=ids).delete()
        return Response({'code': 200, 'message': '批量删除成功'})

    @action(detail=True, methods=['put'])
    def sort(self, request, pk=None):
        config = self.get_object()
        config.sort_order = request.data.get('sortOrder', 0)
        config.save(update_fields=['sort_order'])
        return Response({'code': 200, 'message': '排序更新成功'})

    @action(detail=False, methods=['post'], url_path='batch-sort')
    def batch_sort(self, request):
        for item in request.data:
            SysConfig.objects.filter(id=item['id']).update(sort_order=item['sortOrder'])
        return Response({'code': 200, 'message': '批量排序成功'})

    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()
        if instance.config_key in PROTECTED_CONFIG_KEYS:
            return Response({'code': 400, 'message': '内置系统配置不可删除'}, status=400)
        return super().destroy(request, *args, **kwargs)
