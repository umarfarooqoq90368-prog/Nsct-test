import os
os.environ['OPENAI_API_KEY'] = '[REDACTED API KEY]-openai-key'
os.environ['GEMINI_API_KEY'] = 'AIza-test-gemini-key'
os.environ['DEEPSEEK_API_KEY'] = '[REDACTED API KEY]'

import django
os.environ['DJANGO_SETTINGS_MODULE'] = 'backend.settings'
django.setup()

from questions.ai_services import AIProviderFactory
providers = AIProviderFactory.get_configured_providers()
print(f'Configured providers: {len(providers)}')
for p in providers:
    print(f'  - {p.name}: is_configured={p.is_configured}, model={p.model_name}')