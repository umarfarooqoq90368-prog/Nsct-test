import os
os.environ['DJANGO_SETTINGS_MODULE'] = 'backend.settings'

import django
django.setup()

from questions.models import Question, QuestionOption
from subjects.models import Subject
from syllabus.models import Topic

# Get or create a subject
subject, created = Subject.objects.get_or_create(
    name='Computer Science',
    code='CS101',
    defaults={
        'description': 'Introduction to Computer Science',
        'credit_hours': 3,
        'is_core': True,
        'semester_offered': 1
    }
)
print(f'Subject: {subject.name} (created={created})')

# Create test questions with options
topics = ['Introduction', 'Algorithms', 'Data Structures', 'Databases']

for i, topic_name in enumerate(topics):
    topic, _ = type('Topic', (), {'id': i+1})(), None  # Simplified
    
    q = Question.objects.create(
        subject=subject,
        difficulty='medium',
        cognitive_level='apply',
        question_text=f'Which of the following is true about {topic_name}?',
        option_a=f'Option A for {topic_name}',
        option_b=f'Option B for {topic_name}',
        option_c=f'Option C for {topic_name}',
        option_d=f'Option D for {topic_name}',
        correct_answer='A',
        explanation=f'This is the correct explanation for {topic_name}',
        explanation_incorrect=f'Incorrect explanation for {topic_name}',
        status='approved',
        is_approved=True,
        is_generated_by_ai=False,
    )
    
    # Create 4 options
    for j, opt_text in enumerate([q.option_a, q.option_b, q.option_c, q.option_d], 1):
        Option = QuestionOption.objects.create(
            question=q,
            text=opt_text,
            is_correct=(j == 1),  # First option is correct
            order=j,
            explanation=f'Explanation for {opt_text}',
            feedback_for_incorrect=f'Feedback if {opt_text} is wrong',
        )
    
    print(f'Created question Q{q.id} on {topic_name} with 4 options')

# Verify
questions = Question.objects.filter(is_approved=True)
print(f'\nApproved questions: {questions.count()}')
for q in questions:
    print(f'  Q{q.id}: correct_answer={q.correct_answer}')
    opts = q.options.all()
    print(f'     Options: {opts.count()} correct={any(o.is_correct for o in opts)}')