import base64
import json
import struct
import tempfile
import time
import unittest
from io import BytesIO
from pathlib import Path
from unittest.mock import patch

import httpx
from fastapi.testclient import TestClient
from PIL import Image

from backend import server, settings
from backend.errors import GenerationError
from backend.script_validation import ScriptRejected, validate_script


def test_image():
    stream = BytesIO()
    Image.new('RGB', (32, 48), 'red').save(stream, format='JPEG')
    return 'data:image/jpeg;base64,' + base64.b64encode(stream.getvalue()).decode()


ANALYSIS = {
    'object_name': 'Test item', 'category': 'Composite',
    'description': 'A red paper cup with a visible black plastic lid, a tapered body and a round rim. '
                   'Estimated height 0.12 meters, width 0.08 meters. The unseen rear is inferred symmetric.',
    'materials': ['paper', 'plastic'], 'sorting_advice': 'Remove the lid and check local acceptance of lined cups.',
    'requires_local_rules': True, 'uncertainty': 'The lining cannot be confirmed from this image.',
    'category_reason': 'The cup has bonded paper and plastic layers, so it is a mixed-material item.',
    'item_kind': 'other', 'identification_confidence': 'high',
    'visual_evidence': ['Tapered fiber cup', 'Separate round lid'], 'electronic_features': [],
    'alternative_identifications': [], 'needs_another_view': False,
    'waste_classification': {
        'biodegradability': 'mixed', 'compostability': 'check_conditions',
        'recovery': 'check_local_rules', 'special_handling': [],
        'reason': 'Paper and plastic layers have different breakdown properties.',
        'disposal_advice': 'Check whether your collector accepts lined cups; do not assume they can be composted.',
    },
    'geometry_parts': [{'name': 'Cup body', 'shape': 'Tapered hollow circular wall',
        'placement': 'Centered on Z axis', 'proportions': 'Height 0.12 m, top width 0.08 m',
        'color': '#bf2020', 'material': 'Matte paper'}],
}
CODE = 'import bpy\nbpy.ops.mesh.primitive_cube_add(size=0.1)\n'


class ValidationTests(unittest.TestCase):
    def test_accepts_new_mesh_and_material(self):
        validate_script(CODE + "mat = bpy.data.materials.new(name='Red')\nmat.diffuse_color = (1, 0, 0, 1)\n")

    def test_blocks_external_execution_and_export(self):
        for script in ["import os", "open('secret')", "import bpy\nbpy.ops.wm.open_mainfile(filepath='x')",
                       "import bpy\nbpy.ops.export_scene.gltf(filepath='x')", "import bpy\nbpy.app.handlers.clear()",
                       "x = ().__class__", "exec('hello')", "while True: pass", "for x in range(1000): pass",
                       "import bpy as safe", "import pathlib", "from math import *", 'model = lambda: 1',
                       "import bpy\nbpy.data.images.load('x')"]:
            with self.subTest(script=script), self.assertRaises(ScriptRejected):
                validate_script(script)

    def test_rejects_invalid_or_empty_code(self):
        for script in ['', None, 'this is not Python!', ' ' * 60001]:
            with self.subTest(script=script), self.assertRaises(ScriptRejected):
                validate_script(script)

    def test_custom_mesh_loops_accept_only_proven_small_constants(self):
        validate_script('SEGMENTS = 32\nfor i in range(SEGMENTS + 1):\n    values = list(reversed((0, 1, 2)))\n')
        validate_script('N = 16\nRINGS = N * 2\nfor i in range(RINGS):\n    x = i\n')
        for script in [
            'N = 513\nfor i in range(N): pass',
            'N = 32\nN = 1000\nfor i in range(N): pass',
            'N = 32\nN += 1\nfor i in range(N): pass',
            'N = 32\ndef mesh(N):\n    for i in range(N): pass\nmesh(1000)',
            'def mesh(N):\n    for i in range(N): pass\nmesh(32)',
            'N = 32\nfor N in range(32): pass\nfor i in range(N): pass',
            'N = 32\nfor i in range(N ** 10): pass',
            'for i in range(1 // 0): pass',
            'for i in range(True): pass',
        ]:
            with self.subTest(script=script), self.assertRaises(ScriptRejected):
                validate_script(script)


