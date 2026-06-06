from django.shortcuts import render, redirect
from django.contrib.auth.views import LoginView
from django.contrib.auth import logout
from django.contrib.auth.decorators import login_required
from django.db import models
from django.db.models import Avg, Max, Min
from .decorators import teacher_required, student_required
from students.models import Student, StudentPerformance

class CustomLoginView(LoginView):
    template_name = 'accounts/login.html'
    
    def get_success_url(self):
        return '/dashboard-redirect/'

@login_required
def dashboard_redirect(request):
    try:
        if request.user.profile.is_teacher():
            return redirect('teacher_dashboard')
        elif request.user.profile.is_student():
            return redirect('student_dashboard')
    except Exception:
        pass
    # Fallback or if profile is missing
    return redirect('login')

def custom_logout(request):
    logout(request)
    return redirect('login')

@login_required
@teacher_required
def teacher_dashboard(request):
    total_students = Student.objects.count()
    
    perf_stats = StudentPerformance.objects.aggregate(
        avg_grade=Avg('grade'),
        max_grade=Max('grade'),
        min_grade=Min('grade'),
        avg_absences=Avg('absences')
    )
    
    avg_grade = perf_stats['avg_grade']
    max_grade = perf_stats['max_grade']
    min_grade = perf_stats['min_grade']
    avg_absences = perf_stats['avg_absences']
    
    avg_grade_str = f"{avg_grade:.1f}%" if avg_grade is not None else "No data"
    max_grade_str = f"{max_grade:.1f}%" if max_grade is not None else "No data"
    min_grade_str = f"{min_grade:.1f}%" if min_grade is not None else "No data"
    
    if avg_absences is not None:
        avg_attendance = max(((30 - avg_absences) / 30) * 100, 0.0)
        avg_attendance_str = f"{avg_attendance:.1f}%"
    else:
        avg_attendance_str = "No data"
        
    passed_count = StudentPerformance.objects.filter(grade__gte=50).count()
    failed_count = StudentPerformance.objects.filter(grade__lt=50).count()
    needs_support_count = StudentPerformance.objects.filter(
        models.Q(grade__lt=50) | models.Q(absences__gt=5)
    ).count()
    
    recent_activities = StudentPerformance.objects.select_related('student', 'course').order_by('-date')[:5]
    
    context = {
        'total_students': total_students,
        'avg_grade': avg_grade_str,
        'max_grade': max_grade_str,
        'min_grade': min_grade_str,
        'avg_attendance': avg_attendance_str,
        'passed_count': passed_count,
        'failed_count': failed_count,
        'needs_support_count': needs_support_count,
        'recent_activities': recent_activities,
    }
    return render(request, 'accounts/teacher_dashboard.html', context)

@login_required
@student_required
def student_dashboard(request):
    try:
        student = request.user.student_profile
        performances = student.performances.select_related('course').all()
        
        # Calculate overall average
        avg_grade = performances.aggregate(Avg('grade'))['grade__avg'] or 0
        
        context = {
            'student': student,
            'performances': performances,
            'avg_grade': avg_grade,
        }
    except Student.DoesNotExist:
        context = {
            'error': 'No student profile linked to your account. Please contact the administrator.'
        }
        
    return render(request, 'accounts/student_dashboard.html', context)
