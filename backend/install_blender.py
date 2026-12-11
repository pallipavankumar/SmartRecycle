"""Install official portable Blender locally; no administrator or container runtime needed."""
import hashlib
import re
import ssl
import urllib.request
import zipfile
from pathlib import Path

VERSION = '4.5.14'
NAME = f'blender-{VERSION}-windows-x64.zip'
ROOT = Path(__file__).resolve().parent / 'runtime'
URL = f'https://mirror.blender.org/release/Blender4.5/{NAME}'
context = ssl.create_default_context()


def download(url, offset=0):
    headers = {'User-Agent': 'SmartRecycle-Setup/1.0'}
    if offset:
        headers['Range'] = f'bytes={offset}-'
    return urllib.request.urlopen(urllib.request.Request(url, headers=headers),
                                  context=context, timeout=60)


def install():
    ROOT.mkdir(exist_ok=True)
    executable = ROOT / NAME.removesuffix('.zip') / 'blender.exe'
    if executable.is_file():
        print('Local Blender already installed:', executable, flush=True)
        return
    with download(f'https://mirror.blender.org/release/Blender4.5/blender-{VERSION}.sha256') as response:
        checksums = response.read().decode()
    match = re.search(r'([a-fA-F0-9]{64})\s+\*?' + re.escape(NAME), checksums)
    if not match:
        raise RuntimeError('Official Blender checksum not found; refusing installation.')
    archive = ROOT / NAME
    if not archive.is_file():
        temporary = archive.with_suffix('.download')
        print('Downloading official portable Blender (about 380 MB)...', flush=True)
        for attempt in range(5):
            offset = temporary.stat().st_size if temporary.exists() else 0
            reported = offset
            try:
                with download(URL, offset) as response:
                    resumed = offset and response.status == 206
                    if not resumed:
                        offset = reported = 0
                    with temporary.open('ab' if resumed else 'wb') as file:
                        count = offset
                        while chunk := response.read(1024 * 1024):
                            file.write(chunk)
                            count += len(chunk)
                            if count - reported >= 50 * 1024 * 1024:
                                print(f'Downloaded {count // (1024 * 1024)} MiB', flush=True)
                                reported = count
                break
            except (OSError, TimeoutError):
                if attempt == 4:
                    raise
                print('Connection interrupted; resuming download...', flush=True)
        with temporary.open('rb') as file:
            digest = hashlib.file_digest(file, 'sha256')
        if digest.hexdigest().lower() != match.group(1).lower():
            raise RuntimeError('Blender download checksum mismatch; refusing installation.')
        temporary.replace(archive)
    else:
        if hashlib.file_digest(archive.open('rb'), 'sha256').hexdigest().lower() != match.group(1).lower():
            raise RuntimeError('Existing Blender archive checksum mismatch.')
    print('Checksum verified. Extracting Blender...', flush=True)
    with zipfile.ZipFile(archive) as zipped:
        for member in zipped.infolist():
            destination = (ROOT / member.filename).resolve()
            if not destination.is_relative_to(ROOT.resolve()) or (member.external_attr >> 16) & 0o170000 == 0o120000:
                raise RuntimeError('Unsafe path in Blender archive.')
        zipped.extractall(ROOT)
    if not executable.is_file():
        raise RuntimeError('Portable Blender executable missing after extraction.')
    print('Local Blender ready:', executable, flush=True)


if __name__ == '__main__':
    install()
