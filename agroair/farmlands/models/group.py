from django.db import models
from django.utils.translation import ugettext_lazy as _

from .node import Node
from .zone import Zone


class Group(models.Model):
    """

    """
    MEASURE_GROUP_SOIL = 'Soil'
    MEASURE_GROUP_PLANT = 'Plant'
    MEASURE_GROUP_METEO = 'Meteo'
    MEASURE_GROUP_DISTRIBUTION_NETWORK = 'Distribution Network',
    MEASURE_GROUP_UNIVERSAL = 'Universal'
    MEASURE_GROUP_CHOICES = ((MEASURE_GROUP_SOIL,
                              'Soil'), (MEASURE_GROUP_PLANT, 'Plant'),
                             (MEASURE_GROUP_METEO,
                              'Meteo'), (MEASURE_GROUP_UNIVERSAL, 'Universal'))

    code = models.CharField(max_length=64,
                            unique=True,
                            help_text=_('DynamoDB name. i.e.: Valdeojo, etc.'))
    created_on = models.DateTimeField(auto_now_add=True)
    last_modified = models.DateTimeField(auto_now=True)
    type = models.CharField(max_length=32,
                            choices=MEASURE_GROUP_CHOICES,
                            null=True,
                            default='Universal')
    zone = models.ForeignKey(Zone, on_delete=models.CASCADE)
    nodes = models.ManyToManyField(Node)

    def __str__(self):
        return self.type

    class Meta:
        verbose_name = "Grupo de la Zona"
        verbose_name_plural = "Grupos de la Zona"
