from django.db import models
from django.utils import timezone

from users.models import User


class Client(models.Model):
    """Класс, описывающий модель клиента(получателя рассылки)."""

    email = models.EmailField(
        unique=True, verbose_name="Электронная почта"
    )  # Уникальный email
    full_name = models.CharField(
        max_length=255, verbose_name="Полное имя клиента"
    )  # Полное имя
    comment = models.TextField(
        blank=True, null=True, verbose_name="Комментарий"
    )  # Комментарий (необязательное поле)
    owner = models.ForeignKey(
        User, on_delete=models.CASCADE, blank=True, null=True
    )  # Владелец

    class Meta:
        verbose_name = "Клиент"
        verbose_name_plural = "Клиенты"
        ordering = ["email", "full_name", "comment"]
        permissions = [
            ("view_all_clients", "Может просматривать всех клиентов"),
        ]

    def __str__(self):
        return self.full_name


class Message(models.Model):
    """Класс, описывающий модель сообщения."""

    subject = models.CharField(
        max_length=255, verbose_name="Тема сообщения"
    )  # Тема сообщения
    body = models.TextField(verbose_name="Тело сообщения")  # Тело сообщения
    owner = models.ForeignKey(
        User, on_delete=models.CASCADE, blank=True, null=True
    )  # Владелец

    class Meta:
        verbose_name = "Сообщение"
        verbose_name_plural = "Сообщения"
        ordering = ["subject"]
        permissions = [
            ("view_all_messages", "Может просматривать все сообщения"),
        ]

    def __str__(self):
        return self.subject


class Mailing(models.Model):
    """Класс, описывающий модель рассылки."""

    STATUS_CHOICES = [
        ("created", "Создана"),
        ("started", "Запущена"),
        ("completed", "Завершена"),
    ]

    subject = models.CharField(
        max_length=255, verbose_name="Тема рассылки"
    )  # Тема рассылки
    start_time = models.DateTimeField()  # Дата и время первой отправки
    end_time = models.DateTimeField()  # Дата и время окончания отправки
    status = models.CharField(
        max_length=20, choices=STATUS_CHOICES, default="created"
    )  # Статус рассылки
    message = models.ForeignKey(
        Message, on_delete=models.CASCADE
    )  # Сообщение для отправки
    recipients = models.ManyToManyField(
        Client, related_name="mailing"
    )  # Получатели рассылки
    owner = models.ForeignKey(
        User, on_delete=models.CASCADE, blank=True, null=True
    )  # Владелец

    class Meta:
        verbose_name = "Рассылка"
        verbose_name_plural = "Рассылки"
        permissions = [
            ("view_all_mailings", "Может просматривать все рассылки"),
            ("disable_mailing", "Может отключать рассылки"),
        ]

    def __str__(self):
        return self.subject

    def update_status(self):
        """Обновляет статус рассылки на основе текущего времени."""
        now = timezone.now()
        new_status = None

        if now < self.start_time:
            new_status = "created"
        elif self.start_time <= now <= self.end_time:
            new_status = "started"
        else:
            new_status = "completed"

        # Обновляем статус только если он изменился
        if self.status != new_status:
            self.status = new_status
            Mailing.objects.filter(pk=self.pk).update(status=new_status)
            # Обновляем поле status текущего объекта
            self.status = new_status


class Attempt(models.Model):
    """Класс, описывающий модель попытки рассылки."""

    STATUS_CHOICES = [
        ("Успешно", "Успешно"),
        ("Не успешно", "Не успешно"),
    ]

    mailing = models.ForeignKey(
        Mailing, on_delete=models.CASCADE, related_name="attempts"
    )  # Внешний ключ на рассылку
    attempt_time = models.DateTimeField(default=timezone.now)  # Дата и время попытки
    client = models.ForeignKey(
        Client,
        on_delete=models.CASCADE,
        verbose_name="Получатель",
        null=True,
        blank=True,
    )
    status = models.CharField(max_length=50, choices=STATUS_CHOICES)  # Статус
    server_response = models.TextField(null=True, blank=True)  # Ответ почтового сервера
    owner = models.ForeignKey(
        User, on_delete=models.CASCADE, blank=True, null=True
    )  # Владелец

    class Meta:
        verbose_name = "Попытка"
        verbose_name_plural = "Попытки"
        ordering = [
            "-attempt_time",
        ]
        permissions = [
            ("view_all_attempts", "Может просматривать все попытки"),
        ]
