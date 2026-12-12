from django.contrib import admin
from django.contrib.auth.models import Group
from .models import Question, QuestionOption


# Unregister Group if not needed
try:
    admin.site.unregister(Group)
except:
    pass


# Inline for Question options
class QuestionOptionInline(admin.TabularInline):
    model = QuestionOption
    extra = 4
    min_num = 4
    max_num = 4
    fields = ['text', 'is_correct', 'order', 'explanation', 'feedback_for_incorrect']
    verbose_name = "Option"
    verbose_name_plural = "Options"


# Register QuestionOption standalone
@admin.register(QuestionOption)
class QuestionOptionAdmin(admin.ModelAdmin):
    list_display = ['question', 'text', 'is_correct', 'order']
    list_editable = ['is_correct', 'order']
    raw_id_fields = ['question']
    ordering = ['question', 'order']


# Register Question with inline options
@admin.register(Question)
class QuestionAdmin(admin.ModelAdmin):
    list_display = [
        'question_text_short', 'subject', 'difficulty', 'cognitive_level',
        'status', 'is_approved', 'created_at'
    ]
    list_filter = ['difficulty', 'cognitive_level', 'status', 'is_approved']
    search_fields = ['question_text', 'subject__name', 'subject_graduate_attribute', 'industry_competency']
    raw_id_fields = ['subject', 'topic']
    readonly_fields = ['created_at', 'updated_at']
    ordering = ['-created_at']
    inlines = [QuestionOptionInline]

    def question_text_short(self, obj):
        return obj.question_text[:50] + "..." if len(obj.question_text) > 50 else obj.question_text
    question_text_short.short_description = "Question"

    def get_queryset(self, request):
        qs = super().get_queryset(request)
        user = request.user
        if user.role == 'university_admin':
            qs = qs.filter(subject__department__university=user.university_name if hasattr(user, 'university_name') else None)
        return qs

    actions = ['approve_questions', 'reject_questions']

    def approve_questions(self, request, queryset):
        """Approve selected questions."""
        updated = queryset.update(is_approved=True)
        self.message_user(request, f"{updated} questions approved successfully.")
    approve_questions.short_description = "Approve selected questions"

    def reject_questions(self, request, queryset):
        """Reject selected questions."""
        updated = queryset.update(is_approved=False)
        self.message_user(request, f"{updated} questions rejected.")
    reject_questions.short_description = "Reject selected questions"
