import json
import unittest
from unittest.mock import patch

import httpx

from backend import ai_client, settings
from backend.errors import GenerationError
from backend.schemas import CODE_SCHEMA


PROVIDERS = {p: {'key': p + '-private', 'vision': p + '-vision', 'code': p + '-code'}
             for p in ('reka', 'groq', 'gemini')}
IMAGE = {'type': 'input_image', 'image_url': 'data:image/jpeg;base64,Zm9v', 'detail': 'high'}
INPUT = [{'role': 'user', 'content': [{'type': 'input_text', 'text': 'Create JSON code.'}, IMAGE]}]
TEXT = json.dumps({'code': 'import bpy\nbpy.ops.mesh.primitive_cube_add(size=0.1)'})


def response(provider, value=TEXT):
    if provider == 'gemini':
        return httpx.Response(200, json={'candidates': [{'finishReason': 'STOP',
            'content': {'parts': [{'thought': True, 'text': 'ignored'}, {'text': value}]}}]})
    return httpx.Response(200, json={'choices': [{'finish_reason': 'stop', 'message': {'content': value}}]})


class ProviderTests(unittest.TestCase):
    def setUp(self):
        ai_client.cooldowns.clear()
        self.patches = [patch.object(settings, 'PROVIDERS', PROVIDERS),
                        patch.object(settings, 'PROVIDER_ORDER', ('reka', 'groq', 'gemini'))]
        for item in self.patches:
            item.start()

    def tearDown(self):
        for item in reversed(self.patches):
            item.stop()
        ai_client.cooldowns.clear()

    def invoke(self, handler, **kwargs):
        client = httpx.Client(transport=httpx.MockTransport(handler))
        with patch('backend.ai_client.httpx.Client', return_value=client):
            return ai_client.generate(kwargs.pop('inputs', INPUT), schema=CODE_SCHEMA, **kwargs)

    def test_auth_then_rate_limit_falls_back_to_gemini_with_same_photos(self):
        calls = []
        notices = []
        def handler(request):
            calls.append(request)
            if request.url.host == 'api.reka.ai': return httpx.Response(403)
            if request.url.host == 'api.groq.com': return httpx.Response(429)
            return response('gemini')
        value, model = self.invoke(handler, stage='code', max_tokens=24000,
                                  on_fallback=lambda provider, reason: notices.append(provider))
        self.assertEqual((value, model), (TEXT, 'gemini:gemini-code'))
        self.assertEqual(notices, ['reka', 'groq'])
        self.assertEqual(len(calls), 3)
        self.assertEqual(calls[0].headers['authorization'], 'Bearer reka-private')
        self.assertEqual(calls[1].headers['authorization'], 'Bearer groq-private')
        self.assertEqual(calls[2].headers['x-goog-api-key'], 'gemini-private')
        for request in calls:
            self.assertNotIn('-private', str(request.url))
        for request in calls[:2]:
            data = json.loads(request.content)
            self.assertEqual(data['messages'][-1]['content'][1]['image_url']['url'], IMAGE['image_url'])
            self.assertTrue(data['response_format']['json_schema']['strict'])
        data = json.loads(calls[2].content)
        self.assertEqual(data['contents'][0]['parts'][1]['inlineData']['data'], 'Zm9v')
        self.assertEqual(data['generationConfig']['maxOutputTokens'], 16384)

    def test_invalid_or_truncated_output_is_never_returned_for_execution(self):
        for result in [response('reka', '{bad JSON'), response('reka', '{"code": 12}'),
                       httpx.Response(200, json={'choices': [{'finish_reason': 'length'}]})]:
            with self.subTest(result=result):
                ai_client.cooldowns.clear()
                value, model = self.invoke(lambda req: result if req.url.host == 'api.reka.ai' else response('groq'))
                self.assertEqual(model, 'groq:groq-vision')
                self.assertEqual(value, TEXT)

    def test_refusal_stops_without_switching_providers(self):
        calls = []
        def handler(request):
            calls.append(request)
            return httpx.Response(200, json={'choices': [{'finish_reason': 'stop',
                'message': {'refusal': 'Declined'}}]})
        with self.assertRaises(GenerationError):
            self.invoke(handler)
        self.assertEqual(len(calls), 1)

    def test_repair_preference_keeps_only_configured_providers_and_all_fallbacks(self):
        calls = []
        def handler(request):
            calls.append(request.url.host)
            return response('gemini') if request.url.host == 'generativelanguage.googleapis.com' else response('groq')
        value, model = self.invoke(handler, stage='code', provider_order=('unconfigured', 'gemini', 'groq'))
        self.assertEqual(model, 'gemini:gemini-code')
        self.assertEqual(calls, ['generativelanguage.googleapis.com'])

    def test_all_providers_failing_has_bounded_calls_and_no_secrets(self):
        calls = []
        def handler(request):
            calls.append(request)
            raise httpx.ConnectError('network unreachable', request=request)
        with self.assertRaises(GenerationError) as caught:
            self.invoke(handler)
        self.assertEqual(len(calls), 3)
        self.assertIn('All configured AI providers', str(caught.exception))
        self.assertNotIn('-private', str(caught.exception))

    def test_cooldown_skips_recent_failed_provider(self):
        ai_client.cooldowns[('reka', 'reka-vision', 'reka-private')] = ai_client.time.monotonic() + 30
        calls = []
        def handler(request):
            calls.append(request)
            return response('groq')
        self.invoke(handler)
        self.assertEqual([req.url.host for req in calls], ['api.groq.com'])

    def test_four_photos_skip_groq_without_dropping_views(self):
        inputs = [{'role': 'user', 'content': [{'type': 'input_text', 'text': 'JSON'}, *[IMAGE] * 4]}]
        calls = []
        def handler(request):
            calls.append(request)
            return httpx.Response(503) if request.url.host == 'api.reka.ai' else response('gemini')
        value, model = self.invoke(handler, inputs=inputs)
        self.assertEqual(model, 'gemini:gemini-vision')
        self.assertEqual([req.url.host for req in calls], ['api.reka.ai', 'generativelanguage.googleapis.com'])
        self.assertEqual(len(json.loads(calls[-1].content)['contents'][0]['parts']), 5)

    def test_missing_all_keys_fails_before_network(self):
        with patch.object(settings, 'PROVIDERS', {}), patch('backend.ai_client.httpx.Client') as client:
            with self.assertRaises(GenerationError):
                ai_client.generate(INPUT)
            client.assert_not_called()


if __name__ == '__main__':
    unittest.main()
