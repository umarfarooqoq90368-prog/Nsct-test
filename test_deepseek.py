#!/usr/bin/env python
import os, sys

base = r"D:\New folder (2)\Nsct test"

# Set the DEEPSEEK_API_KEY environment variable for testing
os.environ['DEEPSEEK_API_KEY'] = 'sk-test-deepseek-placeholder-key'

# Now test the DeepSeek connection
os.environ['DJANGO_SETTINGS_MODULE'] = 'backend.settings'

import django
django.setup()

from django.conf import settings
from questions.ai_services import DeepSeekProvider, QuestionGenerationService

# Test 1: DeepSeekProvider initialization
print('=== Test 1: DeepSeekProvider initialization ===')
provider = DeepSeekProvider()
print('Provider name:', provider.name)
print('Model name:', provider.model_name)

client = provider._initialize_client()
if client:
    print('Client initialized - DEEPSEEK_API_KEY is configured')
    # Try a basic chat completion
    try:
        import openai
        openai.api_key = settings.DEEPSEEK_API_KEY
        openai.api_base = 'https://api.deepseek.com/v1'
        response = openai.ChatCompletion.create(
            model='deepseek-chat',
            messages=[{'role': 'user', 'content': 'Hello, this is a test'}],
            temperature=0.7,
        )
        print('Chat completion successful:', response.choices[0].message.content[:100])
    except Exception as e:
        print('Chat completion error:', type(e).__name__, str(e)[:200])
else:
    print('Client NOT initialized - DEEPSEEK_API_KEY not properly configured')
    print('(This is expected if using an OpenAI key instead of DeepSeek key)')

# Test 2: Question generation service
print()
print('=== Test 2: QuestionGenerationService ===')
service = QuestionGenerationService()
cot_prompt = """Generate one MCQ for NSCT 2027 examination. 
Program: BS Computer Science
Subject: Database Systems (code: CS101)
Topic: Database Normalization
Difficulty: medium
Cognitive Level: apply

Output must be strict JSON only with these fields:
- question_text
- option_a
- option_b
- option_c
- option_d
- correct_answer
- explanation
- subject_graduate_attribute
- industry_competency"""

try:
    result = service.generate_mcq(
        program='bs_cs',
        subject_id=1,
        difficulty='medium',
        cognitive_level='apply',
        num_questions=1
    )
    print('MCQ generated:', result)
except Exception as e:
    print('MCQ generation error:', type(e).__name__, str(e)[:200])
    if 'missing API key' in str(e).lower() or 'not configured' in str(e).lower():
        print('   -> This is a CREDENTIALS issue, not a code bug')

# Test 3: AIConfiguration status
print()
print('=== Test 3: AIConfiguration status ===')
from questions.ai_services import AIConfiguration
status = AIConfiguration.test_provider_connection('deepseek')
print('DeepSeek connection test:', status)

status = AIConfiguration.test_provider_connection('openai')
print('OpenAI connection test:', status)
