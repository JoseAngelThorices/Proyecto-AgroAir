from django.db import models
from django.utils.translation import ugettext_lazy as _


class Gateway(models.Model):
    """
    Every node report to TTN though a gateway
    """
    created_on = models.DateTimeField(auto_now_add=True)
    last_modified = models.DateTimeField(auto_now=True)
    code = models.CharField(
        max_length=64,
        help_text=_('TTN code. e: 014, 155, 141, 16A, 16B..'),
        unique=True,
    )
    name = models.CharField(max_length=64,
                            blank=True,
                            help_text=_('Human readable name'))
    latitude = models.FloatField(blank=True, null=True)
    longitude = models.FloatField(blank=True, null=True)
    active = models.BooleanField(default=True,
                                 help_text=_('Is the node operative?'))

    def __str__(self):
        return self.code

    class Meta:
        verbose_name = "6. Gateway"
        verbose_name_plural = "6. Gateway"
