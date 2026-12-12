from django.test import TestCase
from django.contrib.auth import get_user_model
from analytics.models import StudentResult, TopicPerformance, SubjectPerformance, PerformanceRecommendation
from exams.models import Examination

User = get_user_model()


class StudentResultModelTest(TestCase):
    """Tests for StudentResult model."""

    def setUp(self):
        # Create a student user
        self.student = User.objects.create_user(
            username='resultstudent', email='result@nsct.edu', password='testpass123'
        )
        self.exam = Examination.objects.create(
            student=self.student,
            exam_type='mock',
            part='part_a',
            status='completed',
            start_time='2027-01-15T09:00:00Z',
            end_time='2027-01-15T10:00:00Z',
            time_limit_minutes=60,
            total_marks=100,
            correct_answers=45,
            score=45.50,
        )

    def tearDown(self):
        self.student.delete()
        # Exam deleted automatically due to CASCADE (actually no, Exam has CASCADE on student, but student has CASCADE on user... let's just delete manually)

    def test_student_result_creation(self):
        """Student result can be created with required fields."""
        result = StudentResult.objects.create(
            student=self.student,
            examination=self.exam,
            part_a_score=35.50,
            part_b_score=10.00,
            total_score=45.50,
            max_possible_score=100,
            percentage=45.50,
            grade='C',
        )
        self.assertIsNotNone(result.id)
        self.assertEqual(result.student, self.student)
        self.assertEqual(result.examination, self.exam)
        self.assertEqual(result.part_a_score, 35.50)
        self.assertEqual(result.part_b_score, 10.00)
        self.assertEqual(result.total_score, 45.50)
        self.assertEqual(result.max_possible_score, 100)
        self.assertEqual(result.percentage, 45.50)
        self.assertEqual(result.grade, 'C')
        # Check string representation - the model returns max_possible_score as 100.0 (Decimal)
        self.assertIn('45.5/100', str(result))
        result.delete()

    def test_student_result_performance_category(self):
        """Student result performance category is computed correctly."""
        # Distinguished (>= 80%)
        dist_result = StudentResult.objects.create(
            student=self.student,
            examination=self.exam,
            total_score=85.00,
            max_possible_score=100,
            percentage=85.00,
            grade='A',
        )
        self.assertEqual(dist_result.performance_category, 'Distinguished')
        dist_result.delete()

        # Proficient (>= 65%)
        prof_result = StudentResult.objects.create(
            student=self.student,
            examination=self.exam,
            total_score=70.00,
            max_possible_score=100,
            percentage=70.00,
            grade='B',
        )
        self.assertEqual(prof_result.performance_category, 'Proficient')
        prof_result.delete()

        # Competent (>= 50%)
        comp_result = StudentResult.objects.create(
            student=self.student,
            examination=self.exam,
            total_score=55.00,
            max_possible_score=100,
            percentage=55.00,
            grade='C',
        )
        self.assertEqual(comp_result.performance_category, 'Competent')
        comp_result.delete()

        # Not yet competent (< 50%)
        nyc_result = StudentResult.objects.create(
            student=self.student,
            examination=self.exam,
            total_score=40.00,
            max_possible_score=100,
            percentage=40.00,
            grade='D',
        )
        self.assertEqual(nyc_result.performance_category, 'Not yet competent')
        nyc_result.delete()


