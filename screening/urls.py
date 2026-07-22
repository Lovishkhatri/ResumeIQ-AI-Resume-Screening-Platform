from django.urls import path
from . import views

urlpatterns = [
    path('', views.screen_resume, name='screen_resume'),
    path('contact/', views.contact_view, name='contact'),
    path('history/', views.history_view, name='history'),
    path('dashboard/', views.dashboard_view, name='dashboard'),
    path('report/<int:result_id>/', views.download_report, name='download_report'),
]
