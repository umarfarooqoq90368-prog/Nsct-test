from django.test import TestCase
from django.db import IntegrityError
from users.models import User
from universities.models import University
from departments.models import Department
from programs.models import Program
from subjects.models import Subject
from syllabus.models import SyllabusSectionI, SyllabusSectionII, Topic, Subtopic, SyllabusUpload


class SyllabusSectionITest(TestCase):
    """Tests for SyllabusSectionI model."""

    def setUp(self):
        self.university = University.objects.create(
            name='Test University', short_name='TU', type='public')

    def tearDown(self):
        self.university.delete()

    def test_syllabus_section_i_creation(self):
        """Section I can be created with required fields."""
        section = SyllabusSectionI.objects.create(
            course='programming_fundamentals',
            course_name='Programming Fundamentals',
            course_code='CS101',
            weight_percentage=10.0,
            section='section_i',
        )
        self.assertIsNotNone(section.id)
        self.assertEqual(section.course, 'programming_fundamentals')
        self.assertEqual(section.course_name, 'Programming Fundamentals')
        self.assertEqual(section.get_section_display(), 'Section I: Computing Core')
        self.assertTrue(section.is_active)
        section.delete()

    def test_syllabus_section_i_string_representation(self):
        """Section I string representation works."""
        section = SyllabusSectionI.objects.create(
            course='database_systems',
            course_name='Database Systems',
            course_code='CS201',
            weight_percentage=15.0,
            section='section_i',
        )
        expected = 'Database Systems - Section I: Computing Core'
        self.assertEqual(str(section), expected)
        section.delete()

    def test_syllabus_section_i_default_section(self):
        """Section defaults to section_i."""
        section = SyllabusSectionI.objects.create(
            course='artificial_intelligence',
            course_name='Artificial Intelligence',
            course_code='CS301',
        )
        self.assertEqual(section.section, 'section_i')
        section.delete()

    def test_syllabus_section_i_course_choices(self):
        """Course must be from valid choices."""
        section = SyllabusSectionI.objects.create(
            course='object_oriented_programming',
            course_name='Object Oriented Programming',
            course_code='CS250',
            weight_percentage=12.5,
            section='section_i',
        )
        self.assertEqual(section.course, 'object_oriented_programming')
        section.delete()


class SyllabusSectionIIITest(TestCase):
    """Tests for SyllabusSectionII model."""

    def setUp(self):
        self.university = University.objects.create(
            name='Test University', short_name='TU', type='public')
        self.program = Program.objects.create(
            name='BS Computer Science', short_name='BSCS', degree_type='bscs')

    def tearDown(self):
        self.university.delete()

    def test_syllabus_section_ii_creation(self):
        """Section II can be created with required fields."""
        section = SyllabusSectionII.objects.create(
            program='bs_cs',
            subject_name='Database Systems',
            subject_code='CS201',
            weight_percentage=8.33,
            section='section_ii',
        )
        self.assertIsNotNone(section.id)
        self.assertEqual(section.program, 'bs_cs')
        self.assertEqual(section.get_section_display(), 'Section II: Domain Core')
        self.assertTrue(section.is_active)
        section.delete()

    def test_syllabus_section_ii_string_representation(self):
        """Section II string representation works."""
        section = SyllabusSectionII.objects.create(
            program='bs_ai',
            subject_name='Artificial Intelligence',
            subject_code='CS301',
            weight_percentage=10.0,
        )
        expected = 'Artificial Intelligence - bs_ai'
        self.assertEqual(str(section), expected)
        section.delete()

    def test_syllabus_section_ii_default_section(self):
        """Section defaults to section_ii."""
        section = SyllabusSectionII.objects.create(
            program='bs_ds',
            subject_name='Data Science',
            subject_code='DS201',
        )
        self.assertEqual(section.section, 'section_ii')
        section.delete()

    def test_syllabus_section_ii_program_choices(self):
        """Program must be from valid choices."""
        section = SyllabusSectionII.objects.create(
            program='bs_se',
            subject_name='Software Engineering',
            subject_code='SE201',
            weight_percentage=9.0,
        )
        self.assertEqual(section.program, 'bs_se')
        section.delete()


