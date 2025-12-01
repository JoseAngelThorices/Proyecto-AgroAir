from django.db import models
from django.utils.translation import ugettext_lazy as _


class SensorType(models.Model):
    """
    Generic sensor types per farmland
        - HUMIDITY: humidity_0, humidity_1 (in Sensor model)
        - WIND SPEED: wind_speed, wind_speed_avg, wind_speed_max, etc (in Sensor model)
    """
    MEASURE_CONDUCTIVITY = 'conductivity'
    MEASURE_CONDUCTIVITY_DRAINAGE = 'conductivity_drainage'
    MEASURE_VOLUMEN_HYDROPONIC = 'volumen_hydroponic'
    MEASURE_HUMIDITY = 'humidity'
    MEASURE_REL_HUMIDITY = 'rel-humidity'
    MEASURE_IRRANDIANCE = 'irradiance'
    MEASURE_PRECIPITATION = 'precipitation'
    MEASURE_PRECIPITATION_TIME = 'precipitation-time'
    MEASURE_TEMPERATURE = 'temperature'
    MEASURE_GROUND_TEMPERATURE = 'ground-temperature'
    MEASURE_WIND_DIR = 'wind-direction'
    MEASURE_WIND_SPEED = 'wind-speed'
    MEASURE_PH = 'ph'
    MEASURE_ET = 'et'
    MEASURE_COLD = 'cold-hours'
    MEASURE_SALT = 'salt'
    MEASURE_IRRIGATION = 'irrigation'
    MEASURE_DRAINAGE = 'drainage'
    MEASURE_SPRAYING_IRRIGATION = 'spraying-irrigation'
    MEASURE_SPRAYING_DRAINAGE = 'spraying-drainage'
    MEASURE_IRRIGATION_TIME = 'irrigation-time'
    MEASURE_CAMERA = 'camera'
    MEASURE_IRRIGATION_COMMUNITY = 'irrigation-community'
    MEASURE_SPRAYING_IRRIGATION_COMMUNITY = 'spraying-irrigation-community'
    MEASURE_CHOICES = (
        (MEASURE_CONDUCTIVITY, 'Conductivity'),
        (MEASURE_CONDUCTIVITY_DRAINAGE, 'Conductivity_drainage'),
        (MEASURE_VOLUMEN_HYDROPONIC, 'Volumen Hydroponic'),
        (MEASURE_HUMIDITY, 'Humidity'),
        (MEASURE_REL_HUMIDITY, 'Relative Humidity'),
        (MEASURE_IRRANDIANCE, 'Irradiance'),
        (MEASURE_PRECIPITATION, 'Precipitation'),
        (MEASURE_PRECIPITATION_TIME, 'Precipitation time'),
        (MEASURE_TEMPERATURE, 'Temperature'),
        (MEASURE_GROUND_TEMPERATURE, 'Ground Temperature'),
        (MEASURE_WIND_DIR, 'Wind Direction'),
        (MEASURE_WIND_SPEED, 'Wind Speed'),
        (MEASURE_PH, 'pH'),
        (MEASURE_ET, 'Evapotranspiration'),
        (MEASURE_COLD, 'Cold Hours'),
        (MEASURE_SALT, 'Salt Content'),
        (MEASURE_IRRIGATION, 'Irrigation'),
        (MEASURE_DRAINAGE, 'Drainage'),
        (MEASURE_SPRAYING_IRRIGATION, 'Spraying Irrigation'),
        (MEASURE_SPRAYING_DRAINAGE, 'Spraying Drainage'),
        (MEASURE_IRRIGATION_TIME, 'Irrigation time'),
        (MEASURE_CAMERA, 'Camera'),
        (MEASURE_IRRIGATION_COMMUNITY, 'Irrigation community'),
        (MEASURE_SPRAYING_IRRIGATION_COMMUNITY,
         'Spraying Irrigation community'),
    )

    sensor_type = models.CharField(max_length=32,
                                   choices=MEASURE_CHOICES,
                                   null=False,
                                   blank=False)
    name = models.CharField(max_length=32,
                            blank=True,
                            help_text=_('Human readable name'))
    description = models.TextField(blank=True)
    units = models.CharField(max_length=64, blank=True)
    threshold_min = models.FloatField(blank=True, null=True)
    threshold_max = models.FloatField(blank=True, null=True)
    chart = models.BooleanField(default=True, help_text=_('Chart available?'))
    table = models.BooleanField(default=True, help_text=_('Table available?'))
    filter = models.BooleanField(default=True, help_text=_('Filter available?'))
    color = models.CharField(max_length=7,
                             blank=True,
                             help_text=_('RGB Hex color: #RRGGBB'))

    class Meta:
        verbose_name = "1. Tipos de Sensor"
        verbose_name_plural = "1. Tipos de Sensor"

    def __str__(self):
        return '{}'.format(self.sensor_type)