class TopicPerformanceModelTest(TestCase):
    """Tests for TopicPerformance model."""

    def setUp(self):
        self.student = User.objects.create_user(
            username='topictest', email='topic@nsct.edu', password='testpass123'
        )
        self.exam = Examination.objects.create(
            student=self.student,
            exam_type='mock',
            part='part_a',
            status='completed',
            start_time='2027-01-15T09:00:00Z',
            end_time='2027-01-15T10:00:00Z',
            time_limit_minutes=60,
        )
        self.result = StudentResult.objects.create(
            student=self.student,
            examination=self.exam,
            total_score=80.00,
            max_possible_score=100,
            percentage=80.00,
            grade='A',
        )

    def tearDown(self):
        self.student.delete()

    def test_topic_performance_creation(self):
        """Topic performance can be created with required fields."""
        topic = TopicPerformance.objects.create(
            result=self.result,
            topic='Database Normalization',
            subject='Database Systems',
            correct_count=15,
            attempted_count=20,
            accuracy=75.00,
            cognitive_level='apply',
            difficulty='medium',
        )
        self.assertIsNotNone(topic.id)
        self.assertEqual(topic.topic, 'Database Normalization')
        self.assertEqual(topic.subject, 'Database Systems')
        self.assertEqual(topic.correct_count, 15)
        self.assertEqual(topic.attempted_count, 20)
        self.assertEqual(topic.accuracy, 75.00)
        self.assertEqual(topic.cognitive_level, 'apply')
        self.assertEqual(topic.difficulty, 'medium')
        self.assertEqual(str(topic), 'Database Normalization - 75.0% accuracy')
        topic.delete()


class SubjectPerformanceModelTest(TestCase):
    """Tests for SubjectPerformance model."""

    def setUp(self):
        self.student = User.objects.create_user(
            username='subjecttest', email='subject@nsct.edu', password='testpass123'
        )
        self.exam = Examination.objects.create(
            student=self.student,
            exam_type='mock',
            part='part_a',
            status='completed',
            start_time='2027-01-15T09:00:00Z',
            end_time='2027-01-15T10:00:00Z',
            time_limit_minutes=60,
        )
        self.result = StudentResult.objects.create(
            student=self.student,
            examination=self.exam,
            total_score=75.00,
            max_possible_score=100,
            percentage=75.00,
            grade='B',
        )

    def tearDown(self):
        self.student.delete()

    def test_subject_performance_creation(self):
        """Subject performance can be created with required fields."""
        subject = SubjectPerformance.objects.create(
            result=self.result,
            subject='Database Systems',
            program='BS Computer Science',
            section='Section A',
            total_questions=50,
            correct_count=40,
            accuracy=80.00,
            section_weight=0.25,
        )
        self.assertIsNotNone(subject.id)
        self.assertEqual(subject.subject, 'Database Systems')
        self.assertEqual(subject.program, 'BS Computer Science')
        self.assertEqual(subject.total_questions, 50)
        self.assertEqual(subject.correct_count, 40)
        self.assertEqual(subject.accuracy, 80.00)
        self.assertEqual(subject.section_weight, 0.25)
        self.assertEqual(str(subject), 'Database Systems - 80.0% accuracy')
        subject.delete()


class PerformanceRecommendationModelTest(TestCase):
    """Tests for PerformanceRecommendation model."""

    def setUp(self):
        self.student = User.objects.create_user(
            username='recstudent', email='rec@nsct.edu', password='testpass123'
        )
        self.exam = Examination.objects.create(
            student=self.student,
            exam_type='mock',
            part='part_a',
            status='completed',
            start_time='2027-01-15T09:00:00Z',
            end_time='2027-01-15T10:00:00Z',
            time_limit_minutes=60,
        )
        self.result = StudentResult.objects.create(
            student=self.student,
            examination=self.exam,
            total_score=50.00,
            max_possible_score=100,
            percentage=50.00,
            grade='C',
        )
        from analytics.models import TopicPerformance
        self.topic = TopicPerformance.objects.create(
            result=self.result,
            topic='Weak Topic',
            subject='Database Systems',
            correct_count=5,
            attempted_count=10,
            accuracy=50.00,
        )

    def tearDown(self):
        self.student.delete()

    def test_performance_recommendation_creation(self):
        """Performance recommendation can be created with required fields."""
        recommendation = PerformanceRecommendation.objects.create(
            student=self.student,
            title='Improve Database Skills',
            description='Focus on normalization and indexing techniques',
            recommendation_type='topic_weakness',
        )
        self.assertIsNotNone(recommendation.id)
        self.assertEqual(recommendation.title, 'Improve Database Skills')
        self.assertEqual(recommendation.recommendation_type, 'topic_weakness')
        self.assertFalse(recommendation.is_actioned)
        recommendation.delete()