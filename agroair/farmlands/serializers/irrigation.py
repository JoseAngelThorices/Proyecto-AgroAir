from rest_framework import serializers

from ..models import Irrigation


class IrrigationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Irrigation
        fields = ('zone', 'Fecha', 'Ecielo', 'Tiempo_Ext_AEMET',
                  'Tiempo_Ext_Despejado', 'Tiempo_Int_AEMET',
                  'Tiempo_Int_Despejado', 'Tiempo_Ext_AEMET_Final',
                  'Tiempo_Ext_Despejado_Final', 'Tiempo_Int_AEMET_Final',
                  'Tiempo_Int_Despejado_Final', 'created_on', 'modified_on')
