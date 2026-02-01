from django.contrib.auth.models import Group
from django.core.management import BaseCommand
from django.contrib.auth.models import Permission


class Command(BaseCommand):
    def handle(self, *args, **options):
        group_name = "Модераторы"
        group, created = Group.objects.get_or_create(name=group_name)

        if created:
            self.stdout.write(
                self.style.SUCCESS(f'Группа "{group_name}" успешно создана.')
            )
        else:
            self.stdout.write(f'Группа "{group_name}" уже существует.')

        # Добавление разрешений
        permissions = [
            "view_all_clients",
            "view_all_messages",
            "view_all_mailings",
            "disable_mailing",
            "view_all_messages",
        ]
        for perm in permissions:
            permission = Permission.objects.get(perm)
            group.permissions.add(permission)

        self.stdout.write(
            self.style.SUCCESS(f'Права для группы "{group_name}" успешно добавлены.')
        )
