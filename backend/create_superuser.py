import os, django
from django.db.models import Q
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
django.setup()
from django.contrib.auth import get_user_model
User = get_user_model()

email = os.environ.get("ADMIN_EMAIL", "admin@example.com")
username = os.environ.get("ADMIN_USERNAME", "admin")
password = os.environ.get("ADMIN_PASSWORD", "admin123")
if not User.objects.filter(Q(email=email)|Q(username=username)).exists():
    u = User.objects.create_superuser(email=email, username=username, password=password, is_staff=True, is_superuser=True)
    print("Superuser created:", u.username)
else:
    print("Superuser already exists")