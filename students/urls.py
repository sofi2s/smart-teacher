from django.urls import path
from . import views

urlpatterns = [
    path('teacher/students/', views.student_list, name='student_list'),
    path('teacher/students/add/', views.student_add, name='student_add'),
    path('teacher/students/<int:pk>/', views.student_detail, name='student_detail'),
    path('teacher/students/<int:pk>/edit/', views.student_edit, name='student_edit'),
    path('teacher/students/<int:pk>/delete/', views.student_delete, name='student_delete'),
    
    path('teacher/students/<int:pk>/courses/', views.student_courses_manage, name='student_courses_manage'),
    path('teacher/students/<int:student_pk>/courses/<int:course_pk>/edit/', views.student_performance_edit, name='student_performance_edit'),
    path('teacher/students/<int:student_pk>/courses/<int:course_pk>/delete/', views.student_performance_delete, name='student_performance_delete'),
    
    path('teacher/students/<int:pk>/reset-password/', views.student_reset_password, name='student_reset_password'),
]
