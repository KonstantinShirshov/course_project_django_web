class StatisticsView(LoginRequiredMixin, TemplateView):
    """Представление для статистики"""
    template_name = 'mailing/statistics.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.request.user

        if user.is_staff:
            # Статистика для менеджера
            context['total_users'] = User.objects.count()
            context['total_mailings'] = Mailing.objects.count()
            context['active_mailings'] = Mailing.objects.filter(status='started', is_active=True).count()
            context['disabled_mailings'] = Mailing.objects.filter(is_active=False).count()
            context['total_clients'] = Client.objects.count()
        else:
            # Статистика для пользователя
            context['user_mailings'] = Mailing.objects.filter(owner=user).count()
            context['user_active_mailings'] = Mailing.objects.filter(
                owner=user,
                status='started',
                is_active=True
            ).count()
            context['user_clients'] = Client.objects.filter(owner=user).count()
            context['user_attempts'] = Attempt.objects.filter(mailing__owner=user).count()

        return context


class MailingStatisticsView(LoginRequiredMixin, TemplateView):
    """Статистика по рассылкам"""
    template_name = 'mailing/mailing_statistics.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.request.user

        if user.is_staff:  # Менеджер видит все рассылки
            mailings = Mailing.objects.all()
        else:  # Пользователь видит только свои
            mailings = Mailing.objects.filter(owner=user)

        # Общая статистика
        context['total_mailings'] = mailings.count()
        context['active_mailings'] = mailings.filter(status='started', is_active=True).count()
        context['created_mailings'] = mailings.filter(status='created', is_active=True).count()
        context['completed_mailings'] = mailings.filter(status='completed').count()
        context['disabled_mailings'] = mailings.filter(is_active=False).count()

        # Статистика по статусам
        status_stats = mailings.values('status').annotate(count=Count('id'))
        context['status_stats'] = list(status_stats)

        # Последние 5 рассылок
        context['recent_mailings'] = mailings.order_by('-start_time')[:5]

        return context
