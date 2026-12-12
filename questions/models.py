from django.db import models
from django.conf import settings

COGNITIVE_LEVEL_CHOICES = [
    ("understand", "Understand"),
    ("apply", "Apply"),
    ("analyze", "Analyze"),
    ("evaluate", "Evaluate"),
]

DIFFICULTY_CHOICES = [
    ("easy", "Easy"),
    ("medium", "Medium"),
    ("hard", "Hard"),
]

QUESTION_STATUS_CHOICES = [
    ("pending", "Pending"),
    ("approved", "Approved"),
    ("rejected", "Rejected"),
    ("retired", "Retired"),
]

GRADE_CHOICES = [
    ("A", "A"),
    ("B", "B"),
    ("C", "C"),
    ("F", "F"),
]

class QuestionOption(models.Model):
    text = models.CharField(max_length=500)
    is_correct = models.BooleanField(default=False)
    order = models.PositiveIntegerField(default=1)
    explanation = models.TextField(blank=True)
    feedback_for_incorrect = models.TextField(blank=True)
    question = models.ForeignKey(
        "Question",
        on_delete=models.CASCADE,
        related_name="options"
    )

    class Meta:
        verbose_name = "Question Option"
        verbose_name_plural = "Question Options"
        ordering = ["question", "order"]

    def __str__(self):
        return self.text[:50] + "..."

class Question(models.Model):
    subject = models.ForeignKey(
        "subjects.Subject",
        on_delete=models.CASCADE,
        related_name="questions"
    )
    topic = models.ForeignKey(
        "syllabus.Topic",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="questions"
    )
    difficulty = models.CharField(max_length=10, choices=DIFFICULTY_CHOICES)
    cognitive_level = models.CharField(max_length=20, choices=COGNITIVE_LEVEL_CHOICES)
    question_text = models.TextField()
    option_a = models.CharField(max_length=500)
    option_b = models.CharField(max_length=500)
    option_c = models.CharField(max_length=500)
    option_d = models.CharField(max_length=500)
    correct_answer = models.CharField(max_length=1)
    correct_option = models.ForeignKey(
        "QuestionOption",
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="correct_for"
    )
    explanation = models.TextField()
    explanation_incorrect = models.TextField(blank=True)
    subject_graduate_attribute = models.CharField(
        max_length=100,
        blank=True,
        help_text="e.g., Critical Thinking, Problem Solving"
    )
    industry_competency = models.CharField(
        max_length=100,
        blank=True,
        help_text="e.g., Software Development, Data Analysis"
    )
    status = models.CharField(max_length=20, choices=QUESTION_STATUS_CHOICES, default="pending")
    is_generated_by_ai = models.BooleanField(default=True)
    is_approved = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Question"
        verbose_name_plural = "Questions"
        ordering = ["-created_at"]

    def __str__(self):
        return "Q: " + self.question_text[:80] + "..."

    @property
    def is_correct_set(self):
        return self.correct_answer in ["A", "B", "C", "D"]

    @property
    def options_count(self):
        return self.options.count()
