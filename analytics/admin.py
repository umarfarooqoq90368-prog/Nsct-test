from django.contrib import admin
from .models import StudentResult, TopicPerformance, SubjectPerformance, PerformanceRecommendation


@admin.register(StudentResult)
class StudentResultAdmin(admin.ModelAdmin):
    list_display = ['student', 'examination', 'total_score', 'percentage', 'grade', 'completed_at']
    list_filter = ['grade', 'examination__exam_type', 'completed_at']
    search_fields = ['student__username', 'student__first_name', 'student__last_name', 'examination__exam_token']
    readonly_fields = ['created_at', 'updated_at']
    ordering = ['-completed_at']
    date_hierarchy = 'completed_at'

    fieldsets = (
        (None, {'fields': ('student', 'examination')}),
        ('Scores', {'fields': ('part_a_score', 'part_b_score', 'total_score', 'max_possible_score', 'percentage')}),
        ('Performance', {'fields': ('grade', 'performance_category')}),
        ('Timestamps', {'fields': ('created_at', 'updated_at'), 'classes': ('collapse',)}),
    )

    def get_queryset(self, request):
        qs = super().get_queryset(request)
        user = request.user
        if user.role == 'university_admin':
            qs = qs.filter(examination__student__university=user.university_name if hasattr(user, 'university_name') else None)
        elif user.role == 'student':
            qs = qs.filter(student=user)
        return qs


@admin.register(TopicPerformance)
class TopicPerformanceAdmin(admin.ModelAdmin):
    list_display = ['result', 'accuracy', 'correct_count', 'attempted_count', 'cognitive_level']
    list_filter = ['cognitive_level', 'result__examination__exam_type']
    search_fields = ['topic', 'result__student__username']
    raw_id_fields = ['result']
    readonly_fields = ['created_at', 'updated_at']
    ordering = ['-result__completed_at']

    fieldsets = (
        (None, {'fields': ('result', 'topic', 'subject')}),
        ('Performance', {'fields': ('accuracy', 'correct_count', 'attempted_count', 'cognitive_level', 'difficulty')}),
        ('Timestamps', {'fields': ('created_at', 'updated_at'), 'classes': ('collapse',)}),
    )

    def get_queryset(self, request):
        qs = super().get_queryset(request)
        user = request.user
        if user.role == 'university_admin':
            qs = qs.filter(topic__subject__department__university=user.university_name if hasattr(user, 'university_name') else None)
        elif user.role == 'student':
            qs = qs.filter(result__student=user)
        return qs


@admin.register(SubjectPerformance)
class SubjectPerformanceAdmin(admin.ModelAdmin):
    list_display = ['result', 'accuracy', 'total_questions', 'correct_count', 'section_weight']
    list_filter = ['result__examination__exam_type']
    search_fields = ['subject__name', 'result__student__username']
    raw_id_fields = ['result']
    readonly_fields = ['created_at', 'updated_at']
    ordering = ['-result__completed_at']

    fieldsets = (
        (None, {'fields': ('result', 'subject', 'program')}),
        ('Performance', {'fields': ('accuracy', 'total_questions', 'correct_count', 'section_weight', 'cognitive_level_distribution')}),
        ('Timestamps', {'fields': ('created_at', 'updated_at'), 'classes': ('collapse',)}),
    )

    def get_queryset(self, request):
        qs = super().get_queryset(request)
        user = request.user
        if user.role == 'university_admin':
            qs = qs.filter(subject__department__university=user.university_name if hasattr(user, 'university_name') else None)
        elif user.role == 'student':
            qs = qs.filter(result__student=user)
        return qs


@admin.register(PerformanceRecommendation)
class PerformanceRecommendationAdmin(admin.ModelAdmin):
    list_display = ['student', 'title', 'recommendation_type', 'is_actioned', 'created_at']
    list_filter = ['recommendation_type', 'is_actioned', 'created_at']
    search_fields = ['student__username', 'title', 'description']
    raw_id_fields = ['student']
    readonly_fields = ['created_at', 'updated_at']
    ordering = ['-created_at']

    fieldsets = (
        (None, {'fields': ('student', 'title', 'description', 'recommendation_type')}),
        ('Action Status', {'fields': ('is_actioned',)}),
        ('Timestamps', {'fields': ('created_at', 'updated_at'), 'classes': ('collapse',)}),
    )

    def get_queryset(self, request):
        qs = super().get_queryset(request)
        user = request.user
        if user.role == 'university_admin':
            qs = qs.filter(student__university=user.university_name if hasattr(user, 'university_name') else None)
        elif user.role == 'student':
            qs = qs.filter(student=user)
        return qs
