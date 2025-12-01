from django.db import models
from django.utils.translation import ugettext_lazy as _


class Place(models.Model):
    API_SOURCE_JDA = 'JDA'
    API_SOURCE_CHOICES = ((API_SOURCE_JDA, 'Junta de Andalucia'),)

    created_on = models.DateTimeField(auto_now_add=True)
    name = models.CharField(max_length=64,
                            blank=True,
                            help_text=_('Human readable name'))
    code = models.CharField(max_length=64,
                            unique=True,
                            help_text=_('DynamoDB name. i.e.: Valdeojo, etc.'))
    atmosphere_source = models.CharField(max_length=32,
                                         choices=API_SOURCE_CHOICES,
                                         null=True,
                                         blank=False)
    province = models.IntegerField(help_text=_('province'),
                                   blank=False,
                                   null=False)
    aemet_code = models.IntegerField(help_text=_('aemet code'),
                                     blank=False,
                                     null=False)
    station = models.IntegerField(help_text=_('station'),
                                  blank=False,
                                  null=False)
    lat = models.FloatField(help_text=_('latitude'),
                            blank=False,
                            null=False,
                            default=0.0)
    lon = models.FloatField(help_text=_('longitude'),
                            blank=False,
                            null=False,
                            default=0.0)

    class Meta:
        verbose_name = "5. Lugar"
        verbose_name_plural = "5. Lugares"

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        if self.atmosphere_source:
            from .atmosphere import Atmosphere
            check_static_atmosphere = len(
                Atmosphere.objects.filter(place__code=self.code)
            )
            if check_static_atmosphere == 0:
                for i in range(365):
                    aux = Atmosphere(place=self, julian_day=i + 1, rso=0.0)
                    aux.save()
