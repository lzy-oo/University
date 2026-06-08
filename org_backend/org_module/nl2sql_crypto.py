"""NL2SQL 敏感字段加解密（独立密钥，与 Django SECRET_KEY 解耦）。"""
from django.conf import settings
from django.core import signing

SALT = 'nl2sql-secret-v1'


def _signer() -> signing.Signer:
    key = getattr(settings, 'NL2SQL_ENCRYPTION_KEY', '') or settings.SECRET_KEY
    return signing.Signer(key=key, salt=SALT)


def encrypt_secret(plain: str) -> str:
    if not plain:
        return ''
    return _signer().sign(plain)


def decrypt_secret(token: str) -> str:
    if not token:
        return ''
    try:
        return _signer().unsign(token)
    except signing.BadSignature:
        # 兼容旧版 dumps/loads 格式
        try:
            return signing.loads(token, salt=SALT)
        except signing.BadSignature:
            return ''
