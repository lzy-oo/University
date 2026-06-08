"""NL2SQL 库表元数据与语义合并。"""
import pymysql

from .models import Nl2sqlDatasource, Nl2sqlSemantic
from .nl2sql_crypto import decrypt_secret


def _connect_ds(ds: Nl2sqlDatasource):
    password = decrypt_secret(ds.password_enc)
    return pymysql.connect(
        host=ds.host,
        port=int(ds.port),
        user=ds.username,
        password=password,
        database=ds.database_name,
        charset='utf8mb4',
        cursorclass=pymysql.cursors.DictCursor,
        connect_timeout=10,
        read_timeout=30,
    )


def test_datasource(ds: Nl2sqlDatasource) -> tuple[bool, str]:
    try:
        conn = _connect_ds(ds)
        try:
            with conn.cursor() as cur:
                cur.execute('SELECT 1 AS ok')
                cur.fetchone()
            return True, '连接成功'
        finally:
            conn.close()
    except Exception as e:
        return False, str(e)[:200]


def list_tables(ds: Nl2sqlDatasource) -> list[str]:
    whitelist = ds.table_whitelist or []
    if whitelist:
        return list(whitelist)
    conn = _connect_ds(ds)
    try:
        with conn.cursor() as cur:
            cur.execute(
                'SELECT TABLE_NAME FROM information_schema.TABLES '
                'WHERE TABLE_SCHEMA = %s ORDER BY TABLE_NAME',
                (ds.database_name,),
            )
            return [r['TABLE_NAME'] for r in cur.fetchall()]
    finally:
        conn.close()


def build_schema_text(ds: Nl2sqlDatasource) -> str:
    tables = ds.table_whitelist or []
    if not tables:
        tables = list_tables(ds)[:30]
    semantics = {
        (s.table_name, s.column_name or ''): s
        for s in Nl2sqlSemantic.objects.filter(datasource=ds, visible_to_llm=True)
    }
    conn = _connect_ds(ds)
    lines = []
    try:
        with conn.cursor() as cur:
            for table in tables:
                sem_table = semantics.get((table, ''))
                t_alias = sem_table.alias if sem_table else ''
                t_desc = sem_table.description if sem_table else ''
                header = f'表 {table}'
                if t_alias:
                    header += f'（{t_alias}）'
                if t_desc:
                    header += f'：{t_desc}'
                lines.append(header)
                cur.execute(
                    'SELECT COLUMN_NAME, COLUMN_TYPE, COLUMN_COMMENT '
                    'FROM information_schema.COLUMNS '
                    'WHERE TABLE_SCHEMA = %s AND TABLE_NAME = %s ORDER BY ORDINAL_POSITION',
                    (ds.database_name, table),
                )
                for col in cur.fetchall():
                    cname = col['COLUMN_NAME']
                    sem_col = semantics.get((table, cname))
                    part = f'  - {cname} {col["COLUMN_TYPE"]}'
                    if sem_col and sem_col.alias:
                        part += f' 别名:{sem_col.alias}'
                    if col.get('COLUMN_COMMENT'):
                        part += f' 注释:{col["COLUMN_COMMENT"]}'
                    if sem_col and sem_col.description:
                        part += f' 说明:{sem_col.description}'
                    lines.append(part)
                lines.append('')
    finally:
        conn.close()
    return '\n'.join(lines).strip() or '（无可用表结构）'


def execute_select(ds: Nl2sqlDatasource, sql: str, timeout_sec: int = 10) -> tuple[list[str], list[list]]:
    conn = _connect_ds(ds)
    try:
        with conn.cursor() as cur:
            try:
                cur.execute(f'SET SESSION MAX_EXECUTION_TIME={int(timeout_sec) * 1000}')
            except Exception:
                pass
            cur.execute(sql)
            rows = cur.fetchall()
            if not rows:
                return [], []
            columns = list(rows[0].keys())
            data = [[row[c] for c in columns] for row in rows]
            return columns, data
    finally:
        conn.close()
