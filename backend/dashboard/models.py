# Defines the database records used to track projects and project hours.
# Categories and tags belong to the owner and can be reused across records.

from decimal import Decimal

from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator
from django.db import models
from django.db.models import F, Q
from django.utils import timezone


class ProjectCategory(models.Model):
    """A broad, owner-managed category for projects."""

    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="project_categories",
    )
    name = models.CharField(max_length=50)

    class Meta:
        """Set database rules and default ordering for project categories."""

        constraints = [
            models.UniqueConstraint(
                fields=["owner", "name"],
                name="unique_project_category_name_per_owner",
            )
        ]
        ordering = ["name"]

    def __str__(self) -> str:
        """Return the category name for readable admin and shell output."""
        return self.name


class WorkCategory(models.Model):
    """A type of work recorded in a project time entry."""

    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="work_categories",
    )
    name = models.CharField(max_length=50)

    class Meta:
        """Set database rules and default ordering for work categories."""

        constraints = [
            models.UniqueConstraint(
                fields=["owner", "name"],
                name="unique_work_category_name_per_owner",
            )
        ]
        ordering = ["name"]

    def __str__(self) -> str:
        """Return the category name for readable admin and shell output."""
        return self.name


class Tag(models.Model):
    """A flexible label that an owner can attach to projects."""

    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="project_tags",
    )
    name = models.CharField(max_length=40)

    class Meta:
        """Set database rules and default ordering for tags."""

        constraints = [
            models.UniqueConstraint(
                fields=["owner", "name"],
                name="unique_tag_name_per_owner",
            )
        ]
        ordering = ["name"]

    def __str__(self) -> str:
        """Return the tag name for readable admin and shell output."""
        return self.name


class Project(models.Model):
    """A project tracked privately and optionally published in the portfolio."""

    class ProgressStatus(models.TextChoices):
        """Progress states used while working on a project."""

        QUEUE = "queue", "Queue"
        BRAINSTORMING = "brainstorming", "Brainstorming"
        IN_PROGRESS = "in_progress", "In Progress"
        ON_HOLD = "on_hold", "On Hold"
        DONE = "done", "Done"

    class PublicationStatus(models.TextChoices):
        """Controls whether project content can appear publicly."""

        DRAFT = "draft", "Draft"
        PUBLISHED = "published", "Published"
        ARCHIVED = "archived", "Archived"

    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="projects",
    )
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    category = models.ForeignKey(
        ProjectCategory,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="projects",
    )
    tags = models.ManyToManyField(Tag, blank=True, related_name="projects")
    progress_status = models.CharField(
        max_length=20,
        choices=ProgressStatus.choices,
        default=ProgressStatus.QUEUE,
    )
    publication_status = models.CharField(
        max_length=20,
        choices=PublicationStatus.choices,
        default=PublicationStatus.DRAFT,
    )
    start_date = models.DateField(null=True, blank=True)
    deadline = models.DateField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        """Set database rules and default ordering for projects."""

        constraints = [
            models.CheckConstraint(
                condition=(
                    Q(start_date__isnull=True)
                    | Q(deadline__isnull=True)
                    | Q(deadline__gte=F("start_date"))
                ),
                name="project_deadline_not_before_start_date",
            )
        ]
        ordering = ["title"]

    def clean(self) -> None:
        """Reject a deadline that occurs before the project's start date."""
        super().clean()

        if (
            self.start_date is not None
            and self.deadline is not None
            and self.deadline < self.start_date
        ):
            raise ValidationError(
                {"deadline": "The deadline cannot be before the start date."}
            )

    def __str__(self) -> str:
        """Return the project title for readable admin and shell output."""
        return self.title


class TimeEntry(models.Model):
    """A dated record of hours spent working on one project."""

    project = models.ForeignKey(
        Project,
        on_delete=models.CASCADE,
        related_name="time_entries",
    )
    work_category = models.ForeignKey(
        WorkCategory,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="time_entries",
    )
    logged_on = models.DateField(default=timezone.localdate)
    hours = models.DecimalField(
        max_digits=6,
        decimal_places=2,
        validators=[MinValueValidator(Decimal("0.01"))],
    )
    note = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        """Set database rules and default ordering for time entries."""

        constraints = [
            models.CheckConstraint(
                condition=Q(hours__gte=Decimal("0.01")),
                name="time_entry_hours_at_least_one_hundredth",
            )
        ]
        ordering = ["-logged_on", "-created_at"]

    def __str__(self) -> str:
        """Return a short description of the logged project time."""
        return f"{self.project.title}: {self.hours} hours on {self.logged_on}"