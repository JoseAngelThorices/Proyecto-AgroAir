from dateutil import parser
import traceback
from collections import defaultdict
from copy import deepcopy
from datetime import datetime, timedelta
from django.db.models import Sum
import pandas as pd
import pytz
from django.conf import settings
from django.shortcuts import get_object_or_404
from django.utils.translation import ugettext_lazy as _
from django.contrib.auth import get_user_model
from django.db.models import Q
import math
from farmlands.types import Code, Col
from rest_framework import generics, permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView
import unicodedata
import requests
from multiprocessing import Process, Manager

from .models import Farmland, Place, Node, Sensor, SensorType, Report, Zone, Group, Indicator, Campaign, Irrigation, Irradiance, EvolutionPhoto, CounterPhoto
from .serializers import FarmlandSerializer, NodeSerializer, SensorSerializer, \
    ReportSerializer, ZoneSerializer,GroupSerializer, IndicatorSerializer, IndicatorLocalSerializer, IrrigationSerializer,IrradianceSerializer
from .utils import (
    calculate_node_sensors, calculate_sensors, get_cold_hours,
    get_evapotranspiration_df, get_evapotranspiration_kpi, get_sensors_data,
    get_sensors_data_full, get_data_from_junta_de_andalucia, get_data_from_junta_de_andalucia_robust, calculate_et0,
    get_significant_value, get_irrigation_limit, get_data_from_mongodb,
    get_last_data_from_mongodb, get_data_from_aemet, transformation_aemet,
    interior_variables_aemet, exterior_interior_et0_aemet,
    irrigation_aemet, validate_indicator_error, create_alert,
    get_simulate_coverage, get_simulate_irrigation_efficiency, get_data_from_openweather,
    get_dependant_sensors, get_efficiency_vol_hydroponic)

message_url = 'https://graph.facebook.com/v18.0/270022822852475/messages'
message_token = {
    'Authorization':
    f'Bearer EAAKkZA8yWLzEBOzxJztH8m7E4jm7nNV2emiedSATu8X3On44CxD7cjcjZA780VuxDywHd01jfCCR0retFGWgAoCX0ZBn0bNZB3Pcmfqjf1GPZCWxE7CtkCEbEoAVsTiGRUouw6I1pG5006qebJAK9egjlZAZCuK72LRZBCvZBA2ZBwZCDxrmf8biVFLrkqH5bU9SVE8'
}
message_base = {
    "messaging_product": "whatsapp",
    "to": "34618825941",
    "type": "template",
    "template": {
        "name":
        "indicadores",
        "language": {
            "code": "es_ES"
        },
        "components": [{
            "type":
            "body",
            "parameters": [{
                "type": "text",
                "text": "test"
            }, {
                "type": "text",
                "text": "test1"
            }, {
                "type": "text",
                "text": "test2"
            }, {
                "type": "text",
                "text": "test3"
            }, {
                "type": "text",
                "text": "test4"
            }]
        }]
    }
}


class UserFarmlandPermission(permissions.BasePermission):

    def has_permission(self, request, view):
        user = request.user
        try:
            farmland = Farmland.objects.get(code=view.kwargs.get('name'))
            return user in farmland.users.all()
        except Farmland.DoesNotExist:
            return False


class ListFarmlandsView(generics.ListAPIView):
    """
    List Farmlands per authenticated user.
    """
    serializer_class = FarmlandSerializer
    queryset = Farmland.objects.all()

    def get_queryset(self):
        user = self.request.user
        queryset = Farmland.objects.filter(users__in=[user])
        return queryset


class FarmlandView(generics.RetrieveAPIView):
    """
    Get Farmland info by name
    """
    lookup_field = 'code'
    lookup_url_kwarg = 'name'
    serializer_class = FarmlandSerializer
    queryset = Farmland.objects.all()
    permission_classes = [UserFarmlandPermission]


class ListNodesView(generics.ListAPIView):
    """
    Get List of active Nodes filtered by farmland
    """
    lookup_field = 'code'
    serializer_class = NodeSerializer
    queryset = Node.objects.all()
    permission_classes = [UserFarmlandPermission]

    def get_queryset(self):
        farmland = self.kwargs.get('name', None)
        return Node.objects.filter(farmland__code=farmland, active=True)


class ListNodesAdminView(generics.ListAPIView):
    """
    Get List of active Nodes filtered by farmland
    """
    lookup_field = 'code'
    serializer_class = NodeSerializer
    queryset = Node.objects.all()
    permission_classes = [UserFarmlandPermission]

    def get_queryset(self):
        farmland = self.kwargs.get('name', None)
        return Node.objects.filter(farmland__code=farmland)


class ListReportsView(generics.ListAPIView):
    """
    Get List of Reports filtered by farmland
    """
    lookup_field = 'code'
    serializer_class = ReportSerializer
    queryset = Report.objects.all()
    permission_classes = [UserFarmlandPermission]

    def get_queryset(self):
        farmland = self.kwargs.get('name', None)
        return Report.objects.filter(farmland__code=farmland)


class NodeView(generics.RetrieveAPIView):
    """
    Get Node info by id
    """
    lookup_url_kwarg = 'node_id'
    lookup_field = 'code'
    serializer_class = NodeSerializer
    queryset = Node.objects.all()
    permission_classes = [UserFarmlandPermission]


class ListSensorsView(generics.ListAPIView):
    """
    List all sensors of a Node
    """
    serializer_class = SensorSerializer
    permission_classes = [UserFarmlandPermission]

    def get_queryset(self):
        farmland = self.kwargs.get('name', None)
        node_id = self.kwargs.get('node_id', None)

        try:
            node = Node.objects.get(code=node_id)
            return Sensor.objects.filter(node=node,
                                         node__farmland__code=farmland)
        except Node.DoesNotExist:
            return None

    def list(self, request, *args, **kwargs):
        """
        If the Node does not exist, respond with 404 not found
        :param request:
        :param args:
        :param kwargs:
        :return:
        """
        queryset = self.filter_queryset(self.get_queryset())
        if not queryset:
            return Response(status=status.HTTP_404_NOT_FOUND)

        page = self.paginate_queryset(queryset)
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            return self.get_paginated_response(serializer.data)

        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)


class SensorView(generics.RetrieveAPIView):
    """
    Get sensor info.
    """
    queryset = Sensor.objects.all()
    serializer_class = SensorSerializer
    lookup_url_kwarg = 'sensor_id'
    lookup_field = 'id'
    permission_classes = [UserFarmlandPermission]

    def get_object(self):
        # If not Node, we stop here
        queryset = Node.objects.filter(code=self.kwargs['node_id'])
        get_object_or_404(queryset)

        return super().get_object()


class ListZonesView(generics.ListAPIView):
    """
    List all Zone
    """
    serializer_class = ZoneSerializer
    permission_classes = [UserFarmlandPermission]

    def get_queryset(self):
        farmland = self.kwargs.get('name', None)
        return Zone.objects.filter(farmland__code=farmland)


class ListGroupsView(generics.ListAPIView):
    """
    List all Groups of a Zone
    """
    serializer_class = GroupSerializer
    permission_classes = [UserFarmlandPermission]

    def get_queryset(self):
        farmland = self.kwargs.get('name', None)
        return Group.objects.filter(zone__farmland__code=farmland)


class IndicatorZoneViewDaily(generics.ListAPIView):
    """
    List all indicator of a Zone daily
    """
    permission_classes = [UserFarmlandPermission]
    serializer_class = IndicatorSerializer

    # def get_serializer_class(self):
    #   zone_id = self.kwargs.get('zone_id', None)
    #   zone = Zone.objects.get(pk=zone_id)
    #   if zone.farmland.premium is True:
    #       return IndicatorSerializer
    #   else:
    #       return IndicatorFreeSerializer

    def get_queryset(self):
        zone_id = self.kwargs.get('zone_id', None)
        date_now = datetime.now()
        date_base = datetime(date_now.year, date_now.month, date_now.day, 0, 0)
        zone = Zone.objects.get(pk=zone_id)
        return Indicator.objects.filter(
            zone=zone_id, created_on__gte=date_base).order_by('created_on')


class IndicatorZoneViewWeekly(generics.ListAPIView):
    """
    List all indicator of a Zone weekly
    """
    permission_classes = [UserFarmlandPermission]
    serializer_class = IndicatorSerializer

    # def get_serializer_class(self):
    #   zone_id = self.kwargs.get('zone_id', None)
    #   zone = Zone.objects.get(pk=zone_id)
    #   if zone.farmland.premium is True:
    #       return IndicatorSerializer
    #   else:
    #       return IndicatorFreeSerializer

    def get_queryset(self):
        zone_id = self.kwargs.get('zone_id', None)
        date_now = datetime.now()
        date_base = datetime(date_now.year, date_now.month, date_now.day, 0, 0)
        zone = Zone.objects.get(pk=zone_id)
        return Indicator.objects.filter(
            zone=zone_id, created_on__gte=date_base -
            timedelta(days=7)).order_by('created_on')


class IndicatorZoneViewCampaign(generics.ListAPIView):
    """
    List all indicators of a Zone for the current campaign
    """
    permission_classes = [UserFarmlandPermission]
    serializer_class = IndicatorSerializer

    def get_queryset(self):
        zone_id = self.kwargs.get('zone_id', None)
        date_now = datetime.now()
        date_base = datetime(date_now.year, date_now.month, date_now.day, 0, 0)
        zone = Zone.objects.get(pk=zone_id)

        campaign = Campaign.objects.filter(
            zone=zone_id,
            start__lte=date_now,
            end__gte=date_now
        ).first()

        if not campaign:
            return Indicator.objects.none()  # Retorna vacío si no hay campaña actual

        return Indicator.objects.filter(
            zone=zone_id,
            created_on__gte=campaign.start
        ).order_by('created_on')


class IrrigationZoneViewDaily(generics.ListAPIView):
    """
    List all indicator of a Zone campaign
    """
    serializer_class = IrrigationSerializer
    permission_classes = [UserFarmlandPermission]

    def get_queryset(self):
        zone_id = self.kwargs.get('zone_id', None)
        date = datetime.now()
        date_base = datetime(date.year, date.month, date.day, 0, 0)
        zone = Zone.objects.get(pk=zone_id)
        if zone.farmland.premium is True:
            return Irrigation.objects.filter(zone=zone_id,
                                             Fecha__gte=date_base)
        else:
            return []


class IrradianceViewDaily(generics.ListAPIView):
    """
    List all Irradiance
    """
    serializer_class = IrradianceSerializer
    permission_classes = [UserFarmlandPermission]

    def get_queryset(self):
        zone_id = self.kwargs.get('zone_id', None)
        date = datetime.now()
        date_base = datetime(date.year, date.month, date.day, 0, 0)
        zone = Zone.objects.get(pk=zone_id)
        if zone.farmland.premium is True:
            return Irradiance.objects.filter(Fecha__gte=date_base)
        else:
            return []


class ListNodeGroupView(generics.ListAPIView):
    """
       List all Nodes of a Group
       """
    lookup_field = 'code'
    serializer_class = NodeSerializer
    queryset = Node.objects.all()
    permission_classes = [UserFarmlandPermission]

    def get_queryset(self):
        group_type = self.kwargs.get('group_type', None)
        farmland = self.kwargs.get('name', None)
        try:
            group = Group.objects.get(type=group_type,
                                      zone__farmland__code=farmland)
            ids = []
            for node in group.nodes.all():
                ids.append(node.id)
            return Node.objects.filter(id__in=ids, active=True)
        except Group.DoesNotExist:
            return None


