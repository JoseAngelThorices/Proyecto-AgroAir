from rest_framework import serializers

from ..models import Zone


class ZoneSerializer(serializers.ModelSerializer):
    name = serializers.SerializerMethodField()

    class Meta:
        model = Zone
        fields = (
            'id',
            'code',
            'name',
            'latitude1',
            'longitude1',
            'latitude2',
            'longitude2',
            'latitude3',
            'longitude3',
            'latitude4',
            'longitude4',
            'satellite_coords',
            'lomo_length',
            'effective_width',
            'flow_a',
            'flow_b',
            'effective_area_irrigation',
            'effective_area_drainage',
            'community_area',
            'idMapa',
        )

    def get_name(self, obj):
        return obj.name
