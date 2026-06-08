from django.db import models


class SysUser(models.Model):
    """用户表"""
    username = models.CharField(max_length=64, unique=True, db_index=True, verbose_name='用户名')
    password_hash = models.CharField(max_length=256, verbose_name='密码哈希值')
    nickname = models.CharField(max_length=64, verbose_name='昵称')
    real_name = models.CharField(max_length=64, default='', verbose_name='真实姓名')
    gender = models.IntegerField(default=0, verbose_name='性别（0未知 1男 2女）')
    email = models.CharField(max_length=128, default='', verbose_name='邮箱')
    telephone = models.CharField(max_length=20, default='', verbose_name='手机号')
    department = models.ForeignKey('SysDepartment', null=True, blank=True, on_delete=models.SET_NULL, verbose_name='所属部门')
    avatar = models.CharField(max_length=256, default='', verbose_name='头像URL')
    position = models.CharField(max_length=64, default='', verbose_name='岗位')
    is_superuser = models.BooleanField(default=False, verbose_name='是否超级管理员')
    status = models.IntegerField(default=1, verbose_name='状态（1启用 0禁用）')
    must_change_password = models.BooleanField(default=False, verbose_name='是否须首次登录改密')
    token_version = models.PositiveIntegerField(default=0, verbose_name='JWT版本号')
    create_time = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')
    last_login_time = models.DateTimeField(null=True, blank=True, verbose_name='最后登录时间')

    class Meta:
        db_table = 'sys_user'
        verbose_name = '用户'
        verbose_name_plural = verbose_name

    def __str__(self):
        return self.username


class SysRole(models.Model):
    """角色表"""
    role_name = models.CharField(max_length=64, verbose_name='角色名称')
    role_code = models.CharField(max_length=64, unique=True, verbose_name='角色标识')
    description = models.CharField(max_length=256, default='', verbose_name='描述')
    sort_order = models.IntegerField(default=0, verbose_name='排序')
    status = models.IntegerField(default=1, verbose_name='状态（1启用 0禁用）')
    create_time = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')

    class Meta:
        db_table = 'sys_role'
        verbose_name = '角色'
        verbose_name_plural = verbose_name

    def __str__(self):
        return self.role_name


class SysMenu(models.Model):
    """菜单表"""
    MENU_TYPE_CHOICES = ((0, '目录'), (1, '菜单'), (2, '按钮'))
    parent = models.ForeignKey('self', null=True, blank=True, on_delete=models.CASCADE, related_name='children', verbose_name='父菜单')
    menu_name = models.CharField(max_length=64, verbose_name='菜单名称')
    path = models.CharField(max_length=128, default='', verbose_name='路由路径')
    component = models.CharField(max_length=128, default='', verbose_name='组件路径')
    icon = models.CharField(max_length=64, default='', verbose_name='图标')
    menu_type = models.IntegerField(choices=MENU_TYPE_CHOICES, default=0, verbose_name='菜单类型')
    visible = models.IntegerField(default=1, verbose_name='是否可见（1显示 0隐藏）')
    is_frame = models.IntegerField(default=0, verbose_name='是否外链')
    permission = models.CharField(max_length=128, default='', verbose_name='权限标识')
    sort_order = models.IntegerField(default=0, verbose_name='排序')
    status = models.IntegerField(default=1, verbose_name='状态（1启用 0禁用）')
    create_time = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')

    class Meta:
        db_table = 'sys_menu'
        verbose_name = '菜单'
        verbose_name_plural = verbose_name

    def __str__(self):
        return self.menu_name


