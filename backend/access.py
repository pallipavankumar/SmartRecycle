"""Private-instance access and short-lived GLB links for the Three.js loader."""
import hashlib
import hmac
import time

from backend import settings


def validate_server_config():
    token = settings.SERVER_ACCESS_TOKEN
    if settings.REMOTE_MODE and not token:
        raise RuntimeError('REMOTE_MODE requires SERVER_ACCESS_TOKEN. Run python -m backend.configure_remote on the server.')
    if token and (len(token) < 32 or token.startswith(('sk-', 'gsk_', 'AIza', 'AQ.'))):
        raise RuntimeError('SERVER_ACCESS_TOKEN must be a separate random app access code of at least 32 characters, not an AI provider key.')


def authorized(header):
    token = settings.SERVER_ACCESS_TOKEN
    return not token or hmac.compare_digest(header.encode(), ('Bearer ' + token).encode())


def signature(path, expires):
    return hmac.new(settings.SERVER_ACCESS_TOKEN.encode(), f'{path}\n{expires}'.encode(), hashlib.sha256).hexdigest()


def asset_url(path):
    if not settings.SERVER_ACCESS_TOKEN:
        return path
    expires = str(int(time.time()) + 24 * 60 * 60)
    return f'{path}?expires={expires}&signature={signature(path, expires)}'


def asset_authorized(path, query):
    expires = query.get('expires', '')
    supplied = query.get('signature', '')
    if not expires.isascii() or not expires.isdigit() or len(expires) > 12:
        return False
    remaining = int(expires) - int(time.time())
    return 0 < remaining <= 24 * 60 * 60 and hmac.compare_digest(supplied.encode(), signature(path, expires).encode())


def public_result(result):
    # Sign a fresh copy when accessed, never persist an expiring URL in job.json.
    thumbnail = result['modelUrl'].rsplit('/', 1)[0] + '/thumbnail.jpg'
    return {**result, 'modelUrl': asset_url(result['modelUrl']), 'thumbnailUrl': asset_url(thumbnail)}
