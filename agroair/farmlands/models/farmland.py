from django.conf import settings
from django.db import models
from django.utils.translation import ugettext_lazy as _

from .place import Place


class Farmland(models.Model):
    """
    Each Farmland is an area of cultivable land where sensors are installed
    """

    created_on = models.DateTimeField(auto_now_add=True)
    last_modified = models.DateTimeField(auto_now=True)
    code = models.CharField(max_length=64,
                            unique=True,
                            help_text=_('DynamoDB name. i.e.: Valdeojo, etc.'))
    name = models.CharField(max_length=64,
                            blank=True,
                            help_text=_('Human readable name'))
    description = models.TextField(blank=True)
    users = models.ManyToManyField(
        settings.AUTH_USER_MODEL,
        verbose_name=_('Users allowed to see this Farmland'),
        related_name='farmlands')
    frequency = models.SmallIntegerField(
        default=10, help_text=_('Frequency to resample data (in minutes)'))
    salt_temperature = models.FloatField(
        default=15.0,
        help_text=_('Default temperature for salt content calculation'))
    cold_hour_threshold = models.FloatField(
        default=7.0,
        help_text=_('Threshold temperature to calculate cold_hours'))
    photo = models.ImageField(upload_to='farmlands', blank=True)
    premium = models.BooleanField(default=True,
                                  help_text=_('Is the farmland premium?'))
    sms = models.BooleanField(default=False,
                              help_text=_('has the sms feature?'))
    satellite = models.BooleanField(default=False,
                                    help_text=_('has the satellite feature?'))
    place = models.ForeignKey(Place, on_delete=models.SET_NULL, related_name='farmlands', null=True, blank=True)
    can_select_dates = models.BooleanField(default=False,
                                           help_text=_('Can selected dates?'))

    def __str__(self):
        return self.code

    class Meta:
        verbose_name = "2. Finca"
        verbose_name_plural = "2. Fincas"
