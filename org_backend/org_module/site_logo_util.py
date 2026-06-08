"""系统 Logo 上传与存储。"""
import uuid
from pathlib import Path

from django.conf import settings

from .avatar_util import ALLOWED_EXTENSIONS, get_avatar_max_bytes

LOGO_DIR = 'site'


def _media_url(*parts: str) -> str:
    base = settings.MEDIA_URL.strip('/')
    return '/' + '/'.join([base, *parts])


def delete_site_logo_file(logo_url: str) -> None:
    if not logo_url:
        return
    marker = f'/{settings.MEDIA_URL.strip("/")}/{LOGO_DIR}/'
    if marker not in logo_url:
        return
    rel = logo_url.split(marker, 1)[-1]
    path = Path(settings.MEDIA_ROOT) / LOGO_DIR / rel
    if path.is_file():
        try:
            path.unlink()
        except OSError:
            pass


def save_site_logo(uploaded_file) -> str:
    name = (getattr(uploaded_file, 'name', '') or '').lower()
    ext = Path(name).suffix
    if ext not in ALLOWED_EXTENSIONS:
        raise ValueError('仅支持 jpg、png、gif、webp 格式')

    max_bytes = get_avatar_max_bytes()
    size = getattr(uploaded_file, 'size', None)
    if size is not None and size > max_bytes:
        raise ValueError(f'图片不能超过 {max_bytes // (1024 * 1024)}MB')

    dest_dir = Path(settings.MEDIA_ROOT) / LOGO_DIR
    dest_dir.mkdir(parents=True, exist_ok=True)

    # 清理旧 logo 文件（固定名与历史随机名）
    for old in dest_dir.glob('logo*'):
        try:
            old.unlink()
        except OSError:
            pass

    filename = f'logo-{uuid.uuid4().hex[:12]}{ext}'
    dest_path = dest_dir / filename
    written = 0
    with open(dest_path, 'wb') as out:
        for chunk in uploaded_file.chunks():
            written += len(chunk)
            if written > max_bytes:
                dest_path.unlink(missing_ok=True)
                raise ValueError(f'图片不能超过 {max_bytes // (1024 * 1024)}MB')
            out.write(chunk)

    return _media_url(LOGO_DIR, filename)
