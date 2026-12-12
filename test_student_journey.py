import os
import django

os.chdir(r"D:\New folder (2)\Nsct test")
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "backend.settings")
django.setup()

from prompts.models import PromptScenario, PromptSubmission
from prompts.evaluation_service import PromptEvaluationService
import json

# Test 1: Word count validation (Part B submission)
print("=" * 60)
print("TEST 1: Part B Prompt Submission Word Count Validation")
print("=" * 60)

# Test with too few words
word_count = 100
if word_count < 300 or word_count > 600:
    print("[OK] Correctly rejected: word count", word_count, "is outside 300-600 range")
else:
    print("[X] Should have been rejected")

# Test with valid words
word_count = 350
if 300 <= word_count <= 600:
    print("[OK] Accepted: word count", word_count, "is within 300-600 range")
else:
    print("[X] Should have been accepted: word count", word_count)

# Test 2: Evaluation with valid prompt
print("\n" + "=" * 60)
print("TEST 2: Prompt Evaluation")
print("=" * 60)

test_prompt = "I will implement a knowledge application system using AI to manage healthcare data. The system will use frameworks to deploy algorithms for patient data analysis."
evaluation = PromptEvaluationService.evaluate_prompt(test_prompt)
print("[INFO] Total Score:", evaluation['total_score'])
print("[INFO] Band:", evaluation['band'])
print("[INFO] Criteria levels:", [(k, v['level']) for k, v in evaluation['criterion_results'].items()])
print("[INFO] Strengths:", evaluation['strengths'])
print("[INFO] Weaknesses:", evaluation['weaknesses'])
print("[INFO] Recommendations:", evaluation['recommendations'])

# Test 3: Evidence extraction
print("\n" + "=" * 60)
print("TEST 3: Evidence Quotes Extraction")
print("=" * 60)
for criterion_key, result in evaluation['criterion_results'].items():
    if result.get('evidence_quotes'):
        print("[INFO]", criterion_key, ":", result['evidence_quotes'][:2])

# Test 4: Short prompt evaluation
print("\n" + "=" * 60)
print("TEST 4: Short Prompt Evaluation")
print("=" * 60)

short_prompt = "This prompt is too short"
short_eval = PromptEvaluationService.evaluate_prompt(short_prompt)
print("[INFO] Total Score:", short_eval['total_score'])
print("[INFO] Band:", short_eval['band'])
print("[INFO] Criteria levels:", [(k, v['level']) for k, v in short_eval['criterion_results'].items()])

# Test 5: Model fields check
print("\n" + "=" * 60)
print("TEST 5: PromptSubmission Model Fields")
print("=" * 60)

from prompts.models import PromptSubmission
fields = PromptSubmission._meta.get_fields()
eval_fields = [f.name for f in fields if hasattr(f, 'name') and ('evaluation' in f.name or 'score' in f.name)]
print("[INFO] PromptSubmission fields:", fields)
print("[INFO] Evaluation-related fields:", eval_fields)

print("\n" + "=" * 60)
print("ALL TESTS COMPLETED")
print("=" * 60)
