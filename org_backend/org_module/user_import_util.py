"""用户 Excel 批量导入。"""
import re
from io import BytesIO

from django.contrib.auth.hashers import make_password
from django.db import transaction
from openpyxl import load_workbook

from .dept_scope_util import is_dept_in_scope
from .menu_utils import is_super_admin_user
from .models import SysDepartment, SysLog, SysRole, SysUser, SysUserRoleRelation
from .password_template_util import (
    resolve_import_default_password,
    validate_password_strength,
)
from .role_seed_data import PROTECTED_ROLE_CODES
from .user_scope_util import is_user_in_scope, scoped_user_dept_ids


def _is_protected_user(user: SysUser) -> bool:
    if user.username in ('admin', '管理员') or user.is_superuser:
        return True
    return SysUserRoleRelation.objects.filter(user_id=user.id, role__role_code='super_admin').exists()

MAX_IMPORT_ROWS = 1000
MAX_FILE_BYTES = 5 * 1024 * 1024

# 与导出列对齐，并增加「初始密码」「岗位」
TEMPLATE_HEADERS = [
    '用户名', '昵称', '姓名', '性别', '邮箱', '手机', '岗位', '部门', '角色', '状态', '初始密码',
]

HEADER_MAP = {
    '用户名': 'username',
    'username': 'username',
    '昵称': 'nickname',
    'nickname': 'nickname',
    '姓名': 'real_name',
    '真实姓名': 'real_name',
    '性别': 'gender',
    '邮箱': 'email',
    '手机': 'telephone',
    '手机号': 'telephone',
    '岗位': 'position',
    '部门': 'department',
    '角色': 'roles',
    '状态': 'status',
    '初始密码': 'password',
    '密码': 'password',
}

GENDER_MAP = {
    '': 0, '未知': 0, '0': 0,
    '男': 1, '1': 1,
    '女': 2, '2': 2,
}

STATUS_MAP = {
    '': 1, '启用': 1, '1': 1, '正常': 1,
    '禁用': 0, '0': 0,
}


def template_rows() -> tuple[list, list]:
    """表头 + 示例行。"""
    example = [
        'zhangsan', '张三', '张三', '男', 'zhangsan@example.com', '13800138000',
        '工程师', '研发中心', '研发人员', '启用', '',
    ]
    return TEMPLATE_HEADERS, [example]


def _parse_header_row(cells: tuple) -> dict[str, int]:
    index = {}
    for i, raw in enumerate(cells):
        key = str(raw).strip() if raw is not None else ''
        if not key or key.startswith('填写说明'):
            continue
        field = HEADER_MAP.get(key) or HEADER_MAP.get(key.lower())
        if field:
            index[field] = i
    if 'username' not in index or 'nickname' not in index:
        raise ValueError('表头必须包含「用户名」「昵称」列，请下载最新模板')
    return index


def _cell(row: tuple, col_map: dict, field: str) -> str:
    idx = col_map.get(field)
    if idx is None or idx >= len(row):
        return ''
    val = row[idx]
    if val is None:
        return ''
    return str(val).strip()


def _parse_gender(raw: str) -> tuple[int | None, str | None]:
    key = raw.strip()
    if key not in GENDER_MAP:
        return None, f'性别「{raw}」无效，请填：未知/男/女'
    return GENDER_MAP[key], None


def _parse_status(raw: str) -> tuple[int | None, str | None]:
    key = raw.strip()
    if key not in STATUS_MAP:
        return None, f'状态「{raw}」无效，请填：启用/禁用'
    return STATUS_MAP[key], None


def _split_roles(raw: str) -> list[str]:
    if not raw:
        return []
    parts = re.split(r'[、,，;；]', raw)
    return [p.strip() for p in parts if p.strip()]


def _build_lookups():
    dept_by_name: dict[str, list[int]] = {}
    for did, name in SysDepartment.objects.values_list('id', 'dept_name'):
        dept_by_name.setdefault(name, []).append(did)
    role_by_name = {
        name: rid
        for rid, name in SysRole.objects.filter(status=1).values_list('id', 'role_name')
    }
    return dept_by_name, role_by_name


def _resolve_department(name: str, dept_by_name: dict) -> tuple[int | None, str | None]:
    if not name:
        return None, None
    ids = dept_by_name.get(name, [])
    if not ids:
        return None, f'部门「{name}」不存在'
    if len(ids) > 1:
        return None, f'部门「{name}」存在多个同名，请在系统中先区分部门名称'
    return ids[0], None


