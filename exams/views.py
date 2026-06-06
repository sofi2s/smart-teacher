from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db import transaction
from django.db.models import Avg, Count, Max, Min, Q

from accounts.decorators import teacher_required, student_required
from students.models import Course, Student
from .models import Exam, Question, StudentAnswer, ExamResult
from .forms import ExamForm, QuestionForm

# --- TEACHER EXAM VIEWS ---

@login_required
@teacher_required
def teacher_exam_list(request):
    exams = Exam.objects.select_related('course').all()
    
    q = request.GET.get('q', '').strip()
    course_id = request.GET.get('course', '')
    
    if q:
        exams = exams.filter(title__icontains=q)
    if course_id:
        exams = exams.filter(course_id=course_id)
        
    courses = Course.objects.all()
    
    context = {
        'exams': exams.order_by('-created_at'),
        'courses': courses,
        'q': q,
        'selected_course': int(course_id) if course_id.isdigit() else '',
    }
    return render(request, 'exams/teacher_exam_list.html', context)

@login_required
@teacher_required
def exam_add(request):
    if request.method == 'POST':
        form = ExamForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Exam created successfully.')
            return redirect('teacher_exam_list')
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        form = ExamForm()
        
    return render(request, 'exams/exam_form.html', {'form': form, 'title': 'Create Exam'})

@login_required
@teacher_required
def exam_edit(request, pk):
    exam = get_object_or_404(Exam, pk=pk)
    if request.method == 'POST':
        form = ExamForm(request.POST, instance=exam)
        if form.is_valid():
            form.save()
            messages.success(request, 'Exam updated successfully.')
            return redirect('teacher_exam_detail', pk=exam.pk)
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        form = ExamForm(instance=exam)
        
    return render(request, 'exams/exam_form.html', {'form': form, 'title': 'Edit Exam', 'exam': exam})

@login_required
@teacher_required
def teacher_exam_detail(request, pk):
    exam = get_object_or_404(Exam.objects.select_related('course'), pk=pk)
    questions = exam.questions.all()
    return render(request, 'exams/teacher_exam_detail.html', {'exam': exam, 'questions': questions})

@login_required
@teacher_required
def exam_delete(request, pk):
    exam = get_object_or_404(Exam, pk=pk)
    if request.method == 'POST':
        exam.delete()
        messages.success(request, 'Exam deleted successfully.')
        return redirect('teacher_exam_list')
    return render(request, 'exams/exam_confirm_delete.html', {'exam': exam})


# --- TEACHER QUESTION VIEWS ---

@login_required
@teacher_required
def question_list(request, pk):
    exam = get_object_or_404(Exam, pk=pk)
    questions = exam.questions.all()
    return render(request, 'exams/question_list.html', {'exam': exam, 'questions': questions})

@login_required
@teacher_required
def question_add(request, pk):
    exam = get_object_or_404(Exam, pk=pk)
    if request.method == 'POST':
        form = QuestionForm(request.POST)
        if form.is_valid():
            question = form.save(commit=False)
            question.exam = exam
            question.save()
            messages.success(request, 'Question added successfully.')
            return redirect('question_list', pk=exam.pk)
    else:
        form = QuestionForm()
        
    return render(request, 'exams/question_form.html', {'form': form, 'exam': exam, 'title': 'Add Question'})

@login_required
@teacher_required
def question_edit(request, exam_pk, question_pk):
    exam = get_object_or_404(Exam, pk=exam_pk)
    question = get_object_or_404(Question, pk=question_pk, exam=exam)
    
    if request.method == 'POST':
        form = QuestionForm(request.POST, instance=question)
        if form.is_valid():
            form.save()
            messages.success(request, 'Question updated successfully.')
            return redirect('question_list', pk=exam.pk)
    else:
        form = QuestionForm(instance=question)
        
    return render(request, 'exams/question_form.html', {'form': form, 'exam': exam, 'question': question, 'title': 'Edit Question'})

@login_required
@teacher_required
def question_delete(request, exam_pk, question_pk):
    exam = get_object_or_404(Exam, pk=exam_pk)
    question = get_object_or_404(Question, pk=question_pk, exam=exam)
    
    if request.method == 'POST':
        question.delete()
        messages.success(request, 'Question deleted successfully.')
        return redirect('question_list', pk=exam.pk)
    return render(request, 'exams/question_confirm_delete.html', {'exam': exam, 'question': question})

# --- TEACHER RESULTS VIEWS ---

