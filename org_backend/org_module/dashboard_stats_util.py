"""仪表盘态势统计聚合。"""
from datetime import date, datetime, time, timedelta

from django.db.models import Count, QuerySet
from django.utils import timezone

from .models import (
    SysDepartment, SysLog, SysMenu, SysRole,
    SysUser, SysUserRoleRelation,
)


def _local_day_start(d: date):
    """本地自然日 00:00（Asia/Shanghai）。"""
    return timezone.make_aware(datetime.combine(d, time.min))


def _local_day_end_exclusive(d: date):
    return _local_day_start(d) + timedelta(days=1)


def filter_local_date(qs: QuerySet, field: str, d: date) -> QuerySet:
    """按本地自然日过滤。勿用 field__date=，MySQL+USE_TZ 下会统计为 0。"""
    return qs.filter(**{
        f'{field}__gte': _local_day_start(d),
        f'{field}__lt': _local_day_end_exclusive(d),
    })


def filter_local_date_from(qs: QuerySet, field: str, d: date) -> QuerySet:
    return qs.filter(**{f'{field}__gte': _local_day_start(d)})


def _online_user_count(now, minutes=30):
    threshold = now - timedelta(minutes=minutes)
    return SysUser.objects.filter(status=1, last_login_time__gte=threshold).count()


def _login_logs_qs():
    return SysLog.objects.filter(operation='登录')


def build_dashboard_stats(period='week'):
    now = timezone.now()
    today = timezone.localdate()
    week_start = today - timedelta(days=today.weekday())
    month_start = today.replace(day=1)

    user_count = SysUser.objects.filter(status=1).count()
    role_count = SysRole.objects.filter(status=1).count()
    menu_count = SysMenu.objects.filter(status=1).count()
    dept_count = SysDepartment.objects.count()

    today_login = filter_local_date(_login_logs_qs(), 'create_time', today).count()
    if today_login == 0:
        today_login = filter_local_date(SysUser.objects, 'last_login_time', today).count()

    week_ops = filter_local_date_from(SysLog.objects, 'create_time', week_start).count()
    month_ops = filter_local_date_from(SysLog.objects, 'create_time', month_start).count()
    online_count = _online_user_count(now)

    def _day_login_count(d):
        c = filter_local_date(_login_logs_qs(), 'create_time', d).count()
        if c:
            return c
        return filter_local_date(SysUser.objects, 'last_login_time', d).count()

    login_labels_7 = []
    login_values_7 = []
    for i in range(6, -1, -1):
        d = today - timedelta(days=i)
        login_labels_7.append(f'{d.month:02d}-{d.day:02d}')
        login_values_7.append(_day_login_count(d))

    hour_labels = [f'{h:02d}:00' for h in range(24)]
    day_ago = now - timedelta(hours=24)

    def _hourly_from_qs(qs):
        hour_map = {h: 0 for h in range(24)}
        for ct in qs.filter(create_time__gte=day_ago).values_list('create_time', flat=True):
            if not ct:
                continue
            local = timezone.localtime(ct) if timezone.is_aware(ct) else ct
            hour_map[local.hour] += 1
        return hour_map

    hour_map = _hourly_from_qs(_login_logs_qs())
    if sum(hour_map.values()) == 0:
        hour_map = _hourly_from_qs(SysLog.objects.all())
    if sum(hour_map.values()) == 0:
        hour_map = {h: 0 for h in range(24)}
        for ct in filter_local_date(SysLog.objects, 'create_time', today).values_list('create_time', flat=True):
            if ct:
                local = timezone.localtime(ct) if timezone.is_aware(ct) else ct
                hour_map[local.hour] += 1
    login_hourly = [hour_map[h] for h in range(24)]

    month_ago = today - timedelta(days=30)
    module_pie = list(
        filter_local_date_from(SysLog.objects, 'create_time', month_ago)
        .exclude(module='')
        .values('module')
        .annotate(value=Count('id'))
        .order_by('-value')[:8]
    )
    module_pie = [{'name': r['module'], 'value': r['value']} for r in module_pie if r['value']]
    if not module_pie:
        module_pie = list(
            SysLog.objects.exclude(module='')
            .values('module')
            .annotate(value=Count('id'))
            .order_by('-value')[:8]
        )
        module_pie = [{'name': r['module'], 'value': r['value']} for r in module_pie if r['value']]

    compare_labels = login_labels_7[-7:]
    login_compare = login_values_7[-7:]
    op_compare = []
    for i in range(6, -1, -1):
        d = today - timedelta(days=i)
        op_compare.append(
            filter_local_date(SysLog.objects, 'create_time', d).exclude(operation='登录').count()
        )

    auth_ok = SysUser.objects.filter(status=1).count()
    log_writes = filter_local_date_from(SysLog.objects, 'create_time', today).count()
    node_matrix = [
        {
            'key': 'auth',
            'label': '身份认证节点',
            'sub': f'{auth_ok}/{auth_ok} 正常',
            'status': 'stable',
            'statusText': '稳定',
        },
        {
            'key': 'log',
            'label': '操作日志通道',
            'sub': f'{log_writes} 写入',
            'status': 'online',
            'statusText': '在线',
        },
        {
            'key': 'rbac',
            'label': '组织权限矩阵',
            'sub': f'{role_count} 角色 / {dept_count} 部门',
            'status': 'orchestrating',
            'statusText': '编排中',
        },
        {
            'key': 'traffic',
            'label': '流量热点探针',
            'sub': f'峰值 {max(login_hourly) if login_hourly else 0}/h · 全量日志',
            'status': 'monitoring',
            'statusText': '监测中',
        },
        {
            'key': 'module',
            'label': '模块行为扫描',
            'sub': f'{len(module_pie)} 模块',
            'status': 'covering',
            'statusText': '覆盖中',
        },
    ]

    return {
        'scoped': False,
        'user_count': user_count,
        'role_count': role_count,
        'menu_count': menu_count,
        'dept_count': dept_count,
        'online_user_count': online_count,
        'today_login_count': today_login,
        'week_operation_count': week_ops,
        'month_operation_count': month_ops,
        'today_log_count': filter_local_date(SysLog.objects, 'create_time', today).count(),
        'login_trend_7d': {'labels': login_labels_7, 'values': login_values_7},
        'login_hourly_24h': {'labels': hour_labels, 'values': login_hourly},
        'module_pie': module_pie,
        'login_vs_operation': {
            'labels': compare_labels,
            'login_values': login_compare,
            'operation_values': op_compare,
        },
        'node_matrix': node_matrix,
        'period': period,
    }


