from datetime import datetime, timedelta
import logging
import traceback
import math
import pandas as pd
import requests
import json
import time
from .aemet_xml import XMLAemet
from scipy.signal import savgol_filter
from farmlands.models import Node, Sensor, Atmosphere, IrrigationMatrix, CropMatrix, EfficiencyMatrix, Limit, Zone, \
    Alerts, Group
from farmlands.types import Code, Col
from pandas.io.json import json_normalize
from pymongo import MongoClient
from aemet import *
from itertools import groupby

time_interest_region = []
time_interest_region_full = []


# Logger específico para indicadores (definiciones de funciones al final del archivo)
logger = logging.getLogger('farmlands.indicators')


def get_data_from_mongodb(node_id, from_date, to_date, return_dict=None):
    #print(client)
    print(f"DEBUG MONGODB: Obteniendo datos de MongoDB")
    print(f"DEBUG MONGODB: Base de datos: 'ttn', Colección: 'node_data'")
    print(f"DEBUG MONGODB: Node ID: {node_id}")
    print(f"DEBUG MONGODB: Rango fechas: {from_date} a {to_date}")
    
    client = MongoClient('mongodb://agroair:agroair2021@localhost:27017/',
                         connect=False)
    database_ttn = client['ttn']
    col_node_data = database_ttn['node_data']
    
    query = {
        'NodeID': str(node_id),
        'UTC': {
            '$lt': to_date,
            '$gte': from_date
        }
    }
    print(f"DEBUG MONGODB: Query ejecutado: {query}")
    
    data = list(
        col_node_data.find(query).sort('UTC', 1))
    
    print(f"DEBUG MONGODB: Registros obtenidos: {len(data)}")
    if len(data) > 0:
        first_record = data[0]
        last_record = data[-1]
        print(f"DEBUG MONGODB: Primer registro UTC: {first_record.get('UTC', 'N/A')}")
        print(f"DEBUG MONGODB: Último registro UTC: {last_record.get('UTC', 'N/A')}")
        print(f"DEBUG MONGODB: Campos disponibles en primer registro: {list(first_record.keys())}")
        if 'payload' in first_record:
            print(f"DEBUG MONGODB: Campos en payload: {list(first_record['payload'].keys())}")
            # Verificar si hay datos de conductivity
            conductivity_fields = [k for k in first_record['payload'].keys() if 'conductivity' in k.lower() or 'ce_mV' in k]
            if conductivity_fields:
                print(f"DEBUG MONGODB: Campos de conductivity encontrados: {conductivity_fields}")
                for field in conductivity_fields:
                    value = first_record['payload'].get(field)
                    print(f"DEBUG MONGODB: {field} = {value}")
    
    if return_dict is not None:
        return_dict[node_id] = data
    return data


def get_last_data_from_mongodb(node_id):
    client = MongoClient('mongodb://agroair:agroair2021@localhost:27017/',
                         connect=False)
    database_ttn = client['ttn']
    col_node_data = database_ttn['node_data']
    data = list(
        col_node_data.find({
            'NodeID': str(node_id)
        }, {
            '_id': -1
        }).limit(1))
    return data


def get_data_from_mongodb_robust(node_id, from_date, to_date, connection_timeout=10, query_timeout=30, max_retries=3):
    """
    Obtiene datos de MongoDB con reintentos automáticos y degradación graceful.
    
    Args:
        node_id (str): ID del nodo IoT
        from_date (timestamp): Fecha inicio (timestamp Unix)
        to_date (timestamp): Fecha fin (timestamp Unix)
        connection_timeout (int): Timeout de conexión en segundos (default: 10s)
        query_timeout (int): Timeout de query en segundos (default: 30s)
        max_retries (int): Número máximo de reintentos (default: 3)
    
    Returns:
        list: Lista de documentos MongoDB, o lista vacía si falla (degradación graceful)
    
    Raises:
        Exception: Solo re-lanza si el error es crítico y no recuperable
    """
    from pymongo import MongoClient
    from pymongo.errors import ConnectionFailure, ServerSelectionTimeoutError, OperationFailure, PyMongoError
    import time
    
    log_print(f"Iniciando obtención de datos MongoDB - Node: {node_id}", level="INFO")
    
    for attempt in range(max_retries):
        try:
            # Crear cliente con timeouts configurables
            client = MongoClient(
                'mongodb://agroair:agroair2021@localhost:27017/',
                connect=False,
                serverSelectionTimeoutMS=connection_timeout * 1000,
                socketTimeoutMS=query_timeout * 1000,
                connectTimeoutMS=connection_timeout * 1000
            )
            
            database_ttn = client['ttn']
            col_node_data = database_ttn['node_data']
            
            query = {
                'NodeID': str(node_id),
                'UTC': {
                    '$lt': to_date,
                    '$gte': from_date
                }
            }
            
            # Ejecutar query con timeout
            data = list(col_node_data.find(query).sort('UTC', 1))
            
            # Éxito
            if attempt > 0:
                log_print(
                    f"✅ MongoDB exitoso después de {attempt + 1} intento(s) - Node: {node_id} - Registros: {len(data)}",
                    level="INFO"
                )
            else:
                log_print(f"MongoDB exitoso - Node: {node_id} - Registros: {len(data)}", level="DEBUG")
            
            client.close()
            return data
            
        except ServerSelectionTimeoutError as e:
            # Timeout al seleccionar servidor (MongoDB no responde)
            if attempt < max_retries - 1:
                delay = 2 ** attempt  # Backoff: 1s, 2s, 4s
                log_print(
                    f"⚠️ MongoDB timeout (servidor no responde) - Node: {node_id} - Reintento {attempt + 1}/{max_retries} en {delay}s",
                    level="WARNING"
                )
                time.sleep(delay)
                continue
            else:
                # Último intento falló - degradación graceful
                log_print(
                    f"❌ MongoDB inaccesible después de {max_retries} intentos - Node: {node_id} - Degradación graceful activada",
                    level="ERROR",
                    error_code=996
                )
                
                # Crear alerta 996
                try:
                    create_alert(
                        is_error=1,
                        is_admin=True,
                        zone=None,
                        error_code=996,
                        description=(
                            f"MongoDB inaccesible después de {max_retries} reintentos - "
                            f"Timeout al seleccionar servidor - Node: {node_id} - "
                            f"Degradación graceful: Procesamiento continúa sin datos de sensores - "
                            f"Error: {str(e)[:150]}{'...' if len(str(e)) > 150 else ''}"
                        ),
                        priority=2  # WARNING
                    )
                    log_print(f"⚠️ Alerta Error 996 creada: MongoDB degradado", "WARNING")
                except Exception as alert_error:
                    log_print(f"⚠️ Error al crear alerta 996: {str(alert_error)}", level="WARNING")
                
                # Retornar lista vacía (degradación graceful)
                return []
                
        except ConnectionFailure as e:
            # Fallo de conexión a MongoDB
            if attempt < max_retries - 1:
                delay = 2 ** attempt
                log_print(
                    f"⚠️ MongoDB fallo de conexión - Node: {node_id} - Reintento {attempt + 1}/{max_retries} en {delay}s",
                    level="WARNING"
                )
                time.sleep(delay)
                continue
            else:
                log_print(
                    f"❌ MongoDB fallo de conexión después de {max_retries} intentos - Node: {node_id} - Degradación graceful",
                    level="ERROR",
                    error_code=996
                )
                
                # Crear alerta 996
                try:
                    create_alert(
                        is_error=1,
                        is_admin=True,
                        zone=None,
                        error_code=996,
                        description=(
                            f"MongoDB fallo de conexión después de {max_retries} reintentos - "
                            f"Node: {node_id} - Degradación graceful: Procesamiento continúa sin datos de sensores - "
                            f"Error: {str(e)[:150]}{'...' if len(str(e)) > 150 else ''}"
                        ),
                        priority=2
                    )
                    log_print(f"⚠️ Alerta Error 996 creada: MongoDB degradado", "WARNING")
                except Exception as alert_error:
                    log_print(f"⚠️ Error al crear alerta 996: {str(alert_error)}", level="WARNING")
                
                return []
                
        except OperationFailure as e:
            # Error de operación (autenticación, permisos, etc.)
            log_print(
                f"❌ MongoDB error de operación - Node: {node_id} - Error: {str(e)[:100]}",
                level="ERROR",
                error_code=996
            )
            
            # Crear alerta 996
            try:
                create_alert(
                    is_error=1,
                    is_admin=True,
                    zone=None,
                    error_code=996,
                    description=(
                        f"MongoDB error de operación (autenticación/permisos) - "
                        f"Node: {node_id} - Degradación graceful: Procesamiento continúa sin datos de sensores - "
                        f"Error: {str(e)[:150]}{'...' if len(str(e)) > 150 else ''}"
                    ),
                    priority=2
                )
                log_print(f"⚠️ Alerta Error 996 creada: MongoDB degradado", "WARNING")
            except Exception as alert_error:
                log_print(f"⚠️ Error al crear alerta 996: {str(alert_error)}", level="WARNING")
            
            # No reintentar errores de operación (no son temporales)
            return []
            
        except PyMongoError as e:
            # Otros errores de PyMongo
            if attempt < max_retries - 1:
                delay = 2 ** attempt
                log_print(
                    f"⚠️ MongoDB error PyMongo - Node: {node_id} - Reintento {attempt + 1}/{max_retries} en {delay}s - Error: {str(e)[:50]}",
                    level="WARNING"
                )
                time.sleep(delay)
                continue
            else:
                log_print(
                    f"❌ MongoDB error PyMongo después de {max_retries} intentos - Node: {node_id} - Degradación graceful",
                    level="ERROR",
                    error_code=996
                )
                
                # Crear alerta 996
                try:
                    create_alert(
                        is_error=1,
                        is_admin=True,
                        zone=None,
                        error_code=996,
                        description=(
                            f"MongoDB error después de {max_retries} reintentos - "
                            f"Node: {node_id} - Degradación graceful: Procesamiento continúa sin datos de sensores - "
                            f"Error: {str(e)[:150]}{'...' if len(str(e)) > 150 else ''}"
                        ),
                        priority=2
                    )
                    log_print(f"⚠️ Alerta Error 996 creada: MongoDB degradado", "WARNING")
                except Exception as alert_error:
                    log_print(f"⚠️ Error al crear alerta 996: {str(alert_error)}", level="WARNING")
                
                return []
                
        except Exception as e:
            # Error inesperado
            log_print(
                f"❌ MongoDB error inesperado - Node: {node_id} - Error: {str(e)[:100]}",
                level="ERROR",
                error_code=996
            )
            log_exception(e, "Error inesperado en MongoDB", {'node_id': node_id})
            
            # Crear alerta 996
            try:
                create_alert(
                    is_error=1,
                    is_admin=True,
                    zone=None,
                    error_code=996,
                    description=(
                        f"MongoDB error inesperado - "
                        f"Node: {node_id} - Degradación graceful: Procesamiento continúa sin datos de sensores - "
                        f"Error: {str(e)[:150]}{'...' if len(str(e)) > 150 else ''}"
                    ),
                    priority=2
                )
                log_print(f"⚠️ Alerta Error 996 creada: MongoDB degradado", "WARNING")
            except Exception as alert_error:
                log_print(f"⚠️ Error al crear alerta 996: {str(alert_error)}", level="WARNING")
            
            return []
    
    # No debería llegar aquí, pero por seguridad
    log_print(f"❌ MongoDB: Reintentos agotados - Node: {node_id} - Degradación graceful", level="ERROR")
    return []


def load_and_prepare_data(items, sensors):
    df = json_normalize(items)
    df.columns = df.columns.str.replace('payload.', '')
    
    try:
        df = df.drop(columns=['utc'])
    except:
        pass

    if len(sensors) > 1:
        columns = [sensor.code for sensor in sensors] + ['UTC']
    else:
        if str(sensors[0].sensor_type.sensor_type) != 'spraying-irrigation-community':
            columns = [sensor.code for sensor in sensors] + ['UTC']
        else:
            columns = [sensor.code for sensor in sensors] + ['UTC'] + ['volumen']

    all_columns = list(df.columns.values)
    delete_columns = list(set(all_columns) - set(columns))
    df = df.drop(columns=delete_columns)

    df = df.replace('null', pd.np.nan)

    # non-numeric columns
    non_numeric_cols = {'wind_direction', 'wind_alert'}
    if non_numeric_cols.intersection(columns):
        columns = list(set(columns) - non_numeric_cols)

    # Filter columns to only those that exist in the DataFrame
    existing_columns = [col for col in columns if col in df.columns]
    
    # numeric columns - only for columns that exist
    df[existing_columns] = df[existing_columns].apply(pd.to_numeric)


    df = df.set_index('UTC')

    # Convert UTC timestamps to datetime
    dates = df.index.tolist()
    new_dates = [datetime.fromtimestamp(x) for x in dates]
    df.index = new_dates

    return df

def handle_irradiance(df):
    if Col.irradiance in df.columns:
        df[Col.irradiance][df[Col.irradiance] < 0] = 0
    return df

def handle_precipitation(df):
    if Col.precipitation in df.columns:
        df[Col.precipitation] = round(df[Col.precipitation], 2)
        # Save the diff to a new column to get the "decumulated" values
        df[Col.precipitation_simple] = df[Col.precipitation].diff()
        # Copy the first value (diff places a NaN in the first row)
        df.loc[df.index[0], Col.precipitation_simple] = df[Col.precipitation].iloc[0]
    return df


def handle_serialize(df, serialize):
    # Change NaN to None -> to serialize json
    if serialize:
        df = df.where((pd.notnull(df)), None)
    return df

def handle_delete_null(df, delete_null):
    # Delete columns with NaN in all columns
    if delete_null:
        df = df.dropna(subset=df.columns, how='all')
    return df


def get_savgol_params(df, window_size=19, polyorder_default=4):
    window_length = min(window_size, df.shape[0] - 1)
    polyorder = min(polyorder_default, window_length - 1)

    if window_length % 2 == 0:
        window_length -= 1
        polyorder = min(polyorder_default, window_length - 1)

    return window_length, polyorder

def apply_savgol_filter(df, column_name, window_size=19, polyorder_default=4):
    if column_name not in df.columns:
        raise ValueError(f"Column '{column_name}' not found in DataFrame.")

    window_length, polyorder = get_savgol_params(df, window_size, polyorder_default)

    df[column_name] = savgol_filter(df[column_name], window_length=window_length, polyorder=polyorder)

    return df


