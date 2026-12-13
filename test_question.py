import os
# Set API keys
os.environ['OPENAI_API_KEY'] = '[REDACTED API KEY]-openai-key-for-nsct'
os.environ['GEMINI_API_KEY'] = 'AIza-test-gemini-key-for-nsct'
os.environ['DEEPSEEK_API_KEY'] = '[REDACTED API KEY]'

import django
os.environ['DJANGO_SETTINGS_MODULE'] = 'backend.settings'
django.setup()

from questions.ai_services import OpenAIProvider, QuestionGenerationService
from subjects.models import Subject

subject = Subject.objects.first()

# Test direct OpenAI provider
print('Setting up OpenAI provider...')
provider = OpenAIProvider()
print(f'Provider is_configured: {provider.is_configured}')

cot_prompt = """You are an NSCT 2027 examination question writer. Generate exactly one multiple-choice question based on the following criteria.

INSTRUCTIONS:
- Question must be original and not duplicated from existing question bank
- Question must be grounded in the provided syllabus context
- Difficulty level must match the specified level
- Cognitive level must match the specified level (C1-C5: Remember, Understand, Apply, Analyze, Evaluate)
- Provide exactly 4 options (A, B, C, D) with exactly ONE correct answer
- Provide a clear explanation for the correct answer
- Format output as strict JSON only (no surrounding text)

SYLLABUS CONTEXT:
- Program: BS Computer Science
- Subject: DB Systems (code: CS101)
- Topic: Database Normalization
- Difficulty: medium
- Cognitive Level: apply

REQUIRED JSON OUTPUT STRUCTURE:
{
    "question_text": "The question text here?",
    "option_a": "Option A text",
    "option_b": "Option B text", 
    "option_c": "Option C text",
    "option_d": "Option D text",
    "correct_answer": "A",
    "explanation": "Detailed explanation of why this is the correct answer",
    "subject_graduate_attribute": "Critical Thinking",
    "industry_competency": null
}

Generate ONE question only.
"""

try:
    result = provider.generate_question(cot_prompt)
    print(f'Direct provider result: {result}')
except Exception as e:
    print(f'Direct provider error: {type(e).__name__}: {e}')

# Test via QuestionGenerationService
print('\\nSetting up QuestionGenerationService...')
service = QuestionGenerationService()
result2 = service.generate_mcq(
    program='bs_cs',
    subject_id=subject.id,
    difficulty='medium',
    cognitive_level='apply',
    num_questions=1,
)
print(f'Service result: {result2}')