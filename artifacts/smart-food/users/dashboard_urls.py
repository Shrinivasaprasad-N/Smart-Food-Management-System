from django.urls import path
from . import dashboard_views

urlpatterns = [
    path('', dashboard_views.dashboard_view, name='dashboard'),
    path('canteen/', dashboard_views.canteen_dashboard, name='canteen_dashboard'),
    path('admin-stats/', dashboard_views.admin_stats, name='admin_stats'),
]
