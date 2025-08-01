from celery import shared_task
from django.core.mail import EmailMultiAlternatives
from django.template.loader import render_to_string
from django.conf import settings
from django.contrib.auth.models import User
from django.utils import timezone
from datetime import timedelta
from .models import Post, Subscription
import logging

logger = logging.getLogger(__name__)


@shared_task
def send_notification_email(user_email, post_title, post_preview, post_id):
    """Отправка уведомления о новой статье"""
    subject = f'Новая статья: {post_title}'
    text_content = f'Опубликована новая статья: {post_title}\n\n{post_preview}'
    
    html_content = render_to_string('news/notification_email.html', {
        'post_title': post_title,
        'post_preview': post_preview,
        'post_id': post_id,
    })
    
    msg = EmailMultiAlternatives(subject, text_content, settings.DEFAULT_FROM_EMAIL, [user_email])
    msg.attach_alternative(html_content, "text/html")
    msg.send()
    
    logger.info(f'Notification email sent to {user_email} for post: {post_title}')


@shared_task
def send_weekly_newsletter():
    """Еженедельная рассылка новых статей"""
    # Получаем статьи за последнюю неделю
    week_ago = timezone.now() - timedelta(days=7)
    weekly_posts = Post.objects.filter(dateCreation__gte=week_ago)
    
    # Группируем посты по категориям
    posts_by_category = {}
    for post in weekly_posts:
        for category in post.postCategory.all():
            if category not in posts_by_category:
                posts_by_category[category] = []
            posts_by_category[category].append(post)
    
    # Отправляем письма подписчикам каждой категории
    for category, posts in posts_by_category.items():
        subscribers = Subscription.objects.filter(category=category)
        
        for subscription in subscribers:
            subject = f'Еженедельная подборка: {category.name}'
            html_content = render_to_string('news/weekly_newsletter.html', {
                'user': subscription.user,
                'category': category,
                'posts': posts,
            })
            text_content = f'Еженедельная подборка статей по категории {category.name}'
            
            msg = EmailMultiAlternatives(
                subject, 
                text_content, 
                settings.DEFAULT_FROM_EMAIL, 
                [subscription.user.email]
            )
            msg.attach_alternative(html_content, "text/html")
            msg.send()
    
    logger.info('Weekly newsletter sent to all subscribers')
