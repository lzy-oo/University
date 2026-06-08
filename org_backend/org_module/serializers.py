import re
from rest_framework import serializers
from .models import *


class SysRoleSimpleSerializer(serializers.ModelSerializer):
    class Meta:
        model = SysRole
        fields = ['id', 'role_name', 'role_code']


class SysUserSerializer(serializers.ModelSerializer):
    roles = serializers.SerializerMethodField()
    role_ids = serializers.ListField(
        child=serializers.IntegerField(), write_only=True, required=False
    )
    role_names = serializers.SerializerMethodField()
    department_name = serializers.SerializerMethodField()
    department_id = serializers.PrimaryKeyRelatedField(
        queryset=SysDepartment.objects.all(),
        source='department',
        allow_null=True,
        required=False,
    )
    password = serializers.CharField(write_only=True, required=False, min_length=6)

    class Meta:
        model = SysUser
        fields = [
            'id', 'username', 'password', 'nickname', 'real_name',
            'gender', 'email', 'telephone', 'position', 'department', 'department_id', 'department_name',
            'avatar', 'is_superuser', 'status', 'create_time', 'last_login_time',
            'roles', 'role_ids', 'role_names',
        ]
        read_only_fields = ['create_time', 'last_login_time', 'is_superuser']

    def get_department_name(self, obj):
        return obj.department.dept_name if obj.department else ''

    def get_roles(self, obj):
        role_qs = SysRole.objects.filter(sysuserrolerelation__user=obj).order_by('sort_order')
        return SysRoleSimpleSerializer(role_qs, many=True).data

    def get_role_names(self, obj):
        return list(
            SysRole.objects.filter(sysuserrolerelation__user=obj)
            .order_by('sort_order')
            .values_list('role_name', flat=True)
        )

    def validate_role_ids(self, value):
        if value is None:
            return value
        from .menu_utils import is_super_admin_user
        from .permissions_util import user_has_permission
        from .role_seed_data import PROTECTED_ROLE_CODES

        request = self.context.get('request')
        operator_id = getattr(getattr(request, 'user', None), 'id', None) if request else None
        if is_super_admin_user(operator_id):
            return value
        if self.instance is None:
            if not user_has_permission(operator_id, 'user:add') and not user_has_permission(operator_id, 'role:assign'):
                raise serializers.ValidationError('无权分配角色')
        elif not user_has_permission(operator_id, 'role:assign'):
            raise serializers.ValidationError('无权分配角色，需要角色分配权限')
        protected_ids = set(
            SysRole.objects.filter(role_code__in=PROTECTED_ROLE_CODES).values_list('id', flat=True)
        )
        for rid in value:
            if rid in protected_ids:
                raise serializers.ValidationError('无权分配内置超级管理员角色')
        return value

    def _sync_roles(self, user, role_ids):
        if role_ids is None:
            return
        SysUserRoleRelation.objects.filter(user=user).delete()
        if role_ids:
            SysUserRoleRelation.objects.bulk_create([
                SysUserRoleRelation(user=user, role_id=rid) for rid in role_ids
            ])

    def _apply_password(self, validated_data, *, explicit_password: str | None):
        from django.contrib.auth.hashers import make_password
        from .password_template_util import resolve_import_default_password, validate_password_strength

        if explicit_password:
            pwd_err = validate_password_strength(explicit_password)
            if pwd_err:
                raise serializers.ValidationError({'password': pwd_err})
            validated_data['password_hash'] = make_password(explicit_password)
            validated_data['must_change_password'] = False
            return
        pwd, must_change = resolve_import_default_password(
            username=validated_data['username'],
            nickname=validated_data.get('nickname', ''),
            telephone=validated_data.get('telephone', ''),
        )
        pwd_err = validate_password_strength(pwd)
        if pwd_err:
            raise serializers.ValidationError({'password': pwd_err})
        validated_data['password_hash'] = make_password(pwd)
        validated_data['must_change_password'] = must_change

    def create(self, validated_data):
        role_ids = validated_data.pop('role_ids', None)
        raw = validated_data.pop('password', None)
        explicit = (raw or '').strip() or None
        self._apply_password(validated_data, explicit_password=explicit)
        user = super().create(validated_data)
        self._sync_roles(user, role_ids if role_ids is not None else [])
        return user

    def update(self, instance, validated_data):
        role_ids = validated_data.pop('role_ids', None)
        password = validated_data.pop('password', None)
        if password:
            from django.contrib.auth.hashers import make_password
            from .password_template_util import validate_password_strength

            pwd_err = validate_password_strength(password)
            if pwd_err:
                raise serializers.ValidationError({'password': pwd_err})
            validated_data['password_hash'] = make_password(password)
            validated_data['must_change_password'] = False
        user = super().update(instance, validated_data)
        self._sync_roles(user, role_ids)
        return user


