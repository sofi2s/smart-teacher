from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.contrib import messages
from django.db import transaction
from django.db.models import Avg

from accounts.decorators import teacher_required
from accounts.models import UserProfile
from .models import Student, Course, StudentPerformance
from .forms import StudentForm, StudentEditForm, StudentPerformanceUpdateForm, ResetPasswordForm

@login_required
@teacher_required
def student_list(request):
    query = request.GET.get('q', '')
    if query:
        students = Student.objects.filter(name__icontains=query)
    else:
        students = Student.objects.all()
    
    return render(request, 'students/student_list.html', {'students': students, 'query': query})

@login_required
@teacher_required
def student_add(request):
    if request.method == 'POST':
        form = StudentForm(request.POST)
        if form.is_valid():
            username = form.cleaned_data['username']
            email = form.cleaned_data['email']
            password = form.cleaned_data['temporary_password']
            courses = form.cleaned_data['courses']
            
            try:
                with transaction.atomic():
                    # 1. Create User
                    user = User.objects.create_user(username=username, email=email, password=password)
                    
                    # 2. UserProfile is auto-created by signal. Ensure role is STUDENT.
                    profile, _ = UserProfile.objects.get_or_create(user=user, defaults={'role': 'STUDENT'})
                    profile.role = 'STUDENT'
                    profile.save()
                    
                    # 3. Create Student
                    student = form.save(commit=False)
                    student.user = user
                    student.save()
                    
                    # 4. Create StudentPerformance for selected courses
                    performances = []
                    for course in courses:
                        performances.append(StudentPerformance(
                            student=student,
                            course=course,
                            grade=0,
                            absences=0,
                            participation=0
                        ))
                    if performances:
                        StudentPerformance.objects.bulk_create(performances)
                
                messages.success(request, f'Student added successfully! Username: {username} | Password: {password}')
                return redirect('student_list')
                
            except Exception as e:
                messages.error(request, f'Error creating student: {str(e)}')
    else:
        form = StudentForm()
        
    return render(request, 'students/student_form.html', {'form': form, 'title': 'Add Student'})

@login_required
@teacher_required
def student_edit(request, pk):
    student = get_object_or_404(Student, pk=pk)
    if request.method == 'POST':
        form = StudentEditForm(request.POST, instance=student)
        if form.is_valid():
            form.save()
            messages.success(request, 'Student updated successfully!')
            return redirect('student_detail', pk=student.pk)
    else:
        form = StudentEditForm(instance=student)
        
    return render(request, 'students/student_form.html', {'form': form, 'title': 'Edit Student', 'student': student})

@login_required
@teacher_required
def student_detail(request, pk):
    student = get_object_or_404(Student, pk=pk)
    performances = student.performances.select_related('course').all()
    avg_grade = performances.aggregate(Avg('grade'))['grade__avg'] or 0
    return render(request, 'students/student_detail.html', {'student': student, 'performances': performances, 'avg_grade': avg_grade})

@login_required
@teacher_required
def student_delete(request, pk):
    student = get_object_or_404(Student, pk=pk)
    if request.method == 'POST':
        user = student.user
        student.delete()
        if user:
            user.delete()
        messages.success(request, 'Student deleted successfully!')
        return redirect('student_list')
    return render(request, 'students/student_confirm_delete.html', {'student': student})

@login_required
@teacher_required
def student_courses_manage(request, pk):
    student = get_object_or_404(Student, pk=pk)
    performances = student.performances.select_related('course').all()
    
    enrolled_course_ids = performances.values_list('course_id', flat=True)
    available_courses = Course.objects.exclude(id__in=enrolled_course_ids)
    
    if request.method == 'POST':
        course_id = request.POST.get('course_id')
        if course_id:
            course = get_object_or_404(Course, id=course_id)
            StudentPerformance.objects.create(
                student=student,
                course=course,
                grade=0,
                absences=0,
                participation=0
            )
            messages.success(request, f'Course {course.name} added successfully.')
            return redirect('student_courses_manage', pk=student.pk)
            
    return render(request, 'students/student_courses.html', {
        'student': student, 
        'performances': performances,
        'available_courses': available_courses
    })

@login_required
@teacher_required
def student_performance_edit(request, student_pk, course_pk):
    student = get_object_or_404(Student, pk=student_pk)
    performance = get_object_or_404(StudentPerformance, student=student, course_id=course_pk)
    
    if request.method == 'POST':
        form = StudentPerformanceUpdateForm(request.POST, instance=performance)
        if form.is_valid():
            form.save()
            messages.success(request, f'Performance in {performance.course.name} updated.')
            return redirect('student_courses_manage', pk=student.pk)
    else:
        form = StudentPerformanceUpdateForm(instance=performance)
        
    return render(request, 'students/student_performance_form.html', {
        'form': form,
        'student': student,
        'course': performance.course
    })

@login_required
@teacher_required
def student_performance_delete(request, student_pk, course_pk):
    student = get_object_or_404(Student, pk=student_pk)
    performance = get_object_or_404(StudentPerformance, student=student, course_id=course_pk)
    
    if request.method == 'POST':
        performance.delete()
        messages.success(request, f'Course removed from {student.name}.')
        return redirect('student_courses_manage', pk=student.pk)
    return redirect('student_courses_manage', pk=student.pk)

@login_required
@teacher_required
def student_reset_password(request, pk):
    student = get_object_or_404(Student, pk=pk)
    user = student.user
    
    if not user:
        messages.error(request, 'This student does not have a linked user account.')
        return redirect('student_detail', pk=student.pk)
        
    if request.method == 'POST':
        form = ResetPasswordForm(request.POST)
        if form.is_valid():
            new_password = form.cleaned_data['new_password']
            user.set_password(new_password)
            user.save()
            messages.success(request, f'Password reset successfully for {student.name}. New Password: {new_password}')
            return redirect('student_detail', pk=student.pk)
    else:
        form = ResetPasswordForm()
        
    return render(request, 'students/reset_student_password.html', {'form': form, 'student': student})