class SensorDataView(APIView):
    """
    Get sensors data from DynamoDB.
    Same from_date and to_date in every node
    POST DATA:
        {
           nodes: [{
              id: <node_id>,
              sensors: [<sensor_id>, ... , <sensor_id>],
              from_date: timestamp,
              to_date: timestamp,
           },{
              id: <node_id>,
              sensors: [<sensor_id],
              from_date: timestamp,
              to_date: timestamp,
           }]
        }

    URL example: api/farmlands/Valdeojo/sensors/data/

    """
    permission_classes = [UserFarmlandPermission]

    def post(self, request, *args, **kwargs):
        farmland_name = self.kwargs.get('name', None)
        farmland = get_object_or_404(Farmland, code=farmland_name)
        data = self.request.data
        #print(data)

        # Check for errors in data: nodes or dates
        if 'nodes' not in data:
            return Response(status=status.HTTP_404_NOT_FOUND,
                            data={'error': _('Post body not present')})
        try:
            from_date, to_date, from_date_real, from_date_real_date = self.get_dates(
                data.get('nodes'))
        except Exception:
            return Response(
                status=status.HTTP_412_PRECONDITION_FAILED,
                data={
                    'error':
                    _('All date interval should be the same (from_date, to_date)'
                      )
                })

        final_nodes, real_sensors, calc_sensors, remove_sensors = calculate_node_sensors(
            farmland, data.get('nodes'))

        # DEBUG: Verificar si hay sensores de conductivity y rango de 30 días
        has_conductivity = any(sensor.sensor_type.sensor_type in ['conductivity', 'conductivity_drainage'] for sensor in real_sensors)
        date_range_days = (to_date - from_date) / 86400
        is_30_days = 25 <= date_range_days <= 35  # Aproximadamente 30 días

        if has_conductivity and is_30_days:
            print("\n=== DEBUG FLUJO CONDUCTIVITY 30 DÍAS ===")
            print(f"Farmland: {farmland_name}")
            print(f"Rango fechas: {datetime.fromtimestamp(from_date_real)} a {datetime.fromtimestamp(to_date)}")
            print(f"Días en rango: {date_range_days:.1f}")
            print(f"Sensores de conductivity encontrados: {[sensor.code for sensor in real_sensors if sensor.sensor_type.sensor_type in ['conductivity', 'conductivity_drainage']]}")
            print("=== INICIO FLUJO ===")

        # Calculate data
        final_df, final_sensors = self.get_data(farmland, real_sensors,
                                                calc_sensors, remove_sensors,
                                                final_nodes, from_date,
                                                to_date, from_date_real_date)

        if final_df is None:
            return Response({'measures': []})

        # get series_by_sensor_type
        series_by_sensor_type = self.get_series_by_sensor_type(
            final_df, from_date_real, to_date, final_sensors, real_sensors)

        if has_conductivity and is_30_days:
            print("=== FIN FLUJO - PREPARANDO RESPUESTA ===")
            print(f"DataFrame final tiene {len(final_df)} filas")
            print(f"Series generadas: {list(series_by_sensor_type.keys())}")

        response_data = self.get_charts_from_series(series_by_sensor_type, farmland)

        if has_conductivity and is_30_days:
            conductivity_measures = [m for m in response_data['measures'] if 'conductivity' in m['code']]
            print(f"Medidas de conductivity en respuesta: {len(conductivity_measures)}")
            for measure in conductivity_measures:
                series_count = len(measure.get('series', []))
                print(f"  - {measure['name']}: {series_count} series")
            print("=== RESPUESTA ENVIADA ===")

        return Response(response_data)

    def get_dates(self, nodes):
        """
        Calculate dates to get data between them
        from_date: From date real truncated to 00:00:00
        from_date_real: From date to get data
        to_date: End date to get data
        :param nodes:
        :return:
        """
        now_date = datetime.utcnow()
        from_date = to_date = from_date_real = from_date_real_date = None
        last_to_date = last_from_date = None

        # Get from_date to_date
        for node in nodes:
            # Last day if the dates are not set
            from_date_real = node.get(
                'from_date', (now_date - timedelta(days=1)).timestamp())
            from_date_real_date = datetime.fromtimestamp(from_date_real)

            # Local time!Conexión
            tz = pytz.timezone(settings.LOCAL_TZ)
            local_from_date = pytz.utc.localize(from_date_real_date,
                                                is_dst=None).astimezone(tz)
            from_date = local_from_date - timedelta(
                hours=local_from_date.hour,
                minutes=local_from_date.minute,
                seconds=local_from_date.second,
                microseconds=local_from_date.microsecond)

            from_date = from_date.timestamp()
            to_date = node.get('to_date', now_date.timestamp())

            if last_from_date and last_from_date != from_date_real:
                raise Exception
            else:
                last_from_date = from_date_real

            if last_to_date and last_to_date != to_date:
                raise Exception
            else:
                last_to_date = to_date

        return from_date, to_date, from_date_real, from_date_real_date

    def get_serie(self,
                  node_db,
                  sensor,
                  code,
                  data_df,
                  from_date,
                  to_date,
                  chart_type='line'):
        data = []
        node_code_col = '{}_{}'.format(node_db.code, code)
        if node_code_col in data_df.columns:
            counter = 0
            for index, value in data_df[node_code_col].items():
                item = {
                    'name': int(index.timestamp()),
                    'value': [int(index.timestamp()), value]
                }
                if index.timestamp() == from_date or index.timestamp(
                ) == to_date or value is not None:
                    data.append(item)

                counter = counter + 1

            if code == Col.precipitation:
                sensor_code = '{} acumulada'.format(sensor.code)
            else:
                sensor_code = sensor.name

            serie = {
                'name': '{} '.format(sensor_code),
                'data': data,
                'thresholds': [sensor.min_level, sensor.max_level],
                'chart_type': chart_type
            }
            return serie
        return None

    def get_series_by_sensor_type(self, final_df, from_date_real, to_date,
                                  final_sensors, real_sensors):
        series_by_sensor_type = defaultdict(list)
        final_sensors = sorted(final_sensors,
                               key=lambda x: x.order,
                               reverse=False)
        final_df.sort_index()
        number_of_cr_nodes = 0
        number_of_cr_spraying_nodes = 0
        number_of_drainage_nodes = 0
        number_of_conductivity_nodes = 0
        number_of_hdav_nodes = 0
        list_of_hdav_nodes = []
        list_of_hdav_sensors = []
        number_of_time_nodes = 0
        list_of_time_nodes = []
        list_of_time_sensors = []
        for sensor in final_sensors:
            if sensor.code == Col.evapotranspiration:
                irra_col = temp_col = None
                for ts in real_sensors:
                    if ts.code == Col.temperature:
                        temp_col = '{}_{}'.format(ts.node.code,
                                                  Col.temperature)
                    if ts.code == Col.irradiance:
                        irra_col = '{}_{}'.format(ts.node.code, Col.irradiance)

                if irra_col and temp_col:
                    et_col = '{}_{}'.format(sensor.node.code,
                                            Col.evapotranspiration)
                    et_df = get_evapotranspiration_df(final_df,
                                                      et_col,
                                                      temp_col,
                                                      irra_col,
                                                      granularity='H')
                    et_df = et_df.where((pd.notnull(et_df)), None)
                    serie = self.get_serie(
                        sensor.node,
                        sensor,
                        Col.evapotranspiration,
                        et_df,
                        from_date_real,
                        to_date,
                        'line',
                    )
                    if serie:
                        series_by_sensor_type[
                            sensor.sensor_type.sensor_type].append(serie)

            elif sensor.code == Col.precipitation:
                serie = self.get_serie(sensor.node, sensor,
                                       Col.precipitation_simple, final_df,
                                       from_date_real, to_date, 'bar')
                if serie:
                    series_by_sensor_type[
                        sensor.sensor_type.sensor_type].append(serie)

                serie = self.get_serie(sensor.node, sensor, sensor.code,
                                       final_df, from_date_real, to_date)
                if serie:
                    series_by_sensor_type[
                        sensor.sensor_type.sensor_type].append(serie)

            elif str(sensor.sensor_type.sensor_type) == 'irrigation' or str(
                    sensor.sensor_type.sensor_type) == 'irrigation-community':
                serie = self.get_serie(sensor.node, sensor, sensor.code,
                                       final_df, from_date_real, to_date,
                                       'bar')
                if serie:
                    sensorType = sensor.sensor_type.sensor_type + str(
                        number_of_cr_nodes)
                    series_by_sensor_type[sensorType].append(serie)
                    number_of_cr_nodes = number_of_cr_nodes + 1

            elif str(sensor.sensor_type.sensor_type) == 'spraying-irrigation' or str(sensor.sensor_type.sensor_type) == 'spraying-drainage'\
                    or str(sensor.sensor_type.sensor_type) == 'spraying-irrigation-community':
                serie = self.get_serie(sensor.node, sensor, sensor.code,
                                       final_df, from_date_real, to_date,
                                       'bar')
                if serie:
                    sensorType = sensor.sensor_type.sensor_type + str(
                        number_of_cr_spraying_nodes)
                    series_by_sensor_type[sensorType].append(serie)
                    number_of_cr_spraying_nodes = number_of_cr_spraying_nodes + 1

            elif str(sensor.sensor_type.sensor_type) == 'drainage':
                serie = self.get_serie(sensor.node, sensor, sensor.code,
                                       final_df, from_date_real, to_date,
                                       'line')
                if serie:
                    sensorType = sensor.sensor_type.sensor_type + str(
                        number_of_drainage_nodes)
                    series_by_sensor_type[sensorType].append(serie)
                    number_of_drainage_nodes = number_of_drainage_nodes + 1

            elif str(sensor.sensor_type.sensor_type) == 'conductivity':
                serie = self.get_serie(sensor.node, sensor, sensor.code,
                                       final_df, from_date_real, to_date,
                                       'bar')
                if serie:
                    sensorType = sensor.sensor_type.sensor_type + str(
                        number_of_conductivity_nodes)
                    series_by_sensor_type[sensorType].append(serie)
                    number_of_conductivity_nodes = number_of_conductivity_nodes + 1

            elif str(sensor.sensor_type.sensor_type) == 'humidity':
                serie = self.get_serie(sensor.node, sensor, sensor.code,
                                       final_df, from_date_real, to_date,
                                       'line')
                if serie:
                    if len(list_of_hdav_nodes) > 0:
                        try:
                            list_of_hdav_nodes.index(sensor.node)
                            sensorType = list_of_hdav_sensors[
                                list_of_hdav_nodes.index(sensor.node)]

                        except:
                            sensorType = sensor.sensor_type.sensor_type + str(
                                number_of_hdav_nodes)
                            number_of_hdav_nodes = number_of_hdav_nodes + 1
                            list_of_hdav_nodes.append(sensor.node)
                            list_of_hdav_sensors.append(sensorType)
                    else:
                        sensorType = sensor.sensor_type.sensor_type + str(
                            number_of_hdav_nodes)
                        number_of_hdav_nodes = number_of_hdav_nodes + 1
                        list_of_hdav_nodes.append(sensor.node)
                        list_of_hdav_sensors.append(sensorType)

                    series_by_sensor_type[sensorType].append(serie)

            elif str(sensor.sensor_type.sensor_type) == 'irrigation-time':
                serie = self.get_serie(sensor.node, sensor, sensor.code,
                                       final_df, from_date_real, to_date,
                                       'line')
                if serie:
                    if len(list_of_time_nodes) > 0:
                        try:
                            list_of_time_nodes.index(sensor.node)
                            sensorType = list_of_time_sensors[
                                list_of_time_nodes.index(sensor.node)]

                        except:
                            sensorType = sensor.sensor_type.sensor_type + str(
                                number_of_time_nodes)
                            number_of_time_nodes = number_of_time_nodes + 1
                            list_of_time_nodes.append(sensor.node)
                            list_of_time_sensors.append(sensorType)
                    else:
                        sensorType = sensor.sensor_type.sensor_type + str(
                            number_of_time_nodes)
                        number_of_time_nodes = number_of_time_nodes + 1
                        list_of_time_nodes.append(sensor.node)
                        list_of_time_sensors.append(sensorType)

                    series_by_sensor_type[sensorType].append(serie)

            elif str(sensor.sensor_type.sensor_type) == 'conductivity_drainage':
                serie = self.get_serie(sensor.node, sensor, sensor.code,
                                       final_df, from_date_real, to_date,
                                       'line')
                if serie:
                    series_by_sensor_type[
                        sensor.sensor_type.sensor_type].append(serie)

            elif str(sensor.sensor_type.sensor_type) == 'precipitation':
                serie = self.get_serie(sensor.node, sensor, sensor.code,
                                       final_df, from_date_real, to_date,
                                       'bar')
                if serie:
                    series_by_sensor_type[
                        sensor.sensor_type.sensor_type].append(serie)

            elif str(sensor.sensor_type.sensor_type) == 'wind-speed':
                serie = self.get_serie(sensor.node, sensor, sensor.code,
                                       final_df, from_date_real, to_date,
                                       'bar')
                if serie:
                    series_by_sensor_type[
                        sensor.sensor_type.sensor_type].append(serie)

            elif str(sensor.sensor_type.sensor_type) == 'wind-direction':
                serie = self.get_serie(sensor.node, sensor, sensor.code,
                                       final_df, from_date_real, to_date,
                                       'bar')
                if serie:
                    series_by_sensor_type[
                        sensor.sensor_type.sensor_type].append(serie)
                    
            elif str(sensor.sensor_type.sensor_type) == 'volumen_hydroponic':
                serie = self.get_serie(sensor.node, sensor, sensor.code,
                                        final_df, from_date_real, to_date,
                                        'bar')
                if serie:
                    series_by_sensor_type[
                        sensor.sensor_type.sensor_type].append(serie)

            else:
                serie = self.get_serie(sensor.node, sensor, sensor.code,
                                       final_df, from_date_real, to_date)
                if serie:
                    series_by_sensor_type[
                        sensor.sensor_type.sensor_type].append(serie)
        return series_by_sensor_type

    def get_data(self, farmland, real_sensors, calc_sensors, remove_sensors,
                 final_nodes, from_date, to_date, from_date_real_date):
        appended_dfs = []
        mongo_data_array = []

        #getting node_codes
        for sensor in real_sensors:
            if sensor.sensor_type.chart is True:
                if len(mongo_data_array) == 0:
                    dic = {}
                    dic['node_code'] = sensor.node.code
                    mongo_data_array.append(dic)

                else:
                    consult_array = [
                        element for element in mongo_data_array
                        if element['node_code'] == sensor.node.code
                    ]
                    if len(consult_array) == 0:
                        dic = {}
                        dic['node_code'] = sensor.node.code
                        mongo_data_array.append(dic)

        #getting multiprocess mongo_data
        procs = []
        manager = Manager()
        return_dict = manager.dict()
        # instantiating process with arguments
        for mongo_data_array_i in mongo_data_array:
            proc = Process(target=get_data_from_mongodb,
                           args=(mongo_data_array_i['node_code'],
                                 int(from_date), int(to_date), return_dict))
            procs.append(proc)
            proc.start()

        # complete the processes
        for proc in procs:
            proc.join()

        for sensor in real_sensors:
            if sensor.sensor_type.chart is True:
                try:
                    mongo_data = []
                    consult_array = [
                        element for element in mongo_data_array
                        if element['node_code'] == sensor.node.code
                    ]
                    if len(consult_array) == 1:
                        print("\n\n\n***********************************")
                        print(mongo_data_array)
                        print(consult_array[0]['node_code'])
                        print("***********************************")
                        mongo_data = return_dict[consult_array[0]['node_code']]

                    if len(mongo_data) > 0:
                        sensors = []
                        sensors.append(sensor)
                        sensors_data_df = get_sensors_data(farmland,
                                                            sensors,
                                                            mongo_data,
                                                            serialize=True)
                        # Replace column names to 'sensor_column_name'
                        for column in sensors_data_df.columns:
                            sensors_data_df = sensors_data_df.rename(
                                columns={
                                    column:
                                    '{}_{}'.format(sensor.node.code,
                                                    column)
                                })

                        sensors_data_df = sensors_data_df[
                            ~sensors_data_df.index.duplicated(
                                keep='first')]
                        appended_dfs.append(sensors_data_df)

                except Exception as e:
                    traceback.print_exc()
                    print(e)

        if len(appended_dfs) > 0:
            try:
                final_df = pd.concat(appended_dfs,
                                     axis=1,
                                     verify_integrity=True)
            except Exception as e:
                traceback.print_exc()
                print(e)
                final_df = appended_dfs[0]
        else:
            return None, None

        final_df.index = pd.to_datetime(final_df.index)
        final_df = final_df.sort_index()
        final_df = final_df.truncate(before=from_date_real_date)
        final_df = final_df.where((pd.notnull(final_df)), None)
        
        if len(calc_sensors) > 0:
            final_df = calculate_sensors(farmland, final_df, calc_sensors)
        final_sensors = list(
            set(calc_sensors + real_sensors) - set(remove_sensors))

        return final_df, final_sensors

    def get_charts_from_series(self, series_by_sensor_type, farmland):
        """
        Return dict of charts from series sensor types
        {
           measures:[
              {
                 name:"Measure/chart name",
                 code: "Code for icon purposes"
                 unit:"m/s",
                 showChart: boolean,
                 showTable: boolean,
                 color: #000000 (hex RGB color),
                 format:{},
                 series:[
                    {
                       name:"label_de_la_serie",
                       data:[
                          {
                             "name":875916000000,
                             "value":[875916000000, 16]
                          },
                          {
                             "name":876002400000,
                             "value":[876002400000, 21]
                          }
                       ]
                    },
                 ]
              }
           ]
        }
        :param series_by_sensor_type: series
        :param farmland: Farmland code
        :return:
        """

        measures = []
        for idx, series in series_by_sensor_type.items():
            idx = ''.join((x for x in idx if not x.isdigit()))
            sensor_type = SensorType.objects.get(sensor_type=idx)
            date_format = 'time'
            if sensor_type.sensor_type == 'spraying-irrigation' or \
                    sensor_type.sensor_type == 'spraying-drainage' or \
                    sensor_type.sensor_type == 'irrigation' or \
                    sensor_type.sensor_type == 'conductivity' or \
                    sensor_type.sensor_type == 'volumen_hydroponic':
                date_format = 'date'
            measure = {
                'name': sensor_type.name,
                'code': sensor_type.sensor_type,
                'unit': sensor_type.units,
                'showChart': sensor_type.chart,
                'showTable': sensor_type.table,
                'color': sensor_type.color,
                'min': sensor_type.threshold_min,
                'max': sensor_type.threshold_max,
                'dateFormat': date_format,
                'format': {},
                'series': series
            }
            measures.append(measure)

        return {'measures': measures}


