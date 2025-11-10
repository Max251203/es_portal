import random
import base64
from datetime import timedelta
from django.db import IntegrityError, transaction
from django.db.models import Q
from django.utils import timezone
from django.conf import settings
from django.core.mail import EmailMultiAlternatives
from django.contrib.auth import get_user_model
from rest_framework import permissions
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.views import TokenRefreshView
from rest_framework_simplejwt.serializers import TokenRefreshSerializer
from rest_framework_simplejwt.exceptions import InvalidToken

from .models import PasswordResetCode, RegistrationRequest, Role, Organization
from .serializers import (
    UserSerializer, RegisterRequestSerializer, RequestListSerializer
)

User = get_user_model()

def tokens_for_user(user):
    ref = RefreshToken.for_user(user)
    return {"access": str(ref.access_token), "refresh": str(ref)}

def ensure_username(base):
    base = (base or "user").split("@")[0]
    u, i = base, 0
    while User.objects.filter(username__iexact=u).exists():
        i += 1
        u = f"{base}{i}"
    return u

class ApiRootView(APIView):
    permission_classes = [permissions.AllowAny]
    def get(self, request):
        base = request.build_absolute_uri('/api/')
        return Response({
            "status": "ok",
            "auth": {
                "login": base + "auth/login/",
                "me": base + "auth/me/",
                "profile": base + "auth/profile/",
                "register_request": base + "auth/register-request/",
                "password_request_code": base + "auth/password/request-code/",
                "password_confirm": base + "auth/password/confirm/",
            }
        })

# ---- Регистрация (заявка) ----
class RegisterRequestView(APIView):
    permission_classes = [permissions.AllowAny]
    def post(self, request):
        s = RegisterRequestSerializer(data=request.data); s.is_valid(raise_exception=True)
        d = s.validated_data
        rr = RegistrationRequest(
            email=d["email"].lower(),
            last_name=d["last_name"],
            first_name=d["first_name"],
            middle_name=d.get("middle_name",""),
            position=d.get("position",""),
            birth_date=d.get("birth_date"),
            username=d.get("username","").strip()
        )
        if "avatar" in request.FILES:
            f = request.FILES["avatar"]; rr.avatar_bin = f.read(); rr.avatar_mime = f.content_type or "image/png"
        rr.save()
        return Response({"ok": True, "message": "Заявка отправлена. Ожидайте подтверждения администратора."}, status=201)

# ---- Аутентификация ----
class LoginView(APIView):
    permission_classes = [permissions.AllowAny]
    def post(self, request):
        ident = (request.data.get("identifier") or "").strip()
        password = request.data.get("password") or ""
        user = None
        if "@" in ident:
            user = User.objects.filter(email__iexact=ident).first()
        if not user:
            user = User.objects.filter(username__iexact=ident).first()
        if not user or not user.check_password(password):
            return Response({"detail": "Неверные учетные данные"}, status=400)
        return Response({"user": UserSerializer(user).data, **tokens_for_user(user)})

class MeView(APIView):
    permission_classes = [permissions.IsAuthenticated]
    def get(self, request):
        return Response(UserSerializer(request.user).data)

class ProfileUpdateView(APIView):
    permission_classes = [permissions.IsAuthenticated]
    def post(self, request):
        u = request.user
        new_email = (request.data.get("email") or "").strip().lower()
        new_username = (request.data.get("username") or "").strip()
        remove_avatar = request.data.get("remove_avatar") in (True,"true","1","on")
        if new_email:
            if User.objects.exclude(pk=u.pk).filter(email__iexact=new_email).exists():
                return Response({"detail":"Этот e‑mail уже занят"}, status=400)
            u.email = new_email
        if new_username:
            if User.objects.exclude(pk=u.pk).filter(username__iexact=new_username).exists():
                return Response({"detail":"Логин уже занят"}, status=400)
            u.username = new_username
        if remove_avatar:
            u.avatar_bin = None; u.avatar_mime = None
        if "avatar" in request.FILES:
            f = request.FILES["avatar"]; u.avatar_bin = f.read(); u.avatar_mime = f.content_type or "image/png"
        try:
            u.save()
        except IntegrityError:
            return Response({"detail":"Нарушение уникальности email/логина"}, status=400)
        return Response(UserSerializer(u).data)

