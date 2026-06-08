"""创建 db_analysis 业务演示库、表、数据，并注册 NL2SQL 数据源与语义。"""
import pymysql
from django.conf import settings
from django.core.management.base import BaseCommand
from django.utils import timezone

from org_module.models import Nl2sqlDatasource, Nl2sqlSemantic
from org_module.nl2sql_crypto import encrypt_secret

DB_NAME = 'db_analysis'
DS_NAME = '销售分析库'
READ_USER = 'nl2sql_read'
READ_PASSWORD = 'Nl2sqlRead@2026'
READ_HOSTS = ['localhost', '127.0.0.1']

BUSINESS_TABLES = ['employee', 'product', 'customer', 'sales_order']

BUSINESS_SEMANTICS = [
    ('employee', '', '员工', '公司员工信息表'),
    ('employee', 'name', '姓名', ''),
    ('employee', 'dept', '部门', ''),
    ('employee', 'position', '职位', ''),
    ('employee', 'salary', '月薪', '单位：元'),
    ('employee', 'hire_date', '入职日期', ''),
    ('product', '', '产品', '产品目录表'),
    ('product', 'name', '产品名称', ''),
    ('product', 'category', '产品类别', ''),
    ('customer', '', '客户', '客户信息表'),
    ('customer', 'name', '客户名称', ''),
    ('customer', 'region', '所在区域', ''),
    ('sales_order', '', '销售订单', '员工销售订单明细'),
    ('sales_order', 'employee_id', '员工ID', '关联 employee.id'),
    ('sales_order', 'customer_id', '客户ID', '关联 customer.id'),
    ('sales_order', 'product_id', '产品ID', '关联 product.id'),
    ('sales_order', 'amount', '订单金额', '单位：元'),
    ('sales_order', 'order_date', '订单日期', ''),
]

DDL_STATEMENTS = [
    f"CREATE DATABASE IF NOT EXISTS `{DB_NAME}` DEFAULT CHARSET utf8mb4",
    f"""
    CREATE TABLE IF NOT EXISTS `{DB_NAME}`.`employee` (
      `id` INT PRIMARY KEY AUTO_INCREMENT,
      `name` VARCHAR(64) NOT NULL,
      `dept` VARCHAR(64) NOT NULL DEFAULT '',
      `position` VARCHAR(64) NOT NULL DEFAULT '',
      `salary` DECIMAL(10,2) NOT NULL DEFAULT 0,
      `hire_date` DATE NULL
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
    """,
    f"""
    CREATE TABLE IF NOT EXISTS `{DB_NAME}`.`product` (
      `id` INT PRIMARY KEY AUTO_INCREMENT,
      `name` VARCHAR(128) NOT NULL,
      `category` VARCHAR(64) NOT NULL DEFAULT ''
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
    """,
    f"""
    CREATE TABLE IF NOT EXISTS `{DB_NAME}`.`customer` (
      `id` INT PRIMARY KEY AUTO_INCREMENT,
      `name` VARCHAR(128) NOT NULL,
      `region` VARCHAR(64) NOT NULL DEFAULT ''
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
    """,
    f"""
    CREATE TABLE IF NOT EXISTS `{DB_NAME}`.`sales_order` (
      `id` INT PRIMARY KEY AUTO_INCREMENT,
      `employee_id` INT NOT NULL,
      `customer_id` INT NOT NULL,
      `product_id` INT NOT NULL,
      `amount` DECIMAL(12,2) NOT NULL DEFAULT 0,
      `order_date` DATE NOT NULL,
      INDEX idx_order_date (`order_date`),
      INDEX idx_employee (`employee_id`)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
    """,
]


def _root_conn():
    db = settings.DATABASES['default']
    return pymysql.connect(
        host=db.get('HOST', '127.0.0.1'),
        port=int(db.get('PORT', 3306)),
        user=db.get('USER', 'root'),
        password=db.get('PASSWORD', ''),
        charset='utf8mb4',
        autocommit=True,
    )


