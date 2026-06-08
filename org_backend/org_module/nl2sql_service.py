"""NL2SQL 查询编排。"""
import time
from decimal import Decimal

from django.conf import settings
from .llm_adapter import generate_analysis, generate_sql
from .nl2sql_ds_util import assert_not_system_database
from .models import Nl2sqlDatasource, Nl2sqlModel, Nl2sqlQueryHistory
from .schema_service import build_schema_text, execute_select
from .sql_guard import SqlGuardError, guard_sql


def get_max_rows() -> int:
    return int(getattr(settings, 'NL2SQL_MAX_ROWS', 500))


def get_timeout_sec() -> int:
    return int(getattr(settings, 'NL2SQL_QUERY_TIMEOUT_SEC', 10))


def run_nl2sql_query(
    *,
    user_id: int,
    datasource_id: int,
    model_id: int,
    question: str,
    chart_type: str = 'table',
) -> dict:
    question = (question or '').strip()
    if not question:
        raise ValueError('请输入问题')

    ds = Nl2sqlDatasource.objects.filter(id=datasource_id, status=1).first()
    if not ds:
        raise ValueError('数据源不存在或已禁用')
    assert_not_system_database(ds.database_name)

    model = Nl2sqlModel.objects.filter(id=model_id, status=1, model_purpose=Nl2sqlModel.PURPOSE_CHAT).first()
    if not model:
        raise ValueError('模型不存在或已禁用')

    max_rows = get_max_rows()
    timeout = get_timeout_sec()
    history = Nl2sqlQueryHistory(
        user_id=user_id,
        datasource=ds,
        model=model,
        question=question,
        chart_type=chart_type or 'table',
        status=Nl2sqlQueryHistory.STATUS_FAIL,
    )

    t0 = time.perf_counter()
    try:
        schema = build_schema_text(ds)
        raw_sql = generate_sql(model, schema, question, max_rows)
        safe_sql = guard_sql(raw_sql, ds.table_whitelist or [], max_rows)
        columns, rows = execute_select(ds, safe_sql, timeout)
        duration_ms = int((time.perf_counter() - t0) * 1000)
        preview = rows[:50]
        serializable = [[_json_safe(x) for x in row] for row in preview]
        insight = generate_analysis(model, question, columns, serializable)
        history.generated_sql = safe_sql
        history.status = Nl2sqlQueryHistory.STATUS_SUCCESS
        history.row_count = len(rows)
        history.duration_ms = duration_ms
        history.result_preview = {
            'columns': columns,
            'rows': serializable,
            'analysis': insight.get('analysis', ''),
            'suggestFollowups': insight.get('suggestFollowups', []),
        }
        history.save()

        return {
            'sql': safe_sql,
            'columns': columns,
            'rows': serializable,
            'chartType': chart_type or 'table',
            'rowCount': len(rows),
            'durationMs': duration_ms,
            'historyId': history.id,
            'analysis': insight.get('analysis', ''),
            'suggestFollowups': insight.get('suggestFollowups', []),
        }
    except (SqlGuardError, ValueError) as e:
        history.error_msg = str(e)[:500]
        history.duration_ms = int((time.perf_counter() - t0) * 1000)
        history.save()
        raise ValueError(str(e)) from e
    except Exception as e:
        history.error_msg = str(e)[:500]
        history.duration_ms = int((time.perf_counter() - t0) * 1000)
        history.save()
        raise ValueError(f'查询失败：{e}') from e


def _json_safe(val):
    if val is None:
        return None
    if isinstance(val, Decimal):
        return float(val)
    if hasattr(val, 'isoformat'):
        return val.isoformat()
    if isinstance(val, (bytes, bytearray)):
        return val.decode('utf-8', errors='replace')
    return val
