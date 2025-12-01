from django.contrib import admin
from django.contrib.auth import get_user_model
from django.utils.translation import ugettext_lazy as _
from rangefilter.filters import DateRangeFilter
from import_export import resources, fields

from import_export.widgets import ForeignKeyWidget
from import_export.admin import ImportExportActionModelAdmin, ExportActionModelAdmin
from nested_inline.admin import NestedStackedInline, NestedModelAdmin, NestedTabularInline
from django.contrib.sites.models import Site

from .models import Farmland, Place, Node, Sensor, SensorType, Report, Zone, Group, Atmosphere, Indicator, Campaign, \
    Irrigation, Irradiance, Limit, IrrigationMatrix, CropMatrix, EfficiencyMatrix, IrradianceMatrix, Alerts, Gateway, \
    SensorData, LastSensorData, EvolutionPhoto, CounterPhoto

import datetime
from django.utils.html import format_html
from django.utils.timezone import make_aware
from django.urls import reverse

class UserInline(NestedStackedInline):
    model = get_user_model().farmlands.through
    verbose_name = _('Cliente con acceso a la finca')
    verbose_name_plural = _('Clientes con acceso a la finca')
    extra = 4

class UserInline2(NestedStackedInline):
    model = get_user_model().farmlands.through
    verbose_name = _('Cliente con acceso a la finca')
    verbose_name_plural = _('Clientes con acceso a la finca')
    extra = 4


class CampaingInline(NestedStackedInline):
    model = Campaign
    extra = 1
    fk_name = 'zone'


class SensorsTypeInline(NestedStackedInline):
    model = SensorType
    fk_name = 'sensor_type'
    extra = 1


class SensorsInline(NestedStackedInline):
    model = Sensor
    extra = 1
    fk_name = 'node'


class NodesInline(NestedStackedInline):
    model = Group.nodes.through
    extra = 1
    fk_name = 'group'
    autocomplete_fields = ('node',)
    fields = ('id', 'node',)


class GroupInline(NestedStackedInline):
    model = Group
    extra = 0
    fk_name = 'zone'
    fields = ('id', 'code', 'type')
    inlines = [NodesInline]


class ZoneInline(NestedStackedInline):
    model = Zone
    extra = 1
    fk_name = 'farmland'
    inlines = [GroupInline, CampaingInline]

class EvolutionPhotoInline(NestedTabularInline):
    model = EvolutionPhoto
    extra = 0
    readonly_fields = ('photo', 'uploaded_at')
    fields = ('photo', 'uploaded_at')

class CounterPhotoInline(NestedTabularInline):
    model = CounterPhoto
    extra = 0
    readonly_fields = ('photo', 'uploaded_at')
    fields = ('photo', 'uploaded_at')

class FarmlandResource(resources.ModelResource):
    class Meta:
        model = Farmland

class FarmlandAdmin(NestedModelAdmin, ImportExportActionModelAdmin):
    list_display = ('code', 'frequency', 'created_on', 'last_modified',
                    'place')
    list_filter = ('created_on', 'last_modified', 'premium', 'sms',
                   'satellite', 'can_select_dates', 'place')
    search_fields = ('code', 'name', 'description', 'place__name')
    fields = ('code', 'name', 'photo', 'description', 'frequency', 'premium',
              'sms', 'satellite', 'salt_temperature', 'cold_hour_threshold', 'can_select_dates',
              'place')
    ordering = ('code',)

    inlines = [UserInline2]

    def get_queryset(self, request):
        return (super().get_queryset(request)
                .only('id', 'code', 'name', 'place'))


class FarmlandInline(admin.StackedInline):
    model = Farmland
    extra = 0

    fields = ('name', 'code', 'place')
    readonly_fields = ('name', 'code', 'last_modified')
    can_delete = False
    can_add = False

    def has_add_permission(self, request, obj=None):
        return False


class PlaceAdmin(admin.ModelAdmin):
    list_display = ('name', 'code', 'atmosphere_source', 'province', 'station',
                    'aemet_code', 'lat', 'lon')
    list_filter = ('name', 'atmosphere_source', 'province', 'station',
                   'aemet_code')
    search_fields = ('name', 'farmland__name', 'province', 'station',
                     'aemet_code')
    fields = ('name', 'code', 'atmosphere_source', 'province', 'station',
              'aemet_code', 'lat', 'lon')
    ordering = ('code',)

    inlines = [
        FarmlandInline,
    ]


