from django.db import models
from django.utils import timezone
from django.utils.translation import ugettext_lazy as _

from .farmland import Farmland


class Node(models.Model):
    """
    Every farmland has several nodes (group of sensors)
    """
    created_on = models.DateTimeField(auto_now_add=True)
    last_modified = models.DateTimeField(auto_now=True)
    farmland = models.ForeignKey(Farmland,
                                 on_delete=models.CASCADE,
                                 related_name='nodes')
    code = models.CharField(
        max_length=64,
        help_text=_('DynamoDB code. e: 014, 155, 141, 16A, 16B..'))
    name = models.CharField(max_length=64,
                            blank=True,
                            help_text=_('Human readable name'))
    latitude = models.FloatField(blank=True, null=True)
    longitude = models.FloatField(blank=True, null=True)
    weather_station = models.BooleanField(default=False,
                                          help_text=_('Is a weather station?'))
    active = models.BooleanField(default=True,
                                 help_text=_('Is the node operative?'))
    start = models.DateTimeField(blank=False, null=False)
    end = models.DateTimeField(blank=True, null=True)

    def __str__(self):
        return '{} ({})'.format(self.code, self.farmland.code)

    class Meta:
        verbose_name = "4. Nodo"
        verbose_name_plural = "4. Nodos"
        unique_together = ('farmland', 'code')

    def save(self, *args, **kwargs):
        # Auto-fill latitude and longitude based on zones
        from .sensor import Sensor
        from .zone import Zone
        from .group import Group

        zones = Zone.objects.filter(farmland=self.farmland)
        if len(zones) == 1:
            self.longitude = zones[0].longitude1
            self.latitude = zones[0].latitude1

        # Adjust end date based on active status
        if self.active:
            self.end = None  # Set end to None when node is active
        else:
            if not self.end:  # Set end to current date only if it's not already set
                self.end = timezone.now()

        super().save(*args, **kwargs)

        # Auto-assign node to groups if necessary
        groups = Group.objects.filter(zone__farmland=self.farmland)
        if len(groups) == 1:
            groups[0].nodes.add(self)

        # Automatically create sensors based on node code
        sensors = Sensor.objects.filter(node=self)
        if len(sensors) == 0:
            self._create_sensors()

    def _create_sensors(self):
        # Logic for sensor creation based on node code
        if self.code[0] in ('c', 'C'):
            self._create_irrigation_sensors()
        elif self.code[0] in ('l', 'L'):
            self._create_drainage_sensors()
        elif self.code[0] in ('h', 'H'):
            self._create_humidity_sensors()
        elif self.code[0] == 'S':
            self._create_community_irrigation_sensors()

    # Helper methods for creating specific sensor types
    def _create_irrigation_sensors(self):
        from .sensor import Sensor
        from .sensor_type import SensorType
        Sensor.objects.bulk_create([
            Sensor(name=self.code, node=self, order=4, code='Volumen_m3',
                   sensor_type=SensorType.objects.filter(sensor_type='irrigation')[0]),
            Sensor(name=self.code, node=self, order=1, code='Volumen_m3',
                   sensor_type=SensorType.objects.filter(sensor_type='spraying-irrigation')[0])
        ])

    def _create_drainage_sensors(self):
        from .sensor import Sensor
        from .sensor_type import SensorType
        Sensor.objects.bulk_create([
            Sensor(name=self.code, node=self, order=8, code='Vol_drenaje',
                   sensor_type=SensorType.objects.filter(sensor_type='drainage')[0]),
            Sensor(name=self.code, node=self, order=9, code='Vol_drenaje',
                   sensor_type=SensorType.objects.filter(sensor_type='spraying-drainage')[0]),
            Sensor(name=self.code, node=self, order=5, code='Tiempo_riego_min',
                   sensor_type=SensorType.objects.filter(sensor_type='irrigation-time')[0]),
            Sensor(name=self.code, node=self, order=6, code='ce_mV',
                   sensor_type=SensorType.objects.filter(sensor_type='conductivity_drainage')[0]),
            Sensor(name=self.code, node=self, order=7, code='conductivity_0',
                   sensor_type=SensorType.objects.filter(sensor_type='conductivity_drainage')[0])
        ])

    def _create_humidity_sensors(self):
        from .sensor import Sensor
        from .sensor_type import SensorType
        Sensor.objects.bulk_create([
            Sensor(name='10cm ' + self.code, node=self, order=2, code='humidity_0',
                   sensor_type=SensorType.objects.filter(sensor_type='humidity')[0]),
            Sensor(name='30cm ' + self.code, node=self, order=3, code='humidity',
                   sensor_type=SensorType.objects.filter(sensor_type='humidity')[0])
        ])

    def _create_community_irrigation_sensors(self):
        from .sensor import Sensor
        from .sensor_type import SensorType
        Sensor.objects.bulk_create([
            Sensor(name=self.code, node=self, order=4, code='volumen',
                   sensor_type=SensorType.objects.filter(sensor_type='irrigation-community')[0]),
            Sensor(name=self.code, node=self, order=1, code='superficie',
                   sensor_type=SensorType.objects.filter(sensor_type='spraying-irrigation-community')[0])
        ])
