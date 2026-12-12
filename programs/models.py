from django.db import models
from django.conf import settings

PROGRAM_TYPE_CHOICES = [
    ("bs", "Bachelor of Science"),
    ("ba", "Bachelor of Arts"),
    ("bscs", "Bachelor of Science in Computer Science"),
    ("bsse", "Bachelor of Science in Software Engineering"),
    ("bsit", "Bachelor of Science in Information Technology"),
]

DEGREE_LEVEL_CHOICES = [
    ("undergrad", "Undergraduate"),
    ("postgrad", "Postgraduate"),
]

MAJOR_CHOICES = [
    ("cs", "Computer Science"),
    ("se", "Software Engineering"),
    ("ai", "Artificial Intelligence"),
    ("ds", "Data Science"),
    ("cy", "Cyber Security"),
    ("bi", "Bioinformatics"),
    ("is", "Information Systems"),
    ("mg", "Multimedia and Gaming"),
    ("it", "Information Technology"),
    ("ce", "Computer Engineering"),
]

class Program(models.Model):
    major = models.CharField(max_length=20, choices=MAJOR_CHOICES)
    degree_type = models.CharField(max_length=10, choices=PROGRAM_TYPE_CHOICES, default="bscs")
    degree_level = models.CharField(max_length=20, choices=DEGREE_LEVEL_CHOICES, default="undergrad")
    name = models.CharField(max_length=200)
    short_name = models.CharField(max_length=50, unique=True)
    description = models.TextField(blank=True)
    duration_years = models.PositiveIntegerField(default=4)
    total_credits = models.PositiveIntegerField(default=130)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Program"
        verbose_name_plural = "Programs"
        ordering = ["major", "name"]

    def __str__(self):
        return f"{self.get_major_display()} - {self.name}"
