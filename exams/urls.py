from django.urls import path
from . import views

urlpatterns = [
    # Teacher URLs
    path('teacher/exams/', views.teacher_exam_list, name='teacher_exam_list'),
    path('teacher/exams/add/', views.exam_add, name='exam_add'),
    path('teacher/exams/<int:pk>/', views.teacher_exam_detail, name='teacher_exam_detail'),
    path('teacher/exams/<int:pk>/edit/', views.exam_edit, name='exam_edit'),
    path('teacher/exams/<int:pk>/delete/', views.exam_delete, name='exam_delete'),
    
    path('teacher/exams/<int:pk>/questions/', views.question_list, name='question_list'),
    path('teacher/exams/<int:pk>/questions/add/', views.question_add, name='question_add'),
    path('teacher/exams/<int:exam_pk>/questions/<int:question_pk>/edit/', views.question_edit, name='question_edit'),
    path('teacher/exams/<int:exam_pk>/questions/<int:question_pk>/delete/', views.question_delete, name='question_delete'),
    
    path('teacher/exams/<int:pk>/results/', views.teacher_exam_results, name='teacher_exam_results'),

    # Student URLs
    path('student/exams/', views.student_exam_list, name='student_exam_list'),
    path('student/exams/<int:pk>/take/', views.take_exam, name='take_exam'),
    path('student/exams/<int:pk>/result/', views.student_exam_result, name='student_exam_result'),
]
