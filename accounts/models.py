from django.db import models
from django.contrib.auth.models import User
from django.db.models.signals import post_save
from django.dispatch import receiver


class UserProfile(models.Model):
    ROLE_CHOICES = (
        ('TEACHER', 'Teacher'),
        ('STUDENT', 'Student'),
    )
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    role = models.CharField(max_length=10, choices=ROLE_CHOICES, default='STUDENT')

    def __str__(self):
        return f"{self.user.username} - {self.role}"
    
    def is_teacher(self):
        return self.role == 'TEACHER'
        
    def is_student(self):
        return self.role == 'STUDENT'

@receiver(post_save, sender=User)
def create_user_profile(sender, instance, created, **kwargs):
    if created:
        role = 'TEACHER' if instance.is_superuser or instance.is_staff else 'STUDENT'
        UserProfile.objects.create(user=instance, role=role)

@receiver(post_save, sender=User)
def save_user_profile(sender, instance, **kwargs):
    if not hasattr(instance, 'profile'):
        role = 'TEACHER' if instance.is_superuser or instance.is_staff else 'STUDENT'
        UserProfile.objects.create(user=instance, role=role)
    else:
        instance.profile.save()