class SysPermission(models.Model):
    """权限表（树形：模块目录 + 菜单/接口权限）"""
    PERM_TYPE_MENU = 0
    PERM_TYPE_API = 1

    parent = models.ForeignKey(
        'self', null=True, blank=True, on_delete=models.CASCADE,
        related_name='children', verbose_name='上级权限',
    )
    permission_name = models.CharField(max_length=64, verbose_name='权限名称')
    permission_code = models.CharField(max_length=128, unique=True, verbose_name='权限标识')
    permission_type = models.SmallIntegerField(
        default=PERM_TYPE_API, verbose_name='权限类型（0菜单 1接口）',
    )
    menu = models.ForeignKey(
        SysMenu, null=True, blank=True, on_delete=models.SET_NULL,
        related_name='bound_permissions', verbose_name='关联菜单',
    )
    api_path = models.CharField(max_length=256, default='', verbose_name='API路径')
    description = models.CharField(max_length=256, default='', verbose_name='描述')
    sort_order = models.IntegerField(default=0, verbose_name='排序')
    status = models.IntegerField(default=1, verbose_name='状态（1启用 0禁用）')
    create_time = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')

    class Meta:
        db_table = 'sys_permission'
        verbose_name = '权限'
        verbose_name_plural = verbose_name

    def __str__(self):
        return self.permission_name


class SysDepartment(models.Model):
    """部门表"""
    dept_name = models.CharField(max_length=64, verbose_name='部门名称')
    dept_code = models.CharField(max_length=32, default='', blank=True, verbose_name='部门编码')
    description = models.CharField(max_length=500, default='', blank=True, verbose_name='部门描述')
    allow_join = models.IntegerField(default=0, verbose_name='允许申请加入（1是 0否）')
    auto_approve = models.IntegerField(default=0, verbose_name='自动审批（1是 0否）')
    parent = models.ForeignKey('self', null=True, blank=True, on_delete=models.CASCADE, related_name='children', verbose_name='上级部门')
    leader_user = models.ForeignKey(
        SysUser,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name='led_departments',
        verbose_name='负责人',
    )
    phone = models.CharField(max_length=20, default='', verbose_name='联系电话')
    email = models.CharField(max_length=128, default='', verbose_name='邮箱')
    sort_order = models.IntegerField(default=0, verbose_name='排序')
    status = models.IntegerField(default=1, verbose_name='状态（1启用 0禁用）')
    create_time = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')

    class Meta:
        db_table = 'sys_department'
        verbose_name = '部门'
        verbose_name_plural = verbose_name

    def __str__(self):
        return self.dept_name


class SysDepartmentAdmin(models.Model):
    """部门管理员（组织线，不自动授予系统角色）"""
    department = models.ForeignKey(SysDepartment, on_delete=models.CASCADE, related_name='admin_relations', verbose_name='部门')
    user = models.ForeignKey(SysUser, on_delete=models.CASCADE, related_name='dept_admin_relations', verbose_name='用户')
    create_time = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')

    class Meta:
        db_table = 'sys_department_admin'
        verbose_name = '部门管理员'
        verbose_name_plural = verbose_name
        unique_together = [('department', 'user')]


class SysDepartmentJoinRequest(models.Model):
    """部门加入申请"""
    STATUS_PENDING = 0
    STATUS_APPROVED = 1
    STATUS_REJECTED = 2
    department = models.ForeignKey(SysDepartment, on_delete=models.CASCADE, related_name='join_requests', verbose_name='目标部门')
    user = models.ForeignKey(SysUser, on_delete=models.CASCADE, related_name='dept_join_requests', verbose_name='申请人')
    reason = models.CharField(max_length=500, default='', blank=True, verbose_name='申请理由')
    status = models.IntegerField(default=STATUS_PENDING, verbose_name='状态（0待审 1通过 2拒绝）')
    remark = models.CharField(max_length=500, default='', blank=True, verbose_name='处理备注')
    handler = models.ForeignKey(
        SysUser,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name='handled_dept_join_requests',
        verbose_name='处理人',
    )
    create_time = models.DateTimeField(auto_now_add=True, verbose_name='申请时间')
    handle_time = models.DateTimeField(null=True, blank=True, verbose_name='处理时间')

    class Meta:
        db_table = 'sys_department_join_request'
        verbose_name = '部门加入申请'
        verbose_name_plural = verbose_name


