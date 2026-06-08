"""仅同步演示用户（需已存在部门与角色，可先执行 seed_departments、seed_dept_roles）。"""
from django.core.management.base import BaseCommand
from django.core.management import call_command


class Command(BaseCommand):
    help = '同步演示用户种子（各部门 + 对应角色）'

    def handle(self, *args, **options):
        call_command('sync_demo_data')
