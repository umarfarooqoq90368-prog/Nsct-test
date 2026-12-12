from django.contrib import admin
from .models import SyllabusSectionI, SyllabusSectionII, Topic, Subtopic, SyllabusUpload


@admin.register(SyllabusSectionI)
class SyllabusSectionIAdmin(admin.ModelAdmin):
    list_display = ['course_name', 'course_code', 'weight_percentage', 'section', 'is_active']
    list_filter = ['section', 'is_active']
    search_fields = ['course_name', 'course_code']
    readonly_fields = ['created_at', 'updated_at']
    ordering = ['course_name']

    fieldsets = (
        (None, {'fields': ('course', 'course_name', 'course_code', 'weight_percentage')}),
        ('Section', {'fields': ('section',)}),
        ('Status', {'fields': ('is_active',)}),
        ('Timestamps', {'fields': ('created_at', 'updated_at'), 'classes': ('collapse',)}),
    )


@admin.register(SyllabusSectionII)
class SyllabusSectionIIAdmin(admin.ModelAdmin):
    list_display = ['subject_name', 'subject_code', 'weight_percentage', 'program', 'section', 'is_active']
    list_filter = ['section', 'program', 'is_active']
    search_fields = ['subject_name', 'subject_code', 'program']
    readonly_fields = ['created_at', 'updated_at']
    ordering = ['subject_name']

    fieldsets = (
        (None, {'fields': ('program', 'subject_name', 'subject_code', 'weight_percentage')}),
        ('Section', {'fields': ('section',)}),
        ('Status', {'fields': ('is_active',)}),
        ('Timestamps', {'fields': ('created_at', 'updated_at'), 'classes': ('collapse',)}),
    )


@admin.register(Topic)
class TopicAdmin(admin.ModelAdmin):
    list_display = ['title', 'subject', 'is_core', 'order_index', 'is_active']
    list_filter = ['is_core', 'subject', 'is_active']
    search_fields = ['title', 'subject__name']
    raw_id_fields = ['subject']
    readonly_fields = ['created_at', 'updated_at']
    ordering = ['subject', 'order_index']

    fieldsets = (
        (None, {'fields': ('title', 'subject', 'description')}),
        ('Topic Details', {'fields': ('is_core', 'order_index', 'learning_objectives')}),
        ('Timestamps', {'fields': ('created_at', 'updated_at'), 'classes': ('collapse',)}),
    )


@admin.register(Subtopic)
class SubtopicAdmin(admin.ModelAdmin):
    list_display = ['title', 'topic', 'is_core', 'order_index', 'is_active']
    list_filter = ['is_core', 'topic', 'is_active']
    search_fields = ['title', 'topic__title']
    raw_id_fields = ['topic']
    readonly_fields = ['created_at', 'updated_at']
    ordering = ['topic', 'order_index']

    fieldsets = (
        (None, {'fields': ('title', 'topic', 'description')}),
        ('Subtopic Details', {'fields': ('is_core', 'order_index', 'learning_objectives')}),
        ('Timestamps', {'fields': ('created_at', 'updated_at'), 'classes': ('collapse',)}),
    )


@admin.register(SyllabusUpload)
class SyllabusUploadAdmin(admin.ModelAdmin):
    list_display = ['title', 'uploaded_by', 'subject', 'program', 'section', 'extraction_status', 'created_at']
    list_filter = ['extraction_status', 'program', 'section']
    search_fields = ['title', 'subject__name', 'uploaded_by__username']
    raw_id_fields = ['subject', 'uploaded_by']
    readonly_fields = ['created_at', 'updated_at']
    ordering = ['-created_at']

    fieldsets = (
        (None, {'fields': ('title', 'pdf_file', 'uploaded_by')}),
        ('Syllabus Info', {'fields': ('subject', 'program', 'section')}),
        ('Extraction', {'fields': ('extracted_topics', 'extraction_status')}),
        ('Timestamps', {'fields': ('created_at', 'updated_at'), 'classes': ('collapse',)}),
    )
