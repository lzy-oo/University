"""NL2SQL 数据源约束：组织系统库不可用于业务分析。"""
from django.conf import settings


def get_system_database_names() -> set[str]:
    name = (settings.DATABASES.get('default', {}).get('NAME') or '').strip()
    return {name.lower()} if name else set()


def is_system_database(database_name: str) -> bool:
    return (database_name or '').strip().lower() in get_system_database_names()


def assert_not_system_database(database_name: str) -> None:
    if is_system_database(database_name):
        db = (database_name or '').strip()
        raise ValueError(
            f'禁止将组织架构系统库（{db}）用于 NL2SQL 数据分析。'
            '请使用独立业务库（如 db_analysis），并执行 python manage.py seed_db_analysis'
        )
