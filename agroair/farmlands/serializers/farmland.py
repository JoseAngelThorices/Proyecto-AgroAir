from rest_framework import serializers

from ..models import Farmland


class FarmlandSerializer(serializers.ModelSerializer):
    node_count = serializers.SerializerMethodField()

    class Meta:
        model = Farmland
        fields = ('code', 'name', 'description', 'created_on', 'photo',
                  'node_count', 'last_modified', 'frequency', 'premium', 'can_select_dates')

    def get_node_count(self, obj):
        return obj.nodes.filter(active=True).count()
