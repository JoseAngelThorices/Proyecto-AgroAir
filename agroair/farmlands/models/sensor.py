from django.db import models
from django.utils.translation import ugettext_lazy as _

from .node import Node
from .sensor_type import SensorType


class Sensor(models.Model):
    """
    Installed sensors in nodes to measure humidity, temperature, conductivity...
    Could be real or calculated ones
    """
    created_on = models.DateTimeField(auto_now_add=True)
    last_modified = models.DateTimeField(auto_now=True)
    name = models.CharField(max_length=32,
                            blank=True,
                            help_text=_('Human readable name'))
    node = models.ForeignKey(Node,
                             on_delete=models.CASCADE,
                             related_name='sensors')
    code = models.CharField(
        max_length=32,
        help_text=_('DynamoDB Payload sensorID: humidity_0, temperature'))
    order = models.IntegerField(blank=False, null=False, default=0)
    active = models.BooleanField(default=True,
                                 help_text=_('If the sensor is enabled'))
    sensor_type = models.ForeignKey(SensorType,
                                    on_delete=models.DO_NOTHING,
                                    related_name='sensors',
                                    null=True)
    threshold_min = models.FloatField(
        blank=True,
        null=True,
        help_text=_('If blank, get SensorType threshold_min'))
    threshold_max = models.FloatField(
        blank=True,
        null=True,
        help_text=_('If blank, get SensorType threshold_max'))
    is_real = models.BooleanField(
        default=True, help_text=_('If the sensor is real or calculated'))

    class Meta:
        verbose_name = "Entrada de datos de un nodo"
        verbose_name_plural = "Entradas de datos de un nodo"

    def __str__(self):
        return '{} ({})'.format(self.sensor_type, self.node)

    @property
    def min_level(self):
        return self.threshold_min if self.threshold_min else self.sensor_type.threshold_min

    @property
    def max_level(self):
        return self.threshold_max if self.threshold_max else self.sensor_type.threshold_max
