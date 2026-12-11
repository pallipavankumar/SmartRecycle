"""Backend-only Reka/Groq/Gemini calls with per-stage provider failover."""
import json
import logging
import ssl
import threading
import time

import httpx

from backend import settings
from backend.errors import GenerationError

log = logging.getLogger(__name__)
CHAT_URLS = {'reka': 'https://api.reka.ai/v1/chat/completions',
             'groq': 'https://api.groq.com/openai/v1/chat/completions'}
lock = threading.Lock()
cooldowns = {}


class ProviderUnavailable(Exception):
    """Try the next authorized provider; contains no raw provider response."""


def text_content(text):
    return [{'role': 'user', 'content': [{'type': 'input_text', 'text': text}]}]


def validate_json(value, schema):
    """Validate the types/required fields of our small closed output schemas."""
    kind = schema['type']
    valid = {'object': isinstance(value, dict), 'string': isinstance(value, str),
             'array': isinstance(value, list), 'boolean': isinstance(value, bool)}
    if not valid.get(kind, False):
        raise ProviderUnavailable('returned JSON with invalid field types')
    if 'enum' in schema and value not in schema['enum']:
        raise ProviderUnavailable('returned an unsupported category')
    if kind == 'object':
        if set(value) != set(schema['required']):
            raise ProviderUnavailable('returned JSON with missing or unexpected fields')
        for key, child in schema['properties'].items():
            validate_json(value[key], child)
    if kind == 'array':
        for item in value:
            validate_json(item, schema['items'])


def image_count(inputs):
    return sum(part.get('type') == 'input_image' for message in inputs
               if isinstance(message['content'], list) for part in message['content'])


def chat_messages(inputs, system=None):
    messages = [{'role': 'system', 'content': system}] if system else []
    for message in inputs:
        content = message['content']
        if isinstance(content, list):
            content = [({'type': 'text', 'text': part['text']} if part['type'] == 'input_text'
                        else {'type': 'image_url', 'image_url': {'url': part['image_url']}})
                       for part in content]
        messages.append({'role': message['role'], 'content': content})
    return messages


def request_payload(provider, model, inputs, schema, system, max_tokens):
    if schema:
        system = (system or '') + '\nReturn ONLY valid JSON matching this schema: ' + json.dumps(schema)
    if provider in CHAT_URLS:
        payload = {'model': model, 'messages': chat_messages(inputs, system),
                   'max_completion_tokens' if provider == 'groq' else 'max_tokens': min(max_tokens, 16384)}
        if schema:
            payload['response_format'] = {'type': 'json_schema', 'json_schema': {
                'name': 'result', 'strict': True, 'schema': schema}}
        return CHAT_URLS[provider], payload
    contents = []
    for message in inputs:
        content = message['content']
        if isinstance(content, str):
            parts = [{'text': content}]
        else:
            parts = [({'text': part['text']} if part['type'] == 'input_text' else
                      {'inlineData': {'mimeType': 'image/jpeg', 'data': part['image_url'].split(',', 1)[1]}})
                     for part in content]
        contents.append({'role': 'model' if message['role'] == 'assistant' else 'user', 'parts': parts})
    payload = {'contents': contents, 'generationConfig': {'maxOutputTokens': min(max_tokens, 16384)}}
    if schema:
        payload['generationConfig'].update(responseMimeType='application/json', responseJsonSchema=schema)
    if system:
        payload['systemInstruction'] = {'parts': [{'text': system}]}
    return f'https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent', payload


