# Handles dashboard API requests and applies the correct access rules.
# Public project responses use a limited serializer and show published projects only.

from rest_framework import mixins, permissions, viewsets
from rest_framework.decorators import api_view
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
    """Provide owner-only project list, detail, create, and update operations."""

    queryset = Project.objects.all()
    serializer_class = ProjectSerializer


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