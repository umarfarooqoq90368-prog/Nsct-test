import os
os.environ['DJANGO_SETTINGS_MODULE'] = 'backend.settings'

import django
django.setup()

from questions.models import Question, QuestionOption
from subjects.models import Subject

subject = Subject.objects.get(id=1)

# Create test questions with options
topics = ['Algorithms', 'Data Structures', 'Database Systems', 'Operating Systems']

for i, topic_name in enumerate(topics):
    # Determine the correct answer (alternate)
    correct = 'A' if i % 2 == 0 else 'B'
    
    q = Question.objects.create(
        subject=subject,
        difficulty='medium',
        cognitive_level='apply',
        question_text=f'Which of the following is true about {topic_name}?',
        option_a=f'Option A for {topic_name} - this is the correct answer',
        option_b=f'Option B for {topic_name}',
        option_c=f'Option C for {topic_name}',
        option_d=f'Option D for {topic_name}',
        correct_answer=correct,
        explanation=f'This is the correct explanation for {topic_name}',
        explanation_incorrect=f'Incorrect explanation for {topic_name}',
        status='approved',
        is_approved=True,
        is_generated_by_ai=False,
    )
    
    # Create 4 options
    options_text = [q.option_a, q.option_b, q.option_c, q.option_d]
    for j, opt_text in enumerate(options_text, 1):
        is_correct = (correct == ('A' if j == 1 else 'B' if j == 2 else 'C' if j == 3 else 'D'))
        Option = QuestionOption.objects.create(
            question=q,
            text=opt_text,
            is_correct=is_correct,
            order=j,
            explanation=f'Explanation for {opt_text}',
            feedback_for_incorrect=f'Feedback if {opt_text} is wrong',
        )
    
    print(f'Created question Q{q.id} on {topic_name} (correct={correct})')

# Verify
questions = Question.objects.filter(is_approved=True)
print(f'\nApproved questions: {questions.count()}')
for q in questions:
    print(f'  Q{q.id}: correct_answer={q.correct_answer}')
    opts = q.options.all()
    correct_count = sum(1 for o in opts if o.is_correct)
    print(f'     Options: {opts.count()} correct={correct_count}')