class PasswordChangeView(APIView):
    permission_classes = [permissions.IsAuthenticated]
    def post(self, request):
        old_pwd = request.data.get("old_password") or ""
        new_pwd = request.data.get("new_password") or ""
        if not old_pwd or not new_pwd or len(new_pwd) < 6:
            return Response({"detail":"Укажите корректные пароли"}, status=400)
        if not request.user.check_password(old_pwd):
            return Response({"detail":"Неверный старый пароль"}, status=400)
        request.user.set_password(new_pwd); request.user.save()
        return Response({"ok": True, **tokens_for_user(request.user)})

class RequestResetCodeView(APIView):
    permission_classes = [permissions.AllowAny]
    def post(self, request):
        email = (request.data.get("email") or "").strip().lower()
        if not email: return Response({"detail":"Укажите e‑mail"}, status=400)
        u = User.objects.filter(email__iexact=email).first()
        if not u: return Response({"detail":"Пользователь не найден"}, status=404)

        last = PasswordResetCode.objects.filter(user=u, used=False).order_by('-created_at').first()
        if last and (timezone.now() - last.created_at) < timedelta(seconds=60):
            code = last.code
        else:
            code = f"{random.randint(0,999999):06d}"
            PasswordResetCode.objects.create(user=u, code=code)

        subject = "Код для смены пароля"
        from_email = getattr(settings, "DEFAULT_FROM_EMAIL", "no-reply@portal.local")
        text = f"Ваш код подтверждения: {code}\nКод действителен 15 минут."
        msg = EmailMultiAlternatives(subject, text, from_email, [email])
        try:
            msg.send(fail_silently=False)
            return Response({"ok": True})
        except Exception as e:
            return Response({"detail": f"Не удалось отправить письмо: {e}"}, status=500)

class ConfirmResetCodeView(APIView):
    permission_classes = [permissions.AllowAny]
    def post(self, request):
        email = (request.data.get("email") or "").strip().lower()
        code = (request.data.get("code") or "").strip()
        new_password = (request.data.get("new_password") or "").strip()
        if not email or not code or not new_password:
            return Response({"detail":"Укажите email, код и новый пароль"}, status=400)
        u = User.objects.filter(email__iexact=email).first()
        if not u: return Response({"detail":"Пользователь не найден"}, status=404)
        rec = PasswordResetCode.objects.filter(user=u, code=code, used=False).order_by('-created_at').first()
        if not rec or not rec.is_valid(): return Response({"detail":"Код недействителен"}, status=400)
        rec.used = True; rec.save()
        u.set_password(new_password); u.save()
        return Response({"ok": True, **tokens_for_user(u)})

# ---- Admin: пользователи ----
class AdminUsersListCreate(APIView):
    permission_classes = [permissions.IsAdminUser]
    def get(self, request):
        qs = User.objects.all().order_by("id")
        return Response([UserSerializer(u).data for u in qs])
    def post(self, request):
        email = (request.data.get("email") or "").strip().lower()
        username = (request.data.get("username") or "").strip() or ensure_username(email)
        password = request.data.get("password") or ""
        if not email:
            return Response({"detail":"email обязателен"}, status=400)
        if User.objects.filter(Q(email__iexact=email) | Q(username__iexact=username)).exists():
            return Response({"detail":"Пользователь уже существует (email или логин)"}, status=400)
        u = User.objects.create(username=username, email=email, is_staff=False)
        if password: u.set_password(password)
        else: u.set_unusable_password()
        if "avatar" in request.FILES:
            f = request.FILES["avatar"]; u.avatar_bin = f.read(); u.avatar_mime = f.content_type or "image/png"
        u.save()
        return Response(UserSerializer(u).data, status=201)

