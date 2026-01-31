from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.core.mail import send_mail
from django.http import HttpResponseForbidden
from django.shortcuts import render, redirect
from django.urls import reverse_lazy
from django.utils import timezone
from django.utils.decorators import method_decorator
from django.views import View
from django.views.decorators.cache import cache_page
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView

from config import settings
from config.settings import CACHE_ENABLED
from mailing.forms import ClientForm, MessageForm, MailingForm
from mailing.mixins import OwnerOrManagerRequiredMixin
from mailing.models import Client, Mailing, Message, Attempt


def home(request):
    total_mailings = Mailing.objects.count()  # Количество всех рассылок
    active_mailings = Mailing.objects.filter(status='Запущена').count()  # Количество активных рассылок
    unique_clients = Mailing.objects.values('recipients').distinct().count()  # Количество уникальных получателей

    context = {
        'total_mailings': total_mailings,
        'active_mailings': active_mailings,
        'unique_clients': unique_clients,
    }

    return render(request, 'mailing/home.html', context)


# @method_decorator(cache_page(60*15), name='dispatch')
class ClientListView(OwnerOrManagerRequiredMixin, ListView):
    model = Client
    template_name = 'mailing/clients_list.html'
    context_object_name = 'clients'


class ClientDetailView(OwnerOrManagerRequiredMixin, DetailView):
    model = Client
    template_name = 'mailing/client_detail.html'
    context_object_name = 'client'


class ClientCreateView(OwnerOrManagerRequiredMixin, CreateView):
    model = Client
    form_class = ClientForm
    template_name = 'mailing/client_form.html'
    success_url = reverse_lazy('mailing:clients_list')

    def form_valid(self, form):
        """ Присваиваем текущего пользователя полю owner """
        form.instance.owner = self.request.user
        return super().form_valid(form)


class ClientUpdateView(OwnerOrManagerRequiredMixin, UpdateView):
    model = Client
    form_class = ClientForm
    template_name = 'mailing/client_form.html'
    success_url = reverse_lazy('mailing:clients_list')

    def post(self, request, *args, **kwargs):
        self.object = self.get_object()
        if self.object.owner != request.user:
            return HttpResponseForbidden("У вас нет прав для редактирования этого клиента.")
        return super().post(request, *args, **kwargs)


class ClientDeleteView(OwnerOrManagerRequiredMixin, DeleteView):
    model = Client
    template_name = 'mailing/client_confirm_delete.html'
    success_url = reverse_lazy('mailing:clients_list')


# @method_decorator(cache_page(60*15), name='dispatch')
class MessageListView(OwnerOrManagerRequiredMixin, ListView):
    model = Message
    template_name = 'mailing/messages_list.html'
    context_object_name = 'messages'


class MessageDetailView(OwnerOrManagerRequiredMixin, DetailView):
    model = Message
    template_name = 'mailing/message_detail.html'
    context_object_name = 'message'


class MessageCreateView(OwnerOrManagerRequiredMixin, CreateView):
    model = Message
    form_class = MessageForm
    template_name = 'mailing/message_form.html'
    success_url = reverse_lazy('mailing:messages_list')

    def form_valid(self, form):
        """ Присваиваем текущего пользователя полю owner """
        form.instance.owner = self.request.user
        return super().form_valid(form)


class MessageUpdateView(OwnerOrManagerRequiredMixin, UpdateView):
    model = Message
    form_class = MessageForm
    template_name = 'mailing/message_form.html'
    success_url = reverse_lazy('mailing:messages_list')


class MessageDeleteView(OwnerOrManagerRequiredMixin, DeleteView):
    model = Message
    template_name = 'mailing/message_confirm_delete.html'
    success_url = reverse_lazy('mailing:messages_list')


# @method_decorator(cache_page(60*15), name='dispatch')
class MailingListView(OwnerOrManagerRequiredMixin, ListView):
    model = Mailing
    template_name = 'mailing/mailings_list.html'
    context_object_name = 'mailings'


class MailingDetailView(OwnerOrManagerRequiredMixin, DetailView):
    model = Mailing
    template_name = 'mailing/mailing_detail.html'
    context_object_name = 'mailing'

    def get_object(self, queryset=None):
        obj = super().get_object(queryset)
        obj.update_status()
        return obj


class MailingCreateView(OwnerOrManagerRequiredMixin, CreateView):
    model = Mailing
    form_class = MailingForm
    template_name = 'mailing/mailing_form.html'
    success_url = reverse_lazy('mailing:mailings_list')

    def form_valid(self, form):
        """ Присваиваем текущего пользователя полю owner """
        form.instance.owner = self.request.user
        return super().form_valid(form)


class MailingUpdateView(OwnerOrManagerRequiredMixin, UpdateView):
    model = Mailing
    form_class = MailingForm
    template_name = 'mailing/mailing_form.html'
    success_url = reverse_lazy('mailing:mailings_list')


class MailingDeleteView(OwnerOrManagerRequiredMixin, DeleteView):
    model = Mailing
    template_name = 'mailing/mailing_confirm_delete.html'
    success_url = reverse_lazy('mailing:mailings_list')


class AttemptListView(OwnerOrManagerRequiredMixin, ListView):
    """Представление для списка попыток рассылок"""
    model = Attempt
    template_name = 'mailing/attempts_list.html'
    context_object_name = 'attempts'


@login_required
def send_mailing(request, mailing_id):
    mailing = Mailing.objects.get(id=mailing_id)  # Получаем рассылку
    if mailing.status != 'started':
        messages.error(request, 'Рассылка не запущена!')
        return redirect('mailing:mailings_list')

    message = mailing.message  # Сообщение для рассылки
    recipients = mailing.recipients.all()  # Получаем всех клиентов для рассылки

    for recipient in recipients:
        try:
            # Попытка отправки письма
            send_mail(
                subject=message.subject,
                message=message.body,
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[recipient.email],
            )

            # Если письмо отправлено успешно, создаем запись с успешным статусом
            Attempt.objects.create(
                mailing=mailing,
                owner=request.user,
                attempt_time=timezone.now(),
                client=recipient,
                status='Успешно',
                server_response="Письмо успешно отправлено"
            )

        except Exception as e:
            # В случае ошибки отправки письма, создаем запись с ошибкой
            Attempt.objects.create(
                mailing=mailing,
                owner=request.user,
                attempt_time=timezone.now(),
                client=recipient,
                status='Не успешно',
                server_response=str(e)  # Ответ почтового сервера (ошибка)
            )

    # Обновляем статус рассылки
    mailing.status = 'completed'
    mailing.save()

    messages.success(request, 'Рассылка успешно отправлена!')
    return redirect('mailing:mailings_list')


@login_required
def statistics(request):
    successful_attempts = Attempt.objects.filter(status='Успешно').count()
    failed_attempts = Attempt.objects.filter(status='Не успешно').count()
    total_messages_sent = Attempt.objects.count()

    context = {
        'successful_attempts': successful_attempts,
        'failed_attempts': failed_attempts,
        'total_messages_sent': total_messages_sent,
    }

    return render(request, 'mailing/statistics.html', context)