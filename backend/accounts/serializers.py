import base64
from rest_framework import serializers
from .models import User, RegistrationRequest

class UserSerializer(serializers.ModelSerializer):
    avatar_url = serializers.SerializerMethodField()
    is_staff = serializers.BooleanField(read_only=True)
    class Meta:
        model = User
        fields = ("id","username","email","first_name","last_name","position","birth_date","avatar_url","is_staff")
    def get_avatar_url(self, obj):
        if obj.avatar_bin and obj.avatar_mime:
            b64 = base64.b64encode(obj.avatar_bin).decode("ascii")
            return f"data:{obj.avatar_mime};base64,{b64}"
        return None

class RegisterRequestSerializer(serializers.Serializer):
    email = serializers.EmailField()
    last_name = serializers.CharField()
    first_name = serializers.CharField()
    middle_name = serializers.CharField(required=False, allow_blank=True)
    position = serializers.CharField(required=False, allow_blank=True)
    birth_date = serializers.DateField(required=False, allow_null=True)
    username = serializers.CharField(required=False, allow_blank=True)
    avatar = serializers.ImageField(required=False)

class RequestListSerializer(serializers.ModelSerializer):
    class Meta:
        model = RegistrationRequest
        fields = ("id","email","last_name","first_name","middle_name","position","birth_date","username","status","created_at")