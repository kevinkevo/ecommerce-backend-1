from django.contrib.auth.models import AbstractUser
from django.db import models

class CustomUser(AbstractUser):
    ROLE_CHOICES = (
        ('admin', 'Admin'),
        ('customer', 'Customer'),
    )
    phone = models.CharField(max_length=15, blank=True)
    address = models.CharField(max_length=255, blank=True)  # Changed from TextField
    language = models.CharField(max_length=2, choices=[('en', 'English'), ('sw', 'Swahili')], default='en')
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='customer')  # Increased max_length
    loyalty_points = models.IntegerField(default=0, null=True, blank=True)  # Added for UserSerializer

    def __str__(self):
        return self.username