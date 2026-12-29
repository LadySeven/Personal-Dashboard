# Handles dashboard API requests and applies the correct access rules.
# Owner project requests support search, filtering, and ordering.

from django.utils.dateparse import parse_date
from rest_framework import filters, mixins, permissions, viewsets
from rest_framework.decorators import api_view
from rest_framework.exceptions import ValidationError
from rest_framework.request import Request
from rest_framework.response import Response

from .models import (
    Project,
    ProjectCategory,
    Tag,
    TimeEntry,
    WorkCategory,
)
from .serializers import (
    ProjectCategorySerializer,
    ProjectSerializer,
    PublicProjectSerializer,
    TagSerializer,
    TimeEntrySerializer,
    WorkCategorySerializer,
)


@api_view(["GET"])
def api_status(request: Request) -> Response:
    """Return a small response that confirms the API is reachable."""
    return Response({"status": "ok"})


class OwnerModelViewSet(
    mixins.CreateModelMixin,
    mixins.ListModelMixin,
    mixins.RetrieveModelMixin,
    mixins.UpdateModelMixin,
    viewsets.GenericViewSet,
):
    """Provide owner-only list, detail, create, and update operations."""

    permission_classes = (permissions.IsAdminUser,)

    def get_queryset(self):
        """Limit results to records owned by the signed-in administrator."""
        return self.queryset.filter(owner=self.request.user)

    def perform_create(self, serializer):
        """Assign newly created records to the signed-in administrator."""
        serializer.save(owner=self.request.user)


class ProjectCategoryViewSet(OwnerModelViewSet):
    """Provide owner-only API operations for project categories."""

    queryset = ProjectCategory.objects.all()
    serializer_class = ProjectCategorySerializer


class WorkCategoryViewSet(OwnerModelViewSet):
    """Provide owner-only API operations for time-entry categories."""

    queryset = WorkCategory.objects.all()
    serializer_class = WorkCategorySerializer


class TagViewSet(OwnerModelViewSet):
    """Provide owner-only API operations for project tags."""

    queryset = Tag.objects.all()
    serializer_class = TagSerializer


class ProjectViewSet(OwnerModelViewSet):
    """Provide owner-only project operations with search and filters."""

    queryset = Project.objects.all()
    serializer_class = ProjectSerializer
    filter_backends = (filters.SearchFilter, filters.OrderingFilter)
    search_fields = ("title", "description", "tags__name")
    ordering_fields = (
        "title",
        "progress_status",
        "publication_status",
        "start_date",
        "deadline",
        "created_at",
        "updated_at",
    )
    ordering = ("title",)

    def get_queryset(self):
        """Return the owner's projects after applying requested filters."""
        queryset = super().get_queryset()
        query_params = self.request.query_params

        progress_status = query_params.get("progress_status")
        if progress_status:
            valid_statuses = [
                choice.value for choice in Project.ProgressStatus
            ]
            if progress_status not in valid_statuses:
                raise ValidationError(
                    {
                        "progress_status": (
                            "Choose a valid project progress status."
                        )
                    }
                )
            queryset = queryset.filter(progress_status=progress_status)

        publication_status = query_params.get("publication_status")
        if publication_status:
            valid_publication_statuses = [
                choice.value for choice in Project.PublicationStatus
            ]
            if publication_status not in valid_publication_statuses:
                raise ValidationError(
                    {
                        "publication_status": (
                            "Choose a valid publication status."
                        )
                    }
                )
            queryset = queryset.filter(
                publication_status=publication_status
            )

        category_id = query_params.get("category")
        if category_id:
            try:
                category_id = int(category_id)
            except ValueError as error:
                raise ValidationError(
                    {"category": "Use a valid category ID."}
                ) from error

            queryset = queryset.filter(category_id=category_id)

        tag_id = query_params.get("tag")
        if tag_id:
            try:
                tag_id = int(tag_id)
            except ValueError as error:
                raise ValidationError(
                    {"tag": "Use a valid tag ID."}
                ) from error

            queryset = queryset.filter(tags__id=tag_id)

        date_filters = (
            ("start_after", "start_date__gte"),
            ("start_before", "start_date__lte"),
            ("deadline_after", "deadline__gte"),
            ("deadline_before", "deadline__lte"),
        )

        for parameter_name, model_lookup in date_filters:
            date_value = query_params.get(parameter_name)
            if not date_value:
                continue

            parsed_date = parse_date(date_value)
            if parsed_date is None:
                raise ValidationError(
                    {
                        parameter_name: (
                            "Use a valid date in YYYY-MM-DD format."
                        )
                    }
                )

            queryset = queryset.filter(**{model_lookup: parsed_date})

        return queryset.distinct()


class TimeEntryViewSet(viewsets.ModelViewSet):
    """Provide owner-only operations for project time entries."""

    queryset = TimeEntry.objects.all()
    serializer_class = TimeEntrySerializer
    permission_classes = (permissions.IsAdminUser,)

    def get_queryset(self):
        """Limit time entries to projects owned by the signed-in administrator."""
        return TimeEntry.objects.filter(project__owner=self.request.user)


class PublicProjectViewSet(viewsets.ReadOnlyModelViewSet):
    """Allow anyone to read summaries for published projects."""

    queryset = Project.objects.filter(
        publication_status=Project.PublicationStatus.PUBLISHED
    )
    serializer_class = PublicProjectSerializer
    permission_classes = (permissions.AllowAny,)