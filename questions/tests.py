from django.test import TestCase
from django.contrib.auth import get_user_model
from questions.models import Question, QuestionOption
from subjects.models import Subject
from departments.models import Department
from universities.models import University
from programs.models import Program

User = get_user_model()


class QuestionOptionModelTest(TestCase):
    """Tests for QuestionOption model."""

    def setUp(self):
        # Create hierarchical objects: University -> Department -> Program -> Subject -> Question
        self.university = University.objects.create(
            name='Test University', short_name='TU', type='public')
        self.department = Department.objects.create(
            name='Computer Science', code='CS', university=self.university)
        self.program = Program.objects.create(
            major='cs', degree_type='bscs', degree_level='undergrad',
            name='BS Computer Science', short_name='BSc CS')
        self.subject = Subject.objects.create(
            name='Database Systems', code='DB',
            program=self.program, department=self.department,
            semester_offered=1)
        self.question = Question.objects.create(
            subject=self.subject,
            difficulty='easy',
            cognitive_level='understand',
            question_text='What is DB normalization?',
            option_a='A. 1NF',
            option_b='B. 2NF',
            option_c='C. 3NF',
            option_d='D. 4NF',
            correct_answer='A',
            explanation='Normalization organizes data')
        # Create QuestionOption objects
        self.option_a = QuestionOption.objects.create(
            question=self.question, text='A. 1NF', is_correct=True, order=1,
            explanation='1NF explains atomic values')
        self.option_b = QuestionOption.objects.create(
            question=self.question, text='B. 2NF', is_correct=False, order=2,
            explanation='2NF addresses partial dependencies')
        self.option_c = QuestionOption.objects.create(
            question=self.question, text='C. 3NF', is_correct=False, order=3,
            explanation='3NF removes transitive dependencies')
        self.option_d = QuestionOption.objects.create(
            question=self.question, text='D. 4NF', is_correct=False, order=4,
            explanation='4NF addresses multi-valued dependencies')

    def tearDown(self):
        self.option_d.delete()
        self.option_c.delete()
        self.option_b.delete()
        self.option_a.delete()
        self.question.delete()
        self.subject.delete()
        self.program.delete()
        self.department.delete()
        self.university.delete()

    def test_question_option_creation(self):
        """Question option can be created with required fields."""
        option = QuestionOption.objects.create(
            question=self.question,
            text='A. First Normal Form',
            is_correct=True,
            order=1,
            explanation='1NF explains atomic values',
            feedback_for_incorrect='Think about row values',
        )
        self.assertIsNotNone(option.id)
        self.assertEqual(option.question, self.question)
        self.assertEqual(option.text, 'A. First Normal Form')
        self.assertTrue(option.is_correct)
        self.assertEqual(option.order, 1)
        self.assertEqual(str(option), 'A. First Normal Form...')
        option.delete()


