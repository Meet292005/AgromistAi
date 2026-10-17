from django.contrib.auth.backends import ModelBackend
from django.contrib.auth.models import User
from django.db.models import Q

class EmailOrUsernameBackend(ModelBackend):
    """
    Allows user authentication via either email address or username, case-insensitively.
    """
    def authenticate(self, request, username=None, password=None, **kwargs):
        if username is None:
            username = kwargs.get('email')
            
        if not username or not password:
            return None

        clean_identifier = username.strip()
        try:
            user = User.objects.filter(
                Q(username__iexact=clean_identifier) | Q(email__iexact=clean_identifier)
            ).order_by('id').first()

            if user and user.check_password(password):
                return user
        except Exception:
            return None

        return None
