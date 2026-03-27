from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from .models import SurplusFood
from .forms import SurplusFoodForm

@login_required
def surplus_list(request):
    available = SurplusFood.objects.filter(status='available')
    requested = SurplusFood.objects.filter(status='requested')
    collected = SurplusFood.objects.filter(status='collected')
    
    # Check if NGO user
    try:
        is_ngo = request.user.profile.role == 'ngo'
    except:
        is_ngo = False
    
    context = {
        'available': available,
        'requested': requested,
        'collected': collected,
        'is_ngo': is_ngo,
    }
    return render(request, 'surplus/list.html', context)

@login_required
def add_surplus(request):
    if request.method == 'POST':
        form = SurplusFoodForm(request.POST)
        if form.is_valid():
            surplus = form.save(commit=False)
            surplus.added_by = request.user
            surplus.save()
            messages.success(request, 'Surplus food entry added successfully.')
            return redirect('surplus_list')
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        form = SurplusFoodForm()
    return render(request, 'surplus/add_surplus.html', {'form': form})

@login_required
def request_surplus(request, surplus_id):
    """NGO requests a surplus food item."""
    surplus = get_object_or_404(SurplusFood, id=surplus_id, status='available')
    surplus.status = 'requested'
    surplus.requested_by = request.user
    surplus.date_requested = timezone.now()
    surplus.save()
    messages.success(request, f'You have requested {surplus.food_name}. Canteen staff will confirm.')
    return redirect('surplus_list')

@login_required
def mark_collected(request, surplus_id):
    """Mark surplus food as collected."""
    surplus = get_object_or_404(SurplusFood, id=surplus_id, status='requested')
    surplus.status = 'collected'
    surplus.date_collected = timezone.now()
    surplus.save()
    messages.success(request, f'{surplus.food_name} marked as collected.')
    return redirect('surplus_list')

@login_required
def delete_surplus(request, surplus_id):
    surplus = get_object_or_404(SurplusFood, id=surplus_id)
    if request.method == 'POST':
        surplus.delete()
        messages.success(request, 'Surplus entry deleted.')
        return redirect('surplus_list')
    return render(request, 'surplus/confirm_delete.html', {'surplus': surplus})
