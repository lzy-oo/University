from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    dependencies = [
        ('org_module', '0004_permission_granular_tree'),
    ]

    operations = [
        migrations.AddField(
            model_name='sysuser',
            name='position',
            field=models.CharField(blank=True, default='', max_length=64, verbose_name='岗位'),
        ),
        migrations.CreateModel(
            name='SysNotification',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('title', models.CharField(max_length=128, verbose_name='标题')),
                ('content', models.CharField(default='', max_length=512, verbose_name='内容')),
                ('notify_type', models.SmallIntegerField(default=0, verbose_name='类型（0系统 1提醒 2警告）')),
                ('is_read', models.BooleanField(default=False, verbose_name='已读')),
                ('create_time', models.DateTimeField(auto_now_add=True, verbose_name='创建时间')),
                ('user', models.ForeignKey(
                    on_delete=django.db.models.deletion.CASCADE,
                    related_name='notifications',
                    to='org_module.sysuser',
                    verbose_name='接收用户',
                )),
            ],
            options={
                'verbose_name': '站内通知',
                'verbose_name_plural': '站内通知',
                'db_table': 'sys_notification',
                'ordering': ['-create_time'],
            },
        ),
    ]
