import time
import logging

from .request_log_util import safe_request_params

logger = logging.getLogger('org_module')


class OperationLogMiddleware:
    """操作日志中间件 —— 仅记录模块相关请求"""

    MODULE_MAP = {
        '/api/user': '用户管理',
        '/api/role': '角色管理',
        '/api/menu': '菜单管理',
        '/api/permission': '权限管理',
        '/api/department': '部门管理',
        '/api/log': '日志管理',
        '/api/config': '系统配置',
        '/api/dict-type': '字典管理',
        '/api/dict-data': '字典管理',
        '/api/ai': 'AI助手',
    }

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        start_time = time.time()
        response = self.get_response(request)
        duration = int((time.time() - start_time) * 1000)

        module = self._get_module(request.path)
        # AI 对话频繁调用，不记入操作日志
        if request.path.startswith('/api/ai'):
            return response
        if module and request.method in ['POST', 'PUT', 'DELETE']:
            try:
                from .models import SysLog
                SysLog.objects.create(
                    username=self._get_username(request),
                    module=module,
                    operation=self._get_operation(request.method),
                    request_url=request.path,
                    request_method=request.method,
                    request_params=safe_request_params(request),
                    ip=self._get_ip(request),
                    duration=duration,
                    status=1 if response.status_code < 400 else 0,
                )
            except Exception as e:
                logger.error(f'操作日志记录失败: {e}')

        return response

    def _get_module(self, path):
        for prefix, name in self.MODULE_MAP.items():
            if path.startswith(prefix):
                return name
        return None

    def _get_operation(self, method):
        return {'POST': '新增', 'PUT': '修改', 'DELETE': '删除', 'PATCH': '修改'}.get(method, '其他')

    def _get_username(self, request):
        if hasattr(request, 'user') and hasattr(request.user, 'id'):
            return request.user.username if hasattr(request.user, 'username') else str(request.user)
        return 'anonymous'

    def _get_ip(self, request):
        x_forwarded = request.META.get('HTTP_X_FORWARDED_FOR')
        return x_forwarded.split(',')[0].strip() if x_forwarded else request.META.get('REMOTE_ADDR', '')
