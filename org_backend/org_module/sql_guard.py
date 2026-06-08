"""NL2SQL SQL 安全校验：仅 SELECT、表白名单、LIMIT、审计规则。"""
import re

from .models import Nl2sqlAuditRule

FORBIDDEN = re.compile(
    r'\b(INSERT|UPDATE|DELETE|DROP|ALTER|TRUNCATE|CREATE|REPLACE|GRANT|REVOKE|'
    r'EXEC|EXECUTE|CALL|INTO\s+OUTFILE|LOAD\s+DATA)\b',
    re.I,
)

FROM_JOIN = re.compile(
    r'\b(?:FROM|JOIN)\s+(?:`?[\w]+`?\.)?`?([a-zA-Z_][\w]*)`?',
    re.I,
)


class SqlGuardError(Exception):
    pass


def _strip_comments(sql: str) -> str:
    sql = re.sub(r'--[^\n]*', '', sql)
    sql = re.sub(r'/\*.*?\*/', '', sql, flags=re.S)
    return sql.strip()


def extract_sql_from_llm(text: str) -> str:
    """从 LLM 回复中提取 SQL。"""
    text = (text or '').strip()
    m = re.search(r'```(?:sql)?\s*([\s\S]*?)```', text, re.I)
    if m:
        return m.group(1).strip().rstrip(';')
    lines = [ln.strip() for ln in text.splitlines() if ln.strip()]
    for ln in lines:
        if ln.upper().startswith('SELECT'):
            return ln.rstrip(';')
    return text.rstrip(';')


def validate_select_only(sql: str) -> str:
    raw = (sql or '').strip()
    if not raw:
        raise SqlGuardError('未生成有效 SQL')
    if ';' in raw.rstrip(';'):
        raise SqlGuardError('禁止多条 SQL 语句')
    cleaned = _strip_comments(raw.rstrip(';'))
    if not cleaned.upper().startswith('SELECT'):
        raise SqlGuardError('仅允许 SELECT 查询')
    if FORBIDDEN.search(cleaned):
        raise SqlGuardError('SQL 包含禁止的关键字')
    return cleaned


def extract_table_names(sql: str) -> set[str]:
    return {m.group(1).lower() for m in FROM_JOIN.finditer(sql)}


def check_table_whitelist(sql: str, whitelist: list[str] | None) -> None:
    if not whitelist:
        raise SqlGuardError('数据源未配置表白名单，拒绝执行')
    allowed = {t.lower() for t in whitelist}
    used = extract_table_names(sql)
    if not used:
        raise SqlGuardError('无法解析 SQL 中的表名')
    extra = used - allowed
    if extra:
        raise SqlGuardError(f'使用了未授权的表：{", ".join(sorted(extra))}')


def ensure_limit(sql: str, max_rows: int) -> str:
    upper = sql.upper()
    if 'LIMIT' not in upper:
        return f'{sql} LIMIT {max_rows}'
    m = re.search(r'\bLIMIT\s+(\d+)', sql, re.I)
    if m and int(m.group(1)) > max_rows:
        raise SqlGuardError(f'LIMIT 不能超过 {max_rows}')
    return sql


def _parse_rule_values(raw: str) -> list[str]:
    return [p.strip().lower() for p in (raw or '').replace('，', ',').split(',') if p.strip()]


def check_audit_rules(sql: str, max_rows: int) -> int:
    """应用审计规则，返回有效 max_rows（可能被规则压低）。"""
    effective_max = max_rows
    cleaned = _strip_comments(sql)
    used_tables = extract_table_names(cleaned)
    sql_lower = cleaned.lower()

    for rule in Nl2sqlAuditRule.objects.filter(status=1):
        rtype = rule.rule_type
        values = _parse_rule_values(rule.rule_value)
        if not values:
            continue
        if rtype == Nl2sqlAuditRule.TYPE_TABLE_DENY:
            for pattern in values:
                for table in used_tables:
                    if table == pattern or table.startswith(pattern):
                        raise SqlGuardError(f'审计规则「{rule.rule_name}」禁止访问表：{table}')
        elif rtype == Nl2sqlAuditRule.TYPE_COLUMN_DENY:
            for col in values:
                if re.search(rf'\b`?{re.escape(col)}`?\b', sql_lower):
                    raise SqlGuardError(f'审计规则「{rule.rule_name}」禁止查询字段：{col}')
        elif rtype == Nl2sqlAuditRule.TYPE_MAX_ROWS:
            try:
                cap = int(values[0])
                if cap > 0:
                    effective_max = min(effective_max, cap)
            except ValueError:
                pass
    return effective_max


def guard_sql(sql: str, whitelist: list[str] | None, max_rows: int = 500) -> str:
    sql = validate_select_only(sql)
    check_table_whitelist(sql, whitelist)
    effective_max = check_audit_rules(sql, max_rows)
    return ensure_limit(sql, effective_max)
