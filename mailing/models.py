from django.db import models
from django.utils import timezone


class Client(models.Model):
    """ Класс, описывающий модель клиента(получателя рассылки). """

    email = models.EmailField(unique=True) # Уникальный email
    full_name = models.CharField(max_length=255) # Полное имя
    comment = models.TextField(blank=True, null=True) # Комментарий (необязательное поле)

    class Meta:
        verbose_name = "Клиент"
        verbose_name_plural = "Клиенты"
        ordering = ["email", "full_name", "comment"]

    def __str__(self):
        return self.full_name


class Message(models.Model):
    """ Класс, описывающий модель сообщения. """

    subject = models.CharField(max_length=255, verbose_name='Тема сообщения')
    body = models.TextField(verbose_name="Тело сообщения")

    class Meta:
        verbose_name = "Сообщение"
        verbose_name_plural = "Сообщения"
        ordering = ["subject"]

    def __str__(self):
        return self.subject

class Mailing(models.Model):
    """ Класс, описывающий модель рассылки. """

    STATUS_CHOICES = [
        ('created', 'Создана'),
        ('started', 'Запущена'),
        ('completed', 'Завершена'),
    ]

    subject = models.CharField(max_length=255)  # Тема рассылки
    start_time = models.DateTimeField()  # Дата и время первой отправки
    end_time = models.DateTimeField()  # Дата и время окончания отправки
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='created')  # Статус рассылки
    message = models.ForeignKey(Message, on_delete=models.CASCADE)  # Сообщение для отправки
    clients = models.ManyToManyField(Client, related_name='mailing')  # Получатели рассылки

    class Meta:
        verbose_name = "Рассылка"
        verbose_name_plural = "Рассылки"


class Attempt(models.Model):
    """ Класс, описывающий модель попытки рассылки. """

    STATUS_CHOICES = [
        ('Успешно', 'Успешно'),
        ('Не успешно', 'Не успешно'),
    ]

    mailing = models.ForeignKey(Mailing, on_delete=models.CASCADE,
                                related_name='attempts')  # Внешний ключ на рассылку
    attempt_time = models.DateTimeField(default=timezone.now)  # Дата и время попытки
    status = models.CharField(max_length=50, choices=STATUS_CHOICES)  # Статус
    server_response = models.TextField(null=True, blank=True)  # Ответ почтового сервера
