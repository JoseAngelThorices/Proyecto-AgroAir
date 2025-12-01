from rest_framework import serializers

from ..models import Group


class GroupSerializer(serializers.ModelSerializer):
    code = serializers.SerializerMethodField()

    class Meta:
        model = Group
        fields = ('id', 'code', 'type', 'zone', 'nodes')

    def get_code(self, obj):
        return obj.code