class TopicTest(TestCase):
    """Tests for Topic model."""

    def setUp(self):
        self.university = University.objects.create(
            name='Test University', short_name='TU', type='public')
        self.program = Program.objects.create(
            name='BS Computer Science', short_name='BSCS', degree_type='bscs')
        self.subject = Subject.objects.create(
            name='Database Systems', code='CS201', program=self.program,
            department=None, semester_offered=1)

    def tearDown(self):
        self.subject.delete()
        self.program.delete()
        self.university.delete()

    def test_topic_creation(self):
        """Topic can be created with required fields."""
        topic = Topic.objects.create(
            title='Database Normalization',
            subject=self.subject,
            description='Normalization forms and patterns',
            order_index=1,
            is_core=True,
            learning_objectives='Understand 1NF, 2NF, 3NF',
            estimated_study_time=45,
        )
        self.assertIsNotNone(topic.id)
        self.assertEqual(topic.title, 'Database Normalization')
        self.assertEqual(topic.subject, self.subject)
        self.assertTrue(topic.is_core)
        self.assertEqual(topic.order_index, 1)
        self.assertEqual(topic.estimated_study_time, 45)
        topic.delete()

    def test_topic_string_representation(self):
        """Topic string representation works."""
        topic = Topic.objects.create(
            title='Query Optimization',
            subject=self.subject,
        )
        self.assertEqual(str(topic), 'Query Optimization')
        topic.delete()

    def test_topic_defaults(self):
        """Topic default values work correctly."""
        topic = Topic.objects.create(
            title='Advanced Indexing',
            subject=self.subject,
            is_core=False,
            estimated_study_time=30,
        )
        self.assertFalse(topic.is_core)
        self.assertEqual(topic.estimated_study_time, 30)
        topic.delete()

    def test_topic_order_index(self):
        """Topic order_index is preserved."""
        topic1 = Topic.objects.create(
            title='Basic SQL',
            subject=self.subject,
            order_index=1,
        )
        topic2 = Topic.objects.create(
            title='Advanced SQL',
            subject=self.subject,
            order_index=2,
        )
        topics = Topic.objects.filter(subject=self.subject).order_by('order_index')
        self.assertEqual(topics.count(), 2)
        self.assertEqual(str(topics[0]), 'Basic SQL')
        self.assertEqual(str(topics[1]), 'Advanced SQL')
        topic1.delete()
        topic2.delete()


class SubtopicTest(TestCase):
    """Tests for Subtopic model."""

    def setUp(self):
        self.university = University.objects.create(
            name='Test University', short_name='TU', type='public')
        self.program = Program.objects.create(
            name='BS Computer Science', short_name='BSCS', degree_type='bscs')
        self.subject = Subject.objects.create(
            name='Database Systems', code='CS201', program=self.program,
            department=None, semester_offered=1)
        self.topic = Topic.objects.create(
            title='Database Normalization',
            subject=self.subject,
            order_index=1,
        )

    def tearDown(self):
        self.topic.delete()
        self.subject.delete()
        self.program.delete()
        self.university.delete()

    def test_subtopic_creation(self):
        """Subtopic can be created with required fields."""
        subtopic = Subtopic.objects.create(
            title='1NF Definition',
            topic=self.topic,
            description='First Normal Form rules',
            order_index=1,
            is_core=True,
            learning_objectives='Understand atomicity',
        )
        self.assertIsNotNone(subtopic.id)
        self.assertEqual(subtopic.title, '1NF Definition')
        self.assertEqual(subtopic.topic, self.topic)
        self.assertTrue(subtopic.is_core)
        self.assertEqual(subtopic.order_index, 1)
        subtopic.delete()

    def test_subtopic_string_representation(self):
        """Subtopic string representation works."""
        subtopic = Subtopic.objects.create(
            title='2NF Anomalies',
            topic=self.topic,
        )
        expected = '2NF Anomalies (Database Normalization)'
        self.assertEqual(str(subtopic), expected)
        subtopic.delete()

    def test_subtopic_defaults(self):
        """Subtopic default values work correctly."""
        subtopic = Subtopic.objects.create(
            title='3NF Benefits',
            topic=self.topic,
            is_core=False,
            learning_objectives='Understand transitive dependencies',
        )
        self.assertFalse(subtopic.is_core)
        # The __str__ returns f"{self.title} ({self.topic})"
        self.assertEqual(str(subtopic), '3NF Benefits (Database Normalization)')
        subtopic.delete()

    def test_subtopic_order_index(self):
        """Subtopic order_index is preserved."""
        subtopic1 = Subtopic.objects.create(
            title='First Subtopic',
            topic=self.topic,
            order_index=1,
        )
        subtopic2 = Subtopic.objects.create(
            title='Second Subtopic',
            topic=self.topic,
            order_index=2,
        )
        subtopics = Subtopic.objects.filter(topic=self.topic).order_by('order_index')
        self.assertEqual(subtopics.count(), 2)
        self.assertEqual(str(subtopics[0]), 'First Subtopic (Database Normalization)')
        self.assertEqual(str(subtopics[1]), 'Second Subtopic (Database Normalization)')
        subtopic1.delete()
        subtopic2.delete()


