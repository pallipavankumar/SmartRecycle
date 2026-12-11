"""Enable authenticated hosting without printing or replacing existing secrets."""
import re
import secrets
from pathlib import Path


def configure(path):
    text = path.read_text(encoding='utf-8') if path.exists() else ''
    match = re.search(r'^SERVER_ACCESS_TOKEN=(.*)$', text, re.MULTILINE)
    current = match.group(1).strip().strip('"\'') if match else ''
    if current and (len(current) < 32 or current.startswith(('sk-', 'gsk_', 'AIza', 'AQ.'))):
        raise RuntimeError('Existing SERVER_ACCESS_TOKEN is invalid. Use a separate app access code, not a provider API key.')
    values = {'SERVER_ACCESS_TOKEN': current or secrets.token_urlsafe(32), 'REMOTE_MODE': '1'}
    for key, value in values.items():
        line = f'{key}={value}'
        if re.search(rf'^{key}=.*$', text, re.MULTILINE):
            text = re.sub(rf'^{key}=.*$', lambda _: line, text, flags=re.MULTILINE)
        else:
            text = text.rstrip() + '\n' + line + '\n'
    path.write_text(text, encoding='utf-8')


if __name__ == '__main__':
    path = Path(__file__).with_name('.env')
    configure(path)
    print('Remote authentication configured in', path)
    print('Read SERVER_ACCESS_TOKEN locally to provision your phone. Do not put it in the APK or share it in chat.')
    print('Restart the backend after configuration changes. Existing AI keys were preserved.')