def get_sensors_data(farmland,
                     sensors,
                     items,
                     serialize=True,
                     delete_null=True):
    """
    Get DynamoDB items and return a DF only with the sensors' data required
    with the farmland frequency applied (every X mins), etc.
    :param farmland: Farmland
    :param sensors: Database sensors
    :param items: DynamoDB items
    :param serialize: Return df ready to serialize
    :param delete_null: Delete all rows with nulls
    :return:
    """
    global time_interest_region

    # Load and prepare data
    df = load_and_prepare_data(items, sensors)

    # Get frequency granularity per farmland
    freq = farmland.frequency
    '{}Min'.format(freq)

    # Irradiance negative values set to 0
    df = handle_irradiance(df)

    # Precipitation cumsum reseted daily
    df = handle_precipitation(df)

    df = handle_delete_null(df, delete_null=delete_null)

    df = handle_serialize(df, serialize=serialize)

    i = 0
    check_1 = 0
    check_2 = 0
    check_3 = 0
    df.sort_index()
    for sensor in sensors:
        if str(sensor.sensor_type.sensor_type
               ) == 'irrigation' and 'Volumen_m3' in df:
            df, sensor, check_1, time_interest_region = get_irrigation(df, sensor)

        elif str(sensor.sensor_type.sensor_type
                 ) == 'drainage' and 'Vol_drenaje' in df:
            df, sensor, check_2 = get_drainage(df, sensor)

        elif str(sensor.sensor_type.sensor_type
                 ) == 'spraying-irrigation' and 'Volumen_m3' in df:
            df, sensor, check_1 = get_spraying_irrigation(df, sensor)

        elif str(sensor.sensor_type.sensor_type
                 ) == 'spraying-drainage' and 'Vol_drenaje' in df:
            df, sensor, check_2 = get_spraying_drainage(df, sensor)

        elif str(
                sensor.sensor_type.sensor_type
        ) == 'spraying-irrigation-community' and 'superficie' in df and 'volumen' in df:
            df, sensor, check_3 = get_spraying_irrigation_community(df, sensor)

        elif str(sensor.sensor_type.sensor_type) == 'humidity':
            if 'humidity' in df:
                if sensor.sensor_type.filter:
                    df = apply_savgol_filter(df, 'humidity')
                df["humidity"] = df['humidity'].round(decimals=2)

            if 'humidity_0' in df:
                if sensor.sensor_type.filter:
                    df = apply_savgol_filter(df, 'humidity_0')
                df["humidity_0"] = df['humidity_0'].round(decimals=2)
        elif str(sensor.sensor_type.sensor_type
                 ) == 'temperature' and 'TempC_SHT' in df:
            if sensor.sensor_type.filter:
                df = apply_savgol_filter(df, 'TempC_SHT')
            df["TempC_SHT"] = df['TempC_SHT'].round(decimals=2)

        elif str(sensor.sensor_type.sensor_type
                 ) == 'temperature' and 'temperature' in df:
            if sensor.sensor_type.filter:
                df = apply_savgol_filter(df, 'temperature')
            df["temperature"] = df['temperature'].round(decimals=2)

        elif str(sensor.sensor_type.sensor_type
                 ) == 'rel-humidity' and 'Hum_SHT' in df:
            if sensor.sensor_type.filter:
                df = apply_savgol_filter(df, 'Hum_SHT')
            df["Hum_SHT"] = df['Hum_SHT'].round(decimals=2)

        elif str(sensor.sensor_type.sensor_type
                 ) == 'rel-humidity' and 'humidity_0' in df:
            if sensor.sensor_type.filter:
                df = apply_savgol_filter(df, 'humidity_0')
            df["humidity_0"] = df['humidity_0'].round(decimals=2)

        elif str(sensor.sensor_type.sensor_type
                 ) == 'irradiance' and 'radiation' in df:
            if sensor.sensor_type.filter:
                df = apply_savgol_filter(df, 'radiation')
            df["radiation"] = df['radiation'].round(decimals=2)

        elif str(sensor.sensor_type.sensor_type
                 ) == 'irrigation-time' and 'Tiempo_riego_min' in df:
            if df["Tiempo_riego_min"].tolist()[0] is not None:
                df = irrigation_time_filter(df)

        elif str(sensor.sensor_type.sensor_type
                 ) == 'precipitation' and 'input0_pulse' in df:
            if df["input0_pulse"].tolist()[0] is not None:
                df["input0_pulse"] = precipitation_filter(df)

        elif str(sensor.sensor_type.sensor_type
                 ) == 'wind-speed' and 'wind_speed' in df:
            df['wind_speed'] = df['wind_speed'].round(2)

        elif str(sensor.sensor_type.sensor_type
                 ) == 'wind-direction' and 'wind_direction' in df:
            df['wind_direction'] = get_wind_direction(df)

        elif (str(sensor.sensor_type.sensor_type) == 'conductivity' or str(sensor.sensor_type.sensor_type) == 'conductivity_drainage') and ('conductivity_0' in df):
            print(f"DEBUG CONDUCTIVITY: Procesando sensor conductivity_0 - Sensor: {sensor.sensor_type.sensor_type}, Node: {sensor.node.code if sensor.node else 'None'}")
            print(f"DEBUG CONDUCTIVITY: Datos de entrada conductivity_0 - Total filas: {len(df)}, Valores no nulos: {df['conductivity_0'].notna().sum()}")
            if df["conductivity_0"].tolist()[0] is not None and len(time_interest_region) > 0:
                try:
                    df['conductivity_0'] = df['conductivity_0'].round(2)
                    print(f"DEBUG CONDUCTIVITY: Redondeo aplicado a conductivity_0")
                except:
                    print(f"DEBUG CONDUCTIVITY: Error al redondear conductivity_0")
                    pass

                if df["conductivity_0"].tolist()[0] is not None:
                    if sensor.sensor_type.filter:
                        print(f"DEBUG CONDUCTIVITY: Aplicando filtro conductivity_filter1 - time_interest_region: {len(time_interest_region)} puntos")
                        df = conductivity_filter1(df, time_interest_region)
                        print(f"DEBUG CONDUCTIVITY: Filtro conductivity_filter1 aplicado - Filas después: {len(df)}")
                    else:
                        print(f"DEBUG CONDUCTIVITY: Sensor sin filtro activado")
            else:
                print(f"DEBUG CONDUCTIVITY: No se procesa conductivity_0 - Valor nulo o sin time_interest_region")
        
        elif (str(sensor.sensor_type.sensor_type) == 'conductivity_drainage' or str(sensor.sensor_type.sensor_type) == 'conductivity') and ('ce_mV' in df):
            print(f"DEBUG CONDUCTIVITY: Procesando sensor ce_mV - Sensor: {sensor.sensor_type.sensor_type}, Node: {sensor.node.code if sensor.node else 'None'}")
            print(f"DEBUG CONDUCTIVITY: Datos de entrada ce_mV - Total filas: {len(df)}, Valores no nulos: {df['ce_mV'].notna().sum()}")
            try:
                df['ce_mV'] = df['ce_mV'].round(2)
                print(f"DEBUG CONDUCTIVITY: Redondeo aplicado a ce_mV")
            except:
                print(f"DEBUG CONDUCTIVITY: Error al redondear ce_mV")
                pass

            if df["ce_mV"].tolist()[0] is not None and len(
                    time_interest_region) > 0:
                if sensor.sensor_type.filter:
                    print(f"DEBUG CONDUCTIVITY: Aplicando filtro conductivity_filter - time_interest_region: {len(time_interest_region)} puntos")
                    df = conductivity_filter(df, time_interest_region)
                    print(f"DEBUG CONDUCTIVITY: Filtro conductivity_filter aplicado - Filas después: {len(df)}")
                else:
                    print(f"DEBUG CONDUCTIVITY: Sensor sin filtro activado")
            else:
                print(f"DEBUG CONDUCTIVITY: No se procesa ce_mV - Valor nulo o sin time_interest_region")
        i = i + 1

    if check_1 is 1:
        if 'Volumen_m3' in df.columns:
            del df['Volumen_m3']
    if check_2 is 1:
        if 'Vol_drenaje' in df.columns:
            del df['Vol_drenaje']
    if check_3 is 1:
        #del df['superficie']
        if (len(sensors) == 1):
            del df['volumen']

    # Replace negative values
    df[df < 0] = 0
    # Round values
    df = df.round(2)
    return df

            

def get_sensors_data_full(farmland,
                          sensors,
                          items,
                          serialize=True,
                          delete_null=True):
    """
    Get DynamoDB items and return a DF only with the sensors' data required
    with the farmland frequency applied (every X mins), etc.
    :param farmland: Farmland
    :param sensors: Database sensors
    :param items: DynamoDB items
    :param serialize: Return df ready to serialize
    :param delete_null: Delete all rows with nulls
    :return:
    """
    global time_interest_region_full

    # Load and prepare data
    df = load_and_prepare_data(items, sensors)

    # Get frequency granularity per farmland
    freq = farmland.frequency
    '{}Min'.format(freq)

    # Irradiance negative values set to 0
    df = handle_irradiance(df)

    # Precipitation cumsum reseted daily
    df = handle_precipitation(df)

    df = handle_delete_null(df, delete_null=delete_null)

    df = handle_serialize(df, serialize=serialize)

    i = 0
    check_1 = 0
    check_2 = 0
    check_3 = 0
    for sensor in sensors:
        if str(sensor.sensor_type.sensor_type
               ) == 'irrigation' and 'Volumen_m3' in df:
            df, sensor, check_1, time_interest_region_full = get_irrigation(
                df, sensor)

        elif str(sensor.sensor_type.sensor_type
                 ) == 'drainage' and 'Vol_drenaje' in df:
            df, sensor, check_2 = get_drainage(df, sensor)

        elif str(sensor.sensor_type.sensor_type
                 ) == 'spraying-irrigation' and 'Volumen_m3' in df:
            df, sensor, check_1 = get_spraying_irrigation(df, sensor)

        elif str(sensor.sensor_type.sensor_type
                 ) == 'spraying-drainage' and 'Vol_drenaje' in df:
            df, sensor, check_2 = get_spraying_drainage(df, sensor)

        elif str(
                sensor.sensor_type.sensor_type
        ) == 'spraying-irrigation-community' and 'superficie' in df and 'volumen' in df:
            df, sensor, check_3 = get_spraying_irrigation_community(df, sensor)

        elif str(sensor.sensor_type.sensor_type) == 'humidity':
            if 'humidity' in df:
                df["humidity"] = df['humidity'].round(decimals=2)

            if 'humidity_0' in df:
                df["humidity_0"] = df['humidity_0'].round(decimals=2)

        elif str(sensor.sensor_type.sensor_type
                 ) == 'temperature' and 'TempC_SHT' in df:
            df["TempC_SHT"] = df['TempC_SHT'].round(decimals=2)

        elif str(sensor.sensor_type.sensor_type
                 ) == 'rel-humidity' and 'Hum_SHT' in df:
            df["Hum_SHT"] = df['Hum_SHT'].round(decimals=2)

        elif str(sensor.sensor_type.sensor_type
                 ) == 'irrigation-time' and 'Tiempo_riego_min' in df:
            if df["Tiempo_riego_min"].tolist()[0] is not None:
                df = irrigation_time_filter(df)

        elif str(sensor.sensor_type.sensor_type
                 ) == 'precipitation' and 'input0_pulse' in df:
            if df["input0_pulse"].tolist()[0] is not None:
                df["input0_pulse"] = precipitation_filter(df)

        elif str(sensor.sensor_type.sensor_type
                 ) == 'wind-speed' and 'wind_speed' in df:
            df['wind_speed'] = df['wind_speed'].round(2)

        elif str(sensor.sensor_type.sensor_type
                 ) == 'wind-direction' and 'wind_direction' in df:
            df['wind_direction'] = get_wind_direction(df)
            #df['wind_direction'] = df['wind_direction'].round()

        elif (str(sensor.sensor_type.sensor_type) == 'conductivity' or str(sensor.sensor_type.sensor_type) == 'conductivity_drainage') and ('conductivity_0' in df) and (df["conductivity_0"].tolist()[0] is not None):
            df['conductivity_0'] = df['conductivity_0'].round(2)

        elif (str(sensor.sensor_type.sensor_type) == 'conductivity_drainage' or str(sensor.sensor_type.sensor_type) == 'conductivity') and ('ce_mV' in df) and (df["ce_mV"].tolist()[0] is not None):
            df['ce_mV'] = df['ce_mV'].round(2)

        i = i + 1

    if check_1 is 1:
        if 'Volumen_m3' in df.columns:
            del df['Volumen_m3']
    if check_2 is 1:
        if 'Vol_drenaje' in df.columns:
            del df['Vol_drenaje']
    if check_3 is 1:
        #del df['superficie']
        if (len(sensors) == 1):
            del df['volumen']

    # Replace negative values
    # df[df < 0] = 0
    # Round values
    df = df.round(2)
    return df


def get_irrigation(df, sensor):
    data = df['Volumen_m3'].tolist()
    dates = df.index.tolist()
    data2 = []
    dates2 = []
    interest_region = []
    aux = data[0] * 1000
    i = 0
    pending = 0
    accumulate_value = 0
    save_date = None
    date_index = dates[0]
    value_added = 0

    # Precalculated Irrigation_Vol
    for value in data:
        if i == 0:
            new_value = aux

        else:
            new_value = value * 1000
            if aux != new_value:
                aux_var = new_value - aux
                accumulate_value = accumulate_value + aux_var
                # Use the timestamp when irrigation STARTED, not when it ended
                if save_date is None:  # First difference detected - mark irrigation start
                    save_date = dates[i]
                pending = pending + 1

            else:
                if pending > 0:
                    data2.append(accumulate_value)
                    dates2.append(save_date)
                    interest_region.append(save_date)
                    pending = 0
                    accumulate_value = 0
                    save_date = None
                    value_added = value_added + 1
            if i + 1 < len(dates):
                if date_index.day != dates[i + 1].day:
                    # Only add 0 for days without events if there's no pending irrigation
                    # This prevents duplicate entries when irrigation events are detected
                    # at the end of a day and finalized the next day
                    if value_added == 0 and pending == 0:
                        data2.append(0)
                        if i <= 1:
                            dates2.append(dates[0])
                        else:
                            dates2.append(dates[i])
                    value_added = 0
                    date_index = dates[i + 1]
        i = i + 1
        aux = new_value

    if pending > 0:
        data2.append(accumulate_value)
        dates2.append(save_date)
        interest_region.append(save_date)

    df2 = pd.DataFrame()
    df2['Volumen_m3_I'] = data2
    df2['index'] = dates2
    df2 = df2.set_index('index')
    sensor.code = 'Volumen_m3_I'
    check_1 = 0
    interest_region.sort()
    
    return df2, sensor, check_1, interest_region


def get_drainage(df, sensor):
    data = df['Vol_drenaje'].tolist()
    dates = df.index.tolist()
    dates2 = []
    data2 = []
    aux = 0
    contador = 0
    fakeJumps = 0
    for value in data:
        if value is not None:
            aux_float = round(value, 2)
            if aux != aux_float:
                data2.append(aux_float)
                dates2.append(dates[contador])
            else:
                data2.append(aux)
                dates2.append(dates[contador])
            aux = aux_float

        else:
            data2.append(aux)
            dates2.append(dates[contador])

        contador = contador + 1

    df['Vol_drenaje_D'] = data2
    sensor.code = 'Vol_drenaje_D'
    check_2 = 1
    return df, sensor, check_2

def get_spraying_irrigation(df, sensor):
    # Extract volume data and timestamps as lists
    volumes = df['Volumen_m3'].tolist()
    timestamps = df.index.tolist()

    # Get effective irrigation area from node's specific zone
    group = Group.objects.filter(nodes=sensor.node).first()
    if group and group.zone:
        irrigation_area = group.zone.effective_area_irrigation
    else:
        # Fallback to first zone if no group relationship exists
        zones = Zone.objects.filter(farmland=sensor.node.farmland)
        irrigation_area = zones[0].effective_area_irrigation

    # Initialize dictionaries to store results per day
    daily_volumes = {}
    daily_irrigation_sheets = []
    irrigation_dates = []
    
    # Detection variables for tracking irrigation events across midnight
    previous_volume = None
    pending_events = []  # Track events that need to be assigned to a day
    
    # Process data sequentially to detect events that cross midnight
    for i, (timestamp, volume) in enumerate(zip(timestamps, volumes)):
        current_day = timestamp.date()
        
        if volume is not None and previous_volume is not None and volume > previous_volume:
            # Irrigation event detected
            diff = volume - previous_volume
            pending_events.append({
                'timestamp': timestamp,
                'volume': diff,
                'day': current_day
            })
            
            # Check if this completes an irrigation event (volume plateaus)
            # Look ahead to see if volume increases continue
            is_event_complete = True
            if i < len(volumes) - 1:
                next_volume = volumes[i + 1]
                if next_volume is not None and next_volume > volume:
                    is_event_complete = False
            
            if is_event_complete and pending_events:
                # Assign the entire accumulated volume to the day where the event started
                event_start_day = pending_events[0]['day']
                total_event_volume = sum(event['volume'] for event in pending_events)
                
                if event_start_day not in daily_volumes:
                    daily_volumes[event_start_day] = 0
                daily_volumes[event_start_day] += total_event_volume
                
                pending_events = []
        
        previous_volume = volume
    
    # Handle any remaining pending events
    if pending_events:
        event_start_day = pending_events[0]['day']
        total_event_volume = sum(event['volume'] for event in pending_events)
        
        if event_start_day not in daily_volumes:
            daily_volumes[event_start_day] = 0
        daily_volumes[event_start_day] += total_event_volume
    
    # Get all unique days from timestamps to ensure we have entries for all days
    all_days = sorted(set(timestamp.date() for timestamp in timestamps))
    
    # Calculate irrigation sheets for all days (0.0 for days without irrigation)
    for day in all_days:
        if day in daily_volumes:
            accumulated_volume = daily_volumes[day]
            irrigation_sheet = round(accumulated_volume * 10000 / irrigation_area, 2)
        else:
            # For days without irrigation events (constant values), return 0.0
            irrigation_sheet = 0.0
        
        irrigation_dates.append(day)
        daily_irrigation_sheets.append(irrigation_sheet)

    # Create a DataFrame with the calculated irrigation sheets
    result_df = pd.DataFrame()
    result_df['Volumen_m3_SI'] = daily_irrigation_sheets
    result_df['index'] = irrigation_dates
    result_df = result_df.set_index('index')
    
    # Update sensor metadata with the calculated data
    sensor.code = 'Volumen_m3_SI'
    status_check = 1  # Changed to 1 since we always return data now

    # Return the results along with the updated sensor and success code
    return result_df, sensor, status_check


