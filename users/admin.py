from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import User


@admin.register(User)
class CustomUserAdmin(BaseUserAdmin):
    list_display = [
        'username', 'email', 'role', 'student_id', 'university',
        'department', 'degree_program', 'is_active', 'date_joined'
    ]
    list_filter = ['role', 'is_active', 'date_joined']
    search_fields = ['username', 'email', 'student_id', 'university', 'first_name', 'last_name']
    readonly_fields = ['date_joined', 'last_login', 'student_id']
    ordering = ['-date_joined']
    filter_horizontal = ('groups', 'user_permissions')
    fieldsets = (
        (None, {'fields': ('username', 'password')}),
        ('Personal info', {'fields': ('first_name', 'last_name', 'email', 'student_id')}),
        ('Role & Access', {'fields': ('role',)}),
        ('Academic Info', {'fields': ('university', 'department', 'degree_program', 'current_semester', 'graduation_year')}),
        ('Permissions', {'fields': ('groups', 'user_permissions')}),
        ('Important dates', {'fields': ('last_login', 'date_joined')}),
    )

    def get_queryset(self, request):
        qs = super().get_queryset(request)
        user = request.user
        if user.role == 'university_admin':
            # University admins can only see users from their university
            qs = qs.filter(university=user.university_name if hasattr(user, 'university_name') else None)
        elif user.role == 'student':
            # Students can only see themselves
            qs = qs.filter(pk=user.pk)
        return qs

    def has_add_permission(self, request):
        # Adding users should be restricted; use registration flow instead
        return request.user.role in ['super_admin', 'university_admin']

    def has_delete_permission(self, request, obj=None):
        # Only super_admin can delete users
        return request.user.role == 'super_admin'