def _grant_readonly(cur, database_name: str) -> None:
    for host in READ_HOSTS:
        cur.execute(
            f"CREATE USER IF NOT EXISTS '{READ_USER}'@'{host}' IDENTIFIED BY %s",
            (READ_PASSWORD,),
        )
        cur.execute(f"GRANT SELECT ON `{database_name}`.* TO '{READ_USER}'@'{host}'")
    cur.execute('FLUSH PRIVILEGES')


def _seed_demo_data(cur):
    cur.execute(f'SELECT COUNT(*) AS c FROM `{DB_NAME}`.`employee`')
    if cur.fetchone()['c'] > 0:
        return False

    employees = [
        ('张伟', '销售部', '销售经理', 18000, '2020-03-15'),
        ('李娜', '销售部', '销售代表', 12000, '2021-06-01'),
        ('王强', '销售部', '销售代表', 11500, '2022-01-10'),
        ('刘洋', '市场部', '市场专员', 10000, '2021-09-20'),
        ('陈静', '研发部', '工程师', 15000, '2019-11-05'),
    ]
    cur.executemany(
        f'INSERT INTO `{DB_NAME}`.`employee` (name, dept, position, salary, hire_date) VALUES (%s,%s,%s,%s,%s)',
        employees,
    )

    products = [
        ('企业版软件', '软件'),
        ('标准版软件', '软件'),
        ('数据分析服务', '服务'),
        ('云存储套餐', '服务'),
        ('硬件网关', '硬件'),
    ]
    cur.executemany(
        f'INSERT INTO `{DB_NAME}`.`product` (name, category) VALUES (%s,%s)',
        products,
    )

    customers = [
        ('华东科技', '华东'),
        ('北方集团', '华北'),
        ('西南实业', '西南'),
        ('华南贸易', '华南'),
    ]
    cur.executemany(
        f'INSERT INTO `{DB_NAME}`.`customer` (name, region) VALUES (%s,%s)',
        customers,
    )

    orders = [
        (1, 1, 1, 128000, '2024-01-15'),
        (1, 2, 2, 86000, '2024-02-20'),
        (2, 3, 3, 45000, '2024-03-10'),
        (2, 1, 4, 32000, '2024-04-05'),
        (3, 4, 1, 156000, '2024-05-18'),
        (3, 2, 5, 28000, '2024-06-22'),
        (1, 3, 1, 98000, '2024-07-08'),
        (2, 4, 2, 72000, '2024-08-12'),
        (3, 1, 3, 54000, '2024-09-25'),
        (1, 2, 4, 41000, '2024-10-30'),
        (2, 3, 5, 36000, '2024-11-15'),
        (3, 4, 1, 112000, '2024-12-05'),
        (1, 1, 2, 67000, '2023-11-20'),
        (2, 2, 3, 39000, '2023-12-10'),
    ]
    cur.executemany(
        f'INSERT INTO `{DB_NAME}`.`sales_order` (employee_id, customer_id, product_id, amount, order_date) '
        f'VALUES (%s,%s,%s,%s,%s)',
        orders,
    )
    return True


class Command(BaseCommand):
    help = '创建 db_analysis 业务演示库并注册 NL2SQL 数据源'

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

        ds = Nl2sqlDatasource.objects.filter(database_name=DB_NAME).first()
        created = False
        if ds is None:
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
            ds.ds_name = DS_NAME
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
            self.stdout.write(self.style.SUCCESS(f'已创建 {sem_new} 条业务语义配置'))

        self.stdout.write(self.style.SUCCESS(
            f'只读账号 {READ_USER} 已授权 db_analysis（密码见 seed_db_analysis.py 中 READ_PASSWORD）'
        ))
        self.stdout.write(self.style.SUCCESS(
            '完成。可在「自然语言查询」选择「销售分析库」体验业务分析问题。'
        ))
