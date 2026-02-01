from django.contrib import admin
from django.urls import include, path
from drf_spectacular.views import (
    SpectacularSwaggerView,
    SpectacularRedocView,
)
from django.conf import settings

urlpatterns = [
    path("api/", include("payouts.urls")),
    path(
        "api/schema/swagger-ui/",
        SpectacularSwaggerView.as_view(url_name="schema"),
        name="swagger-ui",
    ),
    path(
        "api/schema/redoc/",
        SpectacularRedocView.as_view(url_name="schema"),
        name="redoc",
    ),
]


if settings.ADMIN_ENABLED:
    urlpatterns += [path("admin/", admin.site.urls)]
