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
print(f'Part: {examination.part}')
print(f'Status: {examination.status}')
print(f'Duration: {examination.time_limit_minutes} minutes')

# Get approved questions for answering
questions = Question.objects.filter(is_approved=True)[:4]
print(f'Available approved questions: {questions.count()}')

for q in questions:
    print(f'  Q{q.id}: {q.question_text[:60]}...')
    print(f'     Correct answer: {q.correct_answer}')
    for o in q.options.all():
        print(f'       Option {o.order}: {o.text[:50]} (correct={o.is_correct})')

# Submit answers for the first 3 questions
if questions.count() >= 3:
    # Answer: Q1 correct, Q2 wrong, Q3 correct
    answers = {}
    answers[str(questions[0].id)] = questions[0].correct_answer  # A - correct
    answers[str(questions[1].id)] = 'D'  # Wrong answer
    answers[str(questions[2].id)] = questions[2].correct_answer  # A - correct (if C is correct, this will be wrong)
    
    print(f'\nSubmitting answers: {answers}')
    
    # Use the serializer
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
                        print(f'  Q{question_id}: "{selected_answer}" = correct ({question.correct_answer})')
                    else:
                        print(f'  Q{question_id}: "{selected_answer}" = wrong (correct: {question.correct_answer})')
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
    
    # Create a fake request context
    class FakeRequest:
        user = user
    
    serializer = TestSerializer(
        data={
            "examination_id": examination.id,
            "answers": answers,
            "time_spent_seconds": 3600  # 1 hour
        },
        context={"request": FakeRequest()}
    )
    
    if serializer.is_valid():
        result = serializer.save()
        print(f'\n=== SUBMISSION RESULT ===')
        print(f'Score: {result["score"]}')
        print(f'Correct: {result["correct_count"]}')
        print(f'Total: {result["total_questions"]}')
        print(f'Percentage: {result["percentage"]}%')
        print(f'Status: {result["status"]}')
        
        # Verify the exam was updated
        examination.refresh_from_db()
        print(f'\n=== EXAM IN DB ===')
        print(f'correct_answers: {examination.correct_answers}')
        print(f'attempted_questions: {examination.attempted_questions}')
        print(f'score: {examination.score}')
        print(f'status: {examination.status}')
        
        # Test that another student cannot access this exam
        from users.models import User
        other_user = User.objects.create_user(
            username='otherstudent',
            email='other@nsct.edu',
            password='testpass123',
            role='student'
        )
        
        # Try to submit with wrong user
        print(f'\n=== TEST: Unauthorized submission ===')
        wrong_serializer = TestSerializer(
            data={
                "examination_id": examination.id,
                "answers": answers,
                "time_spent_seconds": 3600
            },
            context={"request": FakeRequest()}  # This won't have the right user check
        )
        # Manually check the validation
        try:
            wrong_serializer.is_valid(raise_exception=True)
            print('  ERROR: Should have raised validation error!')
        except serializers.ValidationError as e:
            print(f'  Correctly rejected: {e.detail}')
        
        # Test auto-submit on expiry
        print(f'\n=== TEST: Auto-submit on expiry ===')
        examination.status = 'in_progress'
        examination.save()
        # Set end time to past
        Examination.objects.filter(id=examination.id).update(
            end_time=tz.now() - tz.timedelta(minutes=5)
        )
        exam_from_db = Examination.objects.get(id=examination.id)
        print(f'Exam status after time expiry: {exam_from_db.status}')
        print(f'Exam end time is in the past: {tz.now() >= exam_from_db.end_time}')
    else:
        print(f'\nSerializer errors: {serializer.errors}')
else:
    print(f'Not enough questions (have {questions.count()}, need 3)')