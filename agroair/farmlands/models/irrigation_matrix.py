from django.db import models
from django.utils.translation import ugettext_lazy as _


class IrrigationMatrix(models.Model):
    tiempo_riego = models.IntegerField(blank=False, null=False)
    modo1 = models.CharField(max_length=64,
                             blank=False,
                             null=False,
                             help_text=_('Minutos'))
    modo2 = models.CharField(max_length=64,
                             blank=False,
                             null=False,
                             help_text=_('Minutos'))
    modo3 = models.CharField(max_length=64,
                             blank=False,
                             null=False,
                             help_text=_('Minutos'))
    modo4 = models.CharField(max_length=64,
                             blank=False,
                             null=False,
                             help_text=_('Minutos'))

    class Meta:
        verbose_name = "E. Matriz de riego"
        verbose_name_plural = "E. Matriz de riego"

    def __str__(self):
        return '{}'.format(self.tiempo_riego)

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        check_numbers_of_elements = len(IrrigationMatrix.objects.filter())
        if check_numbers_of_elements == 1:
            for i in range(1, 90):
                aux = IrrigationMatrix(tiempo_riego=i + 1,
                                       modo1=" ",
                                       modo2=" ",
                                       modo3=" ",
                                       modo4=" ")
                aux.save()
