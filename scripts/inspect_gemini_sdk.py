import inspect
import google.generativeai as genai

print('genai version:', getattr(genai, '__version__', 'unknown'))
print('has GenerativeModel:', hasattr(genai, 'GenerativeModel'))
print('has configure:', hasattr(genai, 'configure'))
print('genai dir sample:', [name for name in dir(genai) if 'generate' in name.lower() or 'model' in name.lower()][:80])

if hasattr(genai, 'GenerativeModel'):
    print('GenerativeModel attrs:', [name for name in dir(genai.GenerativeModel) if 'generate' in name.lower() or 'model' in name.lower()])
    print('GenerativeModel init:', inspect.signature(genai.GenerativeModel))
