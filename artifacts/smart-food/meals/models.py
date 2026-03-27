from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone

MEAL_TYPE_CHOICES = [
    ('breakfast', 'Breakfast'),
    ('lunch', 'Lunch'),
    ('dinner', 'Dinner'),
]

STATUS_CHOICES = [
    ('booked', 'Booked'),
    ('cancelled', 'Cancelled'),
    ('consumed', 'Consumed'),
]

class MealBooking(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='bookings')
    date = models.DateField()
    meal_type = models.CharField(max_length=20, choices=MEAL_TYPE_CHOICES)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='booked')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        # Prevent duplicate bookings for same user, date, and meal type
        unique_together = ['user', 'date', 'meal_type']
        ordering = ['-date', 'meal_type']

    def __str__(self):
        return f"{self.user.username} - {self.meal_type} on {self.date}"


class MenuItem(models.Model):
    meal_type = models.CharField(max_length=20, choices=MEAL_TYPE_CHOICES)
    name = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    day_of_week = models.IntegerField(choices=[
        (0, 'Monday'), (1, 'Tuesday'), (2, 'Wednesday'),
        (3, 'Thursday'), (4, 'Friday'), (5, 'Saturday'), (6, 'Sunday')
    ])

    def __str__(self):
        return f"{self.get_day_of_week_display()} {self.meal_type}: {self.name}"
