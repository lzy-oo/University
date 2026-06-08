from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    dependencies = [
        ('org_module', '0008_nl2sql_p2'),
    ]

    operations = [
        migrations.AddField(
            model_name='sysdepartment',
            name='allow_join',
            field=models.IntegerField(default=0, verbose_name='允许申请加入（1是 0否）'),
        ),
        migrations.AddField(
            model_name='sysdepartment',
            name='auto_approve',
            field=models.IntegerField(default=0, verbose_name='自动审批（1是 0否）'),
        ),
        migrations.AddField(
            model_name='sysdepartment',
            name='dept_code',
            field=models.CharField(blank=True, default='', max_length=32, verbose_name='部门编码'),
        ),
        migrations.AddField(
            model_name='sysdepartment',
            name='description',
            field=models.CharField(blank=True, default='', max_length=500, verbose_name='部门描述'),
        ),
        migrations.CreateModel(
            name='SysDepartmentAdmin',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('create_time', models.DateTimeField(auto_now_add=True, verbose_name='创建时间')),
                ('department', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='admin_relations', to='org_module.sysdepartment', verbose_name='部门')),
                ('user', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='dept_admin_relations', to='org_module.sysuser', verbose_name='用户')),
            ],
            options={
                'verbose_name': '部门管理员',
                'verbose_name_plural': '部门管理员',
                'db_table': 'sys_department_admin',
                'unique_together': {('department', 'user')},
            },
        ),
        migrations.CreateModel(
            name='SysDepartmentJoinRequest',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('reason', models.CharField(blank=True, default='', max_length=500, verbose_name='申请理由')),
                ('status', models.IntegerField(default=0, verbose_name='状态（0待审 1通过 2拒绝）')),
                ('remark', models.CharField(blank=True, default='', max_length=500, verbose_name='处理备注')),
                ('create_time', models.DateTimeField(auto_now_add=True, verbose_name='申请时间')),
                ('handle_time', models.DateTimeField(blank=True, null=True, verbose_name='处理时间')),
                ('department', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='join_requests', to='org_module.sysdepartment', verbose_name='目标部门')),
                ('handler', models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name='handled_dept_join_requests', to='org_module.sysuser', verbose_name='处理人')),
                ('user', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='dept_join_requests', to='org_module.sysuser', verbose_name='申请人')),
            ],
            options={
                'verbose_name': '部门加入申请',
                'verbose_name_plural': '部门加入申请',
                'db_table': 'sys_department_join_request',
            },
        ),
    ]
