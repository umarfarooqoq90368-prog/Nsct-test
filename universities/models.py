from django.db import models
from django.conf import settings

UNIVERSITY_TYPE_CHOICES = [
    ("public", "Public University"),
    ("private", "Private University"),
    ("federal", "Federal University"),
    ("state", "State University"),
]

CLASSIFICATION_CHOICES = [
    ("federal", "Federal"),
    ("state", "State"),
    ("private", "Private"),
    ("deemed", "Deemed University"),
]

class University(models.Model):
    name = models.CharField(max_length=200)
    short_name = models.CharField(max_length=50, unique=True)
    type = models.CharField(max_length=20, choices=UNIVERSITY_TYPE_CHOICES, default="public")
    classification = models.CharField(max_length=20, choices=CLASSIFICATION_CHOICES, default="state")
    established_year = models.PositiveIntegerField(null=True, blank=True)
    location = models.CharField(max_length=200, help_text="City, Province")
    website = models.URLField(blank=True)
    description = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "University"
        verbose_name_plural = "Universities"
        ordering = ["name"]

    def __str__(self):
        return self.name
