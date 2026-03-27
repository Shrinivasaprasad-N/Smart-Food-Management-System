from django.db import models
from django.contrib.auth.models import User

# Role choices for user profiles
ROLE_CHOICES = [
    ('student', 'Student'),
    ('admin', 'Admin/Canteen Staff'),
    ('ngo', 'NGO'),
]

class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='student')
    phone = models.CharField(max_length=15, blank=True)
    organization = models.CharField(max_length=100, blank=True, help_text="For NGO users")

    def __str__(self):
        return f"{self.user.username} ({self.role})"

    def is_student(self):
        return self.role == 'student'

    def is_admin(self):
        return self.role == 'admin'

    def is_ngo(self):
        return self.role == 'ngo'
