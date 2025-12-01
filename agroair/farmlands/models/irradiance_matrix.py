from django.db import models


class IrradianceMatrix(models.Model):
    month = models.IntegerField(blank=False, null=False)
    enable = models.FloatField(blank=False, null=False, default=0.0)
    disable = models.FloatField(blank=False, null=False, default=0.0)

    class Meta:
        verbose_name = "E. Matriz de radiación"
        verbose_name_plural = "E. Matriz de radiación"

    def __str__(self):
        return '{}'.format(self.month)

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        check_numbers_of_elements = len(IrradianceMatrix.objects.filter())
        if check_numbers_of_elements is 1:
            for i in range(0, 12):
                aux = IrradianceMatrix(
                    month=i + 1,
                    enable=0.0,
                    disable=0.0,
                )
                aux.save()
