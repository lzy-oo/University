from rest_framework_simplejwt.authentication import JWTAuthentication
from rest_framework import exceptions

from .models import SysUser


class OrgJWTAuthentication(JWTAuthentication):
    def get_user(self, validated_token):
        user_id = validated_token.get('user_id')
        if not user_id:
            raise exceptions.AuthenticationFailed('Token 无效')
        token_tv = validated_token.get('tv')
        try:
            user = SysUser.objects.get(id=user_id, status=1)
        except SysUser.DoesNotExist:
            raise exceptions.AuthenticationFailed('用户不存在')
        if token_tv is None or int(token_tv) != int(user.token_version):
            raise exceptions.AuthenticationFailed('登录已失效，请重新登录')
        user.is_authenticated = True
        return user
