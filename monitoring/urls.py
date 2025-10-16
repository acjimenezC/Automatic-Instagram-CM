from django.urls import path
from . import views

urlpatterns = [
    path("", views.dashboard, name="monitoring_dashboard"),
    path("collect-metrics/", views.collect_metrics_view, name="collect_metrics"),
    path("api/analytics/", views.analytics_api, name="analytics_api"),
]
