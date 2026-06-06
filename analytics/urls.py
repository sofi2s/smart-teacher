from django.urls import path
from . import views

urlpatterns = [
    path('teacher/analytics/', views.teacher_analytics, name='teacher_analytics'),
    path('teacher/smart-analysis/', views.smart_analysis, name='smart_analysis'),
]