class SensorDataFullView(APIView):
    """
    Get sensors data from DynamoDB.
    Same from_date and to_date in every node
    POST DATA:
        {
           nodes: [{
              id: <node_id>,
              sensors: [<sensor_id>, ... , <sensor_id>],
              from_date: timestamp,
              to_date: timestamp,
           },{
              id: <node_id>,
              sensors: [<sensor_id],
              from_date: timestamp,
              to_date: timestamp,
           }]
        }

    URL example: api/farmlands/Valdeojo/sensors/data/

    """
    permission_classes = [UserFarmlandPermission]

    def post(self, request, *args, **kwargs):
        farmland_name = self.kwargs.get('name', None)
        farmland = get_object_or_404(Farmland, code=farmland_name)
        data = self.request.data
        #print(data)

        # Check for errors in data: nodes or dates
        if 'nodes' not in data:
            return Response(status=status.HTTP_404_NOT_FOUND,
                            data={'error': _('Post body not present')})
        try:
            from_date, to_date, from_date_real, from_date_real_date = self.get_dates(
                data.get('nodes'))
        except Exception:
            return Response(
                status=status.HTTP_412_PRECONDITION_FAILED,
                data={
                    'error':
                    _('All date interval should be the same (from_date, to_date)'
                      )
                })

        final_nodes, real_sensors, calc_sensors, remove_sensors = calculate_node_sensors(
            farmland, data.get('nodes'))

        # Calculate data
        final_df, final_sensors = self.get_data(farmland, real_sensors,
                                                calc_sensors, remove_sensors,
                                                final_nodes, from_date,
                                                to_date, from_date_real_date)

        if final_df is None:
            return Response({'measures': []})

        # get series_by_sensor_type
        series_by_sensor_type = self.get_series_by_sensor_type(
            final_df, from_date_real, to_date, final_sensors, real_sensors)

        return Response(
            self.get_charts_from_series(series_by_sensor_type, farmland))

    def get_dates(self, nodes):
        """
        Calculate dates to get data between them
        from_date: From date real truncated to 00:00:00
        from_date_real: From date to get data
        to_date: End date to get data
        :param nodes:
        :return:
        """
        now_date = datetime.utcnow()
        from_date = to_date = from_date_real = from_date_real_date = None
        last_to_date = last_from_date = None

        # Get from_date to_date
        for node in nodes:
            # Last day if the dates are not set
            from_date_real = node.get(
                'from_date', (now_date - timedelta(days=1)).timestamp())
            from_date_real_date = datetime.fromtimestamp(from_date_real)

            # Local time!
            tz = pytz.timezone(settings.LOCAL_TZ)
            local_from_date = pytz.utc.localize(from_date_real_date,
                                                is_dst=None).astimezone(tz)
            from_date = local_from_date - timedelta(
                hours=local_from_date.hour,
                minutes=local_from_date.minute,
                seconds=local_from_date.second,
                microseconds=local_from_date.microsecond)

            from_date = from_date.timestamp()
            to_date = node.get('to_date', now_date.timestamp())

            if last_from_date and last_from_date != from_date_real:
                raise Exception
            else:
                last_from_date = from_date_real

            if last_to_date and last_to_date != to_date:
                raise Exception
            else:
                last_to_date = to_date

        return from_date, to_date, from_date_real, from_date_real_date

    def get_serie(self,
                  node_db,
                  sensor,
                  code,
                  data_df,
                  from_date,
                  to_date,
                  chart_type='line'):
        data = []
        node_code_col = '{}_{}'.format(node_db.code, code)
        index = data_df.index.tolist()
        counter = 0
        if node_code_col in data_df.columns:
            for value in data_df[node_code_col].tolist():
                item = {
                    'name': int(index[counter].timestamp()),
                    'value': [int(index[counter].timestamp()), value]
                }
                if index[counter].timestamp() == from_date or index[
                        counter].timestamp() == to_date or value is not None:
                    data.append(item)
                counter = counter + 1

            if code == Col.precipitation:
                sensor_code = '{} acumulada'.format(sensor.code)
            else:
                sensor_code = sensor.name

            serie = {
                'name': '{} '.format(sensor_code),
                'data': data,
                'thresholds': [sensor.min_level, sensor.max_level],
                'chart_type': chart_type
            }
            return serie
        return None

    def get_series_by_sensor_type(self, final_df, from_date_real, to_date,
                                  final_sensors, real_sensors):
        series_by_sensor_type = defaultdict(list)
        final_sensors = sorted(final_sensors,
                               key=lambda x: x.order,
                               reverse=False)
        for sensor in final_sensors:
            if sensor.code == Col.evapotranspiration:
                irra_col = temp_col = None
                for ts in real_sensors:
                    if ts.code == Col.temperature:
                        temp_col = '{}_{}'.format(ts.node.code,
                                                  Col.temperature)
                    if ts.code == Col.irradiance:
                        irra_col = '{}_{}'.format(ts.node.code, Col.irradiance)

                if irra_col and temp_col:
                    et_col = '{}_{}'.format(sensor.node.code,
                                            Col.evapotranspiration)
                    et_df = get_evapotranspiration_df(final_df,
                                                      et_col,
                                                      temp_col,
                                                      irra_col,
                                                      granularity='H')
                    et_df = et_df.where((pd.notnull(et_df)), None)
                    serie = self.get_serie(
                        sensor.node,
                        sensor,
                        Col.evapotranspiration,
                        et_df,
                        from_date_real,
                        to_date,
                        'line',
                    )
                    if serie:
                        series_by_sensor_type[
                            sensor.sensor_type.sensor_type].append(serie)

            elif sensor.code == Col.precipitation:
                serie = self.get_serie(sensor.node, sensor,
                                       Col.precipitation_simple, final_df,
                                       from_date_real, to_date, 'bar')
                if serie:
                    series_by_sensor_type[
                        sensor.sensor_type.sensor_type].append(serie)

                serie = self.get_serie(sensor.node, sensor, sensor.code,
                                       final_df, from_date_real, to_date)
                if serie:
                    series_by_sensor_type[
                        sensor.sensor_type.sensor_type].append(serie)

            elif str(sensor.sensor_type.sensor_type) == 'irrigation' or str(
                    sensor.sensor_type.sensor_type) == 'irrigation-community':
                serie = self.get_serie(sensor.node, sensor, sensor.code,
                                       final_df, from_date_real, to_date,
                                       'bar')
                if serie:
                    series_by_sensor_type[
                        sensor.sensor_type.sensor_type].append(serie)

            elif str(sensor.sensor_type.sensor_type) == 'spraying-irrigation' or str(sensor.sensor_type.sensor_type) == 'spraying-drainage' or \
                    str(sensor.sensor_type.sensor_type) == 'spraying-irrigation-community':
                serie = self.get_serie(sensor.node, sensor, sensor.code,
                                       final_df, from_date_real, to_date,
                                       'bar')
                if serie:
                    series_by_sensor_type[
                        sensor.sensor_type.sensor_type].append(serie)

            elif str(sensor.sensor_type.sensor_type) == 'irrigation-time':
                serie = self.get_serie(sensor.node, sensor, sensor.code,
                                       final_df, from_date_real, to_date,
                                       'line')
                if serie:
                    series_by_sensor_type[
                        sensor.sensor_type.sensor_type].append(serie)

            elif str(sensor.sensor_type.sensor_type) == 'conductivity' or str(sensor.sensor_type.sensor_type) == 'conductivity_drainage':
                serie = self.get_serie(sensor.node, sensor, sensor.code,
                                       final_df, from_date_real, to_date,
                                       'line')
                if serie:
                    series_by_sensor_type[
                        sensor.sensor_type.sensor_type].append(serie)

            elif str(sensor.sensor_type.sensor_type) == 'precipitation':
                serie = self.get_serie(sensor.node, sensor, sensor.code,
                                       final_df, from_date_real, to_date,
                                       'bar')
                if serie:
                    series_by_sensor_type[
                        sensor.sensor_type.sensor_type].append(serie)

            elif str(sensor.sensor_type.sensor_type) == 'wind-speed':
                serie = self.get_serie(sensor.node, sensor, sensor.code,
                                       final_df, from_date_real, to_date,
                                       'bar')
                if serie:
                    series_by_sensor_type[
                        sensor.sensor_type.sensor_type].append(serie)

            elif str(sensor.sensor_type.sensor_type) == 'wind-direction':
                serie = self.get_serie(sensor.node, sensor, sensor.code,
                                       final_df, from_date_real, to_date,
                                       'bar')
                if serie:
                    series_by_sensor_type[
                        sensor.sensor_type.sensor_type].append(serie)
            else:
                serie = self.get_serie(sensor.node, sensor, sensor.code,
                                       final_df, from_date_real, to_date)
                if serie:
                    series_by_sensor_type[
                        sensor.sensor_type.sensor_type].append(serie)
        return series_by_sensor_type

    def get_data(self, farmland, real_sensors, calc_sensors, remove_sensors,
                 final_nodes, from_date, to_date, from_date_real_date):
        appended_dfs = []

        for sensor in real_sensors:
            #print(real_sensors)
            #print("**********")
            #print("\n\n\n\n")
            try:
                mongo_data = get_data_from_mongodb(sensor.node.code,
                                                   int(from_date),
                                                   int(to_date))
                if len(mongo_data) > 0:
                    # Real sensors filtered by node
                    # node_real_sensors = [sensor_filter for sensor_filter in real_sensors if sensor_filter.node.code == sensor.node.code]
                    sensors = []
                    sensors.append(sensor)
                    sensors_data_df = get_sensors_data_full(farmland,
                                                            sensors,
                                                            mongo_data,
                                                            serialize=True)

                    # Replace column names to 'sensor_column_name'
                    for column in sensors_data_df.columns:
                        sensors_data_df = sensors_data_df.rename(columns={
                            column:
                            '{}_{}'.format(sensor.node.code, column)
                        })

                    sensors_data_df = sensors_data_df[~sensors_data_df.index.
                                                      duplicated(keep='first')]
                    appended_dfs.append(sensors_data_df)

            except Exception as e:
                traceback.print_exc()
                print(e)

        print(appended_dfs)

        if len(appended_dfs) > 0:
            try:
                final_df = pd.concat(appended_dfs, axis=1, ignore_index=True)
            except Exception as e:
                traceback.print_exc()
                print(e)
                final_df = appended_dfs[0]
        else:
            return None, None

        index = 0

        for sensor in real_sensors:
            final_df = final_df.rename(
                columns={index: '{}_{}'.format(sensor.node.code, sensor.code)})
            index = index + 1

        print(final_df)
        if len(calc_sensors) > 0:
            final_df = calculate_sensors(farmland, final_df, calc_sensors)
        final_sensors = list(
            set(calc_sensors + real_sensors) - set(remove_sensors))
        #print(final_df)
        # Truncate to from_date_real
        final_df.index = pd.to_datetime(final_df.index)
        final_df = final_df.sort_index()
        final_df = final_df.truncate(before=from_date_real_date)
        final_df = final_df.where((pd.notnull(final_df)), None)
        #print(final_df)

        return final_df, final_sensors

    def get_charts_from_series(self, series_by_sensor_type, farmland):
        """
        Return dict of charts from series sensor types
        {
           measures:[
              {
                 name:"Measure/chart name",
                 code: "Code for icon purposes"
                 unit:"m/s",
                 showChart: boolean,
                 showTable: boolean,
                 color: #000000 (hex RGB color),
                 format:{},
                 series:[
                    {
                       name:"label_de_la_serie",
                       data:[
                          {
                             "name":875916000000,
                             "value":[875916000000, 16]
                          },
                          {
                             "name":876002400000,
                             "value":[876002400000, 21]
                          }
                       ]
                    },
                 ]
              }
           ]
        }
        :param series_by_sensor_type: series
        :param farmland: Farmland code
        :return:
        """

        measures = []
        for idx, series in series_by_sensor_type.items():
            sensor_type = SensorType.objects.get(sensor_type=idx)
            date_format = 'time'
            if sensor_type.sensor_type == 'spraying-irrigation' or \
                    sensor_type.sensor_type == 'spraying-drainage' or \
                    sensor_type.sensor_type == 'irrigation' or \
                    sensor_type.sensor_type == 'volumen_hydroponic':
                date_format = 'date'
            measure = {
                'name': sensor_type.name,
                'code': sensor_type.sensor_type,
                'unit': sensor_type.units,
                'showChart': True,
                'showTable': sensor_type.table,
                'color': sensor_type.color,
                'min': sensor_type.threshold_min,
                'max': sensor_type.threshold_max,
                'dateFormat': date_format,
                'format': {},
                'series': series
            }
            measures.append(measure)

        return {'measures': measures}


