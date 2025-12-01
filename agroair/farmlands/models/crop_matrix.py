from django.db import models
from django.utils.translation import ugettext_lazy as _


class CropMatrix(models.Model):
    Juliano = models.IntegerField(help_text=_('Julian day 1-365'),
                                  blank=False,
                                  null=False)
    cov_min = models.FloatField(blank=False, null=False, default=0.0)
    cov_2_5 = models.FloatField(blank=False, null=False, default=0.0)
    cov_med = models.FloatField(blank=False, null=False, default=0.0)
    cov_4_5 = models.FloatField(blank=False, null=False, default=0.0)
    cov_max = models.FloatField(blank=False, null=False, default=0.0)

    class Meta:
        verbose_name = "E. Matriz de cultivo"
        verbose_name_plural = "E. Matriz de cultivo"

    def __str__(self):
        return '{}'.format(self.Juliano)

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        check_numbers_of_elements = len(CropMatrix.objects.filter())
        if check_numbers_of_elements == 1:
            for i in range(0, 365):
                aux = CropMatrix(
                    Juliano=i + 1,
                    cov_min=0.0,
                    cov_2_5=0.0,
                    cov_med=0.0,
                    cov_4_5=0.0,
                    cov_max=0.0,
                )
                aux.save()
