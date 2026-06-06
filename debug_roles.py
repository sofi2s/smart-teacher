import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'smart_student_system.settings')
django.setup()

from django.contrib.auth.models import User
from accounts.models import UserProfile

for profile in UserProfile.objects.all():
    print(f"User: {profile.user.username}, Role: '{profile.role}'")
    
for user in User.objects.all():
    if not hasattr(user, 'profile'):
        print(f"User {user.username} has NO profile.")
