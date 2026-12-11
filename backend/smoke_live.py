"""Optional paid AI provider + real Blender integration check: python -m backend.smoke_live [image.jpg]."""
import base64
import argparse
import sys
import time
from io import BytesIO
from pathlib import Path

from fastapi.testclient import TestClient
from PIL import Image, ImageDraw

from backend.server import app
from backend import settings

parser = argparse.ArgumentParser()
parser.add_argument('image', nargs='?')
parser.add_argument('--hint', default='')
parser.add_argument('--reference', action='append', default=[])
parser.add_argument('--expect-category')
parser.add_argument('--confirmed-electronics', action='store_true')
args = parser.parse_args()
if len(args.reference) > 3:
    parser.error('At most three reference views are supported.')
if args.image:
    image = Image.open(Path(args.image)).convert('RGB')
else:
    # Synthetic test capture; geometry still comes from AI provider, never a stored 3D asset.
    image = Image.new('RGB', (512, 512), '#e6e6e6')
    draw = ImageDraw.Draw(image)
    draw.rounded_rectangle((176, 150, 336, 450), radius=24, fill='#bf2020')
    draw.polygon([(176, 170), (207, 120), (305, 120), (336, 170)], fill='#bf2020')
    draw.rectangle((207, 90, 305, 125), fill='#bf2020')
    draw.rounded_rectangle((202, 60, 310, 98), radius=8, fill='#242424')
    draw.rectangle((184, 210, 328, 320), fill='#fafafa')
stream = BytesIO()
image.thumbnail((1536, 1536))
image.save(stream, format='JPEG', quality=92)
client = TestClient(app)
if settings.SERVER_ACCESS_TOKEN:
    client.headers['Authorization'] = 'Bearer ' + settings.SERVER_ACCESS_TOKEN
health = client.get('/api/health').json()
if not health['generationReady']:
    raise SystemExit('Backend not ready: configure an AI provider key and install local Blender.')
response = client.post('/api/generate-3d', json={
    'image': 'data:image/jpeg;base64,' + base64.b64encode(stream.getvalue()).decode(),
    'objectHint': args.hint,
    'confirmedElectronics': args.confirmed_electronics,
    'referenceImages': ['data:image/jpeg;base64,' + base64.b64encode(Path(path).read_bytes()).decode()
                        for path in args.reference],
})
response.raise_for_status()
job = response.json()
deadline = time.monotonic() + 1800
previous = ''
while time.monotonic() < deadline:
    if job['status'] != previous:
        print(job['jobId'], job['status'], flush=True)
        previous = job['status']
    if job['status'] == 'failed':
        raise SystemExit(job['error'])
    if job['status'] == 'completed':
        result = job['result']
        asset = client.get(result['modelUrl'])
        asset.raise_for_status()
        assert asset.content[:4] == b'glTF'
        print('Live image -> AI provider -> AI provider -> Blender -> GLB passed.', flush=True)
        print(result['objectName'], result['category'], result['triangles'], 'triangles;', len(asset.content), 'bytes')
        print('Model URL:', result['modelUrl'])
        print('Identification:', result.get('identificationConfidence'), result.get('visualEvidence'))
        if args.expect_category and result['category'] != args.expect_category:
            raise SystemExit('Unexpected category: ' + result['category'])
        break
    time.sleep(1)
    job = client.get('/api/jobs/' + job['jobId']).json()
else:
    raise SystemExit('Timed out waiting for live generation.')
