from django.db import models
from django.utils.translation import ugettext_lazy as _

from .place import Place


class Atmosphere(models.Model):
    created_on = models.DateTimeField(auto_now_add=True)
    place = models.ForeignKey(Place,
                              on_delete=models.CASCADE,
                              related_name='places')
    julian_day = models.IntegerField(help_text=_('Julian day 1-365'),
                                     blank=False,
                                     null=False)
    rso = models.FloatField(help_text=_('RSO value'), blank=False, null=False)

    class Meta:
        verbose_name = "E. Dato Atmosfera"
        verbose_name_plural = "E. Datos Atmosfera"

    def __str__(self):
        return '{} ({})'.format(self.julian_day, self.place.code)
