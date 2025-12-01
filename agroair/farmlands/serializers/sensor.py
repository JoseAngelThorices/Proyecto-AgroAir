from rest_framework import serializers

from ..models import Sensor


class SensorSerializer(serializers.ModelSerializer):
    sensor_type = serializers.SerializerMethodField()
    sensor_type_name = serializers.SerializerMethodField()
    units = serializers.SerializerMethodField()
    chart = serializers.SerializerMethodField()
    table = serializers.SerializerMethodField()

    class Meta:
        model = Sensor
        fields = ('id', 'created_on', 'last_modified', 'code', 'sensor_type',
                  'sensor_type_name', 'units', 'min_level', 'max_level',
                  'chart', 'table')

    def get_sensor_type(self, obj):
        return obj.sensor_type.sensor_type

    def get_sensor_type_name(self, obj):
        return obj.sensor_type.name

    def get_units(self, obj):
        return obj.sensor_type.units

    def get_chart(self, obj):
        return obj.sensor_type.chart

    def get_table(self, obj):
        return obj.sensor_type.table
