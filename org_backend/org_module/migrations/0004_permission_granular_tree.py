# Generated manually for granular permission tree
from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    dependencies = [
        ('org_module', '0003_department_leader_user'),
    ]

    operations = [
        migrations.AddField(
            model_name='syspermission',
            name='parent',
            field=models.ForeignKey(
                blank=True, null=True, on_delete=django.db.models.deletion.CASCADE,
                related_name='children', to='org_module.syspermission', verbose_name='上级权限',
            ),
        ),
        migrations.AddField(
            model_name='syspermission',
            name='permission_type',
            field=models.SmallIntegerField(default=1, verbose_name='权限类型（0菜单 1接口）'),
        ),
        migrations.AddField(
            model_name='syspermission',
            name='menu',
            field=models.ForeignKey(
                blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL,
                related_name='bound_permissions', to='org_module.sysmenu', verbose_name='关联菜单',
            ),
        ),
        migrations.AddField(
            model_name='syspermission',
            name='api_path',
            field=models.CharField(default='', max_length=256, verbose_name='API路径'),
        ),
        migrations.AddField(
            model_name='syspermission',
            name='status',
            field=models.IntegerField(default=1, verbose_name='状态（1启用 0禁用）'),
        ),
    ]
