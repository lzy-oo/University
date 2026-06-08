import re
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.decorators import action
from rest_framework.filters import SearchFilter
from rest_framework.response import Response
from ..models import SysDictType, SysDictData
from ..serializers import SysDictTypeSerializer, SysDictDataSerializer
from .base import BaseViewSet


class DictTypeViewSet(BaseViewSet):
    queryset = SysDictType.objects.all().order_by('dict_type')
    serializer_class = SysDictTypeSerializer
    filter_backends = [DjangoFilterBackend, SearchFilter]
    search_fields = ['dict_name', 'dict_type', 'description']
    filterset_fields = ['status']
    action_permissions = {
        'list': 'dict:view',
        'retrieve': 'dict:view',
        'create': 'dict:add',
        'update': 'dict:edit',
        'partial_update': 'dict:edit',
        'destroy': 'dict:delete',
        'stats': 'dict:view',
        'all': 'dict:view',
        'batch': 'dict:delete',
    }

    @action(detail=False, methods=['get'])
    def stats(self, request):
        type_total = SysDictType.objects.count()
        data_total = SysDictData.objects.count()
        return Response({
            'code': 200,
            'data': {
                'type_total': type_total,
                'type_enabled': SysDictType.objects.filter(status=1).count(),
                'data_total': data_total,
                'data_enabled': SysDictData.objects.filter(status=1).count(),
            },
        })

    @action(detail=False, methods=['get'])
    def all(self, request):
        qs = SysDictType.objects.filter(status=1).order_by('dict_type')
        return Response({'code': 200, 'data': SysDictTypeSerializer(qs, many=True).data})

    @action(detail=False, methods=['post'])
    def batch(self, request):
        ids = request.data.get('ids', [])
        for tid in ids:
            dtype = SysDictType.objects.filter(id=tid).first()
            if dtype:
                SysDictData.objects.filter(dict_type=dtype).delete()
        SysDictType.objects.filter(id__in=ids).delete()
        return Response({'code': 200, 'message': '批量删除成功'})

    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()
        SysDictData.objects.filter(dict_type=instance).delete()
        return super().destroy(request, *args, **kwargs)


class DictDataViewSet(BaseViewSet):
    queryset = SysDictData.objects.select_related('dict_type').all().order_by('sort_order', 'id')
    serializer_class = SysDictDataSerializer
    filter_backends = [DjangoFilterBackend, SearchFilter]
    search_fields = ['dict_label', 'dict_value', 'remark']
    filterset_fields = ['status', 'dict_type']
    action_permissions = {
        'list': 'dict:view',
        'retrieve': 'dict:view',
        'create': 'dict:add',
        'update': 'dict:edit',
        'partial_update': 'dict:edit',
        'destroy': 'dict:delete',
        'batch': 'dict:delete',
        'by_type': 'dict:view',
    }

    @action(detail=False, methods=['get'], url_path='by-type')
    def by_type(self, request):
        """按类型编码获取启用中的字典项（供下拉框等使用）"""
        type_code = request.query_params.get('type', '').strip()
        if not type_code:
            return Response({'code': 400, 'message': '请提供 type 参数'}, status=400)
        try:
            dtype = SysDictType.objects.get(dict_type=type_code, status=1)
        except SysDictType.DoesNotExist:
            return Response({'code': 200, 'data': []})
        items = SysDictData.objects.filter(dict_type=dtype, status=1).order_by('sort_order', 'id')
        return Response({
            'code': 200,
            'data': [{
                'label': d.dict_label,
                'value': d.dict_value,
                'cssClass': d.css_class,
                'isDefault': d.is_default,
            } for d in items],
        })

    @action(detail=False, methods=['post'])
    def batch(self, request):
        ids = request.data.get('ids', [])
        SysDictData.objects.filter(id__in=ids).delete()
        return Response({'code': 200, 'message': '批量删除成功'})
