from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('org_module', '0005_user_position_notifications'),
    ]

    operations = [
        migrations.AddField(
            model_name='sysuser',
            name='must_change_password',
            field=models.BooleanField(default=False, verbose_name='是否须首次登录改密'),
        ),
    ]
