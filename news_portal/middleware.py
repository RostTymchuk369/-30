import pytz
from django.utils import timezone
from django.contrib.auth.decorators import login_required
from django.utils.deprecation import MiddlewareMixin


class TimezoneMiddleware(MiddlewareMixin):
    def process_request(self, request):
        if request.user.is_authenticated:
            try:
                user_timezone = request.user.profile.timezone
                timezone.activate(pytz.timezone(user_timezone))
            except:
                timezone.activate(pytz.timezone('Europe/Moscow'))
        else:
            timezone.activate(pytz.timezone('Europe/Moscow'))