class SysRoleSerializer(serializers.ModelSerializer):
    user_count = serializers.SerializerMethodField()
    menu_count = serializers.SerializerMethodField()
    permission_count = serializers.SerializerMethodField()

    class Meta:
        model = SysRole
        fields = [
            'id', 'role_name', 'role_code', 'description', 'sort_order', 'status',
            'create_time', 'user_count', 'menu_count', 'permission_count',
        ]

    def get_user_count(self, obj):
        return SysUserRoleRelation.objects.filter(role=obj).count()

    def get_menu_count(self, obj):
        return SysRoleMenuRelation.objects.filter(role=obj).count()

    def get_permission_count(self, obj):
        return SysRolePermissionRelation.objects.filter(role=obj).count()


class SysMenuSerializer(serializers.ModelSerializer):
    children = serializers.SerializerMethodField()

    class Meta:
        model = SysMenu
        fields = '__all__'
        extra_kwargs = {
            'path': {'allow_blank': True, 'required': False},
            'component': {'allow_blank': True, 'required': False},
            'icon': {'allow_blank': True, 'required': False},
            'permission': {'allow_blank': True, 'required': False},
        }

    def get_children(self, obj):
        if not self.context.get('is_tree', True):
            return []
        qs = obj.children.order_by('sort_order')
        # include_hidden=True：管理页展示全部；侧栏树仅过滤「隐藏」，保留「已禁用」
        if not self.context.get('include_hidden'):
            if self.context.get('visible_only', True):
                qs = qs.filter(visible=1)
            if self.context.get('active_only', True):
                qs = qs.filter(status=1)
        allowed = self.context.get('allowed_menu_ids')
        if allowed is not None:
            qs = qs.filter(id__in=allowed)
        child_ctx = {
            'is_tree': True,
            'allowed_menu_ids': allowed,
            'include_hidden': self.context.get('include_hidden', False),
            'visible_only': self.context.get('visible_only', True),
            'active_only': self.context.get('active_only', True),
        }
        return SysMenuSerializer(qs, many=True, context=child_ctx).data


class SysPermissionSerializer(serializers.ModelSerializer):
    permission_code = serializers.CharField(required=False)
    children = serializers.SerializerMethodField()
    menu_name = serializers.SerializerMethodField()
    parent_id = serializers.PrimaryKeyRelatedField(
        queryset=SysPermission.objects.all(),
        source='parent',
        required=False,
        allow_null=True,
    )
    menu_id = serializers.PrimaryKeyRelatedField(
        queryset=SysMenu.objects.all(),
        source='menu',
        required=False,
        allow_null=True,
    )

    class Meta:
        model = SysPermission
        fields = [
            'id', 'parent_id', 'permission_name', 'permission_code',
            'permission_type', 'menu_id', 'menu_name', 'api_path', 'description',
            'sort_order', 'status', 'create_time', 'children',
        ]
        read_only_fields = ['create_time']

    def get_menu_name(self, obj):
        return obj.menu.menu_name if obj.menu_id else ''

    def get_children(self, obj):
        if not self.context.get('is_tree', False):
            return []
        allowed = self.context.get('allowed_perm_ids')
        qs = obj.children.order_by('sort_order')
        if allowed is not None:
            qs = qs.filter(id__in=allowed)
        return SysPermissionSerializer(
            qs, many=True, context=self.context,
        ).data

    def validate_permission_code(self, value):
        if not value:
            raise serializers.ValidationError('该字段不能为空')
        return value


