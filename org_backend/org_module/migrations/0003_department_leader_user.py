from django.db import migrations, models
import django.db.models.deletion


def migrate_leader_text_to_user(apps, schema_editor):
    SysDepartment = apps.get_model('org_module', 'SysDepartment')
    SysUser = apps.get_model('org_module', 'SysUser')
    for dept in SysDepartment.objects.all():
        name = (getattr(dept, 'leader', None) or '').strip()
        if not name:
            continue
        allowed_ids = {dept.id}
        if dept.parent_id:
            allowed_ids.add(dept.parent_id)
        users = SysUser.objects.filter(department_id__in=allowed_ids, status=1)
        matched = None
        for u in users:
            if name in (u.real_name, u.nickname, u.username):
                matched = u
                break
        if matched:
            dept.leader_user_id = matched.id
            dept.save(update_fields=['leader_user_id'])


class Migration(migrations.Migration):

    dependencies = [
        ('org_module', '0002_sysdicttype_sysdictdata'),
    ]

    operations = [
        migrations.AddField(
            model_name='sysdepartment',
            name='leader_user',
            field=models.ForeignKey(
                blank=True,
                null=True,
                on_delete=django.db.models.deletion.SET_NULL,
                related_name='led_departments',
                to='org_module.sysuser',
                verbose_name='负责人',
            ),
        ),
        migrations.RunPython(migrate_leader_text_to_user, migrations.RunPython.noop),
        migrations.RemoveField(
            model_name='sysdepartment',
            name='leader',
        ),
    ]
