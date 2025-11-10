from django.contrib.auth.models import AbstractUser
from django.db import models
from django.utils import timezone
from datetime import timedelta

class Role(models.Model):
    code = models.CharField(max_length=32, unique=True)  # guest/user/org_admin/super_admin
    name = models.CharField(max_length=128)
    def __str__(self): return self.name

class Permission(models.Model):
    code = models.CharField(max_length=64, unique=True)
    name = models.CharField(max_length=128)
    def __str__(self): return self.name

class RolePermission(models.Model):
    role = models.ForeignKey(Role, on_delete=models.CASCADE, related_name="perms")
    permission = models.ForeignKey(Permission, on_delete=models.CASCADE)
    class Meta:
        unique_together = ("role", "permission")

class Organization(models.Model):
    name = models.CharField(max_length=255)
    inn = models.CharField(max_length=64, blank=True, default="")
    region = models.CharField(max_length=128, blank=True, default="")
    def __str__(self): return self.name

class User(AbstractUser):
    email = models.EmailField(unique=True)
    avatar_bin = models.BinaryField(null=True, blank=True, editable=True)
    avatar_mime = models.CharField(max_length=100, null=True, blank=True)
    org = models.ForeignKey(Organization, null=True, blank=True, on_delete=models.SET_NULL, related_name="users")
    role = models.ForeignKey(Role, null=True, blank=True, on_delete=models.SET_NULL, related_name="users")
    position = models.CharField(max_length=150, blank=True, default="")
    birth_date = models.DateField(null=True, blank=True)
    def __str__(self): return self.username or self.email

class PasswordResetCode(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='reset_codes')
    code = models.CharField(max_length=6)
    created_at = models.DateTimeField(auto_now_add=True)
    used = models.BooleanField(default=False)
    def is_valid(self):
        return (not self.used) and (timezone.now() - self.created_at < timedelta(minutes=15))

class RegistrationRequest(models.Model):
    STATUS = [("pending","pending"), ("approved","approved"), ("rejected","rejected")]
    email = models.EmailField()
    last_name = models.CharField(max_length=100)
    first_name = models.CharField(max_length=100)
    middle_name = models.CharField(max_length=100, blank=True, default="")
    position = models.CharField(max_length=150, blank=True, default="")
    birth_date = models.DateField(null=True, blank=True)
    username = models.CharField(max_length=150, blank=True, default="")
    avatar_bin = models.BinaryField(null=True, blank=True)
    avatar_mime = models.CharField(max_length=100, null=True, blank=True)
    status = models.CharField(max_length=16, choices=STATUS, default="pending")
    created_at = models.DateTimeField(auto_now_add=True)
    processed_at = models.DateTimeField(null=True, blank=True)
    processed_by = models.ForeignKey(User, null=True, blank=True, on_delete=models.SET_NULL, related_name="processed_reqs")
    user = models.ForeignKey(User, null=True, blank=True, on_delete=models.SET_NULL, related_name="created_from_req")
    def __str__(self): return f"{self.email} [{self.status}]"