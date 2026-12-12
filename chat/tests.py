from django.test import TestCase
from django.contrib.auth import get_user_model
from chat.models import ChatSession, ChatMessage

User = get_user_model()


class ChatSessionModelTest(TestCase):
    """Tests for ChatSession model."""

    def setUp(self):
        self.student = User.objects.create_user(
            username='chatstudent', email='chat@nsct.edu', password='testpass123'
        )

    def tearDown(self):
        self.student.delete()

    def test_chat_session_creation(self):
        """Chat session can be created with required fields."""
        session = ChatSession.objects.create(
            student=self.student,
            title='Test Chat Session',
            subject='Database',
            topic='Normalization',
            program='BS Computer Science',
        )
        self.assertIsNotNone(session.id)
        self.assertEqual(session.title, 'Test Chat Session')
        self.assertEqual(session.student, self.student)
        self.assertEqual(session.subject, 'Database')
        self.assertEqual(session.topic, 'Normalization')
        self.assertEqual(session.program, 'BS Computer Science')
        self.assertTrue(session.is_active)
        self.assertIsNotNone(session.created_at)
        session.delete()

    def test_chat_session_defaults(self):
        """Chat session has correct default values."""
        session = ChatSession.objects.create(
            student=self.student,
        )
        self.assertTrue(session.is_active)
        self.assertEqual(session.title, 'New Chat')
        # Default title is "New Chat", not customized
        self.assertEqual(str(session), f"New Chat - {self.student.get_short_name()}")
        session.delete()

    def test_chat_session_str_representation(self):
        """Chat session string representation works."""
        session = ChatSession.objects.create(
            student=self.student,
            title='My Discussion',
        )
        str_rep = str(session)
        self.assertIn('My Discussion', str_rep)
        self.assertIn(self.student.get_short_name(), str_rep)
        session.delete()


class ChatMessageModelTest(TestCase):
    """Tests for ChatMessage model."""

    def setUp(self):
        self.student = User.objects.create_user(
            username='msghostudent', email='msg@nsct.edu', password='testpass123'
        )
        self.session = ChatSession.objects.create(
            student=self.student,
            title='Test Session',
        )

    def tearDown(self):
        self.student.delete()
        # Session deleted automatically due to CASCADE

    def test_chat_message_creation(self):
        """Chat message can be created with required fields."""
        message = ChatMessage.objects.create(
            session=self.session,
            message_type='user',
            content='Hello, how can you help me with databases?',
        )
        self.assertIsNotNone(message.id)
        self.assertEqual(message.session, self.session)
        self.assertEqual(message.message_type, 'user')
        self.assertEqual(message.content, 'Hello, how can you help me with databases?')
        self.assertTrue(message.metadata == {} or message.metadata is None)
        self.assertIsNotNone(message.created_at)
        # Test get_short_content
        short = message.get_short_content()
        self.assertLessEqual(len(short), 50)
        message.delete()

    def test_chat_message_types(self):
        """Chat message types have correct choices."""
        # User message
        user_msg = ChatMessage.objects.create(
            session=self.session,
            message_type='user',
            content='User message',
        )
        # Django auto-generates get_FOO_display() for choice fields
        self.assertEqual(user_msg.get_message_type_display(), 'User Message')
        user_msg.delete()

        # Assistant message
        assistant_msg = ChatMessage.objects.create(
            session=self.session,
            message_type='assistant',
            content='Assistant message',
        )
        self.assertEqual(assistant_msg.get_message_type_display(), 'Assistant Message')
        assistant_msg.delete()

        # System message
        system_msg = ChatMessage.objects.create(
            session=self.session,
            message_type='system',
            content='System message',
        )
        self.assertEqual(system_msg.get_message_type_display(), 'System Message')
        system_msg.delete()

    def test_chat_message_str_representation(self):
        """Chat message string representation works."""
        message = ChatMessage.objects.create(
            session=self.session,
            message_type='user',
            content='This is a very long message content that should be truncated in the short representation',
        )
        str_rep = str(message)
        self.assertIn('...', str_rep)
        self.assertIn('User Message', str_rep)
        message.delete()