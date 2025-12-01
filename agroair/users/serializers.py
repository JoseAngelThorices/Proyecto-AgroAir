from django.contrib.auth import get_user_model
from rest_framework import serializers


class UserSerializer(serializers.ModelSerializer):
    full_name = serializers.SerializerMethodField()

    class Meta:
        model = get_user_model()
        fields = ('id', 'username', 'full_name', 'email', 'image', 'is_staff')

    def get_full_name(self, obj):
        return obj.get_full_name()