def get_spraying_drainage(drainage_df, sensor, timestamp_adjustment_seconds = 3600):
    # Convert column 'Vol_drenaje' to a list of values and extract the index as a list of dates
    drainage_values = drainage_df['Vol_drenaje'].tolist()
    timestamps = drainage_df.index.tolist()

    # Lists to store the calculated spraying drainage values and their corresponding dates
    calculated_drainage = []
    calculated_dates = []

    # Retrieve the effective drainage area from the node's specific zone
    group = Group.objects.filter(nodes=sensor.node).first()
    if group and group.zone:
        effective_drainage_area = group.zone.effective_area_drainage
    else:
        # Fallback to first zone if no group relationship exists
        zones = Zone.objects.filter(farmland=sensor.node.farmland)
        effective_drainage_area = zones[0].effective_area_drainage

    # Variables for accumulation and tracking changes
    daily_spraying_drainage = 0
    reference_value = drainage_values[0]

    # Adjust timestamps
    for i in range(len(timestamps) - 1):
        adjusted_timestamp = timestamps[i].timestamp() + timestamp_adjustment_seconds
        timestamps[i] = datetime.fromtimestamp(adjusted_timestamp)

    # Initialize the first date for daily comparison
    current_day = timestamps[0].day

    # Iterate over the timestamps and drainage values
    for i in range(len(timestamps) - 1):
        current_value = drainage_values[i]

        # Skip if the current drainage value is None
        if current_value is None:
            continue

        # Process values within the same day
        if current_day == timestamps[i].day:

            # Check for significant drop indicating potential spraying activity
            if drainage_values[i - 1] - current_value > 5 and current_day == timestamps[i - 1].day:
                difference = drainage_values[i - 1] - reference_value

                if difference > 0:
                    daily_spraying_drainage += difference

                # Update the reference value for future calculations within the same day
                reference_value = current_value

            # Check if it's the end of the day or the last data point
            if current_day != timestamps[i + 1].day or i + 1 == len(timestamps) - 1:
                difference = current_value - reference_value

                if difference > 0:
                    daily_spraying_drainage += difference

                # Adjust and store the calculated spraying drainage value
                adjusted_drainage = round(daily_spraying_drainage * 10 / effective_drainage_area, 2)
                calculated_drainage.append(adjusted_drainage)

                # Drop the time
                date_without_time = timestamps[i].date()
                calculated_dates.append(date_without_time)

                # Prepare for the next day
                current_day = timestamps[i + 1].day
                reference_value = current_value
                daily_spraying_drainage = 0

    # Create a new DataFrame with the adjusted spraying drainage values and dates
    adjusted_drainage_df = pd.DataFrame()
    adjusted_drainage_df['Vol_drenaje_SD'] = calculated_drainage
    adjusted_drainage_df['index'] = calculated_dates
    adjusted_drainage_df = adjusted_drainage_df.set_index('index')

    # Update the sensor's code attribute and return results
    sensor.code = 'Vol_drenaje_SD'
    status_check = 0

    return adjusted_drainage_df, sensor, status_check


def get_spraying_irrigation_community(df, sensor):
    data = df['superficie'].tolist()
    data1 = df['volumen'].tolist()
    data_res = []

    for i in range(len(data)):
        value = round(data1[i] / data[i], 2)
        data_res.append(value)
    df['volumen_SI_PCR'] = data_res
    sensor.code = 'volumen_SI_PCR'
    check_3 = 1
    return df, sensor, check_3


def irrigation_time_filter(df):
    df.sort_index()
    data = df['Tiempo_riego_min'].tolist()
    dates = df.index.tolist()
    data2 = []
    dates2 = []
    aux = data[0]
    last_temp = 0
    last_date = None
    index = 0
    pending = 0
    date_index = dates[0]
    value_added = 0

    for value in data:
        if aux != value:
            if aux < value:
                temp = value - aux
                if 5 < temp < 120:
                    last_temp = last_temp + temp
                    last_date = dates[index]
                    pending = pending + 1

            elif aux > value:
                temp = (254 - aux) + value
                if 5 < temp < 120:
                    last_temp = last_temp + temp
                    last_date = dates[index]
                    pending = pending + 1

        else:
            if pending > 0:
                data2.append(last_temp)
                dates2.append(last_date)
                last_date = None
                last_temp = 0
                pending = 0
                value_added = value_added + 1

        if date_index.day != dates[index].day:
            if value_added == 0:
                data2.append(0)
                dates2.append(dates[index - 2])
            value_added = 0
            date_index = dates[index]

        aux = value
        index = index + 1

    if pending > 0:
        data2.append(last_temp)
        dates2.append(last_date)

    df2 = pd.DataFrame()
    df2['Tiempo_riego_min'] = data2
    df2['index'] = dates2
    df2 = df2.set_index('index')

    return df2


def precipitation_filter(df):
    data = df['input0_pulse'].tolist()
    data2 = []
    aux = data[0]

    for value in data:
        if aux != value:
            if aux < value:
                temp = value - aux
                if temp > 30:
                    data2.append(0)
                else:
                    data2.append(temp)

            elif aux > value:
                temp = (254 - aux) + value
                if temp > 30:
                    data2.append(0)
                else:
                    data2.append(temp)
        else:
            data2.append(0)
        aux = value

    df['input0_pulse'] = data2

    return df['input0_pulse']


def conductivity_filter(df, interest_region):
    """
    Filters conductivity data based on regions of interest and time difference constraints.
    Returns a DataFrame with filtered values.
    """
    # Ensure the DataFrame is sorted by index (dates)
    df.sort_index()

    # Extract conductivity data and dates
    conductivity_values = df['ce_mV'].tolist()
    timestamps = df.index.tolist()

    # Lists to store the filtered results
    filtered_conductivity = []
    filtered_dates = []

    # Initialize indexes and tracking variables
    current_index = 0
    interest_index = 0
    previous_value = 0
    time_difference_minutes = 0

    # Remove duplicates from interest_region and sort it
    interest_region = sorted(set(interest_region))

    # Iterate over the conductivity values
    for current_value in conductivity_values:
        # Ensure there are still interest points to compare
        if len(interest_region) > interest_index:
            # Compare the current timestamp with the current region of interest
            if timestamps[current_index] < interest_region[interest_index]:
                # Calculate the time difference in minutes
                time_difference_minutes = (interest_region[interest_index] - timestamps[current_index]).total_seconds() / 60.0
                previous_value = current_value
            else:
                # If the time difference is less than 240 minutes (4 hours), keep the previous value
                if time_difference_minutes < 240:
                    filtered_conductivity.append(previous_value)
                    filtered_dates.append(timestamps[current_index - 1])
                # Move to the next region of interest
                interest_index += 1

        # Move to the next data point
        current_index += 1

    # Create a new DataFrame with the filtered data
    filtered_df = pd.DataFrame()
    filtered_df['ce_mV'] = filtered_conductivity
    filtered_df['index'] = filtered_dates
    filtered_df = filtered_df.set_index('index')

    return filtered_df


def conductivity_filter1(df, interest_region):
    """
    Filters conductivity data based on regions of interest and time difference constraints.
    Applies an additional condition to handle conductivity values greater than 1.3.
    Returns a DataFrame with filtered values.
    """
    # Ensure the DataFrame is sorted by index (dates)
    df.sort_index()

    # Extract conductivity data and dates
    conductivity_values = df['conductivity_0'].tolist()
    timestamps = df.index.tolist()

    # Lists to store the filtered results
    filtered_conductivity = []
    filtered_dates = []

    # Initialize indexes and tracking variables
    current_index = 0
    interest_index = 0
    previous_value = 0
    time_difference_minutes = 0

    # Remove duplicates from interest_region and sort it
    interest_region = sorted(set(interest_region))

    # Iterate over the conductivity values
    for current_value in conductivity_values:
        # Ensure there are still interest points to compare
        if len(interest_region) > interest_index:
            # Compare the current timestamp with the current region of interest
            if timestamps[current_index] < interest_region[interest_index]:
                # Calculate the time difference in minutes
                time_difference_minutes = (interest_region[interest_index] - timestamps[current_index]).total_seconds() / 60.0
                previous_value = current_value
            else:
                # If the time difference is less than 240 minutes (4 hours), apply conditions to store the value
                if time_difference_minutes < 240:
                    # Apply additional condition for conductivity values greater than 1.3
                    if previous_value > 1.3 and len(filtered_conductivity) > 0:
                        # Repeat the last stored value to smooth out the anomaly
                        filtered_conductivity.append(filtered_conductivity[-1])
                    else:
                        filtered_conductivity.append(previous_value)

                    filtered_dates.append(timestamps[current_index - 1])
                # Move to the next region of interest
                interest_index += 1

        # Move to the next data point
        current_index += 1

    # Create a new DataFrame with the filtered data
    filtered_df = pd.DataFrame()
    filtered_df['conductivity_0'] = filtered_conductivity
    filtered_df['index'] = filtered_dates
    filtered_df = filtered_df.set_index('index')

    return filtered_df

def get_wind_direction(df):
    data = df['wind_direction'].tolist()
    dates = df.index.tolist()
    data2 = []

    for x in range(len(dates)):
        value = data[x] * 5000 / 360
        if value <= 178:
            data2.append(1)
        elif 178 > value <= 535:
            data2.append(2)
        elif 535 > value <= 1072:
            data2.append(3)
        elif 1072 > value <= 1790:
            data2.append(4)
        elif 1790 > value <= 2505:
            data2.append(5)
        elif 2505 > value <= 3220:
            data2.append(6)
        elif 3220 > value <= 3934:
            data2.append(7)
        elif 3934 > value <= 4645:
            data2.append(8)
        elif 4645 > value <= 5000:
            data2.append(1)

    df2 = pd.DataFrame()
    df2['wind_direction'] = data2
    df2['index'] = dates
    df2 = df2.set_index('index')

    return df2


def analog_filter(data, level):
    data2 = []
    index = 0
    i = 0
    aux = 1

    while i < level:
        data2 = []
        index = 0

        for value in data:
            if i < index < (len(data) - aux):
                if value > data[index - aux] and value > data[index + aux]:
                    data2.append(data[index - aux])
                elif value < data[index - aux] and value < data[index + aux]:
                    data2.append(data[index - aux])
                else:
                    data2.append(value)
            else:
                data2.append(value)
            index = index + 1

        data = data2
        i = i + 1
        aux = i + 1

    return data2


def get_evapotranspiration_kpi(df):
    """
    Get Evapotranspiration value from df with irradiance and temperature columns

      ----------------------------------------------------------------
    |  ETo = 0.0023*Ra (Tmed + 17.78) * (Tmax – Tmin ) ^ 0.5*1/2.45 |
    ----------------------------------------------------------------
        Only with irradiance > 0

    Ra0: Ra W/m2*0,0864 -> Ra MJ/m2  (conversion)
    Ra: Avg(Radiation) in MJ/m2
    T: Temperature
        Tmed: Average T value
        Tmax: Maximum T value
        Tmin: Minimum T value

    :param df:
    :return: kpi value
    """

    if df.empty or Col.irradiance not in df.columns or Col.temperature not in df.columns:
        return '-'

    df = df[df[Col.irradiance] > 0]

    if df.empty:
        return 0

    tmax = df[Col.temperature].max()
    tmin = df[Col.temperature].min()
    tmed = df[Col.temperature].mean()
    ra = df[Col.irradiance].mean() * 0.0864

    kpi = 0.0023 * ra * (tmed + 17.78) * (tmax - tmin)**(0.5 * (1 / 2.45))

    return round(kpi, 2)


def get_evapotranspiration_df(df, et_col, temp_col, irra_col, granularity='D'):
    """
    Calculate a df with ET, calculating min, max and avg temp and irradiance with the granularity
    passed
    :param df:
    :param et_col: Evapotranspiration column name
    :param temp_col: Temperature column name
    :param irra_col: Irradiance column name
    :param granularity: Hours or Days -> H, D. Default 'D'
    :return: Dataframe with a new column nodecode_evapotranspiration
    """
    new_df = pd.DataFrame()

    new_df[irra_col] = df[irra_col].apply(pd.to_numeric)
    new_df[temp_col] = df[temp_col].apply(pd.to_numeric)

    new_df['t_max'] = new_df.groupby(pd.Grouper(freq='D'))[temp_col].transform(
        pd.np.max)
    new_df['t_min'] = new_df.groupby(pd.Grouper(freq='D'))[temp_col].transform(
        pd.np.min)
    new_df['t_mean'] = new_df.groupby(
        pd.Grouper(freq='D'))[temp_col].transform(pd.np.mean)
    new_df[irra_col] = new_df.groupby(
        pd.Grouper(freq=granularity))[irra_col].mean()

    new_df[et_col] = round(
        0.0023 * 0.0864 * new_df[irra_col] * (new_df['t_mean'] + 17.78) *
        (new_df['t_max'] - new_df['t_min'])**(0.5 * (1 / 2.45)), 2)

    return new_df


def get_cold_hours(df, threshold, frequency):
    """
    Get Cold Hours below threshold

    :param df:
    :param threshold: Threshold temperature
    :param frequency: Frequency in minutes (farmland associated)
    :return: kpi value
    """

    if Col.temperature not in df.columns:
        return '-'

    # Count how many rows has less than threshold temperature
    df = df[df[Col.temperature] < threshold]

    # Every row has frequency minutes, get total hours
    kpi = (len(df) * frequency) / 60

    return kpi


def f_salt(row, temp_column, cond_column):
    salt_ref = 0.65
    temp_ref = 25

    if temp_column not in row or row[temp_column] is None:
        return None
    if cond_column not in row or row[cond_column] is None:
        return None

    if row[temp_column] >= temp_ref:
        return round(
            salt_ref * pow(1.02,
                           (row[temp_column] - temp_ref)) * row[cond_column],
            2)
    else:
        return round(
            salt_ref * pow(0.98,
                           (row[temp_column] - temp_ref)) * row[cond_column],
            2)


def calculate_sensors(farmland, df, sensors):
    """
    Get calculated sensors
        Salt content: from conductivity and temperature
    :param farmland:
    :param df:
    :param sensors:
    :return:
    """
    for sensor in sensors:
        if sensor.sensor_type.sensor_type == Code.salt:
            temp_column = '{}_{}'.format(sensor.node.code, Col.temperature)
            cond_column = '{}_{}'.format(sensor.node.code, Col.conductivity)
            salt_column = '{}_{}'.format(sensor.node.code, Col.salt)

            # If no temperature column, create a column with salt_temperature farmland reference
            if temp_column not in df.columns:
                df[temp_column] = farmland.salt_temperature
            df[salt_column] = df.apply(f_salt,
                                       args=(temp_column, cond_column),
                                       axis=1)
        if sensor.sensor_type.sensor_type == Code.volumen_hydroponic:
            print(f"DEBUG CALCULATE_SENSORS: Procesando sensor de volumen hidropónico")
            print(f"DEBUG CALCULATE_SENSORS: Sensor ID: {sensor.id}")
            print(f"DEBUG CALCULATE_SENSORS: Node: {sensor.node.code if sensor.node else 'None'}")
            print(f"DEBUG CALCULATE_SENSORS: Farmland: {sensor.node.farmland.id if sensor.node and sensor.node.farmland else 'None'}")
            
            volumen_hydroponic_column = '{}_{}'.format(sensor.node.code, Code.volumen_hydroponic)
            print(f"DEBUG CALCULATE_SENSORS: Columna resultado: {volumen_hydroponic_column}")
            print(f"DEBUG CALCULATE_SENSORS: Datos de entrada del DataFrame:")
            print(f"  - Total filas: {len(df)}")
            print(f"  - Columnas disponibles: {df.columns.tolist()}")
            print(f"  - Rango de fechas: {df.index.min()} a {df.index.max()}" if not df.empty else "  - DataFrame vacío")
            
            # Mostrar columnas relacionadas con irrigación y drenaje
            irrigation_cols = [col for col in df.columns if 'Volumen_m3_I' in col or 'irrigation' in col.lower()]
            drainage_cols = [col for col in df.columns if 'drenaje' in col.lower() or 'drainage' in col.lower()]
            print(f"  - Columnas de irrigación encontradas: {irrigation_cols}")
            print(f"  - Columnas de drenaje encontradas: {drainage_cols}")
            
            df_efficiency = get_efficiency_vol_hydroponic(df, sensor.node.farmland, volumen_hydroponic_column)
            
            print(f"DEBUG CALCULATE_SENSORS: Resultado de eficiencia obtenido:")
            print(f"  - Filas en resultado: {len(df_efficiency)}")
            if not df_efficiency.empty:
                print(f"  - Rango fechas resultado: {df_efficiency.index.min()} a {df_efficiency.index.max()}")
                print(f"  - Valores ejemplo: {df_efficiency.head().to_dict()}")
            
            df = df_efficiency.combine_first(df)
            print(f"DEBUG CALCULATE_SENSORS: DataFrame combinado:")
            print(f"  - Total filas después de combinar: {len(df)}")
            print(f"  - Nueva columna agregada: {volumen_hydroponic_column in df.columns}")
            
            

    return df.where((pd.notnull(df)), None)

