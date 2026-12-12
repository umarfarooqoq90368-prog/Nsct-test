from django.contrib import admin
from .models import Program


@admin.register(Program)
class ProgramAdmin(admin.ModelAdmin):
    list_display = ['name', 'major', 'degree_type', 'degree_level', 'is_active', 'created_at']
    list_filter = ['degree_type', 'degree_level', 'is_active']
    search_fields = ['name', 'major', 'short_name']
    readonly_fields = ['created_at', 'updated_at']
    ordering = ['major', 'name']

    fieldsets = (
        (None, {'fields': ('major', 'degree_type', 'degree_level', 'name', 'short_name')}),
        ('Details', {'fields': ('description', 'duration_years', 'total_credits')}),
        ('Status', {'fields': ('is_active',)}),
        ('Timestamps', {'fields': ('created_at', 'updated_at'), 'classes': ('collapse',)}),
    )