class SyllabusUploadTest(TestCase):
    """Tests for SyllabusUpload model."""

    def setUp(self):
        self.university = University.objects.create(
            name='Test University', short_name='TU', type='public')
        self.program = Program.objects.create(
            name='BS Computer Science', short_name='BSCS', degree_type='bscs')
        self.subject = Subject.objects.create(
            name='Database Systems', code='CS201', program=self.program,
            department=None, semester_offered=1)
        self.user = User.objects.create(
            username='testuser',
            email='testuser@nsct.edu',
            role='student',
        )

    def tearDown(self):
        self.user.delete()
        self.subject.delete()
        self.program.delete()
        self.university.delete()

    def test_syllabus_upload_creation(self):
        """Syllabus upload can be created with required fields."""
        upload = SyllabusUpload.objects.create(
            title='Database Syllabus Section I',
            pdf_file='syllabus_pdfs/db_syllabus.pdf',
            uploaded_by=self.user,
            subject=self.subject,
            program='bs_cs',
            section='section_i',
        )
        self.assertIsNotNone(upload.id)
        self.assertEqual(upload.title, 'Database Syllabus Section I')
        self.assertEqual(upload.program, 'bs_cs')
        self.assertEqual(upload.section, 'section_i')
        self.assertEqual(upload.extraction_status, 'pending')
        self.assertEqual(upload.subject, self.subject)
        self.assertEqual(upload.uploaded_by, self.user)
        upload.delete()

    def test_syllabus_upload_string_representation(self):
        """Syllabus upload string representation works."""
        upload = SyllabusUpload.objects.create(
            title='Artificial Intelligence Syllabus',
            pdf_file='syllabus_pdfs/ai_syllabus.pdf',
            uploaded_by=self.user,
        )
        self.assertEqual(str(upload), 'Artificial Intelligence Syllabus')
        upload.delete()

    def test_syllabus_upload_default_extraction_status(self):
        """Extraction status defaults to pending."""
        upload = SyllabusUpload.objects.create(
            title='Test Syllabus',
            pdf_file='syllabus_pdfs/test.pdf',
            uploaded_by=self.user,
        )
        self.assertEqual(upload.extraction_status, 'pending')
        upload.delete()

    def test_syllabus_upload_subject_relationship(self):
        """Syllabus upload is related to its subject."""
        upload = SyllabusUpload.objects.create(
            title='CS Syllabus',
            pdf_file='syllabus_pdfs/cs.pdf',
            uploaded_by=self.user,
            subject=self.subject,
            program='bs_cs',
            section='section_i',
        )
        self.assertIn(upload, self.subject.uploads.all())
        upload.delete()