class SysDepartmentSerializer(serializers.ModelSerializer):
    children = serializers.SerializerMethodField()
    parent_name = serializers.SerializerMethodField()
    user_count = serializers.SerializerMethodField()
    admin_count = serializers.SerializerMethodField()
    leader_id = serializers.PrimaryKeyRelatedField(
        queryset=SysUser.objects.filter(status=1),
        source='leader_user',
        required=False,
        allow_null=True,
    )
    leader_name = serializers.SerializerMethodField()
    leader_username = serializers.SerializerMethodField()

    class Meta:
        model = SysDepartment
        fields = [
            'id', 'dept_name', 'dept_code', 'description', 'allow_join', 'auto_approve',
            'parent', 'parent_name', 'leader_id', 'leader_name', 'leader_username',
            'phone', 'email', 'sort_order', 'status', 'create_time', 'children', 'user_count', 'admin_count',
        ]

    def get_parent_name(self, obj):
        return obj.parent.dept_name if obj.parent_id else ''

    def get_user_count(self, obj):
        return SysUser.objects.filter(department=obj).count()

    def get_admin_count(self, obj):
        return obj.admin_relations.count()

    def get_leader_name(self, obj):
        if not obj.leader_user_id:
            return ''
        u = obj.leader_user
        return (u.real_name or u.nickname or u.username).strip()

    def get_leader_username(self, obj):
        if not obj.leader_user_id:
            return ''
        return obj.leader_user.username

    def get_children(self, obj):
        qs = obj.children.order_by('sort_order')
        scope_ids = self.context.get('scope_ids')
        if scope_ids is not None:
            qs = qs.filter(id__in=scope_ids)
        if self.context.get('active_only'):
            qs = qs.filter(status=1)
        if not qs.exists():
            return []
        return SysDepartmentSerializer(qs, many=True, context=self.context).data

    def validate(self, attrs):
        from .dept_leader_util import validate_leader_for_department

        parent = attrs.get('parent')
        if parent is None and self.instance:
            parent = self.instance.parent
        if self.instance and parent and parent.id == self.instance.id:
            raise serializers.ValidationError({'parent': '上级部门不能选择自己'})

        request = self.context.get('request')
        if request and self.instance and 'parent' in attrs:
            from .dept_scope_util import is_dept_in_scope, managed_dept_ids_for_user

            scope_ids = managed_dept_ids_for_user(request.user.id)
            if scope_ids is not None:
                new_parent = attrs.get('parent')
                if self.instance.parent_id and new_parent is None:
                    raise serializers.ValidationError({'parent': '无权将部门调整为顶级部门'})
                if new_parent and not is_dept_in_scope(new_parent.id, scope_ids):
                    raise serializers.ValidationError({'parent': '无权选择该上级部门'})

        leader_user = attrs.get('leader_user')
        if leader_user is not None or 'leader_user' in attrs:
            dept = self.instance
            if not dept and not parent:
                parent = None
            err = validate_leader_for_department(leader_user, dept, parent)
            if err:
                raise serializers.ValidationError({'leader_id': err})

        dept_code = attrs.get('dept_code')
        if dept_code is not None:
            dept_code = (dept_code or '').strip()
            attrs['dept_code'] = dept_code
            if dept_code:
                qs = SysDepartment.objects.filter(dept_code=dept_code)
                if self.instance:
                    qs = qs.exclude(pk=self.instance.pk)
                parent_for_scope = attrs.get('parent')
                if parent_for_scope is None and self.instance:
                    parent_for_scope = self.instance.parent
                if parent_for_scope:
                    qs = qs.filter(parent=parent_for_scope)
                else:
                    qs = qs.filter(parent__isnull=True)
                if qs.exists():
                    raise serializers.ValidationError({'dept_code': '同级部门编码已存在'})
        return attrs


