from django.db import models
from django.conf import settings
from django.utils import timezone

PROMPT_STATUS_CHOICES = [
    ("draft", "Draft"),
    ("submitted", "Submitted"),
    ("evaluated", "Evaluated"),
    ("revision", "Under Revision"),
]

PROMPT_PART_B_SCENARIOS = [
    ("smart_healthcare", "Smart Healthcare Management"),
    ("flood_prediction", "Flood Prediction and Alert System"),
    ("intelligent_transportation", "Intelligent Transportation System"),
    ("fraud_detection", "AI-Based Fraud Detection"),
    ("university_management", "University Management Platform"),
    ("smart_agriculture", "Smart Agriculture System"),
    ("enterprise_info", "Enterprise Information System"),
]

class PromptScenario(models.Model):
    title = models.CharField(max_length=200)
    description = models.TextField()
    scenario_name = models.CharField(max_length=50, choices=PROMPT_PART_B_SCENARIOS)
    prompt_instructions = models.TextField()
    estimated_time_minutes = models.PositiveIntegerField(default=30)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Prompt Scenario"
        verbose_name_plural = "Prompt Scenarios"
        ordering = ["title"]

    def __str__(self):
        return self.title

class PromptSubmission(models.Model):
    student = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="prompt_submissions"
    )
    scenario = models.ForeignKey(
        "PromptScenario",
        on_delete=models.CASCADE,
        related_name="submissions"
    )
    prompt_text = models.TextField()
    word_count = models.PositiveIntegerField()
    submitted_at = models.DateTimeField(auto_now_add=True)
    time_spent_seconds = models.PositiveIntegerField()
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    status = models.CharField(max_length=20, choices=PROMPT_STATUS_CHOICES, default="draft")
    ip_evaluation = models.JSONField(null=True, blank=True)
    ip_score = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    evaluation_status = models.CharField(
        max_length=20, 
        default="pending",
        choices=[
            ("pending", "Pending"),
            ("evaluated", "Evaluated"),
            ("under_revision", "Under Revision"),
            ("approved", "Approved"),
        ]
    )
    evaluation_completed_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Prompt Submission"
        verbose_name_plural = "Prompt Submissions"
        ordering = ["-submitted_at"]

    def __str__(self):
        return "Prompt by " + self.student.get_short_name() + " - " + self.scenario

    @property
    def word_count_display(self):
        return str(self.word_count) + "/600 words"
