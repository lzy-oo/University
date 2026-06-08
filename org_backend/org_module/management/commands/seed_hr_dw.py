"""创建 hr_dw 人力演示库、表、数据，授权 nl2sql_read，并注册 NL2SQL 数据源与语义。"""
import pymysql
from django.conf import settings
from django.core.management.base import BaseCommand
from django.utils import timezone

from org_module.models import Nl2sqlDatasource, Nl2sqlSemantic
from org_module.nl2sql_crypto import encrypt_secret
from org_module.management.commands.seed_db_analysis import (
    READ_HOSTS,
    READ_PASSWORD,
    READ_USER,
    _root_conn,
)

DB_NAME = 'hr_dw'
DS_NAME = '人力分析库'

BUSINESS_TABLES = ['department', 'employee', 'attendance', 'leave_request']

BUSINESS_SEMANTICS = [
    ('department', '', '部门', '公司部门信息'),
    ('department', 'name', '部门名称', ''),
    ('department', 'manager', '部门负责人', ''),
    ('employee', '', '员工', '人力资源员工档案'),
    ('employee', 'name', '姓名', ''),
    ('employee', 'department_id', '部门ID', '关联 department.id'),
    ('employee', 'position', '职位', ''),
    ('employee', 'hire_date', '入职日期', ''),
    ('employee', 'salary', '月薪', '单位：元'),
    ('attendance', '', '考勤', '员工每日考勤记录'),
    ('attendance', 'employee_id', '员工ID', '关联 employee.id'),
    ('attendance', 'work_date', '考勤日期', ''),
    ('attendance', 'status', '考勤状态', '正常/迟到/缺勤'),
    ('leave_request', '', '请假', '员工请假申请'),
    ('leave_request', 'employee_id', '员工ID', '关联 employee.id'),
    ('leave_request', 'leave_type', '请假类型', '年假/事假/病假'),
    ('leave_request', 'start_date', '开始日期', ''),
    ('leave_request', 'end_date', '结束日期', ''),
    ('leave_request', 'days', '请假天数', ''),
]

DDL_STATEMENTS = [
    f"CREATE DATABASE IF NOT EXISTS `{DB_NAME}` DEFAULT CHARSET utf8mb4",
    f"""
    CREATE TABLE IF NOT EXISTS `{DB_NAME}`.`department` (
      `id` INT PRIMARY KEY AUTO_INCREMENT,
      `name` VARCHAR(64) NOT NULL,
      `manager` VARCHAR(64) NOT NULL DEFAULT ''
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
    """,
    f"""
    CREATE TABLE IF NOT EXISTS `{DB_NAME}`.`employee` (
      `id` INT PRIMARY KEY AUTO_INCREMENT,
      `name` VARCHAR(64) NOT NULL,
      `department_id` INT NOT NULL,
      `position` VARCHAR(64) NOT NULL DEFAULT '',
      `hire_date` DATE NULL,
      `salary` DECIMAL(10,2) NOT NULL DEFAULT 0,
      INDEX idx_dept (`department_id`)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
    """,
    f"""
    CREATE TABLE IF NOT EXISTS `{DB_NAME}`.`attendance` (
      `id` INT PRIMARY KEY AUTO_INCREMENT,
      `employee_id` INT NOT NULL,
      `work_date` DATE NOT NULL,
      `status` VARCHAR(16) NOT NULL DEFAULT '正常',
      INDEX idx_work_date (`work_date`),
      INDEX idx_employee (`employee_id`)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
    """,
    f"""
    CREATE TABLE IF NOT EXISTS `{DB_NAME}`.`leave_request` (
      `id` INT PRIMARY KEY AUTO_INCREMENT,
      `employee_id` INT NOT NULL,
      `leave_type` VARCHAR(16) NOT NULL DEFAULT '事假',
      `start_date` DATE NOT NULL,
      `end_date` DATE NOT NULL,
      `days` DECIMAL(4,1) NOT NULL DEFAULT 1,
      INDEX idx_employee (`employee_id`)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
    """,
]


def _grant_readonly(cur, database_name: str) -> None:
    for host in READ_HOSTS:
        cur.execute(
            f"CREATE USER IF NOT EXISTS '{READ_USER}'@'{host}' IDENTIFIED BY %s",
            (READ_PASSWORD,),
        )
        cur.execute(f"GRANT SELECT ON `{database_name}`.* TO '{READ_USER}'@'{host}'")
    cur.execute('FLUSH PRIVILEGES')


