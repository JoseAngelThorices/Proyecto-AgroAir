from rest_framework import serializers

from ..models import Report


class ReportSerializer(serializers.ModelSerializer):
    name = serializers.SerializerMethodField()

    class Meta:
        model = Report
        fields = (
            'name',
            'description',
            'created_on',
            'last_modified',
            'file',
        )

    def get_name(self, obj):
        return obj.name