def _resolve_roles(
    names: list[str],
    role_by_name: dict,
    *,
    operator_id: int | None = None,
) -> tuple[list[int], str | None]:
    if not names:
        return [], None
    protected_ids = set(
        SysRole.objects.filter(role_code__in=PROTECTED_ROLE_CODES).values_list('id', flat=True)
    )
    ids = []
    for n in names:
        rid = role_by_name.get(n)
        if not rid:
            return [], f'角色「{n}」不存在或未启用'
        if (
            operator_id
            and not is_super_admin_user(operator_id)
            and rid in protected_ids
        ):
            return [], f'无权通过导入分配内置角色「{n}」'
        ids.append(rid)
    return ids, None


def _validate_import_department_scope(
    dept_id: int | None,
    operator_id: int | None,
) -> str | None:
    if not operator_id or dept_id is None:
        return None
    scope_ids = scoped_user_dept_ids(operator_id)
    if scope_ids is None:
        return None
    if not is_dept_in_scope(dept_id, scope_ids):
        return '无权将用户导入到该部门'
    return None


def _validate_email_phone(username: str, email: str, phone: str, user_id: int | None,
                        file_emails: set, file_phones: set) -> str | None:
    if email:
        if not re.match(r'^[^\s@]+@[^\s@]+\.[^\s@]+$', email):
            return '邮箱格式不正确'
        if email in file_emails:
            return f'邮箱「{email}」在导入文件中重复'
        file_emails.add(email)
        qs = SysUser.objects.filter(email=email)
        if user_id:
            qs = qs.exclude(id=user_id)
        if qs.exists():
            return f'邮箱「{email}」已被使用'
    if phone:
        if not re.match(r'^1[3-9]\d{9}$', phone):
            return '手机号格式不正确'
        if phone in file_phones:
            return f'手机号「{phone}」在导入文件中重复'
        file_phones.add(phone)
        qs = SysUser.objects.filter(telephone=phone)
        if user_id:
            qs = qs.exclude(id=user_id)
        if qs.exists():
            return f'手机号「{phone}」已被使用'
    return None


