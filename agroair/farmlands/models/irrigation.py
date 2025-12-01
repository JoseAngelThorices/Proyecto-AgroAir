from django.db import models
from django.utils.translation import ugettext_lazy as _

from .zone import Zone


class Irrigation(models.Model):
    zone = models.ForeignKey(Zone, on_delete=models.CASCADE)
    Fecha = models.DateTimeField(blank=False, null=False)
    Juliano = models.IntegerField(help_text=_('Julian day 1-365'),
                                  blank=False,
                                  null=False)
    Tmax_ext = models.FloatField(blank=False, null=False, default=0.0)
    Tmin_ext = models.FloatField(blank=False, null=False, default=0.0)
    HRmax_ext = models.FloatField(blank=False, null=False, default=0.0)
    HRmin_ext = models.FloatField(blank=False, null=False, default=0.0)
    Ecielo = models.FloatField(blank=False, null=False, default=0.0)
    Rso = models.FloatField(blank=False, null=False, default=0.0)
    Nubosidad = models.FloatField(blank=False, null=False, default=0.0)
    Tmed_ext = models.FloatField(blank=False, null=False, default=0.0)
    HRmed_ext = models.FloatField(blank=False, null=False, default=0.0)
    Ra = models.FloatField(blank=False, null=False, default=0.0)
    Rs_ext = models.FloatField(blank=False, null=False, default=0.0)
    Tmax_int = models.FloatField(blank=False, null=False, default=0.0)
    Tmin_int = models.FloatField(blank=False, null=False, default=0.0)
    HRmax_int = models.FloatField(blank=False, null=False, default=0.0)
    HRmin_int = models.FloatField(blank=False, null=False, default=0.0)
    Tmed_int = models.FloatField(blank=False, null=False, default=0.0)
    HRmed_int = models.FloatField(blank=False, null=False, default=0.0)
    Rso_int_Despejado = models.FloatField(blank=False, null=False, default=0.0)
    Rs_int_AEMET = models.FloatField(blank=False, null=False, default=0.0)
    ETo_Ext_AEMET = models.FloatField(blank=False, null=False, default=0.0)
    ETo_Ext_Despejado = models.FloatField(blank=False, null=False, default=0.0)
    Delta = models.FloatField(blank=False, null=False, default=0.0)
    W = models.FloatField(blank=False, null=False, default=0.0)
    c = models.FloatField(blank=False, null=False, default=0.0)
    c_W_Rs_int = models.FloatField(blank=False, null=False, default=0.0)
    c_W_Rso_int = models.FloatField(blank=False, null=False, default=0.0)
    ETo_inv1_AEMET = models.FloatField(blank=False, null=False, default=0.0)
    ETo_inv1_Despejado = models.FloatField(blank=False,
                                           null=False,
                                           default=0.0)
    ETo_inv2_AEMET = models.FloatField(blank=False, null=False, default=0.0)
    ETo_inv2_Despejado = models.FloatField(blank=False,
                                           null=False,
                                           default=0.0)
    ETo_Int_AEMET = models.FloatField(blank=False, null=False, default=0.0)
    ETo_Int_Despejado = models.FloatField(blank=False, null=False, default=0.0)
    crop_coefficient = models.FloatField(blank=False, null=False, default=0.0)
    irrigation_efficiency = models.FloatField(blank=False,
                                              null=False,
                                              default=0.0)
    ETc_Ext_AEMET = models.FloatField(blank=False, null=False, default=0.0)
    ETc_Ext_Despejado = models.FloatField(blank=False, null=False, default=0.0)
    ETc_Int_AEMET = models.FloatField(blank=False, null=False, default=0.0)
    ETc_Int_Despejado = models.FloatField(blank=False, null=False, default=0.0)
    Riego_Ext_AEMET = models.FloatField(blank=False, null=False, default=0.0)
    Riego_Ext_Despejado = models.FloatField(blank=False,
                                            null=False,
                                            default=0.0)
    Riego_Int_AEMET = models.FloatField(blank=False, null=False, default=0.0)
    Riego_Int_Despejado = models.FloatField(blank=False,
                                            null=False,
                                            default=0.0)
    Qcinta_teorico = models.FloatField(blank=False, null=False, default=0.0)
    Qcinta_real = models.FloatField(blank=False, null=False, default=0.0)
    QTotal_cinta_teorico = models.FloatField(blank=False,
                                             null=False,
                                             default=0.0)
    QTotal_cinta_real = models.FloatField(blank=False, null=False, default=0.0)
    Effective_area_Irrigation = models.FloatField(blank=False,
                                                  null=False,
                                                  default=0.0)
    Vol_Ext_AEMET = models.FloatField(blank=False, null=False, default=0.0)
    Vol_Ext_Despejado = models.FloatField(blank=False, null=False, default=0.0)
    Vol_Int_AEMET = models.FloatField(blank=False, null=False, default=0.0)
    Vol_Int_Despejado = models.FloatField(blank=False, null=False, default=0.0)
    Tiempo_Ext_AEMET = models.IntegerField(blank=False, null=False, default=0)
    Tiempo_Ext_Despejado = models.IntegerField(blank=False,
                                               null=False,
                                               default=0)
    Tiempo_Int_AEMET = models.IntegerField(blank=False, null=False, default=0)
    Tiempo_Int_Despejado = models.IntegerField(blank=False,
                                               null=False,
                                               default=0)
    Tiempo_Int_AEMET_Matrix = models.IntegerField(blank=False,
                                                  null=False,
                                                  default=0)
    Tiempo_Int_Despejado_Matrix = models.IntegerField(blank=False,
                                                      null=False,
                                                      default=0)
    Tiempo_Ext_AEMET_Final = models.CharField(max_length=64,
                                              blank=False,
                                              null=False,
                                              default=" ")
    Tiempo_Ext_Despejado_Final = models.CharField(max_length=64,
                                                  blank=False,
                                                  null=False,
                                                  default=" ")
    Tiempo_Int_AEMET_Final = models.CharField(max_length=64,
                                              blank=False,
                                              null=False,
                                              default=" ")
    Tiempo_Int_Despejado_Final = models.CharField(max_length=64,
                                                  blank=False,
                                                  null=False,
                                                  default=" ")
    Error = models.IntegerField(blank=False, null=False, default=0)
    error_codes = models.CharField(max_length=64,
                                   blank=False,
                                   null=False,
                                   default=" ")

    created_on = models.DateTimeField(auto_now_add=True, null=True)
    modified_on = models.DateTimeField(auto_now=True, null=True)

    class Meta:
        verbose_name = "D. Dato de riego"
        verbose_name_plural = "D. Datos de riego"

    def __str__(self):
        return '{} ({})'.format(self.zone.name, self.Fecha)