def extract_text(provider, data):
    if provider == 'gemini':
        candidate = next(iter(data.get('candidates', [])), {})
        if candidate.get('finishReason') in ('SAFETY', 'RECITATION', 'PROHIBITED_CONTENT') or \
                data.get('promptFeedback', {}).get('blockReason'):
            raise GenerationError('AI declined this capture. Try a clear photo of another object.')
        if candidate.get('finishReason') != 'STOP':
            raise ProviderUnavailable('returned empty or truncated output')
        return ''.join(part.get('text', '') for part in candidate.get('content', {}).get('parts', [])
                       if not part.get('thought'))
    choice = next(iter(data.get('choices', [])), {})
    message = choice.get('message') or {}
    if message.get('refusal') or choice.get('finish_reason') == 'content_filter':
        raise GenerationError('AI declined this capture. Try a clear photo of another object.')
    if choice.get('finish_reason') != 'stop':
        raise ProviderUnavailable('returned empty or truncated output')
    return message.get('content') or ''


def call_provider(client, provider, config, inputs, stage, schema, system, max_tokens):
    if provider == 'groq' and image_count(inputs) > 3:
        raise ProviderUnavailable('supports at most 3 photos per request; trying the next provider with all views')
    model = config[stage]
    url, payload = request_payload(provider, model, inputs, schema, system, max_tokens)
    headers = {'x-goog-api-key': config['key']} if provider == 'gemini' else \
              {'Authorization': 'Bearer ' + config['key']}
    try:
        response = client.post(url, headers=headers, json=payload)
    except httpx.HTTPError as exc:
        raise ProviderUnavailable('connection timed out or failed') from exc
    if response.status_code in (401, 403):
        raise ProviderUnavailable('rejected the API key or account permissions')
    if response.status_code == 429:
        raise ProviderUnavailable('quota, credit or rate limit exceeded')
    if response.status_code in (400, 404, 422):
        raise ProviderUnavailable('model or request settings unavailable')
    if not response.is_success:
        raise ProviderUnavailable(f'service unavailable (HTTP {response.status_code})')
    try:
        data = response.json()
        value = extract_text(provider, data)
        if not isinstance(value, str) or not value.strip():
            raise ProviderUnavailable('returned no usable text')
        if schema:
            validate_json(json.loads(value), schema)
    except (ValueError, TypeError, KeyError, AttributeError) as exc:
        raise ProviderUnavailable('returned an invalid response') from exc
    returned_model = data.get('model') or model
    return value, provider + ':' + returned_model


def generate(inputs, *, schema=None, stage='vision', system=None, max_tokens=8192, on_fallback=None, provider_order=None):
    if stage not in ('vision', 'code'):
        raise GenerationError('Unknown AI generation stage.')
    # Repair calls can prefer a different configured provider without changing
    # shared settings, dropping fallbacks, or sending keys to another endpoint.
    order = tuple(dict.fromkeys([*(provider_order or ()), *settings.PROVIDER_ORDER]))
    providers = [p for p in order if p in settings.PROVIDER_ORDER and settings.PROVIDERS.get(p, {}).get('key')]
    if not providers:
        raise GenerationError('Configure a Reka, Groq or Gemini API key in backend/.env and restart the backend.')
    errors = []
    with httpx.Client(timeout=httpx.Timeout(120, connect=20), verify=ssl.create_default_context()) as client:
        for provider in providers:
            config = settings.PROVIDERS[provider]
            identity = (provider, config[stage], config['key'])
            with lock:
                remaining = cooldowns.get(identity, 0) - time.monotonic()
            if remaining > 0:
                issue = 'temporarily unavailable after a recent failed request'
            else:
                try:
                    return call_provider(client, provider, config, inputs, stage, schema, system, max_tokens)
                except ProviderUnavailable as exc:
                    issue = str(exc)
                    # A four-photo request cannot use Groq; this is not a service outage.
                    if not (provider == 'groq' and image_count(inputs) > 3):
                        with lock:
                            cooldowns[identity] = time.monotonic() + 30
            errors.append(provider.capitalize() + ': ' + issue)
            log.warning('AI fallback: %s (%s stage)', errors[-1], stage)
            if on_fallback:
                on_fallback(provider, issue)
    raise GenerationError('All configured AI providers are unavailable. ' + '; '.join(errors) +
                          '. Check their account limits/keys and retry this image.')
