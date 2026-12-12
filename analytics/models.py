from django.db import models
from django.conf import settings

ANALYTICS_TIME_PERIOD_CHOICES = [
    ("day", "Daily"),
    ("week", "Weekly"),
    ("month", "Monthly"),
    ("semester", "Semester"),
    ("year", "Yearly"),
]

ANALYTICS_GRADE_CHOICES = [
    ("A", "A"),
    ("B", "B"),
    ("C", "C"),
    ("D", "D"),
    ("F", "F"),
]

class StudentResult(models.Model):
    student = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="results"
    )
    examination = models.ForeignKey(
        "exams.Examination",
        on_delete=models.CASCADE,
        related_name="results_linked"
    )
    part_a_score = models.DecimalField(max_digits=5, decimal_places=2, default=0.0)
    part_b_score = models.DecimalField(max_digits=5, decimal_places=2, default=0.0)
    total_score = models.DecimalField(max_digits=5, decimal_places=2, default=0.0)
    max_possible_score = models.DecimalField(max_digits=5, decimal_places=2, default=100.0)
    percentage = models.DecimalField(max_digits=5, decimal_places=2, default=0.0)
    grade = models.CharField(max_length=1, choices=ANALYTICS_GRADE_CHOICES)
    completed_at = models.DateTimeField(null=True, blank=True)
    time_taken_seconds = models.PositiveIntegerField(null=True, blank=True)
    topic_performance = models.JSONField(default=dict, blank=True)
    cognitive_performance = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Student Result"
        verbose_name_plural = "Student Results"
        ordering = ["-created_at"]

    def __str__(self):
        return self.student.get_short_name() + " - " + str(self.total_score) + "/" + str(self.max_possible_score)
    @property
    def performance_category(self):
        if self.percentage >= 80:
            return "Distinguished"
        elif self.percentage >= 65:
            return "Proficient"
        elif self.percentage >= 50:
            return "Competent"
        else:
            return "Not yet competent"

class TopicPerformance(models.Model):
    result = models.ForeignKey(
        "StudentResult",
        on_delete=models.CASCADE,
        related_name="topic_performances"
    )
    topic = models.CharField(max_length=200)
    subject = models.CharField(max_length=200)
    correct_count = models.PositiveIntegerField(default=0)
    attempted_count = models.PositiveIntegerField(default=0)
    accuracy = models.DecimalField(max_digits=5, decimal_places=2, default=0.0)
    cognitive_level = models.CharField(max_length=20, blank=True)
    difficulty = models.CharField(max_length=10, blank=True)
    last_attempt = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Topic Performance"
        verbose_name_plural = "Topic Performances"
        ordering = ["-accuracy"]

    def __str__(self):
        return self.topic + " - " + str(self.accuracy) + "% accuracy"

class SubjectPerformance(models.Model):
    result = models.ForeignKey(
        "StudentResult",
        on_delete=models.CASCADE,
        related_name="subject_performances"
    )
    subject = models.CharField(max_length=200)
    program = models.CharField(max_length=100, blank=True)
    section = models.CharField(max_length=20, blank=True)
    total_questions = models.PositiveIntegerField(default=0)
    correct_count = models.PositiveIntegerField(default=0)
    accuracy = models.DecimalField(max_digits=5, decimal_places=2, default=0.0)
    section_weight = models.DecimalField(max_digits=5, decimal_places=2, default=0.0)
    cognitive_level_distribution = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Subject Performance"
        verbose_name_plural = "Subject Performances"
        ordering = ["-accuracy"]

    def __str__(self):
        return self.subject + " - " + str(self.accuracy) + "% accuracy"

class PerformanceRecommendation(models.Model):
    student = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="recommendations"
    )
    title = models.CharField(max_length=200)
    description = models.TextField()
    recommendation_type = models.CharField(max_length=50, blank=True)
    related_weak_topics = models.ManyToManyField(
        "TopicPerformance",
        blank=True,
        related_name="recommendations"
    )
    related_strong_topics = models.ManyToManyField(
        "TopicPerformance",
        blank=True,
        related_name="strong_recommendations"
    )
    is_actioned = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Performance Recommendation"
        verbose_name_plural = "Performance Recommendations"
        ordering = ["-created_at"]

    def __str__(self):
        return self.title
