from django.contrib import admin
from .models import Department, Faculty


@admin.register(Department)
class DepartmentAdmin(admin.ModelAdmin):
    list_display = ['name', 'code', 'university', 'is_active', 'created_at']
    list_filter = ['is_active', 'university']
    search_fields = ['name', 'code', 'university__name']
    raw_id_fields = ['university']
    readonly_fields = ['created_at', 'updated_at']
    ordering = ['name', 'university']

    fieldsets = (
        (None, {'fields': ('name', 'code', 'university')}),
        ('Details', {'fields': ('description',)}),
        ('Status', {'fields': ('is_active',)}),
        ('Timestamps', {'fields': ('created_at', 'updated_at'), 'classes': ('collapse',)}),
    )

    def get_queryset(self, request):
        qs = super().get_queryset(request)
        # University admins can only see their university's departments
        user = request.user
        if user.role == 'university_admin':
            qs = qs.filter(university=user.university_name if hasattr(user, 'university_name') else None)
        return qs


@admin.register(Faculty)
class FacultyAdmin(admin.ModelAdmin):
    list_display = ['name', 'designation', 'department', 'email', 'is_active']
    list_filter = ['is_active', 'department']
    search_fields = ['name', 'email', 'department__name']
    raw_id_fields = ['department']
    readonly_fields = ['created_at', 'updated_at']
    ordering = ['name', 'department']

    fieldsets = (
        (None, {'fields': ('name', 'designation', 'department', 'email', 'phone')}),
        ('Details', {'fields': ('is_active',)}),
        ('Timestamps', {'fields': ('created_at', 'updated_at'), 'classes': ('collapse',)}),
    )

    def get_queryset(self, request):
        qs = super().get_queryset(request)
        user = request.user
        if user.role == 'university_admin':
            qs = qs.filter(department__university=user.university_name if hasattr(user, 'university_name') else None)
        return qs
