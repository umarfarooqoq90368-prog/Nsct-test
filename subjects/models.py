from django.db import models
from django.conf import settings

CLASS_LEVEL_CHOICES = [
    ("freshman", "Freshman (Year 1)"),
    ("sophomore", "Sophomore (Year 2)"),
    ("junior", "Junior (Year 3)"),
    ("senior", "Senior (Year 4)"),
]

SUBJECT_STATUS_CHOICES = [
    ("active", "Active"),
    ("inactive", "Inactive"),
    ("pending", "Pending Approval"),
]

class Subject(models.Model):
    name = models.CharField(max_length=200)
    code = models.CharField(max_length=20, unique=True)
    program = models.ForeignKey(
        "programs.Program",
        on_delete=models.CASCADE,
        related_name="subjects"
    )
    department = models.ForeignKey(
        "departments.Department",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="subjects"
    )
    description = models.TextField(blank=True)
    status = models.CharField(max_length=20, choices=SUBJECT_STATUS_CHOICES, default="active")
    credit_hours = models.PositiveIntegerField(default=3)
    semester_offered = models.PositiveIntegerField()
    is_core = models.BooleanField(default=True)
    prerequisites = models.ManyToManyField(
        "self",
        blank=True,
        symmetrical=False,
        help_text="Prequisite subjects"
    )
    learning_objectives = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Subject"
        verbose_name_plural = "Subjects"
        ordering = ["name", "program"]

    def __str__(self):
        return f"{self.name} ({self.program})"
