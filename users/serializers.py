from rest_framework import serializers
from djoser.serializers import UserCreateSerializer as BaseUserCreateSerializer
from django.contrib.auth import get_user_model

User = get_user_model()

class UserCreateSerializer(BaseUserCreateSerializer):
    phone = serializers.CharField(max_length=15)
    address = serializers.CharField(max_length=255)
    language = serializers.CharField(max_length=2, default='en')
    role = serializers.CharField(max_length=20, default='customer', read_only=True)
    re_password = serializers.CharField(style={'input_type': 'password'}, write_only=True)

    class Meta(BaseUserCreateSerializer.Meta):
        model = User
        fields = [
            'id', 'username', 'email', 'first_name', 'last_name', 
            'password', 're_password', 'phone', 'address', 'language', 'role'
        ]
        extra_kwargs = {
            'password': {'write_only': True},
            're_password': {'write_only': True},
        }

    def validate(self, attrs):
        # Check passwords match
        if attrs.get('password') != attrs.get('re_password'):
            raise serializers.ValidationError({"re_password": "Passwords must match."})
        # Remove re_password before passing to super
        attrs.pop('re_password', None)
        return super().validate(attrs)


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = [
            'id', 'username', 'email', 'first_name', 'last_name', 
            'phone', 'address', 'language', 'role', 'loyalty_points'
        ]
        read_only_fields = ['id', 'role', 'loyalty_points']
