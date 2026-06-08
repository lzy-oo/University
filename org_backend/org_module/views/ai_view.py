from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.viewsets import ViewSet

from ..ai_service import chat, get_ai_config
from ..menu_utils import is_super_admin_user
from ..permissions_util import user_has_permission
from .permission_mixin import deny_without


class AiViewSet(ViewSet):
    permission_classes = [IsAuthenticated]

    def _deny_without_ai_use(self, request):
        uid = getattr(request.user, 'id', None)
        if is_super_admin_user(uid) or user_has_permission(uid, 'ai:use'):
            return None
        return deny_without(request, 'ai:use')

    @action(detail=False, methods=['get'])
    def config(self, request):
        denied = self._deny_without_ai_use(request)
        if denied:
            return denied
        return Response({'code': 200, 'data': get_ai_config()})

    @action(detail=False, methods=['post'])
    def chat(self, request):
        denied = self._deny_without_ai_use(request)
        if denied:
            return denied
        messages = request.data.get('messages', [])
        if not isinstance(messages, list):
            return Response({'code': 400, 'message': 'messages 须为数组'}, status=400)
        username = getattr(request.user, 'username', '') or ''
        if hasattr(request.user, 'id'):
            from ..models import SysUser
            try:
                u = SysUser.objects.get(id=request.user.id)
                username = u.nickname or u.username
            except SysUser.DoesNotExist:
                pass
        result = chat(messages, username=username)
        return Response({
            'code': 200,
            'data': {
                'reply': result['reply'],
                'mode': result.get('mode', 'local'),
                'model': result.get('model', ''),
            },
        })
