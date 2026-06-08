"""演示用户种子：与部门树、组织角色一一对应。默认密码见 DEMO_USER_PASSWORD。"""

DEMO_USER_PASSWORD = '123456'

# dept_name 须与 seed_departments 中部门名称一致
DEMO_USERS = [
    # —— 系统 ——
    {
        'username': '管理员',
        'nickname': '超级管理员',
        'real_name': '系统管理员',
        'email': 'admin@example.com',
        'telephone': '13800000000',
        'dept_name': None,
        'role_code': 'super_admin',
        'is_superuser': True,
    },
    # —— 总公司 ——
    {
        'username': '张总',
        'nickname': '张总',
        'real_name': '张建国',
        'email': 'zhangzong@example.com',
        'telephone': '13800000001',
        'dept_name': '总公司',
        'role_code': 'hq_manager',
    },
    # —— 研发中心 ——
    {
        'username': '张三',
        'nickname': '张三',
        'real_name': '张三',
        'email': 'zhangsan@example.com',
        'telephone': '13800000013',
        'dept_name': '研发中心',
        'role_code': 'dept_manager',
    },
    {
        'username': '李四',
        'nickname': '李四',
        'real_name': '李四',
        'email': 'lisi@example.com',
        'telephone': '13800000014',
        'dept_name': '前端组',
        'role_code': 'rd_staff',
    },
    {
        'username': '王五',
        'nickname': '王五',
        'real_name': '王五',
        'email': 'wangwu@example.com',
        'telephone': '13800000015',
        'dept_name': '后端组',
        'role_code': 'rd_staff',
    },
    {
        'username': '赵六',
        'nickname': '赵六',
        'real_name': '赵六',
        'email': 'zhaoliu@example.com',
        'telephone': '13800000016',
        'dept_name': '测试组',
        'role_code': 'rd_staff',
    },
    # —— 职能与业务部门 ——
    {
        'username': '孙七',
        'nickname': '孙七',
        'real_name': '孙七',
        'email': 'sunqi@example.com',
        'telephone': '13800000020',
        'dept_name': '市场营销部',
        'role_code': 'market_staff',
    },
    {
        'username': '周八',
        'nickname': '周八',
        'real_name': '周八',
        'email': 'zhouba@example.com',
        'telephone': '13800000030',
        'dept_name': '人力资源部',
        'role_code': 'hr_admin',
    },
    {
        'username': '吴九',
        'nickname': '吴九',
        'real_name': '吴九',
        'email': 'wujiu@example.com',
        'telephone': '13800000040',
        'dept_name': '财务部',
        'role_code': 'finance_admin',
    },
]

KEEP_USERNAMES = frozenset(u['username'] for u in DEMO_USERS)
