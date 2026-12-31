# Handles dashboard API requests and applies the correct access rules.
# Owner project and time-entry requests support filtering and ordering.

from datetime import timedelta
from decimal import Decimal

from django.contrib.auth import authenticate, login as auth_login
from django.contrib.auth import logout as auth_logout
from django.db.models import Sum
from django.utils import timezone
from django.utils.dateparse import parse_date
from django.views.decorators.csrf import csrf_protect, ensure_csrf_cookie
from rest_framework import filters, mixins, permissions, viewsets
from rest_framework.decorators import api_view, permission_classes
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


@ensure_csrf_cookie
@api_view(["GET"])
@permission_classes([permissions.AllowAny])
def csrf_cookie(request: Request) -> Response:
    """Ensure the browser receives a CSRF cookie before login requests."""
    return Response({"detail": "CSRF cookie set."})


@csrf_protect
@api_view(["POST"])
@permission_classes([permissions.AllowAny])
def api_login(request: Request) -> Response:
    """Sign in an active staff account using Django's session system."""
    username = request.data.get("username")
    password = request.data.get("password")

    if (
        not isinstance(username, str)
        or not username.strip()
        or not isinstance(password, str)
        or not password
    ):
        return Response(
            {"detail": "Enter both a username and password."},
            status=400,
        )

    user = authenticate(
        request=request,
        username=username.strip(),
        password=password,
    )

    if user is None or not user.is_staff:
        return Response(
            {"detail": "The username or password is invalid."},
            status=401,
        )

    auth_login(request, user)

    return Response(
        {
            "id": user.pk,
            "username": user.get_username(),
        }
    )


@api_view(["POST"])
@permission_classes([permissions.IsAdminUser])
def api_logout(request: Request) -> Response:
    """End the signed-in owner's Django session."""
    auth_logout(request)
    return Response({"detail": "Logged out."})


@api_view(["GET"])
@permission_classes([permissions.IsAdminUser])
def current_user(request: Request) -> Response:
    """Return basic information about the signed-in owner."""
    return Response(
        {
            "id": request.user.pk,
            "username": request.user.get_username(),
        }
    )


@api_view(["GET"])
def api_status(request: Request) -> Response:
    """Return a small response that confirms the API is reachable."""
    return Response({"status": "ok"})


@api_view(["GET"])
@permission_classes([permissions.IsAdminUser])
def dashboard_summary(request: Request) -> Response:
    """Return owner-only project and time totals for the current week."""
    today = timezone.localdate()
    week_start = today - timedelta(days=today.weekday())
    week_end = week_start + timedelta(days=6)

    active_projects = Project.objects.filter(
        owner=request.user,
    ).exclude(
        progress_status=Project.ProgressStatus.DONE,
    ).exclude(
        publication_status=Project.PublicationStatus.ARCHIVED,
    )

    in_progress_projects = active_projects.filter(
        progress_status=Project.ProgressStatus.IN_PROGRESS,
    ).count()

    projects_due_soon = active_projects.filter(
        deadline__range=(today, today + timedelta(days=7)),
    ).count()

    total_hours = TimeEntry.objects.filter(
        project__owner=request.user,
        logged_on__range=(week_start, week_end),
    ).aggregate(
        total=Sum("hours"),
    )["total"]

    return Response(
        {
            "active_projects": active_projects.count(),
            "in_progress_projects": in_progress_projects,
            "hours_this_week": format(
                total_hours if total_hours is not None else Decimal("0.00"),
                ".2f",
            ),
            "projects_due_soon": projects_due_soon,
            "week_start": week_start.isoformat(),
            "week_end": week_end.isoformat(),
        }
    )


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
    """Provide owner-only time-entry operations with filters and ordering."""

    queryset = TimeEntry.objects.all()
    serializer_class = TimeEntrySerializer
    permission_classes = (permissions.IsAdminUser,)
    filter_backends = (filters.OrderingFilter,)
    ordering_fields = ("logged_on", "hours", "created_at")
    ordering = ("-logged_on", "-created_at")

    def get_queryset(self):
        """Return the owner's time entries after applying requested filters."""
        queryset = TimeEntry.objects.filter(
            project__owner=self.request.user
        )
        query_params = self.request.query_params

        project_id = query_params.get("project")
        if project_id:
            try:
                project_id = int(project_id)
            except ValueError as error:
                raise ValidationError(
                    {"project": "Use a valid project ID."}
                ) from error

            queryset = queryset.filter(project_id=project_id)

        work_category_id = query_params.get("work_category")
        if work_category_id:
            try:
                work_category_id = int(work_category_id)
            except ValueError as error:
                raise ValidationError(
                    {"work_category": "Use a valid work category ID."}
                ) from error

            queryset = queryset.filter(work_category_id=work_category_id)

        date_filters = (
            ("logged_after", "logged_on__gte"),
            ("logged_before", "logged_on__lte"),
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

        return queryset


class PublicProjectViewSet(viewsets.ReadOnlyModelViewSet):
    """Allow anyone to read summaries for published projects."""

    queryset = Project.objects.filter(
        publication_status=Project.PublicationStatus.PUBLISHED
    )
    serializer_class = PublicProjectSerializer
    permission_classes = (permissions.AllowAny,)