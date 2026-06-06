from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from accounts.decorators import teacher_required
from . import utils

@login_required
@teacher_required
def teacher_analytics(request):
    context = {
        'title': 'Charts & Analysis',
        'total_students': utils.get_total_students(),
        'average_grade': utils.get_average_grade(),
        'highest_grade': utils.get_highest_grade(),
        'lowest_grade': utils.get_lowest_grade(),
        'passed_students': utils.get_passed_students_count(),
        'failed_students': utils.get_failed_students_count(),
        'pass_rate': utils.get_pass_rate(),
        'average_attendance': utils.get_average_attendance(),
        
        # Chart Data
        'grades_by_student': utils.get_grades_by_student(),
        'pass_fail_data': utils.get_pass_fail_data(),
        'avg_grade_by_department': utils.get_average_grade_by_department(),
        'avg_grade_by_course': utils.get_average_grade_by_course(),
        'absences_by_student': utils.get_absences_by_student(),
        'absences_vs_grades': utils.get_absences_vs_grades(),
    }
    return render(request, 'analytics/teacher_analytics.html', context)

@login_required
@teacher_required
def smart_analysis(request):
    context = {
        'title': 'Smart Analysis',
        'struggling_students': utils.get_struggling_students(),
        'excellent_students': utils.get_excellent_students(),
        'difficult_courses': utils.get_difficult_courses(),
        'department_summary': utils.get_department_summary(),
        'recommendations': utils.generate_smart_recommendations(),
    }
    return render(request, 'analytics/smart_analysis.html', context)
