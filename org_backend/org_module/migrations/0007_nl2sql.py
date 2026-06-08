import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('org_module', '0006_user_must_change_password'),
    ]

    operations = [
        migrations.CreateModel(
            name='Nl2sqlModel',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('model_name', models.CharField(max_length=128, verbose_name='模型名称')),
                ('provider', models.CharField(default='remote', max_length=32, verbose_name='提供商')),
                ('api_base', models.CharField(default='', max_length=512, verbose_name='API地址')),
                ('api_key_enc', models.TextField(default='', verbose_name='API密钥(加密)')),
                ('model_purpose', models.CharField(default='chat', max_length=32, verbose_name='用途')),
                ('temperature', models.FloatField(default=0.1, verbose_name='温度')),
                ('max_tokens', models.IntegerField(default=2000, verbose_name='最大Token')),
                ('is_default', models.BooleanField(default=False, verbose_name='是否默认')),
                ('status', models.IntegerField(default=1, verbose_name='状态(1启用0禁用)')),
                ('remark', models.CharField(default='', max_length=256, verbose_name='备注')),
                ('create_time', models.DateTimeField(auto_now_add=True)),
                ('update_time', models.DateTimeField(auto_now=True)),
            ],
            options={
                'verbose_name': 'NL2SQL模型',
                'db_table': 'nl2sql_model',
                'ordering': ['-is_default', 'id'],
            },
        ),
        migrations.CreateModel(
            name='Nl2sqlDatasource',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('ds_name', models.CharField(max_length=128, verbose_name='数据源名称')),
                ('db_type', models.CharField(default='mysql', max_length=32, verbose_name='数据库类型')),
                ('host', models.CharField(default='127.0.0.1', max_length=128)),
                ('port', models.IntegerField(default=3306)),
                ('database_name', models.CharField(max_length=128, verbose_name='库名')),
                ('username', models.CharField(default='', max_length=128)),
                ('password_enc', models.TextField(default='', verbose_name='密码(加密)')),
                ('table_whitelist', models.JSONField(blank=True, default=list, verbose_name='表白名单')),
                ('status', models.IntegerField(default=1, verbose_name='状态')),
                ('last_test_at', models.DateTimeField(blank=True, null=True)),
                ('last_test_ok', models.BooleanField(default=False)),
                ('create_time', models.DateTimeField(auto_now_add=True)),
                ('update_time', models.DateTimeField(auto_now=True)),
                ('create_by', models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, to='org_module.sysuser', verbose_name='创建人')),
            ],
            options={
                'verbose_name': 'NL2SQL数据源',
                'db_table': 'nl2sql_datasource',
                'ordering': ['id'],
            },
        ),
        migrations.CreateModel(
            name='Nl2sqlSemantic',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('table_name', models.CharField(max_length=128, verbose_name='表名')),
                ('column_name', models.CharField(blank=True, default='', max_length=128, verbose_name='字段名(空=表级)')),
                ('alias', models.CharField(default='', max_length=128, verbose_name='别名')),
                ('description', models.CharField(default='', max_length=512, verbose_name='描述')),
                ('visible_to_llm', models.BooleanField(default=True, verbose_name='对LLM可见')),
                ('sort_order', models.IntegerField(default=0)),
                ('create_time', models.DateTimeField(auto_now_add=True)),
                ('datasource', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='semantics', to='org_module.nl2sqldatasource')),
            ],
            options={
                'verbose_name': 'NL2SQL语义',
                'db_table': 'nl2sql_semantic',
                'ordering': ['sort_order', 'id'],
            },
        ),
        migrations.CreateModel(
            name='Nl2sqlQueryHistory',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('question', models.TextField(verbose_name='自然语言问题')),
                ('generated_sql', models.TextField(default='', verbose_name='生成SQL')),
                ('chart_type', models.CharField(default='table', max_length=32, verbose_name='图表类型')),
                ('status', models.IntegerField(default=1)),
                ('row_count', models.IntegerField(default=0)),
                ('duration_ms', models.IntegerField(default=0)),
                ('error_msg', models.CharField(default='', max_length=512)),
                ('result_preview', models.JSONField(blank=True, default=list, verbose_name='结果预览')),
                ('is_favorite', models.BooleanField(default=False)),
                ('create_time', models.DateTimeField(auto_now_add=True)),
                ('datasource', models.ForeignKey(null=True, on_delete=django.db.models.deletion.SET_NULL, to='org_module.nl2sqldatasource')),
                ('model', models.ForeignKey(null=True, on_delete=django.db.models.deletion.SET_NULL, to='org_module.nl2sqlmodel')),
                ('user', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='nl2sql_histories', to='org_module.sysuser')),
            ],
            options={
                'verbose_name': 'NL2SQL查询历史',
                'db_table': 'nl2sql_query_history',
                'ordering': ['-create_time'],
            },
        ),
    ]