def _trend_pct(this_count: int, last_count: int) -> float:
    if last_count <= 0:
        return 100.0 if this_count > 0 else 0.0
    return round((this_count - last_count) / last_count * 100, 1)


def _scoped_week_delta(qs: QuerySet, week_start, last_week_start) -> float:
    this_q = filter_local_date_from(qs, 'create_time', week_start)
    last_q = qs.filter(
        create_time__gte=_local_day_start(last_week_start),
        create_time__lt=_local_day_start(week_start),
    )
    return _trend_pct(this_q.count(), last_q.count())


def apply_scoped_dashboard(
    data: dict,
    user_id: int,
    *,
    today,
    week_start,
    last_week_start,
    month_start,
    period: str,
) -> dict:
    """将仪表盘统计收窄为操作者可管部门范围。"""
    from .models import SysDepartment, SysLog, SysRole, SysUser, SysUserRoleRelation
    from .user_scope_util import has_full_user_access, scoped_user_dept_ids, scoped_usernames_for_operator

    if has_full_user_access(user_id):
        data['scoped'] = False
        return data

    scope_ids = scoped_user_dept_ids(user_id) or set()
    usernames = scoped_usernames_for_operator(user_id) or set()
    scope_users = SysUser.objects.filter(department_id__in=scope_ids)
    scoped_depts = SysDepartment.objects.filter(id__in=scope_ids)
    dept_count = scoped_depts.count()

    data['scoped'] = True
    data['user_count'] = scope_users.filter(status=1).count()
    data['dept_count'] = dept_count
    data['online_user_count'] = _online_user_count_for_qs(scope_users, timezone.now())

    scoped_logs = SysLog.objects.filter(username__in=usernames) if usernames else SysLog.objects.none()

    activity_labels = data.get('activity', {}).get('labels', [])
    activity_values = []
    if period == 'week':
        for i in range(7):
            d = week_start + timedelta(days=i)
            if d > today:
                activity_values.append(0)
            else:
                activity_values.append(filter_local_date(scoped_logs, 'create_time', d).count())
    elif period == 'recent':
        for i in range(6, -1, -1):
            d = today - timedelta(days=i)
            activity_values.append(filter_local_date(scoped_logs, 'create_time', d).count())
    else:
        d = month_start
        while d <= today:
            activity_values.append(filter_local_date(scoped_logs, 'create_time', d).count())
            d += timedelta(days=1)
    data['activity'] = {'labels': activity_labels, 'values': activity_values}

    role_distribution = []
    for role in SysRole.objects.filter(status=1).order_by('sort_order'):
        cnt = SysUserRoleRelation.objects.filter(
            role=role, user__department_id__in=scope_ids,
        ).count()
        if cnt > 0:
            role_distribution.append({'name': role.role_name, 'value': cnt})
    data['role_distribution'] = role_distribution
    data['role_count'] = len(role_distribution)

    data['trends'] = {
        'user': _scoped_week_delta(scope_users, week_start, last_week_start),
        'dept': _scoped_week_delta(scoped_depts, week_start, last_week_start),
        'role': 0,
        'menu': 0,
    }

    data['recent_logs'] = [
        {
            'id': log.id,
            'title': f'{log.operation} · {log.module}',
            'module': log.module,
            'operation': log.operation,
            'username': log.username,
            'create_time': log.create_time.isoformat() if log.create_time else '',
            'status': log.status,
        }
        for log in scoped_logs.order_by('-create_time')[:8]
    ]

    for node in data.get('node_matrix', []):
        if node.get('key') == 'rbac':
            node['sub'] = f'{data["role_count"]} 角色 / {dept_count} 部门（本部门范围）'

    return data


def _online_user_count_for_qs(qs: QuerySet, now, minutes=30):
    threshold = now - timedelta(minutes=minutes)
    return qs.filter(status=1, last_login_time__gte=threshold).count()
