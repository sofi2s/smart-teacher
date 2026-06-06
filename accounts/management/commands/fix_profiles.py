from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from accounts.models import UserProfile

class Command(BaseCommand):
    help = 'Fix missing UserProfiles for existing users'

    def handle(self, *args, **options):
        users = User.objects.all()
        created_count = 0
        for user in users:
            if not hasattr(user, 'profile'):
                role = 'TEACHER' if user.is_superuser or user.is_staff else 'STUDENT'
                UserProfile.objects.create(user=user, role=role)
                self.stdout.write(self.style.SUCCESS(f'Created {role} profile for user: {user.username}'))
                created_count += 1
        
        self.stdout.write(self.style.SUCCESS(f'Finished fixing profiles. Created {created_count} profiles.'))