class NodeResource(resources.ModelResource):
    class Meta:
        model = Node
    node = fields.Field(column_name='farmland',
                        attribute='farmland',
                        widget=ForeignKeyWidget(Farmland, 'id'))


class NodeAdmin(NestedModelAdmin, ImportExportActionModelAdmin):
    resource_classes = [NodeResource]
    readonly_fields = ('id',)
    list_display = ('id', 'code', 'name', 'farmland', 'weather_station',
                    'active', 'start', 'end', 'created_on', 'last_modified')
    list_filter = ('last_modified', 'farmland__code', 'active', 'start', 'end',
                   'farmland__premium')
    search_fields = ('code', 'name', 'farmland__code', 'start', 'end')
    ordering = ('farmland__code', 'start', 'end')
    inlines = [SensorsInline]


class SensorTypeAdmin(admin.ModelAdmin):
    readonly_fields = ('id',)
    list_display = ('id', 'sensor_type', 'name', 'units', 'chart', 'table')
    list_filter = ('sensor_type',)
    search_fields = ('code', 'chart', 'table')
    ordering = ('sensor_type',)


class ReportAdmin(admin.ModelAdmin):
    list_display = ('code', 'name', 'description', 'farmland', 'file',
                    'created_on', 'last_modified')
    list_filter = (
        'last_modified',
        'farmland',
        'name',
    )
    search_fields = ('name', 'farmland__name', 'code')
    ordering = ('created_on',)


class ZoneResource(resources.ModelResource):
    class Meta:
        model = Zone
    zone = fields.Field(column_name='farmland',
                        attribute='farmland',
                        widget=ForeignKeyWidget(Farmland, 'id'))


class ZoneAdmin(NestedModelAdmin, ImportExportActionModelAdmin):
    resource_classes = [ZoneResource]
    readonly_fields = ('id', 'effective_area_irrigation', 'flow_b')
    list_display = ('id', 'code', 'name', 'farmland', 'mode', 'mode_coverage',
                    'mode_irrigation_efficiency', 'created_on',
                    'last_modified')
    list_filter = ('last_modified', 'farmland__code', 'farmland__premium')
    search_fields = ('code', 'name', 'farmland__code')
    ordering = ('farmland__code',)
    inlines = [GroupInline, CampaingInline, EvolutionPhotoInline, CounterPhotoInline]
    autocomplete_fields = ('farmland',)


class GroupAdmin(NestedModelAdmin):
    readonly_fields = ('id',)
    list_display = ('id', 'code', 'zone', 'type', 'created_on',
                    'last_modified')
    list_filter = ('last_modified', 'zone__farmland__code', 'type')
    search_fields = ('code', 'type', 'zone__name', 'zone__code')
    fields = ('id', 'code', 'zone', 'type')
    ordering = ('type',)
    inlines = [NodesInline]


class AtmosphereResource(resources.ModelResource):
    class Meta:
        model = Atmosphere
    place = fields.Field(column_name='place',
                         attribute='place',
                         widget=ForeignKeyWidget(Place, 'id'))


class AtmosphereAdmin(ImportExportActionModelAdmin):
    resource_classes = [AtmosphereResource]
    list_display = ('place', 'julian_day', 'rso', 'created_on')
    list_filter = ('created_on', 'place__code')
    search_fields = ('place__code', 'julian_day')
    ordering = ('place__code',)


class IndicatorResource(resources.ModelResource):
    class Meta:
        model = Indicator
    zone = fields.Field(column_name='zone',
                        attribute='zone',
                        widget=ForeignKeyWidget(Zone, 'id'))

    def before_import_row(self, row, **kwargs):
        row.pop('created_on', None)

class PremiumZoneFilter(admin.SimpleListFilter):
    title = _('Finca Premium')
    parameter_name = 'finca_premium'

    def lookups(self, request, model_admin):
        return (
            ('premium', _('Premium')),
            ('no_premium', _('No Premium')),
        )

    def queryset(self, request, queryset):
        if self.value() == 'premium':
            return queryset.filter(zone__farmland__premium=True)
        if self.value() == 'no_premium':
            return queryset.filter(zone__farmland__premium=False)
        return queryset

