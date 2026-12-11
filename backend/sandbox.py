"""Validated local Blender execution, isolated by Windows AppContainer (no Docker)."""
import json
import os
import shutil
import struct
from pathlib import Path

from backend import settings
from backend.errors import GenerationError
from backend.script_validation import validate_script
from backend.windows_worker import run_windows_worker


def find_blender():
    if settings.BLENDER_PATH:
        candidate = Path(settings.BLENDER_PATH)
        return candidate.resolve() if candidate.is_file() else None
    root = Path(__file__).resolve().parent
    candidates = sorted((root / 'runtime').glob('blender-*/blender.exe'), reverse=True)
    if candidates:
        return candidates[0].resolve()
    executable = shutil.which('blender')
    if executable:
        return Path(executable).resolve()
    for base in (Path('C:/Program Files/Blender Foundation'), Path('D:/Blender')):
        candidates = sorted(base.glob('**/blender.exe'), reverse=True) if base.exists() else []
        if candidates:
            return candidates[0].resolve()
    return None


def sandbox_ready():
    return os.name == 'nt' and find_blender() is not None


def run_blender(job_dir, source, expected_parts=None):
    validate_script(source)
    executable = find_blender()
    if not executable:
        raise GenerationError('Local Blender is not installed. On the PC run python -m backend.install_blender.')
    inputs, output = job_dir / 'input', job_dir / 'output'
    inputs.mkdir(exist_ok=True)
    output.mkdir(exist_ok=True)
    (inputs / 'model.py').write_text(source, encoding='utf-8')
    (inputs / 'quality.json').write_text(json.dumps({'expectedParts': expected_parts or []}), encoding='utf-8')
    for name in ('model.glb', 'metrics.json', 'quality_error.json'):
        (output / name).unlink(missing_ok=True)
    shutil.copyfile(Path(__file__).with_name('blender_runner.py'), inputs / 'runner.py')
    command = [str(executable), '--background', '--factory-startup', '--disable-autoexec',
               '--threads', '2', '--python-exit-code', '1', '--python', str((inputs / 'runner.py').resolve()),
               '--', str(inputs.resolve()), str(output.resolve())]
    result = run_windows_worker(command, executable.parent, inputs.resolve(), output.resolve(),
                                job_dir / 'blender.log', settings.BLENDER_TIMEOUT)
    if result:
        issue = output / 'quality_error.json'
        if issue.is_file():
            detail = json.loads(issue.read_text(encoding='utf-8')).get('error', '')
            if isinstance(detail, str) and detail:
                raise GenerationError(detail[:500])
        raise GenerationError('Local Blender could not build this model. Retry this image to generate a new script.')
    model = output / 'model.glb'
    if not model.is_file() or model.stat().st_size > 15 * 1024 * 1024:
        raise GenerationError('Blender export is missing or exceeds 15 MB.')
    raw = model.read_bytes()
    if len(raw) < 20 or struct.unpack('<4sII', raw[:12]) != (b'glTF', 2, len(raw)):
        raise GenerationError('Blender produced an invalid GLB header.')
    json_size, json_type = struct.unpack('<II', raw[12:20])
    if json_type != 0x4E4F534A or json_size > len(raw) - 20:
        raise GenerationError('Invalid GLB JSON chunk.')
    document = json.loads(raw[20:20 + json_size])
    if any('uri' in item for group in ('buffers', 'images') for item in document.get(group, [])):
        raise GenerationError('External GLB resources are forbidden.')
    if not document.get('meshes'):
        raise GenerationError('GLB contains no meshes.')
    return json.loads((output / 'metrics.json').read_text(encoding='utf-8'))
