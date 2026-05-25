from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    ADMIN = 'Admin'
    COLLECTOR = 'Collector'
    CASHIER = 'Cashier'

    ROLE_CHOICES = [
        (ADMIN, 'Admin'),
        (COLLECTOR, 'Collector'),
        (CASHIER, 'Cashier'),
    ]

    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default=CASHIER)

    class Meta:
        db_table = 'users'

    def __str__(self):
        return f'{self.username} ({self.role})'