class IndicatorAdmin(ImportExportActionModelAdmin):
    resource_classes = [IndicatorResource]
    list_display = (
        'zone', 'created_on', 'irrigation_limit_total', 'irrigation_limit',
        'irrigation_conductivity', 'irrigation_time',
        'irrigation_volume_sensor', 'irrigation_applied',
        'irrigation_volume_time', 'irrigation_teorical', 'drainage_volume',
        'spraying_drainage', 'volume_community', 'spraying_community',
        'irrigation_efficiency', 'humidity_10', 'humidity_30', 'nap_10',
        'nap_30', 'temperature', 'crop_coefficient', 'eto', 'eto_AEMET',
        'nitrogen_irrigation', 'nitrogen_drainage', 'potassium_irrigation',
        'potassium_drainage', 'humidity_average', 'coverage', 'coverage_max',
        'coverage_min', 'coverage_average', 'kc_real', 'ETc_RIA_daily',
        'ETc_Lisimetro_daily', 'ETc_AEMET_daily',
        'irrigation_applied_recommended_daily', 'irrigation_applied',
        'spraying_drainage_RIA_daily', 'irrigation_efficiency_daily',
        'irrigation_efficiency_AEMET_daily', 'lost_water_RIA_daily',
        'real_flow_daily', 'supply_reliability_daily', 'n_irrigation_daily',
        'n_lost_daily', 'n_cultivation_daily', 'n_efficiency_total',
        'k_irrigation_daily', 'k_lost_daily', 'k_cultivation_daily',
        'k_efficiency_total', 'error', 'error_codes')
    list_filter = (("created_on", DateRangeFilter), 'zone__farmland__code',
                   'error', PremiumZoneFilter)
    search_fields = ('zone__name', 'zone__farmland__code', 'created_on')
    ordering = ('created_on', 'zone__farmland__code')
    search_fields = ('zone__name', 'zone__farmland__code', 'created_on')
    ordering = ('created_on', 'zone__farmland__code')


class IrrigationResource(resources.ModelResource):
    class Meta:
        model = Irrigation
    zone = fields.Field(column_name='zone',
                        attribute='zone',
                        widget=ForeignKeyWidget(Zone, 'id'))


class IrrigationAdmin(ImportExportActionModelAdmin):
    resource_classes = [IrrigationResource]
    list_display = (
        'zone', 'Fecha', 'Juliano', 'Tmax_ext', 'Tmin_ext', 'HRmax_ext',
        'HRmin_ext', 'Ecielo', 'Rso', 'Nubosidad', 'Tmed_ext', 'HRmed_ext',
        'Ra', 'Rs_ext', 'Tmax_int', 'Tmin_int', 'HRmax_int', 'HRmin_int',
        'Tmed_int', 'HRmed_int', 'Rso_int_Despejado', 'Rs_int_AEMET',
        'ETo_Ext_AEMET', 'ETo_Ext_Despejado', 'Delta', 'W', 'c', 'c_W_Rs_int',
        'c_W_Rso_int', 'ETo_inv1_AEMET', 'ETo_inv1_Despejado',
        'ETo_inv2_AEMET', 'ETo_inv2_Despejado', 'ETo_Int_AEMET',
        'ETo_Int_Despejado', 'crop_coefficient', 'irrigation_efficiency',
        'ETc_Ext_AEMET', 'ETc_Ext_Despejado', 'ETc_Int_AEMET',
        'ETc_Int_Despejado', 'Riego_Ext_AEMET', 'Riego_Ext_Despejado',
        'Riego_Int_AEMET', 'Riego_Int_Despejado', 'Qcinta_teorico',
        'Qcinta_real', 'QTotal_cinta_teorico', 'QTotal_cinta_real',
        'Effective_area_Irrigation', 'Vol_Ext_AEMET', 'Vol_Ext_Despejado',
        'Vol_Int_AEMET', 'Vol_Int_Despejado', 'Vol_Ext_Despejado',
        'Tiempo_Ext_AEMET', 'Tiempo_Ext_Despejado', 'Tiempo_Int_AEMET',
        'Tiempo_Int_Despejado', 'Tiempo_Int_AEMET_Matrix',
        'Tiempo_Int_Despejado_Matrix', 'Tiempo_Ext_AEMET_Final',
        'Tiempo_Ext_Despejado_Final', 'Tiempo_Int_AEMET_Final',
        'Tiempo_Int_Despejado_Final', 'Error')
    list_filter = (
        ('Fecha', DateRangeFilter),
        'zone__farmland__code',
        'zone__farmland__premium',
        'Error',
    )
    search_fields = ('zone__name', 'zone__farmland__code', 'Fecha')
    ordering = ('Fecha', 'zone__farmland__code')


