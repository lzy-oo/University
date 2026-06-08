from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('org_module', '0009_department_upgrade'),
    ]

    operations = [
        migrations.AddField(
            model_name='sysuser',
            name='token_version',
            field=models.PositiveIntegerField(default=0, verbose_name='JWT版本号'),
        ),
    ]
