import hashlib
import uuid
from django.contrib.auth.hashers import make_password, check_password
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import AllowAny
from rest_framework_simplejwt.tokens import RefreshToken
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import SearchFilter
from .base import BaseViewSet
from ..models import *
from ..serializers import *
from ..permissions_util import user_has_permission
from ..menu_utils import is_super_admin_user, user_role_codes
from ..user_scope_util import has_full_user_access, is_user_in_scope, scoped_user_dept_ids
from ..role_seed_data import DASHBOARD_ROLE_CODES
from ..body_util import get_body_id_list
from ..export_util import excel_response
from ..dashboard_stats_util import (
    apply_scoped_dashboard,
    build_dashboard_stats,
    filter_local_date,
    filter_local_date_from,
)


def _user_is_online(user, minutes=30) -> bool:
    from datetime import timedelta
    from django.utils import timezone
    if not user.last_login_time:
        return False
    return user.last_login_time >= timezone.now() - timedelta(minutes=minutes)


def is_protected_sys_user(user) -> bool:
    """超级管理员账号禁止被他人修改/删除。"""
    if user.username in ('admin', '管理员') or user.is_superuser:
        return True
    return SysUserRoleRelation.objects.filter(user_id=user.id, role__role_code='super_admin').exists()


class UserViewSet(BaseViewSet):
    # 启用(1)在前、禁用(0)在后；同状态内按 id 升序
    queryset = SysUser.objects.select_related('department').all().order_by('-status', 'id')
    serializer_class = SysUserSerializer
    filter_backends = [DjangoFilterBackend, SearchFilter]
    search_fields = ['username', 'nickname', 'real_name', 'email', 'telephone']
    filterset_fields = ['status', 'department', 'gender']
    action_permissions = {
        'retrieve': 'user:view',
        'stats': 'user:view',
        'status': 'user:edit',
        'reset_password': 'user:edit',
    }

    def _deny_without(self, request, code: str):
        from .permission_mixin import deny_without
        return deny_without(request, code)

    def _scope_dept_ids(self, request):
        return scoped_user_dept_ids(request.user.id)

    def _deny_user_out_of_scope(self, request, user: SysUser):
        if not is_user_in_scope(user, self._scope_dept_ids(request)):
            return Response({'code': 403, 'message': '无权访问该用户'}, status=403)
        return None

    def get_serializer_context(self):
        ctx = super().get_serializer_context()
        ctx['request'] = self.request
        return ctx

    def list(self, request, *args, **kwargs):
        denied = self._deny_without(request, 'user:view')
        if denied:
            return denied
        return super().list(request, *args, **kwargs)

    def create(self, request, *args, **kwargs):
        denied = self._deny_without(request, 'user:add')
        if denied:
            return denied
        dept_id = request.data.get('departmentId') or request.data.get('department_id')
        if dept_id is not None:
            from ..dept_scope_util import is_dept_in_scope
            scope_ids = self._scope_dept_ids(request)
            if not is_dept_in_scope(int(dept_id), scope_ids):
                return Response({'code': 403, 'message': '无权将用户分配到该部门'}, status=403)
        return super().create(request, *args, **kwargs)

    def update(self, request, *args, **kwargs):
        denied = self._deny_without(request, 'user:edit')
        if denied:
            return denied
        instance = self.get_object()
        if is_protected_sys_user(instance):
            return Response({'code': 400, 'message': '超级管理员禁止操作'}, status=400)
        scope_denied = self._deny_user_out_of_scope(request, instance)
        if scope_denied:
            return scope_denied
        dept_id = request.data.get('departmentId') or request.data.get('department_id')
        if dept_id is not None:
            from ..dept_scope_util import is_dept_in_scope
            scope_ids = self._scope_dept_ids(request)
            if not is_dept_in_scope(int(dept_id), scope_ids):
                return Response({'code': 403, 'message': '无权将用户分配到该部门'}, status=403)
        return super().update(request, *args, **kwargs)

    def get_queryset(self):
        qs = super().get_queryset()
        scope_ids = self._scope_dept_ids(self.request)
        if scope_ids is not None:
            qs = qs.filter(department_id__in=scope_ids)
        role_id = self.request.query_params.get('roleId') or self.request.query_params.get('role_id')
        if role_id:
            qs = qs.filter(sysuserrolerelation__role_id=role_id).distinct()
        return qs

    def get_object(self):
        obj = super().get_object()
        if not is_user_in_scope(obj, self._scope_dept_ids(self.request)):
            from rest_framework.exceptions import PermissionDenied
            raise PermissionDenied('无权访问该用户')
        return obj

    def destroy(self, request, *args, **kwargs):
        denied = self._deny_without(request, 'user:delete')
        if denied:
            return denied
        instance = self.get_object()
        if is_protected_sys_user(instance):
            return Response({'code': 400, 'message': '不能删除超级管理员账号'}, status=400)
        return super().destroy(request, *args, **kwargs)

    @action(detail=False, methods=['get'])
    def stats(self, request):
        scope_ids = self._scope_dept_ids(request)
        if scope_ids is None:
            qs = SysUser.objects.all()
            scoped = False
        else:
            qs = SysUser.objects.filter(department_id__in=scope_ids)
            scoped = True
            scope_empty = len(scope_ids) == 0
        total = qs.count()
        enabled = qs.filter(status=1).count()
        with_role = qs.filter(sysuserrolerelation__isnull=False).distinct().count()
        data = {
            'total': total,
            'enabled': enabled,
            'with_role': with_role,
            'no_role': total - with_role,
            'scoped': scoped,
        }
        if scoped:
            data['scope_empty'] = scope_empty
        return Response({'code': 200, 'data': data})

    @action(detail=False, methods=['post'], permission_classes=[AllowAny])
    def login(self, request):
        from ..login_throttle_util import check_login_allowed, clear_login_attempts, record_login_failure

        ser = LoginSerializer(data=request.data)
        ser.is_valid(raise_exception=True)
        username = ser.validated_data['username']
        password = ser.validated_data['password']
        client_ip = request.META.get('REMOTE_ADDR', '') or 'unknown'

        locked_msg = check_login_allowed(client_ip, username)
        if locked_msg:
            return Response({'code': 429, 'message': locked_msg}, status=429)

        try:
            user = SysUser.objects.get(username=username, status=1)
        except SysUser.DoesNotExist:
            record_login_failure(client_ip, username)
            return Response({'code': 400, 'message': '用户名或密码错误'}, status=400)

        if not check_password(password, user.password_hash):
            record_login_failure(client_ip, username)
            return Response({'code': 400, 'message': '用户名或密码错误'}, status=400)

        clear_login_attempts(client_ip, username)

        refresh = RefreshToken()
        refresh['user_id'] = user.id
        access_token = refresh.access_token
        access_token['user_id'] = user.id
        access_token['tv'] = user.token_version

        role_qs = SysRole.objects.filter(sysuserrolerelation__user=user).order_by('sort_order')
        roles = list(role_qs.values_list('role_code', flat=True))
        role_names = list(role_qs.values_list('role_name', flat=True))
        permissions = SysPermission.objects.filter(
            sysrolepermissionrelation__role__sysuserrolerelation__user=user,
            status=1,
        ).values_list('permission_code', flat=True).distinct()

        from django.utils import timezone
        user.last_login_time = timezone.now()
        user.save(update_fields=['last_login_time'])
        try:
            SysLog.objects.create(
                username=user.username,
                module='认证中心',
                operation='登录',
                request_url='/api/user/login/',
                request_method='POST',
                ip=request.META.get('REMOTE_ADDR', ''),
                duration=0,
                status=1,
            )
        except Exception:
            pass
        try:
            from .notification_view import ensure_welcome_notification
            ensure_welcome_notification(user.id)
        except Exception:
            pass

        return Response({
            'code': 200,
            'message': '登录成功',
            'data': {
                'accessToken': str(access_token),
                'refreshToken': str(refresh),
                'user': {
                    'id': user.id,
                    'username': user.username,
                    'nickname': user.nickname,
                    'avatar': user.avatar or '',
                    'roles': roles,
                    'roleNames': role_names,
                    'permissions': list(permissions),
                    'mustChangePassword': bool(user.must_change_password),
                }
            }
        })

    @action(detail=False, methods=['post'], permission_classes=[AllowAny])
    def register(self, request):
        from ..password_template_util import validate_password_strength

        enabled_row = SysConfig.objects.filter(config_key='enable_register', status=1).first()
        if not enabled_row or str(enabled_row.config_value).lower() not in ('true', '1', 'yes'):
            return Response({'code': 403, 'message': '系统未开放自助注册'}, status=403)
        username = request.data.get('username')
        password = request.data.get('password')
        nickname = request.data.get('nickname', username)
        if not username or not password:
            return Response({'code': 400, 'message': '用户名和密码必填'}, status=400)
        pwd_err = validate_password_strength(password)
        if pwd_err:
            return Response({'code': 400, 'message': pwd_err}, status=400)
        if SysUser.objects.filter(username=username).exists():
            return Response({'code': 400, 'message': '用户名已存在'}, status=400)
        user = SysUser.objects.create(
            username=username,
            nickname=nickname,
            password_hash=make_password(password),
        )
        return Response({'code': 200, 'message': '注册成功', 'data': SysUserSerializer(user).data})

    @action(detail=False, methods=['post'])
    def batch(self, request):
        denied = self._deny_without(request, 'user:delete')
        if denied:
            return denied
        ids = get_body_id_list(request.data, 'ids')
        scope_ids = self._scope_dept_ids(request)
        candidates = SysUser.objects.filter(id__in=ids)
        if scope_ids is not None:
            candidates = candidates.filter(department_id__in=scope_ids)
        to_delete = [u.id for u in candidates if not is_protected_sys_user(u)]
        SysUser.objects.filter(id__in=to_delete).delete()
        return Response({'code': 200, 'message': '批量删除成功'})

    @action(detail=True, methods=['put'])
    def status(self, request, pk=None):
        user = self.get_object()
        denied = self._deny_user_out_of_scope(request, user)
        if denied:
            return denied
        if is_protected_sys_user(user):
            return Response({'code': 400, 'message': '超级管理员禁止操作'}, status=400)
        user.status = request.data.get('status', user.status)
        user.save()
        return Response({'code': 200, 'message': '状态更新成功'})

    @action(detail=False, methods=['put'], url_path='reset-password')
    def reset_password(self, request):
        user_id = request.data.get('userId')
        try:
            user = SysUser.objects.get(id=user_id)
        except SysUser.DoesNotExist:
            return Response({'code': 400, 'message': '用户不存在'}, status=400)
        denied = self._deny_user_out_of_scope(request, user)
        if denied:
            return denied
        if is_protected_sys_user(user):
            return Response({'code': 400, 'message': '超级管理员禁止操作'}, status=400)
        from ..token_version_util import bump_token_version

        new_password = uuid.uuid4().hex[:8]
        user.password_hash = make_password(new_password)
        user.must_change_password = True
        bump_token_version(user)
        return Response({
            'code': 200,
            'message': '密码已重置，请通过安全渠道告知用户并督促其首次登录后修改',
        })

    @action(detail=False, methods=['put'], url_path='update-password')
    def update_password(self, request):
        from ..password_template_util import validate_password_strength

        old = request.data.get('oldPassword')
        new = request.data.get('newPassword')
        user = SysUser.objects.get(id=request.user.id)  # request.user set by our auth
        if not check_password(old, user.password_hash):
            return Response({'code': 400, 'message': '原密码错误'}, status=400)
        pwd_err = validate_password_strength(new or '')
        if pwd_err:
            return Response({'code': 400, 'message': pwd_err}, status=400)
        from ..token_version_util import bump_token_version

        user.password_hash = make_password(new)
        user.must_change_password = False
        bump_token_version(user)
        return Response({'code': 200, 'message': '密码修改成功'})

    @action(detail=False, methods=['put'], url_path='force-change-password')
    def force_change_password(self, request):
        """首次登录强制改密：仅需新密码。"""
        from ..password_template_util import validate_password_strength

        new = request.data.get('newPassword')
        user = SysUser.objects.get(id=request.user.id)
        if not user.must_change_password:
            return Response({'code': 400, 'message': '当前账号无需强制改密'}, status=400)
        pwd_err = validate_password_strength(new or '')
        if pwd_err:
            return Response({'code': 400, 'message': pwd_err}, status=400)
        from ..token_version_util import bump_token_version

        user.password_hash = make_password(new)
        user.must_change_password = False
        bump_token_version(user)
        return Response({'code': 200, 'message': '密码设置成功'})

    @action(detail=False, methods=['post', 'delete'], url_path='upload-avatar')
    def upload_avatar(self, request):
        """上传或清除当前用户头像。"""
        from ..avatar_util import delete_avatar_file, save_user_avatar

        user = SysUser.objects.get(id=request.user.id)
        if request.method == 'DELETE':
            if user.avatar:
                delete_avatar_file(user.avatar)
            user.avatar = ''
            user.save(update_fields=['avatar'])
            return Response({'code': 200, 'message': '头像已清除', 'data': {'url': ''}})

        upload = request.FILES.get('file')
        if not upload:
            return Response({'code': 400, 'message': '请选择图片文件'}, status=400)
        try:
            if user.avatar:
                delete_avatar_file(user.avatar)
            url = save_user_avatar(user.id, upload)
            user.avatar = url
            user.save(update_fields=['avatar'])
            return Response({'code': 200, 'message': '头像已更新', 'data': {'url': url}})
        except ValueError as exc:
            return Response({'code': 400, 'message': str(exc)}, status=400)

    @action(detail=False, methods=['get', 'put'])
    def profile(self, request):
        if request.method == 'GET':
            user = SysUser.objects.select_related('department').get(id=request.user.id)
            roles = SysRole.objects.filter(
                sysuserrolerelation__user=user
            ).values_list('role_code', flat=True)
            role_names = SysRole.objects.filter(
                sysuserrolerelation__user=user
            ).values_list('role_name', flat=True)
            permissions = SysPermission.objects.filter(
                sysrolepermissionrelation__role__sysuserrolerelation__user=user,
                status=1,
            ).values_list('permission_code', flat=True).distinct()
            return Response({'code': 200, 'data': {
                'id': user.id,
                'username': user.username,
                'nickname': user.nickname,
                'realName': user.real_name,
                'avatar': user.avatar,
                'roles': list(roles),
                'roleNames': list(role_names),
                'permissions': list(permissions),
                'email': user.email,
                'telephone': user.telephone,
                'departmentId': user.department_id,
                'departmentName': user.department.dept_name if user.department else '',
                'position': user.position or '',
                'createTime': user.create_time,
                'lastLoginTime': user.last_login_time,
                'online': _user_is_online(user),
                'mustChangePassword': bool(user.must_change_password),
            }})
        else:
            user = SysUser.objects.get(id=request.user.id)
            for field in ['nickname', 'real_name', 'email', 'telephone', 'position']:
                key = field
                camel = {'real_name': 'realName'}.get(field, field)
                if camel in request.data:
                    setattr(user, field, request.data[camel])
                elif field in request.data:
                    setattr(user, field, request.data[field])
            user.save()
            return Response({'code': 200, 'message': '保存成功'})

    @action(detail=False, methods=['get'], url_path='profile-logs')
    def profile_logs(self, request):
        """当前用户操作日志"""
        user = SysUser.objects.get(id=request.user.id)
        logs = SysLog.objects.filter(username=user.username).order_by('-create_time')[:50]
        return Response({
            'code': 200,
            'data': SysLogSerializer(logs, many=True).data,
        })

    @action(detail=False, methods=['get'], url_path='import-template')
    def import_template(self, request):
        denied = self._deny_without(request, 'user:import')
        if denied:
            return denied
        from ..user_import_util import template_rows
        headers, rows = template_rows()
        note = [
            '填写说明：带*为必填；性别填未知/男/女；状态填启用/禁用；角色多个用顿号分隔；'
            '初始密码留空且 default_password 配置启用时按模板生成（如 {username}@Org26）并须首次登录改密',
        ]
        return excel_response('用户导入模板.xlsx', headers, rows + [note])

    @action(detail=False, methods=['post'], url_path='import-users')
    def import_users(self, request):
        denied = self._deny_without(request, 'user:import')
        if denied:
            return denied
        upload = request.FILES.get('file')
        if not upload:
            return Response({'code': 400, 'message': '请上传 Excel 文件'}, status=400)
        name = (upload.name or '').lower()
        if not name.endswith(('.xlsx', '.xls')):
            return Response({'code': 400, 'message': '仅支持 .xlsx / .xls 文件'}, status=400)
        mode = request.query_params.get('mode', 'upsert')
        if mode not in ('upsert', 'create'):
            mode = 'upsert'
        from ..user_import_util import parse_and_import
        operator = getattr(request.user, 'username', '') or ''
        try:
            result = parse_and_import(
                upload,
                mode=mode,
                operator_username=operator,
                operator_id=request.user.id,
            )
        except ValueError as e:
            return Response({'code': 400, 'message': str(e)}, status=400)
        msg = '导入完成'
        if result['failure'] and result['success']:
            msg = '部分导入成功'
        elif result['failure'] and not result['success']:
            msg = '导入失败'
        return Response({'code': 200, 'message': msg, 'data': result})

    @action(detail=False, methods=['post'], url_path='import-error-report')
    def import_error_report(self, request):
        denied = self._deny_without(request, 'user:import')
        if denied:
            return denied
        errors = request.data.get('errors') or []
        headers = ['行号', '错误原因']
        rows = [[e.get('row', ''), e.get('message', '')] for e in errors]
        return excel_response('用户导入错误报告.xlsx', headers, rows)

    @action(detail=False, methods=['get'])
    def export(self, request):
        denied = self._deny_without(request, 'user:export')
        if denied:
            return denied
        qs = self.filter_queryset(self.get_queryset())[:5000]
        gender_map = {0: '未知', 1: '男', 2: '女'}
        status_map = {1: '启用', 0: '禁用'}
        headers = ['用户名', '昵称', '姓名', '性别', '邮箱', '手机', '部门', '角色', '状态', '创建时间']
        rows = []
        for u in qs:
            role_names = list(
                SysRole.objects.filter(sysuserrolerelation__user=u)
                .order_by('sort_order')
                .values_list('role_name', flat=True)
            )
            dept_name = u.department.dept_name if u.department_id else ''
            rows.append([
                u.username,
                u.nickname or '',
                u.real_name or '',
                gender_map.get(u.gender, ''),
                u.email or '',
                u.telephone or '',
                dept_name,
                '、'.join(role_names),
                status_map.get(u.status, ''),
                u.create_time.strftime('%Y-%m-%d %H:%M:%S') if u.create_time else '',
            ])
        return excel_response('用户数据.xlsx', headers, rows)

    @action(detail=False, methods=['get'], url_path='dashboard-stats')
    def dashboard_stats(self, request):
        uid = getattr(request.user, 'id', None)
        if not uid:
            return Response({'code': 403, 'message': '无权查看仪表盘统计'}, status=403)
        if is_super_admin_user(uid):
            pass
        elif not DASHBOARD_ROLE_CODES.intersection(user_role_codes(uid)):
            return Response({'code': 403, 'message': '无权查看仪表盘统计'}, status=403)
        import time
        from datetime import timedelta
        from django.db import connection
        from django.db.models import Count
        from django.utils import timezone

        period = request.query_params.get('period', 'week')
        if period not in ('week', 'month', 'recent'):
            period = 'week'

        today = timezone.localdate()
        now = timezone.now()
        week_start = today - timedelta(days=today.weekday())
        last_week_start = week_start - timedelta(days=7)
        month_start = today.replace(day=1)

        def trend_pct(this_count, last_count):
            if last_count <= 0:
                return 100.0 if this_count > 0 else 0.0
            return round((this_count - last_count) / last_count * 100, 1)

        def week_delta(model):
            from ..dashboard_stats_util import _local_day_start
            this_q = filter_local_date_from(model.objects, 'create_time', week_start)
            last_q = model.objects.filter(
                create_time__gte=_local_day_start(last_week_start),
                create_time__lt=_local_day_start(week_start),
            )
            return trend_pct(this_q.count(), last_q.count())

        extended = build_dashboard_stats(period)

        weekday_labels = ['周一', '周二', '周三', '周四', '周五', '周六', '周日']
        activity_labels = []
        activity_values = []
        if period == 'week':
            activity_labels = weekday_labels
            for i in range(7):
                d = week_start + timedelta(days=i)
                if d > today:
                    activity_values.append(0)
                else:
                    activity_values.append(filter_local_date(SysLog.objects, 'create_time', d).count())
        elif period == 'recent':
            for i in range(6, -1, -1):
                d = today - timedelta(days=i)
                activity_labels.append(f'{d.month}/{d.day}')
                activity_values.append(filter_local_date(SysLog.objects, 'create_time', d).count())
        else:
            d = month_start
            while d <= today:
                activity_labels.append(f'{d.month}/{d.day}')
                activity_values.append(filter_local_date(SysLog.objects, 'create_time', d).count())
                d += timedelta(days=1)

        role_distribution = []
        for role in SysRole.objects.filter(status=1).order_by('sort_order'):
            cnt = SysUserRoleRelation.objects.filter(role=role).count()
            if cnt > 0:
                role_distribution.append({'name': role.role_name, 'value': cnt})
        if not role_distribution and extended['role_count']:
            role_distribution.append({'name': '未分配', 'value': 1})

        recent_logs = []
        for log in SysLog.objects.order_by('-create_time')[:8]:
            recent_logs.append({
                'id': log.id,
                'title': f'{log.operation} · {log.module}',
                'module': log.module,
                'operation': log.operation,
                'username': log.username,
                'create_time': log.create_time.isoformat() if log.create_time else '',
                'status': log.status,
            })

        t0 = time.perf_counter()
        try:
            connection.ensure_connection()
            with connection.cursor() as cursor:
                cursor.execute('SELECT 1')
            db_status = 'connected'
        except Exception:
            db_status = 'error'
        api_latency_ms = max(1, int((time.perf_counter() - t0) * 1000))
        cpu_percent, memory_percent = 38, 62
        try:
            import psutil
            cpu_percent = int(psutil.cpu_percent(interval=0.1))
            memory_percent = int(psutil.virtual_memory().percent)
        except Exception:
            pass

        data = {
            **extended,
            'trends': {
                'user': week_delta(SysUser),
                'role': week_delta(SysRole),
                'menu': week_delta(SysMenu),
                'dept': week_delta(SysDepartment),
            },
            'activity': {'labels': activity_labels, 'values': activity_values},
            'role_distribution': role_distribution,
            'recent_logs': recent_logs,
            'system': {
                'service': 'running',
                'database': db_status,
                'cache': 'normal',
                'api_latency_ms': api_latency_ms,
                'cpu_percent': cpu_percent,
                'memory_percent': memory_percent,
                'server_time': now.isoformat(),
            },
        }
        apply_scoped_dashboard(
            data,
            uid,
            today=today,
            week_start=week_start,
            last_week_start=last_week_start,
            month_start=month_start,
            period=period,
        )
        return Response({'code': 200, 'data': data})
