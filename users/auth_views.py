from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate, get_user_model
from django.contrib.auth.decorators import login_required
from .models import UserProfile, FoodProvider, EmailOTP
from django.contrib import messages
from django.core.mail import send_mail
from django.conf import settings
import random
import string

User = get_user_model()

def generate_otp():
    return ''.join(random.choices(string.digits, k=6))

def send_otp_email(email, otp):
    subject = "Your SmartFood Verification Code"
    message = f"Your verification code is: {otp}. It will expire in 5 minutes."
    from_email = settings.DEFAULT_FROM_EMAIL
    send_mail(subject, message, from_email, [email])

@login_required
def role_selection(request):
    profile = request.user.profile
    
    if profile.role != 'pending':
        return redirect('dashboard')
        
    if request.method == 'POST':
        role = request.POST.get('role')
        if role in dict(UserProfile._meta.get_field('role').choices):
            profile.role = role
            
            # Additional logic for students (selecting a provider)
            if role == 'student':
                provider_id = request.POST.get('food_provider')
                if provider_id:
                    profile.food_provider_id = provider_id
            
            # Additional logic for NGO
            if role == 'ngo':
                profile.organization = request.POST.get('organization', '')
                
            profile.save()
            messages.success(request, f"Welcome onboard! Your role as {role} has been set.")
            return redirect('dashboard')
        else:
            messages.error(request, "Invalid role selected.")
            
    campus_providers = FoodProvider.objects.filter(provider_type__in=['canteen', 'hostel', 'mess'])
    return render(request, 'users/role_selection.html', {
        'campus_providers': campus_providers,
        'roles': [r for r in UserProfile._meta.get_field('role').choices if r[0] != 'pending' and r[0] != 'admin']
    })

def verify_otp(request):
    user_id = request.session.get('pending_user_id')
    if not user_id:
        return redirect('login')
        
    user = get_object_or_404(User, id=user_id)
    
    if request.method == 'POST':
        otp_input = request.POST.get('otp')
        otp_record = EmailOTP.objects.filter(email=user.email, otp_code=otp_input).last()
        
        if otp_record and otp_record.is_valid():
            otp_record.is_verified = True
            otp_record.save()
            
            # Successful verification - login the user
            login(request, user, backend='django.contrib.auth.backends.ModelBackend')
            del request.session['pending_user_id']
            
            messages.success(request, f"Welcome back, {user.username}!")
            return redirect('dashboard') # Middleware will handle role selection if needed
        else:
            messages.error(request, "Invalid or expired OTP code.")
            
    return render(request, 'users/verify_otp.html', {'email': user.email})

def resend_otp(request):
    user_id = request.session.get('pending_user_id')
    if not user_id:
        return redirect('login')
        
    user = get_object_or_404(User, id=user_id)
    otp = generate_otp()
    EmailOTP.objects.create(email=user.email, otp_code=otp)
    send_otp_email(user.email, otp)
    
    messages.info(request, "A new verification code has been sent to your email.")
    return redirect('verify_otp')
