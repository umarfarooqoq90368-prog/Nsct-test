from django.db import models
from django.conf import settings

CHAT_MESSAGE_TYPE_CHOICES = [
    ("user", "User Message"),
    ("assistant", "Assistant Message"),
    ("system", "System Message"),
]

class ChatSession(models.Model):
    student = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="chat_sessions",
    )
    title = models.CharField(max_length=200, default="New Chat")
    subject = models.CharField(max_length=200, blank=True)
    topic = models.CharField(max_length=200, blank=True)
    program = models.CharField(max_length=100, blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Chat Session"
        verbose_name_plural = "Chat Sessions"
        ordering = ["-updated_at"]

    def __str__(self):
        return self.title + " - " + self.student.get_short_name()

class ChatMessage(models.Model):
    session = models.ForeignKey(
        "ChatSession",
        on_delete=models.CASCADE,
        related_name="messages",
    )
    message_type = models.CharField(max_length=20, choices=CHAT_MESSAGE_TYPE_CHOICES)
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    metadata = models.JSONField(default=dict, blank=True)

    class Meta:
        verbose_name = "Chat Message"
        verbose_name_plural = "Chat Messages"
        ordering = ["created_at"]

    def __str__(self):
        return self.get_short_content() + " (" + self.get_message_type_display() + ")"

    def get_short_content(self):
        if len(self.content) > 50:
            return self.content[:50] + "..."
        return self.content