class AdminUserDetail(APIView):
    permission_classes = [permissions.IsAdminUser]
    def get_obj(self, pk): return User.objects.get(pk=pk)
    def get(self, request, pk): return Response(UserSerializer(self.get_obj(pk)).data)
    def put(self, request, pk):
        u = self.get_obj(pk)
        email = (request.data.get("email") or u.email).strip().lower()
        username = (request.data.get("username") or u.username or "").strip()
        if User.objects.exclude(pk=u.pk).filter(Q(email__iexact=email) | Q(username__iexact=username)).exists():
            return Response({"detail":"email/логин заняты"}, status=400)
        u.email = email; u.username = username
        if request.data.get("password"): u.set_password(request.data["password"])
        if request.data.get("remove_avatar"): u.avatar_bin = None; u.avatar_mime = None
        if "avatar" in request.FILES:
            f = request.FILES["avatar"]; u.avatar_bin = f.read(); u.avatar_mime = f.content_type or "image/png"
        u.save()
        return Response(UserSerializer(u).data)
    def delete(self, request, pk):
        if request.user and request.user.pk == int(pk):
            return Response({"detail":"Нельзя удалить свой аккаунт"}, status=400)
        self.get_obj(pk).delete()
        return Response(status=204)

# ---- Admin: заявки ----
class AdminRegListView(APIView):
    permission_classes = [permissions.IsAdminUser]
    def get(self, request):
        status_q = request.query_params.get("status") or "pending"
        qs = RegistrationRequest.objects.all().order_by("-created_at")
        if status_q: qs = qs.filter(status=status_q)
        return Response(RequestListSerializer(qs, many=True).data)

class AdminRegApproveView(APIView):
    permission_classes = [permissions.IsAdminUser]
    def post(self, request, pk):
        role_code = (request.data.get("role_code") or "user").strip()
        org_id = request.data.get("org_id")
        try:
            rr = RegistrationRequest.objects.get(pk=pk, status="pending")
        except RegistrationRequest.DoesNotExist:
            return Response({"detail":"Заявка не найдена/уже обработана"}, status=404)
        with transaction.atomic():
            username = ensure_username(rr.username or rr.email.split("@")[0])
            u = User.objects.create(
                username=username, email=rr.email,
                first_name=rr.first_name, last_name=rr.last_name,
                position=rr.position or "", birth_date=rr.birth_date
            )
            u.set_unusable_password()
            if rr.avatar_bin:
                u.avatar_bin = rr.avatar_bin; u.avatar_mime = rr.avatar_mime or "image/png"
            role = Role.objects.filter(code=role_code).first()
            if role: u.role = role
            if org_id:
                org = Organization.objects.filter(id=org_id).first()
                if org: u.org = org
            if role and role.code == "super_admin":
                u.is_staff = True; u.is_superuser = True
            u.save()

            rr.status = "approved"
            rr.processed_at = timezone.now()
            rr.processed_by = request.user
            rr.user = u
            rr.save()
        return Response({"user": UserSerializer(u).data})

class AdminRegRejectView(APIView):
    permission_classes = [permissions.IsAdminUser]
    def post(self, request, pk):
        try:
            rr = RegistrationRequest.objects.get(pk=pk, status="pending")
        except RegistrationRequest.DoesNotExist:
            return Response({"detail":"Заявка не найдена/уже обработана"}, status=404)
        rr.status = "rejected"
        rr.processed_at = timezone.now()
        rr.processed_by = request.user
        rr.save()
        return Response({"ok": True})

# ---- Safe refresh ----
from django.contrib.auth import get_user_model
class SafeTokenRefreshSerializer(TokenRefreshSerializer):
    def validate(self, attrs):
        try:
            return super().validate(attrs)
        except get_user_model().DoesNotExist:
            raise InvalidToken("User for this token does not exist")
class SafeTokenRefreshView(TokenRefreshView):
    serializer_class = SafeTokenRefreshSerializer