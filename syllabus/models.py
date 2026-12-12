from django.db import models
from django.conf import settings

COURSE_CHOICES = [
    ("programming_fundamentals", "Programming Fundamentals"),
    ("object_oriented_programming", "Object Oriented Programming"),
    ("database_systems", "Database Systems"),
    ("data_structures", "Data Structures"),
    ("information_security", "Information Security"),
    ("artificial_intelligence", "Artificial Intelligence"),
    ("computer_networks", "Computer Networks"),
    ("software_engineering", "Software Engineering"),
    ("operating_systems", "Operating Systems"),
    ("analysis_of_algorithms", "Analysis of Algorithms"),
]

SECTION_CHOICES = [
    ("section_i", "Section I: Computing Core"),
    ("section_ii", "Section II: Domain Core"),
]

CLASS_SUBJECT_CHOICES = [
    ("bs_cs", "BS Computer Science"),
    ("bs_se", "BS Software Engineering"),
    ("bs_ai", "BS Artificial Intelligence"),
    ("bs_ds", "BS Data Science"),
    ("bs_cs_security", "BS Cyber Security"),
    ("bs_bio", "BS Bioinformatics"),
    ("bs_is", "BS Information Systems"),
    ("bs_mg", "BS Multimedia and Gaming"),
    ("bs_it", "BS Information Technology"),
    ("bs_ce", "BS Computer Engineering"),
]

class SyllabusSectionI(models.Model):
    course = models.CharField(max_length=50, choices=COURSE_CHOICES)
    course_name = models.CharField(max_length=200)
    course_code = models.CharField(max_length=20)
    weight_percentage = models.DecimalField(max_digits=5, decimal_places=2, default=10.0)
    section = models.CharField(max_length=20, choices=SECTION_CHOICES, default="section_i")
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Section I Syllabus"
        verbose_name_plural = "Section I Syllabi"
        ordering = ["course_name"]

    def __str__(self):
        return f"{self.course_name} - {self.get_section_display()}"

class SyllabusSectionII(models.Model):
    program = models.CharField(max_length=20, choices=CLASS_SUBJECT_CHOICES)
    subject_name = models.CharField(max_length=200)
    subject_code = models.CharField(max_length=20)
    weight_percentage = models.DecimalField(max_digits=5, decimal_places=2, default=8.33)
    section = models.CharField(max_length=20, choices=SECTION_CHOICES, default="section_ii")
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Section II Syllabus"
        verbose_name_plural = "Section II Syllabi"
        ordering = ["subject_name"]

    def __str__(self):
        return f"{self.subject_name} - {self.program}"

class Topic(models.Model):
    title = models.CharField(max_length=200)
    subject = models.ForeignKey(
        "subjects.Subject",
        on_delete=models.CASCADE,
        related_name="topics"
    )
    description = models.TextField(blank=True)
    order_index = models.PositiveIntegerField(default=0)
    is_core = models.BooleanField(default=True)
    learning_objectives = models.TextField(blank=True)
    estimated_study_time = models.PositiveIntegerField(
        help_text="Minutes",
        default=30
    )
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Topic"
        verbose_name_plural = "Topics"
        ordering = ["subject", "order_index"]

    def __str__(self):
        return self.title

class Subtopic(models.Model):
    title = models.CharField(max_length=200)
    topic = models.ForeignKey(
        "Topic",
        on_delete=models.CASCADE,
        related_name="subtopics"
    )
    description = models.TextField(blank=True)
    order_index = models.PositiveIntegerField(default=0)
    is_core = models.BooleanField(default=True)
    learning_objectives = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Subtopic"
        verbose_name_plural = "Subtopics"
        ordering = ["topic", "order_index"]

    def __str__(self):
        return f"{self.title} ({self.topic})"

class SyllabusUpload(models.Model):
    title = models.CharField(max_length=200)
    pdf_file = models.FileField(
        upload_to="syllabus_pdfs/")
    uploaded_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name="syllabus_uploads"
    )
    subject = models.ForeignKey(
        "subjects.Subject",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="uploads"
    )
    program = models.CharField(
        max_length=20, choices=CLASS_SUBJECT_CHOICES
    )
    section = models.CharField(max_length=20, choices=SECTION_CHOICES)
    extracted_topics = models.JSONField(default=dict, blank=True)
    extraction_status = models.CharField(
        max_length=20, default="pending"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Syllabus Upload"
        verbose_name_plural = "Syllabus Uploads"
        ordering = ["-created_at"]

    def __str__(self):
        return self.title