def get_efficiency_vol_hydroponic(df, farmland, column_name):
    print(f"DEBUG EFICIENCIA HIDROPONICA: Iniciando cálculo de eficiencia hidropónica")
    print(f"DEBUG EFICIENCIA HIDROPONICA: Farmland ID: {farmland.id if farmland else 'None'}")
    print(f"DEBUG EFICIENCIA HIDROPONICA: Nombre columna resultado: {column_name}")
    
    # Extraer información de zona desde el nombre de la columna
    # El formato esperado es: {node_code}_{sensor_type}
    node_code = column_name.split('_')[0] if '_' in column_name else None
    print(f"DEBUG EFICIENCIA HIDROPONICA: Node code extraído: {node_code}")
    
    if not node_code:
        print(f"DEBUG EFICIENCIA HIDROPONICA: ❌ ERROR - No se pudo extraer node_code de {column_name}")
        return pd.DataFrame(columns=[column_name])
    
    # Encontrar el sensor específico para obtener su nodo
    from farmlands.models import Sensor
    sensor = Sensor.objects.filter(
        node__code=node_code,
        sensor_type__sensor_type=Code.volumen_hydroponic,
        node__farmland=farmland
    ).first()
    
    if not sensor:
        print(f"DEBUG EFICIENCIA HIDROPONICA: ❌ ERROR - No se encontró sensor para node {node_code}")
        return pd.DataFrame(columns=[column_name])
    
    target_node = sensor.node
    print(f"DEBUG EFICIENCIA HIDROPONICA: Nodo objetivo: {target_node.code} (ID: {target_node.id})")
    
    # Encontrar la zona asociada a este nodo a través de los grupos
    group = Group.objects.filter(nodes=target_node).first()
    if not group:
        print(f"DEBUG EFICIENCIA HIDROPONICA: ❌ ERROR - Nodo {target_node.code} no está asociado a ningún grupo")
        return pd.DataFrame(columns=[column_name])
    
    zone = group.zone
    if not zone:
        print(f"DEBUG EFICIENCIA HIDROPONICA: ❌ ERROR - Grupo {group.code} no tiene zona asociada")
        return pd.DataFrame(columns=[column_name])
    
    print(f"DEBUG EFICIENCIA HIDROPONICA: BD Django - Tabla Zone")
    print(f"DEBUG EFICIENCIA HIDROPONICA: Zone obtenida: {zone.id} - {zone.name}")
    print(f"DEBUG EFICIENCIA HIDROPONICA: Grupo asociado: {group.code} (ID: {group.id})")
    print(f"DEBUG EFICIENCIA HIDROPONICA: Nodos en el grupo: {[node.code for node in group.nodes.all()]}")
    
    print(f"DEBUG EFICIENCIA HIDROPONICA: Parámetros de Zone desde BD:")
    print(f"  - max_drainage: {zone.max_drainage}")
    print(f"  - total_droppers: {zone.total_droppers}")
    print(f"  - unit_droppers: {zone.unit_droppers}")
    print(f"  - irrigation_tapes_number: {zone.irrigation_tapes_number}")
    print(f"  - effective_area_irrigation: {zone.effective_area_irrigation}")
    
    maxDrainage = zone.max_drainage
    df_daily_drainage = get_daily_drainage(df, maxDrainage)
    print(f"DEBUG EFICIENCIA HIDROPONICA: Datos de drenaje diario obtenidos:")
    print(f"  - Filas en df_daily_drainage: {len(df_daily_drainage)}")
    if not df_daily_drainage.empty:
        print(f"  - Rango fechas: {df_daily_drainage.index.min()} a {df_daily_drainage.index.max()}")
        print(f"  - Valores drenaje (primeros 5): {df_daily_drainage.head().values.flatten().tolist()}")
    
    # Solo buscar datos de irrigación de nodos que pertenecen a la misma zona
    nodes_in_zone = group.nodes.all()
    irrigation_columns_for_zone = []
    
    for node in nodes_in_zone:
        # Buscar columnas de irrigación específicas para este nodo
        potential_columns = [col for col in df.columns if col.startswith(f"{node.code}_Volumen_m3_I")]
        irrigation_columns_for_zone.extend(potential_columns)
    
    print(f"DEBUG EFICIENCIA HIDROPONICA: Búsqueda específica por zona:")
    print(f"  - Nodos en la zona: {[node.code for node in nodes_in_zone]}")
    print(f"  - Columnas de irrigación encontradas para la zona: {irrigation_columns_for_zone}")
    
    if not irrigation_columns_for_zone:
        print(f"DEBUG EFICIENCIA HIDROPONICA: ❌ ERROR - No se encontraron columnas de irrigación para la zona {zone.name}")
        return pd.DataFrame(columns=[column_name])
    
    # Filtrar solo las columnas de irrigación de la zona específica
    irrigation_data_for_zone = df[irrigation_columns_for_zone]
    print(f"DEBUG EFICIENCIA HIDROPONICA: Datos de irrigación para la zona específica:")
    print(f"  - Total filas en DataFrame original: {len(irrigation_data_for_zone)}")
    
    # Mostrar estadísticas de cada columna antes del filtro
    for col in irrigation_columns_for_zone:
        col_data = irrigation_data_for_zone[col]
        null_count = col_data.isnull().sum()
        non_null_count = len(col_data) - null_count
        print(f"  - {col}: {non_null_count} valores válidos, {null_count} nulos")
        if non_null_count > 0:
            unique_values = col_data.dropna().unique()[:10]
            print(f"    - Valores únicos: {unique_values.tolist()}")
    
    # Sumar todas las columnas de irrigación de la zona y eliminar nulos
    if len(irrigation_columns_for_zone) == 1:
        df_copy = irrigation_data_for_zone.iloc[:, 0].dropna()
    else:
        # Sumar todas las columnas de irrigación de la zona
        df_copy = irrigation_data_for_zone.sum(axis=1).dropna()
    
    print(f"  - Filas con datos válidos después de procesar: {len(df_copy)}")
    if len(df_copy) > 0:
        print(f"  - Rango fechas irrigación: {df_copy.index.min()} a {df_copy.index.max()}")
        print(f"  - Valores irrigación (primeros 5): {df_copy.head().tolist()}")
    
    if len(df_copy) == 0:
        print(f"DEBUG EFICIENCIA HIDROPONICA: ❌ ERROR - No hay datos de irrigación después del filtro para la zona")
        return pd.DataFrame(columns=[column_name])
    
    df_copy = df_copy.groupby(df_copy.index.floor('d')).sum()
    print(f"DEBUG EFICIENCIA HIDROPONICA: Datos agrupados por día:")
    print(f"  - Filas agrupadas: {len(df_copy)}")
    if len(df_copy) > 0:
        print(f"  - Suma diaria irrigación (primeros 5): {df_copy.head().tolist()}")
    
    total_droppers = zone.total_droppers
    unit_droppers = zone.unit_droppers
    irrigation_tapes_number = zone.irrigation_tapes_number
    
    # Verificar si hay datos de irrigación válidos
    if len(df_copy) == 0:
        print(f"DEBUG EFICIENCIA HIDROPONICA: ❌ ERROR - No hay datos de irrigación válidos para la zona")
        print(f"  - Retornando DataFrame vacío para evitar error de cálculo")
        return pd.DataFrame(columns=[column_name])
    
    volumen_hydroponic = (df_copy / total_droppers) * unit_droppers * irrigation_tapes_number
    print(f"DEBUG EFICIENCIA HIDROPONICA: Cálculo volumen hidropónico:")
    print(f"  - Fórmula: (volumen_irrigación / total_droppers) * unit_droppers * irrigation_tapes_number")
    print(f"  - Fórmula: ({len(df_copy)} valores / {total_droppers}) * {unit_droppers} * {irrigation_tapes_number}")
    if len(volumen_hydroponic) > 0:
        print(f"  - Volumen hidropónico calculado (primeros 5): {volumen_hydroponic.head().tolist()}")
    
    # Sincronizar índices para evitar problemas de dimensiones
    common_dates = df_daily_drainage.index.intersection(volumen_hydroponic.index)
    print(f"DEBUG EFICIENCIA HIDROPONICA: Sincronización de datos:")
    print(f"  - Fechas en común: {len(common_dates)}")
    if len(common_dates) > 0:
        print(f"  - Fechas comunes (primeras 5): {common_dates[:5].tolist()}")
    else:
        print(f"DEBUG EFICIENCIA HIDROPONICA: ❌ ERROR - No hay fechas comunes entre drenaje e irrigación")
        print(f"  - Retornando DataFrame vacío para evitar error de cálculo")
        return pd.DataFrame(columns=[column_name])
    
    df_daily_drainage_sync = df_daily_drainage.loc[common_dates]
    volumen_hydroponic_sync = volumen_hydroponic.loc[common_dates]
    print(f"  - Datos sincronizados - Drenaje: {len(df_daily_drainage_sync)} filas")
    print(f"  - Datos sincronizados - Volumen hidropónico: {len(volumen_hydroponic_sync)} filas")
    
    volumen_hydroponic_safe = pd.np.where(
        volumen_hydroponic_sync == 0,
        pd.np.nan, 
        volumen_hydroponic_sync
    )
    print(f"DEBUG EFICIENCIA HIDROPONICA: Procesamiento de división por cero:")
    print(f"  - Valores cero convertidos a NaN para evitar división por cero")
    
    efficiency_values = pd.np.where(
        df_daily_drainage_sync.iloc[:, 0] != 0,
        100 - (100 * df_daily_drainage_sync.iloc[:, 0] / volumen_hydroponic_safe),
        100
    )
    print(f"DEBUG EFICIENCIA HIDROPONICA: Cálculo de eficiencia:")
    print(f"  - Fórmula: 100 - (100 * drenaje_diario / volumen_hidropónico)")
    print(f"  - Cuando drenaje = 0, eficiencia = 100%")
    if len(efficiency_values) > 0:
        print(f"  - Eficiencias calculadas (primeras 5): {efficiency_values[:5].tolist()}")
        print(f"  - Eficiencias calculadas (últimas 5): {efficiency_values[-5:].tolist()}")
    
    efficiency_values = pd.np.round(efficiency_values, 2)
    df_efficiency = pd.DataFrame(
        efficiency_values,
        index=common_dates,
        columns=[column_name]
    )
    print(f"DEBUG EFICIENCIA HIDROPONICA: DataFrame resultado:")
    print(f"  - Filas en resultado: {len(df_efficiency)}")
    print(f"  - Columna: {column_name}")
    if not df_efficiency.empty:
        print(f"  - Estadísticas eficiencia: min={df_efficiency[column_name].min():.2f}, max={df_efficiency[column_name].max():.2f}, promedio={df_efficiency[column_name].mean():.2f}")
    
    return df_efficiency

def get_daily_drainage(df, maxDrainage):
    print(f"DEBUG DRENAJE DIARIO: Iniciando cálculo de drenaje diario")
    print(f"DEBUG DRENAJE DIARIO: maxDrainage configurado: {maxDrainage}")
    
    # Obtener la columna de interés como Serie (ya filtrada por 'Vol_drenaje')
    serie_volumen = df.filter(like='Vol_drenaje', axis=1).squeeze()
    print(f"DEBUG DRENAJE DIARIO: Datos obtenidos del DataFrame:")
    print(f"  - Columnas que contienen 'Vol_drenaje': {df.filter(like='Vol_drenaje', axis=1).columns.tolist()}")
    print(f"  - Total de registros en serie: {len(serie_volumen)}")

    # Eliminar filas donde el valor es NaN/None
    serie_volumen_limpia = serie_volumen.dropna()
    print(f"  - Registros válidos después de eliminar NaN: {len(serie_volumen_limpia)}")
    
    if not serie_volumen_limpia.empty:
        print(f"  - Rango de fechas: {serie_volumen_limpia.index.min()} a {serie_volumen_limpia.index.max()}")
        print(f"  - Valores de drenaje (primeros 10): {serie_volumen_limpia.head(10).tolist()}")
        print(f"  - Valores de drenaje (últimos 5): {serie_volumen_limpia.tail(5).tolist()}")

    # Obtener datos y fechas sincronizadas
    if isinstance(serie_volumen_limpia, pd.DataFrame):
        serie_volumen_limpia = serie_volumen_limpia.iloc[:, 0]
    data = serie_volumen_limpia.tolist()
    dates = serie_volumen_limpia.index.tolist()
    print(f"  - Total de puntos de datos para procesar: {len(data)}")

    df_return_dates = []
    df_return_values = []

    # Group by day (date only, without time)
    grouped_by_day = groupby(zip(dates, data), key=lambda x: x[0].date())
    print(f"DEBUG DRENAJE DIARIO: Procesando datos agrupados por día...")
    
    day_count = 0
    for day, day_data_tuples in grouped_by_day:
        day_count += 1
        # Extract just the values from the tuples (ignore the dates in the calculation)
        day_values = [value for (date, value) in day_data_tuples]
        initial_value = day_values[0]
        last_value = day_values[-1]
        
        print(f"  DÍA {day_count} ({day}):")
        print(f"    - Puntos de datos en el día: {len(day_values)}")
        print(f"    - Valor inicial: {initial_value}")
        print(f"    - Valor final: {last_value}")
        print(f"    - Valores del día: {day_values[:10]}{'...' if len(day_values) > 10 else ''}")
        
        min_values_sumatory, number_of_jumps = get_jumps_in_drainage(day_values, maxDrainage)
        print(f"    - Saltos detectados: {number_of_jumps}")
        print(f"    - Sumatoria valores mínimos: {min_values_sumatory}")
        
        diary_drainage = round((maxDrainage * number_of_jumps + last_value - initial_value - min_values_sumatory),2)
        if diary_drainage < 0:
            print(f"    - Drenaje negativo detectado, ajustando a 0")
            diary_drainage = 0
            
        print(f"    - Fórmula: ({maxDrainage} * {number_of_jumps}) + {last_value} - {initial_value} - {min_values_sumatory} = {diary_drainage}")
        print(f"    - Drenaje diario calculado: {diary_drainage}")
        
        df_return_dates.append(day)
        df_return_values.append(diary_drainage)
    
    result_df = pd.DataFrame(
        data=df_return_values,
        index=pd.to_datetime(df_return_dates)
    )
    
    # Handle empty DataFrame case
    if df_return_values:
        result_df.columns = ['']
    else:
        result_df = pd.DataFrame(columns=[''])
    
    print(f"DEBUG DRENAJE DIARIO: Resultado final:")
    print(f"  - Días procesados: {len(result_df)}")
    if not result_df.empty:
        print(f"  - Estadísticas drenaje: min={result_df.iloc[:, 0].min():.2f}, max={result_df.iloc[:, 0].max():.2f}, promedio={result_df.iloc[:, 0].mean():.2f}")
        print(f"  - Valores finales: {df_return_values}")
    
    return result_df

def get_jumps_in_drainage(day_values, maxD):
    print(f"    DEBUG SALTOS DRENAJE: Detectando saltos en datos diarios")
    print(f"    DEBUG SALTOS DRENAJE: maxD (máximo drenaje): {maxD}")
    print(f"    DEBUG SALTOS DRENAJE: Valores del día: {len(day_values)} puntos")
    
    min_values_sumatory = 0
    number_of_jumps = 0
    jump_threshold = maxD * 0.4 #Umbral para detectar un salto
    print(f"    DEBUG SALTOS DRENAJE: Umbral de salto (40% de maxD): {jump_threshold}")

    for i in range(1, len(day_values)):
        current_value = day_values[i]
        previous_value = day_values[i-1]
        drop = previous_value - current_value
        
        print(f"      Punto {i}: {previous_value} -> {current_value} (caída: {drop:.2f})")
        
        if current_value < (previous_value - jump_threshold):
            is_fake = isFakeJump(day_values, i, maxD)
            print(f"        -> Salto detectado (caída > {jump_threshold:.2f})")
            print(f"        -> ¿Es salto falso?: {is_fake}")
            
            if not is_fake:
                min_values_sumatory += current_value
                number_of_jumps += 1
                print(f"        -> SALTO VÁLIDO registrado")
                print(f"        -> Valor agregado a sumatoria: {current_value}")
                print(f"        -> Total saltos válidos: {number_of_jumps}")
            else:
                print(f"        -> Salto descartado por ser falso")

    print(f"    DEBUG SALTOS DRENAJE: Resultado final:")
    print(f"      - Saltos válidos detectados: {number_of_jumps}")
    print(f"      - Sumatoria valores mínimos: {min_values_sumatory}")
    
    return min_values_sumatory, number_of_jumps

