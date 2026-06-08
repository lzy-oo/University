from rest_framework.views import exception_handler
from rest_framework.response import Response

_FIELD_LABELS = {
    'menu_name': '菜单名称',
    'path': '路由路径',
    'component': '组件路径',
    'icon': '图标',
    'permission': '权限标识',
    'parent': '上级菜单',
    'parent_id': '上级菜单',
}


def _format_validation_detail(detail) -> str:
    if isinstance(detail, dict):
        parts = []
        for field, errors in detail.items():
            label = _FIELD_LABELS.get(field, field)
            if isinstance(errors, list):
                text = '；'.join(str(e) for e in errors)
            else:
                text = str(errors)
            parts.append(f'{label}{text}')
        return '；'.join(parts) if parts else '请求参数有误'
    if isinstance(detail, list):
        return '；'.join(str(e) for e in detail)
    return str(detail)


def custom_exception_handler(exc, context):
    response = exception_handler(exc, context)
    if response is not None:
        if hasattr(exc, 'detail'):
            message = _format_validation_detail(exc.detail)
        else:
            message = str(exc)
        status_code = response.status_code
        body_code = 403 if status_code == 403 else status_code
        return Response({
            'code': body_code,
            'message': message,
            'data': None,
        }, status=status_code)
    return None
