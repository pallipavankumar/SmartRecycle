import unittest
from unittest.mock import patch

from fastapi import HTTPException

from backend import server
from backend.ai_client import GenerationError


class ChatTests(unittest.TestCase):
    def test_short_answer_preserves_formatting_and_context(self):
        answer = '**Earbuds are e-waste.**\n- Keep batteries intact.\n- Use a local electronics collection point.'
        request = server.ChatRequest(message='Where do these go?', context='CMF Buds',
                                     history=[{'role': 'model', 'text': 'What is the item?'}])
        with patch.object(server, 'generate', return_value=(answer, 'test:model')) as generate:
            result = server.chat(request)
        self.assertEqual(result, {'text': answer, 'model': 'test:model'})
        self.assertEqual(generate.call_count, 1)
        self.assertEqual(generate.call_args.args[0][-1]['content'], request.message)
        self.assertIn('CMF Buds', generate.call_args.kwargs['system'])

    def test_long_answer_is_rewritten_without_cutting_safety_advice(self):
        draft = 'Background information. ' * 60 + 'Do not dismantle the battery.'
        concise = '**Use an e-waste collection point.**\n- Keep the battery intact; do not dismantle it.'
        with patch.object(server, 'generate', side_effect=[(draft, 'test:first'), (concise, 'test:second')]) as generate:
            result = server.chat(server.ChatRequest(message='How do I recycle earbuds?'))
        self.assertEqual(result['text'], concise)
        self.assertEqual(generate.call_count, 2)
        rewrite = generate.call_args.args[0]
        self.assertEqual(rewrite[0]['content'], 'How do I recycle earbuds?')
        self.assertEqual(rewrite[1]['content'], draft)

    def test_rewrite_limit_prevents_unbounded_requests(self):
        draft = 'word ' * 100
        with patch.object(server, 'generate', return_value=(draft, 'test:model')) as generate:
            with self.assertRaises(HTTPException) as raised:
                server.chat(server.ChatRequest(message='Explain recycling'))
        self.assertEqual(raised.exception.status_code, 503)
        self.assertEqual(generate.call_count, 2)

    def test_provider_failure_remains_a_retryable_error(self):
        with patch.object(server, 'generate', side_effect=GenerationError('Please retry later.')):
            with self.assertRaises(HTTPException) as raised:
                server.chat(server.ChatRequest(message='What is recycling?'))
        self.assertEqual(raised.exception.status_code, 503)
        self.assertEqual(raised.exception.detail, 'Please retry later.')


if __name__ == '__main__':
    unittest.main()