@login_required
@teacher_required
def teacher_exam_results(request, pk):
    exam = get_object_or_404(Exam, pk=pk)
    results = ExamResult.objects.filter(exam=exam).select_related('student')
    
    # Calculate statistics
    stats = {
        'total_attempts': results.count(),
        'average_score': results.aggregate(Avg('score'))['score__avg'] or 0,
        'highest_score': results.aggregate(Max('score'))['score__max'] or 0,
        'lowest_score': results.aggregate(Min('score'))['score__min'] or 0,
        'passed_count': results.filter(score__gte=50).count(),
        'failed_count': results.filter(score__lt=50).count(),
    }
    
    return render(request, 'exams/teacher_exam_results.html', {'exam': exam, 'results': results, 'stats': stats})


# --- STUDENT VIEWS ---

@login_required
@student_required
def student_exam_list(request):
    try:
        student = request.user.student_profile
    except Student.DoesNotExist:
        messages.error(request, "Your student profile is not linked. Please contact admin.")
        return redirect('student_dashboard')

    # Get exams and annotate if student has taken them, filter by enrolled courses
    enrolled_course_ids = student.performances.values_list('course_id', flat=True)
    exams = Exam.objects.select_related('course').filter(course_id__in=enrolled_course_ids).order_by('-created_at')
    
    completed_exam_ids = ExamResult.objects.filter(student=student).values_list('exam_id', flat=True)
    
    context = {
        'exams': exams,
        'completed_exam_ids': completed_exam_ids,
    }
    return render(request, 'exams/student_exam_list.html', context)

@login_required
@student_required
def take_exam(request, pk):
    exam = get_object_or_404(Exam, pk=pk)
    try:
        student = request.user.student_profile
    except Student.DoesNotExist:
        messages.error(request, "Your student profile is not linked.")
        return redirect('student_dashboard')

    # Prevent duplicate attempts
    if ExamResult.objects.filter(student=student, exam=exam).exists():
        messages.info(request, "You have already completed this exam.")
        return redirect('student_exam_result', pk=exam.pk)

    questions = list(exam.questions.all())
    
    if not questions:
        messages.warning(request, "This exam has no questions yet.")
        return redirect('student_exam_list')

    if request.method == 'POST':
        # Grade the exam
        correct_count = 0
        student_answers_to_create = []
        
        for q in questions:
            # The input name will be 'question_{id}'
            selected = request.POST.get(f'question_{q.id}')
            if selected:
                is_correct = (selected == q.correct_answer)
                if is_correct:
                    correct_count += 1
                
                student_answers_to_create.append(StudentAnswer(
                    student=student,
                    question=q,
                    selected_answer=selected,
                    is_correct=is_correct
                ))
            else:
                # Student missed a question
                student_answers_to_create.append(StudentAnswer(
                    student=student,
                    question=q,
                    selected_answer='',
                    is_correct=False
                ))

        total_questions = len(questions)
        score = round((correct_count / total_questions) * 100, 2)
        
        # Determine level and feedback
        if score >= 85:
            level = "Excellent"
            feedback = "Excellent performance. Keep going."
        elif score >= 70:
            level = "Good"
            feedback = "Good performance. Review minor mistakes."
        elif score >= 50:
            level = "Average"
            feedback = "Acceptable performance. You should review weak areas."
        else:
            level = "Weak"
            feedback = "You need more practice and should review the lesson materials."

        # Save atomically
        with transaction.atomic():
            StudentAnswer.objects.bulk_create(student_answers_to_create)
            ExamResult.objects.create(
                student=student,
                exam=exam,
                score=score,
                level=level,
                feedback=feedback
            )
            
        messages.success(request, "Exam submitted successfully!")
        return redirect('student_exam_result', pk=exam.pk)

    return render(request, 'exams/take_exam.html', {'exam': exam, 'questions': questions})

@login_required
@student_required
def student_exam_result(request, pk):
    exam = get_object_or_404(Exam, pk=pk)
    try:
        student = request.user.student_profile
    except Student.DoesNotExist:
        messages.error(request, "Your student profile is not linked.")
        return redirect('student_dashboard')
        
    result = get_object_or_404(ExamResult, student=student, exam=exam)
    
    # Get student's answers for this exam's questions
    answers = StudentAnswer.objects.filter(student=student, question__exam=exam).select_related('question')
    
    correct_count = answers.filter(is_correct=True).count()
    wrong_count = answers.filter(is_correct=False).count()
    
    # Avoid circular import, query Lessons directly if model is available
    from django.apps import apps
    Lesson = apps.get_model('lessons', 'Lesson')
    suggested_lessons = Lesson.objects.filter(course=exam.course)[:3]
    
    context = {
        'exam': exam,
        'result': result,
        'answers': answers,
        'correct_count': correct_count,
        'wrong_count': wrong_count,
        'suggested_lessons': suggested_lessons
    }
    return render(request, 'exams/student_exam_result.html', context)
