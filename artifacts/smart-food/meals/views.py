from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from .models import MealBooking, MenuItem
from .forms import MealBookingForm

@login_required
def book_meal(request):
    if request.method == 'POST':
        form = MealBookingForm(request.POST)
        if form.is_valid():
            booking = form.save(commit=False)
            booking.user = request.user
            try:
                booking.save()
                messages.success(request, f'Meal booked: {booking.get_meal_type_display()} on {booking.date}')
                return redirect('my_bookings')
            except Exception:
                messages.error(request, 'You have already booked this meal for this date.')
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        form = MealBookingForm(initial={'date': timezone.now().date()})
    
    # Get today's menu
    today = timezone.now().date()
    day_of_week = today.weekday()
    menu_items = MenuItem.objects.filter(day_of_week=day_of_week)
    
    context = {'form': form, 'menu_items': menu_items, 'today': today}
    return render(request, 'meals/book_meal.html', context)

@login_required
def my_bookings(request):
    bookings = MealBooking.objects.filter(user=request.user).order_by('-date')
    return render(request, 'meals/my_bookings.html', {'bookings': bookings})

@login_required
def cancel_booking(request, booking_id):
    booking = get_object_or_404(MealBooking, id=booking_id, user=request.user)
    if booking.date >= timezone.now().date():
        booking.status = 'cancelled'
        booking.save()
        messages.success(request, 'Booking cancelled successfully.')
    else:
        messages.error(request, 'Cannot cancel past bookings.')
    return redirect('my_bookings')

@login_required
def meal_menu(request):
    today = timezone.now().date()
    day_of_week = today.weekday()
    # Get menu for current and next 3 days
    menus = {}
    day_names = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
    for i in range(4):
        d = today.weekday() + i
        if d > 6:
            d -= 7
        day_items = MenuItem.objects.filter(day_of_week=d)
        menus[day_names[d]] = day_items
    
    return render(request, 'meals/menu.html', {'menus': menus, 'today': today})