def isFakeJump(day_values, index, maxD):
    """
    Check if the value is a fake jump
    :param value:
    :return:
    """
    print(f"        DEBUG FAKE JUMP: Verificando si el salto es falso")
    print(f"        DEBUG FAKE JUMP: Índice: {index}, Valor: {day_values[index]}, maxD: {maxD}")
    
    tol = maxD * 0.10  # tolerancia para considerar valores similares
    print(f"        DEBUG FAKE JUMP: Tolerancia (10% de maxD): {tol}")
    
    # solo aplicamos a valores 0
    if day_values[index] != 0:
        print(f"        DEBUG FAKE JUMP: Valor no es 0, no es fake jump")
        return False

    n = len(day_values)
    if index == 0 or index == n-1:
        print(f"        DEBUG FAKE JUMP: Primer o último punto, no se puede determinar")
        return False  # en el primer o último punto no se puede decidir

    prev = day_values[index-1]
    nxt  = day_values[index+1]
    print(f"        DEBUG FAKE JUMP: Valores: anterior={prev}, actual={day_values[index]}, siguiente={nxt}")

    # --- caso: reset real ---
    # si venimos de alto (cerca de maxD) y vamos a bajo (cerca de 0) -> reset válido
    if prev >= maxD - tol and nxt <= tol:
        print(f"        DEBUG FAKE JUMP: Reset real detectado (de alto a bajo)")
        return False

    # --- caso: fake ---
    # si antes y después son parecidos (diferencia pequeña) -> el 0 es fake
    diff = abs(nxt - prev)
    print(f"        DEBUG FAKE JUMP: Diferencia entre anterior y siguiente: {diff}")
    if diff <= tol:
        print(f"        DEBUG FAKE JUMP: Diferencia pequeña <= tolerancia, es FAKE JUMP")
        return True
    
    print(f"        DEBUG FAKE JUMP: No es fake jump")
    return False

def get_dependant_sensors(farmland, sensor):
    """
    Gets the needed sensors to calculate a calculated one (even if they are from other node)
    Always the sime time of node (weather stations or regular nodes)
    :param farmland:
    :param sensor:
    :return:
    """
    if sensor.sensor_type.sensor_type == Code.salt:
        return Sensor.objects.filter(
            node__farmland=farmland,
            sensor_type__sensor_type=Col.conductivity,
            node__weather_station=sensor.node.weather_station).all()
    if sensor.sensor_type.sensor_type == Code.evapotranspiration:
        return Sensor.objects.filter(
            node__farmland=farmland,
            sensor_type__sensor_type__in=[Col.temperature, Col.irradiance],
            node__weather_station=sensor.node.weather_station).all()
    if(sensor.sensor_type.sensor_type == Code.volumen_hydroponic):
        return Sensor.objects.filter(
            node__farmland=farmland,
            sensor_type__sensor_type__in=[Col.irrigation, Col.drainage]).all()
    return []


def calculate_node_sensors(farmland, nodes):
    remove_sensors = []
    sensor_ids = []
    final_nodes = []
    for node in nodes:
        for sensor_id in node.get('sensors'):
            sensor_ids.append(sensor_id)

        filter_nodes = Node.objects.filter(code=node.get('id'))
        for i in filter_nodes:
            if i.farmland == farmland:
                final_nodes.append(i)

    asked_sensors = Sensor.objects.filter(id__in=sensor_ids).all()
    calc_sensors = list(asked_sensors.filter(is_real=False).all())
    real_sensors = list(asked_sensors.filter(is_real=True, active=True).all())

    # Sensors to remove
    for sensor in calc_sensors:
        dep_sensors = get_dependant_sensors(farmland, sensor)
        for dep_sensor in dep_sensors:
            if dep_sensor not in asked_sensors:
                remove_sensors += [dep_sensor]
            # Real sensors to calculate
            if dep_sensor not in real_sensors:
                real_sensors += [dep_sensor]

    # New nodes to query for calculated sensors?
    for sensor in real_sensors:
        if sensor.node not in final_nodes:
            final_nodes += [sensor.node]

    return final_nodes, real_sensors, calc_sensors, remove_sensors


# ================================================================================================
# CIRCUIT BREAKER Y API EXTERNA ROBUSTA
# ================================================================================================

class JuntaAPICircuitBreaker:
    """Circuit breaker que permite recuperación durante máximo 15 minutos"""
    def __init__(self, failure_threshold=5, recovery_timeout=300, max_total_timeout=900):  # 15 minutos = 900 segundos
        self.failure_count = 0
        self.failure_threshold = failure_threshold
        self.recovery_timeout = recovery_timeout  # 5 minutos entre intentos
        self.max_total_timeout = max_total_timeout  # 15 minutos máximo total
        self.first_failure_time = None  # Tiempo del primer fallo
        self.last_failure_time = None
        self.state = "CLOSED"  # CLOSED, OPEN, HALF_OPEN, PERMANENTLY_FAILED
        self.last_recovery_attempt = None
    
    def can_execute(self):
        current_time = time.time()
        
        # Verificar si hemos superado el timeout total de 15 minutos
        if self.first_failure_time and (current_time - self.first_failure_time) > self.max_total_timeout:
            self.state = "PERMANENTLY_FAILED"
            return False
        
        if self.state == "OPEN":
            # Verificar si han pasado 5 minutos desde el último fallo
            if current_time - self.last_failure_time > self.recovery_timeout:
                self.state = "HALF_OPEN"
                self.last_recovery_attempt = current_time
                log_print("Circuit breaker entering HALF_OPEN state - attempting recovery", "INFO")
                return True
            else:
                remaining = (self.recovery_timeout - (current_time - self.last_failure_time)) / 60
                log_print(f"Circuit breaker OPEN - next recovery attempt in {remaining:.1f} minutes", "INFO")
                return False
        
        return True
    
    def record_success(self):
        if self.state == "HALF_OPEN":
            log_print("Circuit breaker CLOSED - API recovered", "INFO")
        self.failure_count = 0
        self.state = "CLOSED"
        self.first_failure_time = None  # Reset del timeout total
        self.last_recovery_attempt = None
    
    def record_failure(self):
        current_time = time.time()
        self.failure_count += 1
        self.last_failure_time = current_time
        
        # Registrar el primer fallo para el timeout total
        if self.first_failure_time is None:
            self.first_failure_time = current_time
        
        if self.state == "HALF_OPEN":
            # Si falla durante recuperación, volver a OPEN inmediatamente
            self.state = "OPEN"
            log_print("Circuit breaker recovery failed - returning to OPEN state", "WARNING")
        elif self.failure_count >= self.failure_threshold:
            self.state = "OPEN"
            log_print("Circuit breaker OPEN - API marked as unavailable", "WARNING")
    
    def is_permanently_failed(self):
        """Verifica si hemos superado el timeout total de 15 minutos"""
        if self.first_failure_time:
            elapsed = time.time() - self.first_failure_time
            return elapsed > self.max_total_timeout or self.state == "PERMANENTLY_FAILED"
        return False
    
    def get_status(self):
        """Devuelve el estado actual del circuit breaker"""
        current_time = time.time()
        
        if self.state == "PERMANENTLY_FAILED":
            return {
                'state': self.state,
                'failure_count': self.failure_count,
                'total_elapsed_minutes': (current_time - self.first_failure_time) / 60 if self.first_failure_time else 0,
                'permanently_failed': True
            }
        
        if self.state == "OPEN" and self.first_failure_time:
            remaining_time = self.recovery_timeout - (current_time - self.last_failure_time)
            total_elapsed = current_time - self.first_failure_time
            total_remaining = self.max_total_timeout - total_elapsed
            
            return {
                'state': self.state,
                'failure_count': self.failure_count,
                'remaining_recovery_time_minutes': max(0, remaining_time / 60),
                'total_elapsed_minutes': total_elapsed / 60,
                'total_remaining_minutes': max(0, total_remaining / 60),
                'permanently_failed': False
            }
        
        return {
            'state': self.state,
            'failure_count': self.failure_count,
            'permanently_failed': False
        }


# Circuit breaker global para la API de Junta de Andalucía
junta_api_breaker = JuntaAPICircuitBreaker()


def get_data_from_junta_de_andalucia_robust(province, station, date, max_retries=3, max_days_back=7):
    """
    API robusta que TERMINA el proceso cuando API está completamente inaccesible
    
    ESTRATEGIA CORREGIDA:
    - Reintentos con backoff → SOLO para la misma fecha cuando hay problemas de conexión
    - Fallback a días anteriores → SOLO cuando la API responde pero sin datos
    - Circuit breaker → Previene intentar días anteriores cuando la API está completamente caída
    - Timeout total de 15 minutos → Después termina el proceso definitivamente
    
    Args:
        province: Provincia para la consulta
        station: Estación meteorológica
        date: Fecha objetivo
        max_retries: Reintentos por conexión/timeout para la MISMA fecha (default: 3)
        max_days_back: Máximo retroceso en días para buscar datos cuando API responde sin datos (default: 7)
    """
    original_date = date
    current_date = date
    days_tried = 0
    
    while days_tried <= max_days_back:
        # Verificar circuit breaker
        if not junta_api_breaker.can_execute():
            status = junta_api_breaker.get_status()
            
            if junta_api_breaker.is_permanently_failed():
                # API inaccesible por más de 15 minutos - TERMINAR PROCESO
                total_elapsed = status['total_elapsed_minutes']
                log_print(f"API externa inaccesible por {total_elapsed:.1f} minutos", "CRITICAL")
                log_print("Timeout total de 15 minutos superado - TERMINANDO PROCESO", "CRITICAL")
                
                # Crear alerta crítica
                try:
                    create_alert(
                        is_error=1, 
                        is_admin=True, 
                        zone=None, 
                        error_code=997, 
                        description=f"API externa inaccesible por {total_elapsed:.1f} minutos - Timeout total superado - Proceso terminado",
                        priority=1  # CRITICAL
                    )
                except:
                    pass
                
                # TERMINAR PROCESO INMEDIATAMENTE
                raise Exception("EXTERNAL_API_PERMANENTLY_FAILED")
            
            else:
                # Circuit breaker OPEN pero dentro del timeout total - TERMINAR ESTE INTENTO
                remaining_recovery = status['remaining_recovery_time_minutes']
                total_remaining = status['total_remaining_minutes']
                
                log_print("Circuit breaker OPEN - API temporalmente inaccesible", "WARNING")
                log_print(f"Próximo intento de recuperación en {remaining_recovery:.1f} minutos", "INFO")
                log_print(f"Timeout total en {total_remaining:.1f} minutos", "INFO")
                
                # Crear alerta de espera
                try:
                    create_alert(
                        is_error=1, 
                        is_admin=True, 
                        zone=None, 
                        error_code=997, 
                        description=f"API externa temporalmente inaccesible - Esperando recuperación ({total_remaining:.1f} min restantes)",
                        priority=2  # WARNING
                    )
                except:
                    pass
                
                # TERMINAR ESTE INTENTO (el proceso puede intentar más tarde)
                raise Exception("CIRCUIT_BREAKER_OPEN_WAITING_RECOVERY")
        
        log_print(f"Trying date {current_date.strftime('%Y-%m-%d')} (attempt {days_tried + 1}/{max_days_back + 1})")
        
        # Reintentos con backoff exponencial SOLO para esta fecha específica cuando hay problemas de conexión
        for retry in range(max_retries):
            try:
                log_print(f"API call retry {retry + 1}/{max_retries} for {province}-{station} on {current_date.strftime('%Y-%m-%d')}")
                
                format_date = f'{current_date.year}-{current_date.month}-{current_date.day}'
                url = f'https://www.juntadeandalucia.es/agriculturaypesca/ifapa/riaws/datosdiarios/{province}/{station}/{format_date}/false/'
                
                response_api = requests.get(
                    url, 
                    headers={'User-Agent': 'Mozilla/5.0'}, 
                    timeout=30
                )
                
                status_code = response_api.status_code
                
                if status_code == 200:
                    try:
                        data = response_api.text
                        parse_json = json.loads(data)
                        
                        # ✅ CASO 1: API responde Y tiene datos válidos (CON VALIDACIÓN DE None)
                        # Validar que las claves existan Y que sus valores NO sean None
                        has_valid_data = (
                            parse_json and 
                            all(key in parse_json and parse_json[key] is not None 
                                for key in ['tempMedia', 'humedadMedia', 'radiacion'])
                        )
                        
                        if has_valid_data:
                            junta_api_breaker.record_success()
                            
                            if current_date != original_date:
                                log_print(f"Using fallback data from {current_date.strftime('%Y-%m-%d')} instead of original date", "WARNING")
                                # Crear alerta de fallback
                                try:
                                    create_alert(
                                        is_error=1,
                                        is_admin=True,
                                        zone=None,
                                        error_code=998,
                                        description=f"API externa sin datos para {original_date.strftime('%Y-%m-%d')} - Usando datos de {current_date.strftime('%Y-%m-%d')} como respaldo",
                                        priority=2
                                    )
                                except:
                                    pass
                            else:
                                log_print(f"✓ API successful for {province}-{station} on {current_date.strftime('%Y-%m-%d')}", "INFO")
                            
                            return parse_json
                        else:
                            # ✅ CASO 2: API responde pero SIN datos útiles → Intentar día anterior
                            if status_code == 404:
                                log_print(f"API response 404 - no data available for {current_date.strftime('%Y-%m-%d')} - trying previous day", "INFO")
                            else:
                                log_print(f"API response {status_code} but empty/invalid data - trying previous day", "WARNING")
                            break  # Sale del bucle de reintentos para probar día anterior
                            
                    except json.JSONDecodeError as e:
                        log_print(f"Invalid JSON response: {str(e)}", "ERROR")
                        break  # Sale del bucle de reintentos para probar día anterior
                
                elif status_code == 404:
                    # ✅ CASO 3: Sin datos para esta fecha → Intentar día anterior  
                    log_print(f"API response 404 - no data available for {current_date.strftime('%Y-%m-%d')} - trying previous day", "INFO")
                    break  # Sale del bucle de reintentos para probar día anterior
                    
                elif status_code >= 500:
                    # ✅ CASO 4: Error del servidor → Reintento en la MISMA fecha
                    raise Exception(f"Server error {status_code}")
                    
                else:
                    # ✅ CASO 5: Otros errores HTTP → Reintento en la MISMA fecha
                    raise Exception(f"HTTP error {status_code}")
                    
            except (requests.exceptions.Timeout, requests.exceptions.ConnectionError) as e:
                # ✅ CASO 6: API NO responde → Reintento en la MISMA fecha
                error_type = "timeout" if isinstance(e, requests.exceptions.Timeout) else "connection"
                log_print(f"{error_type.title()} error on retry {retry + 1}/{max_retries}", "WARNING")
                
                if retry < max_retries - 1:
                    delay = 10 * (2 ** retry)  # 10s, 20s, 40s
                    log_print(f"{error_type.title()} error on retry {retry + 1}/{max_retries} - retrying in {delay}s", "WARNING")
                    time.sleep(delay)
                    continue  # ✅ CORRECTO: Reintenta la MISMA fecha
                else:
                    # ✅ Si todos los reintentos de conexión fallan → API está caída
                    log_print(f"All connection retries failed for {current_date.strftime('%Y-%m-%d')}", "ERROR")
                    junta_api_breaker.record_failure()
                    
                    # ✅ NO intentar días anteriores si API está caída
                    if junta_api_breaker.failure_count >= junta_api_breaker.failure_threshold:
                        log_print("Circuit breaker activated - API marked as unavailable", "CRITICAL")
                        raise Exception("CIRCUIT_BREAKER_OPEN: External API completely unavailable")
                    
                    # Si circuit breaker no se ha activado aún, intentar día anterior
                    break
                    
            except Exception as e:
                log_print(f"Unexpected error on retry {retry + 1}/{max_retries}: {str(e)}", "ERROR")
                if retry < max_retries - 1:
                    delay = 10 * (2 ** retry)
                    time.sleep(delay)
                    continue
                else:
                    break
            
            finally:
                requests.session().close()
        
        # Intentar con día anterior
        days_tried += 1
        if days_tried <= max_days_back:
            current_date = current_date - timedelta(days=1)
            log_print(f"Trying previous day: {current_date.strftime('%Y-%m-%d')}")
        else:
            break
    
    # ✅ Si llegamos aquí, no hay datos disponibles en ninguna fecha
    error_msg = f"No data available for {province}-{station} after trying {max_days_back + 1} days"
    log_print(error_msg, "ERROR")
    raise Exception(f"EXTERNAL_API_NO_DATA: {error_msg}")


