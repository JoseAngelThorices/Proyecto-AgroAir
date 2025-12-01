from collections import namedtuple

from farmlands.types import Code

Types = namedtuple('Types', [
    'humidity_0', 'humidity_1', 'humidity_rel', 'temperature', 'conductivity',
    'wind_speed', 'wind_direction', 'irradiance', 'precipitation', 'salt', 'et'
])
TYPES = Types(humidity_0={
    'code': 'humidity_0',
    'type': Code.humidity,
    'name_en': 'Humidity',
    'name_es': 'Humedad de suelo',
    'units': '%',
    'real': True,
    'table': True,
    'chart': True,
    'color': '#387785'
},
              humidity_1={
                  'code': 'humidity_1',
                  'type': Code.humidity,
                  'name_en': 'Humidity',
                  'name_es': 'Humedad de suelo',
                  'units': '%',
                  'real': True,
                  'table': True,
                  'chart': True,
                  'color': '#387785'
              },
              humidity_rel={
                  'code': 'humidity_0',
                  'type': Code.rel_humidity,
                  'name_en': 'Soil humidity',
                  'name_es': 'Humedad relativa',
                  'units': '%',
                  'real': True,
                  'table': True,
                  'chart': True,
                  'color': '#387785'
              },
              temperature={
                  'code': 'temperature',
                  'type': Code.temperature,
                  'name_en': 'Temperature',
                  'name_es': 'Temperatura',
                  'units': 'ºC',
                  'real': True,
                  'table': True,
                  'chart': True,
                  'color': '#FF5060'
              },
              conductivity={
                  'code': 'conductivity',
                  'type': Code.conductivity,
                  'name_en': 'Electric Conductivity',
                  'name_es': 'Conductividad Eléctrica',
                  'units': 'S/m',
                  'real': True,
                  'table': True,
                  'chart': True,
                  'color': '#00A885'
              },
              conductivity_drainage={
                  'code': 'conductivity_drainage',
                  'type': Code.conductivity_drainage,
                  'name_en': 'Electric Conductivity',
                  'name_es': 'Conductividad Eléctrica',
                  'units': 'S/m',
                  'real': True,
                  'table': True,
                  'chart': True,
                  'color': '#9E754B'
              },
              volumen_hydroponic={
                  'code': 'volumen_hydroponic',
                  'type': Code.volumen_hydroponic,
                  'name_en': 'Volume Hydroponic',
                  'name_es': 'Volumen hidropónico',
                  'units': 'l',
                  'real': True,
                  'table': True,
                  'chart': True,
                  'color': '#03FCB1'
              },
              wind_speed={
                  'code': 'wind_speed',
                  'type': Code.wind_speed,
                  'name_en': 'Wind Speed',
                  'name_es': 'Velocidad del Viento',
                  'units': 'm/s',
                  'real': True,
                  'table': True,
                  'chart': True,
                  'color': '#54ACD2'
              },
              wind_direction={
                  'code': 'wind_direction',
                  'type': Code.wind_dir,
                  'name_en': 'Wind Direction',
                  'name_es': 'Dirección del Viento',
                  'units': '',
                  'real': True,
                  'table': True,
                  'chart': False,
                  'color': ''
              },
              irradiance={
                  'code': 'irradiance',
                  'type': Code.irradiance,
                  'name_en': 'Irradiance',
                  'name_es': 'Radiación',
                  'units': 'W/m²',
                  'real': True,
                  'table': True,
                  'chart': True,
                  'color': '#FAC51C'
              },
              precipitation={
                  'code': 'precipitation',
                  'type': Code.precipitation,
                  'name_en': 'Precipitation',
                  'name_es': 'Pluviometría',
                  'units': 'mm',
                  'real': True,
                  'table': True,
                  'chart': True,
                  'color': '#2969B0'
              },
              salt={
                  'code': 'salt',
                  'type': Code.salt,
                  'name_en': 'Salt Content',
                  'name_es': 'Concentración de sales',
                  'units': 'mg/l',
                  'real': False,
                  'table': True,
                  'chart': True,
                  'color': '#A38F84'
              },
              et={
                  'code': 'evapotranspiration',
                  'type': Code.evapotranspiration,
                  'name_en': 'Evapotranspiración',
                  'name_es': 'Evapotranspiración',
                  'units': 'mm',
                  'real': False,
                  'table': True,
                  'chart': True,
                  'color': '#9365B8'
              })