class SensorComparativeView(APIView):
    """
    Get sensor data from DynamoDB for N sensors (in 1 node) in different period times
    Every diff to_date - from_date must be the same
    POST DATA:
        {
           nodes: [{
              id: <node_id>,
              sensors: [<sensor_id_1>, ... , <sensor_id_N>],
              from_date: timestamp,
              to_date: timestamp,
           },{
              id: <node_id>,
              sensors: [<sensor_id_1>, ... , <sensor_id_N>],
              from_date: timestamp,
              to_date: timestamp,
           }]
        }

    URL example: api/farmlands/Valdeojo/sensors/comparative/
    """
    permission_classes = [UserFarmlandPermission]

    def post(self, request, *args, **kwargs):
        farmland_name = self.kwargs.get('name', None)
        farmland = Farmland.objects.get(code=farmland_name)
        data = self.request.data
        range_appended_dfs = []
        nodes = data.get('nodes')

        error = self.check_data(nodes)
        if error:
            return Response(status=status.HTTP_412_PRECONDITION_FAILED,
                            data=error)

        diff_dates = 0
        ranges = []
        range_count = 1
        for node in nodes:
            from_date_real = node.get('from_date')
            from_date_real_date = datetime.fromtimestamp(from_date_real)
            # We need to get data from 00:00:00 for pluviometry calculations (LOCAL TIME)
            tz = pytz.timezone(settings.LOCAL_TZ)
            local_from_date = pytz.utc.localize(from_date_real_date,
                                                is_dst=None).astimezone(tz)
            from_date = local_from_date - timedelta(
                hours=local_from_date.hour,
                minutes=local_from_date.minute,
                seconds=local_from_date.second,
                microseconds=local_from_date.microsecond)
            from_date = from_date.timestamp()
            to_date = node.get('to_date')

            # Check dates length (with real dates)
            if diff_dates == 0:
                diff_dates = to_date - from_date_real
            elif to_date - from_date_real != diff_dates:
                return Response(
                    status=status.HTTP_412_PRECONDITION_FAILED,
                    data={
                        'error':
                        _('All date interval should have the same length')
                    })

            # Keep all ranges in a list of ranges (to truncate)
            ranges.append({
                'from_date': from_date,
                'from_date_real': from_date_real,
                'to_date': to_date,
                'range': range_count
            })
            range_count += 1

        final_nodes, real_sensors, calc_sensors, remove_sensors = calculate_node_sensors(
            farmland, nodes)

        for ran in ranges:
            appended_dfs = []
            from_date = ran.get('from_date')
            to_date = ran.get('to_date')
            from_date_real_date = datetime.fromtimestamp(
                ran.get('from_date_real'))

            for node in final_nodes:
                try:
                    mongo_data = get_data_from_mongodb(
                        node.code, int(from_date),
                        int(to_date + farmland.frequency * 60))
                    if len(mongo_data) > 0:
                        # Real sensors filtered by node
                        node_real_sensors = [
                            sensor for sensor in real_sensors
                            if sensor.node.code == node.code
                        ]
                        sensors_data_df = get_sensors_data(farmland,
                                                           node_real_sensors,
                                                           mongo_data,
                                                           serialize=True)
                        # Replace column names to 'sensor_column_name'
                        for column in sensors_data_df.columns:
                            sensors_data_df = sensors_data_df.rename(
                                columns={
                                    column: '{}_{}'.format(node.code, column)
                                })

                        appended_dfs.append(sensors_data_df)

                except Exception as e:
                    traceback.print_exc()
                    print(e)

            if len(appended_dfs) > 0:
                partial_df = pd.concat(appended_dfs,
                                       axis=1,
                                       verify_integrity=True)
            else:
                return Response({'measures': []})

            if len(calc_sensors) > 0:
                partial_df = calculate_sensors(farmland, partial_df,
                                               calc_sensors)

            # Truncate to from_date_real
            partial_df = partial_df.truncate(before=from_date_real_date)
            partial_df = partial_df.where((pd.notnull(partial_df)), None)

            range_appended_dfs.append(partial_df)

        final_sensors = list(
            set(calc_sensors + real_sensors) - set(remove_sensors))

        series_by_sensor = self.get_series_by_sensor(range_appended_dfs,
                                                     final_sensors,
                                                     real_sensors)
        return Response(self.get_charts_from_series(series_by_sensor,
                                                    farmland))

    def check_data(self, nodes):
        last_node = None
        last_sensors = None

        for node in nodes:
            node_id = node.get('id')
            if not last_node:
                last_node = node_id
            elif last_node != node_id:
                return {'error': _('Only 1 node per comparative calling')}

            sensors = node.get('sensors')
            if not last_sensors:
                last_sensors = sensors
            elif last_sensors != sensors:
                return {
                    'error':
                    _('There should be the same sensors in each date range / node'
                      )
                }

    def get_series_by_sensor(self, range_appended_dfs, final_sensors,
                             real_sensors):
        series_by_sensor = defaultdict(list)
        for range_count, final_df in enumerate(range_appended_dfs, 1):
            for sensor in final_sensors:
                if sensor.code == Col.evapotranspiration:
                    irra_col = temp_col = None
                    for ts in real_sensors:
                        if ts.code == Col.temperature:
                            temp_col = '{}_{}'.format(ts.node.code,
                                                      Col.temperature)
                        if ts.code == Col.irradiance:
                            irra_col = '{}_{}'.format(ts.node.code,
                                                      Col.irradiance)

                    if irra_col and temp_col:
                        et_col = '{}_{}'.format(sensor.node.code,
                                                Col.evapotranspiration)
                        et_df = get_evapotranspiration_df(final_df,
                                                          et_col,
                                                          temp_col,
                                                          irra_col,
                                                          granularity='H')
                        et_df = et_df.where((pd.notnull(et_df)), None)
                        serie = self.get_serie(sensor, Col.evapotranspiration,
                                               et_df, range_count)
                        if serie:
                            series_by_sensor[sensor.id].append(serie)

                elif sensor.code == Col.precipitation:
                    serie = self.get_serie(sensor,
                                           Col.precipitation_simple,
                                           final_df,
                                           range_count,
                                           chart_type='bar')
                    if serie:
                        series_by_sensor[sensor.id].append(serie)

                    serie = self.get_serie(sensor, sensor.code, final_df,
                                           range_count)
                    if serie:
                        series_by_sensor[sensor.id].append(serie)

                else:
                    serie = self.get_serie(sensor, sensor.code, final_df,
                                           range_count)
                    if serie:
                        series_by_sensor[sensor.id].append(serie)
        return series_by_sensor

    def get_serie(self, sensor, code, data_df, range_count, chart_type='line'):
        data = []
        i = 0
        col_name = '{}_{}'.format(sensor.node.code, code)
        for index, value in data_df[col_name].items():
            item = {'name': int(index.timestamp()), 'value': [i, value]}
            data.append(item)
            i += 1
        serie = {
            'name': '{} {} {}'.format(code, _('Range'), range_count),
            'data': data,
            'thresholds': [sensor.min_level, sensor.max_level],
            'chart_type': chart_type
        }
        return serie

    def get_charts_from_series(self, series_by_sensor, farmland):
        """
        Return dict of charts from series sensor types
        {
           charts:[
              {
                 name:"Chart name",
                 code: "code for icon purposes"
                 unit:"m/s",
                 format:{},
                 series:[
                    {
                       name: Espacio Temporal X
                       data:[
                          {
                             "name":875916000000,
                             "value":[0, 16]
                          },
                          {
                             "name":876002400000,
                             "value":[1, 21]
                          }
                       ]
                    },
                 ]
              }
           ]
        }
        :param series_by_sensor: series
        :param farmland: Farmland
        :return:
        """

        measures = []
        for idx, series in series_by_sensor.items():
            sensor = Sensor.objects.get(id=idx, node__farmland=farmland)
            sensor_title = _('Sensor')
            chart = {
                'name':
                '{} ({}) - {}: {} ({})'.format(sensor.node.name,
                                               sensor.node.code, sensor_title,
                                               sensor.sensor_type.name,
                                               sensor.code),
                'code':
                sensor.sensor_type.sensor_type,
                'unit':
                sensor.sensor_type.units,
                'showChart':
                sensor.sensor_type.chart,
                'showTable':
                sensor.sensor_type.table,
                'color':
                sensor.sensor_type.color,
                'format': {},
                'series':
                series
            }
            measures.append(chart)

        return {'measures': measures}


class KpiEvapotranspiration(APIView):
    """ Calculates Evotranspiration KPI from Temperature and Radiation for a Farmland weather_station nodes
        on a period time range (from_date, to_date)
    """

    permission_classes = [UserFarmlandPermission]

    def post(self, request, *args, **kwargs):
        farmland_name = self.kwargs.get('name', None)
        farmland = Farmland.objects.get(code=farmland_name)
        data = self.request.data

        now_date = datetime.utcnow()
        from_date = data.get('from_date',
                             (now_date - timedelta(days=1)).timestamp())
        to_date = data.get('to_date', now_date.timestamp())

        nodes = Node.objects.filter(farmland=farmland, weather_station=True)
        temp_code = temp_sensor = irradiance_code = irradiance_sensor = None

        for node in nodes:
            for sensor in node.sensors.all():
                if sensor.sensor_type.sensor_type == Col.temperature:
                    temp_code = node.code
                    temp_sensor = sensor
                elif sensor.sensor_type.sensor_type == Col.irradiance:
                    irradiance_code = node.code
                    irradiance_sensor = sensor
        try:
            if temp_code and temp_sensor and irradiance_code and irradiance_sensor:

                mongo_data_temp = get_data_from_mongodb(
                    temp_code, int(from_date),
                    int(to_date + farmland.frequency * 60))

                mongo_data_irradiance = get_data_from_mongodb(
                    irradiance_code, int(from_date),
                    int(to_date + farmland.frequency * 60))

                if len(mongo_data_temp) > 0 and len(mongo_data_irradiance) > 0:
                    temp_data_df = get_sensors_data(farmland, [temp_sensor],
                                                    mongo_data_temp,
                                                    serialize=False)
                    irradiance_data_df = get_sensors_data(
                        farmland, [irradiance_sensor],
                        mongo_data_irradiance,
                        serialize=False)

                    data_df = pd.concat([temp_data_df, irradiance_data_df],
                                        axis=1,
                                        sort=False)

                    kpi_value = get_evapotranspiration_kpi(data_df)
                    kpi = {
                        'name': _('Evapotranspiration'),
                        'value': kpi_value,
                        'unit': 'mm',
                        'code': Code.evapotranspiration
                    }
                    return Response(kpi)
                else:
                    kpi = {
                        'name': _('Evapotranspiration'),
                        'value': None,
                        'unit': 'mm',
                        'code': Code.evapotranspiration
                    }
                    return Response(kpi)

        except Exception as e:
            print(e)

        return Response(status=status.HTTP_400_BAD_REQUEST,
                        data={'error': _('Error retrieving KPI')})


class KpiColdHours(APIView):
    """ Calculates Cold Hours (in hours) from 1 oct last year to 30 sept this year
    """

    permission_classes = [UserFarmlandPermission]

    def post(self, request, *args, **kwargs):
        farmland_name = self.kwargs.get('name', None)
        farmland = Farmland.objects.get(code=farmland_name)

        now_date = datetime.utcnow()
        year = now_date.year - 1
        if now_date.month >= 10 and now_date.day >= 1:
            year = now_date.year

        # from 1-oct last year to 30-sept this year
        from_date = datetime(year, 10, 1, 0, 0, 0).timestamp()
        to_date = datetime(year + 1, 9, 30, 0, 0, 0).timestamp()

        nodes = Node.objects.filter(farmland=farmland, weather_station=True)
        node_code = sensors = None

        for node in nodes:
            for sensor in node.sensors.all():
                if sensor.sensor_type.sensor_type == Col.temperature:
                    node_code = node.code
                    sensors = [sensor]

        if node_code and sensors:
            try:

                mongo_data = get_data_from_mongodb(
                    node.code, int(from_date),
                    int(to_date + farmland.frequency * 60))
                if len(mongo_data) > 0:
                    data_df = get_sensors_data(farmland, sensors, mongo_data)

                    kpi_value = get_cold_hours(data_df,
                                               farmland.cold_hour_threshold,
                                               farmland.frequency)
                    kpi = {
                        'name': _('Cold Hours'),
                        'value': round(kpi_value, 2),
                        'threshold': farmland.cold_hour_threshold,
                        'unit': _('Hours'),
                        'code': Code.cold_hours
                    }
                    return Response(kpi)
                else:
                    kpi = {
                        'name': _('Cold Hours'),
                        'value': None,
                        'threshold': farmland.cold_hour_threshold,
                        'unit': _('Hours'),
                        'code': Code.cold_hours
                    }
                    return Response(kpi)

            except Exception as e:
                print(e)

        return Response(status=status.HTTP_400_BAD_REQUEST,
                        data={'error': _('Error retrieving KPI')})


class KpiPrecipitation(APIView):
    """ Calculates total cummulative Precipitation (in mm)
    from 1 oct last year to 30 sept this year (hydrological year)
    """

    permission_classes = [UserFarmlandPermission]

    def post(self, request, *args, **kwargs):
        farmland_name = self.kwargs.get('name', None)
        farmland = Farmland.objects.get(code=farmland_name)

        now_date = datetime.utcnow()
        year = now_date.year - 1
        if now_date.month >= 10 and now_date.day >= 1:
            year = now_date.year

        # from 1-oct last year to 30-sept this year (hydrological year)
        from_date = datetime(year, 10, 1, 0, 0, 0).timestamp()
        to_date = datetime(year + 1, 9, 30, 0, 0, 0).timestamp()

        nodes = Node.objects.filter(farmland=farmland, weather_station=True)
        node_code = sensor = None

        for node in nodes:
            for sensor in node.sensors.all():
                if sensor.sensor_type.sensor_type == Col.precipitation:
                    node_code = node.code
                    sensor = sensor

        if node_code and sensor:
            try:

                mongo_data = get_data_from_mongodb(
                    node.code, int(from_date),
                    int(to_date + farmland.frequency * 60))
                if len(mongo_data) > 0:
                    data_df = get_sensors_data(farmland, [sensor], mongo_data)

                    kpi_value = data_df[Col.precipitation_simple].sum()
                    kpi = {
                        'name': _('Precipitation'),
                        'value': round(kpi_value, 2),
                        'unit': sensor.sensor_type.units,
                        'code': sensor.code
                    }
                    return Response(kpi)
                else:
                    kpi = {
                        'name': _('Precipitation'),
                        'value': None,
                        'unit': 'mm',
                        'code': Code.precipitation
                    }
                    return Response(kpi)

            except Exception as e:
                print(e)

        return Response(status=status.HTTP_400_BAD_REQUEST,
                        data={'error': _('Error retrieving KPI')})


class KpisMap(APIView):
    permission_classes = [UserFarmlandPermission]

    def get(self, request, *args, **kwargs):
        """
        Get Weather station/s data
            Temperature: Latest data and yesterday min & max
            Wind Speed: Latest
            Wind Direction: Latest N, S, E, O...
            Precipitations: Daily accumulated precipitation
            Relative humidity: Latest
            Irradiance: Latest
            Evapotranspiration: Daily ET

            Everything else is removed
        :param request:
        :param args:
        :param kwargs:
        :return:
        """

        simple_data = {
            'name': '',
            'value': '-',
            'date': '',
            'units': '',
            'code': ''
        }
        temperature_data = {
            'name': '',
            'value': '-',
            'min': '-',
            'max': '-',
            'date': '',
            'units': '',
            'code': ''
        }

        data = {
            Col.rel_humidity: deepcopy(simple_data),
            Col.precipitation: deepcopy(simple_data),
            Col.temperature: temperature_data,
            Col.wind_dir: deepcopy(simple_data),
            Col.wind_speed: deepcopy(simple_data),
            Col.irradiance: deepcopy(simple_data),
            Col.evapotranspiration: deepcopy(simple_data),
        }

        farmland_name = self.kwargs.get('name', None)
        farmland = Farmland.objects.get(code=farmland_name)

        now = datetime.utcnow()
        from_date = now - timedelta(hours=now.hour,
                                    minutes=now.minute,
                                    seconds=now.second,
                                    microseconds=now.microsecond)
        yesterday_from = from_date - timedelta(days=1)

        from_date = from_date.timestamp()
        to_date = now.timestamp()
        yesterday_from = yesterday_from.timestamp()
        yesterday_to = to_date

        weather_stations = Node.objects.filter(farmland=farmland,
                                               weather_station=True)

        temp_df = None
        irr_df = None

        for station in weather_stations:
            sensors = station.sensors.exclude(is_real=False)

            # Get today's data
            mongo_data = get_data_from_mongodb(
                station.code, int(from_date),
                int(to_date + farmland.frequency * 60))
            if len(mongo_data) > 0:
                data_df = get_sensors_data(farmland,
                                           sensors,
                                           mongo_data,
                                           serialize=False)

                data = self.get_data(data, data_df, sensors)

                if Col.temperature in data_df.columns:
                    temp_df = data_df[Col.temperature]
                if Col.irradiance in data_df.columns:
                    irr_df = data_df[Col.irradiance]

            # yesterday temperature
            if Col.temperature in [
                    sensor.sensor_type.sensor_type for sensor in sensors
            ]:
                temp_sensor = sensors.get(
                    sensor_type__sensor_type=Col.temperature)
                mongo_data = get_data_from_mongodb(station.code,
                                                   int(yesterday_from),
                                                   int(yesterday_to))
                if len(mongo_data) > 0:
                    data_df = get_sensors_data(farmland, [temp_sensor],
                                               mongo_data,
                                               serialize=False)
                    data[Col.temperature]['min'] = str(
                        data_df[Col.temperature].min())
                    data[Col.temperature]['max'] = str(
                        data_df[Col.temperature].max())

        # Evapotranspiration
        if isinstance(temp_df, pd.Series) and isinstance(irr_df, pd.Series):
            if not temp_df.empty and not irr_df.empty:
                et_df = pd.concat([temp_df, irr_df], axis=1, sort=False)
                data[Col.evapotranspiration]['units'] = 'mm'
                data[Col.evapotranspiration]['name'] = _('Evapotranspiration')
                data[Col.evapotranspiration]['code'] = Code.evapotranspiration
                data[Col.evapotranspiration][
                    'value'] = get_evapotranspiration_kpi(et_df)
                data[Col.evapotranspiration]['date'] = et_df.last_valid_index()

        return Response(data)

    def get_data(self, data, data_df, sensors):
        for column in data_df.columns:
            try:
                sensor = sensors.get(code=column)
                variable = sensor.sensor_type.sensor_type.replace('-', '_')

                if variable in data:
                    if sensor:
                        data[variable]['units'] = sensor.sensor_type.units
                        data[variable]['name'] = sensor.sensor_type.name
                        data[variable]['code'] = sensor.sensor_type.sensor_type

                    if variable == Col.precipitation:
                        # Precipitation values are cummulated, so we only have
                        # to take the last one
                        values = data_df[column][data_df[column] > 0]
                        if len(values) > 0:
                            data[variable]['value'] = values.iloc[-1]
                            data[variable]['date'] = values.index[-1]
                        else:
                            data[variable]['value'] = 0
                    else:
                        data[variable]['value'] = str(
                            data_df.loc[data_df.last_valid_index()][column])
                        data[variable]['date'] = data_df.last_valid_index()
            except Sensor.DoesNotExist:
                pass

        return data