class IdentificationTests(unittest.TestCase):
    def analyze(self, **changes):
        return server.check_identification(server.Analysis.model_validate({**ANALYSIS, **changes}))

    def test_cmf_charging_case_uses_visible_electronics_not_outer_plastic(self):
        result = self.analyze(object_name='CMF Buds charging case', category='Plastic',
            item_kind='electronic_device', materials=['plastic', 'metal contacts'],
            electronic_features=['charging_contacts', 'power_or_data_port'])
        self.assertEqual(result.category, 'E-Waste')
        self.assertIn('charging contacts', result.category_reason)
        self.assertIn('intact', result.sorting_advice)
        self.assertTrue(result.requires_local_rules)

    def test_device_name_without_visual_evidence_does_not_force_e_waste(self):
        result = self.analyze(object_name='CMF Buds', category='Plastic', item_kind='electronic_device',
                              electronic_features=[' '])
        self.assertEqual(result.category, 'Unknown')
        self.assertEqual(result.identification_confidence, 'low')
        self.assertTrue(result.needs_another_view)
        hinge_only = self.analyze(object_name='CMF Buds', item_kind='electronic_device',
                                  electronic_features=['hinge', 'logo'])
        self.assertEqual(hinge_only.category, 'Unknown')

    def test_brand_packaging_and_removable_cover_are_not_powered_devices(self):
        for kind, name, category in [('packaging', 'CMF Buds retail carton', 'Paper'),
                                     ('protective_accessory', 'Earbuds silicone cover', 'Plastic')]:
            with self.subTest(kind=kind):
                result = self.analyze(object_name=name, item_kind=kind, category=category)
                self.assertEqual(result.category, category)
                incorrect = self.analyze(object_name=name, item_kind=kind, category='E-Waste')
                self.assertEqual(incorrect.category, 'Unknown')

    def test_unclear_or_unsupported_identity_is_not_presented_as_known_material(self):
        for changes in [{'identification_confidence': 'low'}, {'item_kind': 'unclear'},
                        {'visual_evidence': []}]:
            with self.subTest(changes=changes):
                result = self.analyze(**changes)
                self.assertEqual(result.category, 'Unknown')
                self.assertTrue(result.needs_another_view)

    def test_user_confirmation_is_distinguished_from_visual_evidence(self):
        case = server.Analysis.model_validate({**ANALYSIS, 'object_name': 'Earbuds charging case',
            'item_kind': 'electronic_device', 'category': 'Plastic', 'identification_confidence': 'medium'})
        result = server.check_identification(case, confirmed_electronics=True)
        self.assertEqual(result.category, 'E-Waste')
        self.assertEqual(result.electronic_features, [])
        self.assertIn('You confirmed', result.category_reason)
        # Confirmation does not override a blurred/unknown identity or turn a box into a device.
        unclear = server.Analysis.model_validate({**ANALYSIS, 'item_kind': 'unclear'})
        self.assertEqual(server.check_identification(unclear, True).category, 'Unknown')
        packaging = server.Analysis.model_validate({**ANALYSIS, 'item_kind': 'packaging', 'category': 'Paper'})
        self.assertEqual(server.check_identification(packaging, True).category, 'Paper')


class PipelineTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.patches = [patch.object(settings, 'DATA_DIR', Path(self.temp.name)),
                        patch.object(settings, 'SERVER_ACCESS_TOKEN', ''),
                        patch('backend.settings.ai_configured', return_value=True),
                        patch('backend.server.sandbox_ready', return_value=True)]
        for item in self.patches: item.start()
        self.client = TestClient(server.app)

    def tearDown(self):
        for item in reversed(self.patches): item.stop()
        self.temp.cleanup()

    def poll(self, job_id):
        for attempt in range(100):
            job = self.client.get('/api/jobs/' + job_id).json()
            if job['status'] in ('failed', 'completed'): return job
            time.sleep(0.02)
        self.fail('Test job did not finish')

    def test_capture_creates_fresh_jobs_and_serves_only_completed_glb(self):
        token = 'private-instance-test-code-' + 'x' * 32
        secured = patch.object(settings, 'SERVER_ACCESS_TOKEN', token)
        self.patches.append(secured)
        secured.start()
        self.client.headers['Authorization'] = 'Bearer ' + token
        def fake_blender(path, code, **kwargs):
            validate_script(code)
            (path / 'output').mkdir()
            (path / 'output' / 'model.glb').write_bytes(struct.pack('<4sII', b'glTF', 2, 12))
            return {'triangles': 12, 'objects': 1, 'dimensions': {'height': 0.1}}
        with patch('backend.server.generate', side_effect=lambda *a, **kw:
                   (json.dumps(ANALYSIS) if a[0][0]['content'][0]['text'].startswith('Analyze ONLY') else json.dumps({'code': CODE}), 'test-model')), \
             patch('backend.server.run_blender', side_effect=fake_blender) as blender:
            first = self.client.post('/api/generate-3d', json={'image': test_image()})
            self.assertEqual(first.status_code, 202)
            first = self.poll(first.json()['jobId'])
            second = self.client.post('/api/generate-3d', json={'image': test_image()}).json()
            second = self.poll(second['jobId'])
        self.assertNotEqual(first['jobId'], second['jobId'])
        self.assertEqual(blender.call_count, 2)
        self.assertEqual(first['result']['category'], 'Composite')
        self.assertEqual(first['result']['categoryReason'], ANALYSIS['category_reason'])
        self.assertEqual(first['analysis']['category'], ANALYSIS['category'])
        self.assertEqual(first['analysis']['wasteClassification'], ANALYSIS['waste_classification'])
        self.assertEqual(first['result']['wasteClassification'], ANALYSIS['waste_classification'])
        self.assertIn('signature=', first['result']['modelUrl'])
        self.assertTrue(first['result']['requiresLocalRules'])
        stored = self.client.get('/api/models').json()['models']
        self.assertEqual(len(stored), 2)
        self.assertEqual(len(self.client.get('/api/models?limit=1').json()['models']), 1)
        self.assertEqual(self.client.get('/api/models?limit=0').status_code, 422)
        self.assertEqual(stored[0]['wasteClassification'], ANALYSIS['waste_classification'])
        asset = self.client.get(first['result']['modelUrl'])
        self.assertEqual(asset.status_code, 200)
        self.assertEqual(asset.headers['content-type'], 'model/gltf-binary')
        self.assertEqual(self.client.get('/generated_models/' + first['jobId'] + '/capture.jpg').status_code, 404)

    def test_same_reference_photos_reach_analysis_and_code_generation(self):
        captured_calls = []
        stage_models = []
        def fake_ai(contents, **kwargs):
            captured_calls.append(contents)
            stage_models.append(kwargs['stage'])
            self.assertFalse(kwargs['schema']['additionalProperties'])
            is_analysis = contents[0]['content'][0]['text'].startswith('Analyze ONLY')
            return json.dumps(ANALYSIS if is_analysis else {'code': CODE}), 'test-model'
        with patch('backend.server.generate', side_effect=fake_ai), \
             patch('backend.server.run_blender', return_value={'triangles': 12, 'objects': 1}):
            response = self.client.post('/api/generate-3d', json={
                'image': test_image(), 'referenceImages': [test_image(), test_image()],
            })
            self.assertEqual(response.status_code, 202)
            completed = self.poll(response.json()['jobId'])
        self.assertEqual(completed['status'], 'completed')
        self.assertEqual(completed['result']['referenceViewCount'], 3)
        self.assertEqual(len(captured_calls), 2)
        self.assertEqual(stage_models, ['vision', 'code'])
        self.assertEqual(captured_calls[0][0]['content'][1:], captured_calls[1][0]['content'][1:])
        self.assertEqual(len(captured_calls[1][0]['content']), 4)
        self.assertEqual(self.client.post('/api/generate-3d', json={
            'image': test_image(), 'referenceImages': [test_image()] * 4,
        }).status_code, 422)

    def test_unsafe_code_fails_and_explicit_retry_creates_new_job(self):
        with patch('backend.server.generate', side_effect=[(json.dumps(ANALYSIS), 'test'),
                   (json.dumps({'code': 'import os'}), 'test'), (json.dumps({'code': 'import os'}), 'test'),
                   (json.dumps({'code': 'import os'}), 'test')]), \
             patch('backend.server.run_blender') as blender:
            created = self.client.post('/api/generate-3d', json={'image': test_image()}).json()
            failed = self.poll(created['jobId'])
            self.assertEqual(failed['status'], 'failed')
            self.assertEqual(failed['analysis']['category'], 'Composite')
            self.assertTrue(failed['retryable'])
            blender.assert_not_called()
        with patch('backend.server.generate', side_effect=GenerationError('All AI providers busy')):
            retried = self.client.post('/api/jobs/' + created['jobId'] + '/retry', json={})
            self.assertEqual(retried.status_code, 202)
            self.assertNotEqual(retried.json()['jobId'], created['jobId'])
            self.poll(retried.json()['jobId'])

    def test_invalid_image_missing_key_and_unavailable_worker(self):
        self.assertEqual(self.client.post('/api/generate-3d', json={'image': 'bad'}).status_code, 422)
        with patch('backend.settings.ai_configured', return_value=False):
            self.assertEqual(self.client.post('/api/generate-3d', json={'image': test_image()}).status_code, 503)
        with patch('backend.server.sandbox_ready', return_value=False):
            self.assertEqual(self.client.post('/api/generate-3d', json={'image': test_image()}).status_code, 503)
        self.assertEqual(self.client.get('/api/jobs/../../secrets').status_code, 404)
        self.assertEqual(self.client.post('/api/generate-3d', content=b'x' * (9 * 1024 * 1024 + 1)).status_code, 413)

    def test_queue_backpressure_and_recovery(self):
        with patch('backend.server.slots') as slots:
            slots.acquire.return_value = False
            self.assertEqual(self.client.post('/api/generate-3d', json={'image': test_image()}).status_code, 429)

    def test_uncertain_identity_retains_clues_without_generating_a_guessed_model(self):
        unclear = {**ANALYSIS, 'object_name': 'Possible earbuds case', 'identification_confidence': 'low',
                   'alternative_identifications': ['Small storage box'], 'needs_another_view': True}
        with patch('backend.server.generate', return_value=(json.dumps(unclear), 'test')) as ai, \
             patch('backend.server.run_blender') as blender:
            response = self.client.post('/api/generate-3d', json={'image': test_image()})
            job = self.poll(response.json()['jobId'])
            self.assertEqual(job['status'], 'failed')
            self.assertEqual(job['analysis']['category'], 'Unknown')
            self.assertEqual(job['analysis']['alternativeIdentifications'], ['Small storage box'])
            self.assertIn('no guessed 3D model', job['error'])
            self.assertEqual(ai.call_count, 1)
            blender.assert_not_called()

    def test_missing_geometry_parts_triggers_bounded_code_repair(self):
        prompts = []
        def ai(contents, **kwargs):
            prompts.append(contents)
            return json.dumps(ANALYSIS if kwargs['stage'] == 'vision' else {'code': CODE}), 'test'
        with patch('backend.server.generate', side_effect=ai), \
             patch('backend.server.run_blender', side_effect=[GenerationError('Missing planned part: Cup body'),
                  {'triangles': 12, 'objects': 1}]) as blender:
            job = self.poll(self.client.post('/api/generate-3d', json={'image': test_image()}).json()['jobId'])
            self.assertEqual(job['status'], 'completed')
            self.assertEqual(blender.call_count, 2)
            self.assertEqual(blender.call_args.kwargs['expected_parts'], ['Cup body'])
            self.assertIn('Missing planned part', prompts[-1][-1]['content'])
            self.assertEqual(json.loads(prompts[-1][-2]['content'])['code'], CODE)

    def test_repairs_keep_all_errors_and_prefer_another_provider_after_repeated_failure(self):
        calls = []
        def ai(contents, **kwargs):
            calls.append((contents, kwargs))
            return json.dumps(ANALYSIS if kwargs['stage'] == 'vision' else {'code': CODE}), 'groq:test'
        with patch('backend.server.generate', side_effect=ai), \
             patch.object(settings, 'PROVIDER_ORDER', ('reka', 'groq', 'gemini')), \
             patch('backend.server.run_blender', side_effect=[
                 GenerationError('Blender Python AttributeError at model.py line 4: invalid API'),
                 GenerationError('Missing planned part: Cup body'), {'triangles': 12, 'objects': 1}]):
            job = self.poll(self.client.post('/api/generate-3d', json={'image': test_image()}).json()['jobId'])
        self.assertEqual(job['status'], 'completed')
        repair, options = calls[-1]
        self.assertIn('AttributeError', repair[-1]['content'])
        self.assertIn('Missing planned part', repair[-1]['content'])
        self.assertEqual(json.loads(repair[-2]['content'])['code'], CODE)
        self.assertEqual(options['provider_order'], ['reka', 'gemini', 'groq'])


if __name__ == '__main__':
    unittest.main()
