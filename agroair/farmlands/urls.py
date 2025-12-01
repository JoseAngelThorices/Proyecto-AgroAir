from django.urls import path
from . import views
from . import controllers

app_name = 'farmlands'

urlpatterns = [
    path('', views.ListFarmlandsView.as_view(), name='farmlands'),
    path('<slug:name>/', views.FarmlandView.as_view(), name='farmland-info'),
    path('<slug:name>/reports/',
         views.ListReportsView.as_view(),
         name='farmland-reports'),
    path('<slug:name>/nodes/',
         views.ListNodesView.as_view(),
         name='farmland-nodes'),
    path('<slug:name>/nodes_admin/',
         views.ListNodesAdminView.as_view(),
         name='farmland-nodes-admin'),
    path('<slug:name>/nodes/<slug:node_id>/',
         views.NodeView.as_view(),
         name='farmland-node-info'),
    path('<slug:name>/nodes/<slug:node_id>/sensors/',
         views.ListSensorsView.as_view(),
         name='farmland-node-sensors'),
    path('<slug:name>/nodes/<slug:node_id>/sensors/<slug:sensor_id>/',
         views.SensorView.as_view(),
         name='farmland-node-sensor-info'),
    path('<slug:name>/zones/',
         views.ListZonesView.as_view(),
         name='farmland-zones'),
    path('<slug:name>/groups/',
         views.ListGroupsView.as_view(),
         name='farmland-groups'),
    path('<slug:name>/groups/<slug:group_type>/nodes/',
         views.ListNodeGroupView.as_view(),
         name='farmland-zone-group-node'),
    path('<slug:name>/zones/<int:zone_id>/upload/<str:photo_type>/',
         views.UploadZonePhotoView.as_view(),
         name='upload_zone_photo'),

    #indicators
    path('<slug:name>/zones/<slug:zone_id>/daily',
         views.IndicatorZoneViewDaily.as_view(),
         name='farmland-zone-indicator-daily'),
    path('<slug:name>/zones/<slug:zone_id>/weekly',
         views.IndicatorZoneViewWeekly.as_view(),
         name='farmland-zone-indicator-week'),
    path('<slug:name>/zones/<slug:zone_id>/campaign',
         views.IndicatorZoneViewCampaign.as_view(),
         name='farmland-zone-indicator-campaign'),

    #Irrigations
    path('<slug:name>/zones/<slug:zone_id>/irrigations',
         views.IrrigationZoneViewDaily.as_view(),
         name='farmland-zone-irrigation-daily'),

    #Irradiance
    path('<slug:name>/zones/<slug:zone_id>/irradiance',
         views.IrradianceViewDaily.as_view(),
         name='farmland-zone-irrigation-daily'),

    # Data charts
    path('<slug:name>/sensors/data/',
         views.SensorDataView.as_view(),
         name='farmland-sensors-data'),
    path('<slug:name>/sensors_full/data/',
         views.SensorDataFullView.as_view(),
         name='farmland-sensors-data-full'),
    path('<slug:name>/sensors/comparative/',
         views.SensorComparativeView.as_view(),
         name='farmland-sensor-comparative'),

    # KPIs
    path('<slug:name>/kpis/map/',
         views.KpisMap.as_view(),
         name='farmland-kpis-map'),
    path('<slug:name>/kpi/evapotranspiration/',
         views.KpiEvapotranspiration.as_view(),
         name='farmland-kpi-et'),
    path('<slug:name>/kpi/cold/',
         views.KpiColdHours.as_view(),
         name='farmland-kpi-cold'),
    path('<slug:name>/kpi/precipitation/',
         views.KpiPrecipitation.as_view(),
         name='farmland-kpi-precipitation'),
    
    # Hydroponic efficiency
    path('<slug:name>/hydroponic-efficiency/',
         views.HydroponicEfficiencyView.as_view(),
         name='farmland-hydroponic-efficiency'),

    #Indicator Automated Data
    path('data/indicator/background/',
         controllers.GenerateIndicatorDataController.as_view(),
         name='farmland-indicator-background'),
    path('data/indicator/message/',
         controllers.SendIrrigationReportMessage.as_view(),
         name='farmland-background_message'),

    #Indicator Manager utils
    path('data/indicator/remove/',
         views.background_remove.as_view(),
         name='farmland-background_remove'),
    path('data/indicator/campaign/',
         controllers.GenerateIndicatorDataTroughCampaignController.as_view(),
         name='farmland-indicator-campaign'),

    #Irrigations Automated Data
    path('data/irrigation/background/',
         controllers.GenerateIrrigationDataController.as_view(),
         name='farmland-irrigation-background'),

    #Irradiance Automated Data
    path('data/irradiance/background/',
         views.irradiance_background.as_view(),
         name='farmland-Irradiance-background'),

    #AI Tools
    path('data/zone/<slug:zone_id>/indicator/<slug:date>/',
         views.IndicatorZoneDate.as_view(),
         name='farmland-zone-indicator-date'),

    #Satellite Tools
    path('data/zones/satellite',
         views.SatelliteZonesList.as_view(),
         name='farmland-zone-indicator-date'),

    #check sensors alerts
    path('data/mongo/background/',
         views.mongo_background.as_view(),
         name='farmland-nodes-background'),

    #Import data utils
    path('data/import/file/<slug:path>/',
         views.import_file_data.as_view(),
         name='farmland-import_file_data'),
    path('data/import/remove/',
         views.remove_import_data.as_view(),
         name='farmland-remove_import_data'),

    #Manager special functions
    path('data/special/',
         views.special_data.as_view(),
         name='farmland-special_data'),

    #Get CRP csv file
    path('data/special/crp_import/',
         views.special_crp_import_file.as_view(),
         name='farmland-special_crp_import_file'),
]
