from rest_framework import serializers
from .models import Question, QuestionOption
from subjects.models import Subject
from syllabus.models import Topic

class QuestionOptionSerializer(serializers.ModelSerializer):
    class Meta:
        model = QuestionOption
        fields = ["id", "text", "is_correct", "order", "explanation", "feedback_for_incorrect"]

class QuestionSerializer(serializers.ModelSerializer):
    options = QuestionOptionSerializer(many=True, read_only=True)
    options_count = serializers.SerializerMethodField()
    is_correct_set = serializers.SerializerMethodField()
    
    class Meta:
        model = Question
        fields = [
            "id", "subject", "topic", "difficulty", "cognitive_level",
            "question_text", "option_a", "option_b", "option_c", "option_d",
            "correct_answer", "explanation", "explanation_incorrect",
            "subject_graduate_attribute", "industry_competency",
            "is_generated_by_ai", "is_approved", "status",
            "created_at", "options_count", "is_correct_set"
        ]
    
    def get_options_count(self, obj):
        return obj.options.count()
    
    def get_is_correct_set(self, obj):
        return obj.correct_answer in ["A", "B", "C", "D"]