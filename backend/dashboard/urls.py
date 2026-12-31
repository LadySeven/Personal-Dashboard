# Connects dashboard API paths to their views.
# The router creates list and detail routes for each registered viewset.

from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import (
    ProjectCategoryViewSet,
    ProjectViewSet,
    PublicProjectViewSet,
    TagViewSet,
    TimeEntryViewSet,
    WorkCategoryViewSet,
    api_status,
    dashboard_summary,
)


router = DefaultRouter()
router.register(
    "project-categories",
    ProjectCategoryViewSet,
    basename="project-category",
)
router.register(
    "work-categories",
    WorkCategoryViewSet,
    basename="work-category",
)
router.register("tags", TagViewSet, basename="tag")
router.register("projects", ProjectViewSet, basename="project")
router.register("time-entries", TimeEntryViewSet, basename="time-entry")
router.register(
    "public/projects",
    PublicProjectViewSet,
    basename="public-project",
)


urlpatterns = [
    path("status/", api_status, name="api-status"),
    path("summary/", dashboard_summary, name="dashboard-summary"),
    path("", include(router.urls)),
]