from django.urls import path
from . import views

urlpatterns = [
    # Teacher URLs
    path('teacher/lessons/', views.teacher_lesson_list, name='teacher_lesson_list'),
    path('teacher/lessons/add/', views.lesson_add, name='lesson_add'),
    path('teacher/lessons/<int:pk>/', views.teacher_lesson_detail, name='teacher_lesson_detail'),
    path('teacher/lessons/<int:pk>/edit/', views.lesson_edit, name='lesson_edit'),
    path('teacher/lessons/<int:pk>/delete/', views.lesson_delete, name='lesson_delete'),
    
    # Student URLs
    path('student/lessons/', views.student_lesson_list, name='student_lesson_list'),
    path('student/lessons/<int:pk>/', views.student_lesson_detail, name='student_lesson_detail'),
]
