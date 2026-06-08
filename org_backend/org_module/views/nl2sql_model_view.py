from django.utils import timezone
from rest_framework.decorators import action
from rest_framework.response import Response

from ..llm_adapter import test_model_connection
from ..models import Nl2sqlModel
from ..nl2sql_serializers import Nl2sqlModelSerializer
from .base import BaseViewSet


class Nl2sqlModelViewSet(BaseViewSet):
    queryset = Nl2sqlModel.objects.all().order_by('-is_default', 'id')
    serializer_class = Nl2sqlModelSerializer
    filterset_fields = ['status', 'provider', 'model_purpose']
    search_fields = ['model_name', 'api_base', 'remark']
    action_permissions = {
        'list': 'nl2sql:model',
        'retrieve': 'nl2sql:model',
        'create': 'nl2sql:model',
        'update': 'nl2sql:model',
        'partial_update': 'nl2sql:model',
        'destroy': 'nl2sql:model',
        'test': 'nl2sql:model',
        'set_default': 'nl2sql:model',
        'options': 'nl2sql:model',
    }

    @action(detail=True, methods=['post'])
    def test(self, request, pk=None):
        model = self.get_object()
        ok, msg = test_model_connection(model)
        return Response({'code': 200 if ok else 400, 'message': msg, 'data': {'ok': ok}})

    @action(detail=True, methods=['put'], url_path='set-default')
    def set_default(self, request, pk=None):
        model = self.get_object()
        Nl2sqlModel.objects.filter(model_purpose=model.model_purpose).update(is_default=False)
        model.is_default = True
        model.save(update_fields=['is_default', 'update_time'])
        return Response({'code': 200, 'message': '已设为默认模型'})
