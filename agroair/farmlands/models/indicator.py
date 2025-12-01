from django.db import models
from django.utils.translation import ugettext_lazy as _

from .zone import Zone


class Indicator(models.Model):
    created_on = models.DateTimeField(blank=False, null=False)
    zone = models.ForeignKey(Zone, on_delete=models.CASCADE)
    irrigation_limit_total = models.FloatField(help_text=_('Irrigation limit'),
                                               blank=False,
                                               null=False,
                                               default=4100.0)
    irrigation_limit = models.FloatField(help_text=_('Irrigation limit'),
                                         blank=False,
                                         null=False)
    irrigation_conductivity = models.FloatField(
        help_text=_('Irrigation conductivity'), blank=False, null=False)
    irrigation_time = models.FloatField(help_text=_('Irrigation time'),
                                        blank=False,
                                        null=False)
    irrigation_volume_sensor = models.FloatField(
        help_text=_('Irrigation volume sensor value'), blank=False, null=False)
    irrigation_applied = models.FloatField(
        help_text=_('Irrigation applied value'), blank=False, null=False)
    irrigation_volume_time = models.FloatField(
        help_text=_('Irrigation volume time value'), blank=False, null=False)
    irrigation_teorical = models.FloatField(
        help_text=_('Irrigation teorical value'), blank=False, null=False)
    drainage_volume = models.FloatField(help_text=_('Drainage volume value'),
                                        blank=False,
                                        null=False)
    spraying_drainage = models.FloatField(
        help_text=_('Spraying drainage value'), blank=False, null=False)
    volume_community = models.FloatField(help_text=_('community volume value'),
                                         blank=False,
                                         null=False,
                                         default=0.0)
    spraying_community = models.FloatField(
        help_text=_('community spraying value'),
        blank=False,
        null=False,
        default=0.0)
    irrigation_efficiency = models.FloatField(
        help_text=_('Irrigation Efficiency value'), blank=False, null=False)

    humidity_10 = models.FloatField(help_text=_('Humidity 10cm value'),
                                    blank=False,
                                    null=False)
    humidity_30 = models.FloatField(help_text=_('Humidity 30cm value'),
                                    blank=False,
                                    null=False)
    nap_10 = models.FloatField(help_text=_('NAP 10cm value'),
                               blank=False,
                               null=False)
    nap_30 = models.FloatField(help_text=_('NAP 30cm value'),
                               blank=False,
                               null=False)
    humidity_average = models.FloatField(help_text=_('Humidity average value'),
                                         blank=False,
                                         null=False)
    temperature = models.FloatField(help_text=_('Temperature value'),
                                    blank=False,
                                    null=False)

    coverage = models.FloatField(help_text=_('Coverage value'),
                                 blank=False,
                                 null=False)
    crop_coefficient = models.FloatField(help_text=_('Crop coefficient value'),
                                         blank=False,
                                         null=False)
    coverage_max = models.FloatField(help_text=_('Coverage maximum value'),
                                     blank=False,
                                     null=False)
    coverage_min = models.FloatField(help_text=_('Coverage minimum value'),
                                     blank=False,
                                     null=False)
    coverage_average = models.FloatField(help_text=_('Coverage average value'),
                                         blank=False,
                                         null=False)
    kc_real = models.FloatField(help_text=_('kc real value'),
                                blank=False,
                                null=False)

    eto = models.FloatField(help_text=_('ETo value'), blank=False, null=False)
    eto_AEMET = models.FloatField(help_text=_('ETo AEMET value'),
                                  blank=False,
                                  null=False)

    nitrogen_irrigation = models.FloatField(
        help_text=_('Nitrogen irrigation value'), blank=False, null=False)
    nitrogen_drainage = models.FloatField(
        help_text=_('Nitrogen drainage value'), blank=False, null=False)
    potassium_irrigation = models.FloatField(
        help_text=_('Potassium irrigation value'), blank=False, null=False)
    potassium_drainage = models.FloatField(
        help_text=_('Potassium drainage value'), blank=False, null=False)

    # Indicators

    ETc_RIA_daily = models.FloatField(help_text=_('ETc_RIA value'),
                                      blank=False,
                                      null=False)
    ETc_Lisimetro_daily = models.FloatField(
        help_text=_('ETc_Lisimetro  value'), blank=False, null=False)
    ETc_AEMET_daily = models.FloatField(help_text=_('ETc_AEMET  value'),
                                        blank=False,
                                        null=False)
    irrigation_applied_recommended_daily = models.FloatField(
        help_text=_('Irrigation applied recommended value'),
        blank=False,
        null=False)
    spraying_drainage_RIA_daily = models.FloatField(
        help_text=_('Spraying drainage RIA value'), blank=False, null=False)
    irrigation_efficiency_daily = models.FloatField(
        help_text=_('Irrigation Efficiency daily value'),
        blank=False,
        null=False)
    irrigation_efficiency_AEMET_daily = models.FloatField(
        help_text=_('Irrigation Efficiency AEMET daily value'),
        blank=False,
        null=False)
    lost_water_RIA_daily = models.FloatField(
        help_text=_('Lost Water RIA daily value'), blank=False, null=False)
    real_flow_daily = models.FloatField(help_text=_('Real Flow daily value'),
                                        blank=False,
                                        null=False)
    supply_reliability_daily = models.FloatField(
        help_text=_('Supply reliability daily value'), blank=False, null=False)
    n_irrigation_daily = models.FloatField(
        help_text=_('N Irrigation daily value'), blank=False, null=False)
    n_lost_daily = models.FloatField(help_text=_('N Lost daily value'),
                                     blank=False,
                                     null=False)
    n_cultivation_daily = models.FloatField(
        help_text=_('N Cultivation daily value'), blank=False, null=False)
    n_efficiency_total = models.FloatField(
        help_text=_('N Efficiency total value'), blank=False, null=False)
    k_irrigation_daily = models.FloatField(
        help_text=_('K Irrigation daily value'), blank=False, null=False)
    k_lost_daily = models.FloatField(help_text=_('K Lost daily value'),
                                     blank=False,
                                     null=False)
    k_cultivation_daily = models.FloatField(
        help_text=_('K Cultivation daily value'), blank=False, null=False)
    k_efficiency_total = models.FloatField(
        help_text=_('K Efficiency total value'), blank=False, null=False)
    error = models.IntegerField(blank=False, null=False, default=0)
    error_codes = models.CharField(max_length=64,
                                   blank=False,
                                   null=False,
                                   default=" ")

    class Meta:
        verbose_name = "D. Dato de indicadores"
        verbose_name_plural = "D. Datos de indicadores"

    def __str__(self):
        return '{} ({})'.format(self.zone.name, self.created_on)

    def save(self, *args, **kwargs):
        if (self.zone.farmland.premium):
            if (self.irrigation_volume_sensor > 0
                    and self.zone.effective_area_irrigation):
                self.irrigation_applied = (
                                                  self.irrigation_volume_sensor /
                                                  self.zone.effective_area_irrigation) * 10
                self.irrigation_applied = round(self.irrigation_applied, 2)
        self.irrigation_volume_time = self.irrigation_time * self.zone.flow_b / 60
        if self.zone.effective_area_irrigation != 0:
            self.irrigation_teorical = self.irrigation_volume_time * 10 / self.zone.effective_area_irrigation
        self.humidity_average = (self.humidity_10 * self.zone.h10 +
                                 self.humidity_30 * self.zone.h30)

        if ((0.0111 * self.coverage) + 0.0402) < 0.15:
            self.kc_real = 0.15
        else:
            self.kc_real = ((0.0111 * self.coverage) + 0.0402)

        self.crop_coefficient = self.kc_real

        self.ETc_RIA_daily = self.eto * self.kc_real
        self.ETc_Lisimetro_daily = self.irrigation_applied - self.spraying_drainage
        self.ETc_AEMET_daily = self.eto_AEMET * self.crop_coefficient

        if (self.irrigation_efficiency > 0):
            self.irrigation_applied_recommended_daily = self.ETc_AEMET_daily / (
                    self.irrigation_efficiency / 100)

        self.spraying_drainage_RIA_daily_value = self.irrigation_applied - self.ETc_RIA_daily
        if (self.spraying_drainage_RIA_daily_value) < 0:
            self.spraying_drainage_RIA_daily = 0
        else:
            self.spraying_drainage_RIA_daily = self.spraying_drainage_RIA_daily_value

        if self.irrigation_applied > 0:
            self.irrigation_efficiency_daily_value = (100 *
                                                      self.ETc_RIA_daily /
                                                      self.irrigation_applied)
            if (self.irrigation_efficiency_daily_value > 100):
                self.irrigation_efficiency_daily = 100
            else:
                self.irrigation_efficiency_daily = self.irrigation_efficiency_daily_value

        if self.irrigation_applied_recommended_daily > 0:
            self.irrigation_efficiency_AEMET_daily_value = (
                    100 * self.ETc_AEMET_daily /
                    self.irrigation_applied_recommended_daily)
            if (self.irrigation_efficiency_AEMET_daily_value > 100):
                self.irrigation_efficiency_AEMET_daily = 100
            else:
                self.irrigation_efficiency_AEMET_daily = self.irrigation_efficiency_AEMET_daily_value

        self.lost_water_RIA_daily = 100 - self.irrigation_efficiency_daily
        if self.irrigation_time > 0:
            self.real_flow_daily = 6 * self.irrigation_applied * self.zone.effective_width / self.irrigation_time

        if self.real_flow_daily > 0:
            if self.zone.flow_a > 0:
                self.supply_reliability_daily = 100 * (
                        (self.real_flow_daily - self.zone.flow_a) /
                        self.zone.flow_a)
            else:
                self.supply_reliability_daily = 0
        else:
            self.supply_reliability_daily = 0

        self.n_irrigation_daily = self.nitrogen_irrigation * self.irrigation_applied
        self.n_lost_daily = self.nitrogen_drainage * self.spraying_drainage_RIA_daily
        self.n_cultivation_daily = self.n_irrigation_daily - self.n_lost_daily

        if self.n_irrigation_daily > 0:
            if self.n_lost_daily > self.n_irrigation_daily:
                self.n_efficiency_total = 100
            else:
                self.n_efficiency_total = 100 * self.n_lost_daily / self.n_irrigation_daily
        else:
            self.n_efficiency_total = 0

        self.k_irrigation_daily = self.potassium_irrigation * self.irrigation_applied
        self.k_lost_daily = self.potassium_drainage * self.spraying_drainage_RIA_daily
        self.k_cultivation_daily = self.k_irrigation_daily - self.k_lost_daily

        if self.k_irrigation_daily > 0:
            if self.k_lost_daily > self.k_irrigation_daily:
                self.k_efficiency_total = 100
            else:
                self.k_efficiency_total = 100 * self.k_lost_daily / self.k_irrigation_daily
        else:
            self.k_efficiency_total = 0

        super().save(*args, **kwargs)
