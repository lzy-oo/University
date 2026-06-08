"""用户头像上传与存储。"""
import uuid
from pathlib import Path

from django.conf import settings

from .models import SysConfig

ALLOWED_EXTENSIONS = {'.jpg', '.jpeg', '.png', '.gif', '.webp'}
DEFAULT_MAX_BYTES = 2 * 1024 * 1024


def get_avatar_max_bytes() -> int:
    row = SysConfig.objects.filter(config_key='upload_max_size', status=1).first()
    if not row:
        return DEFAULT_MAX_BYTES
    try:
        mb = int((row.config_value or '').strip())
        return max(1, mb) * 1024 * 1024
    except (TypeError, ValueError):
        return DEFAULT_MAX_BYTES


def _media_url(*parts: str) -> str:
    base = settings.MEDIA_URL.strip('/')
    return '/' + '/'.join([base, *parts])


def delete_avatar_file(avatar_url: str) -> None:
    if not avatar_url:
        return
    marker = f'/{settings.MEDIA_URL.strip("/")}/avatars/'
    if marker not in avatar_url:
        return
    rel = avatar_url.split(marker, 1)[-1]
    path = Path(settings.MEDIA_ROOT) / 'avatars' / rel
    if path.is_file():
        try:
            path.unlink()
        except OSError:
            pass


def save_user_avatar(user_id: int, uploaded_file) -> str:
    name = (getattr(uploaded_file, 'name', '') or '').lower()
    ext = Path(name).suffix
    if ext not in ALLOWED_EXTENSIONS:
        raise ValueError('仅支持 jpg、png、gif、webp 格式')

    max_bytes = get_avatar_max_bytes()
    size = getattr(uploaded_file, 'size', None)
    if size is not None and size > max_bytes:
        raise ValueError(f'图片不能超过 {max_bytes // (1024 * 1024)}MB')

    dest_dir = Path(settings.MEDIA_ROOT) / 'avatars' / str(user_id)
    dest_dir.mkdir(parents=True, exist_ok=True)

    filename = f'{uuid.uuid4().hex}{ext}'
    dest_path = dest_dir / filename
    written = 0
    with open(dest_path, 'wb') as out:
        for chunk in uploaded_file.chunks():
            written += len(chunk)
            if written > max_bytes:
                dest_path.unlink(missing_ok=True)
                raise ValueError(f'图片不能超过 {max_bytes // (1024 * 1024)}MB')
            out.write(chunk)

    return _media_url('avatars', str(user_id), filename)
