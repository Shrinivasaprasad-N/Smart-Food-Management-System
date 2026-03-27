from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm
from .models import UserProfile

ROLE_CHOICES = [
    ('student', 'Student'),
    ('admin', 'Admin/Canteen Staff'),
    ('ngo', 'NGO'),
]

class RegisterForm(UserCreationForm):
    email = forms.EmailField(required=True)
    role = forms.ChoiceField(choices=ROLE_CHOICES)
    phone = forms.CharField(max_length=15, required=False)
    organization = forms.CharField(max_length=100, required=False, help_text="Required for NGO users")

    class Meta:
        model = User
        fields = ['username', 'email', 'first_name', 'last_name', 'password1', 'password2']

    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data['email']
        if commit:
            user.save()
            UserProfile.objects.create(
                user=user,
                role=self.cleaned_data['role'],
                phone=self.cleaned_data.get('phone', ''),
                organization=self.cleaned_data.get('organization', '')
            )
        return user