def get_data_from_junta_de_andalucia(province, station, date):
    """
    ⚠️ FUNCIÓN DEPRECATED - USAR get_data_from_junta_de_andalucia_robust()
    
    PROBLEMAS IDENTIFICADOS EN ESTA FUNCIÓN:
    ❌ Retrocede 3 días automáticamente sin control → INCONSISTENCIA DE DATOS
    ❌ Recursión sin límite → riesgo de stack overflow
    ❌ Sin reintentos para fallos de red temporales
    ❌ No diferencia entre "sin datos" y "API caída"
    
    USAR EN SU LUGAR: get_data_from_junta_de_andalucia_robust()
    """
    format_date = '' + str(date.year) + '-' + str(date.month) + '-' + str(
        date.day)
    url = 'https://www.juntadeandalucia.es/agriculturaypesca/ifapa/riaws/datosdiarios/' + str(
        province) + '/' + str(station) + '/' + format_date + '/false/'
    response_api = requests.get(url,
                                headers={'User-Agent': 'Mozilla/5.0'},
                                timeout=5)
    status = response_api.status_code
    requests.session().close()

    if status != 200:
        time.sleep(1)
        date2 = date - timedelta(days=3)
        return get_data_from_junta_de_andalucia(province, station, date2)

    else:
        data = response_api.text
        parse_json = json.loads(data)
        return parse_json


def calculate_et0(place, api_data):
    """
    Calcula ET0 (evapotranspiración de referencia) usando datos de la API externa.
    
    Validación defensiva: Verifica que los campos críticos no sean None antes de calcular.
    """
    cal_eto_inv1 = 0.0
    cal_eto_inv2 = 0.0
    
    # Validación defensiva: verificar que los campos críticos existan y NO sean None
    required_fields = ['tempMedia', 'humedadMedia', 'radiacion', 'dia']
    for field in required_fields:
        if field not in api_data or api_data[field] is None:
            log_print(f"⚠️ Campo requerido '{field}' faltante o None en api_data - Retornando ET0=0.0", "WARNING")
            return 0.0

    static_atmosphere = Atmosphere.objects.filter(julian_day=api_data['dia'], place=place).first()
    if static_atmosphere is not None:
        delta = 4098 * (0.6108 * (2.71828182845904**
                                  (17.27 * api_data['tempMedia'] /
                                   (api_data['tempMedia'] + 237.3)))) / (
                                       (api_data['tempMedia'] + 237.3) *
                                       (api_data['tempMedia'] + 237.3))
        w = delta / (delta + 0.067)
        c = 1.066 - (0.00128 * api_data['humedadMedia']) - (
            0.0002 * api_data['humedadMedia']
        ) - (0.0000315 * api_data['humedadMedia'] * api_data['humedadMedia'])
        c_w_Rsinv = c * w * api_data['radiacion'] * 1000000 / 3600 / 24

        cal_eto_inv2 = 10 * ((c_w_Rsinv * 24 * 3600) /
                             (1000000 *
                              (2.501 -
                               (2.361 * 0.001) * api_data['tempMedia'])) - 0.3)

        if static_atmosphere.julian_day < 220:
            cal_eto_inv1 = ((0.288 + (0.0019 * static_atmosphere.julian_day)) *
                            (api_data['radiacion'] / 2.45)) * 10
        else:
            cal_eto_inv1 = ((1.399 -
                             (0.00288 * static_atmosphere.julian_day)) *
                            (api_data['radiacion'] / 2.45)) * 10

        cal_eto_inv1 = round(cal_eto_inv1, 2)
        cal_eto_inv2 = round(cal_eto_inv2, 2)

    value_return = (cal_eto_inv1 + cal_eto_inv2) / 2
    return value_return

def get_prediction(aemet_code):
    try:
        aemet_client = Aemet(
            api_key=
            'eyJhbGciOiJIUzI1NiJ9.eyJzdWIiOiJqdWFuY2FybG9zcnI5MkBnbWFpbC5jb20iLCJqdGkiOiJlMTM5MjY2Yy0wNGQzLTQ4NGEtOWFlMi1kNjhiMzVkZTA1NmEiLCJpc3MiOiJBRU1FVCIsImlhdCI6MTY4ODQxMzA4NywidXNlcklkIjoiZTEzOTI2NmMtMDRkMy00ODRhLTlhZTItZDY4YjM1ZGUwNTZhIiwicm9sZSI6IiJ9.7IFl6gydbJhJiH_83xJhPK2KkpagS7R-0jDwtu8esOY'
        )
        return aemet_client.get_prediccion(str(aemet_code))
    except:
        aemet_client = XMLAemet()
        return aemet_client.get_prediccion(str(aemet_code))

def get_data_from_aemet(place):
    p = get_prediction(str(place.aemet_code))
    data_array = []
    # #print(p)
    for forecast in p.prediccion:
        forecast_dic = {}
        try:
            datetime_obj = datetime.strptime(forecast.fecha, '%Y-%m-%dT%H:%M:%S')
        except ValueError:
            datetime_obj = datetime.strptime(forecast.fecha, '%Y-%m-%d')
        tt = datetime_obj.timetuple()
        forecast_dic['Fecha'] = datetime_obj
        forecast_dic['Juliano'] = tt.tm_yday
        forecast_dic['Tmax_ext'] = forecast.temperatura['maxima']
        forecast_dic['Tmin_ext'] = forecast.temperatura['minima']
        forecast_dic['HRmax_ext'] = forecast.humedadRelativa['maxima']
        forecast_dic['HRmin_ext'] = forecast.humedadRelativa['minima']
        valor_cielo = None
        for cielo_index in [0, 1, 2, 3]:
            cielo = forecast.estadoCielo[cielo_index]
            if cielo.get('value'):
                valor_cielo = cielo['value']
                break
        forecast_dic['Ecielo'] = int(valor_cielo, 10)
        static_atmospheres = Atmosphere.objects.filter(
            julian_day=tt.tm_yday, place=place)
        forecast_dic['Rso'] = static_atmospheres[0].rso
        data_array.append(forecast_dic)
    # #print(data_array)
    return data_array

def nubosidad_table(Ecielo_value):
    nubosidad = 0.0

    if Ecielo_value == 11:
        nubosidad = 1.0

    elif Ecielo_value == 17:
        nubosidad = 0.95

    elif Ecielo_value == 12:
        nubosidad = 0.9

    elif Ecielo_value == 13 or Ecielo_value == 43 or Ecielo_value == 23 or Ecielo_value == 71 or Ecielo_value == 33 \
            or Ecielo_value == 51 or Ecielo_value == 61 or Ecielo_value == 27 or Ecielo_value == 53 or Ecielo_value == 81 \
            or Ecielo_value == 82 or Ecielo_value == 83:
        nubosidad = 0.8

    elif Ecielo_value == 14 or Ecielo_value == 44 or Ecielo_value == 24 or Ecielo_value == 72 or Ecielo_value == 34 \
            or Ecielo_value == 52 or Ecielo_value == 62:
        nubosidad = 0.6

    elif Ecielo_value == 15 or Ecielo_value == 45 or Ecielo_value == 25 or Ecielo_value == 74 or Ecielo_value == 35 \
            or Ecielo_value == 53 or Ecielo_value == 63:
        nubosidad = 0.5

    elif Ecielo_value == 16 or Ecielo_value == 46 or Ecielo_value == 26 or Ecielo_value == 75 or Ecielo_value == 36 \
            or Ecielo_value == 54 or Ecielo_value == 64:
        nubosidad = 0.3

    return nubosidad


# Recuerda llamar estas funciones dentro de un for de aemet_data
def transformation_aemet(zone, forecast_dic):
    forecast_dic['Nubosidad'] = nubosidad_table(forecast_dic['Ecielo'])
    forecast_dic['Tmed_ext'] = (forecast_dic['Tmax_ext'] +
                                forecast_dic['Tmin_ext']) / 2
    forecast_dic['HRmed_ext'] = (forecast_dic['HRmax_ext'] +
                                 forecast_dic['HRmin_ext']) / 2
    forecast_dic['Ra'] = forecast_dic['Rso'] / (0.75 + (0.00002 * zone.z))
    forecast_dic['Rs_ext'] = forecast_dic['Rso'] * forecast_dic['Nubosidad']


def interior_variables_aemet(zone, forecast_dic):
    forecast_dic['Tmax_int'] = forecast_dic['Tmax_ext'] * 0.94 + 5.71
    forecast_dic['Tmin_int'] = forecast_dic['Tmin_ext'] * 0.94 + 1.06
    forecast_dic['HRmax_int'] = forecast_dic['HRmax_ext'] * 0.8 + 15.98
    forecast_dic['HRmin_int'] = forecast_dic['HRmin_ext'] * 0.76 + 3.48
    forecast_dic['Tmed_int'] = (forecast_dic['Tmax_int'] +
                                forecast_dic['Tmin_int']) / 2
    forecast_dic['HRmed_int'] = (forecast_dic['HRmax_int'] +
                                 forecast_dic['HRmin_int']) / 2
    forecast_dic['Rso_int_Despejado'] = forecast_dic['Rso'] * zone.tau
    forecast_dic['Rs_int_AEMET'] = forecast_dic[
        'Rso_int_Despejado'] * forecast_dic['Nubosidad']


def exterior_interior_et0_aemet(zone, forecast_dic):
    if zone.exterior == 1:
        temperature_diff = forecast_dic['Tmax_ext'] - forecast_dic['Tmin_ext']
        forecast_dic[
            'ETo_Ext_AEMET'] = 10 * zone.kr * 0.408 * forecast_dic['Ra'] * (
                forecast_dic['Tmed_ext'] + 17.8) * pow(temperature_diff, 0.5)
        forecast_dic[
            'ETo_Ext_Despejado'] = 10 * zone.kr * 0.408 * forecast_dic[
                'Ra'] * (forecast_dic['Tmed_ext'] + 17.8) * pow(
                    temperature_diff, 0.5)
    else:
        forecast_dic['ETo_Ext_AEMET'] = 0.0
        forecast_dic['ETo_Ext_Despejado'] = 0.0

    forecast_dic['Delta'] = 4098 * (
        0.6108 * 2.71828182845904**(17.27 * forecast_dic['Tmed_int'] /
                                    (forecast_dic['Tmed_int'] + 237.3))) / pow(
                                        (forecast_dic['Tmed_int'] + 237.3), 2)
    forecast_dic['W'] = forecast_dic['Delta'] / (forecast_dic['Delta'] + 0.067)
    forecast_dic['c'] = 1.066 - (0.00128 * forecast_dic['HRmed_int']) - (
        0.0002 * forecast_dic['HRmed_int']) - (
            0.0000315 * forecast_dic['HRmed_int'] * forecast_dic['HRmed_int'])
    forecast_dic['c_W_Rs_int'] = forecast_dic['c'] * forecast_dic[
        'W'] * forecast_dic['Rs_int_AEMET'] * 1000000 / 3600 / 24
    forecast_dic['c_W_Rso_int'] = forecast_dic['c'] * forecast_dic[
        'W'] * forecast_dic['Rso_int_Despejado'] * 1000000 / 3600 / 24

    if forecast_dic['Juliano'] < 220:
        forecast_dic['ETo_inv1_AEMET'] = (
            (0.288 + (0.0019 * forecast_dic['Juliano'])) *
            (forecast_dic['Rs_int_AEMET'] / 2.45)) * 10
        forecast_dic['ETo_inv1_Despejado'] = (
            (0.288 + (0.0019 * forecast_dic['Juliano'])) *
            (forecast_dic['Rso_int_Despejado'] / 2.45)) * 10
    else:
        forecast_dic['ETo_inv1_AEMET'] = (
            (1.339 - (0.00288 * forecast_dic['Juliano'])) *
            (forecast_dic['Rs_int_AEMET'] / 2.45)) * 10
        forecast_dic['ETo_inv1_Despejado'] = (
            (1.339 - (0.00288 * forecast_dic['Juliano'])) *
            (forecast_dic['Rso_int_Despejado'] / 2.45)) * 10

    forecast_dic['ETo_inv2_AEMET'] = 10 * (
        (forecast_dic['c_W_Rs_int'] * 24 * 3600) /
        (1000000 * (2.501 - (2.361 * 0.001) * forecast_dic['Tmed_int'])) - 0.3)
    forecast_dic['ETo_inv2_Despejado'] = 10 * (
        (forecast_dic['c_W_Rso_int'] * 24 * 3600) /
        (1000000 * (2.501 - (2.361 * 0.001) * forecast_dic['Tmed_int'])) - 0.3)
    forecast_dic['ETo_Int_AEMET'] = (forecast_dic['ETo_inv1_AEMET'] +
                                     forecast_dic['ETo_inv2_AEMET']) / 2
    forecast_dic['ETo_Int_Despejado'] = (
        forecast_dic['ETo_inv1_Despejado'] +
        forecast_dic['ETo_inv2_Despejado']) / 2


