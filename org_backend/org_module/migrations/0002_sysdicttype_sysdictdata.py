from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    dependencies = [
        ('org_module', '0001_initial'),
    ]

    operations = [
        migrations.CreateModel(
            name='SysDictType',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('dict_name', models.CharField(max_length=64, verbose_name='字典名称')),
                ('dict_type', models.CharField(db_index=True, max_length=64, unique=True, verbose_name='字典类型编码')),
                ('description', models.CharField(default='', max_length=256, verbose_name='描述')),
                ('status', models.IntegerField(default=1, verbose_name='状态（1启用 0禁用）')),
                ('create_time', models.DateTimeField(auto_now_add=True, verbose_name='创建时间')),
            ],
            options={
                'verbose_name': '字典类型',
                'verbose_name_plural': '字典类型',
                'db_table': 'sys_dict_type',
            },
        ),
        migrations.CreateModel(
            name='SysDictData',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('dict_label', models.CharField(max_length=64, verbose_name='字典标签')),
                ('dict_value', models.CharField(max_length=64, verbose_name='字典键值')),
                ('sort_order', models.IntegerField(default=0, verbose_name='排序')),
                ('status', models.IntegerField(default=1, verbose_name='状态（1启用 0禁用）')),
                ('css_class', models.CharField(default='', max_length=64, verbose_name='样式类名')),
                ('is_default', models.BooleanField(default=False, verbose_name='是否默认')),
                ('remark', models.CharField(default='', max_length=256, verbose_name='备注')),
                ('create_time', models.DateTimeField(auto_now_add=True, verbose_name='创建时间')),
                ('dict_type', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='items', to='org_module.sysdicttype', verbose_name='字典类型')),
            ],
            options={
                'verbose_name': '字典数据',
                'verbose_name_plural': '字典数据',
                'db_table': 'sys_dict_data',
                'ordering': ['sort_order', 'id'],
                'unique_together': {('dict_type', 'dict_value')},
            },
        ),
    ]
