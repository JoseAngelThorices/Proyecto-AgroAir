from django.db import models

from .zone import Zone


class Campaign(models.Model):
    created_on = models.DateTimeField(auto_now_add=True)
    zone = models.ForeignKey(Zone, on_delete=models.CASCADE)
    start = models.DateTimeField(blank=False, null=False)
    end = models.DateTimeField(blank=False, null=False)

    class Meta:
        verbose_name = "Campaña de la finca"
        verbose_name_plural = "Campañas de la finca"

    def __str__(self):
        return '{} ({})'.format(self.start, self.zone.code)
