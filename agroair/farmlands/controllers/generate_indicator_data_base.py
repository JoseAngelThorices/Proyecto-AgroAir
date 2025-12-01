import traceback
from datetime import datetime, timedelta
from django.db import transaction
import logging
import traceback

from ..models import Farmland, Place, Sensor, Zone, Group, Indicator
from ..utils import (
    get_sensors_data,
    get_data_from_junta_de_andalucia_robust, calculate_et0,
    get_significant_value, get_irrigation_limit, get_data_from_mongodb, get_data_from_mongodb_robust,
    validate_indicator_error, create_alert,
    get_simulate_coverage, get_simulate_irrigation_efficiency,
    log_print, log_exception, log_separator, log_statistics, log_zone_processing,
    get_zones_to_process, save_with_retry)
from pymongo import MongoClient


class GenerateIndicatorDataBase:

    @staticmethod
    def get_data(node_id, from_date, to_date, return_dict=None):
        client = MongoClient('mongodb://agroair:agroair2021@localhost:27017/',
                             connect=False)
        database_ttn = client['ttn']
        col_node_data = database_ttn['node_data']
        data = list(
            col_node_data.find({
                'NodeID': str(node_id),
                'UTC': {
                    '$lt': to_date,
                    '$gte': from_date
                }
            }).sort('UTC', 1))
        if return_dict is not None:
            return_dict[node_id] = data
        return data

    @staticmethod
    def run(specific_date, specified_farmland_id=None):
        import logging
        logger = logging.getLogger('farmlands.indicators')
        
        # Iniciar tracking de tiempo global
        global_start_time = datetime.now()
        
        # Contadores de estadísticas
        total_zones = 0
        success_zones = 0
        failed_zones = 0
        skipped_zones = 0
        failed_zones_mysql_errors = []  # Lista de zonas que fallaron por errores MySQL
        
        # Log inicio con separador visual
        log_separator("=", 80)
        log_print(f"🚀 INICIANDO GENERACIÓN DE INDICADORES", level="INFO")
        log_print(f"Fecha: {specific_date.date()}", level="INFO")
        if specified_farmland_id:
            log_print(f"Farmland específico: {specified_farmland_id}", level="INFO")
        log_separator("=", 80)

        from_date_date = datetime.combine(specific_date, datetime.min.time()) - timedelta(seconds=1)
        to_date_date = datetime.combine(specific_date, datetime.max.time())
        from_date = from_date_date.timestamp()
        to_date = to_date_date.timestamp()


        if specified_farmland_id is not None:
            specified_farmland = Farmland.objects.filter(id=specified_farmland_id).first()
            places = [specified_farmland.place]
        else:
            specified_farmland = None
            places = Place.objects.all()

        for place in places:
            if place.atmosphere_source == 'JDA':
                farmlands = place.farmlands.all() if specified_farmland is None else [specified_farmland]
                
                # Iniciar tracking de tiempo para este place
                start_time = datetime.now()
                log_print(f"🚀 Iniciando procesamiento para lugar: {place.name} (ID: {place.pk})")
                
                try:
                    api_data = get_data_from_junta_de_andalucia_robust(
                        place.province, 
                        place.station, 
                        from_date_date,
                        max_retries=3,
                        max_days_back=7
                    )
                    et0 = calculate_et0(place, api_data)
                    
                except Exception as e:
                    error_msg = str(e)
                    
                    if "EXTERNAL_API_PERMANENTLY_FAILED" in error_msg:
                        # API inaccesible por más de 15 minutos - CREAR ALERTA Y TERMINAR PROCESO
                        log_print("❌ API externa inaccesible por más de 15 minutos - TERMINANDO PROCESO", "CRITICAL")
                        
                        # Crear alerta crítica Error 997
                        try:
                            create_alert(
                                is_error=1,
                                is_admin=True,
                                zone=None,  # Alerta sistémica
                                error_code=997,
                                description=f"API externa de la Junta de Andalucía completamente inaccesible por más de 15 minutos - Lugar: {place.name} - Circuit breaker activado permanentemente",
                                priority=1  # CRÍTICA
                            )
                            log_print("🚨 Alerta Error 997 creada: API externa permanentemente fallida", "CRITICAL")
                        except Exception as alert_error:
                            log_exception(alert_error, "Error al crear alerta 997", {'place': place.name})
                        
                        raise Exception("CRITICAL_API_FAILURE: External API permanently failed after 15 minutes")
                        
                    elif "CIRCUIT_BREAKER_OPEN_WAITING_RECOVERY" in error_msg:
                        # Circuit breaker esperando recuperación - CREAR ALERTA Y TERMINAR ESTE INTENTO
                        log_print("⚠️ Circuit breaker waiting for recovery - terminating current attempt", "WARNING")
                        
                        # Crear alerta de warning Error 1002
                        try:
                            create_alert(
                                is_error=1,
                                is_admin=True,
                                zone=None,  # Alerta sistémica
                                error_code=1002,
                                description=f"API externa temporalmente inaccesible - Circuit breaker esperando recuperación - Lugar: {place.name} - Reintentando en 5 minutos",
                                priority=2  # WARNING
                            )
                            log_print("⚠️ Alerta Error 1002 creada: Circuit breaker esperando recuperación", "WARNING")
                        except Exception as alert_error:
                            log_exception(alert_error, "Error al crear alerta 1002", {'place': place.name})
                        
                        raise Exception("API_WAITING_RECOVERY: Circuit breaker open, waiting for recovery")
                        
                    elif "EXTERNAL_API_NO_DATA" in error_msg:
                        # No hay datos disponibles después de intentar todos los días - CREAR ALERTA Y TERMINAR PROCESO
                        log_print("❌ No data available from external API after trying all fallback dates", "CRITICAL")
                        
                        # Crear alerta crítica Error 1003
                        try:
                            create_alert(
                                is_error=1,
                                is_admin=True,
                                zone=None,  # Alerta sistémica
                                error_code=1003,
                                description=f"API externa sin datos disponibles después de probar todos los días de respaldo - Lugar: {place.name} - Estación: {place.station} - Fecha objetivo: {from_date_date.date()}",
                                priority=1  # CRÍTICA
                            )
                            log_print("🚨 Alerta Error 1003 creada: API sin datos disponibles", "CRITICAL")
                        except Exception as alert_error:
                            log_exception(alert_error, "Error al crear alerta 1003", {'place': place.name, 'station': place.station})
                        
                        raise Exception("CRITICAL_API_FAILURE: No data available from external API")
                        
                    else:
                        # Otros errores críticos - CREAR ALERTA Y TERMINAR PROCESO
                        log_print(f"❌ Critical API error: {error_msg}", "CRITICAL")
                        
                        # Crear alerta crítica Error 1004 para errores no clasificados
                        try:
                            create_alert(
                                is_error=1,
                                is_admin=True,
                                zone=None,  # Alerta sistémica
                                error_code=1004,
                                description=f"Error crítico no clasificado en API externa - Lugar: {place.name} - Error: {error_msg[:200]}{'...' if len(error_msg) > 200 else ''}",
                                priority=1  # CRÍTICA
                            )
                            log_print("🚨 Alerta Error 1004 creada: Error crítico no clasificado", "CRITICAL")
                        except Exception as alert_error:
                            log_exception(alert_error, "Error al crear alerta 1004", {'place': place.name, 'error': error_msg})
                        
                        raise e  # Re-lanzar para que el proceso termine
                irrigation_limit = get_irrigation_limit(place)
                
                log_print(f"📊 Iniciando procesamiento de {len(farmlands)} farmland(s) para lugar: {place}")
                
                for farmland in farmlands:
                    # Filtrar zonas que no han sido procesadas para esta fecha
                    zones_to_process, zones_already_processed, filter_stats = get_zones_to_process(
                        farmland, 
                        specific_date
                    )
                    
                    # Log estadísticas de filtrado
                    log_print(f"🏛 Farmland: {farmland.name} ({farmland.pk})")
                    log_statistics({
                        'Total zonas en farmland': filter_stats['total_zones'],
                        'Zonas ya procesadas (omitidas)': filter_stats['zones_already_processed'],
                        'Zonas nuevas a procesar': filter_stats['zones_to_process'],
                        'Fecha objetivo': str(filter_stats['target_date'])
                    })
                    
                    # Crear alerta informativa si hay zonas ya procesadas (re-ejecución)
                    if len(zones_already_processed) > 0:
                        try:
                            create_alert(
                                is_error=0,
                                is_admin=False,
                                zone=None,
                                error_code=995,
                                description=f"Re-ejecución detectada - {filter_stats['zones_already_processed']} zona(s) ya procesada(s) omitida(s) - Farmland: {farmland.name} - Fecha: {filter_stats['target_date']}",
                                priority=3  # INFO
                            )
                            log_print(f"ℹ️ Alerta Error 995 creada: Re-ejecución con {len(zones_already_processed)} zona(s) omitida(s)", "INFO")
                        except Exception as alert_error:
                            log_exception(alert_error, "Error al crear alerta 995", {'farmland': farmland.name})
                    
                    skipped_zones += len(zones_already_processed)
                    
                    for zone in zones_to_process:
                        zone_start_time = datetime.now()
                        total_zones += 1
                        log_zone_processing(zone, "START")
                        try:
                            with transaction.atomic():
                                groups = Group.objects.filter(zone=zone)

                                error = 0
                                error_codes = ""
                                humidity10 = 0.0
                                humidity30 = 0.0
                                irrigation_volume_sensor = 0.0
                                irrigation_applied = 0.0
                                drainage_volume = 0.0
                                spraying_drainage = 0.0
                                volume_community = 0.0
                                spraying_community = 0.0
                                irrigation_time = 0.0
                                irrigation_conductivity = 0.0
                                humidity_node = None
                                irrigation_counter_node = None

                                for group in groups:
                                    for node in group.nodes.all():
                                        try:
                                            # Usar función robusta con reintentos automáticos y degradación graceful
                                            mongo_data = get_data_from_mongodb_robust(
                                                node.code, 
                                                int(from_date), 
                                                int(to_date),
                                                connection_timeout=10,
                                                query_timeout=30,
                                                max_retries=3
                                            )
                                            
                                            # Si MongoDB falló (degradación graceful), mongo_data será []
                                            # Proceso continúa sin datos de sensores
                                            if len(mongo_data) > 0:
                                                sensors = Sensor.objects.filter(node=node)

                                                for sensor in sensors:
                                                    array = []
                                                    array.append(sensor)
                                                    data = get_sensors_data(farmland, array, mongo_data)

                                                    if str(sensor.sensor_type.sensor_type
                                                           ) == "irrigation":
                                                        irrigation_counter_node = node
                                                        if "Volumen_m3_I" in data:
                                                            irrigation_volume_sensor = get_significant_value(
                                                                data, 'Volumen_m3_I')
                                                            irrigation_applied = irrigation_volume_sensor / zone.effective_area_irrigation

                                                    elif str(sensor.sensor_type.sensor_type
                                                             ) == "spraying-drainage":
                                                        if "Vol_drenaje_SD" in data:
                                                            spraying_drainage = get_significant_value(
                                                                data, 'Vol_drenaje_SD')
                                                        loin_value = zone.lomo_length
                                                        drainage_volume = round(
                                                            (spraying_drainage *
                                                             loin_value) / 10, 2)

                                                    elif str(sensor.sensor_type.sensor_type
                                                             ) == "irrigation-community":
                                                        temp = get_significant_value(
                                                            data, 'volumen')
                                                        volume_community = volume_community + temp

                                                    elif str(
                                                            sensor.sensor_type.sensor_type
                                                    ) == "spraying-irrigation-community":
                                                        temp = get_significant_value(
                                                            data, 'volumen_SI_PCR')
                                                        spraying_community = spraying_community + temp

                                                    elif str(sensor.sensor_type.sensor_type
                                                             ) == "irrigation-time":
                                                        irrigation_time = get_significant_value(
                                                            data, 'Tiempo_riego_min')

                                                    elif str(sensor.sensor_type.sensor_type
                                                             ) == "conductivity":
                                                        irrigation_conductivity = get_significant_value(
                                                            data, 'ce_mV')

                                                    elif str(sensor.sensor_type.sensor_type
                                                             ) == "humidity":
                                                        if "humidity_0" in data:
                                                            humidity_node = node
                                                            end = 0
                                                            index = 3
                                                            while end == 0:
                                                                humidity10 = data[
                                                                    'humidity_0'].tolist(
                                                                )[index]
                                                                index = index + 1
                                                                if (humidity10 > 0):
                                                                    end = 1
                                                        if "humidity" in data:
                                                            humidity_node = node
                                                            end = 0
                                                            index = 3
                                                            while end == 0:
                                                                humidity30 = data[
                                                                    'humidity'].tolist(
                                                                )[index]
                                                                index = index + 1
                                                                if (humidity30 > 0):
                                                                    end = 1
                                            else:
                                                # MongoDB retornó vacío por degradación graceful (alert 996 ya creada)
                                                log_print(f"INFO: Continuando sin datos de sensores para nodo {node.code} (MongoDB degradado)", farmland=farmland, write_to_file=True)

                                        except Exception as e:
                                            traceback.print_exc()
                                            print(e)

                                # Calculo indicadores
                                last_indicator = Indicator.objects.filter(
                                    zone=zone).order_by('-id')
                                if len(last_indicator) > 0:
                                    last_indicator = last_indicator[0]
                                else:
                                    last_indicator = None

                                irrigation_limit_total = 4100
                                irrigation_efficiency = 1.0
                                ETc_RIA_daily = 0.0
                                ETc_Lisimetro_daily = 0.0
                                ETc_AEMET_daily = 0.0
                                irrigation_applied_recommended_daily = 0.0
                                spraying_drainage_RIA_daily = 0.0
                                irrigation_efficiency_daily = 100.0
                                irrigation_efficiency_AEMET_daily = 0.0
                                lost_water_RIA_daily = 0.0
                                real_flow_daily = 0.0
                                supply_reliability_daily = 0.0
                                n_irrigation_daily = 0.0
                                n_lost_daily = 0.0
                                n_cultivation_daily = 0.0
                                n_efficiency_total = 0.0
                                k_irrigation_daily = 0.0
                                k_lost_daily = 0.0
                                k_cultivation_daily = 0.0
                                k_efficiency_total = 0.0
                                nap_10 = 1.0
                                nap_30 = 1.0
                                temperature = 1.0
                                coverage = 1.0
                                crop_coefficient = 1.0
                                coverage_max = 1.0
                                coverage_min = 1.0
                                coverage_average = 1.0
                                kc_real = 0.0
                                eto_AEMET = et0
                                nitrogen_irrigation = 1.0
                                nitrogen_drainage = 1.0
                                potassium_irrigation = 1.0
                                potassium_drainage = 1.0

                                if last_indicator is not None:
                                    irrigation_limit_total = last_indicator.irrigation_limit_total
                                    nap_10 = last_indicator.nap_10
                                    nap_30 = last_indicator.nap_30
                                    temperature = last_indicator.temperature
                                    coverage_max = last_indicator.coverage_max
                                    coverage_min = last_indicator.coverage_min
                                    coverage_average = last_indicator.coverage_average
                                    nitrogen_irrigation = last_indicator.nitrogen_irrigation
                                    nitrogen_drainage = last_indicator.nitrogen_drainage
                                    potassium_irrigation = last_indicator.potassium_irrigation
                                    potassium_drainage = last_indicator.potassium_drainage

                                coverage = get_simulate_coverage(zone, to_date_date)
                                irrigation_efficiency = get_simulate_irrigation_efficiency(
                                    zone, to_date_date)
                                ETc_Lisimetro_daily = irrigation_applied - spraying_drainage

                                if ((0.0111 * coverage) + 0.0402) < 0.15:
                                    kc_real = 0.15
                                else:
                                    kc_real = ((0.0111 * coverage) + 0.0402)

                                crop_coefficient = kc_real
                                ETc_AEMET_daily = eto_AEMET * crop_coefficient

                                ETc_RIA_daily = et0 * kc_real

                                if (irrigation_efficiency > 0):
                                    irrigation_applied_recommended_daily = ETc_AEMET_daily / (
                                            irrigation_efficiency / 100)

                                spraying_drainage_RIA_daily_value = irrigation_applied - ETc_RIA_daily
                                if (spraying_drainage_RIA_daily_value) < 0:
                                    spraying_drainage_RIA_daily = 0
                                else:
                                    spraying_drainage_RIA_daily = spraying_drainage_RIA_daily_value

                                if irrigation_applied > 0:
                                    irrigation_efficiency_daily_value = (
                                            100 * ETc_RIA_daily / irrigation_applied)
                                    if (irrigation_efficiency_daily_value > 100):
                                        irrigation_efficiency_daily = 100
                                    else:
                                        irrigation_efficiency_daily = irrigation_efficiency_daily_value

                                if irrigation_applied_recommended_daily > 0:
                                    irrigation_efficiency_AEMET_daily_value = (
                                            100 * ETc_AEMET_daily /
                                            irrigation_applied_recommended_daily)
                                    if (irrigation_efficiency_AEMET_daily_value > 100):
                                        irrigation_efficiency_AEMET_daily = 100
                                    else:
                                        irrigation_efficiency_AEMET_daily = irrigation_efficiency_AEMET_daily_value

                                lost_water_RIA_daily = 100 - irrigation_efficiency_daily
                                if irrigation_time > 0:
                                    real_flow_daily = 6 * irrigation_applied * zone.effective_width / irrigation_time

                                if real_flow_daily > 0:
                                    if zone.flow_a > 0:
                                        supply_reliability_daily = 100 * (
                                                (real_flow_daily - zone.flow_a) / zone.flow_a)
                                    else:
                                        supply_reliability_daily = 0
                                else:
                                    supply_reliability_daily = 0

                                n_irrigation_daily = nitrogen_irrigation * irrigation_applied
                                n_lost_daily = nitrogen_drainage * spraying_drainage_RIA_daily
                                n_cultivation_daily = n_irrigation_daily - n_lost_daily

                                if n_irrigation_daily > 0:
                                    if n_lost_daily > n_irrigation_daily:
                                        n_efficiency_total = 100
                                    else:
                                        n_efficiency_total = 100 * n_lost_daily / n_irrigation_daily
                                else:
                                    n_efficiency_total = 0

                                k_irrigation_daily = potassium_irrigation * irrigation_applied
                                k_lost_daily = potassium_drainage * spraying_drainage_RIA_daily
                                k_cultivation_daily = k_irrigation_daily - k_lost_daily

                                if k_irrigation_daily > 0:
                                    if k_lost_daily > k_irrigation_daily:
                                        k_efficiency_total = 100
                                    else:
                                        k_efficiency_total = 100 * k_lost_daily / k_irrigation_daily
                                else:
                                    k_efficiency_total = 0

                                has_errors, errors_list = validate_indicator_error(
                                    et0, humidity10, humidity30, irrigation_volume_sensor,
                                    irrigation_applied, drainage_volume, spraying_drainage,
                                    irrigation_time, irrigation_conductivity,
                                    last_indicator, humidity_node, irrigation_counter_node,
                                    zone)

                                # Crear alertas específicas para cada error detectado
                                for error_info in errors_list:
                                    create_alert(
                                        is_error=1,
                                        is_admin=True,
                                        zone=zone,
                                        error_code=error_info['code'],
                                        description=error_info['description'],
                                        priority=error_info['priority']
                                    )
                                
                                    # Log específico para cada error
                                    print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] [WARNING] Zone {zone.name} - Error {error_info['code']}: {error_info['description'][:100]}...")

                                if farmland.premium is False:
                                    coverage_average = 123456
                                    nitrogen_irrigation = 123456
                                    nap_30 = 123456

                                # Guardo cambios indicadores
                                aux = Indicator(
                                    zone=zone,
                                    irrigation_limit_total=irrigation_limit_total,
                                    irrigation_limit=irrigation_limit,
                                    irrigation_time=irrigation_time,
                                    irrigation_conductivity=irrigation_conductivity,
                                    irrigation_volume_sensor=irrigation_volume_sensor,
                                    irrigation_applied=irrigation_applied,
                                    irrigation_volume_time=0.0,
                                    irrigation_teorical=0.0,
                                    drainage_volume=drainage_volume,
                                    spraying_drainage=spraying_drainage,
                                    volume_community=volume_community,
                                    spraying_community=spraying_community,
                                    irrigation_efficiency=irrigation_efficiency,
                                    humidity_10=humidity10,
                                    humidity_30=humidity30,
                                    nap_10=nap_10,
                                    nap_30=nap_30,
                                    humidity_average=0.0,
                                    temperature=temperature,
                                    coverage=coverage,
                                    crop_coefficient=crop_coefficient,
                                    coverage_max=coverage_max,
                                    coverage_min=coverage_min,
                                    coverage_average=coverage_average,
                                    kc_real=kc_real,
                                    eto=et0,
                                    eto_AEMET=eto_AEMET,
                                    nitrogen_irrigation=nitrogen_irrigation,
                                    nitrogen_drainage=nitrogen_drainage,
                                    potassium_irrigation=potassium_irrigation,
                                    potassium_drainage=potassium_drainage,
                                    ETc_RIA_daily=ETc_RIA_daily,
                                    ETc_Lisimetro_daily=ETc_Lisimetro_daily,
                                    ETc_AEMET_daily=ETc_AEMET_daily,
                                    irrigation_applied_recommended_daily=
                                    irrigation_applied_recommended_daily,
                                    spraying_drainage_RIA_daily=spraying_drainage_RIA_daily,
                                    irrigation_efficiency_daily=irrigation_efficiency_daily,
                                    irrigation_efficiency_AEMET_daily=
                                    irrigation_efficiency_AEMET_daily,
                                    lost_water_RIA_daily=lost_water_RIA_daily,
                                    real_flow_daily=real_flow_daily,
                                    supply_reliability_daily=supply_reliability_daily,
                                    n_irrigation_daily=n_irrigation_daily,
                                    n_lost_daily=n_lost_daily,
                                    n_cultivation_daily=n_cultivation_daily,
                                    n_efficiency_total=n_efficiency_total,
                                    k_irrigation_daily=k_irrigation_daily,
                                    k_lost_daily=k_lost_daily,
                                    k_cultivation_daily=k_cultivation_daily,
                                    k_efficiency_total=k_efficiency_total,
                                    created_on=to_date_date,
                                    error=1 if has_errors else 0,
                                    error_codes=",".join([str(error_info['code']) for error_info in errors_list]) if has_errors else "",
                                )
                            
                                # Intentar guardar el indicador con reintentos automáticos
                                try:
                                    save_with_retry(aux, zone=zone, max_retries=3)
                                    zone_duration = (datetime.now() - zone_start_time).total_seconds()
                                    success_zones += 1
                                    log_zone_processing(zone, "SUCCESS", duration=zone_duration)
                                    if has_errors:
                                        log_print(f"⚠ Indicador con errores - Códigos: {','.join([str(error_info['code']) for error_info in errors_list])}")
                                except Exception as save_error:
                                    log_exception(save_error, "Error al guardar indicador", {
                                        'zone_name': zone.name,
                                        'zone_id': zone.pk,
                                        'date': str(to_date_date),
                                        'has_errors': has_errors,
                                        'error_codes': ",".join([str(error_info['code']) for error_info in errors_list]) if has_errors else ""
                                    })
                                    
                                    # Verificar si es error de MySQL (993 o 994)
                                    error_str = str(save_error).lower()
                                    is_mysql_error = ('mysql' in error_str or 
                                                     'database' in error_str or 
                                                     'operational' in error_str or
                                                     'deadlock' in error_str or
                                                     'timeout' in error_str)
                                    
                                    if is_mysql_error:
                                        # Guardar zona para reintento posterior
                                        failed_zones_mysql_errors.append({
                                            'zone': zone,
                                            'indicator_data': aux,
                                            'error': str(save_error),
                                            'farmland': farmland,
                                            'to_date_date': to_date_date
                                        })
                                        log_print(f"📝 Zona {zone.name} marcada para reintento posterior (error MySQL)", level="WARNING")
                                
                                    # Crear alerta Error 993 para fallos de base de datos al guardar
                                    try:
                                        create_alert(
                                            is_error=1,
                                            is_admin=True,
                                            zone=zone,
                                            error_code=993,
                                            description=f"Base de datos principal (MySQL) inaccesible al guardar indicador - Zona: {zone.name} (ID: {zone.pk}) - Fecha: {to_date_date.date()} - Error: {str(save_error)[:150]}{'...' if len(str(save_error)) > 150 else ''}",
                                            priority=1  # CRÍTICA
                                        )
                                        log_print(f"🚨 Alerta Error 993 creada: Fallo de base de datos en zona {zone.name}", "CRITICAL")
                                    except Exception as alert_error:
                                        log_exception(alert_error, "Error al crear alerta 993", {'zone_name': zone.name})
                                
                                    raise  # Re-lanzar la excepción para que el bucle principal la maneje
                                
                        except Exception as e:
                            # La transacción se rollbacked automáticamente al salir del with transaction.atomic()
                            zone_duration = (datetime.now() - zone_start_time).total_seconds()
                            failed_zones += 1
                            log_zone_processing(zone, "ERROR", duration=zone_duration, error_msg=str(e))
                            log_print(f"🔄 Rollback automático ejecutado para zona {zone.name}", level="WARNING")
                            log_exception(e, "Error crítico procesando zona - Transacción rollbacked", {
                                'zone_name': zone.name,
                                'zone_id': zone.pk,
                                'date': str(to_date_date),
                                'processing_step': 'zone_processing',
                                'transaction_rolled_back': True
                            })
                            
                            # Crear alerta Error 999 para rollback de transacción por fallo en zona
                            try:
                                create_alert(
                                    is_error=1,
                                    is_admin=True,
                                    zone=zone,
                                    error_code=999,
                                    description=f"Transacción rollbacked - Zona falló durante procesamiento: {zone.name} (ID: {zone.pk}) - Fecha: {to_date_date.date()} - Todos los cambios revertidos - Error: {str(e)[:150]}{'...' if len(str(e)) > 150 else ''}",
                                    priority=2  # WARNING - la zona continúa
                                )
                                log_print(f"⚠️ Alerta Error 999 creada: Rollback de transacción en zona {zone.name}", "WARNING")
                            except Exception as alert_error:
                                log_exception(alert_error, "Error al crear alerta 999", {'zone_name': zone.name})

                # Logging final de estadísticas para este place
                end_time = datetime.now()
                execution_time = (end_time - start_time).total_seconds()
                
                log_print(f"✅ Lugar completado - {place.name}", level="INFO")
                log_statistics({
                    'place_name': place.name,
                    'place_id': place.pk,
                    'execution_time_seconds': round(execution_time, 2),
                    'execution_time_formatted': f"{execution_time//60:.0f}m {execution_time%60:.0f}s",
                    'start_time': start_time.strftime('%Y-%m-%d %H:%M:%S'),
                    'end_time': end_time.strftime('%Y-%m-%d %H:%M:%S'),
                    'farmlands_processed': len(farmlands),
                    'date_processed': str(to_date_date),
                    'success': True
                })
                
                log_print(f"✓ Lugar completado: {place.name} - Tiempo: {execution_time//60:.0f}m {execution_time%60:.0f}s")

        # =========================================================================
        # FASE DE REINTENTO: Zonas que fallaron por errores de MySQL
        # =========================================================================
        if len(failed_zones_mysql_errors) > 0:
            log_separator("=", 80)
            log_print(f"🔄 INICIANDO REINTENTOS DE ZONAS CON ERRORES MYSQL", level="INFO")
            log_print(f"Total de zonas a reintentar: {len(failed_zones_mysql_errors)}", level="INFO")
            log_separator("=", 80)
            
            retry_success = 0
            retry_failed = 0
            
            # Esperar 5 segundos antes de empezar reintentos
            import time
            log_print("⏳ Esperando 5 segundos antes de reintentar...", level="INFO")
            time.sleep(5)
            
            for retry_data in failed_zones_mysql_errors:
                zone = retry_data['zone']
                indicator_data = retry_data['indicator_data']
                original_error = retry_data['error']
                to_date_date = retry_data['to_date_date']
                
                log_print(f"🔄 Reintentando zona: {zone.name} (ID: {zone.pk})", level="INFO")
                log_print(f"   Error original: {original_error[:100]}...", level="INFO")
                
                try:
                    with transaction.atomic():
                        # Intentar guardar nuevamente con más reintentos
                        save_with_retry(indicator_data, zone=zone, max_retries=5)
                        
                        retry_success += 1
                        success_zones += 1
                        failed_zones -= 1  # Decrementar contador de fallidos
                        
                        log_print(f"✅ Reintento exitoso: {zone.name}", level="INFO")
                            
                except Exception as retry_error:
                    retry_failed += 1
                    log_print(f"❌ Reintento fallido: {zone.name} - Error: {str(retry_error)[:100]}", level="ERROR")
                    
                    # Crear alerta de fallo permanente
                    try:
                        create_alert(
                            is_error=1,
                            is_admin=True,
                            zone=zone,
                            error_code=992,
                            description=f"Fallo permanente después de reintentos - Zona no procesada: {zone.name} (ID: {zone.pk}) - Fecha: {to_date_date.date()} - Error: {str(retry_error)[:150]}{'...' if len(str(retry_error)) > 150 else ''}",
                            priority=1  # CRÍTICA
                        )
                    except Exception as alert_error:
                        log_exception(alert_error, "Error al crear alerta 992", {'zone_name': zone.name})
            
            log_separator("=", 80)
            log_print(f"📊 RESUMEN DE REINTENTOS", level="INFO")
            log_statistics({
                'total_reintentos': len(failed_zones_mysql_errors),
                'reintentos_exitosos': retry_success,
                'reintentos_fallidos': retry_failed,
                'tasa_recuperacion': f"{(retry_success / len(failed_zones_mysql_errors) * 100):.1f}%" if len(failed_zones_mysql_errors) > 0 else "0%"
            })
            log_separator("=", 80)

        # Resumen final del proceso completo
        global_duration = (datetime.now() - global_start_time).total_seconds()
        success_rate = (success_zones / total_zones * 100) if total_zones > 0 else 0
        
        log_separator("=", 80)
        log_print("🎉 PROCESO GENERATE_INDICATOR_DATA_BASE COMPLETADO", level="INFO")
        log_separator("=", 80)
        
        final_stats = {
            'fecha_procesada': specific_date.date(),
            'total_lugares': len([p for p in places if p.atmosphere_source == 'JDA']),
            'farmland_especifico': specified_farmland_id if specified_farmland_id else 'N/A',
            'total_zonas': total_zones,
            'zonas_exitosas': success_zones,
            'zonas_fallidas': failed_zones,
            'zonas_omitidas': skipped_zones,
            'tasa_exito': f"{success_rate:.1f}%",
            'duracion_total': f"{global_duration:.2f}s ({global_duration//60:.0f}m {global_duration%60:.0f}s)"
        }
        
        # Agregar información de reintentos si hubo
        if len(failed_zones_mysql_errors) > 0:
            final_stats['zonas_con_error_mysql'] = len(failed_zones_mysql_errors)
            final_stats['nota'] = 'Se detectaron errores de MySQL y se aplicaron reintentos automáticos'
        
        log_statistics(final_stats)
        
        log_separator("=", 80)



