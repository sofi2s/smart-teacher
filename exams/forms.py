from django import forms
from .models import Exam, Question

class ExamForm(forms.ModelForm):
    class Meta:
        model = Exam
        fields = ['title', 'course', 'difficulty']
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control bg-card text-main border-color', 'placeholder': 'Enter Exam Title'}),
            'course': forms.Select(attrs={'class': 'form-select bg-card text-main border-color'}),
            'difficulty': forms.Select(choices=[
                ('Beginner', 'Beginner'),
                ('Intermediate', 'Intermediate'),
                ('Advanced', 'Advanced'),
            ], attrs={'class': 'form-select bg-card text-main border-color'})
        }

class QuestionForm(forms.ModelForm):
    class Meta:
        model = Question
        fields = ['question_text', 'option_a', 'option_b', 'option_c', 'option_d', 'correct_answer', 'difficulty']
        widgets = {
            'question_text': forms.Textarea(attrs={'class': 'form-control bg-card text-main border-color', 'rows': 3, 'placeholder': 'Enter question text...'}),
            'option_a': forms.TextInput(attrs={'class': 'form-control bg-card text-main border-color', 'placeholder': 'Option A'}),
            'option_b': forms.TextInput(attrs={'class': 'form-control bg-card text-main border-color', 'placeholder': 'Option B'}),
            'option_c': forms.TextInput(attrs={'class': 'form-control bg-card text-main border-color', 'placeholder': 'Option C'}),
            'option_d': forms.TextInput(attrs={'class': 'form-control bg-card text-main border-color', 'placeholder': 'Option D'}),
            'correct_answer': forms.Select(attrs={'class': 'form-select bg-card text-main border-color'}),
            'difficulty': forms.Select(choices=[
                ('Easy', 'Easy'),
                ('Medium', 'Medium'),
                ('Hard', 'Hard'),
            ], attrs={'class': 'form-select bg-card text-main border-color'})
        }