class SysLog(models.Model):
    """操作日志表"""
    user = models.ForeignKey(SysUser, on_delete=models.SET_NULL, null=True, verbose_name='操作用户')
    username = models.CharField(max_length=64, verbose_name='用户名')
    module = models.CharField(max_length=64, verbose_name='操作模块')
    operation = models.CharField(max_length=64, verbose_name='操作类型')
    request_url = models.CharField(max_length=256, verbose_name='请求URL')
    request_method = models.CharField(max_length=10, verbose_name='请求方法')
    method_name = models.CharField(max_length=128, default='', verbose_name='方法名')
    request_params = models.TextField(default='', verbose_name='请求参数')
    ip = models.CharField(max_length=64, default='', verbose_name='IP地址')
    user_agent = models.CharField(max_length=512, default='', verbose_name='UserAgent')
    duration = models.IntegerField(default=0, verbose_name='耗时(ms)')
    status = models.IntegerField(default=1, verbose_name='状态（1成功 0失败）')
    error_msg = models.TextField(default='', verbose_name='错误信息')
    create_time = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')

    class Meta:
        db_table = 'sys_log'
        verbose_name = '操作日志'
        verbose_name_plural = verbose_name


class SysDictType(models.Model):
    """字典类型表"""
    dict_name = models.CharField(max_length=64, verbose_name='字典名称')
    dict_type = models.CharField(max_length=64, unique=True, db_index=True, verbose_name='字典类型编码')
    description = models.CharField(max_length=256, default='', verbose_name='描述')
    status = models.IntegerField(default=1, verbose_name='状态（1启用 0禁用）')
    create_time = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')

    class Meta:
        db_table = 'sys_dict_type'
        verbose_name = '字典类型'
        verbose_name_plural = verbose_name

    def __str__(self):
        return self.dict_name


class SysDictData(models.Model):
    """字典数据表"""
    dict_type = models.ForeignKey(
        SysDictType, on_delete=models.CASCADE, related_name='items', verbose_name='字典类型'
    )
    dict_label = models.CharField(max_length=64, verbose_name='字典标签')
    dict_value = models.CharField(max_length=64, verbose_name='字典键值')
    sort_order = models.IntegerField(default=0, verbose_name='排序')
    status = models.IntegerField(default=1, verbose_name='状态（1启用 0禁用）')
    css_class = models.CharField(max_length=64, default='', verbose_name='样式类名')
    is_default = models.BooleanField(default=False, verbose_name='是否默认')
    remark = models.CharField(max_length=256, default='', verbose_name='备注')
    create_time = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')

    class Meta:
        db_table = 'sys_dict_data'
        verbose_name = '字典数据'
        verbose_name_plural = verbose_name
        unique_together = ('dict_type', 'dict_value')
        ordering = ['sort_order', 'id']

    def __str__(self):
        return f'{self.dict_label}({self.dict_value})'


class SysConfig(models.Model):
    """系统配置表"""
    config_key = models.CharField(max_length=128, unique=True, verbose_name='配置键')
    config_value = models.TextField(verbose_name='配置值')
    config_type = models.IntegerField(default=0, verbose_name='配置类型（0字符串 1数字 2布尔 3JSON）')
    description = models.CharField(max_length=256, default='', verbose_name='描述')
    sort_order = models.IntegerField(default=0, verbose_name='排序')
    status = models.IntegerField(default=1, verbose_name='状态（1启用 0禁用）')
    create_time = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')

    class Meta:
        db_table = 'sys_config'
        verbose_name = '系统配置'
        verbose_name_plural = verbose_name


class SysUserRoleRelation(models.Model):
    """用户-角色关联表（无自增主键，复合主键）"""
    user = models.ForeignKey(SysUser, on_delete=models.CASCADE, verbose_name='用户')
    role = models.ForeignKey(SysRole, on_delete=models.CASCADE, verbose_name='角色')

    class Meta:
        db_table = 'sys_user_role_relation'
        unique_together = ('user', 'role')
        verbose_name = '用户-角色关联'


class SysRoleMenuRelation(models.Model):
    """角色-菜单关联表（无自增主键，复合主键）"""
    role = models.ForeignKey(SysRole, on_delete=models.CASCADE, verbose_name='角色')
    menu = models.ForeignKey(SysMenu, on_delete=models.CASCADE, verbose_name='菜单')

    class Meta:
        db_table = 'sys_role_menu_relation'
        unique_together = ('role', 'menu')
        verbose_name = '角色-菜单关联'


