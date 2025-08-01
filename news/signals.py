from django.db.models.signals import post_save, m2m_changed
from django.dispatch import receiver
from django.contrib.auth.models import User, Group
from django.core.mail import EmailMultiAlternatives
from django.template.loader import render_to_string
from django.conf import settings
from .models import Post, Subscription
from .tasks import send_notification_email
import logging

logger = logging.getLogger(__name__)


@receiver(post_save, sender=User)
def add_user_to_common_group(sender, instance, created, **kwargs):
    if created:
        common_group, created = Group.objects.get_or_create(name='common')
        common_group.user_set.add(instance)
        
        # Отправка приветственного письма
        subject = 'Добро пожаловать на Новостной портал!'
        text_content = f'Привет, {instance.username}! Добро пожаловать на наш новостной портал.'
        html_content = render_to_string('news/welcome_email.html', {'user': instance})
        
        msg = EmailMultiAlternatives(subject, text_content, settings.DEFAULT_FROM_EMAIL, [instance.email])
        msg.attach_alternative(html_content, "text/html")
        msg.send()
        
        logger.info(f'Welcome email sent to {instance.email}')


@receiver(m2m_changed, sender=Post.postCategory.through)
def notify_subscribers(sender, instance, action, pk_set, **kwargs):
    if action == 'post_add':
        # Отправляем уведомления подписчикам при добавлении новой статьи
        for category_id in pk_set:
            subscribers = Subscription.objects.filter(category_id=category_id)
            for subscription in subscribers:
                send_notification_email.delay(
                    subscription.user.email,
                    instance.title,
                    instance.preview(),
                    instance.id
                )
        
        logger.info(f'Notification emails queued for post: {instance.title}')
        