class SysDictTypeSerializer(serializers.ModelSerializer):
    data_count = serializers.SerializerMethodField()

    class Meta:
        model = SysDictType
        fields = '__all__'

    def get_data_count(self, obj):
        return SysDictData.objects.filter(dict_type=obj).count()

    def validate_dict_type(self, value):
        if not re.match(r'^[a-z][a-z0-9_]*$', value):
            raise serializers.ValidationError('类型编码须以小写字母开头，仅含小写字母、数字、下划线')
        return value


class SysDictDataSerializer(serializers.ModelSerializer):
    dict_type_code = serializers.CharField(source='dict_type.dict_type', read_only=True)
    dict_type_name = serializers.CharField(source='dict_type.dict_name', read_only=True)
    dict_type_id = serializers.PrimaryKeyRelatedField(
        queryset=SysDictType.objects.all(), source='dict_type', write_only=False
    )

    class Meta:
        model = SysDictData
        fields = [
            'id', 'dict_type', 'dict_type_id', 'dict_type_code', 'dict_type_name',
            'dict_label', 'dict_value', 'sort_order', 'status', 'css_class',
            'is_default', 'remark', 'create_time',
        ]

    def validate(self, attrs):
        dict_type = attrs.get('dict_type') or (self.instance.dict_type if self.instance else None)
        dict_value = attrs.get('dict_value')
        if dict_type and dict_value is not None:
            qs = SysDictData.objects.filter(dict_type=dict_type, dict_value=dict_value)
            if self.instance:
                qs = qs.exclude(pk=self.instance.pk)
            if qs.exists():
                raise serializers.ValidationError({'dict_value': '该类型下键值已存在'})
        return attrs


class SysLogSerializer(serializers.ModelSerializer):
    class Meta:
        model = SysLog
        fields = '__all__'


class SysNotificationSerializer(serializers.ModelSerializer):
    class Meta:
        model = SysNotification
        fields = ['id', 'title', 'content', 'notify_type', 'is_read', 'create_time']


class SysConfigSerializer(serializers.ModelSerializer):
    config_key = serializers.CharField(required=False)
    type_label = serializers.SerializerMethodField()

    class Meta:
        model = SysConfig
        fields = '__all__'

    def get_type_label(self, obj):
        return {0: '字符串', 1: '数字', 2: '布尔', 3: 'JSON'}.get(obj.config_type, '字符串')

    def validate_config_key(self, value):
        if not value:
            raise serializers.ValidationError('该字段不能为空')
        if not re.match(r'^[a-z][a-z0-9_]*$', value):
            raise serializers.ValidationError('配置键须以小写字母开头，仅含小写字母、数字、下划线')
        return value

    def validate(self, attrs):
        import json
        config_type = attrs.get('config_type')
        if config_type is None and self.instance:
            config_type = self.instance.config_type
        config_type = config_type if config_type is not None else 0
        value = attrs.get('config_value')
        if value is None and self.instance:
            value = self.instance.config_value
        if value is None:
            return attrs
        value = str(value).strip()
        attrs['config_value'] = value
        if config_type == 1:
            try:
                float(value)
            except ValueError:
                raise serializers.ValidationError({'config_value': '数字类型配置值须为有效数字'})
        elif config_type == 2:
            if value.lower() not in ('true', 'false', '1', '0', 'yes', 'no'):
                raise serializers.ValidationError({'config_value': '布尔类型配置值须为 true/false'})
        elif config_type == 3:
            try:
                json.loads(value)
            except json.JSONDecodeError:
                raise serializers.ValidationError({'config_value': 'JSON 类型配置值格式不正确'})
        return attrs


class LoginSerializer(serializers.Serializer):
    username = serializers.CharField()
    password = serializers.CharField()


class ResetPasswordSerializer(serializers.Serializer):
    userId = serializers.IntegerField()
