from rest_framework.decorators import action
from rest_framework.response import Response
from ..models import SysNotification, SysUser
from ..serializers import SysNotificationSerializer
from .base import BaseViewSet


class NotificationViewSet(BaseViewSet):
    queryset = SysNotification.objects.all().order_by('-create_time')
    serializer_class = SysNotificationSerializer

    def get_queryset(self):
        uid = getattr(self.request.user, 'id', None)
        if not uid:
            return SysNotification.objects.none()
        return SysNotification.objects.filter(user_id=uid).order_by('-create_time')

    def list(self, request, *args, **kwargs):
        qs = self.filter_queryset(self.get_queryset())[:50]
        data = SysNotificationSerializer(qs, many=True).data
        unread = self.get_queryset().filter(is_read=False).count()
        return Response({'code': 200, 'data': {'records': data, 'unread': unread}})

    @action(detail=False, methods=['get'], url_path='unread-count')
    def unread_count(self, request):
        uid = getattr(request.user, 'id', None)
        if not uid:
            return Response({'code': 200, 'data': {'count': 0}})
        count = SysNotification.objects.filter(user_id=uid, is_read=False).count()
        return Response({'code': 200, 'data': {'count': count}})

    @action(detail=True, methods=['put'], url_path='read')
    def mark_read(self, request, pk=None):
        note = self.get_object()
        note.is_read = True
        note.save(update_fields=['is_read'])
        return Response({'code': 200, 'message': '已标记已读'})

    @action(detail=False, methods=['put'], url_path='read-all')
    def read_all(self, request):
        uid = getattr(request.user, 'id', None)
        if uid:
            SysNotification.objects.filter(user_id=uid, is_read=False).update(is_read=True)
        return Response({'code': 200, 'message': '已全部标记已读'})


def ensure_welcome_notification(user_id: int):
    """为新用户或演示环境确保至少有一条通知。"""
    if SysNotification.objects.filter(user_id=user_id).exists():
        return
    SysNotification.objects.create(
        user_id=user_id,
        title='欢迎使用组织架构管理系统',
        content='您可以在个人中心配置界面偏好，在仪表盘查看系统运行态势。',
        notify_type=SysNotification.TYPE_SYSTEM,
    )