class IrradianceResource(resources.ModelResource):
    class Meta:
        model = Irradiance
    zone = fields.Field(column_name='place',
                        attribute='place',
                        widget=ForeignKeyWidget(Place, 'id'))


class IrradianceAdmin(ImportExportActionModelAdmin):
    resource_classes = [IrradianceResource]
    list_display = (
        'place', 'Fecha', 'despejado_hora_0', 'nublado_hora_0',
        'despejado_hora_1', 'nublado_hora_1', 'despejado_hora_2',
        'nublado_hora_2', 'despejado_hora_3', 'nublado_hora_3',
        'despejado_hora_4', 'nublado_hora_4', 'despejado_hora_5',
        'nublado_hora_5', 'despejado_hora_6', 'nublado_hora_6',
        'despejado_hora_7', 'nublado_hora_7', 'despejado_hora_8',
        'nublado_hora_8', 'despejado_hora_9', 'nublado_hora_9',
        'despejado_hora_10', 'nublado_hora_10', 'despejado_hora_11',
        'nublado_hora_11', 'despejado_hora_12', 'nublado_hora_12',
        'despejado_hora_13', 'nublado_hora_13', 'despejado_hora_14',
        'nublado_hora_14', 'despejado_hora_15', 'nublado_hora_15',
        'despejado_hora_16', 'nublado_hora_16', 'despejado_hora_17',
        'nublado_hora_17', 'despejado_hora_18', 'nublado_hora_18',
        'despejado_hora_19', 'nublado_hora_19', 'despejado_hora_20',
        'nublado_hora_20', 'despejado_hora_21', 'nublado_hora_21',
        'despejado_hora_22', 'nublado_hora_22', 'despejado_hora_23',
        'nublado_hora_23', 'Error', 'error_codes')
    list_filter = (
        ('Fecha', DateRangeFilter),
        'place__name',
        'Error',
    )
    search_fields = ('place__name', 'Fecha', 'error_codes')
    ordering = ('Fecha', 'place__name')


class CampaignAdmin(admin.ModelAdmin):
    list_display = ('zone', 'start', 'end', 'created_on')
    list_filter = (('start', DateRangeFilter), ('end', DateRangeFilter),
                   'zone__farmland__code')
    search_fields = ('zone__code',)
    ordering = ('start',)


class LimitResource(resources.ModelResource):
    class Meta:
        model = Limit
    place = fields.Field(column_name='place',
                         attribute='place',
                         widget=ForeignKeyWidget(Place, 'id'))


class LimitAdmin(ImportExportActionModelAdmin):
    resource_classes = [LimitResource]
    list_display = ('place', 'irrigation_limit', 'month', 'created_on')
    list_filter = (('month', DateRangeFilter), 'place')
    search_fields = ('place__code',)
    ordering = ('month',)


class IrrigationMatrixResource(resources.ModelResource):
    class Meta:
        model = IrrigationMatrix


class IrrigationMatrixAdmin(ImportExportActionModelAdmin):
    resource_classes = [IrrigationMatrixResource]
    list_display = ('tiempo_riego', 'modo1', 'modo2', 'modo3', 'modo4')
    list_filter = ('tiempo_riego',)
    search_fields = ('tiempo_riego',)
    ordering = ('tiempo_riego',)


class CropMatrixResource(resources.ModelResource):
    class Meta:
        model = CropMatrix


class CropMatrixAdmin(ImportExportActionModelAdmin):
    resource_classes = [CropMatrixResource]
    list_display = ('Juliano', 'cov_min', 'cov_2_5', 'cov_med', 'cov_4_5',
                    'cov_max')
    list_filter = ('Juliano',)
    search_fields = ('Juliano',)
    ordering = ('Juliano',)


class EfficiencyMatrixResource(resources.ModelResource):
    class Meta:
        model = EfficiencyMatrix