class QuestionModelTest(TestCase):
    """Tests for Question model."""

    def setUp(self):
        # Create hierarchical objects: University -> Department -> Program -> Subject -> Question
        self.university = University.objects.create(
            name='Test University', short_name='TU', type='public')
        self.department = Department.objects.create(
            name='Computer Science', code='CS', university=self.university)
        self.program = Program.objects.create(
            major='cs', degree_type='bscs', degree_level='undergrad',
            name='BS Computer Science', short_name='BSc CS')
        self.subject = Subject.objects.create(
            name='Database Systems', code='DB',
            program=self.program, department=self.department,
            semester_offered=1)
        self.question = Question.objects.create(
            subject=self.subject,
            difficulty='easy',
            cognitive_level='understand',
            question_text='What is DB normalization?',
            option_a='A. 1NF',
            option_b='B. 2NF',
            option_c='C. 3NF',
            option_d='D. 4NF',
            correct_answer='A',
            explanation='Normalization organizes data')
        # Create QuestionOption objects
        self.option_a = QuestionOption.objects.create(
            question=self.question, text='A. 1NF', is_correct=True, order=1,
            explanation='1NF explains atomic values')
        self.option_b = QuestionOption.objects.create(
            question=self.question, text='B. 2NF', is_correct=False, order=2,
            explanation='2NF addresses partial dependencies')
        self.option_c = QuestionOption.objects.create(
            question=self.question, text='C. 3NF', is_correct=False, order=3,
            explanation='3NF removes transitive dependencies')
        self.option_d = QuestionOption.objects.create(
            question=self.question, text='D. 4NF', is_correct=False, order=4,
            explanation='4NF addresses multi-valued dependencies')

    def tearDown(self):
        self.option_d.delete()
        self.option_c.delete()
        self.option_b.delete()
        self.option_a.delete()
        self.question.delete()
        self.subject.delete()
        self.program.delete()
        self.department.delete()
        self.university.delete()

    def test_question_creation(self):
        """Question can be created with required fields."""
        self.assertIsNotNone(self.question.id)
        self.assertEqual(self.question.difficulty, 'easy')
        self.assertEqual(self.question.cognitive_level, 'understand')
        self.assertEqual(self.question.question_text, 'What is DB normalization?')
        self.assertEqual(self.question.correct_answer, 'A')
        self.assertEqual(self.question.options_count, 4)
        self.assertTrue(self.question.is_correct_set)
        self.assertEqual(str(self.question), 'Q: What is DB normalization?...')

    def test_question_difficulty_choices(self):
        """Question difficulty choices are valid."""
        valid_choices = ['easy', 'medium', 'hard']
        for choice in valid_choices:
            question = Question.objects.create(
                subject=self.subject,
                difficulty=choice,
                cognitive_level='understand',
                question_text=f'Test {choice} question',
                option_a='A',
                option_b='B',
                option_c='C',
                option_d='D',
                correct_answer='A',
            )
            # Create options for the new question
            QuestionOption.objects.create(
                question=question, text='A', is_correct=True, order=1)
            QuestionOption.objects.create(
                question=question, text='B', is_correct=False, order=2)
            QuestionOption.objects.create(
                question=question, text='C', is_correct=False, order=3)
            QuestionOption.objects.create(
                question=question, text='D', is_correct=False, order=4)
            self.assertEqual(question.difficulty, choice)
            question.delete()

    def test_question_cognitive_level_choices(self):
        """Question cognitive level choices are valid."""
        valid_choices = ['understand', 'apply', 'analyze', 'evaluate']
        for choice in valid_choices:
            question = Question.objects.create(
                subject=self.subject,
                difficulty='easy',
                cognitive_level=choice,
                question_text=f'Test {choice} question',
                option_a='A',
                option_b='B',
                option_c='C',
                option_d='D',
                correct_answer='A',
            )
            # Create options for the new question
            QuestionOption.objects.create(
                question=question, text='A', is_correct=True, order=1)
            QuestionOption.objects.create(
                question=question, text='B', is_correct=False, order=2)
            QuestionOption.objects.create(
                question=question, text='C', is_correct=False, order=3)
            QuestionOption.objects.create(
                question=question, text='D', is_correct=False, order=4)
            self.assertEqual(question.cognitive_level, choice)
            question.delete()


class QuestionStatusTest(TestCase):
    """Tests for Question status and approval."""

    def setUp(self):
        # Create hierarchical objects: University -> Department -> Program -> Subject -> Question
        self.university = University.objects.create(
            name='Test University', short_name='TU', type='public')
        self.department = Department.objects.create(
            name='Computer Science', code='CS', university=self.university)
        self.program = Program.objects.create(
            major='cs', degree_type='bscs', degree_level='undergrad',
            name='BS Computer Science', short_name='BSc CS')
        self.subject = Subject.objects.create(
            name='Database Systems', code='DB',
            program=self.program, department=self.department,
            semester_offered=1)
        self.question = Question.objects.create(
            subject=self.subject,
            difficulty='easy',
            cognitive_level='understand',
            question_text='What is DB normalization?',
            option_a='A. 1NF',
            option_b='B. 2NF',
            option_c='C. 3NF',
            option_d='D. 4NF',
            correct_answer='A',
            explanation='Normalization organizes data')
        # Create QuestionOption objects
        self.option_a = QuestionOption.objects.create(
            question=self.question, text='A. 1NF', is_correct=True, order=1,
            explanation='1NF explains atomic values')
        self.option_b = QuestionOption.objects.create(
            question=self.question, text='B. 2NF', is_correct=False, order=2,
            explanation='2NF addresses partial dependencies')
        self.option_c = QuestionOption.objects.create(
            question=self.question, text='C. 3NF', is_correct=False, order=3,
            explanation='3NF removes transitive dependencies')
        self.option_d = QuestionOption.objects.create(
            question=self.question, text='D. 4NF', is_correct=False, order=4,
            explanation='4NF addresses multi-valued dependencies')

    def tearDown(self):
        self.option_d.delete()
        self.option_c.delete()
        self.option_b.delete()
        self.option_a.delete()
        self.question.delete()
        self.subject.delete()
        self.program.delete()
        self.department.delete()
        self.university.delete()

    def test_question_status_default(self):
        """Question defaults to pending status."""
        self.assertEqual(self.question.status, 'pending')

    def test_question_approval(self):
        """Question can be approved."""
        self.question.is_approved = True
        self.question.save()
        self.assertTrue(self.question.is_approved)

    def test_question_graduate_attribute(self):
        """Question graduate attribute is stored."""
        self.question.subject_graduate_attribute = 'Critical Thinking'
        self.question.save()
        self.assertEqual(
            self.question.subject_graduate_attribute, 'Critical Thinking'
        )