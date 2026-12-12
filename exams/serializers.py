from rest_framework import serializers
from django.conf import settings
from .models import Examination
from questions.models import Question

class ExaminationAttemptSerializer(serializers.Serializer):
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
        """Save the examination attempt and calculate the score."""
        from django.utils import timezone

        examination = Examination.objects.get(id=self.validated_data["examination_id"])
        answers = self.validated_data["answers"]
        time_spent = self.validated_data["time_spent_seconds"]

        # Calculate score
        correct_count = 0
        total_questions = 0

        for question_id, selected_answer in answers.items():
            try:
                question = Question.objects.get(id=question_id)
                total_questions += 1
                is_correct = False
                if selected_answer == question.correct_answer:
                    is_correct = True
                    correct_count += 1
            except Question.DoesNotExist:
                pass

        # Calculate final score
        percentage = (correct_count / total_questions * 100) if total_questions > 0 else 0

        # Update examination record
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