def indicator_process(specific_date, specified_farmland_id=None):

    from_date_date = datetime.combine(specific_date, datetime.min.time()) - timedelta(seconds=1)
    to_date_date = datetime.combine(specific_date, datetime.max.time())
    from_date = from_date_date.timestamp()
    to_date = to_date_date.timestamp()


    if specified_farmland_id is not None:
        specified_farmland = Farmland.objects.filter(id=specified_farmland_id).first()
        places = [specified_farmland.place]
    else:
        specified_farmland = None
        places = Place.objects.all()


    for place in places:
        if place.atmosphere_source == 'JDA':
            farmlands = place.farmlands.all() if specified_farmland is None else [specified_farmland]
            api_data = get_data_from_junta_de_andalucia_robust(
                place.province, place.station,
                from_date_date)
            et0 = calculate_et0(place, api_data)
            irrigation_limit = get_irrigation_limit(place)
            for farmland in farmlands:
                zones = Zone.objects.filter(farmland=farmland)
                for zone in zones:
                    groups = Group.objects.filter(zone=zone)

                    error = 0
                    error_codes = ""
                    humidity10 = 0.0
                    humidity30 = 0.0
                    irrigation_volume_sensor = 0.0
                    irrigation_applied = 0.0
                    drainage_volume = 0.0
                    spraying_drainage = 0.0
                    volume_community = 0.0
                    spraying_community = 0.0
                    irrigation_time = 0.0
                    irrigation_conductivity = 0.0
                    humidity_node = None
                    irrigation_counter_node = None

                    for group in groups:
                        for node in group.nodes.all():
                            try:
                                mongo_data = get_data_from_mongodb(
                                    node.code, int(from_date), int(to_date))
                                if len(mongo_data) > 0:
                                    sensors = Sensor.objects.filter(node=node)

                                    for sensor in sensors:
                                        array = []
                                        array.append(sensor)
                                        data = get_sensors_data(farmland, array, mongo_data)

                                        if str(sensor.sensor_type.sensor_type
                                               ) == "irrigation":
                                            irrigation_counter_node = node
                                            if "Volumen_m3_I" in data:
                                                irrigation_volume_sensor = get_significant_value(
                                                    data, 'Volumen_m3_I')
                                                irrigation_applied = irrigation_volume_sensor / zone.effective_area_irrigation

                                        elif str(sensor.sensor_type.sensor_type
                                                 ) == "spraying-drainage":
                                            if "Vol_drenaje_SD" in data:
                                                spraying_drainage = get_significant_value(
                                                    data, 'Vol_drenaje_SD')
                                            loin_value = zone.lomo_length
                                            drainage_volume = round(
                                                (spraying_drainage *
                                                 loin_value) / 10, 2)

                                        elif str(sensor.sensor_type.sensor_type
                                                 ) == "irrigation-community":
                                            temp = get_significant_value(
                                                data, 'volumen')
                                            volume_community = volume_community + temp

                                        elif str(
                                                sensor.sensor_type.sensor_type
                                        ) == "spraying-irrigation-community":
                                            temp = get_significant_value(
                                                data, 'volumen_SI_PCR')
                                            spraying_community = spraying_community + temp

                                        elif str(sensor.sensor_type.sensor_type
                                                 ) == "irrigation-time":
                                            irrigation_time = get_significant_value(
                                                data, 'Tiempo_riego_min')

                                        elif str(sensor.sensor_type.sensor_type
                                                 ) == "conductivity_drainage" or str(sensor.sensor_type.sensor_type) == "conductivity":
                                            irrigation_conductivity = get_significant_value(data, 'ce_mV')

                                        elif str(sensor.sensor_type.sensor_type
                                                 ) == "humidity":
                                            if "humidity_0" in data:
                                                humidity_node = node
                                                end = 0
                                                index = 3
                                                while end == 0:
                                                    humidity10 = data[
                                                        'humidity_0'].tolist(
                                                        )[index]
                                                    index = index + 1
                                                    if (humidity10 > 0):
                                                        end = 1
                                            if "humidity" in data:
                                                humidity_node = node
                                                end = 0
                                                index = 3
                                                while end == 0:
                                                    humidity30 = data[
                                                        'humidity'].tolist(
                                                        )[index]
                                                    index = index + 1
                                                    if (humidity30 > 0):
                                                        end = 1

                            except Exception as e:
                                traceback.print_exc()
                                print(e)

                    # Calculo indicadores
                    last_indicator = Indicator.objects.filter(
                        zone=zone).order_by('-id')
                    if len(last_indicator) > 0:
                        last_indicator = last_indicator[0]
                    else:
                        last_indicator = None

                    irrigation_limit_total = 4100
                    irrigation_efficiency = 1.0
                    ETc_RIA_daily = 0.0
                    ETc_Lisimetro_daily = 0.0
                    ETc_AEMET_daily = 0.0
                    irrigation_applied_recommended_daily = 0.0
                    spraying_drainage_RIA_daily = 0.0
                    irrigation_efficiency_daily = 100.0
                    irrigation_efficiency_AEMET_daily = 0.0
                    lost_water_RIA_daily = 0.0
                    real_flow_daily = 0.0
                    supply_reliability_daily = 0.0
                    n_irrigation_daily = 0.0
                    n_lost_daily = 0.0
                    n_cultivation_daily = 0.0
                    n_efficiency_total = 0.0
                    k_irrigation_daily = 0.0
                    k_lost_daily = 0.0
                    k_cultivation_daily = 0.0
                    k_efficiency_total = 0.0
                    nap_10 = 1.0
                    nap_30 = 1.0
                    temperature = 1.0
                    coverage = 1.0
                    crop_coefficient = 1.0
                    coverage_max = 1.0
                    coverage_min = 1.0
                    coverage_average = 1.0
                    kc_real = 0.0
                    eto_AEMET = et0
                    nitrogen_irrigation = 1.0
                    nitrogen_drainage = 1.0
                    potassium_irrigation = 1.0
                    potassium_drainage = 1.0

                    if last_indicator is not None:
                        irrigation_limit_total = last_indicator.irrigation_limit_total
                        nap_10 = last_indicator.nap_10
                        nap_30 = last_indicator.nap_30
                        temperature = last_indicator.temperature
                        coverage_max = last_indicator.coverage_max
                        coverage_min = last_indicator.coverage_min
                        coverage_average = last_indicator.coverage_average
                        nitrogen_irrigation = last_indicator.nitrogen_irrigation
                        nitrogen_drainage = last_indicator.nitrogen_drainage
                        potassium_irrigation = last_indicator.potassium_irrigation
                        potassium_drainage = last_indicator.potassium_drainage

                    coverage = get_simulate_coverage(zone, to_date_date)
                    irrigation_efficiency = get_simulate_irrigation_efficiency(
                        zone, to_date_date)
                    ETc_Lisimetro_daily = irrigation_applied - spraying_drainage

                    if ((0.0111 * coverage) + 0.0402) < 0.15:
                        kc_real = 0.15
                    else:
                        kc_real = ((0.0111 * coverage) + 0.0402)

                    crop_coefficient = kc_real
                    ETc_AEMET_daily = eto_AEMET * crop_coefficient

                    ETc_RIA_daily = et0 * kc_real

                    if (irrigation_efficiency > 0):
                        irrigation_applied_recommended_daily = ETc_AEMET_daily / (
                            irrigation_efficiency / 100)

                    spraying_drainage_RIA_daily_value = irrigation_applied - ETc_RIA_daily
                    if (spraying_drainage_RIA_daily_value) < 0:
                        spraying_drainage_RIA_daily = 0
                    else:
                        spraying_drainage_RIA_daily = spraying_drainage_RIA_daily_value

                    if irrigation_applied > 0:
                        irrigation_efficiency_daily_value = (
                            100 * ETc_RIA_daily / irrigation_applied)
                        if (irrigation_efficiency_daily_value > 100):
                            irrigation_efficiency_daily = 100
                        else:
                            irrigation_efficiency_daily = irrigation_efficiency_daily_value

                    if irrigation_applied_recommended_daily > 0:
                        irrigation_efficiency_AEMET_daily_value = (
                            100 * ETc_AEMET_daily /
                            irrigation_applied_recommended_daily)
                        if (irrigation_efficiency_AEMET_daily_value > 100):
                            irrigation_efficiency_AEMET_daily = 100
                        else:
                            irrigation_efficiency_AEMET_daily = irrigation_efficiency_AEMET_daily_value

                    lost_water_RIA_daily = 100 - irrigation_efficiency_daily
                    if irrigation_time > 0:
                        real_flow_daily = 6 * irrigation_applied * zone.effective_width / irrigation_time

                    if real_flow_daily > 0:
                        if zone.flow_a > 0:
                            supply_reliability_daily = 100 * (
                                (real_flow_daily - zone.flow_a) / zone.flow_a)
                        else:
                            supply_reliability_daily = 0
                    else:
                        supply_reliability_daily = 0

                    n_irrigation_daily = nitrogen_irrigation * irrigation_applied
                    n_lost_daily = nitrogen_drainage * spraying_drainage_RIA_daily
                    n_cultivation_daily = n_irrigation_daily - n_lost_daily

                    if n_irrigation_daily > 0:
                        if n_lost_daily > n_irrigation_daily:
                            n_efficiency_total = 100
                        else:
                            n_efficiency_total = 100 * n_lost_daily / n_irrigation_daily
                    else:
                        n_efficiency_total = 0

                    k_irrigation_daily = potassium_irrigation * irrigation_applied
                    k_lost_daily = potassium_drainage * spraying_drainage_RIA_daily
                    k_cultivation_daily = k_irrigation_daily - k_lost_daily

                    if k_irrigation_daily > 0:
                        if k_lost_daily > k_irrigation_daily:
                            k_efficiency_total = 100
                        else:
                            k_efficiency_total = 100 * k_lost_daily / k_irrigation_daily
                    else:
                        k_efficiency_total = 0

                    has_errors, errors_list = validate_indicator_error(
                        et0, humidity10, humidity30, irrigation_volume_sensor,
                        irrigation_applied, drainage_volume, spraying_drainage,
                        irrigation_time, irrigation_conductivity,
                        last_indicator, humidity_node, irrigation_counter_node,
                        zone)

                    # Crear alertas específicas para cada error detectado
                    for error_info in errors_list:
                        create_alert(
                            is_error=1,
                            is_admin=True,
                            zone=zone,
                            error_code=error_info['code'],
                            description=error_info['description'],
                            priority=error_info['priority']
                        )
                        
                        # Log específico para cada error
                        print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] [WARNING] Zone {zone.name} - Error {error_info['code']}: {error_info['description'][:100]}...")

                    if farmland.premium is False:
                        coverage_average = 123456
                        nitrogen_irrigation = 123456
                        nap_30 = 123456

                    # Guardo cambios indicadores
                    aux = Indicator(
                        zone=zone,
                        irrigation_limit_total=irrigation_limit_total,
                        irrigation_limit=irrigation_limit,
                        irrigation_time=irrigation_time,
                        irrigation_conductivity=irrigation_conductivity,
                        irrigation_volume_sensor=irrigation_volume_sensor,
                        irrigation_applied=irrigation_applied,
                        irrigation_volume_time=0.0,
                        irrigation_teorical=0.0,
                        drainage_volume=drainage_volume,
                        spraying_drainage=spraying_drainage,
                        volume_community=volume_community,
                        spraying_community=spraying_community,
                        irrigation_efficiency=irrigation_efficiency,
                        humidity_10=humidity10,
                        humidity_30=humidity30,
                        nap_10=nap_10,
                        nap_30=nap_30,
                        humidity_average=0.0,
                        temperature=temperature,
                        coverage=coverage,
                        crop_coefficient=crop_coefficient,
                        coverage_max=coverage_max,
                        coverage_min=coverage_min,
                        coverage_average=coverage_average,
                        kc_real=kc_real,
                        eto=et0,
                        eto_AEMET=eto_AEMET,
                        nitrogen_irrigation=nitrogen_irrigation,
                        nitrogen_drainage=nitrogen_drainage,
                        potassium_irrigation=potassium_irrigation,
                        potassium_drainage=potassium_drainage,
                        ETc_RIA_daily=ETc_RIA_daily,
                        ETc_Lisimetro_daily=ETc_Lisimetro_daily,
                        ETc_AEMET_daily=ETc_AEMET_daily,
                        irrigation_applied_recommended_daily=
                        irrigation_applied_recommended_daily,
                        spraying_drainage_RIA_daily=spraying_drainage_RIA_daily,
                        irrigation_efficiency_daily=irrigation_efficiency_daily,
                        irrigation_efficiency_AEMET_daily=
                        irrigation_efficiency_AEMET_daily,
                        lost_water_RIA_daily=lost_water_RIA_daily,
                        real_flow_daily=real_flow_daily,
                        supply_reliability_daily=supply_reliability_daily,
                        n_irrigation_daily=n_irrigation_daily,
                        n_lost_daily=n_lost_daily,
                        n_cultivation_daily=n_cultivation_daily,
                        n_efficiency_total=n_efficiency_total,
                        k_irrigation_daily=k_irrigation_daily,
                        k_lost_daily=k_lost_daily,
                        k_cultivation_daily=k_cultivation_daily,
                        k_efficiency_total=k_efficiency_total,
                        created_on=to_date_date,
                        error=1 if has_errors else 0,
                        error_codes=",".join([str(error_info['code']) for error_info in errors_list]) if has_errors else "",
                    )
                    aux.save()

class background(APIView):

    def get(self, request, *args, **kwargs):
        start_date_param = request.query_params.get('start_date', None)
        end_date_param = request.query_params.get('end_date', None)
        farmland_id_param = request.query_params.get('farmland_id', None)

        try:
            start_date = parser.isoparse(start_date_param) if start_date_param else (datetime.now() - timedelta(days=1))
        except ValueError:
            return Response(status=status.HTTP_400_BAD_REQUEST, data={'error': f"Invalid start_date format. Use YYYY-MM-DD."})
        try:
            end_date = parser.isoparse(end_date_param) if end_date_param else (datetime.now())
        except ValueError:
            return Response(status=status.HTTP_400_BAD_REQUEST, data={'error': f"Invalid end_date format. Use YYYY-MM-DD."})

        if end_date.date() > datetime.now().date():
            return Response(status=status.HTTP_400_BAD_REQUEST, data={'error': 'end_date cannot be in the future.'})

        if start_date.date() >= end_date.date():
            return Response(status=status.HTTP_400_BAD_REQUEST, data={'error': 'start_date must be greater than '
                                                                               'end_date.'})
        for day in (start_date + timedelta(days=i) for i in range((end_date - start_date).days)):
            indicator_process(day, farmland_id_param)

        return Response(status=status.HTTP_200_OK, data={'message': 'Process executed for date range.'})


