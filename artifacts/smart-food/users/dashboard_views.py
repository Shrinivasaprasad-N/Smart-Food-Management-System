from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.db.models import Sum, Count
from django.utils import timezone
from datetime import timedelta, date
from meals.models import MealBooking
from inventory.models import FoodItem
from waste.models import WasteLog
from surplus.models import SurplusFood

@login_required
def dashboard_view(request):
    """Route users to appropriate dashboard based on role."""
    try:
        role = request.user.profile.role
    except:
        role = 'student'
    
    if role == 'admin':
        return admin_stats(request)
    elif role == 'ngo':
        return ngo_dashboard(request)
    else:
        return student_dashboard(request)

@login_required
def student_dashboard(request):
    today = timezone.now().date()
    bookings = MealBooking.objects.filter(user=request.user).order_by('-date')[:10]
    today_bookings = MealBooking.objects.filter(user=request.user, date=today)
    
    context = {
        'bookings': bookings,
        'today_bookings': today_bookings,
        'today': today,
        'role': 'student',
    }
    return render(request, 'dashboard/student.html', context)

@login_required
def canteen_dashboard(request):
    today = timezone.now().date()
    
    # Today's total bookings
    today_total = MealBooking.objects.filter(date=today, status='booked').count()
    today_breakfast = MealBooking.objects.filter(date=today, meal_type='breakfast', status='booked').count()
    today_lunch = MealBooking.objects.filter(date=today, meal_type='lunch', status='booked').count()
    today_dinner = MealBooking.objects.filter(date=today, meal_type='dinner', status='booked').count()
    
    # Demand prediction: average of last 3 days bookings
    last_3_days = []
    for i in range(1, 4):
        day = today - timedelta(days=i)
        count = MealBooking.objects.filter(date=day, status='booked').count()
        last_3_days.append(count)
    
    avg_demand = sum(last_3_days) / 3 if last_3_days else 0
    predicted_demand = round(avg_demand)
    
    # Expiring inventory items
    expiring_items = FoodItem.objects.filter(
        expiry_date__lte=today + timedelta(days=2),
        expiry_date__gte=today
    )
    
    # Last 7 days bookings for trend
    daily_bookings = []
    for i in range(6, -1, -1):
        day = today - timedelta(days=i)
        count = MealBooking.objects.filter(date=day, status='booked').count()
        daily_bookings.append({'date': day.strftime('%d %b'), 'count': count})
    
    context = {
        'today': today,
        'today_total': today_total,
        'today_breakfast': today_breakfast,
        'today_lunch': today_lunch,
        'today_dinner': today_dinner,
        'predicted_demand': predicted_demand,
        'last_3_days': last_3_days,
        'expiring_items': expiring_items,
        'daily_bookings': daily_bookings,
        'role': 'admin',
    }
    return render(request, 'dashboard/canteen.html', context)

@login_required
def admin_stats(request):
    """Admin dashboard with full statistics."""
    today = timezone.now().date()
    
    # Meal stats
    total_bookings = MealBooking.objects.filter(status='booked').count()
    today_bookings = MealBooking.objects.filter(date=today, status='booked').count()
    
    # Waste stats
    total_waste = WasteLog.objects.aggregate(total=Sum('quantity'))['total'] or 0
    edible_waste = WasteLog.objects.filter(category='edible').aggregate(total=Sum('quantity'))['total'] or 0
    inedible_waste = WasteLog.objects.filter(category='inedible').aggregate(total=Sum('quantity'))['total'] or 0
    
    # Cost savings simulation
    # Assume average meal cost is 50, and 30% waste reduction achieved
    avg_meal_cost = 50
    waste_reduction_pct = 30  # simulated
    reduced_waste = float(total_waste) * 0.3
    cost_saved = reduced_waste * avg_meal_cost
    
    # Surplus stats
    total_surplus = SurplusFood.objects.count()
    collected_surplus = SurplusFood.objects.filter(status='collected').count()
    
    # Inventory alerts
    expiring_items = FoodItem.objects.filter(
        expiry_date__lte=today + timedelta(days=2),
        expiry_date__gte=today
    ).count()
    expired_items = FoodItem.objects.filter(expiry_date__lt=today).count()
    
    # Demand prediction (last 3 days avg)
    last_3_days_total = 0
    for i in range(1, 4):
        day = today - timedelta(days=i)
        last_3_days_total += MealBooking.objects.filter(date=day, status='booked').count()
    predicted_demand = round(last_3_days_total / 3)
    
    # Recent waste logs
    recent_waste = WasteLog.objects.order_by('-date')[:5]
    
    # Last 7 days waste trend
    waste_trend = []
    for i in range(6, -1, -1):
        day = today - timedelta(days=i)
        qty = WasteLog.objects.filter(date=day).aggregate(total=Sum('quantity'))['total'] or 0
        waste_trend.append({'date': day.strftime('%d %b'), 'quantity': float(qty)})
    
    context = {
        'total_bookings': total_bookings,
        'today_bookings': today_bookings,
        'total_waste': total_waste,
        'edible_waste': edible_waste,
        'inedible_waste': inedible_waste,
        'waste_reduction_pct': waste_reduction_pct,
        'cost_saved': cost_saved,
        'total_surplus': total_surplus,
        'collected_surplus': collected_surplus,
        'expiring_items': expiring_items,
        'expired_items': expired_items,
        'predicted_demand': predicted_demand,
        'recent_waste': recent_waste,
        'waste_trend': waste_trend,
        'role': 'admin',
    }
    return render(request, 'dashboard/admin.html', context)

@login_required
def ngo_dashboard(request):
    available_surplus = SurplusFood.objects.filter(status='available')
    my_requests = SurplusFood.objects.filter(requested_by=request.user)
    context = {
        'available_surplus': available_surplus,
        'my_requests': my_requests,
        'role': 'ngo',
    }
    return render(request, 'dashboard/ngo.html', context)
