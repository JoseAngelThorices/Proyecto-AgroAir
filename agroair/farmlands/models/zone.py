from django.db import models
from django.utils.translation import ugettext_lazy as _

from .farmland import Farmland


class Zone(models.Model):
    """
    Every farmland has measuring zones
    """
    code = models.CharField(max_length=64,
                            unique=True,
                            help_text=_('DynamoDB name. i.e.: Valdeojo, etc.'))
    created_on = models.DateTimeField(auto_now_add=True)
    last_modified = models.DateTimeField(auto_now=True)
    farmland = models.ForeignKey(Farmland, on_delete=models.CASCADE)
    name = models.CharField(max_length=64,
                            blank=True,
                            help_text=_('Human readable name'))
    latitude1 = models.FloatField(blank=False, null=False)
    longitude1 = models.FloatField(blank=False, null=False)
    latitude2 = models.FloatField(blank=False, null=False)
    longitude2 = models.FloatField(blank=False, null=False)
    latitude3 = models.FloatField(blank=False, null=False)
    longitude3 = models.FloatField(blank=False, null=False)
    latitude4 = models.FloatField(blank=False, null=False)
    longitude4 = models.FloatField(blank=False, null=False)
    satellite_coords = models.TextField(
        default="", help_text=_('-6.906669,37.213293,-4.773989,37.886078'))
    lomo_length = models.FloatField(blank=False, null=False, default=0.0)
    effective_width = models.FloatField(blank=False, null=False, default=0.0)
    flow_a = models.FloatField(blank=False,
                               null=False,
                               help_text=_('l/h/m'),
                               default=0.0)
    flow_b = models.FloatField(blank=False,
                               null=False,
                               help_text=_('l/h/lomo'),
                               default=0.0,
                               editable=False)
    effective_area_irrigation = models.FloatField(blank=False,
                                                  null=False,
                                                  default=0.0,
                                                  editable=False)
    effective_area_drainage = models.FloatField(blank=False,
                                                null=False,
                                                default=0.0)
    h10 = models.FloatField(blank=False, null=False, default=0.0)
    h30 = models.FloatField(blank=False, null=False, default=0.0)
    z = models.FloatField(blank=False, null=False, default=0.0)
    kr = models.FloatField(blank=False, null=False, default=0.0)
    tau = models.FloatField(blank=False, null=False, default=0.0)
    exterior = models.IntegerField(blank=False, null=False, default=0)
    mode = models.IntegerField(blank=False, null=False, default=1)
    mode_coverage = models.IntegerField(blank=False, null=False, default=1)
    mode_irrigation_efficiency = models.IntegerField(blank=False,
                                                     null=False,
                                                     default=1)
    community_area = models.FloatField(blank=False, null=False, default=0.0)
    total_droppers= models.IntegerField(blank=False, null=True, default=0,
                                       verbose_name=_('Total goteros por cinta'))
    unit_droppers = models.IntegerField(blank=False, null=True, default=0,
                                       verbose_name=_('Goteros en sistema de drenaje por cinta'))
    irrigation_tapes_number = models.IntegerField(blank=False, null=True, default=0,
                                       verbose_name=_('Números de cinta por linea de cultivo'))
    max_drainage = models.FloatField(blank=False, null=True, default=0.0)
    idMapa = models.IntegerField(blank=False, null=False, default=1, 
                                help_text=_('ID personalizable para mostrar en el mapa'))
    class Meta:
        verbose_name = "3. Zona"
        verbose_name_plural = "3. Zonas"

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        from .group import Group
        
        # Calcular campos automáticamente
        self.effective_area_irrigation = self.lomo_length * self.effective_width
        self.flow_b = self.lomo_length * self.flow_a
        
        super().save(*args, **kwargs)
        print("HELLO ZONE")
        groups = Group.objects.filter(zone=self)
        print(groups)
        if len(groups) == 0:
            aux = Group(code="universal_" + self.name, zone=self)
            aux.save()