class SysRolePermissionRelation(models.Model):
    """角色-权限关联表（无自增主键，复合主键）"""
    role = models.ForeignKey(SysRole, on_delete=models.CASCADE, verbose_name='角色')
    permission = models.ForeignKey(SysPermission, on_delete=models.CASCADE, verbose_name='权限')

    class Meta:
        db_table = 'sys_role_permission_relation'
        unique_together = ('role', 'permission')
        verbose_name = '角色-权限关联'


class SysMenuPermissionRelation(models.Model):
    """菜单-权限关联表（无自增主键，复合主键）"""
    menu = models.ForeignKey(SysMenu, on_delete=models.CASCADE, verbose_name='菜单')
    permission = models.ForeignKey(SysPermission, on_delete=models.CASCADE, verbose_name='权限')

    class Meta:
        db_table = 'sys_menu_permission_relation'
        unique_together = ('menu', 'permission')
        verbose_name = '菜单-权限关联'


class SysNotification(models.Model):
    """站内消息通知"""
    TYPE_SYSTEM = 0
    TYPE_INFO = 1
    TYPE_WARN = 2

    user = models.ForeignKey(
        SysUser, on_delete=models.CASCADE, related_name='notifications', verbose_name='接收用户',
    )
    title = models.CharField(max_length=128, verbose_name='标题')
    content = models.CharField(max_length=512, default='', verbose_name='内容')
    notify_type = models.SmallIntegerField(default=TYPE_SYSTEM, verbose_name='类型')
    is_read = models.BooleanField(default=False, verbose_name='已读')
    create_time = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')

    class Meta:
        db_table = 'sys_notification'
        verbose_name = '站内通知'
        verbose_name_plural = verbose_name
        ordering = ['-create_time']


class Nl2sqlModel(models.Model):
    """NL2SQL 大模型配置"""
    PROVIDER_REMOTE = 'remote'
    PROVIDER_OLLAMA = 'ollama'
    PURPOSE_CHAT = 'chat'
    PURPOSE_EMBEDDING = 'embedding'

    model_name = models.CharField(max_length=128, verbose_name='模型名称')
    provider = models.CharField(max_length=32, default=PROVIDER_REMOTE, verbose_name='提供商')
    api_base = models.CharField(max_length=512, default='', verbose_name='API地址')
    api_key_enc = models.TextField(default='', verbose_name='API密钥(加密)')
    model_purpose = models.CharField(max_length=32, default=PURPOSE_CHAT, verbose_name='用途')
    temperature = models.FloatField(default=0.1, verbose_name='温度')
    max_tokens = models.IntegerField(default=2000, verbose_name='最大Token')
    is_default = models.BooleanField(default=False, verbose_name='是否默认')
    status = models.IntegerField(default=1, verbose_name='状态(1启用0禁用)')
    remark = models.CharField(max_length=256, default='', verbose_name='备注')
    create_time = models.DateTimeField(auto_now_add=True)
    update_time = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'nl2sql_model'
        verbose_name = 'NL2SQL模型'
        ordering = ['-is_default', 'id']


class Nl2sqlDatasource(models.Model):
    """NL2SQL 数据源"""
    ds_name = models.CharField(max_length=128, verbose_name='数据源名称')
    db_type = models.CharField(max_length=32, default='mysql', verbose_name='数据库类型')
    host = models.CharField(max_length=128, default='127.0.0.1')
    port = models.IntegerField(default=3306)
    database_name = models.CharField(max_length=128, verbose_name='库名')
    username = models.CharField(max_length=128, default='')
    password_enc = models.TextField(default='', verbose_name='密码(加密)')
    table_whitelist = models.JSONField(default=list, blank=True, verbose_name='表白名单')
    status = models.IntegerField(default=1, verbose_name='状态')
    last_test_at = models.DateTimeField(null=True, blank=True)
    last_test_ok = models.BooleanField(default=False)
    create_by = models.ForeignKey(
        SysUser, null=True, blank=True, on_delete=models.SET_NULL, verbose_name='创建人',
    )
    create_time = models.DateTimeField(auto_now_add=True)
    update_time = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'nl2sql_datasource'
        verbose_name = 'NL2SQL数据源'
        ordering = ['id']


