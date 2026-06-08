from django.utils import timezone
from rest_framework.decorators import action
from rest_framework.response import Response

from ..models import Nl2sqlDatasource
from ..nl2sql_serializers import Nl2sqlDatasourceSerializer
from ..schema_service import list_tables, test_datasource
from .base import BaseViewSet


class Nl2sqlDatasourceViewSet(BaseViewSet):
    queryset = Nl2sqlDatasource.objects.all().order_by('id')
    serializer_class = Nl2sqlDatasourceSerializer
    filterset_fields = ['status', 'db_type']
    search_fields = ['ds_name', 'host', 'database_name']
    action_permissions = {
        'list': 'nl2sql:ds',
        'retrieve': 'nl2sql:ds',
        'create': 'nl2sql:ds',
        'update': 'nl2sql:ds',
        'partial_update': 'nl2sql:ds',
        'destroy': 'nl2sql:ds',
        'test': 'nl2sql:ds',
        'tables': 'nl2sql:ds',
        'options': 'nl2sql:ds',
    }

    @action(detail=True, methods=['post'])
    def test(self, request, pk=None):
        ds = self.get_object()
        ok, msg = test_datasource(ds)
        ds.last_test_at = timezone.now()
        ds.last_test_ok = ok
        ds.save(update_fields=['last_test_at', 'last_test_ok', 'update_time'])
        return Response({'code': 200 if ok else 400, 'message': msg, 'data': {'ok': ok}})

    @action(detail=True, methods=['get'])
    def tables(self, request, pk=None):
        ds = self.get_object()
        try:
            tables = list_tables(ds)
            return Response({'code': 200, 'data': tables})
        except Exception as e:
            return Response({'code': 400, 'message': str(e)[:200]}, status=400)
