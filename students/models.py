from django.db import models
from django.contrib.auth.models import User

class Course(models.Model):
    name = models.CharField(max_length=100)
    department = models.CharField(max_length=100)

    def __str__(self):
        return f"{self.name} - {self.department}"

class Student(models.Model):
    user = models.OneToOneField(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='student_profile')
    name = models.CharField(max_length=100)
    university_id = models.CharField(max_length=50, unique=True)
    department = models.CharField(max_length=100)
    semester = models.IntegerField()

    def __str__(self):
        return self.name

class StudentPerformance(models.Model):
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name='performances')
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='performances')
    grade = models.FloatField()
    absences = models.IntegerField(default=0)
    participation = models.IntegerField(default=0)
    date = models.DateField(auto_now_add=True)

    def __str__(self):
        return f"{self.student.name} - {self.course.name}"

    @property
    def attendance_percentage(self):
        pct = ((30 - self.absences) / 30) * 100
        return max(pct, 0.0)

    @property
    def pass_fail_status(self):
        return "Passed" if self.grade >= 50 else "Failed"

    @property
    def table_status(self):
        if self.grade >= 85 and self.participation >= 8:
            return "Excellent"
        elif self.grade < 50:
            return "Failed"
        elif self.absences > 5:
            return "Needs Support"
        else:
            return "Passed"

    @property
    def smart_statuses(self):
        statuses = []
        if self.grade >= 85 and self.participation >= 8:
            statuses.append("Excellent")
        
        # Check support
        if self.grade < 50 or self.absences > 5:
            statuses.append("Needs Support")
            
        # Check risks
        if self.absences > 6:
            statuses.append("High Absence Risk")
        if self.participation < 3:
            statuses.append("Low Participation Risk")
            
        # Average condition
        if not statuses:
            statuses.append("Average")
            
        return statuses

