from django.db import models
from django.core.validators import FileExtensionValidator
from students.models import Course

class Lesson(models.Model):
    title = models.CharField(max_length=200)
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='lessons')
    description = models.TextField()
    pdf_file = models.FileField(
        upload_to='lessons/pdfs/',
        validators=[FileExtensionValidator(allowed_extensions=['pdf'])],
        null=True, blank=True
    )
    video_url = models.URLField(max_length=500, null=True, blank=True)
    content = models.TextField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title
