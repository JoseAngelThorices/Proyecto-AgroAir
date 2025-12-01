from django.db import models

from .place import Place


class Irradiance(models.Model):
    place = models.ForeignKey(Place, on_delete=models.CASCADE)
    Fecha = models.DateTimeField(blank=False, null=False)
    despejado_hora_0 = models.FloatField(blank=False, null=False, default=0.0)
    nublado_hora_0 = models.FloatField(blank=False, null=False, default=0.0)
    despejado_hora_1 = models.FloatField(blank=False, null=False, default=0.0)
    nublado_hora_1 = models.FloatField(blank=False, null=False, default=0.0)
    despejado_hora_2 = models.FloatField(blank=False, null=False, default=0.0)
    nublado_hora_2 = models.FloatField(blank=False, null=False, default=0.0)
    despejado_hora_3 = models.FloatField(blank=False, null=False, default=0.0)
    nublado_hora_3 = models.FloatField(blank=False, null=False, default=0.0)
    despejado_hora_4 = models.FloatField(blank=False, null=False, default=0.0)
    nublado_hora_4 = models.FloatField(blank=False, null=False, default=0.0)
    despejado_hora_5 = models.FloatField(blank=False, null=False, default=0.0)
    nublado_hora_5 = models.FloatField(blank=False, null=False, default=0.0)
    despejado_hora_6 = models.FloatField(blank=False, null=False, default=0.0)
    nublado_hora_6 = models.FloatField(blank=False, null=False, default=0.0)
    despejado_hora_7 = models.FloatField(blank=False, null=False, default=0.0)
    nublado_hora_7 = models.FloatField(blank=False, null=False, default=0.0)
    despejado_hora_8 = models.FloatField(blank=False, null=False, default=0.0)
    nublado_hora_8 = models.FloatField(blank=False, null=False, default=0.0)
    despejado_hora_9 = models.FloatField(blank=False, null=False, default=0.0)
    nublado_hora_9 = models.FloatField(blank=False, null=False, default=0.0)
    despejado_hora_10 = models.FloatField(blank=False, null=False, default=0.0)
    nublado_hora_10 = models.FloatField(blank=False, null=False, default=0.0)
    despejado_hora_11 = models.FloatField(blank=False, null=False, default=0.0)
    nublado_hora_11 = models.FloatField(blank=False, null=False, default=0.0)
    despejado_hora_12 = models.FloatField(blank=False, null=False, default=0.0)
    nublado_hora_12 = models.FloatField(blank=False, null=False, default=0.0)
    despejado_hora_13 = models.FloatField(blank=False, null=False, default=0.0)
    nublado_hora_13 = models.FloatField(blank=False, null=False, default=0.0)
    despejado_hora_14 = models.FloatField(blank=False, null=False, default=0.0)
    nublado_hora_14 = models.FloatField(blank=False, null=False, default=0.0)
    despejado_hora_15 = models.FloatField(blank=False, null=False, default=0.0)
    nublado_hora_15 = models.FloatField(blank=False, null=False, default=0.0)
    despejado_hora_16 = models.FloatField(blank=False, null=False, default=0.0)
    nublado_hora_16 = models.FloatField(blank=False, null=False, default=0.0)
    despejado_hora_17 = models.FloatField(blank=False, null=False, default=0.0)
    nublado_hora_17 = models.FloatField(blank=False, null=False, default=0.0)
    despejado_hora_18 = models.FloatField(blank=False, null=False, default=0.0)
    nublado_hora_18 = models.FloatField(blank=False, null=False, default=0.0)
    despejado_hora_19 = models.FloatField(blank=False, null=False, default=0.0)
    nublado_hora_19 = models.FloatField(blank=False, null=False, default=0.0)
    despejado_hora_20 = models.FloatField(blank=False, null=False, default=0.0)
    nublado_hora_20 = models.FloatField(blank=False, null=False, default=0.0)
    despejado_hora_21 = models.FloatField(blank=False, null=False, default=0.0)
    nublado_hora_21 = models.FloatField(blank=False, null=False, default=0.0)
    despejado_hora_22 = models.FloatField(blank=False, null=False, default=0.0)
    nublado_hora_22 = models.FloatField(blank=False, null=False, default=0.0)
    despejado_hora_23 = models.FloatField(blank=False, null=False, default=0.0)
    nublado_hora_23 = models.FloatField(blank=False, null=False, default=0.0)
    Error = models.IntegerField(blank=False, null=False, default=0)
    error_codes = models.CharField(max_length=64,
                                   blank=False,
                                   null=False,
                                   default=" ")

    class Meta:
        verbose_name = "D. Dato de radiación"
        verbose_name_plural = "D. Datos de radiación"

    def __str__(self):
        return '{} ({})'.format(self.place.name, self.Fecha)
