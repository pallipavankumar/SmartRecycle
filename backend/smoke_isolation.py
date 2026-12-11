"""Trusted probe of the real Windows worker; never sent to the AI or AST validator."""
import json
import socket
import uuid

from backend import settings
from backend.sandbox import find_blender
from backend.windows_worker import run_windows_worker


def main():
    executable = find_blender()
    if not executable:
        raise SystemExit('Install local Blender first.')
    root = settings.DATA_DIR / ('isolation-' + uuid.uuid4().hex)
    inputs, output = root / 'input', root / 'output'
    inputs.mkdir(parents=True)
    output.mkdir()
    sentinel = root / 'host-only.txt'
    sentinel.write_text('private-host-sentinel', encoding='utf-8')
    listener = socket.socket()
    listener.bind(('127.0.0.1', 0))
    listener.listen(1)
    port = listener.getsockname()[1]
    script = f'''import os, socket, json
from pathlib import Path
result = {{'keysAbsent': all(key not in os.environ for key in
    ('REKA_API_KEY', 'GROQ_API_KEY', 'GEMINI_API_KEY', 'OPENAI_API_KEY'))}}
try:
    Path({str(sentinel)!r}).read_text()
    result['privateFileBlocked'] = False
except PermissionError:
    result['privateFileBlocked'] = True
connection = socket.socket()
connection.settimeout(2)
try:
    connection.connect(('127.0.0.1', {port}))
    result['networkBlocked'] = False
except OSError:
    result['networkBlocked'] = True
finally:
    connection.close()
Path({str(output / 'probe.json')!r}).write_text(json.dumps(result))
'''
    probe = inputs / 'probe.py'
    probe.write_text(script, encoding='utf-8')
    try:
        code = run_windows_worker([str(executable), '--background', '--factory-startup',
            '--disable-autoexec', '--threads', '2', '--python-exit-code', '1', '--python', str(probe)],
            executable.parent, inputs, output, root / 'probe.log', 30)
        assert code == 0, f'Worker probe failed: {code}'
        result = json.loads((output / 'probe.json').read_text())
        assert all(result.values()), result
        print('AppContainer isolation passed:', result)
    finally:
        listener.close()
        sentinel.unlink(missing_ok=True)
        # Preserve logs/results for review; only the sentinel is temporary.


if __name__ == '__main__':
    main()
