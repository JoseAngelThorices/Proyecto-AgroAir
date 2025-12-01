from rest_framework import serializers

from ..models import Indicator


class IndicatorSerializer(serializers.ModelSerializer):
    class Meta:
        model = Indicator
        fields = ('created_on', 'zone', 'irrigation_limit_total', 'nap_10',
                  'nap_30', 'humidity_average', 'coverage', 'coverage_max',
                  'coverage_min', 'coverage_average', 'nitrogen_irrigation',
                  'crop_coefficient', 'ETc_RIA_daily', 'ETc_Lisimetro_daily',
                  'ETc_AEMET_daily', 'irrigation_applied_recommended_daily',
                  'irrigation_limit', 'irrigation_applied',
                  'irrigation_teorical', 'spraying_drainage',
                  'volume_community', 'spraying_community',
                  'spraying_drainage_RIA_daily', 'irrigation_efficiency_daily',
                  'irrigation_efficiency_AEMET_daily', 'lost_water_RIA_daily',
                  'real_flow_daily', 'supply_reliability_daily',
                  'n_irrigation_daily', 'n_lost_daily', 'n_cultivation_daily',
                  'n_efficiency_total', 'k_irrigation_daily', 'k_lost_daily',
                  'k_cultivation_daily', 'k_efficiency_total')


class IndicatorFreeSerializer(serializers.ModelSerializer):
    class Meta:
        model = Indicator
        fields = ('created_on', 'zone', 'irrigation_limit', 'volume_community',
                  'spraying_community')


class IndicatorLocalSerializer(serializers.ModelSerializer):
    class Meta:
        model = Indicator
        fields = ('zone', 'irrigation_limit', 'irrigation_time',
                  'irrigation_volume_sensor', 'irrigation_applied',
                  'irrigation_applied_recommended_daily',
                  'irrigation_volume_time', 'irrigation_teorical',
                  'drainage_volume', 'spraying_drainage',
                  'irrigation_efficiency', 'humidity_10', 'humidity_30',
                  'nap_10', 'nap_30', 'humidity_average', 'temperature',
                  'coverage', 'crop_coefficient', 'coverage_max',
                  'coverage_min', 'coverage_average', 'kc_real', 'eto',
                  'eto_AEMET', 'nitrogen_irrigation', 'nitrogen_drainage',
                  'potassium_irrigation', 'potassium_drainage')
