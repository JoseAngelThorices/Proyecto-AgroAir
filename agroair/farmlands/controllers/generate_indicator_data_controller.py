from datetime import datetime, timedelta

from dateutil import parser
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from .generate_indicator_data_base import GenerateIndicatorDataBase
from ..utils import system_health_check, create_alert


class GenerateIndicatorDataController(APIView):

    def get(self, request, *args, **kwargs):
        """
        Endpoint para generación de indicadores con health check y procesamiento robusto
        
        Query params:
            - start_date: Fecha inicio (YYYY-MM-DD) - default: ayer
            - end_date: Fecha fin (YYYY-MM-DD) - default: hoy
            - farmland_id: ID específico de farmland (opcional)
        
        Returns:
            - 200: Todos los días procesados exitosamente
            - 206: Éxito parcial (algunos días fallaron)
            - 400: Error de validación de parámetros
            - 503: Health check falló (sistema no disponible)
            - 500: Fallo crítico
        """
        process_start_time = datetime.now()
        
        # ========== VALIDACIÓN DE PARÁMETROS ==========
        start_date_param = request.query_params.get('start_date', None)
        end_date_param = request.query_params.get('end_date', None)
        farmland_id_param = request.query_params.get('farmland_id', None)

        try:
            start_date = parser.isoparse(start_date_param) if start_date_param else (datetime.now() - timedelta(days=1))
        except ValueError:
            return Response(
                status=status.HTTP_400_BAD_REQUEST, 
                data={'error': 'Invalid start_date format. Use YYYY-MM-DD.'}
            )
        
        try:
            end_date = parser.isoparse(end_date_param) if end_date_param else datetime.now()
        except ValueError:
            return Response(
                status=status.HTTP_400_BAD_REQUEST, 
                data={'error': 'Invalid end_date format. Use YYYY-MM-DD.'}
            )

        if end_date.date() > datetime.now().date():
            return Response(
                status=status.HTTP_400_BAD_REQUEST, 
                data={'error': 'end_date cannot be in the future.'}
            )

        if start_date.date() >= end_date.date():
            return Response(
                status=status.HTTP_400_BAD_REQUEST, 
                data={'error': 'start_date must be before end_date.'}
            )

        # ========== HEALTH CHECK DEL SISTEMA ==========
        print(f"\n{'='*80}")
        print(f"[{process_start_time.strftime('%Y-%m-%d %H:%M:%S')}] [INFO] 🚀 INICIANDO PROCESO DE GENERACIÓN DE INDICADORES")
        print(f"[{process_start_time.strftime('%Y-%m-%d %H:%M:%S')}] [INFO] Rango: {start_date.date()} → {end_date.date()}")
        if farmland_id_param:
            print(f"[{process_start_time.strftime('%Y-%m-%d %H:%M:%S')}] [INFO] Farmland específico: {farmland_id_param}")
        print(f"{'='*80}\n")
        
        is_healthy, health_status = system_health_check()
        
        if not is_healthy:
            # Sistema no disponible - crear alerta 991 y terminar
            error_msg = f"Sistema no disponible - Health check falló"
            print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] [CRITICAL] ❌ {error_msg}")
            
            # Crear alerta crítica 991
            try:
                mysql_error = health_status['components']['mysql'].get('error', 'Unknown error')
                create_alert(
                    is_error=1,
                    is_admin=True,
                    zone=None,
                    error_code=991,
                    description=f"Sistema no disponible para generación de indicadores - MySQL inaccesible - Error: {mysql_error[:200]}",
                    priority=1  # CRÍTICA
                )
                print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] [CRITICAL] 🚨 Alerta Error 991 creada: Sistema no disponible")
            except Exception as alert_error:
                print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] [ERROR] Error al crear alerta 991: {str(alert_error)}")
            
            return Response(
                status=status.HTTP_503_SERVICE_UNAVAILABLE,
                data={
                    'error': 'System unavailable',
                    'message': error_msg,
                    'health_status': health_status,
                    'alert_created': 991
                }
            )
        
        # Sistema disponible - continuar con procesamiento
        print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] [INFO] ✅ Health check: PASSED - Sistema disponible\n")
        
        # ========== PROCESAMIENTO DÍA POR DÍA CON AISLAMIENTO ==========
        total_days = (end_date - start_date).days
        days_processed = []
        days_failed = []
        
        for i in range(total_days):
            day = start_date + timedelta(days=i)
            day_start_time = datetime.now()
            
            print(f"\n{'─'*80}")
            print(f"[{day_start_time.strftime('%Y-%m-%d %H:%M:%S')}] [INFO] 📅 Procesando día {i+1}/{total_days}: {day.date()}")
            print(f"{'─'*80}")
            
            try:
                # Procesar este día específico
                GenerateIndicatorDataBase.run(day, farmland_id_param)
                
                day_duration = (datetime.now() - day_start_time).total_seconds()
                days_processed.append({
                    'date': day.date().isoformat(),
                    'status': 'success',
                    'duration': round(day_duration, 2)
                })
                
                print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] [INFO] ✅ Día {day.date()} completado en {day_duration:.2f}s")
                
            except Exception as e:
                day_duration = (datetime.now() - day_start_time).total_seconds()
                error_msg = str(e)
                
                # Clasificar tipo de error
                is_critical = any(keyword in error_msg for keyword in [
                    'CRITICAL_API_FAILURE',
                    'EXTERNAL_API_PERMANENTLY_FAILED',
                    'EXTERNAL_API_NO_DATA'
                ])
                
                days_failed.append({
                    'date': day.date().isoformat(),
                    'status': 'failed',
                    'error': error_msg,
                    'critical': is_critical,
                    'duration': round(day_duration, 2)
                })
                
                print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] [ERROR] ❌ Día {day.date()} falló: {error_msg[:100]}...")
                
                # Crear alerta 990 para día fallido
                try:
                    create_alert(
                        is_error=1,
                        is_admin=True,
                        zone=None,
                        error_code=990,
                        description=f"Procesamiento de día específico falló - Fecha: {day.date()} - Error: {error_msg[:200]}{'...' if len(error_msg) > 200 else ''}",
                        priority=2  # WARNING (no crítica - otros días pueden procesarse)
                    )
                    print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] [WARNING] ⚠️ Alerta Error 990 creada para día {day.date()}")
                except Exception as alert_error:
                    print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] [ERROR] Error al crear alerta 990: {str(alert_error)}")
                
                # Si es error crítico, terminar procesamiento
                if is_critical:
                    print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] [CRITICAL] 💥 Error crítico detectado - Terminando procesamiento")
                    break
                
                # Si no es crítico, continuar con siguiente día
                print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] [INFO] ↻ Continuando con siguiente día...")
        
        # ========== RESUMEN FINAL Y RESPUESTA ==========
        process_duration = (datetime.now() - process_start_time).total_seconds()
        success_count = len(days_processed)
        failed_count = len(days_failed)
        success_rate = (success_count / total_days * 100) if total_days > 0 else 0
        
        print(f"\n{'='*80}")
        print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] [INFO] 🎉 PROCESO COMPLETADO")
        print(f"{'='*80}")
        print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] [INFO] 📊 RESUMEN:")
        print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] [INFO]   • Total días: {total_days}")
        print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] [INFO]   • Días exitosos: {success_count}")
        print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] [INFO]   • Días fallidos: {failed_count}")
        print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] [INFO]   • Tasa de éxito: {success_rate:.1f}%")
        print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] [INFO]   • Duración total: {process_duration:.2f}s ({process_duration//60:.0f}m {process_duration%60:.0f}s)")
        print(f"{'='*80}\n")
        
        # Determinar respuesta HTTP según resultados
        if failed_count == 0:
            # Todos los días exitosos
            return Response(
                status=status.HTTP_200_OK,
                data={
                    'status': 'success',
                    'message': 'All days processed successfully',
                    'summary': {
                        'total_days': total_days,
                        'days_processed': success_count,
                        'days_failed': failed_count,
                        'success_rate': f"{success_rate:.1f}%",
                        'duration_seconds': round(process_duration, 2)
                    },
                    'days': days_processed
                }
            )
        
        elif success_count > 0:
            # Éxito parcial
            return Response(
                status=status.HTTP_206_PARTIAL_CONTENT,
                data={
                    'status': 'partial_success',
                    'message': 'Some days processed successfully, some failed',
                    'summary': {
                        'total_days': total_days,
                        'days_processed': success_count,
                        'days_failed': failed_count,
                        'success_rate': f"{success_rate:.1f}%",
                        'duration_seconds': round(process_duration, 2)
                    },
                    'successful_days': days_processed,
                    'failed_days': days_failed
                }
            )
        
        else:
            # Todos los días fallaron
            return Response(
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
                data={
                    'status': 'failed',
                    'message': 'All days failed to process',
                    'summary': {
                        'total_days': total_days,
                        'days_processed': success_count,
                        'days_failed': failed_count,
                        'success_rate': f"{success_rate:.1f}%",
                        'duration_seconds': round(process_duration, 2)
                    },
                    'failed_days': days_failed
                }
            )
