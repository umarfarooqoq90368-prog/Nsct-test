from django.test import TestCase
from django.contrib.auth import get_user_model
from universities.models import University

User = get_user_model()


class UniversityModelTest(TestCase):
    """Tests for University model."""

    def setUp(self):
        self.university = University.objects.create(
            name='Test University',
            short_name='TU',
            type='public',
            classification='state',
            established_year=2000,
            location='City, Province',
            description='A test university for quality assurance.',
            is_active=True,
        )

    def tearDown(self):
        self.university.delete()

    def test_university_creation(self):
        """University can be created with required fields."""
        self.assertIsNotNone(self.university.id)
        self.assertEqual(self.university.name, 'Test University')
        self.assertEqual(self.university.short_name, 'TU')
        self.assertEqual(self.university.type, 'public')
        self.assertEqual(self.university.classification, 'state')
        self.assertEqual(self.university.established_year, 2000)
        self.assertEqual(self.university.location, 'City, Province')
        self.assertEqual(self.university.description, 'A test university for quality assurance.')
        self.assertTrue(self.university.is_active)
        self.assertIsNotNone(self.university.created_at)
        self.assertIsNotNone(self.university.updated_at)

    def test_university_string_representation(self):
        """University string representation works."""
        self.assertEqual(str(self.university), 'Test University')

    def test_university_type_choices(self):
        """University type choices are valid."""
        valid_types = ['public', 'private', 'federal', 'state']
        for t in valid_types:
            univ = University.objects.create(
                name=f'Test {t} University',
                short_name=f'TU{t}',
                type=t,
            )
            self.assertEqual(univ.type, t)
            univ.delete()

    def test_university_classification_choices(self):
        """University classification choices are valid."""
        valid_classifications = ['federal', 'state', 'private', 'deemed']
        for c in valid_classifications:
            univ = University.objects.create(
                name=f'Test {c} University',
                short_name=f'TU{c}',
                classification=c,
            )
            self.assertEqual(univ.classification, c)
            univ.delete()


class UniversityViewTest(TestCase):
    """Tests for University API endpoints."""

    def setUp(self):
        self.university = University.objects.create(
            name='Test University', short_name='TU', type='public')

    def tearDown(self):
        self.university.delete()

    def test_university_list_created(self):
        """University can be created in database."""
        self.assertEqual(University.objects.count(), 1)

    def test_university_is_active_default(self):
        """University is_active defaults to True."""
        univ = University.objects.create(
            name='Default Active University', short_name='DAU', type='public')
        self.assertTrue(univ.is_active)
        univ.delete()