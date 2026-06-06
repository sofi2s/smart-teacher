from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from accounts.decorators import teacher_required, student_required
from .models import Lesson
from .forms import LessonForm
from students.models import Course

# --- TEACHER VIEWS ---

@login_required
@teacher_required
def teacher_lesson_list(request):
    lessons = Lesson.objects.select_related('course').all()
    
    q = request.GET.get('q', '').strip()
    course_id = request.GET.get('course', '')
    
    if q:
        lessons = lessons.filter(title__icontains=q) | lessons.filter(description__icontains=q)
    if course_id:
        lessons = lessons.filter(course_id=course_id)
        
    courses = Course.objects.all()
    
    context = {
        'lessons': lessons.order_by('-created_at'),
        'courses': courses,
        'q': q,
        'selected_course': int(course_id) if course_id.isdigit() else '',
    }
    return render(request, 'lessons/teacher_lesson_list.html', context)

@login_required
@teacher_required
def lesson_add(request):
    if request.method == 'POST':
        form = LessonForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            messages.success(request, 'Lesson added successfully.')
            return redirect('teacher_lesson_list')
        else:
            messages.error(request, 'Please correct the errors below. Invalid file types are not allowed.')
    else:
        form = LessonForm()
        
    return render(request, 'lessons/lesson_form.html', {'form': form, 'title': 'Add Lesson'})

@login_required
@teacher_required
def lesson_edit(request, pk):
    lesson = get_object_or_404(Lesson, pk=pk)
    if request.method == 'POST':
        form = LessonForm(request.POST, request.FILES, instance=lesson)
        if form.is_valid():
            form.save()
            messages.success(request, 'Lesson updated successfully.')
            return redirect('teacher_lesson_detail', pk=lesson.pk)
        else:
            messages.error(request, 'Please correct the errors below. Invalid file types are not allowed.')
    else:
        form = LessonForm(instance=lesson)
        
    return render(request, 'lessons/lesson_form.html', {'form': form, 'title': 'Edit Lesson', 'lesson': lesson})

@login_required
@teacher_required
def teacher_lesson_detail(request, pk):
    lesson = get_object_or_404(Lesson.objects.select_related('course'), pk=pk)
    return render(request, 'lessons/teacher_lesson_detail.html', {'lesson': lesson})

@login_required
@teacher_required
def lesson_delete(request, pk):
    lesson = get_object_or_404(Lesson, pk=pk)
    if request.method == 'POST':
        lesson.delete()
        messages.success(request, 'Lesson deleted successfully.')
        return redirect('teacher_lesson_list')
    return render(request, 'lessons/lesson_confirm_delete.html', {'lesson': lesson})


# --- STUDENT VIEWS ---

@login_required
@student_required
def student_lesson_list(request):
    try:
        student = request.user.student_profile
        enrolled_course_ids = student.performances.values_list('course_id', flat=True)
        lessons = Lesson.objects.select_related('course').filter(course_id__in=enrolled_course_ids)
        courses = Course.objects.filter(id__in=enrolled_course_ids)
    except Exception:
        lessons = Lesson.objects.none()
        courses = Course.objects.none()
    
    q = request.GET.get('q', '').strip()
    course_id = request.GET.get('course', '')
    
    if q:
        lessons = lessons.filter(title__icontains=q) | lessons.filter(description__icontains=q)
    if course_id:
        lessons = lessons.filter(course_id=course_id)
    
    context = {
        'lessons': lessons.order_by('-created_at'),
        'courses': courses,
        'q': q,
        'selected_course': int(course_id) if course_id.isdigit() else '',
    }
    return render(request, 'lessons/student_lesson_list.html', context)

@login_required
@student_required
def student_lesson_detail(request, pk):
    lesson = get_object_or_404(Lesson.objects.select_related('course'), pk=pk)
    return render(request, 'lessons/student_lesson_detail.html', {'lesson': lesson})
