from rest_framework import serializers

from .sensor import SensorSerializer
from ..models import Node


class NodeSerializer(serializers.ModelSerializer):
    sensors = SensorSerializer(many=True, read_only=True)
    name = serializers.SerializerMethodField()

    class Meta:
        model = Node
        fields = ('id', 'code', 'name', 'latitude', 'longitude', 'created_on',
                  'last_modified', 'weather_station', 'sensors')

    def get_name(self, obj):
        return '{} ({})'.format(obj.name, obj.code)
