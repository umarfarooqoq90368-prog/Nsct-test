import datetime

from django.test import TestCase
from django.contrib.auth import get_user_model
from exams.models import Examination
from django.utils import timezone

User = get_user_model()


class ExaminationModelTest(TestCase):
    """Tests for Examination model."""

    def setUp(self):
        # Create a student user
        self.student = User.objects.create_user(
            username='examstudent', email='exam@nsct.edu', password='testpass123'
        )

    def test_examination_creation(self):
        """Examination can be created with required fields."""
        exam = Examination.objects.create(
            student=self.student,
            exam_type='mock',
            part='part_a',
            status='pending',
            start_time='2027-01-15T09:00:00Z',
            end_time='2027-01-15T10:00:00Z',
            time_limit_minutes=60,
        )
        self.assertIsNotNone(exam.id)
        self.assertEqual(exam.exam_type, 'mock')
        self.assertEqual(exam.part, 'part_a')
        self.assertEqual(exam.status, 'pending')
        self.assertEqual(exam.time_limit_minutes, 60)
        self.assertEqual(str(exam), f"Exam {exam.pk} - {exam.student.get_short_name()}")
        exam.delete()

    def test_examination_with_scores(self):
        """Examination can have scores recorded."""
        exam = Examination.objects.create(
            student=self.student,
            exam_type='official',
            part='part_b',
            status='completed',
            start_time='2027-01-15T09:00:00Z',
            end_time='2027-01-15T10:00:00Z',
            time_limit_minutes=90,
            total_marks=100,
            section_i_marks=75,
            section_ii_marks=25,
            attempted_questions=50,
            correct_answers=45,
            score=45.50,
            attempts_remaining=0,
        )
        self.assertEqual(exam.total_marks, 100)
        self.assertEqual(exam.section_i_marks, 75)
        self.assertEqual(exam.section_ii_marks, 25)
        self.assertEqual(exam.attempted_questions, 50)
        self.assertEqual(exam.correct_answers, 45)
        self.assertEqual(exam.score, 45.50)
        self.assertEqual(exam.attempts_remaining, 0)
        exam.delete()

    def test_examination_defaults(self):
        """Examination has correct default values."""
        exam = Examination.objects.create(
            student=self.student,
            exam_type='mock',
            part='part_a',
            status='pending',
            start_time='2027-01-15T09:00:00Z',
            end_time='2027-01-15T10:00:00Z',
            time_limit_minutes=60,
        )
        # Check defaults
        self.assertEqual(exam.attempted_questions, 0)
        self.assertEqual(exam.correct_answers, 0)
        self.assertEqual(exam.score, 0.0)
        self.assertEqual(exam.attempts_remaining, 1)
        self.assertEqual(exam.total_marks, 100)
        exam.delete()

    def test_examination_is_active(self):
        """Examination is_active property works."""
        # Future exam - not active yet
        future_start = timezone.make_aware(
            datetime.datetime(2028, 1, 15, 9, 0, 0), datetime.timezone.utc
        )
        future_exam = Examination.objects.create(
            student=self.student,
            exam_type='mock',
            part='part_a',
            status='pending',
            start_time=future_start,
            end_time=future_start + datetime.timedelta(hours=1),
            time_limit_minutes=60,
        )
        self.assertFalse(future_exam.is_active)
        future_exam.delete()

        # Current/active exam
        now = timezone.now()
        current_exam = Examination.objects.create(
            student=self.student,
            exam_type='mock',
            part='part_a',
            status='in_progress',
            start_time=now - datetime.timedelta(days=1),
            end_time=now + datetime.timedelta(hours=1),
            time_limit_minutes=60,
        )
        self.assertTrue(current_exam.is_active)
        current_exam.delete()

        # Past exam - not active
        past_start = timezone.make_aware(
            datetime.datetime(2020, 1, 15, 9, 0, 0), datetime.timezone.utc
        )
        past_exam = Examination.objects.create(
            student=self.student,
            exam_type='mock',
            part='part_a',
            status='completed',
            start_time=past_start,
            end_time=past_start + datetime.timedelta(hours=1),
            time_limit_minutes=60,
        )
        self.assertFalse(past_exam.is_active)
        past_exam.delete()


class ExaminationTokenTest(TestCase):
    """Tests for Examination token uniqueness."""

    def setUp(self):
        self.student = User.objects.create_user(
            username='tokenstudent', email='token@nsct.edu', password='testpass123'
        )

    def test_token_uniqueness(self):
        """Exam tokens should be unique."""
        token1 = 'token-alpha-001'
        token2 = 'token-beta-002'
        
        exam1 = Examination.objects.create(
            student=self.student,
            exam_type='mock',
            part='part_a',
            status='pending',
            start_time='2027-01-15T09:00:00Z',
            end_time='2027-01-15T10:00:00Z',
            time_limit_minutes=60,
            exam_token=token1,
        )
        exam2 = Examination.objects.create(
            student=self.student,
            exam_type='mock',
            part='part_a',
            status='pending',
            start_time='2027-01-15T09:00:00Z',
            end_time='2027-01-15T10:00:00Z',
            time_limit_minutes=60,
            exam_token=token2,
        )
        # Both should exist with different tokens
        self.assertEqual(exam1.exam_token, token1)
        self.assertEqual(exam2.exam_token, token2)
        exam1.delete()
        exam2.delete()