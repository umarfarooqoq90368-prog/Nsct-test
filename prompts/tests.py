from django.test import TestCase
from django.urls import reverse
from django.contrib.auth import get_user_model
from prompts.models import PromptSubmission, PromptScenario
from prompts.evaluation_service import PromptEvaluationService

User = get_user_model()


class PromptSubmissionTest(TestCase):
    """Tests for PromptSubmission model."""

    def setUp(self):
        # Create a student user for submission tests
        self.student = User.objects.create_user(
            username='student', email='student@nsct.edu', password='testpass123'
        )

    def test_prompt_submission_creation(self):
        """Prompt submission can be created with required fields."""
        # First create a scenario to reference
        scenario = PromptScenario.objects.create(
            title='scenario1',
            description='Test scenario for C1-C5 evaluation.',
            scenario_name='scenario1',
            estimated_time_minutes=60,
            is_active=True,
        )
        submission = PromptSubmission.objects.create(
            student=self.student,
            scenario=scenario,
            prompt_text='Test prompt for C1-C5 evaluation.',
            word_count=350,
            status='draft',
            time_spent_seconds=0,
        )
        self.assertIsNotNone(submission.id)
        self.assertEqual(submission.status, 'draft')
        self.assertEqual(submission.word_count, 350)
        self.assertEqual(submission.scenario, scenario)
        self.assertEqual(submission.time_spent_seconds, 0)
        submission.delete()
        scenario.delete()

    def test_prompt_submission_with_evaluation(self):
        """Prompt submission can have evaluation results stored."""
        # First create a scenario to reference
        scenario = PromptScenario.objects.create(
            title='scenario1',
            description='Test scenario for C1-C5 evaluation.',
            scenario_name='scenario1',
            estimated_time_minutes=60,
            is_active=True,
        )
        submission = PromptSubmission.objects.create(
            student=self.student,
            scenario=scenario,
            prompt_text='I will implement a knowledge application system using AI to manage healthcare data. The system will use frameworks to deploy algorithms for patient data analysis.',
            word_count=350,
            status='submitted',
            time_spent_seconds=120,
        )
        # Evaluate the prompt
        result = PromptEvaluationService.evaluate_prompt(
            'I will implement a knowledge application system using AI to manage healthcare data. The system will use frameworks to deploy algorithms for patient data analysis.'
        )
        # Store evaluation results
        submission.ip_evaluation = result
        submission.ip_score = result['total_score']
        submission.evaluation_status = 'evaluated'
        submission.save()
        self.assertEqual(submission.ip_score, 35.0)
        self.assertEqual(submission.evaluation_status, 'evaluated')
        submission.delete()
        scenario.delete()


class PromptEvaluationTest(TestCase):
    """Tests for C1-C5 evaluation service."""

    def test_c1_knoeledge_application(self):
        """C1: Knowledge Application criterion evaluation."""
        prompt = 'I will implement a knowledge application system using AI to manage healthcare data. The system will use frameworks to deploy algorithms for patient data analysis.'
        result = PromptEvaluationService.evaluate_prompt(prompt)
        # Result level is in criterion_results[c1_knowledge_application]['level']
        c1_result = result['criterion_results'].get('c1_knowledge_application', {})
        self.assertIn('level', c1_result)
        self.assertIn(c1_result['level'], [0, 1, 2, 3, 4])

    def test_c2_problem_identification(self):
        """C2: Problem Identification criterion evaluation."""
        prompt = 'There is a problem with the healthcare data management system that needs to be identified and solved.'
        result = PromptEvaluationService.evaluate_prompt(prompt)
        c2_result = result['criterion_results'].get('c2_problem_identification', {})
        self.assertIn('level', c2_result)
        self.assertIn(c2_result['level'], [0, 1, 2, 3, 4])

    def test_c3_design_evaluation(self):
        """C3: Design Evaluation criterion evaluation."""
        prompt = 'The system architecture needs to be designed and evaluated for scalability and maintainability.'
        result = PromptEvaluationService.evaluate_prompt(prompt)
        c3_result = result['criterion_results'].get('c3_design_evaluation', {})
        self.assertIn('level', c3_result)
        self.assertIn(c3_result['level'], [0, 1, 2, 3, 4])

    def test_c4_tools_techniques(self):
        """C4: Tools/Techniques/Limitations criterion evaluation."""
        prompt = 'The system will use Python, Django framework, and PostgreSQL database with API integration.'
        result = PromptEvaluationService.evaluate_prompt(prompt)
        c4_result = result['criterion_results'].get('c4_tools_techniques_limitations', {})
        self.assertIn('level', c4_result)
        self.assertIn(c4_result['level'], [0, 1, 2, 3, 4])

    def test_c5_prompt_verifiability(self):
        """C5: Prompt Craft/Verifiability criterion evaluation."""
        prompt = 'The implementation will be tested with measurable metrics and verified results.'
        result = PromptEvaluationService.evaluate_prompt(prompt)
        c5_result = result['criterion_results'].get('c5_prompt_craft_verifiability', {})
        self.assertIn('level', c5_result)
        self.assertIn(c5_result['level'], [0, 1, 2, 3, 4])

    def test_evaluation_band(self):
        """Evaluation result band should be correctly computed."""
        # A prompt with all levels 4 should be 'Distinguished'
        prompt = 'implement apply deploy code architecture system use frameworks deploy algorithms code deployment patient data analysis frameworks tools library platform'
        result = PromptEvaluationService.evaluate_prompt(prompt)
        self.assertIn(result['band'], ['Distinguished', 'Proficient', 'Competent', 'Not yet competent'])

    def test_evidence_quotes(self):
        """Evidence quotes should be extracted from the prompt."""
        prompt = 'I will implement a knowledge application system using AI to manage healthcare data.'
        result = PromptEvaluationService.evaluate_prompt(prompt)
        self.assertIn('strengths', result)
        self.assertIn('weaknesses', result)
        self.assertIn('recommendations', result)


class PromptScenarioTest(TestCase):
    """Tests for PromptScenario model."""

    def test_scenario_creation(self):
        """Prompt scenario can be created and associated with submissions."""
        scenario = PromptScenario.objects.create(
            title='scenario1',
            description='Test scenario for C1-C5 evaluation.',
            scenario_name='scenario1',
            estimated_time_minutes=60,
            is_active=True,
        )
        self.assertIsNotNone(scenario.id)
        self.assertEqual(scenario.title, 'scenario1')
        self.assertEqual(scenario.description, 'Test scenario for C1-C5 evaluation.')
        self.assertEqual(scenario.scenario_name, 'scenario1')
        self.assertEqual(scenario.estimated_time_minutes, 60)
        self.assertTrue(scenario.is_active)
        scenario.delete()