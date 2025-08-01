from django.core.management.base import BaseCommand
from django.contrib.auth.models import Group, Permission
from django.contrib.contenttypes.models import ContentType
from news.models import Post


class Command(BaseCommand):
    help = 'Создание групп пользователей и назначение прав'

    def handle(self, *args, **options):
        # Создание группы common
        common_group, created = Group.objects.get_or_create(name='common')
        if created:
            self.stdout.write(f'Группа "common" создана')
        else:
            self.stdout.write(f'Группа "common" уже существует')

        # Создание группы authors
        authors_group, created = Group.objects.get_or_create(name='authors')
        if created:
            self.stdout.write(f'Группа "authors" создана')
        else:
            self.stdout.write(f'Группа "authors" уже существует')

        # Назначение прав группе authors
        content_type = ContentType.objects.get_for_model(Post)
        permissions = Permission.objects.filter(content_type=content_type)
        
        for permission in permissions:
            authors_group.permissions.add(permission)
            self.stdout.write(f'Право "{permission.name}" добавлено в группу authors')

        self.stdout.write(
            self.style.SUCCESS('Группы пользователей настроены успешно')
        )
