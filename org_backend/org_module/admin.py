from django.contrib import admin
from .models import *

@admin.register(SysUser)
class SysUserAdmin(admin.ModelAdmin):
    list_display = ['id', 'username', 'nickname', 'status', 'create_time']
    search_fields = ['username', 'nickname']

@admin.register(SysRole)
class SysRoleAdmin(admin.ModelAdmin):
    list_display = ['id', 'role_name', 'role_code', 'status']

@admin.register(SysMenu)
class SysMenuAdmin(admin.ModelAdmin):
    list_display = ['id', 'menu_name', 'menu_type', 'path', 'sort_order']

@admin.register(SysPermission)
class SysPermissionAdmin(admin.ModelAdmin):
    list_display = ['id', 'permission_name', 'permission_code']

@admin.register(SysDepartment)
class SysDepartmentAdmin(admin.ModelAdmin):
    list_display = ['id', 'dept_name', 'parent', 'leader_user']

@admin.register(SysLog)
class SysLogAdmin(admin.ModelAdmin):
    list_display = ['id', 'username', 'module', 'operation', 'create_time']

@admin.register(SysConfig)
class SysConfigAdmin(admin.ModelAdmin):
    list_display = ['id', 'config_key', 'config_value', 'config_type']
