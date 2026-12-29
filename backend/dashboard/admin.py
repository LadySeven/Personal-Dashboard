# Registers project-tracking models in Django's built-in admin.
# Adds useful lists, filters, search, and project time-entry editing.

from django.contrib import admin

from .models import (
    Project,
    ProjectCategory,
    Tag,
    TimeEntry,
    WorkCategory,
)


@admin.register(ProjectCategory)
class ProjectCategoryAdmin(admin.ModelAdmin):
    """Configure how project categories appear in Django admin."""

    list_display = ("name", "owner")
    search_fields = ("name", "owner__username", "owner__email")
    ordering = ("name",)


@admin.register(WorkCategory)
class WorkCategoryAdmin(admin.ModelAdmin):
    """Configure how time-entry work categories appear in Django admin."""

    list_display = ("name", "owner")
    search_fields = ("name", "owner__username", "owner__email")
    ordering = ("name",)


@admin.register(Tag)
class TagAdmin(admin.ModelAdmin):
    """Configure how project tags appear in Django admin."""

    list_display = ("name", "owner")
    search_fields = ("name", "owner__username", "owner__email")
    ordering = ("name",)


class TimeEntryInline(admin.TabularInline):
    """Allow time entries to be managed from a project page."""

    model = TimeEntry
    extra = 0
    fields = ("logged_on", "hours", "work_category", "note")


@admin.register(Project)
class ProjectAdmin(admin.ModelAdmin):
    """Configure the project list, filters, search, and time-entry section."""

    list_display = (
        "title",
        "category",
        "progress_status",
        "publication_status",
        "deadline",
        "updated_at",
    )
    list_filter = ("progress_status", "publication_status", "category")
    search_fields = ("title", "description", "tags__name")
    filter_horizontal = ("tags",)
    readonly_fields = ("created_at", "updated_at")
    ordering = ("title",)
    inlines = (TimeEntryInline,)


@admin.register(TimeEntry)
class TimeEntryAdmin(admin.ModelAdmin):
    """Configure the standalone time-entry list in Django admin."""

    list_display = ("project", "logged_on", "hours", "work_category")
    list_filter = ("logged_on", "work_category")
    search_fields = ("project__title", "note", "work_category__name")
    readonly_fields = ("created_at",)
    date_hierarchy = "logged_on"
    ordering = ("-logged_on", "-created_at")