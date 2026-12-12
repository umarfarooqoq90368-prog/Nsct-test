from django.db import models
from django.conf import settings
from django.utils import timezone

EXAM_TYPE_CHOICES = [
    ("mock", "Mock Examination"),
    ("official", "Official NSCT Examination"),
]

EXAM_PART_CHOICES = [
    ("part_a", "Part A: MCQ"),
    ("part_b", "Part B: Prompt Writing"),
]

EXAM_STATUS_CHOICES = [
    ("pending", "Pending - Not Started"),
    ("in_progress", "In Progress"),
    ("completed", "Completed"),
    ("expired", "Expired - Time Over"),
]

class Examination(models.Model):
    student = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="examinations"
    )
    exam_type = models.CharField(max_length=20, choices=EXAM_TYPE_CHOICES, default="mock")
    part = models.CharField(max_length=20, choices=EXAM_PART_CHOICES, default="part_a")
    status = models.CharField(max_length=20, choices=EXAM_STATUS_CHOICES, default="pending")
    start_time = models.DateTimeField()
    end_time = models.DateTimeField()
    time_limit_minutes = models.PositiveIntegerField()
    total_marks = models.PositiveIntegerField(default=100)
    section_i_marks = models.PositiveIntegerField(default=75)
    section_ii_marks = models.PositiveIntegerField(default=25)
    attempted_questions = models.PositiveIntegerField(default=0)
    correct_answers = models.PositiveIntegerField(default=0)
    score = models.DecimalField(max_digits=5, decimal_places=2, default=0.0)
    attempts_remaining = models.PositiveIntegerField(default=1)
    exam_token = models.CharField(max_length=64, unique=True)
    allow_redo = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Examination"
        verbose_name_plural = "Examinations"
        ordering = ["-created_at"]

    def __str__(self):
        return "Exam " + str(self.pk) + " - " + self.student.get_full_name()

    @property
    def is_active(self):
        now = timezone.now()
        return self.start_time <= now <= self.end_time and self.status == "in_progress"

    @property
    def time_remaining(self):
        from datetime import timedelta
        now = timezone.now()
        if now > self.end_time:
            return timedelta(0)
        return self.end_time - now
