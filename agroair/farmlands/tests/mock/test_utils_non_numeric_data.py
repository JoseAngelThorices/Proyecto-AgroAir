from decimal import Decimal

from farmlands.tests.utils import clean_df, load_df_from_csv

items = [{
    'payload': {
        'wind_speed_min': 'null',
        'utc': '1529625631',
        'humidity_1': 'null',
        'humidity_0': '0.94',
        'wind_direction': 'null',
        'wind_alert': 'null',
        'node': '131',
        'precipitation': 'null',
        'wind_speed_average': 'null',
        'conductivity': 'null',
        'wind_speed_max': 'null',
        'mqtt_config': 'agroair_aws',
        'temperature': '23.88',
        'irradiance': 'null',
        'wind_speed': 'null',
        'precipitation_time': 'null'
    },
    'NodeID': '131',
    'UTC': Decimal('1529625631')
}, {
    'payload': {
        'wind_speed_min': 'null',
        'utc': '1529625639',
        'humidity_1': 'null',
        'humidity_0': '0.94',
        'wind_direction': 'null',
        'wind_alert': 'null',
        'node': '131',
        'precipitation': 'null',
        'wind_speed_average': 'null',
        'conductivity': 'null',
        'wind_speed_max': 'null',
        'mqtt_config': 'agroair_aws',
        'temperature': '23.88',
        'irradiance': 'null',
        'wind_speed': 'null',
        'precipitation_time': 'null'
    },
    'NodeID': '131',
    'UTC': Decimal('1529625639')
}, {
    'payload': {
        'wind_speed_min': 'null',
        'utc': '1529626929',
        'humidity_1': 'null',
        'humidity_0': '0.94',
        'wind_direction': 'null',
        'wind_alert': 'null',
        'node': '131',
        'precipitation': 'null',
        'wind_speed_average': 'null',
        'conductivity': 'null',
        'wind_speed_max': 'null',
        'mqtt_config': 'agroair_aws',
        'temperature': '23.81',
        'irradiance': 'null',
        'wind_speed': 'null',
        'precipitation_time': 'null'
    },
    'NodeID': '131',
    'UTC': Decimal('1529626929')
}, {
    'payload': {
        'wind_speed_min': 'null',
        'utc': '1529626937',
        'humidity_1': 'null',
        'humidity_0': '0.94',
        'wind_direction': 'null',
        'wind_alert': 'null',
        'node': '131',
        'precipitation': 'null',
        'wind_speed_average': 'null',
        'conductivity': 'null',
        'wind_speed_max': 'null',
        'mqtt_config': 'agroair_aws',
        'temperature': '23.81',
        'irradiance': 'null',
        'wind_speed': 'null',
        'precipitation_time': 'null'
    },
    'NodeID': '131',
    'UTC': Decimal('1529626937')
}, {
    'payload': {
        'wind_speed_min': 'null',
        'utc': '1529626945',
        'humidity_1': 'null',
        'humidity_0': '0.94',
        'wind_direction': 'null',
        'wind_alert': 'null',
        'node': '131',
        'precipitation': 'null',
        'wind_speed_average': 'null',
        'conductivity': 'null',
        'wind_speed_max': 'null',
        'mqtt_config': 'agroair_aws',
        'temperature': '23.81',
        'irradiance': 'null',
        'wind_speed': 'null',
        'precipitation_time': 'null'
    },
    'NodeID': '131',
    'UTC': Decimal('1529626945')
}, {
    'payload': {
        'wind_speed_min': 'null',
        'utc': '1529627903',
        'humidity_1': 'null',
        'humidity_0': '0.93',
        'wind_direction': 'null',
        'wind_alert': 'null',
        'node': '131',
        'precipitation': 'null',
        'wind_speed_average': 'null',
        'conductivity': 'null',
        'wind_speed_max': 'null',
        'mqtt_config': 'agroair_aws',
        'temperature': '23.81',
        'irradiance': 'null',
        'wind_speed': 'null',
        'precipitation_time': 'null'
    },
    'NodeID': '131',
    'UTC': Decimal('1529627903')
}, {
    'payload': {
        'wind_speed_min': 'null',
        'utc': '1529628227',
        'humidity_1': 'null',
        'humidity_0': '0.94',
        'wind_direction': 'null',
        'wind_alert': 'null',
        'node': '131',
        'precipitation': 'null',
        'wind_speed_average': 'null',
        'conductivity': 'null',
        'wind_speed_max': 'null',
        'mqtt_config': 'agroair_aws',
        'temperature': '23.75',
        'irradiance': 'null',
        'wind_speed': 'null',
        'precipitation_time': 'null'
    },
    'NodeID': '131',
    'UTC': Decimal('1529628227')
}, {
    'payload': {
        'wind_speed_min': 'null',
        'utc': '1529628893',
        'humidity_1': 'null',
        'humidity_0': '0.93',
        'wind_direction': 'null',
        'wind_alert': 'null',
        'node': '131',
        'precipitation': 'null',
        'wind_speed_average': 'null',
        'conductivity': 'null',
        'wind_speed_max': 'null',
        'mqtt_config': 'agroair_aws',
        'temperature': '23.75',
        'irradiance': 'null',
        'wind_speed': 'null',
        'precipitation_time': 'null'
    },
    'NodeID': '131',
    'UTC': Decimal('1529628893')
}]

expected_df = clean_df(
    load_df_from_csv('/mock/csv/test_utils_non_numeric.csv'))
