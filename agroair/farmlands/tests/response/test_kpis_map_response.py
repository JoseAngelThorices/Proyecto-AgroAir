from django.utils.translation import ugettext_lazy as _
from pandas._libs.tslibs.timestamps import Timestamp

dict_response = {
    'rel_humidity': {
        'name': 'Humedad relativa',
        'value': '51.6',
        'date': Timestamp('2018-10-29 10:00:00'),
        'units': '%',
        'code': 'rel-humidity'
    },
    'precipitation': {
        'name': 'Pluviometría',
        'value': 2.23,
        'date': Timestamp('2018-10-29 10:40:00'),
        'units': 'mm',
        'code': 'precipitation'
    },
    'temperature': {
        'name': 'Temperatura',
        'value': '21.8',
        'min': '10.3',
        'max': '24.8',
        'date': Timestamp('2018-10-29 10:00:00'),
        'units': 'ºC',
        'code': 'temperature'
    },
    'wind_direction': {
        'name': 'Dirección del viento',
        'value': 'SO',
        'date': Timestamp('2018-10-29 10:40:00'),
        'units': '',
        'code': 'wind_direction'
    },
    'wind_speed': {
        'name': 'Velocidad del viento',
        'value': '5.0',
        'date': Timestamp('2018-10-29 10:00:00'),
        'units': 'm/s',
        'code': 'wind_speed'
    },
    'irradiance': {
        'name': 'Radiación',
        'value': '49.0',
        'date': Timestamp('2018-10-29 10:40:00'),
        'units': 'W/m²',
        'code': 'irradiance'
    },
    'evapotranspiration': {
        'name': _('Evapotranspiration'),
        'value': 0.55,
        'date': Timestamp('2018-10-29 10:40:00'),
        'units': 'mm',
        'code': 'et'
    }
}