def irrigation_aemet(zone, indicators, forecast_dic, last_forescast_dic):
    #print(indicators)

    forecast_dic['Error'] = 0
    forecast_dic['error_codes'] = " "

    if len(indicators) > 0:
        forecast_dic['crop_coefficient'] = indicators[0].crop_coefficient
        forecast_dic['irrigation_efficiency'] = indicators[
            0].irrigation_efficiency
    else:
        forecast_dic['crop_coefficient'] = 0.15
        forecast_dic['irrigation_efficiency'] = 60.0

    forecast_dic['ETc_Ext_AEMET'] = forecast_dic[
        'ETo_Ext_AEMET'] * forecast_dic['crop_coefficient']
    forecast_dic['ETc_Ext_Despejado'] = forecast_dic[
        'ETo_Ext_Despejado'] * forecast_dic['crop_coefficient']
    forecast_dic['ETc_Int_AEMET'] = forecast_dic[
        'ETo_Int_AEMET'] * forecast_dic['crop_coefficient']
    forecast_dic['ETc_Int_Despejado'] = forecast_dic[
        'ETo_Int_Despejado'] * forecast_dic['crop_coefficient']

    if(forecast_dic['irrigation_efficiency'] != 0):
        forecast_dic['Riego_Ext_AEMET'] = forecast_dic['ETc_Ext_AEMET'] / (
            forecast_dic['irrigation_efficiency'] / 100)
        forecast_dic['Riego_Ext_Despejado'] = forecast_dic['ETc_Ext_Despejado'] / (
            forecast_dic['irrigation_efficiency'] / 100)
        forecast_dic['Riego_Int_AEMET'] = forecast_dic['ETc_Int_AEMET'] / (
            forecast_dic['irrigation_efficiency'] / 100)
        forecast_dic['Riego_Int_Despejado'] = forecast_dic['ETc_Int_Despejado'] / (
            forecast_dic['irrigation_efficiency'] / 100)
    else:
        forecast_dic['Riego_Ext_AEMET'] = 0.0
        forecast_dic['Riego_Ext_Despejado'] = 0.0
        forecast_dic['Riego_Int_AEMET'] = 0.0
        forecast_dic['Riego_Int_Despejado'] = 0.0
    forecast_dic['Qcinta_teorico'] = zone.flow_a
    forecast_dic['Qcinta_real'] = 1.0
    forecast_dic['QTotal_cinta_teorico'] = zone.flow_b
    forecast_dic['QTotal_cinta_real'] = 1.0
    forecast_dic['Effective_area_Irrigation'] = zone.effective_area_irrigation

    forecast_dic['Vol_Ext_AEMET'] = (forecast_dic['Effective_area_Irrigation']
                                     / 10) * forecast_dic['Riego_Ext_AEMET']
    forecast_dic['Vol_Ext_Despejado'] = (
        forecast_dic['Effective_area_Irrigation'] /
        10) * forecast_dic['Riego_Ext_Despejado']
    forecast_dic['Vol_Int_AEMET'] = (forecast_dic['Effective_area_Irrigation']
                                     / 10) * forecast_dic['Riego_Int_AEMET']
    forecast_dic['Vol_Int_Despejado'] = (
        forecast_dic['Effective_area_Irrigation'] /
        10) * forecast_dic['Riego_Int_Despejado']

    if forecast_dic['QTotal_cinta_teorico'] > 0:
        forecast_dic['Tiempo_Ext_AEMET'] = round(
            60 * forecast_dic['Vol_Ext_AEMET'] /
            forecast_dic['QTotal_cinta_teorico'])
    else:
        forecast_dic['Tiempo_Ext_AEMET'] = 1.0
        forecast_dic['Error'] = 1
        forecast_dic['error_codes'] = forecast_dic['error_codes'] + str(
            1) + " "

    if forecast_dic['QTotal_cinta_teorico'] > 0:
        forecast_dic['Tiempo_Ext_Despejado'] = round(
            60 * forecast_dic['Vol_Ext_Despejado'] /
            forecast_dic['QTotal_cinta_teorico'])
    else:
        forecast_dic['Tiempo_Ext_Despejado'] = 1.0
        forecast_dic['Error'] = 1
        forecast_dic['error_codes'] = forecast_dic['error_codes'] + str(
            2) + " "

    if forecast_dic['QTotal_cinta_teorico'] > 0:
        forecast_dic['Tiempo_Int_AEMET'] = round(
            60 * forecast_dic['Vol_Int_AEMET'] /
            forecast_dic['QTotal_cinta_teorico'])
    else:
        forecast_dic['Tiempo_Int_AEMET'] = 1.0
        forecast_dic['Error'] = 1
        forecast_dic['error_codes'] = forecast_dic['error_codes'] + str(
            3) + " "

    if forecast_dic['QTotal_cinta_teorico'] > 0:
        forecast_dic['Tiempo_Int_Despejado'] = round(
            60 * forecast_dic['Vol_Int_Despejado'] /
            forecast_dic['QTotal_cinta_teorico'])
    else:
        forecast_dic['Tiempo_Int_Despejado'] = 1.0
        forecast_dic['Error'] = 1
        forecast_dic['error_codes'] = forecast_dic['error_codes'] + str(
            4) + " "
    # If the month is between September and March, we add the last forecast values
    mes = forecast_dic['Fecha'].month
    if (mes >= 9 or mes <= 3) and last_forescast_dic['Error'] == 1:
        forecast_dic['Tiempo_Ext_AEMET'] = forecast_dic[
            'Tiempo_Ext_AEMET'] + last_forescast_dic['Tiempo_Ext_AEMET']
        forecast_dic['Tiempo_Int_AEMET'] = forecast_dic[
            'Tiempo_Int_AEMET'] + last_forescast_dic['Tiempo_Int_AEMET']

    forecast_dic['Tiempo_Ext_AEMET_Final'] = "0"
    forecast_dic['Tiempo_Ext_Despejado_Final'] = "0"
    forecast_dic['Tiempo_Int_AEMET_Matrix'] = 0
    forecast_dic['Tiempo_Int_Despejado_Matrix'] = 0

    if 0 < forecast_dic['Tiempo_Int_Despejado'] < 91:
        if zone.mode == 1:
            forecast_dic['Tiempo_Int_Despejado_Final'] = \
                IrrigationMatrix.objects.filter(tiempo_riego=int(forecast_dic['Tiempo_Int_Despejado']))[0].modo1

        elif zone.mode == 2:
            forecast_dic['Tiempo_Int_Despejado_Final'] = \
                IrrigationMatrix.objects.filter(tiempo_riego=int(forecast_dic['Tiempo_Int_Despejado']))[0].modo2

        elif zone.mode == 3:
            forecast_dic['Tiempo_Int_Despejado_Final'] = \
                IrrigationMatrix.objects.filter(tiempo_riego=int(forecast_dic['Tiempo_Int_Despejado']))[0].modo3

        elif zone.mode == 4:
            forecast_dic['Tiempo_Int_Despejado_Final'] = \
                IrrigationMatrix.objects.filter(tiempo_riego=int(forecast_dic['Tiempo_Int_Despejado']))[0].modo4

        x = forecast_dic['Tiempo_Int_Despejado_Final'].split('+')
        for num in x:
            forecast_dic['Tiempo_Int_Despejado_Matrix'] = int(
                num) + forecast_dic['Tiempo_Int_Despejado_Matrix']

    if 9 < forecast_dic['Tiempo_Int_AEMET'] < 91:

        if zone.mode == 1:
            forecast_dic['Tiempo_Int_AEMET_Final'] = \
                IrrigationMatrix.objects.filter(tiempo_riego=int(forecast_dic['Tiempo_Int_AEMET']))[0].modo1

        elif zone.mode == 2:
            forecast_dic['Tiempo_Int_AEMET_Final'] = \
                IrrigationMatrix.objects.filter(tiempo_riego=int(forecast_dic['Tiempo_Int_AEMET']))[0].modo2

        elif zone.mode == 3:
            forecast_dic['Tiempo_Int_AEMET_Final'] = \
                IrrigationMatrix.objects.filter(tiempo_riego=int(forecast_dic['Tiempo_Int_AEMET']))[0].modo3

        elif zone.mode == 4:
            forecast_dic['Tiempo_Int_AEMET_Final'] = \
                IrrigationMatrix.objects.filter(tiempo_riego=int(forecast_dic['Tiempo_Int_AEMET']))[0].modo4

        x = forecast_dic['Tiempo_Int_AEMET_Final'].split('+')
        for num in x:
            forecast_dic['Tiempo_Int_AEMET_Matrix'] = int(
                num) + forecast_dic['Tiempo_Int_AEMET_Matrix']

    else:
        if last_forescast_dic['Error'] == 1:
            forecast_dic['Tiempo_Ext_AEMET_Final'] = "10"
            forecast_dic['Tiempo_Ext_Despejado_Final'] = "10"
            forecast_dic['Tiempo_Int_AEMET_Final'] = "10"
            forecast_dic['Tiempo_Int_AEMET_Matrix'] = 10
            forecast_dic['Error'] = 0
        else:
            forecast_dic['Tiempo_Ext_AEMET_Final'] = "0"
            forecast_dic['Tiempo_Ext_Despejado_Final'] = "10"
            forecast_dic['Tiempo_Int_AEMET_Final'] = "0"
            forecast_dic['Tiempo_Int_AEMET_Matrix'] = 10
            forecast_dic['Error'] = 1
            forecast_dic['error_codes'] = forecast_dic['error_codes'] + str(
                5) + " "


def get_data_from_openweather(lat, lon, date):
    format_date = '' + str(date.year) + '-' + str(date.month) + '-' + str(
        date.day)
    appid = 'd56474682030dd5cadc5a680cfd7c426'
    url = 'https://api.openweathermap.org/energy/1.0/solar/data?lat=' + str(
        lat) + '&lon=' + str(lon) + '&date=' + format_date + '&appid=' + appid
    #print(url)
    response_api = requests.get(url,
                                headers={'User-Agent': 'Mozilla/5.0'},
                                timeout=5)
    status = response_api.status_code
    requests.session().close()
    # #print("STATUS")
    # #print(status)

    if status != 200:
        time.sleep(1)
        # #print("HOLAAA")
        return get_data_from_openweather(lat, lon, date)

    else:
        #print(response_api)
        data = response_api.text
        parse_json = json.loads(data)
        #print(parse_json)
        return parse_json


def get_significant_values(data, tag1, tag2):
    value1 = 0.0
    value2 = 0.0

    data1 = data[tag1].tolist()
    data2 = data[tag2].tolist()

    if tag1 == 'Volumen_m3_I':
        for i in range(len(data1)):
            if data1[i] != 0:
                value1 = value1 + data1[i]

            if data2[i] != 0:
                value2 = data2[i]

    else:
        for i in range(len(data1)):
            if data1[i] != 0:
                value1 = data1[i]

            if data2[i] != 0:
                value2 = data2[i]

    return value1, value2


def get_significant_value(data, tag1):
    value1 = 0.0

    data1 = data[tag1].tolist()

    if tag1 == 'Volumen_m3_I' or tag1 == 'Tiempo_riego_min' or tag1 == 'volumen' or tag1 == 'volumen_SI_PCR':
        for i in range(len(data1)):
            if data1[i] != 0:
                value1 = value1 + data1[i]

    elif tag1 == 'ce_mV':
        last_value = 0.0
        for i in range(len(data1)):
            if data1[i] != 0 and data1[i] > last_value:
                value1 = data1[i]
                last_value = value1

    else:
        for i in range(len(data1)):
            if data1[i] != 0:
                value1 = data1[i]

    return value1


def get_irrigation_limit(place):
    today = datetime.now().date()
    limits = Limit.objects.filter(month=today.month, place=place)

    if (len(limits) > 0):
        return limits[0].irrigation_limit

    else:
        return 0


def validate_indicator_error(et0, humidity10, humidity30,
                             irrigation_volume_sensor, irrigation_applied,
                             drainage_volume, spraying_drainage,
                             irrigation_time, irrigation_conductivity,
                             last_indicator, humidity_node,
                             irrigation_counter_node, zone):
    """
    Valida indicadores y retorna lista de errores específicos con prioridades
    
    Returns:
        tuple: (has_errors: bool, errors_list: list)
        errors_list contiene diccionarios con: 
        {
            'code': int,
            'priority': int, 
            'description': str,
            'node_code': str (optional)
        }
    """
    errors_list = []
    
    # Error 2: Humedad del suelo a 10cm fuera de rango
    if (humidity10 < 5.0 or humidity10 > 35.0) and humidity_node is not None:
        errors_list.append({
            'code': 2,
            'priority': 2,  # WARNING
            'description': f"Sensor de humedad del suelo a 10cm con valor {humidity10:.1f}% fuera del rango normal (5-35%) - Nodo: {humidity_node.code}",
            'node_code': humidity_node.code
        })
    
    # Error 3: Humedad del suelo a 30cm fuera de rango  
    if (humidity30 < 5.0 or humidity30 > 35.0) and humidity_node is not None:
        errors_list.append({
            'code': 3,
            'priority': 2,  # WARNING
            'description': f"Sensor de humedad del suelo a 30cm con valor {humidity30:.1f}% fuera del rango normal (5-35%) - Nodo: {humidity_node.code}",
            'node_code': humidity_node.code
        })
    
    # Errores de irrigación - requieren indicador anterior
    if last_indicator is not None and irrigation_counter_node is not None:
        irrigation_volume_sensor_zero = math.isclose(irrigation_volume_sensor, 0.0)
        last_irrigation_volume_sensor_zero = math.isclose(last_indicator.irrigation_volume_sensor, 0.0)
        irrigation_time_zero = math.isclose(irrigation_time, 0.0)
        last_irrigation_time_zero = math.isclose(last_indicator.irrigation_time, 0.0)
        
        # Error 4: Sin datos de irrigación durante 2 días consecutivos
        if irrigation_volume_sensor_zero and last_irrigation_volume_sensor_zero:
            errors_list.append({
                'code': 4,
                'priority': 2,  # WARNING
                'description': f"Contador de riego sin detectar irrigación durante 2 días consecutivos - Posible fallo del sensor - Nodo: {irrigation_counter_node.code}",
                'node_code': irrigation_counter_node.code
            })
        
        # Error 8.1: Inconsistencia volumen vs tiempo
        elif (irrigation_volume_sensor_zero and not irrigation_time_zero) or (not irrigation_volume_sensor_zero and irrigation_time_zero):
            volume_status = "sin volumen" if irrigation_volume_sensor_zero else f"volumen {irrigation_volume_sensor:.3f}L"
            time_status = "sin tiempo" if irrigation_time_zero else f"tiempo {irrigation_time:.1f}min"
            errors_list.append({
                'code': 81,  # 8.1 como entero
                'priority': 2,  # WARNING
                'description': f"Inconsistencia en datos de riego: {volume_status} pero {time_status} - Verificar sensores - Nodo: {irrigation_counter_node.code}",
                'node_code': irrigation_counter_node.code
            })
        
        # Errores 8.2 y 8.3: Cambios significativos en caudal
        elif (not irrigation_volume_sensor_zero and not last_irrigation_volume_sensor_zero and 
              not irrigation_time_zero and not last_irrigation_time_zero):
            
            flow_current = irrigation_volume_sensor / irrigation_time
            flow_previous = last_indicator.irrigation_volume_sensor / last_indicator.irrigation_time
            
            if flow_current > flow_previous:
                flow_change = ((flow_current - flow_previous) / flow_previous)
                if flow_change > 0.3:
                    errors_list.append({
                        'code': 82,  # 8.2 como entero
                        'priority': 2,  # WARNING
                        'description': f"Caudal de riego aumentó {flow_change*100:.1f}% respecto al día anterior ({flow_previous:.3f}→{flow_current:.3f} L/min) - Posible problema en sistema - Nodo: {irrigation_counter_node.code}",
                        'node_code': irrigation_counter_node.code
                    })
            
            elif flow_current < flow_previous:
                flow_change = ((flow_previous - flow_current) / flow_current)
                if flow_change > 0.3:
                    errors_list.append({
                        'code': 83,  # 8.3 como entero
                        'priority': 2,  # WARNING
                        'description': f"Caudal de riego disminuyó {flow_change*100:.1f}% respecto al día anterior ({flow_previous:.3f}→{flow_current:.3f} L/min) - Posible obstrucción - Nodo: {irrigation_counter_node.code}",
                        'node_code': irrigation_counter_node.code
                    })
    
    # Error 9: Configuración de zona incorrecta
    if math.isclose(zone.effective_width, 0.0):
        errors_list.append({
            'code': 9,
            'priority': 2,  # WARNING
            'description': f"Error en configuración de zona {zone.name}: ancho efectivo configurado en 0 - Revisar parámetros en base de datos",
            'node_code': None
        })
    
    # Retornar si hay errores y la lista completa
    has_errors = len(errors_list) > 0
    return has_errors, errors_list


def get_simulate_coverage(zone, date):
    tt = date.timetuple()
    julian_day = tt.tm_yday
    values = CropMatrix.objects.filter(Juliano=julian_day)
    simulate_value = 0

    if zone.mode_coverage is 1:
        simulate_value = values[0].cov_min

    if zone.mode_coverage is 2:
        simulate_value = values[0].cov_2_5

    if zone.mode_coverage is 3:
        simulate_value = values[0].cov_med

    if zone.mode_coverage is 4:
        simulate_value = values[0].cov_4_5

    if zone.mode_coverage is 5:
        simulate_value = values[0].cov_max

    return simulate_value


def get_simulate_irrigation_efficiency(zone, date):
    tt = date.timetuple()
    julian_day = tt.tm_yday
    values = EfficiencyMatrix.objects.filter(Juliano=julian_day)
    simulate_value = 0

    if zone.mode_irrigation_efficiency is 1:
        simulate_value = values[0].ie_min

    if zone.mode_irrigation_efficiency is 2:
        simulate_value = values[0].ie_2_5

    if zone.mode_irrigation_efficiency is 3:
        simulate_value = values[0].ie_med

    if zone.mode_irrigation_efficiency is 4:
        simulate_value = values[0].ie_4_5

    if zone.mode_irrigation_efficiency is 5:
        simulate_value = values[0].ie_max

    return simulate_value


def create_alert(is_error, is_admin, zone, error_code, description, priority=3):
    """
    Crea una alerta en el sistema
    
    Args:
        is_error: 1 para crear alerta, 0 para no crear
        is_admin: True = alerta del sistema, False = alerta de usuario
        zone: Objeto Zone afectado (puede ser None)
        error_code: Código numérico específico del error
        description: Descripción detallada del problema
        priority: 1=crítica, 2=warning, 3=info (default: 3)
    """
    if is_error == 1:
        try:
            if zone is not None:  # ✅ CORREGIDO: evaluar objeto, no clase
                aux = Alerts(
                    zona=zone,
                    interna=is_admin,
                    error=error_code,
                    descripcion=description,
                    prioridad=priority  # ✅ PARAMETRIZABLE
                )
                aux.save()
                print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] [ALERT] Created alert {error_code} for zone {zone.name}: {description[:50]}...")
            else:
                aux = Alerts(
                    interna=is_admin,
                    error=error_code,
                    descripcion=description,
                    prioridad=priority  # ✅ PARAMETRIZABLE
                )
                aux.save()
                print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] [ALERT] Created system alert {error_code}: {description[:50]}...")
        except Exception as e:
            print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] [ERROR] Failed to create alert: {str(e)}")