class EfficiencyMatrixAdmin(ImportExportActionModelAdmin):
    resource_classes = [EfficiencyMatrixResource]
    list_display = ('Juliano', 'ie_min', 'ie_2_5', 'ie_med', 'ie_4_5',
                    'ie_max')
    list_filter = ('Juliano',)
    search_fields = ('Juliano',)
    ordering = ('Juliano',)


class IrradianceMatrixResource(resources.ModelResource):
    class Meta:
        model = IrradianceMatrix


class IrradianceMatrixAdmin(ImportExportActionModelAdmin):
    resource_classes = [IrradianceMatrixResource]
    list_display = ('month', 'enable', 'disable')
    list_filter = ('month',)
    search_fields = ('month',)
    ordering = ('month',)


class AlertsResource(resources.ModelResource):
    class Meta:
        model = Alerts


class AlertsAdmin(ImportExportActionModelAdmin):
    resource_classes = [AlertsResource]
    list_display = ('zona', 'interna', 'error', 'descripcion', 'prioridad',
                    'revisada', 'fecha')
    list_filter = (('fecha', DateRangeFilter), 'zona__farmland__code',
                   'zona__farmland__premium', 'error', 'interna', 'revisada')
    search_fields = (
        'zona__code',
        'error',
    )
    ordering = ('zona__farmland__code',)


class GatewayResource(resources.ModelResource):

    class Meta:
        model = Gateway
        fields = ('id', 'code', 'name', 'latitude', 'longitude', 'active', 'created_on', 'last_modified')
        export_order = ('id', 'code', 'name', 'latitude', 'longitude', 'active', 'created_on', 'last_modified')

    def before_import_row(self, row, **kwargs):
        row.pop('created_on', None)
        row.pop('last_modified', None)


class GatewayAdmin(ImportExportActionModelAdmin, admin.ModelAdmin):
    resource_class = GatewayResource
    list_display = ('code', 'name', 'latitude', 'longitude', 'active', 'created_on', 'last_modified')
    list_filter = ('active', 'created_on', 'last_modified')
    search_fields = ('code', 'name')
    ordering = ('code',)


class CachedNode:
    _node_cache = {}
    _farmland_cache = {}

    @classmethod
    def get_farmland(cls, farmland_id):
        if farmland_id in cls._farmland_cache:
            return cls._farmland_cache[farmland_id]

        try:
            farmland = Farmland.objects.get(id=farmland_id)
            cls._farmland_cache[farmland_id] = farmland
            return farmland
        except:
            cls._farmland_cache[farmland_id] = None
            return None

    @classmethod
    def get_node(cls, code):
        if code in cls._node_cache:
            return cls._node_cache[code]

        try:
            node = Node.objects.get(code=code)
            cls._node_cache[code] = node
            return node
        except:
            cls._node_cache[code] = None
            return None

    @classmethod
    def get_farmland_by_node_code(cls, node):
        node = cls.get_node(node)
        return cls.get_farmland(node.farmland_id) if node else None

    @classmethod
    def clear(cls):
        cls._node_cache = {}
        cls._farmland_cache = {}

class CachedNodeResource(resources.ModelResource):
    get_farmland_code = fields.Field(column_name='farmland')
    get_date = fields.Field(column_name='date')

    def dehydrate_get_farmland_code(self, obj):
        farmland = CachedNode.get_farmland_by_node_code(obj.NodeID)
        return farmland.code if farmland else None

    def dehydrate_get_date(self, obj):
        try:
            dt = datetime.datetime.fromtimestamp(obj.UTC)
            aware_dt = make_aware(dt)

            return aware_dt.isoformat()
        except (ValueError, TypeError):
            return None

    def before_export(self, queryset, *args, **kwargs):
        CachedNode.clear()
        return super().before_export(queryset, *args, **kwargs)


class SensorDataResource(CachedNodeResource):
    class Meta:
        model = SensorData
        fields = ('_id', 'get_farmland_code', 'NodeID', 'get_date', 'queueId', 'topic', 'connectivity', 'payload')
        export_order = ('_id', 'get_farmland_code', 'NodeID', 'get_date', 'queueId', 'topic', 'connectivity', 'payload')


class LastSensorDataResource(CachedNodeResource):
    class Meta:
        model = LastSensorData
        fields = ('_id', 'get_farmland_code', 'NodeID', 'get_date', 'queueId', 'topic', 'gateway_id', 'payload', 'rssi', 'snr')
        export_order = ('_id', 'get_farmland_code', 'NodeID', 'get_date', 'queueId', 'topic', 'gateway_id', 'payload', 'rssi', 'snr')

