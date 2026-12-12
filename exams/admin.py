from django.contrib import admin
from .models import Examination


@admin.register(Examination)
class ExaminationAdmin(admin.ModelAdmin):
    list_display = [
        'student', 'exam_type', 'part', 'status', 'start_time',
        'score', 'attempted_questions', 'correct_answers'
    ]
    list_filter = ['exam_type', 'part', 'status']
    search_fields = ['student__username', 'student__first_name', 'student__last_name', 'exam_token']
    readonly_fields = ['start_time', 'end_time', 'created_at', 'updated_at', 'is_active', 'time_remaining']
    ordering = ['-start_time']

    fieldsets = (
        (None, {'fields': ('student', 'exam_type', 'part', 'status')}),
        ('Timing', {'fields': ('start_time', 'end_time', 'time_limit_minutes')}),
        ('Scoring', {'fields': ('total_marks', 'section_i_marks', 'section_ii_marks', 'score')}),
        ('Attempts', {'fields': ('attempts_remaining',)}),
        ('Token', {'fields': ('exam_token',)}),
        ('AI Redo', {'fields': ('allow_redo',)}),
        ('Status Info', {
            'fields': ('is_active', 'time_remaining'),
            'classes': ('collapse',),
        }),
        ('Timestamps', {'fields': ('created_at', 'updated_at'), 'classes': ('collapse',)}),
    )

    def has_add_permission(self, request):
        # Exams should be created through the student dashboard, not manually
        return False

    def get_queryset(self, request):
        qs = super().get_queryset(request)
        user = request.user
        if user.role == 'university_admin':
            # Only show exams from students in their university
            qs = qs.filter(student__university=user.university_name if hasattr(user, 'university_name') else None)
        elif user.role == 'student':
            # Students can only see their own exams
            qs = qs.filter(student=user)
        return qs
