from django.db import models
from django.utils.translation import ugettext_lazy as _


class EfficiencyMatrix(models.Model):
    Juliano = models.IntegerField(help_text=_('Julian day 1-365'),
                                  blank=False,
                                  null=False)
    ie_min = models.FloatField(blank=False, null=False, default=0.0)
    ie_2_5 = models.FloatField(blank=False, null=False, default=0.0)
    ie_med = models.FloatField(blank=False, null=False, default=0.0)
    ie_4_5 = models.FloatField(blank=False, null=False, default=0.0)
    ie_max = models.FloatField(blank=False, null=False, default=0.0)

    class Meta:
        verbose_name = "E. Matriz de eficiencia"
        verbose_name_plural = "E. Matriz de eficiencia"

    def __str__(self):
        return '{}'.format(self.Juliano)

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        check_numbers_of_elements = len(EfficiencyMatrix.objects.filter())
        if check_numbers_of_elements == 1:
            for i in range(0, 365):
                aux = EfficiencyMatrix(
                    Juliano=i + 1,
                    ie_min=0.0,
                    ie_2_5=0.0,
                    ie_med=0.0,
                    ie_4_5=0.0,
                    ie_max=0.0,
                )
                aux.save()