def _seed_demo_data(cur) -> bool:
    cur.execute(f'SELECT COUNT(*) AS c FROM `{DB_NAME}`.`employee`')
    if cur.fetchone()['c'] > 0:
        return False

    departments = [
        ('人力资源部', '赵敏'),
        ('研发中心', '周磊'),
        ('销售部', '孙丽'),
    ]
    cur.executemany(
        f'INSERT INTO `{DB_NAME}`.`department` (name, manager) VALUES (%s,%s)',
        departments,
    )

    employees = [
        ('赵敏', 1, 'HR经理', '2018-05-10', 16000),
        ('周磊', 2, '技术总监', '2017-08-01', 22000),
        ('孙丽', 3, '销售总监', '2019-02-15', 19000),
        ('吴婷', 1, '招聘专员', '2021-03-20', 9000),
        ('郑浩', 2, '后端工程师', '2020-11-05', 14000),
        ('钱芳', 3, '销售代表', '2022-06-18', 11000),
    ]
    cur.executemany(
        f'INSERT INTO `{DB_NAME}`.`employee` (name, department_id, position, hire_date, salary) '
        f'VALUES (%s,%s,%s,%s,%s)',
        employees,
    )

    attendance = [
        (4, '2024-12-01', '正常'),
        (4, '2024-12-02', '迟到'),
        (5, '2024-12-01', '正常'),
        (5, '2024-12-02', '正常'),
        (6, '2024-12-01', '缺勤'),
        (6, '2024-12-02', '正常'),
    ]
    cur.executemany(
        f'INSERT INTO `{DB_NAME}`.`attendance` (employee_id, work_date, status) VALUES (%s,%s,%s)',
        attendance,
    )

    leaves = [
        (4, '年假', '2024-11-10', '2024-11-12', 3),
        (5, '病假', '2024-10-05', '2024-10-06', 2),
        (6, '事假', '2024-09-01', '2024-09-01', 1),
    ]
    cur.executemany(
        f'INSERT INTO `{DB_NAME}`.`leave_request` (employee_id, leave_type, start_date, end_date, days) '
        f'VALUES (%s,%s,%s,%s,%s)',
        leaves,
    )
    return True


class Command(BaseCommand):
    help = '创建 hr_dw 人力演示库并注册 NL2SQL 数据源'

    def handle(self, *args, **options):
        db_cfg = settings.DATABASES['default']
        conn = _root_conn()
        try:
            with conn.cursor(pymysql.cursors.DictCursor) as cur:
                for ddl in DDL_STATEMENTS:
                    cur.execute(ddl)
                _grant_readonly(cur, DB_NAME)
                seeded = _seed_demo_data(cur)
        finally:
            conn.close()

        if seeded:
            self.stdout.write(self.style.SUCCESS(f'已创建 `{DB_NAME}` 演示表并灌入数据'))
        else:
            self.stdout.write(f'`{DB_NAME}` 已有数据，跳过灌数')

        removed, _ = Nl2sqlDatasource.objects.filter(
            ds_name='本地业务库',
            database_name='db_analysis',
        ).delete()
        if removed:
            self.stdout.write(self.style.WARNING(f'已删除重复数据源「本地业务库」×{removed}'))

        ds, created = Nl2sqlDatasource.objects.get_or_create(
            ds_name=DS_NAME,
            defaults={
                'host': db_cfg.get('HOST', '127.0.0.1'),
                'port': int(db_cfg.get('PORT', 3306)),
                'database_name': DB_NAME,
                'username': READ_USER,
                'password_enc': encrypt_secret(READ_PASSWORD),
                'table_whitelist': BUSINESS_TABLES,
                'status': 1,
                'last_test_ok': True,
                'last_test_at': timezone.now(),
            },
        )
        if not created:
            ds.host = db_cfg.get('HOST', '127.0.0.1')
            ds.port = int(db_cfg.get('PORT', 3306))
            ds.database_name = DB_NAME
            ds.username = READ_USER
            ds.password_enc = encrypt_secret(READ_PASSWORD)
            ds.table_whitelist = BUSINESS_TABLES
            ds.status = 1
            ds.last_test_ok = True
            ds.last_test_at = timezone.now()
            ds.save()

        self.stdout.write(self.style.SUCCESS(f'数据源「{DS_NAME}」已就绪（id={ds.id}）'))

        sem_new = 0
        for idx, (table, column, alias, desc) in enumerate(BUSINESS_SEMANTICS):
            _, is_new = Nl2sqlSemantic.objects.get_or_create(
                datasource=ds,
                table_name=table,
                column_name=column,
                defaults={
                    'alias': alias,
                    'description': desc,
                    'visible_to_llm': True,
                    'sort_order': idx,
                },
            )
            if is_new:
                sem_new += 1
        if sem_new:
            self.stdout.write(self.style.SUCCESS(f'已创建 {sem_new} 条人力语义配置'))

        self.stdout.write(self.style.SUCCESS(
            f'只读账号 {READ_USER} 已授权 {DB_NAME}。'
            '可在「自然语言查询」选择「人力分析库」体验人力分析问题。'
        ))