class background_campaign(APIView):

    def get(self, request, *args, **kwargs):
        campaign = Campaign.objects.filter().order_by('-id')[0]
        from_date = campaign.start
        end_date = datetime.now()
        while from_date < end_date:
            indicator_process(from_date)
            from_date += timedelta(days=1)

        return Response(status=status.HTTP_200_OK,
                        data={'operations': _('done')})


class irrigation_background(APIView):

    def get(self, request, *args, **kwargs):
        places = Place.objects.all()
        for place in places:
            data_array = get_data_from_aemet(place)
            for farmland in place.farmlands.all():
                zones = Zone.objects.filter(farmland=farmland)
                for zone in zones:
                    yesterday = data_array[0]['Fecha'] - timedelta(days=2)
                    #print(yesterday)
                    indicators = Indicator.objects.filter(
                        zone=zone, created_on__gte=yesterday)
                    last_forecast_dic = data_array[0]
                    last_forecast_dic['Error'] = 0
                    for forecast_dic in data_array:
                        transformation_aemet(zone, forecast_dic)
                        interior_variables_aemet(zone, forecast_dic)
                        exterior_interior_et0_aemet(zone, forecast_dic)
                        irrigation_aemet(zone, indicators, forecast_dic,
                                         last_forecast_dic)
                        irrigations = Irrigation.objects.filter(
                            zone=zone, Fecha=forecast_dic['Fecha'])
                        last_forecast_dic = forecast_dic
                        #create_alert(forecast_dic['Error'], True, zone, 1, forecast_dic['error_codes'])
                        print("irrigation", zone, forecast_dic['Fecha'], irrigations)
                        if len(irrigations) > 0:
                            irrigations[0].zone = zone
                            irrigations[0].Fecha = forecast_dic['Fecha']
                            irrigations[0].Juliano = forecast_dic['Juliano']
                            irrigations[0].Tmax_ext = forecast_dic['Tmax_ext']
                            irrigations[0].Tmin_ext = forecast_dic['Tmin_ext']
                            irrigations[0].HRmax_ext = forecast_dic[
                                'HRmax_ext']
                            irrigations[0].HRmin_ext = forecast_dic[
                                'HRmin_ext']
                            irrigations[0].Ecielo = forecast_dic['Ecielo']
                            irrigations[0].Rso = forecast_dic['Rso']
                            irrigations[0].Nubosidad = forecast_dic[
                                'Nubosidad']
                            irrigations[0].Tmed_ext = forecast_dic['Tmed_ext']
                            irrigations[0].HRmed_ext = forecast_dic[
                                'HRmed_ext']
                            irrigations[0].Ra = forecast_dic['Ra']
                            irrigations[0].Rs_ext = forecast_dic['Rs_ext']
                            irrigations[0].Tmax_int = forecast_dic['Tmax_int']
                            irrigations[0].Tmin_int = forecast_dic['Tmin_int']
                            irrigations[0].HRmax_int = forecast_dic[
                                'HRmax_int']
                            irrigations[0].HRmin_int = forecast_dic[
                                'HRmin_int']
                            irrigations[0].Tmed_int = forecast_dic['Tmed_int']
                            irrigations[0].HRmed_int = forecast_dic[
                                'HRmed_int']
                            irrigations[0].Rso_int_Despejado = forecast_dic[
                                'Rso_int_Despejado']
                            irrigations[0].Rs_int_AEMET = forecast_dic[
                                'Rs_int_AEMET']
                            irrigations[0].ETo_Ext_AEMET = forecast_dic[
                                'ETo_Ext_AEMET']
                            irrigations[0].ETo_Ext_Despejado = forecast_dic[
                                'ETo_Ext_Despejado']
                            irrigations[0].Delta = forecast_dic['Delta']
                            irrigations[0].W = forecast_dic['W']
                            irrigations[0].c = forecast_dic['c']
                            irrigations[0].c_W_Rs_int = forecast_dic[
                                'c_W_Rs_int']
                            irrigations[0].c_W_Rso_int = forecast_dic[
                                'c_W_Rso_int']
                            irrigations[0].ETo_inv1_AEMET = forecast_dic[
                                'ETo_inv1_AEMET']
                            irrigations[0].ETo_inv1_Despejado = forecast_dic[
                                'ETo_inv1_Despejado']
                            irrigations[0].ETo_inv2_AEMET = forecast_dic[
                                'ETo_inv2_AEMET']
                            irrigations[0].ETo_inv2_Despejado = forecast_dic[
                                'ETo_inv2_Despejado']
                            irrigations[0].ETo_Int_AEMET = forecast_dic[
                                'ETo_Int_AEMET']
                            irrigations[0].ETo_Int_Despejado = forecast_dic[
                                'ETo_Int_Despejado']
                            irrigations[0].crop_coefficient = forecast_dic[
                                'crop_coefficient']
                            irrigations[
                                0].irrigation_efficiency = forecast_dic[
                                    'irrigation_efficiency']
                            irrigations[0].ETc_Ext_AEMET = forecast_dic[
                                'ETc_Ext_AEMET']
                            irrigations[0].ETc_Ext_Despejado = forecast_dic[
                                'ETc_Ext_Despejado']
                            irrigations[0].ETc_Int_AEMET = forecast_dic[
                                'ETc_Int_AEMET']
                            irrigations[0].ETc_Int_Despejado = forecast_dic[
                                'ETc_Int_Despejado']
                            irrigations[0].Riego_Ext_AEMET = forecast_dic[
                                'Riego_Ext_AEMET']
                            irrigations[0].Riego_Ext_Despejado = forecast_dic[
                                'Riego_Ext_Despejado']
                            irrigations[0].Riego_Int_AEMET = forecast_dic[
                                'Riego_Int_AEMET']
                            irrigations[0].Riego_Int_Despejado = forecast_dic[
                                'Riego_Int_Despejado']
                            irrigations[0].Qcinta_teorico = forecast_dic[
                                'Qcinta_teorico']
                            irrigations[0].Qcinta_real = forecast_dic[
                                'Qcinta_real']
                            irrigations[0].QTotal_cinta_teorico = forecast_dic[
                                'QTotal_cinta_teorico']
                            irrigations[0].QTotal_cinta_real = forecast_dic[
                                'QTotal_cinta_real']
                            irrigations[
                                0].Effective_area_Irrigation = forecast_dic[
                                    'Effective_area_Irrigation']
                            irrigations[0].Vol_Ext_AEMET = forecast_dic[
                                'Vol_Ext_AEMET']
                            irrigations[0].Vol_Ext_Despejado = forecast_dic[
                                'Vol_Ext_Despejado']
                            irrigations[0].Vol_Int_AEMET = forecast_dic[
                                'Vol_Int_AEMET']
                            irrigations[0].Vol_Int_Despejado = forecast_dic[
                                'Vol_Int_Despejado']
                            irrigations[0].Tiempo_Ext_AEMET = forecast_dic[
                                'Tiempo_Ext_AEMET']
                            irrigations[0].Tiempo_Ext_Despejado = forecast_dic[
                                'Tiempo_Ext_Despejado']
                            irrigations[0].Tiempo_Int_AEMET = forecast_dic[
                                'Tiempo_Int_AEMET']
                            irrigations[0].Tiempo_Int_Despejado = forecast_dic[
                                'Tiempo_Int_Despejado']
                            irrigations[
                                0].Tiempo_Int_AEMET_Matrix = forecast_dic[
                                    'Tiempo_Int_AEMET_Matrix']
                            irrigations[
                                0].Tiempo_Int_Despejado_Matrix = forecast_dic[
                                    'Tiempo_Int_Despejado_Matrix']
                            irrigations[
                                0].Tiempo_Ext_AEMET_Final = forecast_dic[
                                    'Tiempo_Ext_AEMET_Final']
                            irrigations[
                                0].Tiempo_Ext_Despejado_Final = forecast_dic[
                                    'Tiempo_Ext_Despejado_Final']
                            irrigations[
                                0].Tiempo_Int_AEMET_Final = forecast_dic[
                                    'Tiempo_Int_AEMET_Final']
                            irrigations[
                                0].Tiempo_Int_Despejado_Final = forecast_dic[
                                    'Tiempo_Int_Despejado_Final']
                            irrigations[0].Error = forecast_dic['Error']
                            irrigations[0].error_codes = forecast_dic[
                                'error_codes']
                            irrigations[0].save()

                        else:
                            aux = Irrigation(
                                zone=zone,
                                Fecha=forecast_dic['Fecha'],
                                Juliano=forecast_dic['Juliano'],
                                Tmax_ext=forecast_dic['Tmax_ext'],
                                Tmin_ext=forecast_dic['Tmin_ext'],
                                HRmax_ext=forecast_dic['HRmax_ext'],
                                HRmin_ext=forecast_dic['HRmin_ext'],
                                Ecielo=forecast_dic['Ecielo'],
                                Rso=forecast_dic['Rso'],
                                Nubosidad=forecast_dic['Nubosidad'],
                                Tmed_ext=forecast_dic['Tmed_ext'],
                                HRmed_ext=forecast_dic['HRmed_ext'],
                                Ra=forecast_dic['Ra'],
                                Rs_ext=forecast_dic['Rs_ext'],
                                Tmax_int=forecast_dic['Tmax_int'],
                                Tmin_int=forecast_dic['Tmin_int'],
                                HRmax_int=forecast_dic['HRmax_int'],
                                HRmin_int=forecast_dic['HRmin_int'],
                                Tmed_int=forecast_dic['Tmed_int'],
                                HRmed_int=forecast_dic['HRmed_int'],
                                Rso_int_Despejado=forecast_dic[
                                    'Rso_int_Despejado'],
                                Rs_int_AEMET=forecast_dic['Rs_int_AEMET'],
                                ETo_Ext_AEMET=forecast_dic['ETo_Ext_AEMET'],
                                ETo_Ext_Despejado=forecast_dic[
                                    'ETo_Ext_Despejado'],
                                Delta=forecast_dic['Delta'],
                                W=forecast_dic['W'],
                                c=forecast_dic['c'],
                                c_W_Rs_int=forecast_dic['c_W_Rs_int'],
                                c_W_Rso_int=forecast_dic['c_W_Rso_int'],
                                ETo_inv1_AEMET=forecast_dic['ETo_inv1_AEMET'],
                                ETo_inv1_Despejado=forecast_dic[
                                    'ETo_inv1_Despejado'],
                                ETo_inv2_AEMET=forecast_dic['ETo_inv2_AEMET'],
                                ETo_inv2_Despejado=forecast_dic[
                                    'ETo_inv2_Despejado'],
                                ETo_Int_AEMET=forecast_dic['ETo_Int_AEMET'],
                                ETo_Int_Despejado=forecast_dic[
                                    'ETo_Int_Despejado'],
                                crop_coefficient=forecast_dic[
                                    'crop_coefficient'],
                                irrigation_efficiency=forecast_dic[
                                    'irrigation_efficiency'],
                                ETc_Ext_AEMET=forecast_dic['ETc_Ext_AEMET'],
                                ETc_Ext_Despejado=forecast_dic[
                                    'ETc_Ext_Despejado'],
                                ETc_Int_AEMET=forecast_dic['ETc_Int_AEMET'],
                                ETc_Int_Despejado=forecast_dic[
                                    'ETc_Int_Despejado'],
                                Riego_Ext_AEMET=forecast_dic[
                                    'Riego_Ext_AEMET'],
                                Riego_Ext_Despejado=forecast_dic[
                                    'Riego_Ext_Despejado'],
                                Riego_Int_AEMET=forecast_dic[
                                    'Riego_Int_AEMET'],
                                Riego_Int_Despejado=forecast_dic[
                                    'Riego_Int_Despejado'],
                                Qcinta_teorico=forecast_dic['Qcinta_teorico'],
                                Qcinta_real=forecast_dic['Qcinta_real'],
                                QTotal_cinta_teorico=forecast_dic[
                                    'QTotal_cinta_teorico'],
                                QTotal_cinta_real=forecast_dic[
                                    'QTotal_cinta_real'],
                                Effective_area_Irrigation=forecast_dic[
                                    'Effective_area_Irrigation'],
                                Vol_Ext_AEMET=forecast_dic['Vol_Ext_AEMET'],
                                Vol_Ext_Despejado=forecast_dic[
                                    'Vol_Ext_Despejado'],
                                Vol_Int_AEMET=forecast_dic['Vol_Int_AEMET'],
                                Vol_Int_Despejado=forecast_dic[
                                    'Vol_Int_Despejado'],
                                Tiempo_Ext_AEMET=forecast_dic[
                                    'Tiempo_Ext_AEMET'],
                                Tiempo_Ext_Despejado=forecast_dic[
                                    'Tiempo_Ext_Despejado'],
                                Tiempo_Int_AEMET_Matrix=forecast_dic[
                                    'Tiempo_Int_AEMET_Matrix'],
                                Tiempo_Int_Despejado_Matrix=forecast_dic[
                                    'Tiempo_Int_Despejado_Matrix'],
                                Tiempo_Int_AEMET=forecast_dic[
                                    'Tiempo_Int_AEMET'],
                                Tiempo_Int_Despejado=forecast_dic[
                                    'Tiempo_Int_Despejado'],
                                Tiempo_Ext_AEMET_Final=forecast_dic[
                                    'Tiempo_Ext_AEMET_Final'],
                                Tiempo_Ext_Despejado_Final=forecast_dic[
                                    'Tiempo_Ext_Despejado_Final'],
                                Tiempo_Int_AEMET_Final=forecast_dic[
                                    'Tiempo_Int_AEMET_Final'],
                                Tiempo_Int_Despejado_Final=forecast_dic[
                                    'Tiempo_Int_Despejado_Final'],
                                Error=forecast_dic['Error'],
                                error_codes=forecast_dic['error_codes'])
                            aux.save()

        return Response(status=status.HTTP_200_OK,
                        data={'operations': _('done')})


