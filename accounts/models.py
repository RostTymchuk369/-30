from django.db import models
from django.contrib.auth.models import User


class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    timezone = models.CharField(
        max_length=50, 
        default='Europe/Moscow',
        choices=[
            ('Europe/Moscow', 'Москва'),
            ('Europe/Kiev', 'Киев'),
            ('Europe/London', 'Лондон'),
            ('America/New_York', 'Нью-Йорк'),
            ('Asia/Tokyo', 'Токио'),
        ]
    )
    theme_preference = models.CharField(
        max_length=10,
        choices=[
            ('auto', 'Автоматически'),
            ('light', 'Светлая'),
            ('dark', 'Темная'),
        ],
        default='auto'
    )

    def __str__(self):
        return f'Profile of {self.user.username}'
