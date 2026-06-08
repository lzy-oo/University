"""ViewSet 按 action 校验 permission_code。"""
from rest_framework.exceptions import PermissionDenied

from ..permissions_util import user_has_any_permission, user_has_permission

# 无需登录或已在 action 上声明 AllowAny 的接口
PUBLIC_ACTIONS = frozenset({'login', 'register', 'public_branding'})


def deny_without(request, code: str):
    """无权限时返回 403 Response，否则 None。"""
    from rest_framework.response import Response

    uid = getattr(request.user, 'id', None)
    if not uid or not user_has_permission(uid, code):
        return Response({'code': 403, 'message': '无权执行此操作'}, status=403)
    return None


class ActionPermissionMixin:
    """子类设置 action_permissions = {'list': 'user:view', 'batch': ['a', 'b'], ...}"""

    action_permissions: dict[str, str | list[str] | None] = {}

    def initial(self, request, *args, **kwargs):
        super().initial(request, *args, **kwargs)
        action = getattr(self, 'action', None)
        if action in PUBLIC_ACTIONS:
            return
        codes = self.action_permissions.get(action)
        if codes is None:
            return
        if isinstance(codes, str):
            codes = [codes]
        uid = getattr(request.user, 'id', None)
        if not uid or not user_has_any_permission(uid, *codes):
            raise PermissionDenied(detail='无权执行此操作')
