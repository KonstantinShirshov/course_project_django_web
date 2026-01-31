from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.http import HttpResponseForbidden
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse_lazy
from django.views import View
from django.views.generic import ListView, DetailView, UpdateView
from django.views.generic.edit import CreateView
from django.core.mail import send_mail
from .forms import UserRegisterForm, UserModeratorForm
from .models import User


class RegisterView(CreateView):
    template_name = 'users/register.html'
    form_class = UserRegisterForm
    success_url = reverse_lazy('users:login')

    def form_valid(self, form):
        user = form.save()
        self.send_welcome_email(user.email)
        return super().form_valid(form)

    def send_welcome_email(self, user_email):
        subject = 'Добро пожаловать в наш сервис'
        message = 'Спасибо, что зарегистрировались в нашем сервисе!'
        from_email = 'ska8766@yandex.ru'
        recipient_list = [user_email]
        send_mail(subject, message, from_email, recipient_list)


class UserListView(LoginRequiredMixin, ListView):
    model = User
    template_name = 'users/users_list.html'
    context_object_name = 'users'


class UserDetailView(LoginRequiredMixin, DetailView):
    model = User
    template_name = 'users/user_detail.html'
    context_object_name = 'user'


class UserModeratorView(LoginRequiredMixin, View):
    model = User
    success_url = ('users:users_list')

    def is_moderator(self):
        """Проверяет, является ли пользователь модератором"""
        return self.request.user.groups.filter(name='Модераторы').exists()

    def dispatch(self, request, *args, **kwargs):
        if not self.is_moderator():
            return HttpResponseForbidden("У вас нет прав для выполнения этого действия.")
        return super().dispatch(request, *args, **kwargs)

    def get_success_url(self):
        # Возвращаем URL для перенаправления после успешного действия
        return reverse_lazy('users:users_list')

    def post(self, request, *args, **kwargs):
        """Блокировка пользователя"""
        user = get_object_or_404(User, pk=kwargs.get('pk'))
        user.is_active = False
        user.save()

        messages.success(request, f'Пользователь {user.username} заблокирован')
        return redirect(self.get_success_url())