class CachedNodeAdmin(admin.ModelAdmin):
    def get_farmland_code(self, obj):
        farmland = CachedNode.get_farmland_by_node_code(obj.NodeID)
        if farmland:
            url = reverse('admin:farmlands_farmland_change', args=[farmland.id])
            return format_html('<a href="{}">{}</a>', url, farmland.code)
        return None

    def get_date(self, obj):
        try:
            dt = datetime.datetime.fromtimestamp(obj.UTC)
            aware_dt = make_aware(dt)
            return aware_dt
        except (ValueError, TypeError):
            return None
    get_date.admin_order_field = 'UTC'

    def changelist_view(self, request, extra_context=None):
        CachedNode.clear()
        return super().changelist_view(request, extra_context)

    get_farmland_code.short_description = 'Farmland Code'
    get_date.short_description = 'Date'


class SensorDataAdmin(ExportActionModelAdmin, CachedNodeAdmin):
    resource_class = SensorDataResource

    list_display = ('_id', 'get_farmland_code', 'NodeID', 'get_date', 'queueId', 'topic', 'connectivity', 'payload')
    list_filter = ('NodeID', 'queueId')
    search_fields = ('_id', 'NodeID', 'queueId', 'topic')
    ordering = ('UTC',)
    readonly_fields = ('_id', 'NodeID', 'UTC', 'queueId', 'topic', 'connectivity', 'payload')

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False


class LastSensorDataAdmin(ExportActionModelAdmin, CachedNodeAdmin):
    resource_class = LastSensorDataResource

    list_display = ('_id', 'get_farmland_code', 'NodeID', 'get_date', 'queueId', 'topic', 'gateway_id', 'rssi', 'snr')
    list_filter = ('queueId', 'gateway_id')
    search_fields = ('_id', 'NodeID', 'queueId', 'topic', 'gateway_id')
    ordering = ('-UTC',)
    readonly_fields = ('_id', 'NodeID', 'UTC', 'queueId', 'topic', 'gateway_id', 'payload', 'rssi', 'snr')

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False

class EvolutionPhotoAdmin(admin.ModelAdmin):
    list_display = ('zone', 'photo', 'uploaded_at')
    list_filter = ('uploaded_at', 'zone__farmland__code')
    search_fields = ('zone__code', 'zone__name')
    readonly_fields = ('uploaded_at',)
    ordering = ('uploaded_at',)

class CounterPhotoAdmin(admin.ModelAdmin):
    list_display = ('zone', 'photo', 'uploaded_at')
    list_filter = ('uploaded_at', 'zone__farmland__code')
    search_fields = ('zone__code', 'zone__name')
    readonly_fields = ('uploaded_at',)
    ordering = ('uploaded_at',)

admin.site.register(Farmland, FarmlandAdmin)
admin.site.register(Place, PlaceAdmin)
admin.site.register(Node, NodeAdmin)
admin.site.register(Report, ReportAdmin)
admin.site.register(Atmosphere, AtmosphereAdmin)
admin.site.register(Indicator, IndicatorAdmin)
admin.site.register(Irrigation, IrrigationAdmin)
admin.site.register(Irradiance, IrradianceAdmin)
admin.site.register(Limit, LimitAdmin)
admin.site.register(SensorType, SensorTypeAdmin)
admin.site.register(IrrigationMatrix, IrrigationMatrixAdmin)
admin.site.register(CropMatrix, CropMatrixAdmin)
admin.site.register(EfficiencyMatrix, EfficiencyMatrixAdmin)
admin.site.register(IrradianceMatrix, IrradianceMatrixAdmin)
admin.site.register(Alerts, AlertsAdmin)
admin.site.unregister(Site)
# admin.site.register(Group, GroupAdmin)
# admin.site.register(Campaign, CampaignAdmin)
# admin.site.register(Sensor, SensorAdmin)
admin.site.register(Zone, ZoneAdmin)
admin.site.register(Gateway, GatewayAdmin)
admin.site.register(SensorData, SensorDataAdmin)
admin.site.register(LastSensorData, LastSensorDataAdmin)
admin.site.register(EvolutionPhoto, EvolutionPhotoAdmin)
admin.site.register(CounterPhoto, CounterPhotoAdmin)