class Nl2sqlSemantic(models.Model):
    """NL2SQL 语义配置"""
    datasource = models.ForeignKey(
        Nl2sqlDatasource, on_delete=models.CASCADE, related_name='semantics',
    )
    table_name = models.CharField(max_length=128, verbose_name='表名')
    column_name = models.CharField(max_length=128, default='', blank=True, verbose_name='字段名(空=表级)')
    alias = models.CharField(max_length=128, default='', verbose_name='别名')
    description = models.CharField(max_length=512, default='', verbose_name='描述')
    visible_to_llm = models.BooleanField(default=True, verbose_name='对LLM可见')
    sort_order = models.IntegerField(default=0)
    create_time = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'nl2sql_semantic'
        verbose_name = 'NL2SQL语义'
        ordering = ['sort_order', 'id']


class Nl2sqlQueryHistory(models.Model):
    """NL2SQL 查询历史"""
    STATUS_SUCCESS = 1
    STATUS_FAIL = 0

    user = models.ForeignKey(SysUser, on_delete=models.CASCADE, related_name='nl2sql_histories')
    datasource = models.ForeignKey(Nl2sqlDatasource, on_delete=models.SET_NULL, null=True)
    model = models.ForeignKey(Nl2sqlModel, on_delete=models.SET_NULL, null=True)
    question = models.TextField(verbose_name='自然语言问题')
    generated_sql = models.TextField(default='', verbose_name='生成SQL')
    chart_type = models.CharField(max_length=32, default='table', verbose_name='图表类型')
    status = models.IntegerField(default=STATUS_SUCCESS)
    row_count = models.IntegerField(default=0)
    duration_ms = models.IntegerField(default=0)
    error_msg = models.CharField(max_length=512, default='')
    result_preview = models.JSONField(default=list, blank=True, verbose_name='结果预览')
    is_favorite = models.BooleanField(default=False)
    create_time = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'nl2sql_query_history'
        verbose_name = 'NL2SQL查询历史'
        ordering = ['-create_time']


class Nl2sqlAuditRule(models.Model):
    """NL2SQL 审计规则"""
    TYPE_TABLE_DENY = 'table_deny'
    TYPE_COLUMN_DENY = 'column_deny'
    TYPE_MAX_ROWS = 'max_rows'

    rule_name = models.CharField(max_length=128, verbose_name='规则名称')
    rule_type = models.CharField(max_length=32, verbose_name='规则类型')
    rule_value = models.CharField(max_length=512, verbose_name='规则值')
    status = models.IntegerField(default=1, verbose_name='状态(1启用0禁用)')
    remark = models.CharField(max_length=256, default='', verbose_name='备注')
    create_time = models.DateTimeField(auto_now_add=True)
    update_time = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'nl2sql_audit_rule'
        verbose_name = 'NL2SQL审计规则'
        ordering = ['id']


class Nl2sqlBoardWidget(models.Model):
    """NL2SQL 看板卡片"""
    user = models.ForeignKey(
        SysUser, on_delete=models.CASCADE, related_name='nl2sql_widgets',
    )
    history = models.ForeignKey(
        Nl2sqlQueryHistory, null=True, blank=True, on_delete=models.SET_NULL,
        related_name='board_widgets',
    )
    title = models.CharField(max_length=128, verbose_name='卡片标题')
    datasource = models.ForeignKey(
        Nl2sqlDatasource, on_delete=models.CASCADE, related_name='board_widgets',
    )
    model = models.ForeignKey(
        Nl2sqlModel, null=True, blank=True, on_delete=models.SET_NULL,
    )
    question = models.TextField(default='', verbose_name='原始问题')
    generated_sql = models.TextField(default='', verbose_name='SQL')
    chart_type = models.CharField(max_length=32, default='table')
    result_preview = models.JSONField(default=dict, blank=True, verbose_name='结果快照')
    row_count = models.IntegerField(default=0)
    sort_order = models.IntegerField(default=0)
    status = models.IntegerField(default=1, verbose_name='状态(1显示0隐藏)')
    last_refresh_at = models.DateTimeField(null=True, blank=True)
    create_time = models.DateTimeField(auto_now_add=True)
    update_time = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'nl2sql_board_widget'
        verbose_name = 'NL2SQL看板卡片'
        ordering = ['sort_order', 'id']
