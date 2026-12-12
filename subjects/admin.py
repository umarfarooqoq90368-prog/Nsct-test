from django.contrib import admin
from .models import Subject


@admin.register(Subject)
class SubjectAdmin(admin.ModelAdmin):
    list_display = ['name', 'code', 'program', 'department', 'is_core', 'status', 'credit_hours']
    list_filter = ['status', 'is_core', 'program', 'department']
    search_fields = ['name', 'code', 'program__name', 'department__name']
    raw_id_fields = ['program', 'department']
    readonly_fields = ['created_at', 'updated_at']
    ordering = ['name', 'program']

    fieldsets = (
        (None, {'fields': ('name', 'code', 'program', 'department')}),
        ('Details', {'fields': ('description', 'credit_hours', 'semester_offered')}),
        ('Curriculum', {'fields': ('is_core', 'prerequisites')}),
        ('Status', {'fields': ('status',)}),
        ('Timestamps', {'fields': ('created_at', 'updated_at'), 'classes': ('collapse',)}),
    )
