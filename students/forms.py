from django import forms
from django.contrib.auth.models import User
from .models import Student, Course, StudentPerformance

class StudentForm(forms.ModelForm):
    username = forms.CharField(max_length=150, required=True, widget=forms.TextInput(attrs={'class': 'form-control bg-card text-main border-color'}))
    email = forms.EmailField(required=True, widget=forms.EmailInput(attrs={'class': 'form-control bg-card text-main border-color'}))
    temporary_password = forms.CharField(widget=forms.PasswordInput(attrs={'class': 'form-control bg-card text-main border-color'}), required=True)
    courses = forms.ModelMultipleChoiceField(
        queryset=Course.objects.all(),
        widget=forms.CheckboxSelectMultiple(attrs={'class': 'form-check-input'}),
        required=False
    )

    class Meta:
        model = Student
        fields = ['name', 'university_id', 'department', 'semester']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control bg-card text-main border-color'}),
            'university_id': forms.TextInput(attrs={'class': 'form-control bg-card text-main border-color'}),
            'department': forms.TextInput(attrs={'class': 'form-control bg-card text-main border-color'}),
            'semester': forms.NumberInput(attrs={'class': 'form-control bg-card text-main border-color', 'min': 1}),
        }

    def clean_username(self):
        username = self.cleaned_data.get('username')
        if User.objects.filter(username=username).exists():
            raise forms.ValidationError("This username is already taken.")
        return username

    def clean_email(self):
        email = self.cleaned_data.get('email')
        if User.objects.filter(email=email).exists():
            raise forms.ValidationError("This email is already in use.")
        return email

class StudentEditForm(forms.ModelForm):
    class Meta:
        model = Student
        fields = ['name', 'university_id', 'department', 'semester']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control bg-card text-main border-color'}),
            'university_id': forms.TextInput(attrs={'class': 'form-control bg-card text-main border-color'}),
            'department': forms.TextInput(attrs={'class': 'form-control bg-card text-main border-color'}),
            'semester': forms.NumberInput(attrs={'class': 'form-control bg-card text-main border-color', 'min': 1}),
        }

class StudentPerformanceUpdateForm(forms.ModelForm):
    class Meta:
        model = StudentPerformance
        fields = ['grade', 'absences', 'participation']
        widgets = {
            'grade': forms.NumberInput(attrs={'class': 'form-control bg-card text-main border-color', 'min': 0, 'max': 100, 'step': '0.1'}),
            'absences': forms.NumberInput(attrs={'class': 'form-control bg-card text-main border-color', 'min': 0}),
            'participation': forms.NumberInput(attrs={'class': 'form-control bg-card text-main border-color', 'min': 0}),
        }

    def clean_grade(self):
        grade = self.cleaned_data.get('grade')
        if grade < 0 or grade > 100:
            raise forms.ValidationError("Grade must be between 0 and 100.")
        return grade

    def clean_absences(self):
        absences = self.cleaned_data.get('absences')
        if absences < 0:
            raise forms.ValidationError("Absences cannot be negative.")
        return absences

    def clean_participation(self):
        participation = self.cleaned_data.get('participation')
        if participation < 0:
            raise forms.ValidationError("Participation cannot be negative.")
        return participation

class ResetPasswordForm(forms.Form):
    new_password = forms.CharField(
        widget=forms.PasswordInput(attrs={'class': 'form-control bg-card text-main border-color'}), 
        required=True
    )
