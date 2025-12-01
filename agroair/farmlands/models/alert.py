from django.db import models
from django.utils.translation import ugettext_lazy as _

from .zone import Zone


class Alerts(models.Model):
    fecha = models.DateTimeField(auto_now_add=True)
    zona = models.ForeignKey(Zone,
                             on_delete=models.CASCADE,
                             blank=True,
                             null=True)
    interna = models.BooleanField(
        default=True,
        help_text=_('Indica si la alerta es para Administradores de Agroair'))
    error = models.IntegerField(blank=False, null=False, default=0)
    descripcion = models.CharField(max_length=128,
                                   blank=False,
                                   null=False,
                                   default=" ")
    prioridad = models.IntegerField(blank=False, null=False, default=0)
    revisada = models.BooleanField(
        default=False, help_text=_('Indica si la alerta ha sido revisada'))

    class Meta:
        verbose_name = "D. Dato de alertas"
        verbose_name_plural = "D. Datos de alertas"

    def __str__(self):
        return '{} ({})'.format(self.error, self.fecha)
