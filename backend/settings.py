import os
from pathlib import Path

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent
load_dotenv(ROOT / '.env')  # Never read VITE_* secrets from the frontend.
DATA_DIR = Path(os.getenv('MODEL_DATA_DIR', str(ROOT / 'data'))).resolve()
PROVIDER_ORDER = tuple(dict.fromkeys(value.strip().lower() for value in
    os.getenv('AI_PROVIDER_ORDER', 'reka,groq,gemini').split(',') if value.strip()))
PROVIDERS = {
    'reka': {'key': os.getenv('REKA_API_KEY', ''),
             'vision': os.getenv('REKA_VISION_MODEL', 'glm5.3-flash'),
             'code': os.getenv('REKA_CODE_MODEL', 'glm5.3-flash')},
    'groq': {'key': os.getenv('GROQ_API_KEY', ''),
             'vision': os.getenv('GROQ_VISION_MODEL', 'qwen/qwen3.8-27b'),
             'code': os.getenv('GROQ_CODE_MODEL', 'qwen/qwen3.8-27b')},
    'gemini': {'key': os.getenv('GEMINI_API_KEY', ''),
               'vision': os.getenv('GEMINI_VISION_MODEL', 'gemini-3.5-flash-lite'),
               'code': os.getenv('GEMINI_CODE_MODEL', 'gemini-3.5-flash-lite')},
}


def ai_configured():
    return any(PROVIDERS.get(provider, {}).get('key') for provider in PROVIDER_ORDER)


BLENDER_PATH = os.getenv('BLENDER_PATH', '')
BLENDER_TIMEOUT = int(os.getenv('BLENDER_TIMEOUT_SECONDS', '120'))
CORS_ORIGINS = os.getenv('CORS_ORIGINS',
    'http://localhost:5173,http://localhost:4173,http://localhost,https://localhost,http://10.0.2.2').split(',')
# Public hosting requires a separate, random app access code, never a provider key.
SERVER_ACCESS_TOKEN = os.getenv('SERVER_ACCESS_TOKEN', '').strip()
REMOTE_MODE = os.getenv('REMOTE_MODE', '0') == '1'