def parse_and_import(
    file,
    *,
    mode: str = 'upsert',
    operator_username: str = '',
    operator_id: int | None = None,
) -> dict:
    """
    mode: upsert（默认，存在则更新）| create（仅新增）
    """
    if mode not in ('upsert', 'create'):
        mode = 'upsert'

    content = file.read()
    if len(content) > MAX_FILE_BYTES:
        raise ValueError('文件大小不能超过 5MB')
    file.seek(0)

    try:
        wb = load_workbook(BytesIO(content), read_only=True, data_only=True)
    except Exception:
        raise ValueError('无法解析 Excel，请使用 .xlsx 格式')

    ws = wb.active
    all_rows = list(ws.iter_rows(values_only=True))
    wb.close()

    if len(all_rows) < 2:
        raise ValueError('文件无数据行，请填写后导入')

    try:
        col_map = _parse_header_row(all_rows[0])
    except ValueError as e:
        raise e

    data_rows = []
    for excel_row_idx, row in enumerate(all_rows[1:], start=2):
        username = _cell(row, col_map, 'username')
        if not username:
            continue
        if str(username).startswith('填写说明') or username in ('示例', 'example'):
            continue
        data_rows.append((excel_row_idx, row))
        if len(data_rows) > MAX_IMPORT_ROWS:
            raise ValueError(f'单次最多导入 {MAX_IMPORT_ROWS} 行')

    dept_by_name, role_by_name = _build_lookups()

    errors: list[dict] = []
    parsed: list[dict] = []
    file_usernames: set[str] = set()
    file_emails: set[str] = set()
    file_phones: set[str] = set()

    for row_no, row in data_rows:
        username = _cell(row, col_map, 'username')
        nickname = _cell(row, col_map, 'nickname')
        if not nickname:
            errors.append({'row': row_no, 'message': '昵称不能为空'})
            continue
        if len(username) > 64:
            errors.append({'row': row_no, 'message': '用户名过长（最多64字符）'})
            continue
        if username in file_usernames:
            errors.append({'row': row_no, 'message': f'用户名「{username}」在文件中重复'})
            continue
        file_usernames.add(username)

        gender, err = _parse_gender(_cell(row, col_map, 'gender'))
        if err:
            errors.append({'row': row_no, 'message': err})
            continue
        status, err = _parse_status(_cell(row, col_map, 'status'))
        if err:
            errors.append({'row': row_no, 'message': err})
            continue

        dept_name = _cell(row, col_map, 'department')
        dept_id, err = _resolve_department(dept_name, dept_by_name)
        if err:
            errors.append({'row': row_no, 'message': err})
            continue

        role_names = _split_roles(_cell(row, col_map, 'roles'))
        role_ids, err = _resolve_roles(role_names, role_by_name, operator_id=operator_id)
        if err:
            errors.append({'row': row_no, 'message': err})
            continue

        scope_err = _validate_import_department_scope(dept_id, operator_id)
        if scope_err:
            errors.append({'row': row_no, 'message': scope_err})
            continue

        existing = SysUser.objects.filter(username=username).first()
        if existing and _is_protected_user(existing):
            errors.append({'row': row_no, 'message': '超级管理员账号禁止通过导入修改'})
            continue
        if existing and operator_id:
            scope_ids = scoped_user_dept_ids(operator_id)
            if scope_ids is not None and not is_user_in_scope(existing, scope_ids):
                errors.append({'row': row_no, 'message': '无权修改该用户'})
                continue
        if existing and mode == 'create':
            errors.append({'row': row_no, 'message': f'用户名「{username}」已存在（仅新增模式）'})
            continue
        if not existing and mode == 'create' or (existing and mode == 'upsert'):
            pass

        email = _cell(row, col_map, 'email')
        phone = _cell(row, col_map, 'telephone')
        err = _validate_email_phone(
            username, email, phone,
            existing.id if existing else None,
            file_emails, file_phones,
        )
        if err:
            errors.append({'row': row_no, 'message': err})
            continue

        pwd_raw = _cell(row, col_map, 'password')
        must_change = False
        if pwd_raw:
            password = pwd_raw
        else:
            password, must_change = resolve_import_default_password(
                username=username,
                nickname=nickname,
                telephone=phone,
            )
        if not existing or pwd_raw:
            pwd_err = validate_password_strength(password)
            if pwd_err:
                errors.append({'row': row_no, 'message': pwd_err})
                continue

        parsed.append({
            'row': row_no,
            'existing': existing,
            'data': {
                'username': username,
                'nickname': nickname[:64],
                'real_name': _cell(row, col_map, 'real_name')[:64],
                'gender': gender,
                'email': email[:128],
                'telephone': phone[:20],
                'position': _cell(row, col_map, 'position')[:64],
                'department_id': dept_id,
                'status': status,
                'role_ids': role_ids,
                'password': password if (not existing or pwd_raw) else None,
                'must_change_password': must_change if (not existing or pwd_raw) else False,
            },
        })

    created = 0
    updated = 0
    for item in parsed:
        row_no = item['row']
        existing = item['existing']
        d = item['data']
        try:
            with transaction.atomic():
                if existing:
                    existing.nickname = d['nickname']
                    existing.real_name = d['real_name']
                    existing.gender = d['gender']
                    existing.email = d['email']
                    existing.telephone = d['telephone']
                    existing.position = d['position']
                    existing.status = d['status']
                    existing.department_id = d['department_id']
                    if d['password']:
                        from .token_version_util import bump_token_version
                        existing.password_hash = make_password(d['password'])
                        existing.must_change_password = bool(d['must_change_password'])
                        bump_token_version(existing)
                    else:
                        existing.save()
                    SysUserRoleRelation.objects.filter(user=existing).delete()
                    if d['role_ids']:
                        SysUserRoleRelation.objects.bulk_create([
                            SysUserRoleRelation(user=existing, role_id=rid)
                            for rid in d['role_ids']
                        ])
                    updated += 1
                else:
                    user = SysUser.objects.create(
                        username=d['username'],
                        nickname=d['nickname'],
                        real_name=d['real_name'],
                        gender=d['gender'],
                        email=d['email'],
                        telephone=d['telephone'],
                        position=d['position'],
                        status=d['status'],
                        department_id=d['department_id'],
                        password_hash=make_password(d['password']),
                        must_change_password=bool(d.get('must_change_password')),
                        is_superuser=False,
                    )
                    if d['role_ids']:
                        SysUserRoleRelation.objects.bulk_create([
                            SysUserRoleRelation(user=user, role_id=rid)
                            for rid in d['role_ids']
                        ])
                    created += 1
        except Exception as exc:
            errors.append({'row': row_no, 'message': str(exc)[:200]})

    total = len(data_rows)
    success = created + updated
    failure = len(errors)

    try:
        SysLog.objects.create(
            username=operator_username or 'system',
            module='用户管理',
            operation='导入',
            request_url='/api/user/import-users/',
            request_method='POST',
            ip='',
            duration=0,
            status=1 if failure == 0 else (1 if success else 0),
            request_params=f'mode={mode},total={total},success={success},failure={failure}'[:500],
        )
    except Exception:
        pass

    return {
        'total': total,
        'success': success,
        'failure': failure,
        'created': created,
        'updated': updated,
        'errors': errors,
    }
