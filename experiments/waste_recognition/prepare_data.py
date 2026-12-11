"""Download the author dataset, audit duplicates and freeze a group-aware split."""
from pathlib import Path
from collections import Counter, defaultdict
from datetime import datetime, timezone
import csv
import hashlib
import io
import json
import urllib.request
import zipfile

import numpy as np
from PIL import Image, ImageOps
from scipy.fft import dctn
from sklearn.model_selection import StratifiedGroupKFold

ROOT = Path(__file__).resolve().parent
DATA = ROOT / 'data'
CLASSES = ['cardboard', 'glass', 'metal', 'paper', 'plastic', 'trash']
REV = '6fa2b878c6c1b4304b91109070ce0edf9279bb31'
BASE = f'https://raw.githubusercontent.com/garythung/trashnet/{REV}'

def download(url, target):
    if target.exists():
        return
    request = urllib.request.Request(url, headers={'User-Agent': 'SmartRecycle-Academic-Experiment/1.0'})
    temporary = target.with_suffix(target.suffix + '.part')
    with urllib.request.urlopen(request, timeout=90) as response, temporary.open('wb') as output:
        while chunk := response.read(1024 * 1024):
            output.write(chunk)
    temporary.replace(target)

def binary_hash(bits):
    return int.from_bytes(np.packbits(bits.flatten()).tobytes(), 'big')

def main():
    DATA.mkdir(exist_ok=True)
    download(BASE + '/data/dataset-resized.zip', DATA / 'dataset-resized.zip')
    download(BASE + '/LICENSE', DATA / 'TRASHNET_LICENSE.txt')
    download(BASE + '/README.md', DATA / 'TRASHNET_README.md')
    image_dir = DATA / 'images'
    image_dir.mkdir(exist_ok=True)
    with zipfile.ZipFile(DATA / 'dataset-resized.zip') as archive:
        for member in archive.infolist():
            parts = Path(member.filename).parts
            if len(parts) != 3 or parts[0] != 'dataset-resized' or parts[1] not in CLASSES or not parts[2].lower().endswith(('.jpg', '.jpeg', '.png')):
                continue
            target = image_dir / parts[1] / parts[2]
            target.parent.mkdir(exist_ok=True)
            if not target.exists():
                target.write_bytes(archive.read(member))
    rows, failures = [], []
    for label, name in enumerate(CLASSES):
        for path in sorted((image_dir / name).glob('*')):
            try:
                raw = path.read_bytes()
                with Image.open(io.BytesIO(raw)) as image:
                    rgb = ImageOps.exif_transpose(image).convert('RGB')
                    pixels = hashlib.sha256(str(rgb.size).encode() + rgb.tobytes()).hexdigest()
                    gray = rgb.convert('L')
                    coefficients = dctn(np.asarray(gray.resize((32, 32), Image.Resampling.LANCZOS), dtype=float), norm='ortho')[:8, :8]
                    phash = binary_hash(coefficients > np.median(coefficients.flatten()[1:]))
                    small = np.asarray(gray.resize((9, 8), Image.Resampling.LANCZOS))
                    dhash = binary_hash(small[:, 1:] > small[:, :-1])
                rows.append({'path': path.relative_to(ROOT).as_posix(), 'class': name, 'label': label,
                             'sha256': hashlib.sha256(raw).hexdigest(), 'pixel_sha256': pixels,
                             'phash': f'{phash:016x}', 'dhash': f'{dhash:016x}'})
            except Exception as error:
                failures.append({'path': str(path), 'error': str(error)})
    assert len(rows) == 2527, f'Unexpected source count: {len(rows)}'
    exact = defaultdict(list)
    for row in rows:
        exact[row['pixel_sha256']].append(row)
    kept, exclusions = [], []
    for group in exact.values():
        if len({r['class'] for r in group}) > 1:
            exclusions.extend({**r, 'reason': 'identical decoded pixels carry conflicting labels'} for r in group)
        else:
            kept.append(group[0])
            exclusions.extend({**r, 'reason': 'duplicate decoded pixels'} for r in group[1:])
    kept.sort(key=lambda r: r['path'])
    parent = list(range(len(kept)))
    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i
    pairs = []
    ph = [int(r['phash'], 16) for r in kept]
    dh = [int(r['dhash'], 16) for r in kept]
    for i in range(len(kept)):
        for j in range(i):
            if (ph[i] ^ ph[j]).bit_count() <= 4 and (dh[i] ^ dh[j]).bit_count() <= 6:
                a, b = find(i), find(j)
                parent[a] = b
                pairs.append({'a': kept[i]['path'], 'b': kept[j]['path'],
                              'phash_distance': (ph[i] ^ ph[j]).bit_count(), 'dhash_distance': (dh[i] ^ dh[j]).bit_count()})
    for i, row in enumerate(kept):
        row['group_id'] = f'g{find(i):04d}'
    y = np.array([r['label'] for r in kept])
    groups = np.array([r['group_id'] for r in kept])
    cv = StratifiedGroupKFold(n_splits=20, shuffle=True, random_state=2026)
    for fold, (_, indices) in enumerate(cv.split(np.zeros(len(kept)), y, groups)):
        for idx in indices:
            kept[idx]['fold'] = fold
            kept[idx]['split'] = 'test' if fold < 3 else 'validation' if fold < 6 else 'train'
    for first, second in [('train', 'validation'), ('train', 'test'), ('validation', 'test')]:
        assert not ({r['group_id'] for r in kept if r['split'] == first} & {r['group_id'] for r in kept if r['split'] == second})
        assert not ({r['pixel_sha256'] for r in kept if r['split'] == first} & {r['pixel_sha256'] for r in kept if r['split'] == second})
    manifest = DATA / 'manifest.csv'
    with manifest.open('w', newline='', encoding='utf8') as output:
        writer = csv.DictWriter(output, fieldnames=list(kept[0]))
        writer.writeheader()
        writer.writerows(kept)
    counts = {s: dict(Counter(r['class'] for r in kept if r['split'] == s)) for s in ['train', 'validation', 'test']}
    sizes = Counter(groups)
    summary = {
        'source_url': BASE + '/data/dataset-resized.zip', 'revision': REV,
        'archive_sha256': hashlib.sha256((DATA / 'dataset-resized.zip').read_bytes()).hexdigest(),
        'manifest_sha256': hashlib.sha256(manifest.read_bytes()).hexdigest(),
        'prepared_at': datetime.now(timezone.utc).isoformat(),
        'source_images': len(rows), 'retained_images': len(kept), 'exclusions': len(exclusions),
        'decode_failures': failures, 'classes': CLASSES, 'split_counts': counts,
        'groups': len(sizes), 'multi_image_groups': sum(v > 1 for v in sizes.values()),
        'near_duplicate_pairs': len(pairs), 'maximum_group_size': max(sizes.values()),
        'exact_or_hash_group_overlap_across_splits': 0,
        'scope': 'Image-level benchmark with perceptual grouping; physical-object identity is not annotated.'}
    (DATA / 'summary.json').write_text(json.dumps(summary, indent=2))
    (DATA / 'exclusions.json').write_text(json.dumps(exclusions, indent=2))
    (DATA / 'near_duplicate_pairs.json').write_text(json.dumps(pairs, indent=2))
    print(json.dumps(summary, indent=2), flush=True)

if __name__ == '__main__':
    main()
