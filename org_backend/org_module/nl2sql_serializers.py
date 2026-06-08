from rest_framework import serializers

from .models import (
    Nl2sqlAuditRule, Nl2sqlBoardWidget, Nl2sqlDatasource, Nl2sqlModel,
    Nl2sqlQueryHistory, Nl2sqlSemantic,
)
from .nl2sql_crypto import decrypt_secret, encrypt_secret
from .nl2sql_ds_util import assert_not_system_database


class Nl2sqlModelSerializer(serializers.ModelSerializer):
    api_key = serializers.CharField(write_only=True, required=False, allow_blank=True)
    has_api_key = serializers.SerializerMethodField()

    class Meta:
        model = Nl2sqlModel
        fields = [
            'id', 'model_name', 'provider', 'api_base', 'api_key', 'has_api_key',
            'model_purpose', 'temperature', 'max_tokens', 'is_default', 'status',
            'remark', 'create_time', 'update_time',
        ]
        read_only_fields = ['create_time', 'update_time']

    def get_has_api_key(self, obj):
        return bool(obj.api_key_enc)

    def create(self, validated_data):
        api_key = (validated_data.pop('api_key', '') or '').strip()
        if api_key:
            validated_data['api_key_enc'] = encrypt_secret(api_key)
        if validated_data.get('is_default'):
            Nl2sqlModel.objects.filter(
                model_purpose=validated_data.get('model_purpose', Nl2sqlModel.PURPOSE_CHAT),
            ).update(is_default=False)
        return super().create(validated_data)

    def update(self, instance, validated_data):
        api_key = validated_data.pop('api_key', None)
        if api_key is not None:
            api_key = api_key.strip()
        # 编辑时留空表示不修改；仅在有新 Key 时才覆盖
        if api_key:
            instance.api_key_enc = encrypt_secret(api_key)
        if validated_data.get('is_default'):
            Nl2sqlModel.objects.filter(model_purpose=instance.model_purpose).exclude(
                id=instance.id,
            ).update(is_default=False)
        return super().update(instance, validated_data)


class Nl2sqlDatasourceSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, required=False, allow_blank=True)
    has_password = serializers.SerializerMethodField()

    class Meta:
        model = Nl2sqlDatasource
        fields = [
            'id', 'ds_name', 'db_type', 'host', 'port', 'database_name', 'username',
            'password', 'has_password', 'table_whitelist', 'status',
            'last_test_at', 'last_test_ok', 'create_time', 'update_time',
        ]
        read_only_fields = ['last_test_at', 'last_test_ok', 'create_time', 'update_time']

    def get_has_password(self, obj):
        return bool(obj.password_enc)

    def validate_database_name(self, value):
        assert_not_system_database(value)
        return value

    def create(self, validated_data):
        pwd = validated_data.pop('password', '')
        if pwd:
            validated_data['password_enc'] = encrypt_secret(pwd)
        request = self.context.get('request')
        if request and getattr(request.user, 'id', None):
            validated_data['create_by_id'] = request.user.id
        return super().create(validated_data)

    def update(self, instance, validated_data):
        pwd = validated_data.pop('password', None)
        if pwd:
            instance.password_enc = encrypt_secret(pwd)
        return super().update(instance, validated_data)


class Nl2sqlSemanticSerializer(serializers.ModelSerializer):
    datasource_name = serializers.CharField(source='datasource.ds_name', read_only=True)

    class Meta:
        model = Nl2sqlSemantic
        fields = [
            'id', 'datasource', 'datasource_name', 'table_name', 'column_name',
            'alias', 'description', 'visible_to_llm', 'sort_order', 'create_time',
        ]
        read_only_fields = ['create_time']


class Nl2sqlAuditRuleSerializer(serializers.ModelSerializer):
    class Meta:
        model = Nl2sqlAuditRule
        fields = [
            'id', 'rule_name', 'rule_type', 'rule_value', 'status', 'remark',
            'create_time', 'update_time',
        ]
        read_only_fields = ['create_time', 'update_time']


class Nl2sqlBoardWidgetSerializer(serializers.ModelSerializer):
    datasource_name = serializers.CharField(source='datasource.ds_name', read_only=True, default='')

    class Meta:
        model = Nl2sqlBoardWidget
        fields = [
            'id', 'title', 'question', 'generated_sql', 'chart_type', 'result_preview',
            'row_count', 'sort_order', 'status', 'last_refresh_at', 'create_time', 'update_time',
            'datasource', 'datasource_name', 'model', 'history',
        ]
        read_only_fields = [
            'generated_sql', 'question', 'result_preview', 'row_count',
            'last_refresh_at', 'create_time', 'update_time', 'history',
        ]


class Nl2sqlQueryHistorySerializer(serializers.ModelSerializer):
    datasource_name = serializers.CharField(source='datasource.ds_name', read_only=True, default='')
    model_name = serializers.CharField(source='model.model_name', read_only=True, default='')

    class Meta:
        model = Nl2sqlQueryHistory
        fields = [
            'id', 'question', 'generated_sql', 'chart_type', 'status', 'row_count',
            'duration_ms', 'error_msg', 'result_preview', 'is_favorite', 'create_time',
            'datasource', 'datasource_name', 'model', 'model_name',
        ]
        read_only_fields = fields
