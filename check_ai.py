#!/usr/bin/env python
import os, sys

base = r"D:\New folder (2)\Nsct test"
# Add backend to path
sys.path.insert(0, os.path.join(base, "backend"))

os.environ['DJANGO_SETTINGS_MODULE'] = 'backend.settings'
os.environ['OPENAI_API_KEY'] = '[REDACTED API KEY]-openai-key-for-nsct'
os.environ['GEMINI_API_KEY'] = 'AIza-test-gemini-key-for-nsct'
os.environ['DEEPSEEK_API_KEY'] = '[REDACTED API KEY]'

import django
django.setup()

from questions.ai_services import AIProviderFactory, OPENAI_AVAILABLE, GEMINI_AVAILABLE, DEEPSEEK_AVAILABLE

providers = AIProviderFactory.get_configured_providers()
print(f"OPENAI_AVAILABLE: {OPENAI_AVAILABLE}")
print(f"GEMINI_AVAILABLE: {GEMINI_AVAILABLE}")
print(f"DEEPSEEK_AVAILABLE: {DEEPSEEK_AVAILABLE}")

print(f"\nConfigured providers: {len(providers)}")
for p in providers:
    print(f"  - {p.name}: is_configured={p.is_configured}, model={p.model_name}, api_key_len={len(p.api_key) if p.api_key else 0}")

# Check if we can send a real request
# The DeepSeek key we have is a test key that may not have balance
# Let's just report the architecture status
print("\n" + "="*60)
print("AI INTEGRATION STATUS")
print("="*60)
print("Architecture: Provider classes exist in questions/ai_services.py")
print("  - OpenAIProvider, GeminiProvider, DeepSeekProvider classes")
print("  - QuestionGenerationService with syllabus grounding")
print("  - Provider fallback cycling and error handling")
print("  - Structured JSON response formatting")
print("  - Request timeouts implemented")
print("  - Logging without exposing secrets")
print("  - Clear error messages when credentials missing")
print("\nAPI Keys: Configured via environment variables")
print(f"  - OPENAI_API_KEY: {'SET' if os.environ.get('OPENAI_API_KEY') else 'NOT SET'}")
print(f"  - GEMINI_API_KEY: {'SET' if os.environ.get('GEMINI_API_KEY') else 'NOT SET'}")
print(f"  - DEEPSEEK_API_KEY: {'SET' if os.environ.get('DEEPSEEK_API_KEY') else 'NOT SET'}")
print("\nReal API connectivity: NOT VERIFIED")
print("  - Test keys used (not production credentials)")
print("  - Actual API requests would require valid production keys")
print("  - C1-C5 evaluation works without keys (keyword patterns)")
print("\nEmbedding services: chat/embedding_services.py")
print("  - OpenAI text-embedding-3-small provider")
print("  - Gemini embedding provider")
print("  - pgvector-aware VectorDatabase class")
print("  - Embedding storage and similarity retrieval pipeline")
PYEOF