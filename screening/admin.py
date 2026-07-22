import csv
from django.contrib import admin
from django.db import models
from django.http import HttpResponse
from .models import Contact, ScreeningResult


class ExportCsvMixin:
    def export_as_csv(self, request, queryset):
        meta = self.model._meta
        field_names = [field.name for field in meta.fields]
        response = HttpResponse(content_type='text/csv')
        response['Content-Disposition'] = f'attachment; filename={meta.label_lower.replace(".", "_")}.csv'
        writer = csv.writer(response)
        writer.writerow(field_names)
        for obj in queryset:
            writer.writerow([getattr(obj, field) for field in field_names])
        return response

    export_as_csv.short_description = 'Export selected as CSV'


@admin.register(Contact)
class ContactAdmin(ExportCsvMixin, admin.ModelAdmin):
    change_list_template = 'admin/screening/custom_change_list.html'
    list_display = ('name', 'email', 'subject', 'contact_date')
    search_fields = ('name', 'email', 'subject', 'message')
    list_filter = ('contact_date',)
    ordering = ('-contact_date',)
    date_hierarchy = 'contact_date'
    actions = ['export_as_csv']

    def get_queryset(self, request):
        return super().get_queryset(request).select_related()


@admin.register(ScreeningResult)
class ScreeningResultAdmin(ExportCsvMixin, admin.ModelAdmin):
    change_list_template = 'admin/screening/custom_change_list.html'
    list_display = ('candidate_name', 'resume_file_name', 'match_score', 'is_suitable', 'created_at')
    search_fields = ('candidate_name', 'resume_file_name', 'job_description', 'matched_skills', 'missing_skills')
    list_filter = ('is_suitable', 'created_at')
    ordering = ('-created_at',)
    date_hierarchy = 'created_at'
    actions = ['export_as_csv']

    fieldsets = (
        ('Candidate Details', {
            'fields': ('candidate_name', 'resume_file_name', 'created_at')
        }),
        ('Screening Analysis', {
            'fields': ('job_description', 'match_score', 'is_suitable', 'matched_skills', 'missing_skills')
        }),
    )

    readonly_fields = ('created_at',)

    def get_queryset(self, request):
        return super().get_queryset(request)

    def changelist_view(self, request, extra_context=None):
        qs = self.get_queryset(request)
        stats = {
            'total': qs.count(),
            'suitable': qs.filter(is_suitable=True).count(),
            'rejected': qs.filter(is_suitable=False).count(),
            'avg_score': round(qs.aggregate(models.Avg('match_score'))['match_score__avg'] or 0, 2),
        }
        if extra_context is None:
            extra_context = {}
        extra_context['stats'] = stats
        return super().changelist_view(request, extra_context=extra_context)


# Make the admin site title more professional
admin.site.site_header = 'Resume Screening Admin'
admin.site.site_title = 'Resume Screening Admin'
admin.site.index_title = 'Administration Dashboard'