# ================================================================================================
# FUNCIONES DE HEALTH CHECK DEL SISTEMA
# Verificación proactiva de componentes críticos antes de procesamiento
# ================================================================================================

def check_mysql_connection(max_retries=3, retry_delay=2):
    """
    Verifica la conexión a MySQL con reintentos
    
    Args:
        max_retries (int): Número máximo de reintentos
        retry_delay (float): Segundos de espera entre reintentos
        
    Returns:
        tuple: (is_healthy: bool, error_message: str or None, details: dict)
    """
    from django.db import connection
    from django.db.utils import OperationalError, DatabaseError
    
    for attempt in range(max_retries):
        try:
            # Intentar una query simple para verificar conexión
            with connection.cursor() as cursor:
                cursor.execute("SELECT 1")
                result = cursor.fetchone()
                
                if result and result[0] == 1:
                    # Obtener información adicional de la conexión
                    cursor.execute("SELECT VERSION()")
                    version = cursor.fetchone()[0]
                    
                    cursor.execute("SHOW STATUS LIKE 'Threads_connected'")
                    threads = cursor.fetchone()[1]
                    
                    return True, None, {
                        'status': 'operational',
                        'version': version,
                        'threads_connected': threads,
                        'attempts': attempt + 1
                    }
        
        except OperationalError as e:
            error_msg = f"MySQL operational error: {str(e)}"
            if attempt < max_retries - 1:
                print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] [WARNING] MySQL connection attempt {attempt + 1}/{max_retries} failed - retrying in {retry_delay}s")
                time.sleep(retry_delay)
                retry_delay *= 2  # Backoff exponencial
            else:
                return False, error_msg, {
                    'status': 'failed',
                    'error': str(e),
                    'attempts': max_retries
                }
        
        except DatabaseError as e:
            error_msg = f"MySQL database error: {str(e)}"
            return False, error_msg, {
                'status': 'failed',
                'error': str(e),
                'attempts': attempt + 1
            }
        
        except Exception as e:
            error_msg = f"MySQL unexpected error: {str(e)}"
            return False, error_msg, {
                'status': 'failed',
                'error': str(e),
                'attempts': attempt + 1
            }
    
    return False, "MySQL connection failed after all retries", {
        'status': 'failed',
        'attempts': max_retries
    }


def check_mongodb_connection(timeout=10, max_retries=3):
    """
    Verifica la conexión a MongoDB (no crítica - degradación graceful)
    
    Args:
        timeout (int): Timeout en segundos para la conexión
        max_retries (int): Número máximo de reintentos
        
    Returns:
        tuple: (is_healthy: bool, error_message: str or None, details: dict)
    """
    from pymongo.errors import ConnectionFailure, ServerSelectionTimeoutError, OperationFailure
    
    for attempt in range(max_retries):
        try:
            # Conectar con timeout
            client = MongoClient(
                'mongodb://agroair:agroair2021@localhost:27017/',
                serverSelectionTimeoutMS=timeout * 1000,
                connectTimeoutMS=timeout * 1000
            )
            
            # Verificar conexión con ping
            client.admin.command('ping')
            
            # Obtener información de la base de datos
            database_ttn = client['ttn']
            col_node_data = database_ttn['node_data']
            
            # Contar documentos recientes (últimas 24 horas)
            from_time = (datetime.now() - timedelta(days=1)).timestamp()
            recent_count = col_node_data.count_documents({
                'UTC': {'$gte': from_time}
            })
            
            client.close()
            
            return True, None, {
                'status': 'operational',
                'recent_documents': recent_count,
                'database': 'ttn',
                'collection': 'node_data',
                'attempts': attempt + 1
            }
        
        except (ConnectionFailure, ServerSelectionTimeoutError) as e:
            error_msg = f"MongoDB connection error: {str(e)}"
            if attempt < max_retries - 1:
                print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] [WARNING] MongoDB connection attempt {attempt + 1}/{max_retries} failed - retrying in 1s")
                time.sleep(1)
            else:
                return False, error_msg, {
                    'status': 'degraded',
                    'error': str(e),
                    'attempts': max_retries
                }
        
        except OperationFailure as e:
            error_msg = f"MongoDB authentication error: {str(e)}"
            return False, error_msg, {
                'status': 'failed',
                'error': str(e),
                'attempts': attempt + 1
            }
        
        except Exception as e:
            error_msg = f"MongoDB unexpected error: {str(e)}"
            if attempt < max_retries - 1:
                print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] [WARNING] MongoDB error attempt {attempt + 1}/{max_retries} - retrying")
                time.sleep(1)
            else:
                return False, error_msg, {
                    'status': 'degraded',
                    'error': str(e),
                    'attempts': max_retries
                }
    
    return False, "MongoDB connection failed after all retries", {
        'status': 'degraded',
        'attempts': max_retries
    }


def system_health_check():
    """
    Realiza health check completo del sistema
    
    Verifica:
    - MySQL (CRÍTICO): Si falla, el proceso NO puede continuar
    - MongoDB (NO CRÍTICO): Si falla, el proceso continúa con degradación
    
    Returns:
        tuple: (is_healthy: bool, health_status: dict)
    """
    health_status = {
        'timestamp': datetime.now().isoformat(),
        'overall_status': 'healthy',
        'components': {}
    }
    
    print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] [INFO] 🏥 Iniciando health check del sistema...")
    
    # 1. Verificar MySQL (CRÍTICO)
    mysql_healthy, mysql_error, mysql_details = check_mysql_connection()
    health_status['components']['mysql'] = {
        'status': 'healthy' if mysql_healthy else 'failed',
        'critical': True,
        'details': mysql_details,
        'error': mysql_error
    }
    
    if mysql_healthy:
        print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] [INFO] ✅ MySQL: OPERATIONAL - Version {mysql_details.get('version', 'unknown')}")
    else:
        print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] [CRITICAL] ❌ MySQL: FAILED - {mysql_error}")
        health_status['overall_status'] = 'critical'
        return False, health_status
    
    # 2. Verificar MongoDB (NO CRÍTICO)
    mongo_healthy, mongo_error, mongo_details = check_mongodb_connection()
    health_status['components']['mongodb'] = {
        'status': 'healthy' if mongo_healthy else 'degraded',
        'critical': False,
        'details': mongo_details,
        'error': mongo_error
    }
    
    if mongo_healthy:
        print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] [INFO] ✅ MongoDB: OPERATIONAL - {mongo_details.get('recent_documents', 0)} documentos recientes")
    else:
        print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] [WARNING] ⚠️ MongoDB: DEGRADED - {mongo_error}")
        health_status['overall_status'] = 'degraded'
        # NO retornamos False - el proceso puede continuar sin MongoDB
    
    print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] [INFO] 🏥 Health check completado - Status: {health_status['overall_status'].upper()}")
    
    return True, health_status


# ================================================================================================
# FUNCIONES DE LOGGING CON DUAL OUTPUT (print + Django logger)
# Compatible con cron logs y Django logging framework
# ================================================================================================

def log_print(message, level="INFO", zone=None, error_code=None, duration=None):
    """
    Dual output logging: print() para console + logger para archivo
    
    Args:
        message (str): Mensaje principal
        level (str): Nivel - INFO, WARNING, ERROR, CRITICAL
        zone (Zone, optional): Zona para contexto
        error_code (int, optional): Código de error
        duration (float, optional): Duración en segundos
    """
    timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    log_message = f"[{timestamp}] [{level}]"
    
    if zone:
        log_message += f" [ZONE:{zone.name}|ID:{zone.pk}]"
    if error_code:
        log_message += f" [ERROR:{error_code}]"
    if duration is not None:
        log_message += f" [DURATION:{duration:.2f}s]"
    
    log_message += f" {message}"
    
    # Dual output
    print(log_message)
    if level in ["ERROR", "CRITICAL"]:
        logger.error(log_message)
    else:
        logger.info(log_message)


def log_separator(char="=", length=80):
    """Separador visual en logs"""
    separator = char * length
    print(separator)
    logger.info(separator)


def log_statistics(stats_dict):
    """
    Estadísticas estructuradas
    
    Args:
        stats_dict (dict): Diccionario con estadísticas
    """
    log_print("📊 ESTADÍSTICAS:", level="INFO")
    for key, value in stats_dict.items():
        formatted_key = key.replace('_', ' ').title()
        log_print(f"  • {formatted_key}: {value}", level="INFO")


def log_zone_processing(zone, status, duration=None, error_msg=None):
    """
    Logging de procesamiento de zonas
    
    Args:
        zone: Objeto Zone
        status (str): "START", "SUCCESS", "ERROR"
        duration (float, optional): Duración en segundos
        error_msg (str, optional): Mensaje de error
    """
    if status == "START":
        log_print(f"🔄 Procesando zona: {zone.name} (ID: {zone.pk})", level="INFO", zone=zone)
    elif status == "SUCCESS":
        log_print(f"✅ Zona procesada exitosamente: {zone.name}", level="INFO", zone=zone, duration=duration)
    elif status == "ERROR":
        log_print(f"❌ Error procesando zona: {zone.name} - {error_msg}", level="ERROR", zone=zone, duration=duration)


def log_exception(exception, context="", extra_data=None):
    """
    Logging de excepciones con stack trace
    
    Args:
        exception: Excepción capturada
        context (str): Contexto del error
        extra_data (dict, optional): Datos adicionales
    """
    error_msg = f"💥 EXCEPCIÓN: {context}" if context else "💥 EXCEPCIÓN"
    log_print(error_msg, level="ERROR")
    log_print(f"Tipo: {type(exception).__name__}", level="ERROR")
    log_print(f"Mensaje: {str(exception)}", level="ERROR")
    
    if extra_data:
        log_print("Datos adicionales:", level="ERROR")
        for key, value in extra_data.items():
            log_print(f"  • {key}: {value}", level="ERROR")
    
    # Stack trace completo
    stack_trace = traceback.format_exc()
    log_print("Stack trace:", level="ERROR")
    for line in stack_trace.split('\n'):
        if line.strip():
            logger.error(line)
            print(line)


def get_zones_to_process(farmland, specific_date):
    """
    Filtra zonas que NO tienen indicadores para la fecha específica.
    Retorna solo zonas pendientes de procesar.
    
    :param farmland: Farmland objeto
    :param specific_date: datetime objeto de la fecha a procesar
    :return: tuple (zones_to_process, zones_already_processed, stats_dict)
    """
    from farmlands.models import Indicator
    
    all_zones = Zone.objects.filter(farmland=farmland)
    zones_to_process = []
    zones_already_processed = []
    
    # Convertir specific_date a datetime con hora 23:59:59.999999
    # IMPORTANTE: created_on se guarda con to_date_date = specific_date 23:59:59.999999
    from datetime import datetime, timedelta
    target_date = specific_date.date()
    target_datetime = datetime.combine(target_date, datetime.max.time())
    
    for zone in all_zones:
        # Verificar si existe al menos un indicador para esta zona en esta fecha
        # NOTA: created_on contiene la fecha del dato (to_date_date = specific_date 23:59:59.999999)
        # Usamos match exacto de datetime (23:59:59.999999) con fallback a __date
        existing_indicator = Indicator.objects.filter(
            zone=zone,
            created_on=target_datetime
        ).first()
        
        # Fallback: buscar por fecha si no se encuentra con datetime exacto
        if not existing_indicator:
            existing_indicator = Indicator.objects.filter(
                zone=zone,
                created_on__date=target_date
            ).first()
        
        if existing_indicator:
            zones_already_processed.append(zone)
            log_print(
                f"⏭ Zona omitida (ya procesada): {zone.name} (ID: {zone.pk}) - Indicador existente: {existing_indicator.pk} (created_on: {existing_indicator.created_on})",
                level="INFO",
                zone=zone
            )
        else:
            zones_to_process.append(zone)
            log_print(
                f"✅ Zona a procesar: {zone.name} (ID: {zone.pk}) - Sin indicadores para {target_date}",
                level="INFO",
                zone=zone
            )
    
    stats_dict = {
        'total_zones': len(all_zones),
        'zones_to_process': len(zones_to_process),
        'zones_already_processed': len(zones_already_processed),
        'farmland_name': farmland.name,
        'farmland_id': farmland.pk,
        'target_date': target_date
    }
    
    return zones_to_process, zones_already_processed, stats_dict


def save_with_retry(model_instance, zone=None, max_retries=3):
    """
    Guarda un modelo con reintentos automáticos para deadlocks y timeouts MySQL
    
    Args:
        model_instance: Instancia del modelo Django a guardar
        zone: Zona relacionada (opcional, para logging)
        max_retries (int): Número máximo de reintentos (default: 3)
    
    Returns:
        bool: True si guardado exitoso, False si falló
        
    Raises:
        Exception: Re-lanza la excepción si todos los reintentos fallan
    """
    from django.db import OperationalError, DatabaseError
    import time
    
    for attempt in range(max_retries):
        try:
            model_instance.save()
            
            # Log de éxito si fue después de reintentos
            if attempt > 0:
                log_print(
                    f"✅ Guardado exitoso después de {attempt + 1} intento(s)",
                    level="INFO",
                    zone=zone
                )
            
            return True
            
        except OperationalError as e:
            error_msg = str(e).lower()
            
            # Deadlock detected
            if 'deadlock' in error_msg and attempt < max_retries - 1:
                delay = 2 ** attempt  # Backoff exponencial: 2s, 4s, 8s
                log_print(
                    f"⚠️ Deadlock detectado - Reintento {attempt + 1}/{max_retries} en {delay}s",
                    level="WARNING",
                    zone=zone
                )
                time.sleep(delay)
                continue
                
            # MySQL timeout
            elif 'timeout' in error_msg and attempt < max_retries - 1:
                delay = 2 ** attempt  # Backoff: 2s, 4s, 8s
                log_print(
                    f"⚠️ MySQL timeout - Reintento {attempt + 1}/{max_retries} en {delay}s",
                    level="WARNING",
                    zone=zone
                )
                time.sleep(delay)
                continue
                
            # Lock wait timeout
            elif 'lock wait timeout' in error_msg and attempt < max_retries - 1:
                delay = 2 ** attempt
                log_print(
                    f"⚠️ Lock wait timeout - Reintento {attempt + 1}/{max_retries} en {delay}s",
                    level="WARNING",
                    zone=zone
                )
                time.sleep(delay)
                continue
                
            else:
                # Máximo de reintentos alcanzado o error no recuperable
                log_print(
                    f"❌ MySQL save falló después de {attempt + 1} intento(s) - Error: {str(e)[:150]}",
                    level="ERROR",
                    zone=zone,
                    error_code=993
                )
                
                # Alerta 993: MySQL save falló
                try:
                    create_alert(
                        is_error=1,
                        is_admin=True,
                        zone=zone,
                        error_code=993,
                        description=(
                            f"MySQL save falló después de {max_retries} reintentos - "
                            f"Zona: {zone.name if zone else 'N/A'} - "
                            f"Error: {str(e)[:150]}{'...' if len(str(e)) > 150 else ''}"
                        ),
                        priority=1  # CRÍTICA
                    )
                except Exception as alert_error:
                    log_print(f"⚠️ Error al crear alerta 993: {str(alert_error)}", level="WARNING")
                
                raise  # Re-lanza para que transaction.atomic() haga rollback
                
        except DatabaseError as e:
            # Error crítico de base de datos (conexión perdida, etc.)
            log_print(
                f"❌ MySQL inaccesible - Error crítico: {str(e)[:150]}",
                level="CRITICAL",
                zone=zone,
                error_code=994
            )
            
            # Alerta 994: MySQL config inaccesible
            try:
                create_alert(
                    is_error=1,
                    is_admin=True,
                    zone=zone,
                    error_code=994,
                    description=(
                        f"MySQL inaccesible - Error crítico de conexión - "
                        f"Zona: {zone.name if zone else 'N/A'} - "
                        f"Error: {str(e)[:150]}{'...' if len(str(e)) > 150 else ''}"
                    ),
                    priority=1  # CRÍTICA
                )
            except Exception as alert_error:
                log_print(f"⚠️ Error al crear alerta 994: {str(alert_error)}", level="WARNING")
            
            raise  # Termina proceso - MySQL inaccesible es crítico
    
    # No debería llegar aquí, pero por seguridad
    return False


