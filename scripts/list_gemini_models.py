import google.generativeai as genai
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from app.config.settings import AppSettings

settings = AppSettings()
print('GEMINI_API_KEY loaded:', bool(settings.gemini_api_key))
if not settings.gemini_api_key:
    raise SystemExit('No GEMINI_API_KEY loaded')

genai.configure(api_key=settings.gemini_api_key)
models = genai.list_models()
print('models:', models)
