import os
os.environ['DJANGO_SETTINGS_MODULE'] = 'backend.settings'

import django
django.setup()

from questions.models import Question, QuestionOption

# Check existing questions
questions = Question.objects.all()
print(f'Total questions: {questions.count()}')
for q in questions:
    print(f'  Q{q.id}: status={q.status}, is_approved={q.is_approved}, correct_answer={q.correct_answer}')
    options = q.options.all()
    print(f'     Options: {options.count()}')
    for o in options:
        print(f'       Option {o.order}: {o.text[:30]}... is_correct={o.is_correct}')