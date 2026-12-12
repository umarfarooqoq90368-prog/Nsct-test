from django.test import TestCase
from django.db import IntegrityError
from universities.models import University
from departments.models import Department


class DepartmentModelTest(TestCase):
    """Tests for Department model."""

    def setUp(self):
        self.university = University.objects.create(
            name='Test University', short_name='TU', type='public')

    def tearDown(self):
        self.university.delete()

    def test_department_creation(self):
        """Department can be created with required fields."""
        department = Department.objects.create(
            name='Computer Science', code='CS', university=self.university)
        self.assertIsNotNone(department.id)
        self.assertEqual(department.name, 'Computer Science')
        self.assertEqual(department.code, 'CS')
        self.assertEqual(department.university, self.university)
        self.assertTrue(department.is_active)
        department.delete()

    def test_department_string_representation(self):
        """Department string representation works."""
        department = Department.objects.create(
            name='Computer Science', code='CS', university=self.university)
        self.assertEqual(str(department), 'Computer Science')
        department.delete()

    def test_department_unique_code(self):
        """Department code must be unique."""
        dept1 = Department.objects.create(
            name='Computer Science', code='CS', university=self.university)
        with self.assertRaises(IntegrityError):
            Department.objects.create(
                name='Another CS', code='CS', university=self.university)
        dept1.delete()

    def test_department_university_relationship(self):
        """Department is related to its university."""
        department = Department.objects.create(
            name='Computer Science', code='CS', university=self.university)
        self.assertEqual(department.university.name, 'Test University')
        self.assertIn(department, self.university.departments.all())
        department.delete()


class DepartmentViewTest(TestCase):
    """Tests for Department API endpoints."""

    def setUp(self):
        self.university = University.objects.create(
            name='Test University', short_name='TU', type='public')
        self.department = Department.objects.create(
            name='Computer Science', code='CS', university=self.university)

    def tearDown(self):
        self.department.delete()
        self.university.delete()

    def test_department_list_created(self):
        """Department can be created in database."""
        self.assertEqual(Department.objects.count(), 1)

    def test_department_is_active_default(self):
        """Department is_active defaults to True."""
        department = Department.objects.create(
            name='Software Engineering', code='SE', university=self.university)
        self.assertTrue(department.is_active)
        department.delete()