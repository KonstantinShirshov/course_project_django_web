from django.db import models
from django.contrib.auth.models import AbstractUser


class User(AbstractUser):
    """Класс, описывающий модель пользователя"""

    username = None
    email = models.EmailField(unique=True, verbose_name="электронный адрес почты")

    phone = models.CharField(
        max_length=35, blank=True, null=True, verbose_name="телефон"
    )
    country = models.CharField(
        max_length=50, blank=True, null=True, verbose_name="страна"
    )
    avatar = models.ImageField(
        upload_to="users/", blank=True, null=True, verbose_name="аватар"
    )

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = []

    class Meta:
        verbose_name = "Пользователь"
        verbose_name_plural = "Пользователи"

    def __str__(self):
        return self.email
