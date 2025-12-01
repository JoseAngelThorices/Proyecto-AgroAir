from datetime import timedelta

from django.utils.translation import ugettext_lazy as _
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from ..models import Place, Zone, Indicator, Irrigation
from ..utils import (
    get_data_from_aemet, transformation_aemet,
    interior_variables_aemet, exterior_interior_et0_aemet,
    irrigation_aemet)


class GenerateIrrigationDataController(APIView):
    def get(self, request, *args, **kwargs):
        places = Place.objects.all()
        for place in places:
            data_array = get_data_from_aemet(place)
            for farmland in place.farmlands.all():
                zones = Zone.objects.filter(farmland=farmland)
                for zone in zones:
                    yesterday = data_array[0]['Fecha'] - timedelta(days=2)
                    # print(yesterday)
                    indicators = Indicator.objects.filter(
                        zone=zone, created_on__gte=yesterday)
                    last_forecast_dic = data_array[0]
                    last_forecast_dic['Error'] = 0
                    for forecast_dic in data_array:
                        transformation_aemet(zone, forecast_dic)
                        interior_variables_aemet(zone, forecast_dic)
                        exterior_interior_et0_aemet(zone, forecast_dic)
                        irrigation_aemet(zone, indicators, forecast_dic,
                                         last_forecast_dic)
                        irrigations = Irrigation.objects.filter(
                            zone=zone, Fecha=forecast_dic['Fecha'])
                        last_forecast_dic = forecast_dic
                        print("irrigation", zone, forecast_dic['Fecha'], irrigations)
                        # create_alert(forecast_dic['Error'], True, zone, 1, forecast_dic['error_codes'])
                        if len(irrigations) > 0:
                            irrigations[0].zone = zone
                            irrigations[0].Fecha = forecast_dic['Fecha']
                            irrigations[0].Juliano = forecast_dic['Juliano']
                            irrigations[0].Tmax_ext = forecast_dic['Tmax_ext']
                            irrigations[0].Tmin_ext = forecast_dic['Tmin_ext']
                            irrigations[0].HRmax_ext = forecast_dic[
                                'HRmax_ext']
                            irrigations[0].HRmin_ext = forecast_dic[
                                'HRmin_ext']
                            irrigations[0].Ecielo = forecast_dic['Ecielo']
                            irrigations[0].Rso = forecast_dic['Rso']
                            irrigations[0].Nubosidad = forecast_dic[
                                'Nubosidad']
                            irrigations[0].Tmed_ext = forecast_dic['Tmed_ext']
                            irrigations[0].HRmed_ext = forecast_dic[
                                'HRmed_ext']
                            irrigations[0].Ra = forecast_dic['Ra']
                            irrigations[0].Rs_ext = forecast_dic['Rs_ext']
                            irrigations[0].Tmax_int = forecast_dic['Tmax_int']
                            irrigations[0].Tmin_int = forecast_dic['Tmin_int']
                            irrigations[0].HRmax_int = forecast_dic[
                                'HRmax_int']
                            irrigations[0].HRmin_int = forecast_dic[
                                'HRmin_int']
                            irrigations[0].Tmed_int = forecast_dic['Tmed_int']
                            irrigations[0].HRmed_int = forecast_dic[
                                'HRmed_int']
                            irrigations[0].Rso_int_Despejado = forecast_dic[
                                'Rso_int_Despejado']
                            irrigations[0].Rs_int_AEMET = forecast_dic[
                                'Rs_int_AEMET']
                            irrigations[0].ETo_Ext_AEMET = forecast_dic[
                                'ETo_Ext_AEMET']
                            irrigations[0].ETo_Ext_Despejado = forecast_dic[
                                'ETo_Ext_Despejado']
                            irrigations[0].Delta = forecast_dic['Delta']
                            irrigations[0].W = forecast_dic['W']
                            irrigations[0].c = forecast_dic['c']
                            irrigations[0].c_W_Rs_int = forecast_dic[
                                'c_W_Rs_int']
                            irrigations[0].c_W_Rso_int = forecast_dic[
                                'c_W_Rso_int']
                            irrigations[0].ETo_inv1_AEMET = forecast_dic[
                                'ETo_inv1_AEMET']
                            irrigations[0].ETo_inv1_Despejado = forecast_dic[
                                'ETo_inv1_Despejado']
                            irrigations[0].ETo_inv2_AEMET = forecast_dic[
                                'ETo_inv2_AEMET']
                            irrigations[0].ETo_inv2_Despejado = forecast_dic[
                                'ETo_inv2_Despejado']
                            irrigations[0].ETo_Int_AEMET = forecast_dic[
                                'ETo_Int_AEMET']
                            irrigations[0].ETo_Int_Despejado = forecast_dic[
                                'ETo_Int_Despejado']
                            irrigations[0].crop_coefficient = forecast_dic[
                                'crop_coefficient']
                            irrigations[
                                0].irrigation_efficiency = forecast_dic[
                                'irrigation_efficiency']
                            irrigations[0].ETc_Ext_AEMET = forecast_dic[
                                'ETc_Ext_AEMET']
                            irrigations[0].ETc_Ext_Despejado = forecast_dic[
                                'ETc_Ext_Despejado']
                            irrigations[0].ETc_Int_AEMET = forecast_dic[
                                'ETc_Int_AEMET']
                            irrigations[0].ETc_Int_Despejado = forecast_dic[
                                'ETc_Int_Despejado']
                            irrigations[0].Riego_Ext_AEMET = forecast_dic[
                                'Riego_Ext_AEMET']
                            irrigations[0].Riego_Ext_Despejado = forecast_dic[
                                'Riego_Ext_Despejado']
                            irrigations[0].Riego_Int_AEMET = forecast_dic[
                                'Riego_Int_AEMET']
                            irrigations[0].Riego_Int_Despejado = forecast_dic[
                                'Riego_Int_Despejado']
                            irrigations[0].Qcinta_teorico = forecast_dic[
                                'Qcinta_teorico']
                            irrigations[0].Qcinta_real = forecast_dic[
                                'Qcinta_real']
                            irrigations[0].QTotal_cinta_teorico = forecast_dic[
                                'QTotal_cinta_teorico']
                            irrigations[0].QTotal_cinta_real = forecast_dic[
                                'QTotal_cinta_real']
                            irrigations[
                                0].Effective_area_Irrigation = forecast_dic[
                                'Effective_area_Irrigation']
                            irrigations[0].Vol_Ext_AEMET = forecast_dic[
                                'Vol_Ext_AEMET']
                            irrigations[0].Vol_Ext_Despejado = forecast_dic[
                                'Vol_Ext_Despejado']
                            irrigations[0].Vol_Int_AEMET = forecast_dic[
                                'Vol_Int_AEMET']
                            irrigations[0].Vol_Int_Despejado = forecast_dic[
                                'Vol_Int_Despejado']
                            irrigations[0].Tiempo_Ext_AEMET = forecast_dic[
                                'Tiempo_Ext_AEMET']
                            irrigations[0].Tiempo_Ext_Despejado = forecast_dic[
                                'Tiempo_Ext_Despejado']
                            irrigations[0].Tiempo_Int_AEMET = forecast_dic[
                                'Tiempo_Int_AEMET']
                            irrigations[0].Tiempo_Int_Despejado = forecast_dic[
                                'Tiempo_Int_Despejado']
                            irrigations[
                                0].Tiempo_Int_AEMET_Matrix = forecast_dic[
                                'Tiempo_Int_AEMET_Matrix']
                            irrigations[
                                0].Tiempo_Int_Despejado_Matrix = forecast_dic[
                                'Tiempo_Int_Despejado_Matrix']
                            irrigations[
                                0].Tiempo_Ext_AEMET_Final = forecast_dic[
                                'Tiempo_Ext_AEMET_Final']
                            irrigations[
                                0].Tiempo_Ext_Despejado_Final = forecast_dic[
                                'Tiempo_Ext_Despejado_Final']
                            irrigations[
                                0].Tiempo_Int_AEMET_Final = forecast_dic[
                                'Tiempo_Int_AEMET_Final']
                            irrigations[
                                0].Tiempo_Int_Despejado_Final = forecast_dic[
                                'Tiempo_Int_Despejado_Final'] if 'Tiempo_Int_Despejado_Final' in forecast_dic else 0
                            irrigations[0].Error = forecast_dic['Error']
                            irrigations[0].error_codes = forecast_dic[
                                'error_codes']
                            irrigations[0].save()

                        else:
                            aux = Irrigation(
                                zone=zone,
                                Fecha=forecast_dic['Fecha'],
                                Juliano=forecast_dic['Juliano'],
                                Tmax_ext=forecast_dic['Tmax_ext'],
                                Tmin_ext=forecast_dic['Tmin_ext'],
                                HRmax_ext=forecast_dic['HRmax_ext'],
                                HRmin_ext=forecast_dic['HRmin_ext'],
                                Ecielo=forecast_dic['Ecielo'],
                                Rso=forecast_dic['Rso'],
                                Nubosidad=forecast_dic['Nubosidad'],
                                Tmed_ext=forecast_dic['Tmed_ext'],
                                HRmed_ext=forecast_dic['HRmed_ext'],
                                Ra=forecast_dic['Ra'],
                                Rs_ext=forecast_dic['Rs_ext'],
                                Tmax_int=forecast_dic['Tmax_int'],
                                Tmin_int=forecast_dic['Tmin_int'],
                                HRmax_int=forecast_dic['HRmax_int'],
                                HRmin_int=forecast_dic['HRmin_int'],
                                Tmed_int=forecast_dic['Tmed_int'],
                                HRmed_int=forecast_dic['HRmed_int'],
                                Rso_int_Despejado=forecast_dic[
                                    'Rso_int_Despejado'],
                                Rs_int_AEMET=forecast_dic['Rs_int_AEMET'],
                                ETo_Ext_AEMET=forecast_dic['ETo_Ext_AEMET'],
                                ETo_Ext_Despejado=forecast_dic[
                                    'ETo_Ext_Despejado'],
                                Delta=forecast_dic['Delta'],
                                W=forecast_dic['W'],
                                c=forecast_dic['c'],
                                c_W_Rs_int=forecast_dic['c_W_Rs_int'],
                                c_W_Rso_int=forecast_dic['c_W_Rso_int'],
                                ETo_inv1_AEMET=forecast_dic['ETo_inv1_AEMET'],
                                ETo_inv1_Despejado=forecast_dic[
                                    'ETo_inv1_Despejado'],
                                ETo_inv2_AEMET=forecast_dic['ETo_inv2_AEMET'],
                                ETo_inv2_Despejado=forecast_dic[
                                    'ETo_inv2_Despejado'],
                                ETo_Int_AEMET=forecast_dic['ETo_Int_AEMET'],
                                ETo_Int_Despejado=forecast_dic[
                                    'ETo_Int_Despejado'],
                                crop_coefficient=forecast_dic[
                                    'crop_coefficient'],
                                irrigation_efficiency=forecast_dic[
                                    'irrigation_efficiency'],
                                ETc_Ext_AEMET=forecast_dic['ETc_Ext_AEMET'],
                                ETc_Ext_Despejado=forecast_dic[
                                    'ETc_Ext_Despejado'],
                                ETc_Int_AEMET=forecast_dic['ETc_Int_AEMET'],
                                ETc_Int_Despejado=forecast_dic[
                                    'ETc_Int_Despejado'],
                                Riego_Ext_AEMET=forecast_dic[
                                    'Riego_Ext_AEMET'],
                                Riego_Ext_Despejado=forecast_dic[
                                    'Riego_Ext_Despejado'],
                                Riego_Int_AEMET=forecast_dic[
                                    'Riego_Int_AEMET'],
                                Riego_Int_Despejado=forecast_dic[
                                    'Riego_Int_Despejado'],
                                Qcinta_teorico=forecast_dic['Qcinta_teorico'],
                                Qcinta_real=forecast_dic['Qcinta_real'],
                                QTotal_cinta_teorico=forecast_dic[
                                    'QTotal_cinta_teorico'],
                                QTotal_cinta_real=forecast_dic[
                                    'QTotal_cinta_real'],
                                Effective_area_Irrigation=forecast_dic[
                                    'Effective_area_Irrigation'],
                                Vol_Ext_AEMET=forecast_dic['Vol_Ext_AEMET'],
                                Vol_Ext_Despejado=forecast_dic[
                                    'Vol_Ext_Despejado'],
                                Vol_Int_AEMET=forecast_dic['Vol_Int_AEMET'],
                                Vol_Int_Despejado=forecast_dic[
                                    'Vol_Int_Despejado'],
                                Tiempo_Ext_AEMET=forecast_dic[
                                    'Tiempo_Ext_AEMET'],
                                Tiempo_Ext_Despejado=forecast_dic[
                                    'Tiempo_Ext_Despejado'],
                                Tiempo_Int_AEMET_Matrix=forecast_dic[
                                    'Tiempo_Int_AEMET_Matrix'],
                                Tiempo_Int_Despejado_Matrix=forecast_dic[
                                    'Tiempo_Int_Despejado_Matrix'],
                                Tiempo_Int_AEMET=forecast_dic[
                                    'Tiempo_Int_AEMET'],
                                Tiempo_Int_Despejado=forecast_dic[
                                    'Tiempo_Int_Despejado'],
                                Tiempo_Ext_AEMET_Final=forecast_dic[
                                    'Tiempo_Ext_AEMET_Final'],
                                Tiempo_Ext_Despejado_Final=forecast_dic[
                                    'Tiempo_Ext_Despejado_Final'],
                                Tiempo_Int_AEMET_Final=forecast_dic[
                                    'Tiempo_Int_AEMET_Final'],
                                Tiempo_Int_Despejado_Final=forecast_dic[
                                    'Tiempo_Int_Despejado_Final'] if 'Tiempo_Int_Despejado_Final' in forecast_dic else 0,
                                Error=forecast_dic['Error'],
                                error_codes=forecast_dic['error_codes'])
                            aux.save()

        return Response(status=status.HTTP_200_OK,
                        data={'operations': _('done')})
