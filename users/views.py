from django.shortcuts import render, redirect
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .forms import RegisterForm
from .models import UserProfile, EmailOTP
from .auth_views import generate_otp, send_otp_email

def register_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            # Generate and send OTP instead of direct login
            otp = generate_otp()
            EmailOTP.objects.create(email=user.email, otp_code=otp)
            send_otp_email(user.email, otp)
            
            request.session['pending_user_id'] = user.id
            messages.success(request, f'Verification code sent to {user.email}.')
            return redirect('verify_otp')
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        form = RegisterForm()
    return render(request, 'users/register.html', {'form': form})

def login_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = authenticate(username=form.cleaned_data['username'], password=form.cleaned_data['password'])
            if user:
                # Generate and send OTP instead of direct login
                otp = generate_otp()
                EmailOTP.objects.create(email=user.email, otp_code=otp)
                send_otp_email(user.email, otp)
                
                request.session['pending_user_id'] = user.id
                messages.success(request, f'Verification code sent to {user.email}.')
                return redirect('verify_otp')
        else:
            messages.error(request, 'Invalid username or password.')
    else:
        form = AuthenticationForm()
    return render(request, 'users/login.html', {'form': form})

@login_required
def logout_view(request):
    logout(request)
    messages.info(request, 'You have been logged out.')
    return redirect('login')
