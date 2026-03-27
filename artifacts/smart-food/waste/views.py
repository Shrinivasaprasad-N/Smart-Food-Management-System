from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Sum
from django.utils import timezone
from datetime import timedelta
from .models import WasteLog
from .forms import WasteLogForm

@login_required
def waste_list(request):
    logs = WasteLog.objects.all().order_by('-date')
    
    # Stats
    total_waste = logs.aggregate(total=Sum('quantity'))['total'] or 0
    edible_waste = logs.filter(category='edible').aggregate(total=Sum('quantity'))['total'] or 0
    inedible_waste = logs.filter(category='inedible').aggregate(total=Sum('quantity'))['total'] or 0
    
    # Last 7 days trend
    today = timezone.now().date()
    trend = []
    for i in range(6, -1, -1):
        day = today - timedelta(days=i)
        qty = WasteLog.objects.filter(date=day).aggregate(total=Sum('quantity'))['total'] or 0
        trend.append({'date': day.strftime('%d %b'), 'quantity': float(qty)})
    
    context = {
        'logs': logs,
        'total_waste': total_waste,
        'edible_waste': edible_waste,
        'inedible_waste': inedible_waste,
        'trend': trend,
    }
    return render(request, 'waste/list.html', context)

@login_required
def log_waste(request):
    if request.method == 'POST':
        form = WasteLogForm(request.POST, request.FILES)
        if form.is_valid():
            log = form.save(commit=False)
            log.logged_by = request.user.username
            log.save()
            messages.success(request, 'Waste logged successfully.')
            return redirect('waste_list')
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        form = WasteLogForm()
    return render(request, 'waste/log_waste.html', {'form': form})

@login_required
def delete_waste_log(request, log_id):
    log = get_object_or_404(WasteLog, id=log_id)
    if request.method == 'POST':
        log.delete()
        messages.success(request, 'Waste log deleted.')
        return redirect('waste_list')
    return render(request, 'waste/confirm_delete.html', {'log': log})
