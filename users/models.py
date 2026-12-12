from django.db import models
from django.contrib.auth.models import AbstractUser, BaseUserManager


class UserManager(BaseUserManager):
    """Custom user manager for NSCT AI Platform."""

    def _create_user(self, email, password, role, **extra_fields):
        """Create and save a regular user."""
        if not email:
            raise ValueError('The Email address must be set')
        email = self.normalize_email(email)
        user = self.model(email=email, role=role, **extra_fields)
        user.save(using=self._db)
        return user

    def create_user(self, email, password=None, **extra_fields):
        """Create and save a regular user with role='student'."""
        extra_fields.setdefault('role', 'student')
        return self._create_user(email, password, 'student', **extra_fields)

    def create_superuser(self, email, password, **extra_fields):
        """Create and save a super admin user."""
        extra_fields.setdefault('role', 'super_admin')
        if extra_fields.get('role') != 'super_admin':
            raise ValueError('The role for superuser must be super_admin.')
        return self._create_user(email, password, 'super_admin', **extra_fields)


class User(AbstractUser):
    """Custom user model for NSCT AI Platform."""
    student_id = models.CharField(max_length=20, unique=True, null=True, blank=True)
    university = models.CharField(max_length=200, null=True, blank=True)
    department = models.CharField(max_length=100, null=True, blank=True)
    degree_program = models.CharField(max_length=100, null=True, blank=True)
    current_semester = models.PositiveIntegerField(null=True, blank=True)
    graduation_year = models.PositiveIntegerField(null=True, blank=True)
    ROLE_CHOICES = [
        ("super_admin", "Super Admin"),
        ("university_admin", "University Admin"),
        ("student", "Student"),
    ]
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default="student")
    profile_image = models.ImageField(upload_to="profile_images/", null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return "{} ({})".format(self.get_full_name(), self.student_id or self.email)

    def save(self, *args, **kwargs):
        if not self.student_id:
            from django.db.models import Count
            prefix = {
                "super_admin": "NSCT-2027-SA",
                "university_admin": "NSCT-2027-UA",
                "student": "NSCT-2027-SE",
            }.get(self.role, "NSCT-2027-SE")
            last_user = User.objects.filter(
                role=self.role, student_id__startswith=prefix
            ).order_by("-student_id").first()
            if last_user and last_user.student_id:
                last_num = int(last_user.student_id.split("-")[-1])
                new_num = last_num + 1
            else:
                new_num = 1
            self.student_id = "{}-{:05d}".format(prefix, new_num)
        super().save(*args, **kwargs)

    class Meta:
        verbose_name = "User"
        verbose_name_plural = "Users"
        ordering = ["-created_at"]