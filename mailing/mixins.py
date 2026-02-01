from django.contrib.auth.mixins import LoginRequiredMixin
from django.http import HttpResponseForbidden


class OwnerOrManagerRequiredMixin(LoginRequiredMixin):
    """Базовый миксин для проверки, что пользователь - владелец или менеджер"""

    def get_queryset(self):
        """Возвращает queryset в зависимости от роли пользователя"""
        queryset = super().get_queryset()
        print(queryset)
        if self.is_moderator():
            return queryset.all()
        return queryset.filter(
            owner=self.request.user
        )  # Пользователь видит только свои

    def is_moderator(self):
        """Проверяет, является ли пользователь модератором"""
        return self.request.user.groups.filter(name="Модераторы").exists()

    def dispatch(self, request, *args, **kwargs):
        """Проверяем права доступа перед выполнением действия"""
        # Для GET запросов (просмотр) разрешаем модераторам
        if request.method == "GET":
            return super().dispatch(request, *args, **kwargs)

        # Для POST, PUT, DELETE запросов (изменение данных)
        # запрещаем модераторам, если это не разрешено
        if self.is_moderator():
            return HttpResponseForbidden(
                "Модераторы не могут создавать, редактировать или удалять клиентов"
            )

        return super().dispatch(request, *args, **kwargs)
