from django.core.management.base import BaseCommand
from accounts.models import Role, Permission, RolePermission

BASE_ROLES = [
    ("guest","Гость"),
    ("user","Сотрудник компании"),
    ("org_admin","Админ компании"),
    ("super_admin","Суперадмин"),
]
BASE_PERMS = [
    ("users.view","Просмотр пользователей"),
    ("users.manage","Управление пользователями"),
    ("requests.view","Просмотр заявок"),
    ("requests.approve","Одобрение/отклонение заявок"),
    
]
ROLE_PERM_MAP = {
    "user": ["users.view"],
    "org_admin": ["users.view","users.manage"],
    "super_admin": ["users.view","users.manage","requests.view","requests.approve"],
}

class Command(BaseCommand):
    help = "Seed roles and permissions"
    def handle(self, *args, **kwargs):
        perms = {c: Permission.objects.get_or_create(code=c, defaults={"name":n})[0] for c,n in BASE_PERMS}
        roles = {c: Role.objects.get_or_create(code=c, defaults={"name":n})[0] for c,n in BASE_ROLES}
        for rcode, plist in ROLE_PERM_MAP.items():
            r = roles[rcode]
            for pcode in plist:
                RolePermission.objects.get_or_create(role=r, permission=perms[pcode])
        self.stdout.write(self.style.SUCCESS("RBAC seeded"))