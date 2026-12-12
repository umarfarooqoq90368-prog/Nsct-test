import os
os.environ['DJANGO_SETTINGS_MODULE'] = 'backend.settings'

import django
django.setup()

from users.models import User
from exams.models import Examination
from questions.models import Question
import django.utils.timezone as tz

# Get the test student
user = User.objects.get(username='teststudent')
print(f'User: {user.username}, student_id: {user.student_id}, role: {user.role}')

# Start a Part A examination
start_time = tz.now()
end_time = start_time + tz.timedelta(minutes=120)

examination = Examination.objects.create(
    student=user,
    part='part_a',
    exam_type='mock',
    status='in_progress',
    start_time=start_time,
    end_time=end_time,
    time_limit_minutes=120,
    exam_token=os.urandom(32).hex()[:64],
)

print(f'Exam created: {examination.id}')

# Get some approved questions for answering
questions = Question.objects.filter(is_approved=True)[:5]
print(f'Available approved questions: {questions.count()}')

for q in questions:
    print(f'  Q{q.id}: {q.question_text[:50]}...')
    print(f'     Options: A={q.option_a}, B={q.option_b}, C={q.option_c}, D={q.option_d}')
    print(f'     Correct answer: {q.correct_answer}')

# Now submit answers for the first 3 questions
if questions.exists():
    answers = {}
    # Answer first question correctly, others incorrectly
    answers[str(questions[0].id)] = questions[0].correct_answer  # Correct
    answers[str(questions[1].id)] = 'B' if questions[1].correct_answer != 'B' else 'A'  # Wrong
    answers[str(questions[2].id)] = 'C'  # Wrong (or correct if C is the answer)
    
    # Submit the examination
    print(f'\nSubmitting answers: {answers}')
    
    # Use the serializer directly
    from rest_framework import serializers
    from django.conf import settings
    
    class TestSerializer(serializers.Serializer):
        examination_id = serializers.IntegerField()
        answers = serializers.DictField()
        time_spent_seconds = serializers.IntegerField()
        submitted_at = serializers.DateTimeField(read_only=True)
        
        def validate(self, data):
            examination_id = data["examination_id"]
            try:
                examination = Examination.objects.get(id=examination_id)
                if examination.student_id != self.context["request"].user.id:
                    raise serializers.ValidationError("Not authorized for this examination")
            except Examination.DoesNotExist:
                raise serializers.ValidationError("Examination not found")
            return data
        
        def save(self, commit=False):
            from django.utils import timezone
            examination = Examination.objects.get(id=self.validated_data["examination_id"])
            answers = self.validated_data["answers"]
            time_spent = self.validated_data["time_spent_seconds"]
            
            correct_count = 0
            total_questions = 0
            
            for question_id, selected_answer in answers.items():
                try:
                    question = Question.objects.get(id=question_id)
                    total_questions += 1
                    if selected_answer == question.correct_answer:
                        correct_count += 1
                except Question.DoesNotExist:
                    pass
            
            percentage = (correct_count / total_questions * 100) if total_questions > 0 else 0
            
            examination.attempted_questions = total_questions
            examination.correct_answers = correct_count
            examination.score = round(percentage, 2)
            examination.status = "completed" if examination.score > 0 else "failed"
            examination.updated_at = timezone.now()
            examination.save()
            
            return {
                "examination_id": examination.id,
                "score": examination.score,
                "correct_count": correct_count,
                "total_questions": total_questions,
                "percentage": percentage,
                "status": examination.status
            }
    
    serializer = TestSerializer(
        data={
            "examination_id": examination.id,
            "answers": answers,
            "time_spent_seconds": 3600  # 1 hour
        },
        context={"request": type('obj', (object,), {"user": user})()}
    )
    
    if serializer.is_valid():
        result = serializer.save()
        print(f'\nSubmission result:')
        print(f'  Score: {result["score"]}')
        print(f'  Correct: {result["correct_count"]}')
        print(f'  Total: {result["total_questions"]}')
        print(f'  Percentage: {result["percentage"]}%')
        print(f'  Status: {result["status"]}')
        
        # Verify the exam was updated
        examination.refresh_from_db()
        print(f'\nExam updated in DB:')
        print(f'  correct_answers: {examination.correct_answers}')
        print(f'  attempted_questions: {examination.attempted_questions}')
        print(f'  score: {examination.score}')
        print(f'  status: {examination.status}')
    else:
        print(f'\nSerializer errors: {serializer.errors}')
else:
    print('No approved questions available for submission test')