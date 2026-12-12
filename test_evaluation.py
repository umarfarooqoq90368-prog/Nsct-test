import os
import django

os.chdir(r"D:\New folder (2)\Nsct test")
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "backend.settings")
django.setup()

from prompts.models import PromptScenario, PromptSubmission
from prompts.evaluation_service import PromptEvaluationService

# Create a sample scenario if none exist
scenarios = PromptScenario.objects.all()
if not scenarios.exists():
    # Create a sample scenario
    scenario = PromptScenario.objects.create(
        title="Smart Healthcare Management",
        description="Implement a prompt for AI-powered healthcare management system",
        scenario_name="smart_healthcare",
        prompt_instructions="Design a prompt that applies knowledge of AI to manage healthcare data.",
        estimated_time_minutes=30,
        is_active=True,
    )
    print(f"Created scenario: {scenario.id}")
else:
    print(f"Existing scenarios: {scenarios.count()}")
    for s in scenarios:
        print(f"  {s.id}: {s.scenario_name}")

# Test evaluation
test_prompts = [
    "I will implement a knowledge application system using AI to manage healthcare data. The system will use frameworks to deploy algorithms for patient data analysis.",
    "This prompt is too short",
]

for prompt in test_prompts:
    print(f"\nEvaluating prompt: {prompt[:50]}...")
    result = PromptEvaluationService.evaluate_prompt(prompt)
    print(f"  Total Score: {result['total_score']}")
    print(f"  Band: {result['band']}")
    print(f"  Criteria: {[(k, v['level']) for k, v in result['criterion_results'].items()]}")
    print(f"  Strengths: {result['strengths']}")
    print(f"  Weaknesses: {result['weaknesses']}")
    print(f"  Recommendations: {result['recommendations']}")
