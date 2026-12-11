import json
from io import BytesIO
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from fastapi.testclient import TestClient
from PIL import Image

from backend import server, settings
from backend.access import asset_url, validate_server_config
from backend.configure_remote import configure

TOKEN = 'test-only-app-access-code-' + 'x' * 32


class HostedAccessTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.patches = [patch.object(settings, 'SERVER_ACCESS_TOKEN', TOKEN),
                        patch.object(settings, 'DATA_DIR', self.root)]
        for item in self.patches: item.start()
        self.client = TestClient(server.app)
        self.headers = {'Authorization': 'Bearer ' + TOKEN}

    def tearDown(self):
        for item in reversed(self.patches): item.stop()
        self.temp.cleanup()

    def create_saved_model(self):
        job_id = 'a' * 32
        directory = self.root / job_id
        (directory / 'output').mkdir(parents=True)
        (directory / 'output' / 'model.glb').write_bytes(b'glTF-test-model')
        path = f'/generated_models/{job_id}/model.glb'
        (directory / 'job.json').write_text(json.dumps({'jobId': job_id, 'status': 'completed',
            'result': {'modelUrl': path, 'createdAt': '2026-01-01'}}), encoding='utf-8')
        return job_id, path

    def test_api_rejects_missing_wrong_and_provider_credentials_before_work(self):
        self.assertEqual(self.client.get('/api/health').json()['authenticationRequired'], True)
        self.assertEqual(self.client.get('/api/health').json()['apiVersion'], 6)
        for headers in ({}, {'Authorization': 'Bearer wrong'}, {'Authorization': 'Bearer gsk_fake'}):
            for method, path in [('GET', '/api/models'), ('GET', '/api/jobs/' + 'a' * 32),
                                 ('POST', '/api/generate-3d'), ('POST', '/api/chat'), ('POST', '/api/tips'),
                                 ('POST', '/api/jobs/' + 'a' * 32 + '/retry'), ('GET', '/api/connection')]:
                self.assertEqual(self.client.request(method, path, headers=headers).status_code, 401)
        self.assertEqual(self.client.get('/api/connection', headers=self.headers).status_code, 200)

    def test_signed_glb_and_notebook_refresh_without_exposing_access_code(self):
        job_id, path = self.create_saved_model()
        self.assertEqual(self.client.get(path).status_code, 401)
        response = self.client.get('/api/jobs/' + job_id, headers=self.headers)
        signed = response.json()['result']['modelUrl']
        self.assertNotIn(TOKEN, signed)
        self.assertIn('signature=', signed)
        self.assertEqual(self.client.get(signed).status_code, 200)
        self.assertEqual(self.client.get(path, headers=self.headers).status_code, 200)
        self.assertEqual(self.client.get(signed.replace('expires=', 'expires=0')).status_code, 401)
        self.assertEqual(self.client.get(signed.replace('a' * 32, 'b' * 32)).status_code, 401)
        self.assertEqual(self.client.get(signed + '0').status_code, 401)
        with patch('backend.access.time.time', return_value=1000):
            expired = asset_url(path)
        self.assertEqual(self.client.get(expired).status_code, 401)
        models = self.client.get('/api/models', headers=self.headers).json()['models']
        self.assertEqual(self.client.get(models[0]['modelUrl']).status_code, 200)
        self.assertEqual(json.loads((self.root / job_id / 'job.json').read_text())['result']['modelUrl'], path)
        with patch.object(settings, 'SERVER_ACCESS_TOKEN', 'rotated-app-token-' + 'y' * 32):
            self.assertEqual(self.client.get(signed).status_code, 401)

    def test_android_cors_preflight_and_unauthorized_response(self):
        origin = 'https://localhost'
        preflight = self.client.options('/api/generate-3d', headers={'Origin': origin,
            'Access-Control-Request-Method': 'POST', 'Access-Control-Request-Headers': 'authorization,content-type'})
        self.assertEqual(preflight.status_code, 200)
        self.assertEqual(preflight.headers['access-control-allow-origin'], origin)
        rejected = self.client.get('/api/models', headers={'Origin': origin})
        self.assertEqual(rejected.status_code, 401)
        self.assertEqual(rejected.headers['access-control-allow-origin'], origin)

    def test_photo_previews_are_private_reduced_and_metadata_free(self):
        job_id, path = self.create_saved_model()
        original = self.root / job_id / 'capture.jpg'
        image = Image.new('RGB', (900, 1200), 'green')
        exif = image.getexif()
        exif[315] = 'private capture metadata'
        image.save(original, exif=exif)
        result = self.client.get('/api/jobs/' + job_id, headers=self.headers).json()['result']
        thumbnail_url = result['thumbnailUrl']
        self.assertNotIn(TOKEN, thumbnail_url)
        thumbnail_path = f'/generated_models/{job_id}/thumbnail.jpg'
        self.assertEqual(self.client.get(thumbnail_path).status_code, 401)
        self.assertEqual(self.client.get(result['modelUrl'].replace('model.glb', 'thumbnail.jpg')).status_code, 401)
        response = self.client.get(thumbnail_url)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.headers['content-type'], 'image/jpeg')
        self.assertIn('private', response.headers['cache-control'])
        with Image.open(BytesIO(response.content)) as preview:
            self.assertLessEqual(max(preview.size), 480)
            self.assertEqual(len(preview.getexif()), 0)
        self.assertEqual(self.client.get(f'/generated_models/{job_id}/capture.jpg', headers=self.headers).status_code, 404)
        job = json.loads((self.root / job_id / 'job.json').read_text())
        job['status'] = 'building'
        (self.root / job_id / 'job.json').write_text(json.dumps(job))
        self.assertEqual(self.client.get(thumbnail_url).status_code, 404)

    def test_remote_startup_fails_closed_and_local_development_remains_available(self):
        with patch.object(settings, 'REMOTE_MODE', True), patch.object(settings, 'SERVER_ACCESS_TOKEN', ''):
            with self.assertRaises(RuntimeError): validate_server_config()
        with patch.object(settings, 'SERVER_ACCESS_TOKEN', 'sk-fake-provider-key-' + 'x' * 32):
            with self.assertRaises(RuntimeError): validate_server_config()
        with patch.object(settings, 'REMOTE_MODE', False), patch.object(settings, 'SERVER_ACCESS_TOKEN', ''):
            validate_server_config()
            self.assertEqual(self.client.get('/api/connection').status_code, 200)

    def test_configuration_is_idempotent_and_preserves_private_provider_settings(self):
        path = self.root / '.env'
        path.write_text('GEMINI_API_KEY=not-a-real-key\nREMOTE_MODE=0\nSERVER_ACCESS_TOKEN=\n', encoding='utf-8')
        configure(path)
        first = path.read_text()
        configure(path)
        self.assertEqual(path.read_text(), first)
        self.assertIn('GEMINI_API_KEY=not-a-real-key', first)
        self.assertIn('REMOTE_MODE=1', first)
        self.assertEqual(first.count('SERVER_ACCESS_TOKEN='), 1)


if __name__ == '__main__':
    unittest.main()
