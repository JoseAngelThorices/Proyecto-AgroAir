from django.db import models
from django.utils.translation import ugettext_lazy as _

from .place import Place


class Limit(models.Model):
    created_on = models.DateTimeField(auto_now_add=True)
    month = models.IntegerField(blank=False, null=False)
    place = models.ForeignKey(Place, on_delete=models.CASCADE)
    irrigation_limit = models.IntegerField(
        help_text=_('Irrigation limit'),
        blank=False,
    )

    class Meta:
        verbose_name = "E. Límite de riego"
        verbose_name_plural = "E. Limites de riego"

    def __str__(self):
        return '{} {} ({})'.format(self.irrigation_limit, self.month,
                                   self.place.name)
