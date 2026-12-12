from django.db import models
from django.conf import settings

class Department(models.Model):
    name = models.CharField(max_length=100)
    code = models.CharField(max_length=20, unique=True)
    university = models.ForeignKey(
        "universities.University",
        on_delete=models.CASCADE,
        related_name="departments"
    )
    description = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Department"
        verbose_name_plural = "Departments"
        ordering = ["name"]

    def __str__(self):
        return self.name

class Faculty(models.Model):
    department = models.ForeignKey(
        "Department",
        on_delete=models.CASCADE,
        related_name="faculty"
    )
    name = models.CharField(max_length=100)
    designation = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    phone = models.CharField(max_length=20, blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Faculty"
        verbose_name_plural = "Faculty"
        ordering = ["name"]

    def __str__(self):
        return f"{self.name} - {self.designation}"
