import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('org_module', '0007_nl2sql'),
    ]

    operations = [
        migrations.CreateModel(
            name='Nl2sqlAuditRule',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('rule_name', models.CharField(max_length=128, verbose_name='规则名称')),
                ('rule_type', models.CharField(max_length=32, verbose_name='规则类型')),
                ('rule_value', models.CharField(max_length=512, verbose_name='规则值')),
                ('status', models.IntegerField(default=1, verbose_name='状态(1启用0禁用)')),
                ('remark', models.CharField(default='', max_length=256, verbose_name='备注')),
                ('create_time', models.DateTimeField(auto_now_add=True)),
                ('update_time', models.DateTimeField(auto_now=True)),
            ],
            options={
                'verbose_name': 'NL2SQL审计规则',
                'db_table': 'nl2sql_audit_rule',
                'ordering': ['id'],
            },
        ),
        migrations.CreateModel(
            name='Nl2sqlBoardWidget',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('title', models.CharField(max_length=128, verbose_name='卡片标题')),
                ('question', models.TextField(default='', verbose_name='原始问题')),
                ('generated_sql', models.TextField(default='', verbose_name='SQL')),
                ('chart_type', models.CharField(default='table', max_length=32)),
                ('result_preview', models.JSONField(blank=True, default=dict, verbose_name='结果快照')),
                ('row_count', models.IntegerField(default=0)),
                ('sort_order', models.IntegerField(default=0)),
                ('status', models.IntegerField(default=1, verbose_name='状态(1显示0隐藏)')),
                ('last_refresh_at', models.DateTimeField(blank=True, null=True)),
                ('create_time', models.DateTimeField(auto_now_add=True)),
                ('update_time', models.DateTimeField(auto_now=True)),
                ('datasource', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='board_widgets', to='org_module.nl2sqldatasource')),
                ('history', models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name='board_widgets', to='org_module.nl2sqlqueryhistory')),
                ('model', models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, to='org_module.nl2sqlmodel')),
                ('user', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='nl2sql_widgets', to='org_module.sysuser')),
            ],
            options={
                'verbose_name': 'NL2SQL看板卡片',
                'db_table': 'nl2sql_board_widget',
                'ordering': ['sort_order', 'id'],
            },
        ),
    ]