class irradiance_background(APIView):

    def get(self, request, *args, **kwargs):
        places = Place.objects.all()
        for place in places:
            date = datetime.now()
            for i in range(7):
                data = get_data_from_openweather(place.lat, place.lon, date)
                print(date)
                print(data)
                aux = Irradiance(place=place,
                                 Fecha=date,
                                 despejado_hora_0=data["irradiance"]["hourly"]
                                 [0]["clear_sky"]["ghi"],
                                 nublado_hora_0=data["irradiance"]["hourly"][0]
                                 ["cloudy_sky"]["ghi"],
                                 despejado_hora_1=data["irradiance"]["hourly"]
                                 [1]["clear_sky"]["ghi"],
                                 nublado_hora_1=data["irradiance"]["hourly"][1]
                                 ["cloudy_sky"]["ghi"],
                                 despejado_hora_2=data["irradiance"]["hourly"]
                                 [2]["clear_sky"]["ghi"],
                                 nublado_hora_2=data["irradiance"]["hourly"][2]
                                 ["cloudy_sky"]["ghi"],
                                 despejado_hora_3=data["irradiance"]["hourly"]
                                 [3]["clear_sky"]["ghi"],
                                 nublado_hora_3=data["irradiance"]["hourly"][3]
                                 ["cloudy_sky"]["ghi"],
                                 despejado_hora_4=data["irradiance"]["hourly"]
                                 [4]["clear_sky"]["ghi"],
                                 nublado_hora_4=data["irradiance"]["hourly"][4]
                                 ["cloudy_sky"]["ghi"],
                                 despejado_hora_5=data["irradiance"]["hourly"]
                                 [5]["clear_sky"]["ghi"],
                                 nublado_hora_5=data["irradiance"]["hourly"][5]
                                 ["cloudy_sky"]["ghi"],
                                 despejado_hora_6=data["irradiance"]["hourly"]
                                 [6]["clear_sky"]["ghi"],
                                 nublado_hora_6=data["irradiance"]["hourly"][6]
                                 ["cloudy_sky"]["ghi"],
                                 despejado_hora_7=data["irradiance"]["hourly"]
                                 [7]["clear_sky"]["ghi"],
                                 nublado_hora_7=data["irradiance"]["hourly"][7]
                                 ["cloudy_sky"]["ghi"],
                                 despejado_hora_8=data["irradiance"]["hourly"]
                                 [8]["clear_sky"]["ghi"],
                                 nublado_hora_8=data["irradiance"]["hourly"][8]
                                 ["cloudy_sky"]["ghi"],
                                 despejado_hora_9=data["irradiance"]["hourly"]
                                 [9]["clear_sky"]["ghi"],
                                 nublado_hora_9=data["irradiance"]["hourly"][9]
                                 ["cloudy_sky"]["ghi"],
                                 despejado_hora_10=data["irradiance"]["hourly"]
                                 [10]["clear_sky"]["ghi"],
                                 nublado_hora_10=data["irradiance"]["hourly"]
                                 [10]["cloudy_sky"]["ghi"],
                                 despejado_hora_11=data["irradiance"]["hourly"]
                                 [11]["clear_sky"]["ghi"],
                                 nublado_hora_11=data["irradiance"]["hourly"]
                                 [11]["cloudy_sky"]["ghi"],
                                 despejado_hora_12=data["irradiance"]["hourly"]
                                 [12]["clear_sky"]["ghi"],
                                 nublado_hora_12=data["irradiance"]["hourly"]
                                 [12]["cloudy_sky"]["ghi"],
                                 despejado_hora_13=data["irradiance"]["hourly"]
                                 [13]["clear_sky"]["ghi"],
                                 nublado_hora_13=data["irradiance"]["hourly"]
                                 [13]["cloudy_sky"]["ghi"],
                                 despejado_hora_14=data["irradiance"]["hourly"]
                                 [14]["clear_sky"]["ghi"],
                                 nublado_hora_14=data["irradiance"]["hourly"]
                                 [14]["cloudy_sky"]["ghi"],
                                 despejado_hora_15=data["irradiance"]["hourly"]
                                 [15]["clear_sky"]["ghi"],
                                 nublado_hora_15=data["irradiance"]["hourly"]
                                 [15]["cloudy_sky"]["ghi"],
                                 despejado_hora_16=data["irradiance"]["hourly"]
                                 [16]["clear_sky"]["ghi"],
                                 nublado_hora_16=data["irradiance"]["hourly"]
                                 [16]["cloudy_sky"]["ghi"],
                                 despejado_hora_17=data["irradiance"]["hourly"]
                                 [17]["clear_sky"]["ghi"],
                                 nublado_hora_17=data["irradiance"]["hourly"]
                                 [17]["cloudy_sky"]["ghi"],
                                 despejado_hora_18=data["irradiance"]["hourly"]
                                 [18]["clear_sky"]["ghi"],
                                 nublado_hora_18=data["irradiance"]["hourly"]
                                 [18]["cloudy_sky"]["ghi"],
                                 despejado_hora_19=data["irradiance"]["hourly"]
                                 [19]["clear_sky"]["ghi"],
                                 nublado_hora_19=data["irradiance"]["hourly"]
                                 [19]["cloudy_sky"]["ghi"],
                                 despejado_hora_20=data["irradiance"]["hourly"]
                                 [20]["clear_sky"]["ghi"],
                                 nublado_hora_20=data["irradiance"]["hourly"]
                                 [20]["cloudy_sky"]["ghi"],
                                 despejado_hora_21=data["irradiance"]["hourly"]
                                 [21]["clear_sky"]["ghi"],
                                 nublado_hora_21=data["irradiance"]["hourly"]
                                 [21]["cloudy_sky"]["ghi"],
                                 despejado_hora_22=data["irradiance"]["hourly"]
                                 [22]["clear_sky"]["ghi"],
                                 nublado_hora_22=data["irradiance"]["hourly"]
                                 [22]["cloudy_sky"]["ghi"],
                                 despejado_hora_23=data["irradiance"]["hourly"]
                                 [23]["clear_sky"]["ghi"],
                                 nublado_hora_23=data["irradiance"]["hourly"]
                                 [23]["cloudy_sky"]["ghi"])
                print(aux)
                aux.save()
                date = date + timedelta(days=1)

        return Response(status=status.HTTP_200_OK,
                        data={'operations': _('done')})


class IndicatorZoneDate(generics.ListAPIView):
    """
    List all indicator of a Zone daily
    """
    serializer_class = IndicatorLocalSerializer

    def get_queryset(self):
        zone_id = self.kwargs.get('zone_id', None)
        date = datetime.fromtimestamp(int(self.kwargs.get('date', None)))
        date_base = datetime(date.year, date.month, date.day, 0, 0)
        indicator = Indicator.objects.filter(zone=zone_id,
                                             created_on__gte=date_base,
                                             created_on__lt=date_base +
                                             timedelta(days=1))
        return indicator


class SatelliteZonesList(generics.ListAPIView):
    """
    List all Zones with satellite function
    """
    serializer_class = ZoneSerializer

    def get_queryset(self):
        zones = Zone.objects.filter(farmland__satellite=True)
        return zones

class HydroponicEfficiencyView(APIView):
    """
    Get hydroponic efficiency for today, yesterday, and last 7 days.
    """
    permission_classes = [UserFarmlandPermission]

    def get(self, request, *args, **kwargs):
        farmland_name = self.kwargs.get('name', None)
        farmland = get_object_or_404(Farmland, code=farmland_name)
        
        # Find sensors for hydroponic efficiency (irrigation and drainage)
        hydroponic_sensor = Sensor.objects.filter(
            node__farmland=farmland,
            sensor_type__sensor_type='volumen_hydroponic'
        ).first()
        
        if not hydroponic_sensor:
            return Response({'error': 'No hydroponic sensor found'}, status=404)
        
        # Calculate efficiency for different periods
        efficiency_today = self.calculate_efficiency_for_period(farmland, hydroponic_sensor, 'today')
        efficiency_yesterday = self.calculate_efficiency_for_period(farmland, hydroponic_sensor, 'yesterday')
        efficiency_last_7_days = self.calculate_efficiency_for_period(farmland, hydroponic_sensor, 'last_7_days')
        
        now = datetime.utcnow()
        yesterday = now - timedelta(days=1)
        last_7_days_start = now - timedelta(days=7)
        
        return Response({
            'efficiency_today': {
                'value': efficiency_today,
                'date': now.strftime('%Y-%m-%d'),
                'unit': '%'
            },
            'efficiency_yesterday': {
                'value': efficiency_yesterday,
                'date': yesterday.strftime('%Y-%m-%d'),
                'unit': '%'
            },
            'efficiency_last_7_days': {
                'value': efficiency_last_7_days,
                'date_range': {
                    'from': last_7_days_start.strftime('%Y-%m-%d'),
                    'to': now.strftime('%Y-%m-%d')
                },
                'unit': '%'
            }
        })

    def calculate_efficiency_for_period(self, farmland, hydroponic_sensor, period):
        """
        Calculate hydroponic efficiency for a specific period using the EXACT same logic as SensorDataView.get_data()
        """
        import pandas as pd
        from multiprocessing import Process, Manager
        import traceback
        
        now = datetime.utcnow()
        
        if period == 'today':
            start_date = datetime(now.year, now.month, now.day, 0, 0, 0)
            end_date = now
        elif period == 'yesterday':
            yesterday = now - timedelta(days=1)
            start_date = datetime(yesterday.year, yesterday.month, yesterday.day, 0, 0, 0)
            end_date = datetime(yesterday.year, yesterday.month, yesterday.day, 23, 59, 59)
        elif period == 'last_7_days':
            start_date = now - timedelta(days=7)
            end_date = now
        else:
            return None
        
        from_date = int(start_date.timestamp())
        to_date = int(end_date.timestamp())
        from_date_real_date = start_date
        
        # Create nodes structure exactly like SensorDataView expects
        # Get dependent sensors (irrigation and drainage) - INCLUDE all sensors, not skip irrigation
        dep_sensors = list(get_dependant_sensors(farmland, hydroponic_sensor))
        dep_sensors.append(hydroponic_sensor)
        
        # Create nodes structure for calculate_node_sensors
        nodes_data = []
        for sensor in dep_sensors:
            # Check if we already have a node entry for this sensor's node
            existing_node = next((n for n in nodes_data if n['id'] == sensor.node.code), None)
            if existing_node:
                existing_node['sensors'].append(sensor.id)
            else:
                nodes_data.append({
                    'id': sensor.node.code,
                    'sensors': [sensor.id]
                })
        
        print(f"Period {period}: Created nodes_data structure: {nodes_data}")
        
        # Use calculate_node_sensors exactly like SensorDataView
        final_nodes, real_sensors, calc_sensors, remove_sensors = calculate_node_sensors(
            farmland, nodes_data)
        
        print(f"Period {period}: After calculate_node_sensors - {len(real_sensors)} real sensors, {len(calc_sensors)} calculated sensors, {len(remove_sensors)} sensors to remove")
        
        # Use the EXACT same get_data logic as SensorDataView
        final_df, final_sensors = self.get_data_like_sensor_view(
            farmland, real_sensors, calc_sensors, remove_sensors,
            final_nodes, from_date, to_date, from_date_real_date)
        
        if final_df is None:
            print(f"Final DataFrame is empty for period {period}")
            return 0.0
        
        print(f"Final DataFrame for {period}: shape {final_df.shape}, columns {final_df.columns.tolist()}")
        
        # Look for efficiency columns that should have been calculated
        efficiency_cols = [col for col in final_df.columns if 'volumen_hydroponic' in col]
        print(f"Efficiency columns found: {efficiency_cols}")
        
        # If no efficiency columns found, check if we have the basic data columns
        if not efficiency_cols:
            irrigation_cols = [col for col in final_df.columns if 'Volumen_m3_I' in col]
            drainage_cols = [col for col in final_df.columns if 'Vol_drenaje' in col]
            print(f"Available irrigation columns: {irrigation_cols}")
            print(f"Available drainage columns: {drainage_cols}")
            
            if not irrigation_cols:
                print(f"No irrigation data found for period {period}")
                return 0.0  # Return 0% efficiency if no irrigation data
            
            if not drainage_cols:
                print(f"No drainage data found for period {period}, assuming 100% efficiency")
                return 100.0  # Return 100% efficiency if no drainage (all water used efficiently)
            
            print(f"Data available but efficiency calculation failed for period {period}")
            return None
        
        if efficiency_cols:
            efficiency_df = final_df[efficiency_cols]
            
            # Process the result based on the period
            if period == 'last_7_days':
                # Calculate average efficiency for last 7 days
                valid_values = efficiency_df.dropna().values.flatten()
                if len(valid_values) > 0:
                    result = float(valid_values.mean())
                    print(f"Average efficiency for last 7 days: {result}%")
                    return result
                else:
                    print(f"No valid efficiency values found for last 7 days")
                    return 0.0
            else:
                # Get the latest efficiency value for today/yesterday
                valid_values = efficiency_df.dropna().values.flatten()
                if len(valid_values) > 0:
                    result = float(valid_values[-1])  # Last valid value
                    print(f"Latest efficiency for {period}: {result}%")
                    return result
                else:
                    print(f"No valid efficiency values found for {period}")
                    return 0.0
        
        print(f"No valid efficiency data found for period {period}")
        return 0.0

    def get_data_like_sensor_view(self, farmland, real_sensors, calc_sensors, remove_sensors,
                                 final_nodes, from_date, to_date, from_date_real_date):
        """
        Use the EXACT same logic as SensorDataView.get_data()
        """
        import pandas as pd
        from multiprocessing import Process, Manager
        import traceback
        
        appended_dfs = []
        mongo_data_array = []

        #getting node_codes (exactly like SensorDataView)
        for sensor in real_sensors:
            if sensor.sensor_type.chart is True:
                if len(mongo_data_array) == 0:
                    dic = {}
                    dic['node_code'] = sensor.node.code
                    mongo_data_array.append(dic)

                else:
                    consult_array = [
                        element for element in mongo_data_array
                        if element['node_code'] == sensor.node.code
                    ]
                    if len(consult_array) == 0:
                        dic = {}
                        dic['node_code'] = sensor.node.code
                        mongo_data_array.append(dic)

        #getting multiprocess mongo_data (exactly like SensorDataView)
        procs = []
        manager = Manager()
        return_dict = manager.dict()
        # instantiating process with arguments
        for mongo_data_array_i in mongo_data_array:
            proc = Process(target=get_data_from_mongodb,
                           args=(mongo_data_array_i['node_code'],
                                 int(from_date), int(to_date), return_dict))
            procs.append(proc)
            proc.start()

        # complete the processes (exactly like SensorDataView)
        for proc in procs:
            proc.join()

        for sensor in real_sensors:
            if sensor.sensor_type.chart is True:
                try:
                    mongo_data = []
                    consult_array = [
                        element for element in mongo_data_array
                        if element['node_code'] == sensor.node.code
                    ]
                    if len(consult_array) == 1:
                        print("\n\n\n***********************************")
                        print(mongo_data_array)
                        print(consult_array[0]['node_code'])
                        print("***********************************")
                        mongo_data = return_dict[consult_array[0]['node_code']]

                    if len(mongo_data) > 0:
                        sensors = []
                        sensors.append(sensor)
                        sensors_data_df = get_sensors_data(farmland,
                                                            sensors,
                                                            mongo_data,
                                                            serialize=True)
                        # Replace column names to 'sensor_column_name' (exactly like SensorDataView)
                        for column in sensors_data_df.columns:
                            sensors_data_df = sensors_data_df.rename(
                                columns={
                                    column:
                                    '{}_{}'.format(sensor.node.code,
                                                    column)
                                })

                        sensors_data_df = sensors_data_df[
                            ~sensors_data_df.index.duplicated(
                                keep='first')]
                        appended_dfs.append(sensors_data_df)

                except Exception as e:
                    traceback.print_exc()
                    print(e)

        if len(appended_dfs) > 0:
            try:
                final_df = pd.concat(appended_dfs,
                                     axis=1,
                                     verify_integrity=True)
            except Exception as e:
                traceback.print_exc()
                print(e)
                final_df = appended_dfs[0]
        else:
            return None, None

        final_df.index = pd.to_datetime(final_df.index)
        final_df = final_df.sort_index()
        final_df = final_df.truncate(before=from_date_real_date)
        final_df = final_df.where((pd.notnull(final_df)), None)
        
        # Apply calculate_sensors for calculated sensors (exactly like SensorDataView)
        if len(calc_sensors) > 0:
            final_df = calculate_sensors(farmland, final_df, calc_sensors)
        final_sensors = list(
            set(calc_sensors + real_sensors) - set(remove_sensors))

        return final_df, final_sensors
        
