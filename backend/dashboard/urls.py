# Connects dashboard API URL paths to their views.
# The router creates standard list and detail routes for each viewset.

from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import (
    ProjectCategoryViewSet,
    ProjectViewSet,
    TagViewSet,
    TimeEntryViewSet,
    WorkCategoryViewSet,
    api_status,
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


urlpatterns = [
    path("status/", api_status, name="api-status"),
    path("", include(router.urls)),
]