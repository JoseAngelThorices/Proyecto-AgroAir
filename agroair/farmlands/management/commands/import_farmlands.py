import argparse

from boto3.dynamodb.conditions import Key
from commons.dynamodb import DynamoDB
from django.conf import settings
from django.core.management.base import BaseCommand
from farmlands.management.types import TYPES
from farmlands.models import Farmland, Node, Sensor, SensorType


def str2bool(v):
    """
    Fancy way to convert str into bool
    :param v:
    :return:
    """
    if v.lower() in ('yes', 'true', 't', 'y', '1'):
        return True
    elif v.lower() in ('no', 'false', 'f', 'n', '0'):
        return False
    else:
        raise argparse.ArgumentTypeError('Boolean value expected.')


class Command(BaseCommand):
    help = 'Import Data Farmlands from AWS DynamoDB'  # noqa: A003

    def add_arguments(self, parser):
        parser.add_argument('--farmland',
                            dest='farmland',
                            type=str,
                            help='Farmland ID to import')

        parser.add_argument('--nodes',
                            dest='nodes',
                            type=str2bool,
                            nargs='?',
                            help='Import farmland nodes?',
                            default=False)

        parser.add_argument('--sensors',
                            dest='sensors',
                            type=str2bool,
                            nargs='?',
                            help='Create farmland sensors?',
                            default=False)

    def handle(self, *args, **options):

        try:
            farmland = Farmland.objects.get(code=options.get('farmland'))

            # Parse args
            import_nodes = self.get_option(options, 'nodes')
            create_sensors = self.get_option(options, 'sensors')

            db_nodes = Node.objects.filter(farmland=farmland)

            if import_nodes:
                self.stdout.write('Importing and updating nodes for {}'.format(
                    farmland.code))
                self.syncro_nodes(farmland, db_nodes)

            if create_sensors:
                self.stdout.write('Creating sensors')
                self.syncro_sensors(farmland, db_nodes)
        except Farmland.DoesNotExist:
            self.stdout.write('Farmland {} does not exist'.format(
                options.get('farmland')))

    @staticmethod
    def get_option(options, param):
        if param in options:
            returned = options.get(param)
            if isinstance(returned, bool):
                return returned
            else:
                return True
        else:
            return False

    @staticmethod
    def get_dynamo_nodes(farmland):
        dynamodb = DynamoDB().get_connection()
        table = dynamodb.Table(settings.TABLE_NODES)

        response = table.query(
            KeyConditionExpression=Key('FarmlandID').eq(farmland))
        return response['Items']

    def syncro_nodes(self, farmland, db_nodes):
        dynamo_nodes = self.get_dynamo_nodes(farmland.code)

        # Delete nodes in database that aren't in dynamo
        db_nodes_codes = db_nodes.values_list('code', flat=True)
        dy_nodes_codes = [dy_node.get('NodeID') for dy_node in dynamo_nodes]
        delete_nodes = list(set(db_nodes_codes) - set(dy_nodes_codes))
        Node.objects.filter(code__in=delete_nodes).delete()

        for dynamo_node in dynamo_nodes:
            code = dynamo_node.get('NodeID')
            name = dynamo_node.get('Name', code)
            latitude = dynamo_node.get('Latitude')
            longitude = dynamo_node.get('Longitude')
            active = dynamo_node.get('Status', 'inactive').lower() == 'active'
            weather_station = dynamo_node.get(
                'Name', 'nodo').lower() == 'estacion agroclimatica'

            try:
                db_node = db_nodes.get(code=code)

                # Update Node
                db_node.name = name
                db_node.latitude = latitude
                db_node.longitude = longitude
                db_node.active = active
                db_node.weather_station = weather_station
                db_node.save()
            except Node.DoesNotExist:
                # Create Node
                Node.objects.create(farmland=farmland,
                                    code=code,
                                    name=name,
                                    latitude=latitude,
                                    longitude=longitude,
                                    active=active,
                                    weather_station=weather_station)
            except Exception as e:
                self.stdout.write(e)

    @staticmethod
    def get_sensor_codes(character):
        """
        Valdeojo has this configuration:
            node_id endend  in 1: (humidity_0, temperature)
            Ended           in 4: (humidity_0)
            Ended           in 5: (conductivity, humidity_0)
            Ended           in 6: (humidity_0, humidity_1)
            Ended           in A: (temperature, humidity_0, wind_speed, ET)
            Ended           in B: (wind_direction, irradiance, precipitation)
        :return: Group of type of sensors
        """

        if character == '1':
            return [TYPES.humidity_0, TYPES.temperature]
        elif character == '4':
            return [TYPES.humidity_0]
        elif character == '5':
            return [TYPES.conductivity, TYPES.humidity_0, TYPES.salt]
        elif character == '6':
            return [TYPES.humidity_0, TYPES.humidity_1]
        elif character == 'A':
            return [
                TYPES.humidity_rel, TYPES.temperature, TYPES.wind_speed,
                TYPES.et
            ]
        elif character == 'B':
            return [
                TYPES.wind_direction, TYPES.irradiance, TYPES.precipitation
            ]
        else:
            return []

    def syncro_sensors(self, farmland, nodes):
        try:
            sensor_types = SensorType.objects.filter(farmland=farmland)

            for node in nodes:
                last_char = node.code[-1:]
                sensor_codes = self.get_sensor_codes(last_char)

                for sensor_code in sensor_codes:
                    try:
                        sensor_type = sensor_types.get(
                            sensor_type=sensor_code.get('type'))
                    except SensorType.DoesNotExist:
                        sensor_type = SensorType.objects.create(
                            farmland=farmland,
                            sensor_type=sensor_code.get('type'),
                            name=sensor_code.get('name_es'),
                            name_es=sensor_code.get('name_es'),
                            units=sensor_code.get('units', ''),
                            table=sensor_code.get('table', True),
                            chart=sensor_code.get('chart', True),
                            color=sensor_code.get('color', ''))
                    Sensor.objects.get_or_create(node=node,
                                                 code=sensor_code.get('code'),
                                                 sensor_type=sensor_type,
                                                 is_real=sensor_code.get(
                                                     'real', True))

        except Exception as e:
            self.stdout.write(e)
