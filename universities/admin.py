from django.contrib import admin
from .models import University


@admin.register(University)
class UniversityAdmin(admin.ModelAdmin):
    list_display = ['name', 'short_name', 'type', 'classification', 'is_active', 'created_at']
    list_filter = ['type', 'classification', 'is_active']
    search_fields = ['name', 'short_name', 'location']
    readonly_fields = ['created_at', 'updated_at']
    ordering = ['name']

    fieldsets = (
        (None, {'fields': ('name', 'short_name', 'type', 'classification')}),
        ('Metadata', {'fields': ('established_year', 'location', 'website', 'description'), 'classes': ('collapse',)}),
        ('Status', {'fields': ('is_active',)}),
        ('Timestamps', {'fields': ('created_at', 'updated_at'), 'classes': ('collapse',)}),
    )


admin.site.site_header = "NSCT AI Platform Administration"
admin.site.site_title = "NSCT Admin Portal"
admin.site.index_title = "Welcome to NSCT AI Platform Administration"