class mongo_background(APIView):

    def get(self, request, *args, **kwargs):
        nodes = Node.objects.all()
        from_date = (datetime.now() - timedelta(days=1)).timestamp()
        to_date = datetime.now().timestamp()
        for node in nodes:
            data = get_data_from_mongodb(node.code, from_date, to_date)
            data_last_index = len(data) - 1
            #print(data)
            if len(data) > 0:
                if 'conectivity' in data[data_last_index].keys():
                    rssi = data[data_last_index]['conectivity']['rssi']
                    gateway_eui = data[data_last_index]['conectivity']['gateway_ids']['eui']
                    if rssi < -105:
                        description = f"Calidad de señal IoT degradada en nodo {node.code} - RSSI: {rssi} dBm (umbral: -105 dBm) - Gateway: {gateway_eui}"
                        create_alert(1, True, None, 201, description, 2)  # WARNING priority
            else:
                data = get_last_data_from_mongodb(node.code)
                #print(data)
                if len(data) > 0:
                    if 'conectivity' in data[0].keys():
                        gateway_eui = data[0]['conectivity']['gateway_ids']['eui']
                        description = f"Nodo IoT {node.code} sin datos en las últimas 24 horas - Verificar estado del dispositivo - Gateway: {gateway_eui}"
                        create_alert(1, True, None, 301, description, 2)  # WARNING priority

        return Response(status=status.HTTP_200_OK,
                        data={'operations': _('done')})


class background_remove(APIView):

    def get(self, request, *args, **kwargs):
        #farmlands = Farmland.objects.filter(premium=False)
        farmlands = Farmland.objects.filter()
        for farmland in farmlands:
            date = datetime(2024, 6, 2, 0, 0)
            zones = Zone.objects.filter(farmland=farmland)
            for zone in zones:
                indicators = Indicator.objects.filter(zone=zone).filter(
                    Q(created_on__gte=date))
                #indicators = Indicator.objects.filter(zone=zone).order_by('created_on')
                indicators.delete()
                #for i in range(len(indicators)-1):
                #    if indicators[i].created_on.date() == indicators[i + 1].created_on.date():
                #        indicators[i].delete()

        return Response(status=status.HTTP_200_OK,
                        data={'operations': _('done')})


class background_message(APIView):

    def get(self, request, *args, **kwargs):
        farmlands = Farmland.objects.filter(sms=True)
        for farmland in farmlands:
            zones = Zone.objects.filter(farmland=farmland)
            data = {}
            day = (datetime.today() - timedelta(days=1)).day
            print(day)

            for zone in zones:
                indicators = Indicator.objects.filter(
                    zone=zone).order_by('-created_on')[:day]
                print(indicators[0])
                data['zone_name'] = zone.name
                data['last_irrigation_applied'] = round(
                    indicators[0].irrigation_applied, 1)
                data['limit'] = indicators[0].irrigation_limit
                data['total_irrigation_applied'] = 0
                for indicator in indicators:
                    data['total_irrigation_applied'] = data[
                        'total_irrigation_applied'] + indicator.irrigation_applied
                data['total_irrigation_applied'] = round(
                    data['total_irrigation_applied'], 1)
                data['water_usage'] = round(
                    (data['total_irrigation_applied'] / data['limit']) * 100,
                    1)

                for user in farmland.users.all():
                    #print(user)
                    if not user.is_staff:
                        if farmland.premium:
                            "34" + str(user.phone)
                            message_base['to'] = str(user.phone)
                            message_base['template']['components'][0][
                                'parameters'][0]['text'] = zone.name
                            message_base['template']['components'][0][
                                'parameters'][1]['text'] = str(
                                    data['last_irrigation_applied'])
                            message_base['template']['components'][0][
                                'parameters'][2]['text'] = str(
                                    data['total_irrigation_applied'])
                            message_base['template']['components'][0][
                                'parameters'][3]['text'] = str(data['limit'])
                            message_base['template']['components'][0][
                                'parameters'][4]['text'] = str(data['water_usage'])
                            requests.post(message_url,
                                                    json=message_base,
                                                    headers=message_token)
                        else:
                            monthly_consumption = get_monthly_consumption(zone)                            
                            "34" + str(user.phone)
                            message_base['to'] = str(user.phone)
                            message_base['template']['components'][0][
                                'parameters'][0]['text'] = zone.name
                            message_base['template']['components'][0][
                                'parameters'][1]['text'] = str("-")
                            message_base['template']['components'][0][
                                'parameters'][2]['text'] = str("-")
                            message_base['template']['components'][0][
                                'parameters'][3]['text'] = str(monthly_consumption['dotacion'])
                            message_base['template']['components'][0][
                                'parameters'][4]['text'] = str(monthly_consumption['consumida'])
                            requests.post(message_url,
                                                    json=message_base,
                                                    headers=message_token)

        return Response(status=status.HTTP_200_OK,
                        data={'operations': _('done')})

def get_monthly_consumption(zone):
    """
    Calcula el consumo mensual (volume_community) y la dotación para una zona.
    Retorna un diccionario con:
    - irrigation_limit: límite actual (m³/ha)
    - dotacion: dotación total (m³)
    - volume_community: consumo acumulado del mes (m³)
    - consumida: porcentaje consumido (%)
    """
    date_now = datetime.now()
    first_day_of_month = date_now.replace(day=1, hour=0, minute=0, second=0)

    # Obtener la campaña activa
    campaign = Campaign.objects.filter(
        zone=zone,
        start__lte=date_now,
        end__gte=date_now
    ).first()

    if not campaign:
        return {
            'error': 'No hay campaña activa para esta zona'
        }

    last_indicator = Indicator.objects.filter(
        zone=zone,
        created_on__gte=first_day_of_month
    ).order_by('-created_on').first()

    irrigation_limit = last_indicator.irrigation_limit if last_indicator else 0

    monthly_consumption = Indicator.objects.filter(
        zone=zone,
        created_on__gte=first_day_of_month
    ).aggregate(total_volume=Sum('volume_community'))['total_volume'] or 0

    dotacion = zone.community_area * irrigation_limit
    consumida = (monthly_consumption / dotacion) * 100 if dotacion > 0 else 0

    return {
        'irrigation_limit': irrigation_limit,
        'dotacion': round(dotacion, 2),
        'volume_community': round(monthly_consumption, 2),
        'consumida': round(consumida, 2),
        'mes': date_now.strftime("%B").upper()  # Ej: "MAYO"
    }

#####################################################################################################
######################## IMPORT DATA ################################################################
#####################################################################################################
number_of_farmlands = 429
user_password = "123456"
coordenates = [
    37.221124, -6.880843, 37.22076, -6.880027, 37.219525, -6.881133, 37.219942,
    -6.881853
]
zone_campaing_dates = [datetime.now(), datetime(2024, 6, 1, 0, 00)]


def number_of_farmlands_to_string():
    global number_of_farmlands

    new_str = str(number_of_farmlands)

    if len(new_str) == 1:
        new_str = "00" + new_str

    elif len(new_str) == 2:
        new_str = "0" + new_str

    else:
        new_str = new_str

    return new_str


def create_user_farmland_zone_name(base):
    global number_of_farmlands

    base_split = base.split()
    res_user = ""
    res_farmland_code = ""
    res_farmland_name = base
    res_zone = ""

    if len(base_split) == 1:
        res_user = "crp" + number_of_farmlands_to_string()
        res_farmland_code = "F_" + number_of_farmlands_to_string(
        ) + "_" + base_split[0]
        res_zone = res_farmland_code + "_Z"

    elif len(base_split) > 1:
        res_user = "crp" + number_of_farmlands_to_string()
        res_farmland_code = "F_" + number_of_farmlands_to_string(
        ) + "_" + base_split[0] + "_" + base_split[1]
        res_zone = res_farmland_code + "_Z"

    number_of_farmlands = number_of_farmlands + 1

    return res_user, res_farmland_code, res_farmland_name, res_zone


def create_data_dic(farmland_base_name, node_code, zone_community_area):
    global user_password, coordenates, zone_campaing_dates

    dic = {}
    dic_user = {}
    dic_farmland = {}
    dic_zone = {}
    dic_campaign = {}
    dic_node = {}

    dic_user["name"], dic_farmland["code"], dic_farmland["name"], dic_zone[
        "name"] = create_user_farmland_zone_name(farmland_base_name)
    dic_user["password"] = user_password
    dic_farmland["premium"] = False
    dic_zone["code"] = dic_zone["name"]
    dic_zone["coordenates"] = coordenates
    dic_zone["community_area"] = zone_community_area
    dic_campaign["start"] = zone_campaing_dates[0]
    dic_campaign["end"] = zone_campaing_dates[1]
    dic_node["name"] = "Contador Riego PCR"
    dic_node["codes"] = []
    dic_node["codes"].append(node_code)

    dic["user"] = dic_user
    dic["farmland"] = dic_farmland
    dic["zone"] = dic_zone
    dic["campaign"] = dic_campaign
    dic["node"] = dic_node
    return dic


def is_farmland_added(new_farmland, data_array):
    check = -1
    index = 0
    if len(data_array) > 1:
        for data in data_array:
            if new_farmland == data["farmland"]["name"]:
                check = index
            index = index + 1
    return check


def is_node_code_added(new_node, node_array):
    check = -1
    index = 0
    for node in node_array:
        if new_node == node:
            check = index
        index = index + 1
    return check


def read_file(path):
    global user_password, coordenates

    f = open(path, "r")
    contents = f.readlines()
    index = 0
    data = []

    for content in contents:
        if index != 0:
            list = content.split(';')
            #print(list)
            farmland_base_name = list[4]
            farmland_base_name = farmland_base_name.split(",")[0]
            farmland_base_name = farmland_base_name.replace('\'', "_")
            farmland_base_name = unicodedata.normalize(
                "NFKD", farmland_base_name).encode("ascii",
                                                   "ignore").decode("ascii")
            node_code = "Se" + str(int(
                list[1])) + "_UR" + list[0] + "_Po" + str(int(list[3]))
            zone_community_area = 0
            if len(list[5]) > 1:
                superficie = list[5].replace(",", ".")
                zone_community_area = float(superficie)
            if farmland_base_name != "":
                farmland_index = is_farmland_added(farmland_base_name, data)
                if len(data) == 0:
                    dic = create_data_dic(farmland_base_name, node_code,
                                          zone_community_area)
                    data.append(dic)
                elif farmland_index == -1:
                    dic = create_data_dic(farmland_base_name, node_code,
                                          zone_community_area)
                    data.append(dic)
                else:
                    if is_node_code_added(
                            node_code,
                            data[farmland_index]["node"]["codes"]) == -1:
                        data[farmland_index]["node"]["codes"].append(node_code)
                        data[farmland_index]["zone"][
                            "community_area"] = data[farmland_index]["zone"][
                                "community_area"] + zone_community_area

        index = index + 1
    f.close()
    return data


def save_to_django(data):
    User = get_user_model()
    #user_admin = User.objects.create_user(username="crp_admin",
    #                                password="1234567890")
    for element in data:
        places = Place.objects.all()

        user = User.objects.create_user(username=element["user"]["name"],
                                        password=element["user"]["password"])

        farmland = Farmland(code=element["farmland"]["code"],
                            name=element["farmland"]["name"],
                            premium=element["farmland"]["premium"],
                            place=places[0])
        farmland.save()
        farmland.users.add(user)
        #farmland.users.add(user_admin)

        zone = Zone(farmland=farmland,
                    name=element["zone"]["name"],
                    code=element["zone"]["code"],
                    latitude1=element["zone"]["coordenates"][0],
                    longitude1=element["zone"]["coordenates"][1],
                    latitude2=element["zone"]["coordenates"][2],
                    longitude2=element["zone"]["coordenates"][3],
                    latitude3=element["zone"]["coordenates"][4],
                    longitude3=element["zone"]["coordenates"][5],
                    latitude4=element["zone"]["coordenates"][6],
                    longitude4=element["zone"]["coordenates"][7],
                    effective_width=12.0,
                    community_area=element["zone"]["community_area"])
        zone.save()

        campaign = Campaign(zone=zone,
                            start=element["campaign"]["start"],
                            end=element["campaign"]["end"])
        campaign.save()

        for node_code in element["node"]["codes"]:
            node = Node(farmland=farmland,
                        code=node_code,
                        name=element["node"]["name"])
            node.save()


def remove_save_to_django():
    #print("HOLAAAA")
    User = get_user_model()
    remove_users = User.objects.filter(username__istartswith="crp")
    remove_users.delete()
    remove_farmlands = Farmland.objects.filter(premium=False)
    remove_farmlands.delete()


class import_file_data(APIView):

    def get(self, request, *args, **kwargs):
        path = self.kwargs.get('path', None)
        path = "lecturas.csv"
        data = read_file(path)
        #print(data)
        save_to_django(data)

        return Response(status=status.HTTP_200_OK,
                        data={'operations': _('done')})


class remove_import_data(APIView):

    def get(self, request, *args, **kwargs):
        remove_save_to_django()

        return Response(status=status.HTTP_200_OK,
                        data={'operations': _('done')})


#####################################################################################################
######################## END ########################################################################
#####################################################################################################


class special_data_f_users(APIView):

    def get(self, request, *args, **kwargs):
        data = []
        farmlands = Farmland.objects.filter(premium=False)
        for farmland in farmlands:
            for user in farmland.users.all():
                if user.username.find("admin") < 0:
                    dic = {}
                    dic["user"] = user.username
                    dic["password"] = "123456"
                    dic["farmland"] = farmland.name
                    data.append(dic)

        f = open("usuarios.csv", "w")
        c = "nombre,contraseña,propietario\n"
        f.write(c)

        for line in data:
            c = "" + line["user"] + "," + line["password"] + "," + line[
                "farmland"] + "\n"
            f.write(c)

        f.close()

        return Response(status=status.HTTP_200_OK,
                        data={'operations': _('done')})


class special_data(APIView):

    def get(self, request, *args, **kwargs):
        farmlands = Farmland.objects.filter(premium=False)
        for farmland in farmlands:
            zones = Zone.objects.filter(farmland=farmland)
            for zone in zones:
                campaigns = Campaign.objects.filter(zone=zone)
                for campaign in campaigns:
                    campaign.start = datetime(2024, 1, 1, 0, 00)
                    campaign.end = datetime(2024, 12, 31, 0, 00)
                    campaign.save()

        return Response(status=status.HTTP_200_OK,
                        data={'operations': _('done')})


class special_crp_import_file(APIView):

    def post(self, request, *args, **kwargs):
        print(self.request.FILES)
        my_file = request.FILES['upload_file']
        filename = '/opt/agroair/water_consumption/water_consumption.csv'
        with open(filename, 'w') as temp_file:
            for chunk in my_file.readlines():
                temp_file.write(chunk.decode('latin1'))

        return Response(status=status.HTTP_200_OK,
                        data={'operations': _('done')})

class UploadZonePhotoView(APIView):
    permission_classes = [UserFarmlandPermission]
    
    def post(self, request, name, zone_id, photo_type):
        try:
            # Validar que la zona pertenece al farmland
            farmland = get_object_or_404(Farmland, code=name)
            zone = get_object_or_404(Zone, id=zone_id, farmland=farmland)
            
            # Validar que se envió una foto
            photo = request.FILES.get('photo')
            if not photo:
                return Response({'error': 'No se encontró ninguna foto'}, status=400)
            
            # Validar tipo de foto
            if photo_type not in ['evolution', 'counter']:
                return Response({'error': 'Tipo de foto no válido'}, status=400)
            
            # Crear registro según el tipo
            if photo_type == 'evolution':
                EvolutionPhoto.objects.create(zone=zone, photo=photo)
            elif photo_type == 'counter':
                CounterPhoto.objects.create(zone=zone, photo=photo)
            
            return Response({'message': 'Foto subida correctamente'}, status=201)
            
        except Exception as e:
            return Response({'error': str(e)}, status=500)
