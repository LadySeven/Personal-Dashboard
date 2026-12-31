# Validates project records and related categories, tags, and time entries.
# Keeps owner-scoped records and relationships within the authenticated account.

from datetime import timedelta
from decimal import Decimal

from django.db.models import Sum
from django.utils import timezone
from rest_framework import serializers

from .models import (
    Project,
    ProjectCategory,
    Tag,
    TimeEntry,
    WorkCategory,
)


class OwnerScopedSerializer(serializers.ModelSerializer):
    """Provide a helper for serializers that require an authenticated owner."""

    def get_request_owner(self):
        """Return the authenticated user from the API request context."""
        request = self.context.get("request")
        owner = getattr(request, "user", None)

        if owner is None or not owner.is_authenticated:
            raise serializers.ValidationError(
                "An authenticated owner is required."
            )

        return owner


class OwnerNamedRecordSerializer(OwnerScopedSerializer):
    """Serialize owner-owned records that have a unique name."""

    owner = serializers.PrimaryKeyRelatedField(read_only=True)

    class Meta:
        """Define the shared fields for owner-owned named records."""

        fields = ("id", "name", "owner")
        read_only_fields = ("id", "owner")

    def validate_name(self, value: str) -> str:
        """Reject duplicate names belonging to the same owner."""
        owner = self.get_request_owner()
        matching_records = self.Meta.model.objects.filter(
            owner=owner,
            name=value,
        )

        if self.instance is not None:
            matching_records = matching_records.exclude(pk=self.instance.pk)

        if matching_records.exists():
            raise serializers.ValidationError(
                "You already have a record with this name."
            )

        return value


class ProjectCategorySerializer(OwnerNamedRecordSerializer):
    """Validate and represent a project category."""

    class Meta(OwnerNamedRecordSerializer.Meta):
        """Connect the shared named-record fields to ProjectCategory."""

        model = ProjectCategory


class WorkCategorySerializer(OwnerNamedRecordSerializer):
    """Validate and represent a time-entry work category."""

    class Meta(OwnerNamedRecordSerializer.Meta):
        """Connect the shared named-record fields to WorkCategory."""

        model = WorkCategory


class TagSerializer(OwnerNamedRecordSerializer):
    """Validate and represent a project tag."""

    class Meta(OwnerNamedRecordSerializer.Meta):
        """Connect the shared named-record fields to Tag."""

        model = Tag


class ProjectSerializer(OwnerScopedSerializer):
    """Validate and represent project data for the REST API."""

    owner = serializers.PrimaryKeyRelatedField(read_only=True)
    category = serializers.PrimaryKeyRelatedField(
        queryset=ProjectCategory.objects.all(),
        required=False,
        allow_null=True,
    )
    tags = serializers.PrimaryKeyRelatedField(
        queryset=Tag.objects.all(),
        many=True,
        required=False,
    )
    days_until_deadline = serializers.SerializerMethodField()
    deadline_state = serializers.SerializerMethodField()
    total_logged_hours = serializers.SerializerMethodField()

    class Meta:
        """Choose the project fields exposed through this serializer."""

        model = Project
        fields = (
            "id",
            "owner",
            "title",
            "description",
            "category",
            "tags",
            "progress_status",
            "publication_status",
            "start_date",
            "deadline",
            "days_until_deadline",
            "deadline_state",
            "total_logged_hours",
            "created_at",
            "updated_at",
        )
        read_only_fields = (
            "id",
            "owner",
            "days_until_deadline",
            "deadline_state",
            "total_logged_hours",
            "created_at",
            "updated_at",
        )

    def validate(self, attrs: dict) -> dict:
        """Check project dates and ensure its categories belong to the owner."""
        owner = self.get_request_owner()

        start_date = attrs.get(
            "start_date",
            self.instance.start_date if self.instance is not None else None,
        )
        deadline = attrs.get(
            "deadline",
            self.instance.deadline if self.instance is not None else None,
        )

        if (
            start_date is not None
            and deadline is not None
            and deadline < start_date
        ):
            raise serializers.ValidationError(
                {"deadline": "The deadline cannot be before the start date."}
            )

        category = attrs.get(
            "category",
            self.instance.category if self.instance is not None else None,
        )
        if category is not None and category.owner_id != owner.pk:
            raise serializers.ValidationError(
                {"category": "Choose a category owned by your account."}
            )

        if "tags" in attrs:
            tags = attrs["tags"]
        elif self.instance is not None:
            tags = self.instance.tags.all()
        else:
            tags = []

        if any(tag.owner_id != owner.pk for tag in tags):
            raise serializers.ValidationError(
                {"tags": "Choose only tags owned by your account."}
            )

        return attrs

    def get_days_until_deadline(self, project: Project) -> int | None:
        """Return the number of days until the deadline, or None if absent."""
        if project.deadline is None:
            return None

        today = timezone.localdate()
        return (project.deadline - today).days

    def get_deadline_state(self, project: Project) -> str:
        """Return a readable deadline state for private project summaries."""
        if project.deadline is None:
            return "no_deadline"

        if project.progress_status == Project.ProgressStatus.DONE:
            return "completed"

        days_until_deadline = self.get_days_until_deadline(project)

        if days_until_deadline < 0:
            return "overdue"

        if days_until_deadline == 0:
            return "due_today"

        if days_until_deadline <= 7:
            return "due_soon"

        return "upcoming"

    def get_total_logged_hours(self, project: Project) -> Decimal:
        """Return the sum of this project's time entries, or zero."""
        total = project.time_entries.aggregate(
            total=Sum("hours"),
        )["total"]

        return total if total is not None else Decimal("0.00")


class TimeEntrySerializer(OwnerScopedSerializer):
    """Validate and represent project time entries for the REST API."""

    project = serializers.PrimaryKeyRelatedField(
        queryset=Project.objects.all(),
    )
    work_category = serializers.PrimaryKeyRelatedField(
        queryset=WorkCategory.objects.all(),
        required=False,
        allow_null=True,
    )
    hours = serializers.DecimalField(
        max_digits=6,
        decimal_places=2,
        min_value=Decimal("0.01"),
    )

    class Meta:
        """Choose the time-entry fields exposed through this serializer."""

        model = TimeEntry
        fields = (
            "id",
            "project",
            "work_category",
            "logged_on",
            "hours",
            "note",
            "created_at",
        )
        read_only_fields = ("id", "created_at")

    def validate(self, attrs: dict) -> dict:
        """Ensure the project and work category belong to the request owner."""
        owner = self.get_request_owner()

        project = attrs.get(
            "project",
            self.instance.project if self.instance is not None else None,
        )
        if project is not None and project.owner_id != owner.pk:
            raise serializers.ValidationError(
                {"project": "Choose a project owned by your account."}
            )

        work_category = attrs.get(
            "work_category",
            (
                self.instance.work_category
                if self.instance is not None
                else None
            ),
        )
        if (
            work_category is not None
            and work_category.owner_id != owner.pk
        ):
            raise serializers.ValidationError(
                {"work_category": "Choose a category owned by your account."}
            )

        return attrs


class PublicProjectSerializer(serializers.ModelSerializer):
    """Return only the project details approved for public summaries."""

    category = serializers.StringRelatedField(read_only=True)
    tags = serializers.SlugRelatedField(
        many=True,
        read_only=True,
        slug_field="name",
    )
    progress_status = serializers.CharField(
        source="get_progress_status_display",
        read_only=True,
    )

    class Meta:
        """Limit public project responses to summary information."""

        model = Project
        fields = (
            "id",
            "title",
            "description",
            "category",
            "tags",
            "progress_status",
        )
        read_only_fields = fields