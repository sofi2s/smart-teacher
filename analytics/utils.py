from django.db import models
from django.db.models import Avg, Max, Min, Count, Q
from students.models import Student, StudentPerformance, Course

def get_total_students():
    return Student.objects.count()

def get_average_grade():
    agg = StudentPerformance.objects.aggregate(avg=Avg('grade'))
    return round(agg['avg'], 1) if agg['avg'] is not None else 0.0

def get_highest_grade():
    agg = StudentPerformance.objects.aggregate(max_val=Max('grade'))
    return round(agg['max_val'], 1) if agg['max_val'] is not None else 0.0

def get_lowest_grade():
    agg = StudentPerformance.objects.aggregate(min_val=Min('grade'))
    return round(agg['min_val'], 1) if agg['min_val'] is not None else 0.0

def get_passed_students_count():
    return StudentPerformance.objects.filter(grade__gte=50).count()

def get_failed_students_count():
    return StudentPerformance.objects.filter(grade__lt=50).count()

def get_pass_rate():
    total = StudentPerformance.objects.count()
    if total == 0:
        return 0.0
    passed = get_passed_students_count()
    return round((passed / total) * 100, 1)

def get_average_attendance():
    agg = StudentPerformance.objects.aggregate(avg=Avg('absences'))
    if agg['avg'] is not None:
        pct = ((30 - agg['avg']) / 30) * 100
        return round(max(pct, 0.0), 1)
    return 0.0

def get_grades_by_student():
    # Returns labels and data for bar chart
    performances = StudentPerformance.objects.select_related('student').all()
    labels = [p.student.name for p in performances]
    data = [p.grade for p in performances]
    return {'labels': labels, 'data': data}

def get_pass_fail_data():
    passed = get_passed_students_count()
    failed = get_failed_students_count()
    return {'labels': ['Passed', 'Failed'], 'data': [passed, failed]}

def get_average_grade_by_department():
    # Group by student__department
    data = StudentPerformance.objects.values('student__department').annotate(avg=Avg('grade')).order_by('student__department')
    labels = [item['student__department'] for item in data]
    values = [round(item['avg'], 1) for item in data]
    return {'labels': labels, 'data': values}

def get_average_grade_by_course():
    data = StudentPerformance.objects.values('course__name').annotate(avg=Avg('grade')).order_by('course__name')
    labels = [item['course__name'] for item in data]
    values = [round(item['avg'], 1) for item in data]
    return {'labels': labels, 'data': values}

def get_absences_by_student():
    performances = StudentPerformance.objects.select_related('student').all()
    labels = [p.student.name for p in performances]
    data = [p.absences for p in performances]
    return {'labels': labels, 'data': data}

def get_absences_vs_grades():
    # Returns a list of points {x: absences, y: grade} for scatter chart
    performances = StudentPerformance.objects.all()
    data = [{'x': p.absences, 'y': p.grade} for p in performances]
    return data

def get_struggling_students():
    # grade < 50 OR absences > 5 OR participation < 3
    return StudentPerformance.objects.select_related('student', 'course').filter(
        Q(grade__lt=50) | Q(absences__gt=5) | Q(participation__lt=3)
    )

def get_excellent_students():
    # grade >= 85 AND participation >= 8 AND absences <= 3
    return StudentPerformance.objects.select_related('student', 'course').filter(
        grade__gte=85, participation__gte=8, absences__lte=3
    )

def get_difficult_courses():
    # difficult if more than 40% failed OR average < 60
    courses = Course.objects.all()
    difficult = []
    for c in courses:
        performances = StudentPerformance.objects.filter(course=c)
        total = performances.count()
        if total > 0:
            failed = performances.filter(grade__lt=50).count()
            fail_rate = (failed / total) * 100
            avg_grade = performances.aggregate(avg=Avg('grade'))['avg']
            if avg_grade is None: avg_grade = 0
            if fail_rate > 40 or avg_grade < 60:
                difficult.append({
                    'course': c,
                    'fail_rate': round(fail_rate, 1),
                    'avg_grade': round(avg_grade, 1),
                    'total_students': total
                })
    return difficult

def get_department_summary():
    # Average grade per department, Pass rate per department, Number of students needing support per department
    departments = Student.objects.values_list('department', flat=True).distinct()
    summary = []
    for dep in departments:
        if not dep: continue
        perfs = StudentPerformance.objects.filter(student__department=dep)
        total = perfs.count()
        if total > 0:
            avg_grade = perfs.aggregate(avg=Avg('grade'))['avg']
            passed = perfs.filter(grade__gte=50).count()
            pass_rate = (passed / total) * 100
            needs_support = perfs.filter(Q(grade__lt=50) | Q(absences__gt=5) | Q(participation__lt=3)).count()
            summary.append({
                'department': dep,
                'avg_grade': round(avg_grade, 1),
                'pass_rate': round(pass_rate, 1),
                'needs_support': needs_support,
                'total_students': total
            })
    return summary

def generate_smart_recommendations():
    recommendations = []
    
    # Overall analysis
    total = StudentPerformance.objects.count()
    if total > 0:
        avg_grade = get_average_grade()
        if avg_grade >= 75:
            recommendations.append("The overall academic performance across all courses is strong.")
        elif avg_grade < 60:
            recommendations.append("The overall academic performance is below expectations. Broad academic interventions might be needed.")
            
        struggling_count = get_struggling_students().count()
        if (struggling_count / total) > 0.3:
            recommendations.append(f"The system detected a high number of students needing support ({struggling_count} students).")
            
        # Attendance effect
        high_abs_low_grade = StudentPerformance.objects.filter(absences__gt=5, grade__lt=60).count()
        if high_abs_low_grade > 0:
            recommendations.append("Attendance appears to be affecting student performance. Many students with high absences have low grades.")
            
        low_abs_high_grade = StudentPerformance.objects.filter(absences__lte=3, grade__gte=70).count()
        if low_abs_high_grade > 0:
            recommendations.append("Good attendance is clearly supporting performance for a significant portion of students.")
            
    # Difficult courses
    diff_courses = get_difficult_courses()
    for dc in diff_courses:
        recommendations.append(f"Course '{dc['course'].name}' may need revision sessions because it has a {dc['fail_rate']}% failure rate.")
        
    # Department analysis
    dep_summary = get_department_summary()
    for ds in dep_summary:
        if ds['avg_grade'] < 60:
            recommendations.append(f"The {ds['department']} department has a low average grade ({ds['avg_grade']}%) and may need additional academic monitoring.")
        elif ds['avg_grade'] >= 80:
            recommendations.append(f"The {ds['department']} department is performing exceptionally well compared to others.")
            
    return recommendations
